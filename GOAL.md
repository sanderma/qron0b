# GOAL

## What
Build one working qron0b binary wristwatch from this repository, in an improved version:

1. **Build guide** (`BUILD.md`): parts with real order numbers and prices, PCB order steps, soldering order, flashing, testing, case assembly, known pitfalls. Only checked facts.
2. **Firmware fixes**, on the existing PCB (no respin):
   - Edit mode times out after no input.
   - All four matrix columns get equal on-time (no column left on during idle delays).
   - RTC refresh and display after setting the time work correctly.
   - Detect a halted / invalid RTC at power-up and go to edit mode.
   - Correct DS1302 write-protect handling and register masks.
   - Target the ATtiny44A (pin-compatible, 4 KB flash); still build for the ATtiny24A if it fits.
3. **CNC aluminium case** (6061, bead-blasted and anodized): screw-fixed caseback with O-ring, mineral glass window in a recess with gasket, spring-bar lugs for 22 mm straps, actuator for the top-facing tact switch, room for all parts. Delivered as STEP + STL files ready for a CNC instant quote.

## Why
The README shows the product but not how to build it. The review found firmware bugs that can drain the battery, and the printed case is the weakest part of the watch.

## Hard constraints
- Quantity: 1 or 2 watches, for personal use. Not for sale (no product certification, no volume pricing).
- PCB stays as is (no KiCad changes).
- Only checked facts in docs; if something cannot be checked, say why.
- The case must fit the existing 35 x 35 mm PCB and its part heights (crystal is the tallest part on top, 3 mm).
- Firmware must keep sleep current at the datasheet floor (power-down, WDT off where possible).
- Keep the original files; add the new case next to them.
