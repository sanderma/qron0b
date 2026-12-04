#!/usr/bin/env python3
"""Section views + exploded 3D view of the qron0b CNC case (matplotlib, no GPU needed).
Writes qron0b_sections.png and qron0b_exploded.png next to this file."""
import os, re, sys, collections
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qron0b_cnc_case as P

parts = {n: trimesh.load(os.path.join(HERE, f"qron0b_{n}.stl"))
         for n in ["middle_case", "caseback", "pusher_stem", "pusher_cap", "glass"]}
COL = {"middle_case": "#a9adb3", "caseback": "#7d838c", "pusher_stem": "#d9d9d9",
       "pusher_cap": "#d9d9d9", "glass": "#9fd0ff"}

sc = trimesh.load(os.path.join(HERE, "..", "..", "pcb", "qron0b.glb"))
T = np.array([[1000, 0, 0, 0], [0, 0, -1000, 0], [0, 1000, 0, 0], [0, 0, 0, 1]], float)
groups = collections.defaultdict(list)
for g in sc.dump(concatenate=False):
    n = re.sub(r"_\d+$", "", g.metadata.get("name", ""))
    if n.startswith("qneo_") or "PinSocket" in n:
        continue
    g = g.copy(); g.apply_transform(T); groups[n].append(g)
comps = trimesh.util.concatenate([m for ms in groups.values() for m in ms])
board = trimesh.creation.box(bounds=[[-17.5, -17.5, 0], [17.5, 17.5, 1.6]])
coin = trimesh.creation.cylinder(radius=10, height=3.2, sections=64); coin.apply_translation((0, 6, -2))

def plane(axis, val):
    if axis == "x":   # section normal x, show (y, z)
        return (val, 0, 0), (1, 0, 0), np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float)
    return (0, val, 0), (0, 1, 0), np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)

def draw_solid(ax, mesh, axis, val, color, alpha=1.0):
    o, n, M = plane(axis, val)
    s = mesh.section(plane_origin=o, plane_normal=n)
    if s is None: return
    p2, _ = s.to_planar(to_2D=M, check=False)
    for poly in p2.polygons_full:
        verts, codes = [], []
        for ring in [poly.exterior] + list(poly.interiors):
            c = np.asarray(ring.coords)
            verts += c.tolist(); codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), fc=color, ec="k", lw=0.4, alpha=alpha))

def draw_lines(ax, mesh, axis, val, color, lw=0.6):
    o, n, M = plane(axis, val)
    s = mesh.section(plane_origin=o, plane_normal=n)
    if s is None: return
    for d in s.discrete:
        q = trimesh.transform_points(d, M)
        ax.plot(q[:, 0], q[:, 1], color=color, lw=lw)

def section(ax, axis, val, title, xlim, ylim, notes=()):
    draw_solid(ax, board, axis, val, "#2e7d32", 0.8)
    draw_solid(ax, coin, axis, val, "#e0c060", 0.5)
    draw_lines(ax, comps, axis, val, "#c62828")
    for n, m in parts.items():
        draw_solid(ax, m, axis, val, COL[n], 0.55 if n == "glass" else 1.0)
    ax.set_title(title, fontsize=9); ax.set_aspect("equal"); ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.grid(True, lw=0.3, alpha=0.5); ax.tick_params(labelsize=7)
    for (x, y, t) in notes:
        ax.annotate(t, (x, y), fontsize=6.5, color="#1a237e")

fig, axs = plt.subplots(4, 1, figsize=(11, 15))
section(axs[0], "x", 0.0, "Section A: plane x = 0 (through pusher / SW1), looking +x  [mm]",
        (-22, 22), (-6.5, 8.5),
        [(-14, 7.7, "pusher cap + stem, O-ring 1.5x0.6"), (-6, 6.6, "glass 1.0 in 0.1 seat, UV glue on 0.85 shelf"),
         (-21, -6.2, "caseback: rim + foam presses PCB to ledge; O-ring 43x1 face seal"), (3, -3.3, "CR2032 (stand-in)")])
section(axs[1], "y", 14.25, "Section B: plane y = 14.25 (through crystal Y1 and U1/U2), looking +y",
        (-26, 26), (-6.5, 8.5), [(11, 5.4, "Y1 relief 4.95"), (-24.5, 6.8, "lug top 5.4")])
section(axs[2], "y", P.SCREW_XY[1], f"Section C: plane y = {P.SCREW_XY[1]} (caseback screws M1.6x4, lugs)",
        (-26, 26), (-6.5, 8.5), [(20.4, -4.9, "M1.6 tapped 2.8 deep")])
section(axs[3], "y", 12.4, "Section D: plane y = 12.4 (spring-bar holes 1.1 at x=+/-23.0, z=3.4)",
        (-26, 26), (-6.5, 8.5))
fig.text(0.01, 0.005, "grey = 6061 middle case, dark grey = caseback, light = stainless pusher, blue = glass, "
         "green = PCB, red = PCB part outlines from pcb/qron0b.glb (J1 socket omitted), yellow = CR2032 stand-in",
         fontsize=7)
fig.tight_layout(rect=(0, 0.01, 1, 1))
fig.savefig(os.path.join(HERE, "qron0b_sections.png"), dpi=150)

# ---------------------------------------------------------------- top / bottom views
fig, axs = plt.subplots(1, 2, figsize=(13, 6.5))
for ax, (title, z, parts_on) in zip(axs, [("Top view (section at z = 4.0 + top outline)", 4.0, ["middle_case"]),
                                          ("Caseback from inside (section at z = -1.2)", -1.2, ["caseback"])]):
    for n in parts_on:
        m = parts[n]
        s = m.section(plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
        p2, _ = s.to_planar(to_2D=np.eye(4), check=False)
        for poly in p2.polygons_full:
            verts, codes = [], []
            for ring in [poly.exterior] + list(poly.interiors):
                c = np.asarray(ring.coords); verts += c.tolist()
                codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(verts, codes), fc=COL[n], ec="k", lw=0.5))
    v = comps.vertices
    sel = v[:, 2] > 1.5 if z > 0 else v[:, 2] < 0
    ax.plot(v[sel, 0], v[sel, 1], ",", color="#c62828", alpha=0.3)
    if z > 0:
        g = parts["glass"].bounds
        ax.add_patch(plt.Rectangle(g[0, :2], *(g[1, :2] - g[0, :2]), fill=False, ec="b", lw=0.8, ls="--"))
        ax.plot(*P.SW_XY, "o", ms=8, mfc="none", mec="b")
    ax.set_aspect("equal"); ax.set_xlim(-26, 26); ax.set_ylim(-22, 22); ax.set_title(title, fontsize=9)
    ax.grid(True, lw=0.3, alpha=0.5)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "qron0b_plan_views.png"), dpi=140)

# ---------------------------------------------------------------- exploded 3D (z-buffer)
def render(items, fname, view=(0.55, -0.75, 0.62), W=1400, H=1250, title=""):
    """Tiny orthographic flat-shaded z-buffer renderer (no OpenGL needed)."""
    d = np.array(view, float); d /= np.linalg.norm(d)            # towards the camera
    up = np.array([0, 0, 1.0]); r = np.cross(up, d); r /= np.linalg.norm(r); u = np.cross(d, r)
    R = np.vstack([r, u, d])
    light = np.array([0.3, -0.5, 0.8]); light /= np.linalg.norm(light)
    allv = np.vstack([(m.vertices + off) @ R.T for m, c, off in items])
    lo, hi = allv[:, :2].min(0), allv[:, :2].max(0)
    sc_ = 0.92 * min(W / (hi[0] - lo[0]), H / (hi[1] - lo[1]))
    ctr = (lo + hi) / 2
    zb = np.full((H, W), -np.inf); img = np.ones((H, W, 3))
    for m, color, off in items:
        v = (m.vertices + off) @ R.T
        px = (v[:, 0] - ctr[0]) * sc_ + W / 2; py = H / 2 - (v[:, 1] - ctr[1]) * sc_
        nrm = m.face_normals
        shade = 0.30 + 0.55 * np.clip(nrm @ light, 0, 1) + 0.15 * np.clip(nrm @ d, 0, 1)
        base = np.array(matplotlib.colors.to_rgb(color))
        for fi, f in enumerate(m.faces):
            if nrm[fi] @ d <= 0: continue                            # back-face cull
            x, y, z = px[f], py[f], v[f, 2]
            x0, x1 = int(max(np.floor(x.min()), 0)), int(min(np.ceil(x.max()), W - 1))
            y0, y1 = int(max(np.floor(y.min()), 0)), int(min(np.ceil(y.max()), H - 1))
            if x1 < x0 or y1 < y0: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(den) < 1e-12: continue
            a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
            b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
            c = 1 - a - b
            inside = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
            if not inside.any(): continue
            zz = a * z[0] + b * z[1] + c * z[2]
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            upd = inside & (zz > sub)
            sub[upd] = zz[upd]
            img[y0:y1 + 1, x0:x1 + 1][upd] = base * shade[fi]
    # simple silhouette/crease darkening from depth discontinuities
    zf = np.where(np.isfinite(zb), zb, zb[np.isfinite(zb)].min() - 5)
    edge = (np.abs(np.diff(zf, axis=0, prepend=zf[:1])) > 0.6) | (np.abs(np.diff(zf, axis=1, prepend=zf[:, :1])) > 0.6)
    img[edge] *= 0.35
    fig = plt.figure(figsize=(W / 140, H / 140), dpi=140)
    ax = fig.add_axes([0, 0, 1, 1]); ax.imshow(np.clip(img, 0, 1)); ax.set_axis_off()
    ax.text(10, 30, title, fontsize=11)
    fig.savefig(os.path.join(HERE, fname), dpi=140); plt.close(fig)

z0 = np.zeros(3)
render([(parts["caseback"], COL["caseback"], np.array([0, 0, -16.0])),
        (board, "#2e7d32", np.array([0, 0, -6.0])),
        (comps, "#c0392b", np.array([0, 0, -6.0])),
        (parts["middle_case"], COL["middle_case"], np.array([0, 0, 6.0])),
        (parts["pusher_stem"], "#e8e8e8", np.array([0, 0, 12.0])),
        (parts["pusher_cap"], "#f4f4f4", np.array([0, 0, 15.0])),
        (parts["glass"], COL["glass"], np.array([0, 0, 16.0]))],
       "qron0b_exploded.png", title="qron0b CNC case - exploded: caseback, PCB (from pcb/qron0b.glb), middle case, pusher, glass")
render([(parts["middle_case"], COL["middle_case"], z0), (parts["caseback"], COL["caseback"], z0),
        (parts["pusher_stem"], "#e8e8e8", z0), (parts["pusher_cap"], "#f4f4f4", z0),
        (parts["glass"], COL["glass"], z0), (comps, "#c0392b", z0)],
       "qron0b_assembled.png", W=1400, H=900, title="qron0b CNC case - assembled (glass drawn opaque)")
render([(parts["middle_case"], COL["middle_case"], z0), (parts["caseback"], COL["caseback"], z0)],
       "qron0b_back.png", view=(0.5, -0.6, -0.65), W=1400, H=900, title="qron0b CNC case - caseback side (4x M1.6 in the lug roots)")
print("ok")
