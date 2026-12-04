#!/usr/bin/env python3
"""
Checks for the qron0b CNC case (run after qron0b_cnc_case.py).

- loads the exported STLs and the PCB 3D model ../../pcb/qron0b.glb (KiCad export,
  metres, Y-up) and moves it into the case frame (PCB underside z = 0, mm)
- clearance of every PCB part to every case part (signed distance of dense surface samples)
- interference volumes between case parts and the bare board (manifold booleans)
- pusher: rest / pressed positions against the switch plunger
- minimum wall / floor thickness (inward ray casting from surface samples)
- overall dimensions, part volumes, stock and removed volume
Writes check_report.txt next to this file.
"""
import os, re, collections, sys
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qron0b_cnc_case as P   # parameters only

GLB = os.path.join(HERE, "..", "..", "pcb", "qron0b.glb")
rep = []
def log(*a):
    s = " ".join(str(x) for x in a); print(s); rep.append(s)

parts = {n: trimesh.load(os.path.join(HERE, f"qron0b_{n}.stl"))
         for n in ["middle_case", "caseback", "pusher_stem", "pusher_cap", "glass"]}
for n, m in parts.items():
    log(f"{n:12s} watertight={m.is_watertight} volume={m.volume:8.1f} mm3 "
        f"extents={np.round(m.extents, 2).tolist()}")

# ---------------------------------------------------------------- PCB model
sc = trimesh.load(GLB)
T = np.array([[1000, 0, 0, 0], [0, 0, -1000, 0], [0, 1000, 0, 0], [0, 0, 0, 1]], float)
groups = collections.defaultdict(list)
for g in sc.dump(concatenate=False):
    n = re.sub(r"_\d+$", "", g.metadata.get("name", ""))
    g = g.copy(); g.apply_transform(T); groups[n].append(g)
comp = {}
for n, ms in groups.items():
    if n.startswith("qneo_"):
        continue                    # board, mask, silk, copper: replaced by board prism
    if "PinSocket" in n:
        continue                    # GLB has J1 as a tall socket on TOP; real build differs
    comp[n] = trimesh.util.concatenate(ms)
# stand-ins
import cadquery as cq, tempfile
_tmp = os.path.join(tempfile.gettempdir(), "qron0b_board.stl")
cq.exporters.export(P.pcb_board(), _tmp, tolerance=0.005)
board = trimesh.load(_tmp)                          # 35 x 35 x 1.6, R5 corners
coin = trimesh.creation.cylinder(radius=10.0, height=3.2, sections=96)
coin.apply_translation((0, 6.0, -2.0))             # CR2032 in BC-2001 (z -3.6..-0.4)
comp["CR2032 coin (stand-in)"] = coin
isp_bot = trimesh.creation.box(bounds=[[7.15, -13.73, -3.90], [14.77, -8.65, 0.0]])
comp["J1 allowed envelope below PCB (stand-in)"] = isp_bot
isp_top = trimesh.creation.box(bounds=[[7.15, -13.73, 1.6], [14.77, -8.65, 2.6]])
comp["J1 solder joints/pin stubs on top <=1.0 (stand-in)"] = isp_top
foam = trimesh.creation.box(bounds=[[-17.4, -17.4, P.Z_RIM_TOP], [17.4, 17.4, 0.0]])

def samples(m, n=6000):
    pts = m.sample(n)
    return np.vstack([pts, m.vertices])

from scipy.spatial import cKDTree
_trees = {}
def _tree(mesh):
    k = id(mesh)
    if k not in _trees:
        n = int(mesh.area / 0.0025)          # ~0.05 mm sample spacing
        pts, _ = trimesh.sample.sample_surface_even(mesh, n, radius=0.03, seed=2)
        _trees[k] = cKDTree(np.vstack([pts, mesh.vertices]))
    return _trees[k]

def clearance(points, mesh):
    """approx. min distance (+/-0.05) from points to mesh surface; negative = inside."""
    d, _ = _tree(mesh).query(points)
    inside = mesh.contains(points)
    d = np.where(inside, -d, d)
    i = np.argmin(d)
    return d[i], points[i]

log("\n== PCB part clearance to case parts (mm, negative = interference) ==")
case_like = {k: parts[k] for k in ["middle_case", "caseback", "glass", "pusher_stem", "pusher_cap"]}
worst = []
for cn, cm in comp.items():
    pts = samples(cm, 4000)
    row = []
    for pn, pm in case_like.items():
        c, where = clearance(pts, pm)
        row.append((c, pn, where))
    c, pn, where = min(row)
    worst.append((c, cn, pn))
    log(f"{cn:52s} min {c:6.3f} to {pn:12s} at {np.round(where, 2).tolist()}")
log("tightest:", sorted(worst)[:5])

log("\n== Vertical clearances (analytic, from the model) ==")
log(f"Y1 crystal top 4.60 -> Y1 relief ceiling {P.Z_Y1_CEIL}: {P.Z_Y1_CEIL - 4.6:.2f}")
log(f"SOIC top 3.35 -> general ceiling {P.Z_CEIL}: {P.Z_CEIL - 3.35:.2f}")
log(f"LED top 2.69 -> glass underside {P.Z_GLASS}: {P.Z_GLASS - 2.69:.2f}")
log(f"BC-2001 bottom -3.93 -> caseback floor {P.Z_BACK_FLOOR}: {-3.93 - P.Z_BACK_FLOOR:.2f}")
log(f"Cavity depth below PCB underside (to caseback floor): {-P.Z_BACK_FLOOR:.2f}")

log("\n== Interference volumes (manifold booleans, mm3) ==")
pairs = [("middle_case", "caseback"), ("middle_case", "glass"), ("middle_case", "pusher_stem"),
         ("middle_case", "pusher_cap"), ("pusher_stem", "pusher_cap"), ("caseback", "glass")]
for a, b in pairs:
    v = trimesh.boolean.intersection([parts[a], parts[b]], engine="manifold").volume
    log(f"{a:12s} x {b:12s}: {v:.4f}")
for pn in ["middle_case", "caseback"]:
    v = trimesh.boolean.intersection([parts[pn], board], engine="manifold").volume
    log(f"{pn:12s} x bare board (R5 corners): {v:.4f}")
# board with real 5 mm corners: lateral clearance in the pocket
log(f"board lateral clearance in pocket: {P.PCB_POCKET_HALF - P.PCB_W / 2:.2f} per side (corner R {P.PCB_POCKET_R} vs {P.PCB_R})")
vf = trimesh.boolean.intersection([parts["caseback"], foam], engine="manifold").volume
log(f"caseback rim inside foam layer (should be 0): {vf:.4f}")

log("\n== Pusher ==")
stem, cap = parts["pusher_stem"], parts["pusher_cap"]
log(f"rest: foot bottom z={stem.bounds[0, 2]:.3f}, plunger top {P.SW_TOP} -> gap {stem.bounds[0, 2] - P.SW_TOP:.3f}")
pressed = stem.copy(); pressed.apply_translation((0, 0, -P.PB_STROKE))
capp = cap.copy(); capp.apply_translation((0, 0, -P.PB_STROKE))
log(f"pressed to cap stop: foot bottom z={pressed.bounds[0, 2]:.3f} -> plunger pushed "
    f"{P.SW_TOP - pressed.bounds[0, 2]:.3f} (switch travel {P.SW_TRAVEL}; switch bottoms before the cap stop)")
sw = comp["SW_Tactile_SPST_NO_Straight_CK_PTS636Sx25SMTRLFS"]
body = sw.vertices[sw.vertices[:, 2] < 3.45]           # housing only (plunger excluded)
c, _ = clearance(pressed.sample(4000), trimesh.convex.convex_hull(body))
log(f"pressed stem to switch housing clearance: {c:.3f}")
v = trimesh.boolean.intersection([parts["middle_case"], pressed], engine="manifold").volume
log(f"pressed stem x middle case: {v:.4f} mm3;  cap x case at stop: "
    f"{trimesh.boolean.intersection([parts['middle_case'], capp], engine='manifold').volume:.4f}")
log(f"O-ring groove z at rest {P.PB_ORING_Z - P.PB_ORING_GROOVE_W/2:.2f}..{P.PB_ORING_Z + P.PB_ORING_GROOVE_W/2:.2f}, "
    f"pressed {P.PB_ORING_Z - P.PB_ORING_GROOVE_W/2 - P.PB_STROKE:.2f}..{P.PB_ORING_Z + P.PB_ORING_GROOVE_W/2 - P.PB_STROKE:.2f}; "
    f"bore spans {P.Z_FOOT_TOP:.2f}..{P.Z_TOP:.2f}")

log("\n== Minimum wall / floor thickness (inward rays) ==")
def thickness(m, n=40000, seed=1):
    pts, fi = trimesh.sample.sample_surface(m, n, seed=seed)
    nrm = m.face_normals[fi]
    origins = pts - nrm * 1e-3
    loc, ri, _ = m.ray.intersects_location(origins, -nrm, multiple_hits=False)
    d = np.full(len(pts), np.inf)
    d[ri] = np.linalg.norm(loc - origins[ri], axis=1)
    return pts, d
for pn in ["middle_case", "caseback"]:
    pts, d = thickness(parts[pn])
    ok = np.isfinite(d)
    order = np.argsort(d)
    log(f"{pn}: 0.1/1/5 % quantiles {np.round(np.percentile(d[ok], [0.1, 1, 5]), 3).tolist()}")
    shown = []
    for i in order[:4000]:
        p = pts[i]
        if d[i] > 1.6: break
        if any(np.linalg.norm(p - q) < 1.5 for q in shown): continue
        shown.append(p)
        log(f"   t={d[i]:.2f} at {np.round(p, 2).tolist()}")
        if len(shown) >= 14: break

log("\n== 3-axis accessibility (vertical rays from every up/down-facing triangle) ==")
for pn in ["middle_case", "caseback"]:
    m = parts[pn]
    nz = m.face_normals[:, 2]
    bad_area = 0.0; bad_pts = []
    for sign in (1, -1):                       # +1: faces seen from top, -1: from bottom
        sel = np.where(nz * sign > 0.1)[0]
        c = m.triangles_center[sel] + np.array([0, 0, sign * 1e-3])
        hit = m.ray.intersects_any(c, np.tile([0, 0, sign], (len(sel), 1)))
        tc = m.triangles_center[sel]
        in_bar = (np.abs(np.abs(tc[:, 0]) - P.BAR_X) < P.BAR_HOLE_D / 2 + 0.05) & \
                 (np.abs(tc[:, 2] - P.BAR_Z) < P.BAR_HOLE_D / 2 + 0.05)
        hit &= ~in_bar                         # spring-bar holes: side setups
        bad_area += m.area_faces[sel][hit].sum()
        bad_pts += tc[hit].tolist()
    log(f"{pn}: area not reachable straight from top or bottom = {bad_area:.3f} mm2"
        + (f" e.g. at {np.round(bad_pts[:3], 2).tolist()}" if bad_pts else ""))
log("(spring-bar holes are horizontal: drilled in two side setups, not counted above)")

log("\n== Dimensions / volumes ==")
mc, cb = parts["middle_case"], parts["caseback"]
allb = np.vstack([mc.bounds, cb.bounds, parts["pusher_cap"].bounds])
log(f"overall x {allb[:,0].min():.2f}..{allb[:,0].max():.2f} ({np.ptp(allb[:,0]):.2f}), "
    f"y {allb[:,1].min():.2f}..{allb[:,1].max():.2f} ({np.ptp(allb[:,1]):.2f}), "
    f"z {allb[:,2].min():.2f}..{allb[:,2].max():.2f} ({np.ptp(allb[:,2]):.2f}) incl. pusher cap")
log(f"case height without pusher: {mc.bounds[1,2] - cb.bounds[0,2]:.2f}")
rho = 2.70e-3   # g/mm3 6061
for pn, m in [("middle_case", mc), ("caseback", cb)]:
    stock = np.ceil(m.extents + np.array([3, 3, 2]))
    sv = np.prod(stock)
    log(f"{pn:12s} part {m.volume:7.0f} mm3 ({m.volume*rho:.1f} g), stock {stock.astype(int).tolist()} mm "
        f"= {sv:.0f} mm3, removed {sv - m.volume:.0f} mm3 ({100*(sv-m.volume)/sv:.0f} %)")

open(os.path.join(HERE, "check_report.txt"), "w").write("\n".join(rep) + "\n")
