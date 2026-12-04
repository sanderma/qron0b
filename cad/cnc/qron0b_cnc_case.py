#!/usr/bin/env python3
"""
qron0b CNC aluminium case - parametric CadQuery source.

Frame (same as the PCB CAD frame used in the repo notes):
  PCB underside z = 0, PCB top z = 1.6
  x = kicad_x - 151.5,  y = -(kicad_y - 107)    (PCB centre = origin)
  Strap runs along +/-x (lugs on the +/-x flanks), tact switch SW1 at (0, -11.5).

Parts written by this script (STEP + STL each, in the folder of this file):
  middle_case   6061-T6, CNC, 3-axis top + bottom setups, 2 side setups for lug holes
  caseback      6061-T6, CNC, 3-axis top + bottom setups
  pusher_stem   stainless 303/316L, turned
  pusher_cap    stainless 303/316L, turned
  glass         reference only: 1.0 mm flat mineral glass, custom cut rectangle
  assembly      all of the above in place (STEP only, for review)

Run:  python qron0b_cnc_case.py          (needs cadquery >= 2.4)
"""
import os
import cadquery as cq

OUT = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------
# PCB facts (from pcb/qron0b.kicad_pcb + pcb/qron0b.glb)
# ----------------------------------------------------------------------------
PCB_W = 35.0            # square board, 5 mm corner radii, no mounting holes
PCB_R = 5.0
PCB_T = 1.6
SW_XY = (0.0, -11.5)    # PTS636 plunger centre; plunger 2.6 x 1.2 mm, top z = 4.09
SW_TOP = 4.09
SW_TRAVEL = 0.25        # PTS636 nominal travel (C&K datasheet) - verify on your part

# ----------------------------------------------------------------------------
# Main heights
# ----------------------------------------------------------------------------
Z_TOP = 6.2             # top face of middle case (glass top flush with it)
GLASS_T = 1.0
Z_GLASS = Z_TOP - GLASS_T   # 5.2  glass underside / seat floor
Z_CEIL = 4.3            # general cavity ceiling (tallest part outside Y1/SW: SOIC 3.35)
Z_Y1_CEIL = 4.95        # local relief over crystal Y1 (top z = 4.6 -> 0.35 clearance)
Z_SPLIT = -0.8          # middle case bottom face = caseback sealing face
Z_BACK_FLOOR = -4.25    # caseback inner floor (BC-2001 bottom z = -3.93 -> 0.32 clearance)
BACK_FLOOR_T = 1.0
Z_BOTTOM = Z_BACK_FLOOR - BACK_FLOOR_T   # -5.25

# ----------------------------------------------------------------------------
# Outline
# ----------------------------------------------------------------------------
BODY_HALF = 20.5        # 41 x 41 mm body
BODY_R = 6.0
TOP_CHAMFER = 0.6
BOT_CHAMFER = 0.6

LUG_INNER = 11.0        # half of 22.0 mm strap width
LUG_W = 3.8             # lug thickness in y
LUG_X_END = 24.8        # lug tip
LUG_TOP = 5.4           # lug top face (below case top for a slimmer look)
LUG_TIP_R = 0.6           # keep >= 0.5 mm metal around the bar hole at the lug faces
LUG_ROOT_R = 1.0        # concave fillet lug/body (vertical edge)
BAR_X = 23.0            # spring bar axis x
BAR_Z = 3.4             # spring bar axis z
BAR_HOLE_D = 1.1        # for 1.5 mm bars with 0.8 (or up to 1.0) mm tips; through each lug

# ----------------------------------------------------------------------------
# Internal pockets
# ----------------------------------------------------------------------------
PCB_POCKET_HALF = 17.75     # 35.5 mm pocket for a 35.0 +/-0.2 mm routed board
PCB_POCKET_R = 5.25
# cavity above the PCB (asymmetric: R2..R5 pads reach x = -16.6, C4 pad y = -16.4)
CAV_X0, CAV_X1 = -16.6, 16.45
CAV_Y0, CAV_Y1 = -16.8, 16.4
CAV_R = 4.0
# extra relief for the solder fillets of R2..R5 on the -x edge
R_RELIEF = (-17.1, -15.9, -5.6, 8.6)        # x0, x1, y0, y1
# crystal Y1 relief (Y1 above z=4.0: x 13.4..15.6, y 4.4..11.8, top 4.6; leads to y 14.4 stay below z 3.0)
Y1_RELIEF = (12.4, CAV_X1, 3.8, 12.4)    # must stay inside the cavity outline (no undercut)
Y1_RELIEF_R = 1.0

# ----------------------------------------------------------------------------
# Window (rectangular custom-cut flat mineral glass, see README for why)
# ----------------------------------------------------------------------------
# LED bodies (D1..D16, 1206) span x +/-10.61, y +/-6.80
APERTURE = (22.0, 14.4)     # visible opening
APERTURE_R = 1.0
GLASS = (23.6, 16.0)        # glass size, 1.0 thick, corner radius below
GLASS_R = 1.5
SEAT_CLR = 0.1              # seat = glass + 0.1
SEAT = (GLASS[0] + SEAT_CLR, GLASS[1] + SEAT_CLR)
SEAT_R = GLASS_R + SEAT_CLR / 2

# ----------------------------------------------------------------------------
# Pusher (vertical, coaxial with SW1)
# ----------------------------------------------------------------------------
PB_BORE_D = 2.5             # H8 reamed
PB_CBORE_D = 3.6            # spot face for the stem foot (outward stop)
PB_FOOT_D = 3.4
PB_FOOT_T = 0.3
PB_GAP = 0.05               # foot to plunger at rest
PB_STROKE = 0.45            # cap underside to case top at rest (overload stop; the switch
                            # bottoms first: 0.40 push vs 0.25 travel, see README)
Z_FOOT_BOT = SW_TOP + PB_GAP            # 4.14
Z_FOOT_TOP = Z_FOOT_BOT + PB_FOOT_T     # 4.44 (= spot-face ceiling)
PB_ORING_GROOVE_D = 1.55    # O-ring 1.5 x 0.6 mm -> ~21 % squeeze in a 2.5 bore
PB_ORING_GROOVE_W = 0.8
PB_ORING_Z = 5.35           # groove centre at rest
PB_PIN_D = 1.5              # cap is pressed/glued on this pin
PB_CAP_D = 3.6
PB_CAP_T = 0.8
Z_CAP_BOT = Z_TOP + PB_STROKE           # 6.65

# ----------------------------------------------------------------------------
# Caseback
# ----------------------------------------------------------------------------
RIM_OUT_HALF = 17.6         # spigot / pressure rim (0.15 radial clearance in pocket)
RIM_OUT_R = 5.1
RIM_IN_HALF = 16.4          # BC-2001 spans x +/-15.25, y -4..15.8
RIM_IN_R = 3.5 
FOAM_T = 0.5                # foam ring between rim and PCB underside
Z_RIM_TOP = -0.35           # foam compressed 0.5 -> 0.35
GROOVE_IN_HALF = 18.45      # caseback O-ring face groove
GROOVE_W = 1.35
GROOVE_D = 0.75             # O-ring CS 1.0 -> 25 % squeeze, ~78 % fill
GROOVE_IN_R = PCB_POCKET_R + (GROOVE_IN_HALF - PCB_POCKET_HALF)
SCREW_XY = (21.3, 12.9)     # 4x M1.6 x 4 ISO 4762 A2, from the caseback, into lug roots
SCREW_CLR_D = 1.8
TAP_DRILL_D = 1.25
TAP_DEPTH = 2.8             # full thread depth from Z_SPLIT
DRILL_DEPTH = 3.2
EAR_Z = -2.3                # caseback ear underside (ear 1.5 thick)
EAR_X1 = 22.9


def rrect(w, h, r, cx=0.0, cy=0.0):
    """Rounded-rectangle wire on XY (sketch helper)."""
    return cq.Sketch().push([(cx, cy)]).rect(w, h).vertices().fillet(r)


def prism_rr(x0, x1, y0, y1, r, z0, z1):
    w, h = x1 - x0, y1 - y0
    return (cq.Workplane("XY").workplane(offset=z0)
            .center((x0 + x1) / 2, (y0 + y1) / 2)
            .sketch().rect(w, h).vertices().fillet(r).finalize()
            .extrude(z1 - z0))


def cyl(d, x, y, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def outline_body(z0, z1):
    return prism_rr(-BODY_HALF, BODY_HALF, -BODY_HALF, BODY_HALF, BODY_R, z0, z1)


def lug(sx, sy, z0, z1, x_end):
    """One lug block (2.5D) incl. tip radius; sx, sy = +/-1."""
    x0, x1 = BODY_HALF - 1.0, x_end
    y0, y1 = LUG_INNER, LUG_INNER + LUG_W
    b = (cq.Workplane("XY").workplane(offset=z0)
         .center((x0 + x1) / 2, (y0 + y1) / 2).rect(x1 - x0, y1 - y0).extrude(z1 - z0))
    b = b.edges("|Z").edges(">X").fillet(LUG_TIP_R)
    return b.mirror("YZ") if sx < 0 else b, sy


def place_lug(b, sy):
    return b.mirror("XZ") if sy < 0 else b


def lugs(z0, z1, x_end):
    out = None
    for sx in (1, -1):
        for sy in (1, -1):
            b, _ = lug(sx, sy, z0, z1, x_end)
            b = place_lug(b, sy)
            out = b if out is None else out.union(b)
    return out


def root_fillet(solid):
    """Concave vertical fillets where lugs meet the body flank (skips tangent seams)."""
    edges = [e for e in solid.edges("|Z").vals()
             if abs(abs(e.Center().x) - BODY_HALF) < 0.05
             and min(abs(abs(e.Center().y) - LUG_INNER), abs(abs(e.Center().y) - LUG_INNER - LUG_W)) < 0.05]
    try:
        return solid.newObject(edges).fillet(LUG_ROOT_R)
    except Exception as e:      # keep the build going; reported in console
        print("root fillet skipped:", e)
        return solid


def outline_with_lugs(z0, z1, x_end):
    """Body + 4 lugs, 2.5D, with lug-root fillets; built tall then cut to z0..z1."""
    tall = outline_body(-20, 20).union(lugs(-20, 20, x_end))
    tall = root_fillet(tall)
    box = cq.Workplane("XY").workplane(offset=z0).rect(80, 80).extrude(z1 - z0)
    return tall.intersect(box)


# ============================================================================
# Middle case
# ============================================================================
def middle_case():
    body = outline_body(Z_SPLIT, Z_TOP)
    body = body.faces(">Z").edges().chamfer(TOP_CHAMFER)
    body = body.union(outline_with_lugs(Z_SPLIT, LUG_TOP, LUG_X_END))

    cuts = []
    # --- top setup -------------------------------------------------------
    cuts.append(prism_rr(-SEAT[0] / 2, SEAT[0] / 2, -SEAT[1] / 2, SEAT[1] / 2, SEAT_R,
                         Z_GLASS, Z_TOP + 1))
    cuts.append(prism_rr(-APERTURE[0] / 2, APERTURE[0] / 2, -APERTURE[1] / 2, APERTURE[1] / 2,
                         APERTURE_R, Z_CEIL - 0.5, Z_GLASS + 0.01))
    cuts.append(cyl(PB_BORE_D, *SW_XY, Z_FOOT_TOP - 0.01, Z_TOP + 1))
    # --- bottom setup ----------------------------------------------------
    cuts.append(prism_rr(-PCB_POCKET_HALF, PCB_POCKET_HALF, -PCB_POCKET_HALF, PCB_POCKET_HALF,
                         PCB_POCKET_R, Z_SPLIT - 1, PCB_T))
    cuts.append(prism_rr(CAV_X0, CAV_X1, CAV_Y0, CAV_Y1, CAV_R, PCB_T - 0.01, Z_CEIL))
    cuts.append(prism_rr(*R_RELIEF, 0.5, PCB_T - 0.01, Z_CEIL))
    cuts.append(prism_rr(*Y1_RELIEF, Y1_RELIEF_R, Z_CEIL - 0.01, Z_Y1_CEIL))
    cuts.append(cyl(PB_CBORE_D, *SW_XY, Z_CEIL - 0.01, Z_FOOT_TOP))
    for sx in (1, -1):
        for sy in (1, -1):
            x, y = sx * SCREW_XY[0], sy * SCREW_XY[1]
            cuts.append(cyl(TAP_DRILL_D, x, y, Z_SPLIT - 1, Z_SPLIT + DRILL_DEPTH))
            # 118 deg drill point
            cuts.append(cq.Workplane("XY").workplane(offset=Z_SPLIT + DRILL_DEPTH).center(x, y)
                        .circle(TAP_DRILL_D / 2).workplane(offset=TAP_DRILL_D / 2 / 1.664)
                        .circle(0.01).loft())
    # --- side setups: spring-bar holes, through each lug -----------------
    for sx in (1, -1):
        for sy in (1, -1):
            y0 = sy * (LUG_INNER - 0.5)
            h = (cq.Workplane("XZ", origin=(sx * BAR_X, 0, BAR_Z)).circle(BAR_HOLE_D / 2)
                 .extrude(-(LUG_W + 1.0)))                    # along +y
            h = h.translate((0, LUG_INNER - 0.5, 0))
            if sy < 0:
                h = h.mirror("XZ")
            cuts.append(h)
    for c in cuts:
        body = body.cut(c)
    return body


# ============================================================================
# Caseback
# ============================================================================
def caseback():
    cb = outline_body(Z_BOTTOM, Z_SPLIT)
    cb = cb.faces("<Z").edges().chamfer(BOT_CHAMFER)
    cb = cb.union(outline_with_lugs(EAR_Z, Z_SPLIT, EAR_X1))
    # pressure rim / spigot
    rim = prism_rr(-RIM_OUT_HALF, RIM_OUT_HALF, -RIM_OUT_HALF, RIM_OUT_HALF, RIM_OUT_R,
                   Z_SPLIT - 0.01, Z_RIM_TOP)
    cb = cb.union(rim)
    # dish for battery holder / battery / ISP stubs
    cb = cb.cut(prism_rr(-RIM_IN_HALF, RIM_IN_HALF, -RIM_IN_HALF, RIM_IN_HALF, RIM_IN_R,
                         Z_BACK_FLOOR, Z_RIM_TOP + 1))
    # O-ring face groove
    g_out = prism_rr(-(GROOVE_IN_HALF + GROOVE_W), GROOVE_IN_HALF + GROOVE_W,
                     -(GROOVE_IN_HALF + GROOVE_W), GROOVE_IN_HALF + GROOVE_W,
                     GROOVE_IN_R + GROOVE_W, Z_SPLIT - GROOVE_D, Z_SPLIT + 0.01)
    g_in = prism_rr(-GROOVE_IN_HALF, GROOVE_IN_HALF, -GROOVE_IN_HALF, GROOVE_IN_HALF,
                    GROOVE_IN_R, Z_SPLIT - GROOVE_D - 0.1, Z_SPLIT + 0.1)
    cb = cb.cut(g_out.cut(g_in))
    # screw clearance holes
    for sx in (1, -1):
        for sy in (1, -1):
            cb = cb.cut(cyl(SCREW_CLR_D, sx * SCREW_XY[0], sy * SCREW_XY[1], EAR_Z - 1, Z_SPLIT + 1))
    return cb


# ============================================================================
# Pusher (stainless, turned) and glass
# ============================================================================
def pusher_stem():
    x, y = SW_XY
    foot = cyl(PB_FOOT_D, x, y, Z_FOOT_BOT, Z_FOOT_TOP)
    shaft = cyl(PB_BORE_D - 0.02, x, y, Z_FOOT_TOP - 0.01, Z_CAP_BOT)
    pin = cyl(PB_PIN_D, x, y, Z_CAP_BOT - 0.01, Z_CAP_BOT + PB_CAP_T - 0.1)
    s = foot.union(shaft).union(pin)
    groove = (cyl(PB_BORE_D + 1, x, y, PB_ORING_Z - PB_ORING_GROOVE_W / 2, PB_ORING_Z + PB_ORING_GROOVE_W / 2)
              .cut(cyl(PB_ORING_GROOVE_D, x, y, PB_ORING_Z - 1, PB_ORING_Z + 1)))
    return s.cut(groove)


def pusher_cap():
    x, y = SW_XY
    c = cyl(PB_CAP_D, x, y, Z_CAP_BOT, Z_CAP_BOT + PB_CAP_T)
    c = c.faces(">Z").edges().fillet(0.3)
    return c.cut(cyl(PB_PIN_D, x, y, Z_CAP_BOT - 0.1, Z_CAP_BOT + PB_CAP_T - 0.1))


def glass():
    return prism_rr(-GLASS[0] / 2, GLASS[0] / 2, -GLASS[1] / 2, GLASS[1] / 2, GLASS_R,
                    Z_GLASS, Z_TOP)


def pcb_board():
    """Bare board envelope for checks/renders (not a deliverable)."""
    return prism_rr(-PCB_W / 2, PCB_W / 2, -PCB_W / 2, PCB_W / 2, PCB_R, 0.0, PCB_T)


def foam_ring():
    r = prism_rr(-17.4, 17.4, -17.4, 17.4, 4.9, Z_RIM_TOP, 0.0)
    return r.cut(prism_rr(-16.5, 16.5, -16.5, 16.5, 4.0, Z_RIM_TOP - 1, 1))


def build():
    return {
        "middle_case": middle_case(),
        "caseback": caseback(),
        "pusher_stem": pusher_stem(),
        "pusher_cap": pusher_cap(),
        "glass": glass(),
    }


def export(parts):
    for name, wp in parts.items():
        cq.exporters.export(wp, os.path.join(OUT, f"qron0b_{name}.step"))
        cq.exporters.export(wp, os.path.join(OUT, f"qron0b_{name}.stl"),
                            tolerance=0.01, angularTolerance=0.1)
    asm = cq.Assembly(name="qron0b_cnc")
    colors = {"middle_case": (0.75, 0.75, 0.78), "caseback": (0.6, 0.6, 0.65),
              "pusher_stem": (0.9, 0.9, 0.9), "pusher_cap": (0.9, 0.9, 0.9),
              "glass": (0.6, 0.8, 1.0, 0.4)}
    for name, wp in parts.items():
        asm.add(wp, name=name, color=cq.Color(*colors[name]))
    asm.add(pcb_board(), name="pcb_reference", color=cq.Color(0.1, 0.3, 0.7))
    asm.save(os.path.join(OUT, "qron0b_assembly.step"))


if __name__ == "__main__":
    p = build()
    for n, wp in p.items():
        s = wp.val()
        bb = s.BoundingBox()
        print(f"{n:12s} valid={s.isValid()} vol={s.Volume():9.1f} mm3  "
              f"bbox x[{bb.xmin:.2f},{bb.xmax:.2f}] y[{bb.ymin:.2f},{bb.ymax:.2f}] z[{bb.zmin:.2f},{bb.zmax:.2f}]")
    export(p)
