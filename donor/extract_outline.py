#!/usr/bin/env python3
"""Extract the Casio module 593 (F-91W / A158WA) board interface from the
Pluto KiCad board file and write it as DXF and SVG.

Source data: Pluto f-91w.kicad_pcb (GPL-3, carrotIndustries/pluto).
The output is a measurement aid for step 1 (specification). See
donor/DESIGN.md, section "Licence", before you copy it into a new board.

Usage (run it with a Python that has ezdxf; use -I for isolation):
    python -I extract_outline.py PATH/f-91w.kicad_pcb OUT_DIR

Coordinates in the output:
    origin = centre of the outline bounding box
    +X = right, +Y = up (12 o'clock), seen from the front (glass side).
    Pluto's F.Cu side faces the glass, so no mirror is needed.
    Units: mm.
"""
import math
import sys
from pathlib import Path


# ---------- minimal S-expression parser ----------
def tokenize(text):
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in "()":
            yield c
            i += 1
        elif c.isspace():
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while text[j] != '"':
                if text[j] == "\\":
                    j += 1
                buf.append(text[j])
                j += 1
            yield ("str", "".join(buf))
            i = j + 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()":
                j += 1
            yield text[i:j]
            i = j


def parse(text):
    stack = [[]]
    for tok in tokenize(text):
        if tok == "(":
            stack.append([])
        elif tok == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(tok[1] if isinstance(tok, tuple) else tok)
    return stack[0][0]


def children(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def child(node, name):
    found = children(node, name)
    return found[0] if found else None


def xy(node):
    return float(node[1]), float(node[2])


# ---------- extraction ----------
def extract(board):
    edges, drawings = [], []
    for kind in ("gr_line",):
        for g in children(board, kind):
            layer = child(g, "layer")[1]
            seg = (xy(child(g, "start")), xy(child(g, "end")))
            if layer == "Edge.Cuts":
                edges.append(seg)
            elif layer == "Dwgs.User":
                drawings.append(seg)

    pads = []
    for m in children(board, "module"):
        at = child(m, "at")
        mx, my = float(at[1]), float(at[2])
        rot = float(at[3]) if len(at) > 3 else 0.0
        ref = next(t[2] for t in children(m, "fp_text") if t[1] == "reference")
        for p in children(m, "pad"):
            pat = child(p, "at")
            px, py = float(pat[1]), float(pat[2])
            # KiCad 4: y down, rotation counter-clockwise on screen
            a = math.radians(rot)
            gx = mx + px * math.cos(a) + py * math.sin(a)
            gy = my - px * math.sin(a) + py * math.cos(a)
            size = child(p, "size")
            drill = child(p, "drill")
            net = child(p, "net")
            pads.append({
                "ref": ref, "pad": p[1], "kind": p[2], "shape": p[3],
                "x": gx, "y": gy,
                "w": float(size[1]), "h": float(size[2]),
                "drill": float(drill[1]) if drill else None,
                "net": net[2] if net else "",
                "rot": rot,
            })

    zones = []
    for z in children(board, "zone"):
        layer = child(z, "layer")[1]
        net = child(z, "net_name")[1] if child(z, "net_name") else ""
        pts = [xy(q) for q in child(child(z, "polygon"), "pts")[1:]]
        zones.append({"layer": layer, "net": net, "pts": pts})
    return edges, drawings, pads, zones


def chain(segments, tol=0.01):
    """Join loose line segments into closed polylines."""
    segs = [s for s in segments if math.dist(*s) > 1e-4]
    loops = []
    while segs:
        a, b = segs.pop()
        loop = [a, b]
        grown = True
        while grown:
            grown = False
            for i, (p, q) in enumerate(segs):
                if math.dist(p, loop[-1]) < tol:
                    loop.append(q)
                elif math.dist(q, loop[-1]) < tol:
                    loop.append(p)
                else:
                    continue
                segs.pop(i)
                grown = True
                break
        loops.append(loop)
    return loops


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    board = parse(src.read_text())
    edges, drawings, pads, zones = extract(board)

    loops = chain(edges)
    outer = max(loops, key=lambda l: len(l))
    xs = [p[0] for p in outer]
    ys = [p[1] for p in outer]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2

    def t(p):  # KiCad (y down) -> front view, origin at centre, y up
        return (round(p[0] - cx, 4), round(-(p[1] - cy), 4))

    loops_t = [[t(p) for p in l] for l in loops]
    draw_t = [(t(a), t(b)) for a, b in drawings]

    # Interface pads: everything that is not an LCD, IC or passive pad.
    iface = [p for p in pads if p["ref"].startswith(("P", "MH"))]
    lcd = [p for p in pads if p["ref"] == "U2"]
    # Back-side contacts = B.Cu zones that have a solder-mask opening.
    def bbox(pts):
        return (min(q[0] for q in pts), min(q[1] for q in pts),
                max(q[0] for q in pts), max(q[1] for q in pts))
    masks = [bbox(z["pts"]) for z in zones if z["layer"] == "B.Mask"]

    def opened(z):
        x0, y0, x1, y1 = bbox(z["pts"])
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        return any(a <= mx <= c and b <= my <= d for a, b, c, d in masks)
    back = [z for z in zones if z["layer"] == "B.Cu" and opened(z)]
    for p in pads:
        if p["net"].startswith("Net-("):
            p["net"] = "MCU/aux"

    # ----- report -----
    print(f"outline bbox (KiCad): x {min(xs):.3f}..{max(xs):.3f}  "
          f"y {min(ys):.3f}..{max(ys):.3f}")
    print(f"size: {max(xs)-min(xs):.3f} x {max(ys)-min(ys):.3f} mm, "
          f"centre (KiCad) {cx:.3f}, {cy:.3f}")
    print(f"closed loops: {len(loops)} "
          f"(points per loop: {[len(l) for l in loops]})")
    for i, l in enumerate(loops_t):
        print(f"loop {i}:")
        for p in l:
            print(f"   {p[0]:8.3f} {p[1]:8.3f}")
    print("\ninterface pads (front view, mm from centre):")
    for p in sorted(iface, key=lambda p: p["ref"]):
        x, y = t((p["x"], p["y"]))
        d = f" drill {p['drill']}" if p["drill"] else ""
        print(f"  {p['ref']:4} {p['kind']:13} {p['shape']:6} "
              f"{p['w']:.2f}x{p['h']:.2f}{d}  at ({x:7.3f},{y:7.3f})  "
              f"net {p['net']}")
    lx = [t((p["x"], p["y"])) for p in lcd]
    print(f"\nLCD zebra pads U2: {len(lcd)} pads, x {lx[0][0]:.3f}..{lx[-1][0]:.3f}"
          f", y {lx[0][1]:.3f}, pitch {abs(lx[1][0]-lx[0][0]):.3f}")
    print("\nback-side exposed copper (B.Cu zone with B.Mask opening):")
    for z in back:
        pts = [t(p) for p in z["pts"]]
        zx = [p[0] for p in pts]
        zy = [p[1] for p in pts]
        print(f"  {z['net']:6} x {min(zx):7.3f}..{max(zx):7.3f}  "
              f"y {min(zy):7.3f}..{max(zy):7.3f}")

    # ----- DXF -----
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    for name, color in (("OUTLINE", 7), ("BUTTON", 1), ("BATT_NEG", 5),
                        ("BATT_POS", 6), ("HOLE", 3), ("LCD_PADS", 4),
                        ("BUZZER", 2), ("OTHER_PAD", 8), ("PLUTO_DWGS", 9)):
        doc.layers.add(name, color=color)
    msp = doc.modelspace()
    for l in loops_t:
        msp.add_lwpolyline(l, close=True, dxfattribs={"layer": "OUTLINE"})
    for a, b in draw_t:
        msp.add_line(a, b, dxfattribs={"layer": "PLUTO_DWGS"})

    def layer_of(p):
        if p["net"].startswith("/B_"):
            return "BUTTON"
        if p["ref"].startswith("MH"):
            return "HOLE"
        if p["net"] == "VCC":
            return "BATT_POS"
        if p["net"] == "/BUZ":
            return "BUZZER"
        return "OTHER_PAD"

    svg_items = []
    for p in iface:
        c = t((p["x"], p["y"]))
        lay = layer_of(p)
        if p["shape"] == "circle":
            msp.add_circle(c, p["w"] / 2, dxfattribs={"layer": lay})
            if p["drill"]:
                msp.add_circle(c, p["drill"] / 2, dxfattribs={"layer": lay})
        else:
            w, h = p["w"], p["h"]
            r = [(c[0]-w/2, c[1]-h/2), (c[0]+w/2, c[1]-h/2),
                 (c[0]+w/2, c[1]+h/2), (c[0]-w/2, c[1]+h/2)]
            msp.add_lwpolyline(r, close=True, dxfattribs={"layer": lay})
        msp.add_text(p["ref"], height=0.5,
                     dxfattribs={"layer": lay}).set_placement(
                         (c[0] + 0.7, c[1] + 0.7))
        svg_items.append((lay, p, c))
    for p in lcd:
        c = t((p["x"], p["y"]))
        w, h = p["w"], p["h"]
        r = [(c[0]-w/2, c[1]-h/2), (c[0]+w/2, c[1]-h/2),
             (c[0]+w/2, c[1]+h/2), (c[0]-w/2, c[1]+h/2)]
        msp.add_lwpolyline(r, close=True, dxfattribs={"layer": "LCD_PADS"})
    zone_layer = {"GND": "BATT_NEG", "VCC": "BATT_POS", "/BUZ": "BUZZER"}
    for z in back:
        pts = [t(p) for p in z["pts"]]
        msp.add_lwpolyline(pts, close=True,
                           dxfattribs={"layer": zone_layer.get(z["net"], "OTHER_PAD")})
    out.mkdir(parents=True, exist_ok=True)
    doc.saveas(out / "module593_interface.dxf")

    # ----- SVG (front view, 10 px per mm) -----
    S, M = 10.0, 15.0
    W = (max(xs) - min(xs)) / 2 + 2.5 * M / S
    colors = {"OUTLINE": "black", "BUTTON": "red", "BATT_NEG": "blue",
              "BATT_POS": "magenta", "HOLE": "green", "LCD_PADS": "teal",
              "BUZZER": "orange", "OTHER_PAD": "gray", "PLUTO_DWGS": "#ccc"}

    def sv(p):
        return f"{(p[0] + W) * S:.2f},{(W - p[1]) * S:.2f}"

    size = 2 * W * S
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{size:.0f}" '
             f'height="{size + 60:.0f}" viewBox="0 0 {size:.0f} {size + 60:.0f}" '
             f'font-family="sans-serif" font-size="7">',
             '<rect width="100%" height="100%" fill="white"/>']
    for a, b in draw_t:
        lines.append(f'<polyline points="{sv(a)} {sv(b)}" stroke="{colors["PLUTO_DWGS"]}" '
                     'stroke-width="0.6" fill="none"/>')
    for z in back:
        col = colors[zone_layer.get(z["net"], "OTHER_PAD")]
        pts = " ".join(sv(p) for p in (t(q) for q in z["pts"]))
        lines.append(f'<polygon points="{pts}" fill="{col}" fill-opacity="0.15" '
                     f'stroke="{col}" stroke-dasharray="3,2" stroke-width="0.8"/>')
    for l in loops_t:
        pts = " ".join(sv(p) for p in l)
        lines.append(f'<polygon points="{pts}" fill="none" stroke="black" stroke-width="1.2"/>')
    for p in lcd:
        c = t((p["x"], p["y"]))
        x0, y0 = sv((c[0] - p["w"] / 2, c[1] + p["h"] / 2)).split(",")
        lines.append(f'<rect x="{x0}" y="{y0}" width="{p["w"]*S:.2f}" '
                     f'height="{p["h"]*S:.2f}" fill="{colors["LCD_PADS"]}"/>')
    for lay, p, c in svg_items:
        col = colors[lay]
        if p["shape"] == "circle":
            cxs, cys = sv(c).split(",")
            lines.append(f'<circle cx="{cxs}" cy="{cys}" r="{p["w"]/2*S:.2f}" '
                         f'fill="none" stroke="{col}" stroke-width="1"/>')
            if p["drill"]:
                lines.append(f'<circle cx="{cxs}" cy="{cys}" r="{p["drill"]/2*S:.2f}" '
                             f'fill="none" stroke="{col}" stroke-width="0.6"/>')
        else:
            x0, y0 = sv((c[0] - p["w"] / 2, c[1] + p["h"] / 2)).split(",")
            lines.append(f'<rect x="{x0}" y="{y0}" width="{p["w"]*S:.2f}" '
                         f'height="{p["h"]*S:.2f}" fill="none" stroke="{col}"/>')
        tx, ty = sv((c[0] + 0.8, c[1] + 0.8)).split(",")
        lines.append(f'<text x="{tx}" y="{ty}" fill="{col}">{p["ref"]} {p["net"]}</text>')
    o = sv((0, 0)).split(",")
    lines.append(f'<line x1="{float(o[0])-8}" y1="{o[1]}" x2="{float(o[0])+8}" y2="{o[1]}" stroke="black"/>')
    lines.append(f'<line x1="{o[0]}" y1="{float(o[1])-8}" x2="{o[0]}" y2="{float(o[1])+8}" stroke="black"/>')
    leg = ("Casio module 593 interface, front view (glass side), mm, origin = outline bbox centre. "
           "Data: Pluto f-91w.kicad_pcb (GPL-3). Red: buttons. Blue: battery - (back). "
           "Magenta: battery + (clip). Orange: buzzer spring (back). Green: frame holes. "
           "Teal: LCD zebra pads. Dashed = back side. Grey lines: Pluto Dwgs.User.")
    for k, chunk in enumerate([leg[i:i + 80] for i in range(0, len(leg), 80)]):
        lines.append(f'<text x="5" y="{size + 12 + 9 * k:.0f}">{chunk}</text>')
    lines.append("</svg>")
    (out / "module593_interface.svg").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
