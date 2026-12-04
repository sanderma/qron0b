# Build one qron0b watch

This guide shows how to build one qron0b binary wristwatch from the files in this repository.
It starts with the parts and the PCB order. It ends with a watch on your wrist.

Rule for this guide: it states only facts from this repository or from a datasheet that the author read.
Everything else is marked **not verified**.

## 1. Overview and skill level

The watch has these main parts:

- ATtiny24A microcontroller (U1)
- DS1302 real-time clock (U2) with a crystal (Y1)
- 74HC595 shift register (U3)
- A 4x4 LED matrix of 16 LEDs (D1 to D16)
- One button (SW1)
- One CR2032 coin cell in a holder (BT1)
- A 3D-printed case that takes a 22 mm GT2/GT3 style strap

Source: [README.md](README.md), [pcb/qron0b.kicad_sch](pcb/qron0b.kicad_sch).

**Skill level needed:** hobby electronics.
You must be able to hand-solder 1206 parts and SOIC chips (1.27 mm pin pitch) with a soldering iron.
You must be able to run `make` in a Linux terminal and wire an Arduino to a 6-pin header.
You do not need an assembly service.

The author of the project warns that the board has design flaws.
Read section 10 before you order parts.
See the warning in [README.md](README.md).

## 2. Tools

You need:

- Soldering iron with a fine tip, solder, flux
- Tweezers
- Magnifier or microscope
- Multimeter with a continuity (beep) mode
- Solder wick
- Hot air station (optional)
- Computer with `avr-gcc`, `avr-libc`, `avrdude` and `make`
- AVR programmer. Any AVR ISP programmer works ([firmware/README.md](firmware/README.md)). The Makefile is set up for an Arduino running "Arduino as ISP".
- Jumper wires (6) for the programmer
- 10 uF capacitor (needed for Arduino as ISP, see section 8)
- 3D printer (or a print service) for the case
- Small side cutters to trim leads

## 3. Bill of materials

The KiCad export [pcb/qron0b.csv](pcb/qron0b.csv) does **not** list BT1, Y1 and J1.
The file [pcb/production/bom.csv](pcb/production/bom.csv) lists them.
The table below combines both files and the schematic.

| Designator | Qty | Value | Footprint / package | Notes |
|---|---|---|---|---|
| U1 | 1 | ATtiny24A-SS (SSU) | SOIC-14, 3.9 x 8.7 mm, 1.27 mm pitch | The firmware is made for the ATtiny24A. The README says 44A/84A also work as MCU (not tested by this guide). |
| U2 | 1 | DS1302Z+ | SOIC-8, 3.9 x 4.9 mm, 1.27 mm pitch | Real-time clock. Generic DS1302Z parts are listed in the cost table (not verified to work in this design). |
| U3 | 1 | 74HC595 | SOIC-16, 3.9 x 9.9 mm, 1.27 mm pitch | Shift register. |
| R1 | 1 | 1.5 kOhm | 1206 | Button pull-down (from SW_RIGHT to GND). |
| R2, R3, R4, R5 | 4 | 1 kOhm | 1206 | LED row resistors. |
| C1, C2, C3, C4 | 4 | 0.1 uF | 1206 | Decoupling. |
| D1 to D16 | 16 | LED, red (KT-1206R, LCSC C49018) | 1206 | Use red (or orange/yellow). The original photos show blue, but blue Vf (2.8–3.1 V) is too close to the 3.0 V cell: with the 1 kΩ resistors it gets about 0–0.3 mA and goes dark as the cell drains. Red gets about 1 mA and stays lit down to about 2 V. |
| SW1 | 1 | Tactile switch | `SW_Tactile_SPST_NO_Straight_CK_PTS636Sx25SMTRLFS` | SMD button (name suggests C&K PTS636 series, not verified). |
| Y1 | 1 | 32.768 kHz crystal (see note) | `Crystal_C38-LF_D3.0mm_L8.0mm_Horizontal` | Through-hole, 3 mm x 8 mm cylinder. Not in the KiCad BOM. |
| BT1 | 1 | CR2032 holder | `BatteryHolder_Multicomp_BC-2001_1x2032` | Placed on the bottom (B.Cu) side. Not in the KiCad BOM. |
| J1 | 1 | 2x3 pin header, 2.54 mm | `PinHeader_2x03_P2.54mm_Vertical` | ISP header. Not in the KiCad BOM. |
| Battery | 1 | CR2032 coin cell | - | Powers the watch. |
| Strap | 1 | 22 mm GT2/GT3 style watch strap | - | From [README.md](README.md). |
| Filament | - | Any printable filament | - | For the 3 case parts. The repository gives no material. |

Notes:

- **Crystal frequency.** The schematic only says "Crystal". The DS1302 datasheet could not be downloaded when this guide was written. A 32.768 kHz crystal is the usual part for a DS1302, but this is **not verified** here. Check the DS1302 datasheet (including the required load capacitance) before you buy Y1.
- The schematic file names the battery "BT1" and the ISP header "J1". [pcb/production/bom.csv](pcb/production/bom.csv) uses the names "BAT" and "ISP". The parts are the same.
- The BOM in [pcb/production/bom.csv](pcb/production/bom.csv) has an empty "LCSC Part #" column. No part numbers are given in the repository.
- Buy a few spare 1206 parts and spare LEDs. Small parts get lost. (Suggestion.)

## 4. Cost

Prices were checked on 2026-12-04, unless marked "not verified".

| Item | Cost | Status |
|---|---|---|
| PCB: JLCPCB, 5 pcs, 2 layers, up to 10 x 10 cm | about $2 | Verified |
| PCB shipping | about $5 to $25 | **Not verified** |
| ATtiny24A-SSU | $0.77 to $1.61 | Verified (Octopart, LCSC, DigiKey) |
| DS1302Z (generic brands at LCSC, C42436898 or C2900599) | $0.11 to $0.14 | Verified |
| Other parts (74HC595, LEDs, R, C, button, crystal, holder, header, CR2032) | about $3 to $6 | **Not verified** |
| Shipping for parts | about $10 to $20 | **Not verified** |
| Strap and filament | about $5 to $10 | **Not verified** |
| **Total for one watch** | **about $25 to $60** | Mostly shipping. Partly not verified. |

The PCB price is for 5 boards, so you can build more than one watch.

## 5. Order the PCB

Board facts from [pcb/gerbers/qron0b-job.gbrjob](pcb/gerbers/qron0b-job.gbrjob):

- 2 copper layers
- Board thickness 1.6 mm
- Size 35.2 x 35.2 mm
- Finish "None" in the job file. Surface finish to order (HASL, ENIG): **not verified**. Choose it when you order.
- The job file lists the minimum track width as 0.2 mm in the "Outer" design rule block. Check this against the limits of your PCB maker (not verified).

Files to upload:

- Use [pcb/gerbers.zip](pcb/gerbers.zip). It holds the Gerber and drill files in a `gerbers/` folder.
- Warning: the files inside the zip are named `qneo-*` (the old project name). The loose files in [pcb/gerbers/](pcb/gerbers/) are named `qron0b-*`. The zip and the loose files have the same file sizes for the copper and drill files that were checked, so they seem to hold the same data. A full byte comparison was **not** done.
- A second zip, [pcb/production/qneo.zip](pcb/production/qneo.zip), uses a different file format (`.gtl`, `.gbl` and so on). It is a different export. Use only one of the two zips.
- If you want to be safe, zip the 11 Gerber/drill files from [pcb/gerbers/](pcb/gerbers/) yourself (the `.gbr` and `.drl` files). The `.gbrjob` file is optional.

Order settings:

1. Layers: 2
2. Dimensions: 35.2 x 35.2 mm (the site reads it from the files)
3. Thickness: 1.6 mm
4. Quantity: 5 (JLCPCB minimum in the cost estimate above)
5. SMT assembly: **do not** select it. This guide is for hand assembly.
6. Check the preview of the board outline and the mask. A tool such as KiCad's Gerber viewer shows the files before you pay.
7. Order.

Order notes:

- JLCPCB may add an order number to the silkscreen unless you choose otherwise (not verified).
- The board has parts on both sides: the battery holder is on the bottom side. The other parts are on the top side ([pcb/production/positions.csv](pcb/production/positions.csv), [pcb/qron0b.kicad_pcb](pcb/qron0b.kicad_pcb)).

## 6. Assembly order

Work from low parts to tall parts. Check the photos in [assets/](assets/) ([board_photo.jpeg](assets/board_photo.jpeg), [programming_header_photo.jpeg](assets/programming_header_photo.jpeg)) and the position list [pcb/production/positions.csv](pcb/production/positions.csv) as a guide.

All parts except BT1 are on the top (F.Cu) side in the PCB file. This includes the pin header J1 and the crystal Y1. BT1 is on the bottom (B.Cu) side.

Soldering tips (general suggestions, not from the repository):

- Add flux on the pads.
- Tin one pad, tack the part, then solder the other pads.
- For SOIC chips, tack one corner pin first and check the alignment of all pins. Then solder the rest.

### Step 6.1 SOIC chips

1. **U2 (DS1302Z, SOIC-8).** Pin 1 is at the dot on the chip. Match it to the pin 1 mark on the PCB.
2. **U1 (ATtiny24A, SOIC-14).** Pin 1 mark to PCB pin 1 mark.
3. **U3 (74HC595, SOIC-16).** Pin 1 mark to PCB pin 1 mark.

Pin numbers are in the schematic ([assets/schematic.png](assets/schematic.png)).
Look at the silkscreen on your board for the pin 1 marks. The silkscreen files are [pcb/gerbers/qron0b-F_Silkscreen.gbr](pcb/gerbers/qron0b-F_Silkscreen.gbr).

### Step 6.2 Resistors and capacitors (1206)

| Part | Value | Where it goes (from the schematic) |
|---|---|---|
| R1 | 1.5 kOhm | Button signal to GND |
| R2, R3, R4, R5 | 1 kOhm | One in series with each LED row |
| C1 | 0.1 uF | At U1 VCC |
| C2, C3 | 0.1 uF | At U2 VCC |
| C4 | 0.1 uF | At U3 VCC |

R1 is 1.5 kOhm. R2 to R5 are 1 kOhm. Do not mix them. Measure with the multimeter if the marking is not clear.

### Step 6.3 LEDs (D1 to D16)

LEDs have polarity. A wrong LED will not light.

- In the KiCad footprint of D1, **pad 1 is the cathode** (net LED_COL_1) and **pad 2 is the anode** (net Net-(D1-A), the row side). This was checked in [pcb/qron0b.kicad_pcb](pcb/qron0b.kicad_pcb). It is the same for D1 only. The other LEDs were not checked one by one.
- In the schematic, each LED anode connects to the row (through a row resistor). Each LED cathode connects to the column.
- Match your LED's cathode mark (see the LED datasheet) to the cathode side of the footprint. Check the silkscreen. Silkscreen polarity mark: **not verified**.
- Test each LED with the multimeter diode mode before you solder it. The LED gives a faint glow or a reading in one direction only (suggestion).
- Solder all 16 LEDs in the same direction.

### Step 6.4 Crystal Y1

1. Check the part (see the note in section 3).
2. Bend the leads to fit the through-hole pads. The footprint is "Horizontal" so the crystal lies flat on the board.
3. Solder it. Keep the heat short. Crystals can be damaged by long heat (suggestion).
4. Y1 has no polarity (schematic: two-pin crystal).

### Step 6.5 Button SW1

Solder SW1. It is an SMD part with a "Straight" footprint name. Check that the button clicks and is not skewed.

### Step 6.6 Pin header J1 (ISP)

- J1 is a 2x03, 2.54 mm pin header ([pcb/qron0b.kicad_pcb](pcb/qron0b.kicad_pcb), footprint "Vertical", on the top side).
- Does J1 fit inside the case? **Not verified.** The case files in [cad/](cad/) were not opened in FreeCAD for this guide, and the repository gives no clearance numbers. The bounding box of the printed parts was read from the STL files: Bottom about 48 x 37 mm, Top and TopGlass about 41.4 x 38 mm. Compare these with the PCB size (35.2 x 35.2 mm) and the header height.
- The photo [assets/programming_header_photo.jpeg](assets/programming_header_photo.jpeg) shows a 2x3 socket on the board next to the battery holder. This does not match the PCB file, which puts J1 on the top side. Which side to use: **not verified**.
- Safe option: solder J1 only for flashing. Flash the watch (section 8). Then remove J1 or cut it flat before you close the case. A flat header (low profile) may also help. This is a suggestion.

### Step 6.7 Battery holder BT1

BT1 goes on the bottom side (B.Cu). Solder it last.
Do not put the battery in yet.

## 7. Inspection and first power checks (battery out)

Do this before you insert a battery.

1. Look at all solder joints with a magnifier. Look for bridges between the pins of U1, U2 and U3.
2. Set the multimeter to continuity mode.
3. Measure between the **3V** net and **GND**. Good test points: pin 1 and pin 14 of U1 (VCC and GND); pin 2 (VCC) and pin 6 (GND) of J1. You must **not** hear a beep. A beep means a short. Find and fix it first.
4. Measure the resistance between 3V and GND. Expect a high value. (A low reading of a few ohms is a short. An exact good value: not verified.)
5. Check that the pins of J1 reach the right chip pins. From the schematic ([assets/schematic.png](assets/schematic.png)):

| J1 pin | Signal | Goes to (U1 pin) |
|---|---|---|
| 1 | MISO | PA5, pin 8 |
| 2 | VCC | 3V |
| 3 | SCK | PA4, pin 9 |
| 4 | MOSI | PA6, pin 7 |
| 5 | RST | PB3 /RESET, pin 4 |
| 6 | GND | GND |

The U1 pin numbers come from [assets/schematic.png](assets/schematic.png). The header pinout is the standard AVR ISP-6 one (MISO 1, VCC 2, SCK 3, MOSI 4, RST 5, GND 6). It is the same as the KiCad `AVR-ISP-6` symbol in the schematic. Beep-test RST, SCK, MISO and MOSI between J1 and U1 before you flash.

6. Insert the battery only after the checks pass. Observe the **+** mark on the holder. See the photo [assets/programming_header_photo.jpeg](assets/programming_header_photo.jpeg).
7. First power: with a multimeter, check the voltage at U1 VCC to GND. A fresh CR2032 should be near 3 V (general fact, not from the repository). If the part gets hot, remove the battery at once.

If you flash with a programmer that powers the board (Arduino 5 V on VCC), take the battery out first. Do not connect two supplies at the same time. (Suggestion.)

## 8. Flash the firmware

### 8.1 Build

On a Linux computer with `avr-gcc`:

```sh
cd firmware
make
```

The build makes `build/main.hex`. The build was tested with Debian avr-gcc 7.3. It gave **2002 bytes, 97.8% of the ATtiny24A flash**.

Note: [README.md](README.md) says the firmware is 1916 bytes. The current build is larger (2002 bytes). The ATtiny24A has 2 KB flash. Little room is left for changes (see section 10).

Alternative: `./build.sh` in the `firmware` folder. The Makefile and `build.sh` use different flags. Use the Makefile.

### 8.2 Wire the programmer (Arduino as ISP)

The Makefile uses `avrdude -c arduino -p t24 -b 19200`. See [firmware/Makefile](firmware/Makefile). The programmer type is "arduino".

Steps:

1. Load the "ArduinoISP" example sketch on the Arduino (from the Arduino IDE examples; not part of this repository, not verified here).
2. Put a **10 uF capacitor between the Arduino RESET pin and GND** after you upload the sketch. This stops the Arduino from resetting when avrdude connects ([firmware/README.md](firmware/README.md)). Check the capacitor polarity: the minus side goes to GND (general practice).
3. Wire the Arduino to J1. J1 uses the standard AVR ISP-6 pinout. The Arduino pins below are the usual ArduinoISP pins for an Uno/Nano type board (**not verified** in this repository; check the comments in the ArduinoISP sketch):

| J1 pin | Signal | Arduino (usual ArduinoISP pin) |
|---|---|---|
| 1 | MISO | D12 |
| 2 | VCC | 5V or 3.3V (see note) |
| 3 | SCK | D13 |
| 4 | MOSI | D11 |
| 5 | RST | D10 |
| 6 | GND | GND |

Power note: the ATtiny24A datasheet gives an operating voltage of 1.8 to 5.5 V. Whether the DS1302 and the rest of the board work at 5 V while you flash: **not verified**. The simplest option is to use the Arduino 3.3 V pin if your board has one. You can also power from the CR2032 and leave the programmer VCC pin open. This is a suggestion; **not verified**.

Pin 1 of J1: the standard AVR ISP-6 pinout is used. Check which hole is pin 1 on your board (square pad or silkscreen mark; **not verified**) before you plug in the wires. Test with a multimeter.

### 8.3 First flash (fuses and firmware)

Find the serial port of the Arduino. The Makefile uses `/dev/ttyUSB0` by default (`PORT=USB0`). Change it if needed, for example `PORT=ACM0`.

```sh
cd firmware
make flash_fuses            # first flash: writes lfuse 0x62 and the firmware
make flash_fuses PORT=ACM0  # if your Arduino is /dev/ttyACM0
```

Later flashes need only the firmware:

```sh
make flash
```

What `lfuse 0x62` means (from the ATtiny24A datasheet, Table 19-5 and section 6.2.6):

- Binary 0110 0010.
- CKDIV8 = 0 (programmed): the clock is divided by 8.
- CKOUT = 1 (unprogrammed): no clock output.
- SUT1:0 = 10: the start-up time of the default setting.
- CKSEL3:0 = 0010: calibrated internal 8 MHz oscillator.
- Result: 8 MHz / 8 = **1 MHz system clock**. This matches `F_CPU 1000000UL` in [firmware/src/config.h](firmware/src/config.h).
- 0x62 is also the factory default fuse value of the chip (datasheet, section 6.2.6). So `make flash_fuses` should not change a new chip.

If avrdude cannot connect, see section 10.

## 9. Test

1. Insert the CR2032 battery (if you removed it).
2. The watch sleeps by default. The display is off ([README.md](README.md)).
3. **Read the time.** Click the button. The LED matrix shows the time for 10 seconds.
   - The matrix shows 4 columns: tens of hour, ones of hour, tens of minute, ones of minute (HH:MM).
   - Each column is a BCD digit. The bottom LED is 1, then 2, then 4, and the top LED is 8.
   - An example: a column with the bottom LED and the 4 LED lit means 5.
   - See the pictures in [assets/qron0b_time_examples.png](assets/qron0b_time_examples.png).
4. **Set the time** (while the watch is awake):
   1. Long press the button. The whole matrix flashes for about 0.5 seconds. This is edit mode.
   2. The first column (tens of hour) flashes. It may not flash if it is 0.
   3. Press once to add 1 to the digit. The digit wraps by itself (for example 0 to 2 for the tens of hour).
   4. Long press to go to the next digit.
   5. Long press on the last column (ones of minute) saves the time to the RTC and leaves edit mode.
5. Wait a few minutes. Click again. Check that the time keeps running. This tests the crystal and the RTC.
6. After setting the time, check the time again after an hour and after a day, if you can. Drift: **not verified** for this design.

## 10. Case

Files in [cad/](cad/):

- [cad/qron0b-Bottom.stl](cad/qron0b-Bottom.stl): base. It takes a 22 mm GT2/GT3 style strap ([README.md](README.md)).
- [cad/qron0b-Top.stl](cad/qron0b-Top.stl): top part.
- [cad/qron0b-TopGlass.stl](cad/qron0b-TopGlass.stl): top "glass".
- [cad/qron0b.FCStd](cad/qron0b.FCStd): the FreeCAD source file.

The case has two parts: the bottom base and the top "glass". They connect with a clip system ([README.md](README.md)). The repository does not say how the file "Top" and the file "TopGlass" relate. The two STL files have about the same bounding box (about 41.4 x 38 mm). Which one is the top "glass" and which one is a frame: **not verified**. Open the files in a slicer and in FreeCAD, and read the techdraw/exploded pictures in [assets/freecad_exploded_screenshot.png](assets/freecad_exploded_screenshot.png) and [assets/freecad_techdraw.png](assets/freecad_techdraw.png).

Print settings: **the repository gives no print settings** (no material, layer height, infill or orientation).
Cautious suggestions only (not verified for this model):

- Print a test of the Bottom part first to check the fit of the strap pins and the clip.
- Use a small layer height for the top "glass" part if you want a clear window. A clear or translucent material may help the LEDs show. (Suggestion.)
- Print the parts in the orientation that your slicer suggests, and check for supports.
- Do not clean the parts with strong heat near the PCB.

Final assembly (general steps; **not verified** against the case design):

1. Test the PCB first (sections 7 to 9).
2. Decide about J1 (see section 6.6). Remove it if it does not fit.
3. Fit the PCB into the case. Check the button position against the case. Check that the battery holder side matches the case.
4. Fit the "glass" and close the clip system. Do not force it.
5. Put the 22 mm strap on the spring bars. The spring bars are not in the parts list of the repository. Buy them with the strap if the strap does not have them. (Suggestion.)

## 11. Troubleshooting and known pitfalls

- **Design flaws.** The author says the board "contains many design flaws (although mostly small)" and "don't expect everything to go smoothly" ([README.md](README.md)). The repository does not list the flaws.
- **Flash is almost full.** The firmware uses 2002 of 2048 bytes (97.8%). Changes to the code may not fit. Check `make size` after every change. The README text says 1916 bytes; this is out of date.
- **avrdude cannot connect ("not in sync", wrong signature).**
  - Check the 10 uF capacitor on the Arduino RESET pin.
  - Check the 6 wires against the J1 pinout.
  - Check that the battery is out, or that the supply is correct.
  - Check the serial port (`PORT=`).
  - Check U1 solder joints for bridges.
  - The Makefile uses `-B 50` and `-F` (it forces avrdude to ignore a signature mismatch). The `-F` flag can hide a wrong chip. Remove it for a test if you want avrdude to check the chip signature.
- **The Makefile sets the baud rate to 19200** and the programmer type to `arduino`. This is the ArduinoISP setup. A different programmer needs a different `-c` option (edit the Makefile; not verified for other programmers).
- **Nothing on the display after a button click.**
  - Check the battery voltage.
  - Check the LED direction (section 6.3).
  - Check the button, R1 and the SW_RIGHT line.
  - Check U3 (74HC595) pins and C4.
- **Time does not keep running or the time is random.** Check the crystal Y1, the DS1302 (U2) pins and C2/C3. The crystal type: see section 3 (not verified).
- **Some LEDs do not light.** One LED may be reversed, or a row or column solder joint is open.
- **Pin header and case.** See section 6.6. Fit: not verified.
- **Repository differences to know:**
  - The zip files use the old name `qneo`; the loose Gerber files use `qron0b`.
  - [pcb/production/bom.csv](pcb/production/bom.csv) and [pcb/qron0b.csv](pcb/qron0b.csv) use different names for the same parts.
  - [pcb/production/bom.csv](pcb/production/bom.csv) has no LCSC part numbers.
  - The README firmware size (1916 bytes) differs from the current build (2002 bytes).
  - [firmware/README.md](firmware/README.md) mentions `flasn.sh`. The real file is `flash.sh`.
  - [pcb/production/positions.csv](pcb/production/positions.csv) does not list J1 and SW1.
  - The photo of the header does not clearly match the PCB file (see section 6.6).
