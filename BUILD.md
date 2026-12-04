# Build one qron0b watch

This guide shows how to build one qron0b binary wristwatch from the files in this repository.
It starts with the parts and the PCB order. It ends with a watch on your wrist.

The guide states checked facts only. The sources are this repository, the datasheets and the shop pages.
The prices are in [COST.md](COST.md).

## 1. Overview and skill level

The watch has these main parts:

- ATtiny44A microcontroller (U1). The ATtiny24A also works.
- DS1302 real-time clock (U2) with a 32.768 kHz crystal (Y1)
- 74HC595 shift register (U3)
- A 4x4 LED matrix of 16 red LEDs (D1 to D16)
- One button (SW1)
- One CR2032 coin cell in a holder (BT1)
- A CNC aluminium case (main design) or a 3D-printed case. Both take a 22 mm strap.

Board facts: 35 x 35 mm (35.2 mm with the outline line), 2 copper layers, 1.6 mm thick.

Source: [README.md](README.md), [pcb/qron0b.kicad_sch](pcb/qron0b.kicad_sch).

**Skill level needed:** hobby electronics.
You must be able to hand-solder 1206 parts and SOIC chips (1.27 mm pin pitch).
You must be able to run `make` in a Linux terminal and wire an Arduino to a 6-pin header.
You do not need an assembly service.

The author of the project warns that the board has design flaws ([README.md](README.md)).
Read section 11 before you order parts.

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
- 10 uF capacitor (for Arduino as ISP, see section 8)
- A 2x3 2.54 mm pogo-pin adapter (CNC case), or a 2x3 header (printed case)
- Small side cutters to trim leads
- 3D printer, only for the printed case
- For the CNC case: M1.6 hex key, feeler gauge 0.45 mm, UV glass adhesive or 2-part epoxy, retaining compound (Loctite 638 or similar), silicone grease

## 3. Bill of materials

The KiCad export [pcb/qron0b.csv](pcb/qron0b.csv) does not list BT1, Y1 and J1.
The file [pcb/production/bom.csv](pcb/production/bom.csv) lists them, but it has no LCSC numbers.
The table below uses the real parts from [COST.md](COST.md).
MOQ is the minimum order quantity at that shop.

| Designator | Qty | Part | Shop number (MOQ) | Package | Notes |
|---|---|---|---|---|---|
| U1 | 1 | ATtiny44A-SSU | LCSC C412819 (1) | SOIC-14, 3.9 x 8.7 mm, 1.27 mm pitch | Pin-compatible with the ATtiny24A. The firmware builds for both. |
| U2 | 1 | DS1302Z (IDCHIP) | LCSC C42436898 (5) | SOIC-8, 3.9 x 4.9 mm | Real-time clock. VCC1 and VCC2 are both tied to +3V0, so there is no backup supply. |
| U3 | 1 | 74HC595D (Nexperia) | LCSC C5947 (5) | SOIC-16, 3.9 x 9.9 mm | Shift register. |
| R1 | 1 | 1.5 kOhm | LCSC C26030 (100) | 1206 | Button pull-down (from SW_RIGHT to GND). |
| R2, R3, R4, R5 | 4 | 1 kOhm | LCSC C4410 (100) | 1206 | LED row resistors. |
| C1, C2, C3, C4 | 4 | 100 nF | LCSC C24497 (20) | 1206 | Decoupling. |
| D1 to D16 | 16 | LED, red, KT-1206R | LCSC C49018 (50) | 1206 | Use red (or orange/yellow). The original photos show blue, but blue Vf (2.8 to 3.1 V) is too close to the 3.0 V cell. With the 1 kOhm resistors a blue LED gets about 0 to 0.3 mA and goes dark as the cell drains. Red gets about 1 mA and stays lit down to about 2 V. |
| SW1 | 1 | C&K PTS636SK25SMTRLFS | LCSC C2689642 (5) | SMD tact switch | Matches the footprint `SW_Tactile_SPST_NO_Straight_CK_PTS636Sx25SMTRLFS`. |
| Y1 | 1 | 32.768 kHz crystal, CL 6 pF, TROQ RNB32768118 | LCSC C19173168 (5) | Through-hole, 3 x 8 mm cylinder, horizontal | See the crystal note below. |
| BT1 | 1 | BC-2001 CR2032 clip | Farnell NL 2064713 (1), EUR 0.50 | `BatteryHolder_Multicomp_BC-2001_1x2032` | Exact footprint part. On the bottom side. |
| J1 | 1 | 2x3 pin header, 2.54 mm | LCSC C65114 (10) | `PinHeader_2x03_P2.54mm_Vertical` | ISP header. Do not fit it with the CNC case (see 6.6). |
| Battery | 1 | CR2032 | - | - | Powers the watch. |
| Strap | 1 | 22 mm strap with spring bars | Amazon.nl B0F5H8JCV8 | - | Strap in [COST.md](COST.md). |
| Case | 1 | CNC case, or printed case | - | - | See section 10. |

Notes:

- **Crystal.** The DS1302 datasheet (Table 1, p. 5) gives a load capacitance of 6 pF. The DS1302 oscillator needs no external load capacitors. Buy a 6 pF crystal. A 12.5 pF crystal has the wrong load and runs inaccurately. Do not use it.
- **Battery clip.** The BC-2001 has no keying. The CR2032 can go in reversed, and the board has no protection against it. See 7.6.
- The schematic names the battery "BT1" and the ISP header "J1". [pcb/production/bom.csv](pcb/production/bom.csv) uses "BAT" and "ISP". The parts are the same.
- Buy a few spare 1206 parts. Small parts get lost. The LED, resistor and capacitor MOQs already give spares.

## 4. Cost

[COST.md](COST.md) has the full ledger with sources.

- The LCSC parts for one watch cost €2.78. The order at minimum quantities costs €10.06, including the €2.77 handling fee for orders below US$15.
- LCSC charges EU import duty on EU parcels: EUR 3 per product category, and EUR 2 per customs line from 2026-11-01. For this BOM the duty is higher than the parts. An EU seller (TME, Farnell) for the whole BOM avoids it.
- The CNC case prices are in [COST.md](COST.md).

## 5. Order the PCB

Board facts from [pcb/gerbers/qron0b-job.gbrjob](pcb/gerbers/qron0b-job.gbrjob):

- 2 copper layers
- Board thickness 1.6 mm
- Size 35 x 35 mm (35.2 x 35.2 mm with the outline line)
- The job file sets no surface finish. Choose it when you order (HASL or ENIG).
- Minimum track width in the job file: 0.2 mm.

Files to upload:

- Use [pcb/gerbers.zip](pcb/gerbers.zip). Its files are the same as the loose files in [pcb/gerbers/](pcb/gerbers/). The names inside the zip start with `qneo-` (the old project name). The loose files start with `qron0b-`.
- The second zip, [pcb/production/qneo.zip](pcb/production/qneo.zip), is the same board. Only the silkscreen is different. Use only one of the two zips.
- You can also zip the 11 Gerber and drill files from [pcb/gerbers/](pcb/gerbers/) yourself (`.gbr` and `.drl`). The `.gbrjob` file is optional.

Order settings:

1. Layers: 2
2. Dimensions: 35 x 35 mm (the site reads them from the files)
3. Thickness: 1.6 mm
4. Quantity: 5 (the JLCPCB minimum)
5. SMT assembly: do not select it. This guide is for hand assembly.
6. Check the preview of the board outline and the mask. KiCad's Gerber viewer shows the files before you pay.
7. Order.

The board has parts on both sides. The battery holder is on the bottom side. The other parts are on the top side ([pcb/production/positions.csv](pcb/production/positions.csv), [pcb/qron0b.kicad_pcb](pcb/qron0b.kicad_pcb)).

## 6. Assembly order

Work from low parts to tall parts.
Use the photos in [assets/](assets/) ([board_photo.jpeg](assets/board_photo.jpeg), [programming_header_photo.jpeg](assets/programming_header_photo.jpeg)) and [pcb/production/positions.csv](pcb/production/positions.csv) as a guide.

Soldering tips:

- Add flux on the pads.
- Tin one pad, tack the part, then solder the other pads.
- For SOIC chips, tack one corner pin first and check the alignment of all pins. Then solder the rest.

### Step 6.1 SOIC chips

1. **U2 (DS1302Z, SOIC-8).** Pin 1 is at the dot on the chip. Match it to the pin 1 mark on the PCB.
2. **U1 (ATtiny44A, SOIC-14).** Pin 1 mark to PCB pin 1 mark.
3. **U3 (74HC595, SOIC-16).** Pin 1 mark to PCB pin 1 mark.

Pin numbers are in the schematic ([assets/schematic.png](assets/schematic.png)).
The silkscreen is in [pcb/gerbers/qron0b-F_Silkscreen.gbr](pcb/gerbers/qron0b-F_Silkscreen.gbr).

### Step 6.2 Resistors and capacitors (1206)

| Part | Value | Where it goes (from the schematic) |
|---|---|---|
| R1 | 1.5 kOhm | Button signal to GND |
| R2, R3, R4, R5 | 1 kOhm | One in series with each LED row |
| C1 | 100 nF | At U1 VCC |
| C2, C3 | 100 nF | At U2 VCC |
| C4 | 100 nF | At U3 VCC |

R1 is 1.5 kOhm. R2 to R5 are 1 kOhm. Do not mix them. Measure them if the marking is not clear.

### Step 6.3 LEDs (D1 to D16)

LEDs have polarity. A wrong LED will not light.

- In the KiCad footprint of D1, **pad 1 is the cathode** (net LED_COL_1). **Pad 2 is the anode** (net Net-(D1-A), the row side). This was checked in [pcb/qron0b.kicad_pcb](pcb/qron0b.kicad_pcb) for D1 only.
- In the schematic, each LED anode connects to a row (through a row resistor). Each LED cathode connects to a column.
- Match the cathode mark of your LED to the cathode side of the footprint.
- Test each LED with the multimeter diode mode before you solder it. It gives a faint glow or a reading in one direction only.
- Solder all 16 LEDs in the same direction.

### Step 6.4 Crystal Y1

1. Check that the crystal is 32.768 kHz, 6 pF (see the note in section 3).
2. Bend the leads to fit the through-hole pads. The footprint is "Horizontal", so the crystal lies flat on the board.
3. Solder it with short heat. Long heat can damage a crystal.
4. Y1 has no polarity.

The crystal is the tallest part on the top side (top at 4.6 mm above the PCB underside).

### Step 6.5 Button SW1

Solder SW1. Check that the button clicks and is not skewed.
With the CNC case the pusher presses on SW1, so a skewed switch can jam the pusher.

### Step 6.6 ISP header J1

- **CNC case: do not fit J1.** Only 3.9 mm of space is free under the board at J1. A standard 2x3 socket (8.5 mm) does not fit. Flash the watch before you close the case. Press a 2x3 2.54 mm pogo-pin adapter onto the J1 holes, or hold a header in the holes. Solder stubs on the top side must stay at 1.0 mm or lower.
- **Printed case:** fit the 2x3 socket on the back, through the floor opening. The photo [assets/programming_header_photo.jpeg](assets/programming_header_photo.jpeg) shows this.

### Step 6.7 Battery holder BT1

BT1 goes on the bottom side. Solder it last.
Do not put the battery in yet.

## 7. Inspection and first power checks (battery out)

Do this before you insert a battery.

1. Look at all solder joints with a magnifier. Look for bridges between the pins of U1, U2 and U3.
2. Set the multimeter to continuity mode.
3. Measure between the **+3V0** net and **GND**. Good test points are pin 1 and pin 14 of U1 (VCC and GND). You must **not** hear a beep. A beep means a short. Find and fix it first.
4. Measure the resistance between +3V0 and GND. A reading of a few ohms is a short.
5. Beep-test the ISP lines between the J1 holes and U1. The pinout is the standard AVR ISP-6 one. It is the same as the KiCad `AVR-ISP-6` symbol in the schematic ([assets/schematic.png](assets/schematic.png)).

| J1 pin | Signal | Goes to (U1 pin) |
|---|---|---|
| 1 | MISO | PA5, pin 8 |
| 2 | VCC | +3V0 |
| 3 | SCK | PA4, pin 9 |
| 4 | MOSI | PA6, pin 7 |
| 5 | RST | PB3 /RESET, pin 4 |
| 6 | GND | GND |

6. **Battery polarity.** The BC-2001 has no keying, so the CR2032 can go in reversed. The board has no protection. Insert the cell with **+ up**. Before that, beep-test that BT1 pad 1 (+) connects to the +3V0 net. See the photo [assets/programming_header_photo.jpeg](assets/programming_header_photo.jpeg).
7. First power: measure the voltage between U1 VCC and GND. A fresh CR2032 gives about 3 V. If a part gets hot, remove the battery at once.

If your programmer powers the board (Arduino on VCC), take the battery out first. Do not connect two supplies at the same time.

## 8. Flash the firmware

### 8.1 Build

On a Linux computer with `avr-gcc`:

```sh
cd firmware
make                                      # ATtiny44A (default)
make MCU=attiny24a AVRDUDE_PART=t24       # ATtiny24A
```

The default is `MCU=attiny44a` with `AVRDUDE_PART=t44`.
The output goes to `build/<mcu>/`, for example `build/attiny44a/main.hex`.
The firmware is **1976 bytes (48%)** on the ATtiny44A and **1968 bytes** on the ATtiny24A.
`make size` shows the size.
You can also use `./build.sh` in the `firmware` folder. It calls `make` and passes extra arguments on.

### 8.2 Wire the programmer (Arduino as ISP)

The Makefile uses `avrdude -c arduino -b 19200 -B 50`. See [firmware/Makefile](firmware/Makefile).

1. Load the "ArduinoISP" example sketch on the Arduino (from the Arduino IDE examples).
2. After the upload, put a **10 uF capacitor between the Arduino RESET pin and GND**. The minus side goes to GND. This stops the Arduino from resetting when avrdude connects ([firmware/README.md](firmware/README.md)).
3. Wire the Arduino to the J1 holes. The Arduino pins below are the standard ArduinoISP pins for an Uno or Nano board.

| J1 pin | Signal | Arduino pin |
|---|---|---|
| 1 | MISO | D12 |
| 2 | VCC | 5V |
| 3 | SCK | D13 |
| 4 | MOSI | D11 |
| 5 | RST | D10 |
| 6 | GND | GND |

Take the battery out and power the board from the Arduino 5V pin. An Uno or Nano drives its signal pins at 5 V, so the board must also run at 5 V: a 3.3 V or 3 V board supply puts the inputs above VCC + 0.5 V (ATtiny absolute maximum). All three chips are rated for 5 V (ATtiny44A 1.8–5.5 V, DS1302 2.0–5.5 V, 74HC595 2–6 V). Never connect the programmer VCC while the CR2032 is in: it would charge the lithium cell.
Check which hole is pin 1 on your board (square pad or silkscreen mark) before you connect the wires.

### 8.3 First flash (fuses and firmware)

The Makefile uses `/dev/ttyUSB0` by default (`PORT=USB0`). Change it if needed, for example `PORT=ACM0`.

```sh
cd firmware
make flash_fuses            # first flash: writes lfuse 0x62 and the firmware
make flash_fuses PORT=ACM0  # if your Arduino is /dev/ttyACM0
```

Later flashes need only the firmware:

```sh
make flash
```

For the ATtiny24A, add `MCU=attiny24a AVRDUDE_PART=t24` to every command.

avrdude checks the chip signature. The Makefile no longer uses `-F`. A wrong chip or a wrong `AVRDUDE_PART` stops the flash.

| Chip | Signature | `AVRDUDE_PART` |
|---|---|---|
| ATtiny44A | 1E 92 07 | t44 |
| ATtiny24A | 1E 91 0B | t24 |

What `lfuse 0x62` means (ATtiny24A datasheet, Table 19-5):

- Binary 0110 0010.
- CKDIV8 = 0 (programmed): the clock is divided by 8.
- CKOUT = 1 (unprogrammed): no clock output.
- SUT1:0 = 10: the default start-up time.
- CKSEL3:0 = 0010: calibrated internal 8 MHz oscillator.
- Result: 8 MHz / 8 = **1 MHz system clock**. This matches `F_CPU 1000000UL` in [firmware/src/config.h](firmware/src/config.h).
- 0x62 is the factory default. On a new chip `make flash_fuses` does not change the fuses.

If avrdude cannot connect, see section 11.

## 9. Firmware behavior and test

### 9.1 Behavior

- The watch sleeps by default. The display is off.
- **Click:** the matrix shows the time for 10 s. Then the watch goes back to deep sleep.
- **Long press** while the time is shown: edit mode. All LEDs flash once. Then the column that you edit blinks.
  - Click to add 1 to the digit. The digit wraps by itself.
  - Long press to go to the next digit.
  - A long press on the last digit (ones of minute) saves the time to the RTC. The new time shows for 10 s.
- **Time-out:** edit mode ends after 30 s without a key event. The edits are discarded.
- **Halted or invalid RTC at power-up** (for example after a battery change): the watch starts at 00:00 in edit mode.
- On the first boot after a flash that erased the EEPROM, the RTC is set to the compile time ([firmware/README.md](firmware/README.md)).

How to read the matrix:

- The matrix has 4 columns: tens of hour, ones of hour, tens of minute, ones of minute (HH:MM).
- Each column is a BCD digit. The bottom LED is 1, then 2, then 4. The top LED is 8.
- Example: a column with the bottom LED and the 4 LED lit means 5.
- See [assets/qron0b_time_examples.png](assets/qron0b_time_examples.png).

### 9.2 Sleep current

The firmware sleeps in power-down mode and turns the watchdog off in sleep. Datasheet figures for the floor:

- ATtiny: 0.13 uA typical in power-down with the WDT off.
- DS1302: 0.2 to 0.3 uA at 2 V.
- 74HC595: the datasheet gives no figure below 6 V.

A measurement of the whole watch has not been made.

### 9.3 Test

1. Insert the CR2032 with + up (see 7.6).
2. Click the button. The matrix shows the time.
3. Set the time as described in 9.1.
4. Wait a few minutes. Click again. Check that the time keeps running. This tests the crystal and the RTC.
5. Check the time again after an hour and after a day.

## 10. Case

### 10.1 CNC aluminium case (main design)

Files are in [cad/cnc/](cad/cnc/). The full details, tolerances and ordering notes are in [cad/cnc/README.md](cad/cnc/README.md). The checks are in [cad/cnc/check_report.txt](cad/cnc/check_report.txt).

The case is a middle case with a fixed glass window, a vertical pusher above SW1 and four 22 mm lugs. A caseback closes it with 4 screws and an O-ring. The PCB does not change.

| Part | Qty | Spec |
|---|---|---|
| Middle case | 1 | 6061-T6, `qron0b_middle_case.step` |
| Caseback | 1 | 6061-T6, `qron0b_caseback.step` |
| Pusher stem | 1 | Stainless steel, turned, `qron0b_pusher_stem.step` |
| Pusher cap | 1 | Stainless steel, turned, `qron0b_pusher_cap.step` |
| Glass | 1 | Flat mineral glass, **23.6 x 16.0 x 1.0 mm, rectangular, custom cut**, corner R1.5 |
| Caseback O-ring | 1 | 43.0 x 1.0 mm (ID x cross-section), NBR 70 |
| Pusher O-ring | 1 | 1.5 x 0.6 mm, NBR or FKM |
| Screws | 4 | M1.6 x 4, ISO 4762, A2 or A4 stainless |
| Foam ring | 1 | 0.5 mm closed-cell foam, 34.8 mm outer, 33.0 mm inner |
| Spring bars | 2 | 22 mm, 1.5 mm body, 0.8 mm tips |

Finish: bead blast, then Type II anodize. Mask the M1.6 threads. The pusher bore must be 2.5 H8 after anodize.
Main size: body 41.0 x 41.0 mm, 49.6 mm lug to lug, 11.45 mm high (12.70 mm with the pusher cap).

**Assembly order**

1. Deburr and clean the anodized parts. Chase the M1.6 threads if anodize is in them.
2. **Glass:** put a thin bead of adhesive on the shelf and place the glass flush with the top face. Cure it. Remove squeeze-out inside.
3. **Pusher:** grease the 1.5 x 0.6 O-ring and fit it on the stem. Push the stem up through the bore **from inside**, until the foot sits in the spot face. Press the cap on with retaining compound. Leave 0.45 mm between the cap and the case top (use a 0.45 mm feeler gauge). Let it cure.
4. **PCB:** flash and test it first (sections 7 to 9). Do not leave J1 fitted. Fit the CR2032. Drop the board in **LEDs first**.
5. **Check the board orientation.** The pocket is square, so the board can go in rotated. SW1 must be under the pusher. Y1 must be at the corner relief. Press the pusher and check the click.
6. Stick the foam ring onto the caseback rim.
7. Grease the 43 x 1 O-ring lightly and lay it into the caseback groove.
8. Put the caseback on. Tighten the 4 screws crosswise, lightly (about 0.1 N·m).
9. Fit the spring bars and the strap.

**Tips**

- The ledge that holds the board sits on solder mask over traces. Anodize is an insulator. A 0.1 mm Kapton ring on the ledge adds safety if the anodize is scratched.
- Test the pusher on the first case. The switch bottoms after 0.25 mm of travel, and the cap touches the case at 0.40 mm. If the click is weak, change the 0.45 mm cap gap before the retaining compound cures.

**Battery change:** remove the 4 screws and the caseback. Slide the coin out of the clip and fit the new one with + up. Refit the caseback with its O-ring. The time is lost. The DS1302 clock-halt bit has no defined state at power-up (datasheet p. 7): if it comes up halted or with an invalid time, the watch starts at 00:00 in edit mode (see 9.1); otherwise set the time with a long press.

### 10.2 Printed case (alternative)

Files are in [cad/](cad/):

- [cad/qron0b-Bottom.stl](cad/qron0b-Bottom.stl): base. It takes a 22 mm GT2/GT3 style strap.
- [cad/qron0b-Top.stl](cad/qron0b-Top.stl): top part with an open window.
- [cad/qron0b-TopGlass.stl](cad/qron0b-TopGlass.stl): the same top part with a 0.65 mm window plate.
- [cad/qron0b.FCStd](cad/qron0b.FCStd): the FreeCAD source file.

The parts connect with a clip system ([README.md](README.md)). The bounding boxes are about 48 x 37 mm (Bottom) and 41.4 x 38 mm (Top and TopGlass).
The repository gives no print settings. See [assets/freecad_exploded_screenshot.png](assets/freecad_exploded_screenshot.png) and [assets/freecad_techdraw.png](assets/freecad_techdraw.png) for the layout.

Assembly:

1. Test the PCB first (sections 7 to 9).
2. Fit the PCB into the case. Check the button position and the side of the battery holder.
3. Fit the top part and close the clip system. Do not force it.
4. Put the 22 mm strap on the spring bars.

## 11. Troubleshooting and known issues

**Known issues of the design**

- The board has design flaws. The author says "don't expect everything to go smoothly" ([README.md](README.md)).
- The hour can show a wrong value for up to 1 s at the hour rollover.
- There is no reverse-battery protection. A reversed CR2032 is applied to the board. See 7.6.
- There is no RTC backup supply. VCC1 and VCC2 of the DS1302 are both on +3V0. After a battery change the time is lost.

**avrdude cannot connect ("not in sync", wrong signature)**

- Check the 10 uF capacitor on the Arduino RESET pin.
- Check the 6 wires against the J1 pinout.
- Check that the battery is out, or that only one supply is connected.
- Check the serial port (`PORT=`).
- Check the U1 solder joints for bridges.
- Check the chip: for an ATtiny24A you must pass `MCU=attiny24a AVRDUDE_PART=t24`. A signature mismatch stops the flash.

**Other problems**

- The Makefile sets the programmer to `arduino` at 19200 baud. A different programmer needs a different `-c` option. Edit the Makefile.
- **Nothing on the display after a click.** Check the battery voltage and the battery polarity. Check the LED direction (6.3). Check the button, R1 and the SW_RIGHT line. Check U3 pins and C4.
- **The time does not keep running, or it is random.** Check the crystal Y1 (32.768 kHz, 6 pF), the U2 pins and C2 and C3.
- **Some LEDs do not light.** One LED may be reversed, or a row or column solder joint is open.
- **The pusher does not click the switch (CNC case).** See the tips in 10.1.

**Repository differences to know**

- The zip files use the old name `qneo`. The loose Gerber files use `qron0b`.
- [pcb/production/bom.csv](pcb/production/bom.csv) and [pcb/qron0b.csv](pcb/qron0b.csv) use different names for the same parts.
- [pcb/production/positions.csv](pcb/production/positions.csv) does not list J1 and SW1.
