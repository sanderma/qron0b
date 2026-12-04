# qron0b CNC aluminium case (6061)

A machined case for the existing 35 x 35 mm qron0b PCB. The PCB is not changed. The printed case in `cad/` is kept as it is.

The design is a **middle case** with a fixed rectangular mineral-glass window, a vertical pusher above SW1 and four 22 mm lugs. A **caseback** closes it with 4 screws and an O-ring. All geometry comes from one parametric script.

![assembled](qron0b_assembled.png)

| File | What it is |
|---|---|
| `qron0b_cnc_case.py` | Parametric CadQuery source. All dimensions are named constants at the top. Run it to rebuild all STEP/STL files. |
| `check_case.py` | Checks: clearance to every PCB part (from `pcb/qron0b.glb`), interference, pusher stroke, wall thickness, 3-axis reach, volumes. Writes `check_report.txt`. |
| `render_case.py` | Writes `qron0b_sections.png`, `qron0b_plan_views.png`, `qron0b_exploded.png`, `qron0b_assembled.png` and `qron0b_back.png`. |
| `qron0b_middle_case.step/.stl` | Part 1: 6061-T6, CNC. |
| `qron0b_caseback.step/.stl` | Part 2: 6061-T6, CNC. |
| `qron0b_pusher_stem.step/.stl` | Part 3: stainless steel, turned. |
| `qron0b_pusher_cap.step/.stl` | Part 4: stainless steel, turned. |
| `qron0b_glass.step/.stl` | Glass, for ordering and reference. Not machined. |
| `qron0b_assembly.step` | All parts in place, plus a plain PCB board for reference. |
| `check_report.txt` | Output of the last `check_case.py` run. |

Rebuild:
```
pip install cadquery trimesh manifold3d scipy shapely networkx matplotlib rtree
python qron0b_cnc_case.py && python check_case.py && python render_case.py
```
These steps were tested with CadQuery 2.8.0 and Python 3.13.

## Frame and main dimensions

The CAD frame is the PCB frame. The PCB underside is at z = 0 and its top is at z = 1.6. x = kicad_x − 151.5 and y = −(kicad_y − 107). The strap runs along ±x and SW1 sits at (0, −11.5).

| | mm |
|---|---|
| Body (without lugs) | 41.0 x 41.0, corner R6 |
| Lug to lug | 49.6 |
| Height, case only | 11.45 (z −5.25 … +6.20) |
| Height including the pusher cap | 12.70 (cap top at z 7.45) |
| Middle case | z −0.80 … 6.20. Lug top at 5.4. |
| Caseback | z −5.25 … −0.80. The pressure rim goes up to −0.35. |
| Glass | 23.6 x 16.0 x 1.0, z 5.20 … 6.20, flush with the top face |
| Visible opening | 22.0 x 14.4, R1. The LED bodies D1..D16 span 21.2 x 13.6. |
| Weight (6061, 2.70 g/cm³) | middle case 14.3 g, caseback 9.7 g |

For comparison, the printed case is about 48 x 37 with lugs and about 11 mm tall.

## Design choices

### Window: rectangular custom-cut glass, not a round stock crystal

To show every LED body (±10.61 x ±6.80), a round window needs an opening of at least Ø25.2. With a glue shelf the crystal must be about Ø27. The plunger of SW1 sits only 11.5 mm from the centre. So any round crystal that shows the whole matrix also covers the switch, and a straight top pusher is then not possible.

I checked this: even if you move the circle off centre and only need the LED lenses, it does not work. The centre would have to move more than 17 mm.

With a round crystal, the button would need a side pusher with a cam or a bell-crank lever. That puts side load on the plastic plunger and needs a part that cannot turn in its bore. It also adds about 0.8 mm of height, because the stem must pass under the glass shelf.

A rectangular window of 23.6 x 16.0 keeps the switch under solid metal. That allows a **coaxial vertical pusher**: one turned stem, one O-ring and one cap.

Ordering the glass:
- Order flat glass, 1.0 mm thick, 23.6 x 16.0 mm, corner radius R1.5, edges arrised. It can be mineral (soda-lime, or chemically hardened) or sapphire.
- Watch-glass and optics shops cut this to order. I could not check prices or shops from here.
- **Fallback:** a 1.0 mm microscope slide (ISO 8037-1 slides are 1.0 mm thick) cut and ground to size. Sharp corners do not fit the R1.55 seat corners, so round the corners on a stone first.

The seat is 23.7 x 16.1, R1.55 and 1.0 deep (glass + 0.1), so the glass sits flush. The glass rests on a 0.85 mm wide shelf that is 0.9 mm thick.

Fix the glass with **UV-curing glass adhesive or clear 2-part epoxy** on the shelf, with a thin fillet in the 0.05 mm side gap. A 0.1–0.2 mm flat PTFE or silicone gasket ring on the shelf would also work. If you use one, raise `Z_GLASS` by its thickness.

### Pusher (sealed, coaxial with SW1)

The PTS636 model has a 2.6 x 1.2 plunger with its top at z 4.09. Its housing top is at 3.0.

- **Stem:** stainless steel, turned.
  - Foot Ø3.4 x 0.3. It presses the plunger, and it is also the outward stop against a Ø3.6 spot face in the cavity ceiling.
  - Guide Ø2.5 f7 in a Ø2.5 H8 reamed bore, 1.76 long, z 4.44 … 6.20.
  - O-ring groove Ø1.55 x 0.8 wide. With an **O-ring 1.5 x 0.6 (NBR or FKM)** this gives 21 % squeeze, 74 % groove fill and 3 % stretch.
  - Pin Ø1.5 for the cap.
- **Cap:** Ø3.6 x 0.8, stainless steel. It is pressed onto the pin and fixed with Loctite 638 or a similar retaining compound.
- **At rest:** the foot is 0.05 above the plunger and the cap is 0.45 above the case top. The switch's own return spring holds the stem up against the spot face.
- **Pressed:** the switch bottoms after 0.25 mm of plunger travel (C&K PTS636 data as I remember it, **not checked**; measure your switch). The cap only touches the case top at a 0.40 mm push. That way PCB and switch-height tolerances (about ±0.1) never stop the switch from actuating. The cap stop only protects the switch from a hard press.
- Grease the O-ring lightly with silicone grease.

The stem must go in from inside the case before the PCB, because the foot is larger than the bore. The section views show the pusher at rest. `check_case.py` also checks the pressed position.

### PCB location

The board has no mounting holes.
- It drops into a **35.5 x 35.5, R5.25 pocket**: 0.25 per side for a routed 35.0 ±0.2 board.
- Its top face rests on a **ledge** at z = 1.6. The ledge is where the pocket steps in to the component cavity.
- Ledge width: 0.9 mm on the −x side (0.4 at the R2..R5 pads, where a relief keeps solder fillets free), 1.05 on +x, 0.7 on −y and 1.1 on +y.
- The ledge sits on solder mask over traces. The anodized aluminium is an insulator, but see the open issues.
- From below, the caseback's **pressure rim** (35.2, 1.2 wide) presses a **0.5 mm closed-cell foam ring** (outer 34.8, inner 33.0, PORON or PE foam tape) against the board edge. The foam is compressed to 0.35 mm, which takes up the ±0.16 tolerance of the PCB thickness.
- The rim also centres the caseback in the pocket, with 0.15 clearance per side.

### Cavity heights

| Region | Ceiling z | Clearance |
|---|---|---|
| General cavity | 4.30 | 0.95 over the SOICs (3.35) |
| Local relief over crystal Y1 | 4.95 | Y1 top is 4.60, so 0.35 |
| Glass underside | 5.20 | 2.5 over the LEDs |

Below the PCB the caseback dish goes down to **z −4.25**, so there is **4.25 mm of free depth under the PCB underside**:
- The BC-2001 bottom at −3.93 has 0.32 clearance.
- The CR2032 has 0.40.
- The Y1 leads reach −1.41.

### ISP header J1

The case has no opening for J1. The caseback comes off for flashing.

- The space allowed under the board in the J1 area (x 7.15…14.77, y −13.73…−8.65) is **at most 3.9 mm below the PCB underside**. The checks show this has 0.35 clearance to the caseback floor.
- A standard 2x3 female socket (8.5 mm in the printed build) **does not fit**.
- Recommended: leave J1 unpopulated. Flash with a 2x3 pogo-pin adapter pressed onto the through-holes, or with a temporary header that you remove later.
- A male header cut to ≤ 3.6 mm total below the PCB (2.5 mm plastic plus about 1 mm of pin) fits. But it may block the coin when you slide it out (see the open issues).
- On the top side, pin stubs and solder must stay ≤ 1.0 mm above the PCB. There is 1.5 mm of room there.

### Caseback seal and screws

**Seal:** a face O-ring in the caseback groove.
- Groove: rounded square, inner edge 36.9 x 36.9 with R5.95, width 1.35, depth 0.75.
- **O-ring 43.0 x 1.0 (ID x CS), NBR 70**. It sits stretched about 1.7 % against the inner wall. That gives 25 % squeeze and 78 % fill.
- 1.0 mm O-ring cord, cut and spliced with cyanoacrylate, is an alternative.

**Screws:** **4x M1.6 x 4, ISO 4762 / DIN 912 socket head, A2 or A4 stainless.**
- Positions: (±21.3, ±12.9) on caseback ears under the lug roots, outside the seal.
- The case has M1.6x0.35 threads, 2.8 deep, from tap drill Ø1.25 x 3.2 deep. Thread engagement is 2.5 mm.
- Clearance holes in the caseback ears are Ø1.8. The heads sit on the 1.5 mm ears and protrude 1.6 mm, which is still above the caseback bottom face.
- Torque: light, about 0.1 N·m. Thread-forming or tapped 6061 is fine at this load. Use stainless screws against the anodized aluminium.

### Lugs and spring bars

- Lug inner width is **22.0** (lug faces at y ±11.0). Each lug is 3.8 thick, the tip is at x ±24.8 with R0.6 tip corners, and the lug top is at z 5.4.
- **Spring-bar holes: Ø1.1 through each lug**, at x ±23.0 and z 3.4. They take standard **22 mm spring bars, Ø1.5 body, Ø0.8 tips**, double flange. Bars with 1.0 mm tips also fit. Through holes let you push the bars out from outside.
- There is 1.75 mm between the bar surface and the case flank for the strap end.
- The tapped screw holes are at least 0.5 mm away from the bar holes.

## Parts list

| # | Part | Qty | Spec | Source / note |
|---|---|---|---|---|
| 1 | Middle case | 1 | 6061-T6, `qron0b_middle_case.step` | CNC |
| 2 | Caseback | 1 | 6061-T6, `qron0b_caseback.step` | CNC |
| 3 | Pusher stem | 1 | 303 or 316L stainless, `qron0b_pusher_stem.step` | Swiss lathe / lathe |
| 4 | Pusher cap | 1 | 303 or 316L stainless, `qron0b_pusher_cap.step` | lathe |
| 5 | Glass | 1 | flat mineral or sapphire, 23.6 x 16.0 x 1.0, corner R1.5 | custom cut |
| 6 | Caseback O-ring | 1 | 43.0 x 1.0 NBR70 (or 1.0 mm cord, spliced) | metric O-ring |
| 7 | Pusher O-ring | 1 | 1.5 x 0.6 NBR/FKM | watch gasket assortment |
| 8 | Screws | 4 | M1.6 x 4 ISO 4762, A2/A4 | |
| 9 | Foam ring | 1 | 0.5 mm closed-cell foam, ring 34.8 outer / 33.0 inner, or 4 strips | hand cut |
| 10 | Spring bars | 2 | 22 mm, Ø1.5, tips Ø0.8, double flange | |
| 11 | Strap | 1 | 22 mm | |
| 12 | Glass adhesive | – | UV-curing glass glue or clear 2-part epoxy | |
| 13 | Retaining compound | – | Loctite 638 (or similar) for the cap | |
| 14 | Silicone grease | – | for both O-rings | |

The shop names in the source column were not checked, and neither were prices.

## Assembly

1. Deburr, then clean the anodized parts. Check that the M1.6 threads are clean; chase them if the anodize went into them.
2. **Glass:** put a thin bead of adhesive on the shelf and place the glass, with the top face flush. Cure it (UV through the glass, or epoxy time) and remove any squeeze-out inside.
3. **Pusher:** grease the 1.5 x 0.6 O-ring and fit it on the stem. Push the stem up through the bore **from inside** until the foot sits in the spot face. Support the foot and press the cap on with retaining compound, leaving 0.45 mm between the cap and the case top. A 0.45 mm feeler gauge is a simple spacer. Let it cure.
4. **PCB:** flash and test it first (BUILD.md). J1 must be removed or kept within the envelope above. Fit the CR2032. Drop the board in **LEDs first**, with SW1 under the pusher. The pocket is square, so check the orientation: SW1 at the pusher, Y1 at the corner relief. Press the pusher and check the click.
5. Stick the foam ring onto the caseback rim.
6. Grease the 43 x 1 O-ring lightly and lay it into the caseback groove.
7. Put the caseback on and tighten the 4 screws crosswise, lightly.
8. Fit the spring bars and the strap.

**Battery change:** remove the 4 screws and the caseback. The BC-2001 and the coin are then open from below. Slide the coin out of the clip and fit the new one, then refit the caseback with its O-ring.

## CNC ordering notes

**Material and finish**
- Material: **6061-T6**.
- Finish: **bead blast (fine glass bead) then Type II sulfuric anodize**, clear or black, about 10–15 µm.
- **Mask the M1.6 tapped holes, or re-tap after anodize.**
- The Ø2.5 pusher bore must be **2.5 H8 after anodize**. Ream it after anodize or tell the shop to allow for the anodize build-up.
- The O-ring groove and the sealing faces can be anodized, but not bead-blasted rough: Ra ≤ 1.6 µm on the caseback groove floor and on the middle case bottom face.

**Threads**
- 4x M1.6x0.35 in the middle case, tapped 2.8 deep. Tap drill Ø1.25 is modelled at 3.2 deep.
- Threads are **not modelled** in the STEP. Mark them in the quote form or on a drawing.

**Tolerances**
- General: ISO 2768-m.
- Tighter features:

| Feature | Tolerance |
|---|---|
| PCB pocket 35.5 | ±0.05 |
| Ledge height z 1.6 (2.4 from the bottom face) | ±0.03 |
| Glass seat 23.7 x 16.1 | +0.05 / 0 |
| Seat depth 1.0 | ±0.02 |
| Pusher bore Ø2.5 | H8 |
| Spot face height | ±0.03 |
| Caseback groove depth 0.75 | ±0.03 |
| Caseback groove width 1.35 | +0.05 / 0 |
| Caseback rim 35.2 | ±0.03 |
| Rim top z −0.35 (0.45 above the sealing face) | ±0.03 |
| Lug inner width 22.0 | +0.10 / 0 |
| Spring-bar holes Ø1.1 | +0.05 / 0 |

**Setups (3-axis)**
- **Middle case**
  - Op 1, from the bottom: face, PCB pocket, cavity, relief pockets, spot face, tap drill and tap.
  - Op 2, from the top (soft jaws or a plug in the pocket): face, outer profile with lugs, top chamfer, glass seat, opening, pusher bore (ream).
  - Op 3 and 4, from the side: drill the 4 spring-bar holes, Ø1.1 x 3.8 through each lug, from the +y and −y faces.
- **Caseback**
  - Op 1, inside: face, rim, dish, O-ring groove (Ø1 end mill, 2 passes), ear holes.
  - Op 2, outside: face, profile, ear step, bottom chamfer.
- Smallest internal corner radii:
  - 0.5: the R2..R5 pad relief, 1.2 mm wide.
  - 1.0: the Y1 relief, the opening and the lug roots.
  - 1.55: the glass seat.
  - 4.0 and up: the cavity and the pockets.
- The smallest tools are a Ø1.0 end mill (pad relief, groove) and a Ø1.1 drill.

**Stock**
- Middle case: 53 x 44 x 9 mm. Part 5.3 cm³, about 75 % removed.
- Caseback: 49 x 44 x 7 mm. Part 3.6 cm³, about 76 % removed.

**For the quote**
- Upload the two aluminium STEP files.
- The stainless pusher stem and cap can go to the same shop as turned parts.
- If a shop will not turn a Ø1.5 pin, make the cap and stem as one part with the head integral. The stem then goes in from the top, and the foot becomes a press-on Ø3.4 x 0.3 washer.

## Checks done (`check_case.py`, results in `check_report.txt`)

- **All parts are closed, valid solids.** I checked this with OCC `isValid` and the STL watertight check.
- **Clearance to every PCB part** in `pcb/qron0b.glb`:
  - Method: dense surface samples, a KD-tree distance check (about ±0.05) and an inside test. The board itself is replaced by an R5 prism.
  - Stand-ins: the J1 socket model in the GLB sits on top and is 8.5 mm tall, which does not match the real build. It is replaced by the allowed J1 envelope (3.9 below, 1.0 above). A CR2032 is added as a Ø20 x 3.2 stand-in.
  - Tightest gaps:

| Part | Gap |
|---|---|
| SW1 plunger to stem | 0.045 (the intended 0.05 pre-travel gap) |
| U3 gull-wing lead to cavity wall | 0.29 |
| BC-2001 to caseback floor | 0.32 |
| Y1 to the case | 0.33 |
| J1 envelope | 0.35 |
| CR2032 | 0.40 |
| R and C bodies to the ledge wall | 0.50 |

  - **No interference.**
- **Interference volume between parts** (manifold booleans): 0.000 mm³ for every pair, also for the case against the board and for the pressed pusher.
- **Pusher:** at rest the gap is 0.05. At the cap stop the plunger is pushed 0.40 against 0.25 travel. The pressed stem has 0.25 clearance to the switch housing. The O-ring stays inside the bore over the whole stroke.
- **Wall thickness** (inward ray casting from 40k surface samples per part):
  - Middle case side walls: ≥ 2.75 at the PCB pocket.
  - Top plate: 1.9, and 1.25 over the Y1 relief.
  - Glass shelf: 0.9.
  - Lug wall around a bar hole: 1.25 at the lug centre and 0.65 at the lug faces. The lug tip radius is only R0.6 so the Ø1.1 hole does not break out.
  - Caseback floor: 1.0. Lands next to the O-ring groove: 0.7. Land between the groove and the screw holes: 0.6.
- **3-axis reach:** every up- or down-facing surface can be reached with a straight vertical ray from the top or from the bottom setup. The unreachable area is 0.000 mm² for both parts. The only exception is the horizontal spring-bar holes, which use the side setups.

## Open issues / not verified

- **PTS636 travel (0.25 mm) and the switch's own height tolerance** come from memory of the C&K data, not from a checked datasheet. Check the pusher on the first case. The 0.45 cap gap can be changed when you press the cap on.
- **Rectangular glass supplier and price:** not checked. The glass size is set by the opening and the 0.85 shelf. Changing `GLASS` and `APERTURE` updates everything.
- **Coin removal path:** I could not check from the 3D model which side the BC-2001 releases the coin. The model has no coin. When the caseback is off, the coin is fully open below the case bottom face (z −0.8). Check the clip direction on a real holder. A J1 header in the "allowed envelope" may block a coin that slides towards −y.
- **Ledge on solder mask over copper:** the ledge sits on the 0.7–1.1 mm board edge band, over traces under the mask. Anodize is an insulator, but if the anodize is scratched or the parts are bare, a 0.1 mm Kapton ring on the ledge is a cheap safety.
- **O-ring sizes 43.0 x 1.0 and 1.5 x 0.6:** common metric and watch-gasket sizes, but no supplier was checked. Groove dimensions for other sizes can be changed in the script (`GROOVE_*`, `PB_ORING_*`).
- **Water resistance has not been tested** or calculated. The design follows normal O-ring gland rules, nothing more.
- **PCB orientation:** the board pocket is square, so the board can go in rotated. The ledge reliefs are not a positive key. Check the orientation as described in assembly step 4.
- **The STEP files carry no tolerances or thread data.** A 2D drawing for the shop is not included.
