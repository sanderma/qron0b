# Donor board: binary LED module for Casio module 593 (A158WA / F-91W)

Step 1: specification. There is no PCB layout yet.
Status: draft, 2026-12-05. Not ordered. Not tested.

## 0. Summary

- The new board replaces the Casio PCB, the LCD and the zebra strip of module 593.
- The donor keeps its case, glass, buttons, frame, button springs, battery clip and strap.
- The user does no soldering. The fab assembles all parts on one side (top). There are no through-hole parts and no wires.
- MCU: ATtiny1616-MNR (tinyAVR 1-series, VQFN-20 3x3 mm). A 32.768 kHz crystal drives the PIT. The CPU keeps the time in software.
- Display: 16 red 0603 LEDs, 4 x 4 BCD (HH:MM), 2.0 mm pitch, multiplexed by column. Same reading as qron0b.
- Buttons: LIGHT = show the time. MODE = set the time. ALARM = show seconds / battery level.
- Battery life (estimate): about 18 months at 20 views a day, about 8 months at 50 views a day (section 4).
- Fab: JLCPCB Standard PCBA (0.6 mm, ENIG, castellated holes). Estimated fees about €80 for 4 boards, plus PCB and shipping (section 6).
- Programming: 3 pogo pads (VDD, GND, UPDI) and an Adafruit UPDI Friend. Or ask the fab to program the MCU (section 3.6).

Files in this folder:

| File | What it is |
|---|---|
| `extract_outline.py` | Reads Pluto `f-91w.kicad_pcb` and writes the DXF and SVG. Prints all coordinates. |
| `module593_interface.dxf` | Outline, button contacts, battery contacts, frame holes, zebra pads, buzzer pad. Layers per function. mm. |
| `module593_interface.svg` | The same, as a picture with a legend. |

Run: `python -I donor/extract_outline.py <pluto>/f-91w.kicad_pcb donor` (needs `ezdxf`; a venv in the scratchpad was used).

Reference paths below:
- `pluto/` = carrotIndustries/pluto (GPL-3), downloaded copy.
- `SW/` = joeycastillo/Sensor-Watch, downloaded copy.
- `DS1616` = Microchip ATtiny1614/1616/3216 datasheet DS40001997C, from the LCSC product page of C507118 (https://datasheet.lcsc.com/datasheet/pdf/5b1e335dba383225d40b56598b0f3a59.pdf).

## 1. Mechanical interface (module 593)

### 1.1 Source and coordinates

- All numbers come from `pluto/f-91w.kicad_pcb`. Pluto traced the outline from a flatbed scan of the Casio PCB and scaled it with caliper values (`pluto/README.md:126-139`).
- Pluto says the board fits the frame (`pluto/README.md:25-27`, `pluto/photos/README.md:25`).
- Coordinates in this document: mm, origin = centre of the outline bounding box. +X = right, +Y = 12 o'clock. View from the glass side (front).
- Pluto KiCad origin of this centre: (57.913, 97.123). Pluto F.Cu faces the glass: its LCD zebra pads are on F.Cu (`pluto/f-91w.kicad_pcb:264-329`).

### 1.2 Outline and thickness

- Outline: 64-segment polygon, 24.40 x 24.38 mm (`pluto/f-91w.kicad_pcb:1222-1318`, layer Edge.Cuts). Full point list: run the script.
- Shape: octagon-like with flat top and bottom (X -4.75 to +4.78 at Y = ±12.19), flat sides (X = ±12.20), notches at the 4 corners for frame tabs.
- Inner slot: X -0.63 to +5.74, Y -11.04 to -9.14 (6.4 x 1.9 mm) (`pluto/f-91w.kicad_pcb:1222,1227,1228,1233`). It holds the Casio tubular crystal (pads P1/P2 "Q-1/Q-2" sit at its right end). Keep the slot: a frame boss can go into it (not checked).
- Thickness: **0.6 mm**. Pluto README: "thickness has to be 0.6mm for the PCB to fit between battery clip and plastic frame" (`pluto/README.md:58-60`). Sensor Watch also uses 0.6 mm (`SW/PCB/Main Boards/OSO-SWAT-B1/OSO-SWAT-B1.kicad_pcb:6`).
- Note: the Pluto file header says `(thickness 0.5)` (`pluto/f-91w.kicad_pcb:7`). This is a KiCad 4 setting, not the ordered value. Use 0.6 mm.

### 1.3 Button contacts (3)

| Button | Position of hole centre (X, Y) | Pad / drill | Pluto ref |
|---|---|---|---|
| LIGHT (upper left) | (-12.31, +4.82) | 4.0 / 2.8 mm | P5, `pluto/f-91w.kicad_pcb:811-824` |
| MODE (lower left) | (-12.31, -4.78) | 4.0 / 2.8 mm | P6, `:766-779` |
| ALARM (right) | (+12.29, -4.98) | 4.0 / 2.8 mm | P7, `:608-621` |

- The hole centres are 0.1 mm outside the board edge. The milled edge cuts each plated hole in half. The result is a plated half-hole ("castellated via") on the edge (`pluto/README.md:60-61`).
- The donor's metal button spring touches the plated half-hole when the user pushes the button. The springs are on the plastic frame (Pluto frame photo `pluto/photos/frame.jpg`; not measured).
- The contact connects the pin to battery + when pushed: Sensor Watch sets a pull-down on all 3 button pins (`SW/watch-library/hardware/watch/watch_extint.c:98`). Pluto has no button resistors (`pluto/f-91w.bom`). **Check this with a multimeter on the donor** (spring to battery +).
- ENIG finish on the contacts. Pluto copies the gold of the Casio board (`pluto/README.md:62-64`).

### 1.4 Battery contacts (CR2016, on the back)

- The cell lies on the back (bottom) side of the board, inside the frame. A printed circle on the Casio board shows its place (`pluto/mech/pcb.png`, scan of Casio board "TW593(4)T").
- Battery − (cell cap): 2 exposed GND pads on the back, each 3.4 x 2.9 mm, X -4.01 to -0.61 and +0.49 to +3.89, Y -0.08 to +2.82 (`pluto/f-91w.kicad_pcb:2426-2455`, mask openings `:2551-2580`).
- Battery + : the metal battery clip presses on 2 round exposed VCC pads on the back, about 2.7 mm diameter, centres near (-9.2, -5.4) and (+9.1, -5.5) (`pluto/f-91w.kicad_pcb:2456-2500`, mask `:2501-2550`). The clip shape was not measured. The same two round pads are on the Casio board scan (`pluto/mech/pcb.png`).
- Pluto: not all vias were tented, so the back needed tape against the battery (`pluto/README.md:64-67`). **Rule for the new board: tent or plug all vias. Put no vias and no copper except the contacts inside the 20.0 mm battery circle on the back.**

### 1.5 Frame holes and access holes

| Ref | X, Y | Hole | Function |
|---|---|---|---|
| MH1 | (+7.87, +1.48) | 1.1 NPTH | frame pin |
| MH2 | (-7.90, +1.19) | 1.1 NPTH | frame pin |
| MH3 | (-6.47, +9.87) | 1.3 NPTH | frame pin |
| MH4 | (+6.51, +9.80) | 1.3 NPTH | frame pin |
| MH5 | (+6.64, -7.76) | 1.3 NPTH | frame pin |
| MH6 | (-7.16, -7.72) | 1.3 NPTH | frame pin |
| MH7 | (-2.26, -11.25) | 0.85 NPTH | frame pin |

(`pluto/f-91w.kicad_pcb:623-634, 696-707, 724-735, 752-764, 826-837, 884-895, 897-909`.)

- The frame has small holes above some pads. Pluto uses them to reach its programming pads P3/P4 at (-4.41, +11.37) and (-2.66, +11.37), GND pad P13 at (+0.05, +8.52), and VCC pad P14 at (-8.84, -7.77) (`pluto/README.md:36-38`, `pluto/photos/README.md:9-11`, `pluto/f-91w.kicad_pcb:681-694, 737-750, 839-882`).
- P15 at (+8.86, -7.82) is a third MCU pad under a frame hole (`:636-649`). The Casio frame has an "AC" mark near a top hole (`pluto/mech/frame.png`). Function of each hole on the Casio board: not checked.

### 1.6 Other features and keep-outs

- LCD zebra pads (not needed): 27 pads, 0.702 mm pitch, X -9.08 to +9.17, Y = +6.21 (`pluto/f-91w.kicad_pcb:264-329`). The zebra strip stands in a frame slot above this row. Keep this row free of tall parts (it is under the frame wall).
- Buzzer: the piezo is in the caseback. A coil spring soldered on the Casio board back touches it (`pluto/README.md:128-130`). Pluto has an exposed /BUZ pad on the back at X -6.01 to -3.21, Y -11.88 to -8.98 (`pluto/f-91w.kicad_pcb:2581-2616`). **New board: no buzzer. No exposed copper at this place.** The piezo then touches nothing.
- Backlight LED pads P10/P11 at X = -11.41, Y +1.57 / -1.48, front, at the left edge (`:781-809`). The Casio LED lights the LCD from the side. Not needed.
- Frame opening above the board centre: the frame covers most of the front. One central opening is free. Pluto puts its 9 x 9 mm QFN-64 there, centre (+0.09, -1.38) (`pluto/f-91w.kicad_pcb:418-420`, photo `pluto/photos/perfectfit.jpg`). So the opening is at least about 9.5 x 9.5 mm around that point. Exact size: **not measured** (estimate from photo, ±1 mm).
- Part height under the frame: Pluto fits a 0.9 mm QFN (`pluto/f-91w.kicad_pcb:420`). Sensor Watch gives 1 mm for its sensor area and says SOIC/SSOP are too thick (`SW/README.md:44`). **Rule: all parts ≤ 0.9 mm high.**

### 1.7 A158WA versus F-91W

- Both use module 593 (Sensor Watch docs list A158W as a working donor; https://sensorwatch.net/docs). The module and the board outline are the same.
- The A158W has a metal case and bracelet. One mod write-up says the A158 glass is held with double-sided tape; the F-91W glass is not (search summary, source not opened). This does not change the board.
- Not checked: button spring shape in the A158WA frame, caseback screw size, gap between module and glass. Test fit in an F-91W first (GOAL.md).

## 2. Display

### 2.1 Recommendation: 4 x 4 BCD (HH:MM), red 0603, 2.0 mm pitch

| Option | LEDs | Area (LED edge to edge) | Fits ~9.5 mm opening | Firmware reuse |
|---|---|---|---|---|
| **4 x 4 HH:MM, 2.0 mm pitch, 0603** | 16 | 7.6 x 6.8 mm | yes | qron0b reading and edit logic as is |
| 6 col x 4 row HH:MM:SS, 1.6 mm pitch, 0603 | 24 | 9.6 x 5.6 mm | marginal | new columns |
| 4 x 6 with 0402 | 24 | about 7 x 5 mm | yes | new columns; 0402 red LED dimmer (30 mcd vs 300 mcd at 20 mA, LCSC C130719 vs C2286) |

- Choose 4 x 4. It fits the measured-by-proxy opening with margin. It keeps the qron0b layout (BUILD.md section 9.1).
- Show seconds with the ALARM button instead (seconds as a 4 x 4 pattern: tens and ones of seconds in two columns).
- Grid centre: (0, -1.4), the centre of the frame opening (1.6). Move it after you measure the frame.
- LED: KT-0603R, red, 1.6 x 0.8 x 0.6 mm (datasheet p.2), 145-300 mcd at 20 mA, 615-630 nm (p.3), LCSC C2286 (JLC basic part).
- 0603, not 0402: the fab assembles both. 0603 red is a JLC basic part and 10x brighter per datasheet value.

### 2.2 LCD, zebra strip and what fills the space

- Remove the LCD glass and the zebra strip. They are not used.
- The LCD sits in a recess on top of the frame. If it is not there, the module can move toward the glass. So put a **diffuser plate with the same outline and thickness as the LCD** into the recess.
- Diffuser options (no soldering): 3D-printed white resin plate (JLC3DP, see COST.md for prices) or a cut piece of opal acrylic. Print a grid mark on top with a laser printer film, or engrave it.
- Light path: LED → frame opening → diffuser → glass. A thin black mask with 16 holes on the diffuser stops light spread between LEDs. Optional.
- Not measured: LCD outline and thickness, frame floor thickness, gap LED top to diffuser. **Measure with calipers on the donor before layout.**

### 2.3 Stack height check

| Item | Height | Source |
|---|---|---|
| PCB | 0.6 mm | 1.2 |
| LED KT-0603R | 0.6 mm | datasheet p.2 |
| MCU VQFN-20 | 0.90 mm max | DS1616 p.621 |
| Crystal FC-135 | 0.80 mm | Epson FC-135 datasheet p.1 (LCSC C48615) |
| MOSFET SOT-723 | about 0.5 mm | package class; not checked in datasheet |
| Space under frame | ≥ 0.9 mm (proxy) | Pluto QFN 0.9 mm fits (1.6) |

All parts are ≤ 0.9 mm. Open: real depth of the frame pockets.

## 3. Electronics

### 3.1 MCU and timekeeping: comparison

| | A: ATtiny1616 + 32 kHz crystal (chosen) | B: ATtiny44A + DS1302 (qron0b) | C: ATtiny1616 + RV-3028-C7 |
|---|---|---|---|
| Sleep current, typ., 3 V, 25 °C | 0.69 µA: Standby, RTC on XOSC32K CL=7.5 pF (DS1616 p.554, Table 37-5). PIT runs in Power-Down (DS1616 p.96, p.318). | 0.13 µA + 0.2-0.3 µA (BUILD.md 9.2) | 0.1 µA MCU power-down (DS1616 p.554) + 45 nA RTC (RV-3028-C7 datasheet p.1) |
| Time accuracy | crystal ±20 ppm (≈ ±52 s/month); trim in firmware | crystal ±20 ppm | ±1 ppm at 25 °C, factory calibrated (RV-3028 p.1) |
| Packages | VQFN-20 3x3, 0.4 mm pitch; crystal 3.2 x 1.5 | DS1302 is SOIC-8 only in COST.md: too thick (SW/README.md:44) | VQFN-20 + 3.2 x 1.5 x 0.8 mm RTC |
| Parts | MCU, crystal, 2 caps | MCU, RTC, crystal, 74HC595 (or 8 extra pins) | MCU, RTC, 1 cap; I²C |
| LCSC / JLC | C507118 $1.2825 (JLC 1+), stock 7263; C48615 $0.1971 | C123718 ATtiny44A-MU $2.48, stock 93; DS1302 SOIC | C507118 + C3019759 $2.67; LCSC stock 0, JLC stock 4520 (2026-12-05) |
| Firmware reuse | logic yes; HAL new (new register set) | full | logic yes; HAL + I²C new |
| Programming | UPDI, 1 pin | ISP, 6 pins | UPDI |

**Choice: A.** It has the fewest parts. It fits the height. The sleep current is low enough: the display dominates the budget (section 4). Accuracy is like a Casio (spec ±30 s/month, not checked here) if the firmware trims the tick count.
C is the upgrade if accuracy matters more than €2.50 and one more extended part.

Crystal choice: Epson FC-135, **CL = 7 pF**, ESR 70 kΩ max (LCSC C48615, Epson datasheet p.1). The ATtiny1616 XOSC32K accepts CL 7.5-12.5 pF and ESR ≤ 80 kΩ at CL 7.5 pF, but only ≤ 40 kΩ at CL 12.5 pF (DS1616 p.560, Table 37-16). So do not use the 12.5 pF FC-135 (C32346, ESR 70 kΩ).
Load caps: 2 x 0402 C0G, start value 6.8 pF (C1576). TOSC pins add 5.5 pF each (DS1616 p.560). Final value: Microchip AN2648 method; open.

### 3.2 Pin plan (ATtiny1616, VQFN-20, 18 I/O)

| Function | Pins | Note |
|---|---|---|
| UPDI | PA0 | programming |
| Crystal | PB3 (TOSC1), PB2 (TOSC2) | DS1616 p.17 |
| Buttons LIGHT, MODE, ALARM | PA2, PA6, PC2 (any pin works) | Wake from Power-Down with BOTHEDGES on all pins (DS1616 p.146). Px2/Px6 are fully asynchronous. |
| LED rows (anodes, via 1 kΩ) | 4 pins | for example PA4, PA5, PA7, PB5 |
| LED columns (cathodes) | 4 pins | for example PC0, PC1, PC3, PB4 |
| Free | 4 pins | |

Final pin choice: at layout, for short traces.

### 3.3 LED drive

- Direct multiplex, no shift register. Row pin high through 1 kΩ, column pin low, one column at a time.
- LED current: about 1.2 mA (3.0 V − ~1.8 V Vf at low current, 1 kΩ). Vf at 1 mA is not in the datasheet (it gives 1.8-2.4 V at 20 mA, p.3). Estimate.
- A BCD digit has at most 3 bits set (digit 7). So a column draws at most 3 LEDs ≈ 3.6 mA peak, at 1/4 duty.
- Average during a view: 4.67 LEDs lit on average over 24 h (computed for all HH:MM) x 1.2 mA / 4 = 1.4 mA.
- The firmware can lower the duty to dim the LEDs and save current. It cannot make them brighter than 1 kΩ allows. The user cannot change resistors (no soldering). Open risk: brightness in daylight.
- Edit mode "all LEDs flash" lights 4 LEDs per column (4.8 mA peak). Change it to flash at reduced duty.

### 3.4 Buttons

- 3 donor buttons, all used. Each contact pin has a 1 MΩ pull-down (tinyAVR has only pull-ups). A press puts VCC on the pin (1.3). Current while pressed: 3 µA.
- LIGHT: show the time for 10 s (qron0b "click").
- MODE: long press = edit mode. In edit mode: ALARM = +1, MODE = next digit, last MODE = save, LIGHT = cancel. Timeout 30 s (qron0b behaviour, firmware/README.md).
- ALARM: show seconds for 10 s; long press = battery level (ADC measures the internal reference against VDD; no extra part).

### 3.5 Power and protection

- C 100 nF 0402 at VDD. C 10 µF 0603 bulk: it supplies the 3.6 mA column pulses so the cell sees the average (1.4 mA).
- Reverse cell protection: P-MOSFET in the GND or VCC path, SOT-723, ≤ 0.9 mm. Candidate CJ3139K (LCSC C70022, 20 V, 520 mΩ at 4.5 V). Its Vgs(th) at 2 V: **not checked**. If not good, use no protection and mark "+ to caseback" on the board.
- A reversed cell is possible: the cell cap (−) faces the board pads; flipped, the can (+) touches them.
- No BOD (19 µA continuous, DS1616 p.558).

### 3.6 Programming (no soldering)

- 3 pads on the top side: VDD, GND, UPDI. 2.54 mm pitch, 1.5 mm round, in a line. Place them in the top band (Y +9 to +11), where Pluto had P3/P4 under frame holes. If the frame holes line up, a later update is possible through the frame with single pogo probes.
- Adapter: Adafruit UPDI Friend, product 5879, $6.95, USB-C, CH340E + 1 kΩ, 3 V or 5 V selectable, JST SH cable included (https://www.adafruit.com/product/5879). Use **3 V**. Take the cell out first.
- Pogo clip: a ready-made 3-pin, 2.54 mm pogo clip with female leads. Product not chosen. Open: check that it connects to the adapter without soldering (the adapter's 0.1" holes may need a header).
- Software: avrdude ≥ 7 or pymcuprog with "serialupdi" (not tested here).
- Fab programming: JLCPCB "partially supports" MCU programming for Standard assembly; engineering checks each case; you send part number, interface, board image, HEX (https://jlcpcb.com/capabilities/pcb-assembly-capabilities, FAQ). PCBWay offers IC programming before soldering (https://www.pcbway.com/pcb-assembly.html, "IC programming"). Use it only if the firmware is final. Plan: first order = test boards, program by pogo.
- Toolchain: the local avr-gcc 7.3.0 does not have ATtiny1616 support (link fails: no `crtattiny1616.o`, checked). It needs the Microchip ATtiny device pack or a newer avr-gcc/avr-libc. The installed simavr has no tinyAVR 1-series core (checked `simavr --list-cores`). So the simavr tests of qron0b do not carry over.

### 3.7 Schematic (text)

```
CR2016 (−) pads ── GND (via Q1 P-FET, reverse protection)
CR2016 (+) clip pads ── VDD ── C3 100n ── C4 10u ── U1 VDD
U1 PB3/PB2 ── Y1 32.768 kHz CL7 ── C1, C2 6.8p to GND
U1 PA0 ── TP UPDI ; TP VDD ; TP GND
LIGHT/MODE/ALARM half-holes ── U1 PA2/PA6/PC2, each R 1M to GND
U1 row pins ── R1..R4 1k ── LED anodes (rows)
LED cathodes (columns) ── U1 column pins
```

## 4. Power budget

Assumptions (estimates marked):
- Sleep: 0.69 µA typ (DS1616 p.554) + 1 Hz PIT wake (est. < 0.05 µA) + leakage (not known). Budget **1.0 µA**. Max at 85 °C is 6 µA (same table); at wrist temperature not given.
- One view: 10 s. LEDs 1.4 mA (3.3). MCU idle on a divided OSC20M: est. 0.5 mA (DS1616 p.554 gives 0.9 mA idle at 5 MHz, 3 V; OSC20M alone 125 µA, p.558). Total 1.9 mA x 10 s = **5.3 µAh per view**.
- CR2016: 90 mAh nominal (known fact). Use 72 mAh (80 %: pulse load, ageing, cut-off). Self-discharge 1 %/year = 0.9 mAh/year (assumption, not checked).

| Use | Display mAh/year | Sleep mAh/year | Life |
|---|---|---|---|
| 20 views/day | 38.5 | 8.8 | **≈ 1.5 years** |
| 50 views/day | 96.4 | 8.8 | **≈ 8 months** |

- With option C (RV-3028) the sleep part drops to about 2 mAh/year: 1.7 years and 8.6 months. Small gain.
- A 5 s view halves the display part (50 views/day → about 15 months).
- Peak current: 3.6 mA column pulse at 1/4 duty, average 1.9 mA during a view. Renata gives 3.0 mA max continuous (known fact). The average is below it; the 10 µF cap carries the pulses. Cell internal resistance and pulse capability: not checked.
- Goal "several months" (GOAL.md): met for both cases.

## 5. Licence

- Pluto is GPL-3 (`pluto/LICENSE:1-2`). The outline, pad and contact data in this folder come from its board file. So `module593_interface.dxf`, `.svg` and any board that uses them are derived works of Pluto.
- qron0b itself is GPL-3 (`LICENSE:1-2`). So derived use is allowed if the new board files stay GPL-3, keep the copyright notice, and credit Pluto (carrotIndustries, "LK|SO '16"). This is a compatible use, not a problem.
- For personal use with no distribution, GPL-3 adds no duty. A public GitHub repository is distribution.
- Recommendation: **derive from Pluto, credit it, keep GPL-3, and check every dimension on the real donor** (calipers, flatbed scan as in `pluto/README.md:126-139`). Measuring is needed anyway because the Pluto outline is a scan trace.
- Sensor Watch board files are CC BY-SA 4.0 per its summary (`SW/LICENSE.md:6`), but its header section says CC BY 4.0 (`SW/LICENSE.md:14`). The licence file contradicts itself. Not used here.

## 6. BOM, fab and cost

Prices: JLCPCB parts library (`selectSmtComponentList` API) and LCSC product JSON (https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=Cxxxx), read 2026-12-05, USD, converted at ECB 2026-12-03: 1 EUR = 1.0827 USD.

### 6.1 BOM (one board, all top side, fab-assembled)

| Ref | Qty | Part | LCSC | JLC type | Unit USD | Per board EUR |
|---|---|---|---|---|---|---|
| U1 | 1 | ATtiny1616-MNR, VQFN-20 3x3 | C507118 | extended | 1.2825 | 1.18 |
| Y1 | 1 | Epson FC-135 32.768 kHz, CL 7 pF, ±20 ppm | C48615 | extended | 0.1971 | 0.18 |
| C1, C2 | 2 | 6.8 pF C0G 0402 | C1576 | extended (preferred) | 0.0027 | 0.01 |
| C3 | 1 | 100 nF X7R 0402 | C1525 | basic | 0.0021 | 0.00 |
| C4 | 1 | 10 µF X5R 10 V 0603 | C19702 | basic | 0.0111 | 0.01 |
| D1-D16 | 16 | KT-0603R red 0603 | C2286 | basic | 0.0077 | 0.11 |
| R1-R4 | 4 | 1 kΩ 1 % 0402 | C11702 | basic | 0.0010 | 0.00 |
| R5-R7 | 3 | 1 MΩ 1 % 0402 | C26083 | basic | 0.0010 | 0.00 |
| Q1 | 1 | P-MOSFET CJ3139K, SOT-723 (check Vgs(th)) | C70022 | extended | 0.0336 | 0.03 |
| TP1-3 | 3 | pogo pads (copper only) | — | — | — | — |
| | | **Parts per board** | | | | **≈ €1.53** |

All parts are SMD and in JLC stock on 2026-12-05. No through-hole parts.
Not on the board (donor parts): frame, button springs, battery clip, CR2016.

### 6.2 Board specification

- FR-4, 2 layers, **0.6 mm**, **ENIG**, **castellated (plated half) holes** at the 3 button contacts, tented vias, any mask colour.
- Panel: 2 boards per panel with rails, panel ≥ 70 x 70 mm (JLC Standard PCBA minimum).

### 6.3 JLCPCB vs PCBWay

| Item | JLCPCB | PCBWay |
|---|---|---|
| 0.6 mm | yes (FR4 0.4/0.6/0.8...) | yes (0.2 ... 3.2 mm) |
| ENIG | yes | yes ("Immersion gold") |
| Castellated holes | yes, hole ≥ 0.5 mm, board ≥ 0.6 mm thick, ≥ 10 x 10 mm | yes, ≥ 0.5 mm (0.4 mm possible) |
| Assembly service that allows 0.6 mm + castellated | **Standard PCBA only**. Economic PCBA: 0.8-1.6 mm and no castellated holes. | normal PCBA |
| Min. assembly qty / size | 2 pcs; panel ≥ 70 x 70 mm | "as low as 5 pieces"; boards < 10 x 10 mm panelized; odd shapes need panel with rails |
| Part sourcing | from JLC/LCSC stock; price per part shown at order | Turn-key: PCBWay buys from its suppliers, asks approval per part; or consigned (you send parts) |
| Programming | "partially support", evaluated per order | IC programming offered |
| PCBA lead time | Standard PCBA ≥ 4 days build | 3-5 days, counted from when all parts are in |
| Price model | published fee table (below) | manual quote; promo "$29 / 20 pcs PCBA" (labour) and "free stencil" on the page |
| Shipping to NL | one data point: €15.93 total for 5 bare PCBs incl. tax (COST.md) | not checked |

Sources: https://jlcpcb.com/capabilities/pcb-capabilities (thickness, ENIG, castellated holes), https://jlcpcb.com/capabilities/pcb-assembly-capabilities (Economic vs Standard, FAQ programming), https://jlcpcb.com/help/article/pcb-assembly-price (fees, updated 2026-10-22), https://www.pcbway.com/capabilities.html (thickness, half-holes, castellated, finish), https://www.pcbway.com/assembly-capabilities.html (sourcing, min. order, sizes, lead time), https://www.pcbway.com/pcb-assembly.html (IC programming, promo). Read 2026-12-05.

**Recommendation: JLCPCB Standard PCBA.** All parts are in its stock now, the price is calculable before upload, and LCSC numbers are already used in COST.md. PCBWay is the fallback; it needs a manual quote and part buying time.

### 6.4 Cost estimate, JLCPCB Standard PCBA, 2 panels x 2 boards = 4 boards

From the JLC fee table (USD): setup 25.56, stencil 8.21, handling ≥ 14.93, fixtures 2 x 8.21 = 16.42, packing ≈ 0.50, feeder loading 9 parts x 1.53 = 13.77, X-ray for QFN 4 x 1.64 = 6.56, SMT 320 joints x 0.0016 = 0.51.

| Item | EUR |
|---|---|
| Assembly fees (above, $86.46) | ≈ 79.86 |
| Parts, 4 boards (+ attrition, min. qty) | ≈ 6-8 |
| PCB: 5 panels, 0.6 mm, ENIG, castellated, tented | **open** (needs instant quote with Gerbers) |
| Shipping + EU VAT/duty | **open** (needs cart) |
| UPDI Friend ($6.95) + pogo clip | ≈ 6.42 + open |
| Diffuser plate (JLC3DP) | ≈ 1-2 (COST.md resin set €0.59-2.11) |
| Donor A158WA | not priced here |

Rough total for 4 boards: **≈ €120-160** before donor watch (estimate). Much less than the qron0b CNC case (COST.md).

## 7. Swap procedure (no soldering)

Not checked on a real watch. Watch a teardown video of the F-91W first.

Tools: precision screwdriver (size: check on the caseback screws), plastic tweezers, plastic pry tool or toothpick, soft cloth, calipers (to measure), 3 V UPDI adapter (only if the board is not pre-programmed).

1. Program and test the new board first: insert a CR2016 in a test position or use the adapter at 3 V. Push the button pads with tweezers to VDD.
2. Remove the caseback screws and the caseback. Keep the gasket clean. On the A158WA, the piezo is in the caseback.
3. Lift the module out of the case. Do not lose the button pushers.
4. Remove the CR2016.
5. Unhook the battery clip from the frame. Keep it.
6. Take the Casio PCB out of the frame. Take out the LCD and the zebra strip. Keep the frame with its button springs.
7. Put the diffuser plate into the LCD recess.
8. Put the new board into the frame, LEDs to the front. Align the 7 frame pins with MH1-MH7 and the button springs with the 3 half-holes.
9. Hook the battery clip back on. It holds the board (0.6 mm) against the frame.
10. Insert the CR2016, − to the board (cap down), + to the clip.
11. Push each button. Check the LEDs.
12. Put the module back in the case. Fit the gasket and the caseback.

## 8. Open risks

1. Frame opening size and pocket depth: estimated from Pluto, not measured. The LED grid and part heights depend on it.
2. LCD outline/thickness and diffuser fit: not measured.
3. Button contact goes to VCC: inferred from Sensor Watch code, not measured.
4. LED brightness in daylight at 1.2 mA, 1/4 duty: not tested. Resistors cannot be changed after assembly.
5. Q1 CJ3139K: Vgs(th) at 2-3 V not checked. Fallback: no protection.
6. JLC Standard PCBA cost and castellated surcharge: only estimated. PCB price open.
7. Toolchain: ATtiny1616 not supported by the local avr-gcc 7.3; simavr tests do not apply.
8. Crystal load caps: value not calculated (AN2648).
9. Battery clip shape and the + contact area: from Pluto pads only.
10. A158WA-specific details (screws, springs, gap to glass): not checked.

## 9. Next step: KiCad layout

- KiCad 7.0.11 is available from apt here (checked `apt-cache policy kicad`). `apt-get install --no-install-recommends kicad` = 27 packages, ≈ 83 MB download, ≈ 346 MB installed (computed from apt-cache). Symbols (171 MB) and footprints (147 MB) are extra. Do not install `kicad-packages3d` (5.7 GB). Nothing was installed.
- `kicad-cli` (KiCad 7) can export Gerbers and run DRC headless.
- Alternative: write the `.kicad_pcb` with a Python script (outline from `extract_outline.py`, footprints from the KiCad library) and check it with `kicad-cli`. Recommended: install KiCad with libraries, no 3D.
- Order of work: measure donor (risks 1-3) → schematic → layout with Pluto outline → DRC → JLC instant quote → firmware HAL port for ATtiny1616.
