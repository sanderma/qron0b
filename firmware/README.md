# Firmware Architecture

- `main.c`: The main source file, contains firmware entry point and main firmware logic.
- `config.h`: Contains global pin definition macros.
- `gpio.h`: Contains helper GPIO macros.
- `init.h/c`: Contains the startup and initilization routine functions.
- `key.h/c`: Contains functions and definitions related to the onboard button input.
- `matrix.h/c`: Contains shift register read/write functions and higher-level matrix screen interface functions.
- `rtc.h/c`: Contains RTC read/write functions.

# Behaviour

- Click the button: the time is shown for 10 s, then the watch goes back to deep sleep (power-down, watchdog off).
- Long-press while the time is shown: edit mode (all LEDs flash once, then the column being edited blinks). Click to change the digit, long-press to go to the next digit; the long-press on the last digit saves the time and shows it for 10 s.
- Edit mode times out after 30 s without input: the edits are discarded and the watch goes to sleep.
- At power-up (e.g. after a battery change) the firmware checks the DS1302. If its clock is halted (CH bit set), in 12 h mode or holds invalid values, it is restarted at 00:00 in 24 h mode and the watch enters edit mode.
- On the first boot after flashing (EEPROM erased), the RTC is set to the compile time.

# Programming

The qron0b board can be programmed with any AVR ISP programmer (including any AVR Arduino board via Arduino as ISP). You need to have the `avr-gcc` toolchain and `avrdude` installed.

The default target is the **ATtiny44A** (4 KB flash, avrdude part `t44`). The pin-compatible **ATtiny24A** (2 KB flash, avrdude part `t24`) is still supported: pass `MCU=attiny24a AVRDUDE_PART=t24` to every `make` command (or to the scripts). avrdude checks the device signature (ATtiny44A: `1E 92 07`, ATtiny24A: `1E 91 0B`), so flashing with the wrong part setting fails instead of being forced.

Use the `make` command to build & flash the firmware. Build artifacts (`.elf`, `.hex`, `.o` and `.d` files) are generated in `build/<mcu>/`, e.g. `build/attiny44a/main.hex`. Use `make flash_fuses` on the first flash: it writes the low fuse `0x62`, which is the factory default (internal 8 MHz RC oscillator divided by 8 = 1 MHz), so on a new chip this only makes sure the clock is right. If programming with Arduino as ISP, put a 10uF cap between the Arduino's RES and GND pins.

```sh
# Build the firmware (ATtiny44A)
make

# Build the firmware for the ATtiny24A
make MCU=attiny24a AVRDUDE_PART=t24

# Flash firmware and fuses to USB0 (do this for first time flashing!)
make flash_fuses
# Flash firmware only to USB0 (do this after first flash)
make flash

# Flash an ATtiny24A
make flash MCU=attiny24a AVRDUDE_PART=t24

# Specify a different port for flashing
make flash PORT=USB1

# See firmware size
make size

# Clean the build directory
make clean
```

Alternatively, you can also use the provided bash scripts, which call `make` (extra arguments are passed on to `make`):

Use the provided `build.sh` script to compile & build the firmware.

Use the provided `flash.sh` script to flash with an Arduino as ISP mounted at USB0 (pass `PORT=...` for another port). Use the `--fuses` option (as the first argument) in first flash to set the correct fuses.

```sh
# Build the firmware
./build.sh

# Flash the firmware with fuses (do this for first time flashing!)
./flash.sh --fuses
# Flash the firmware without fuses (do this after first flash)
./flash.sh

# Build and flash firmware
./build.sh && ./flash.sh

# Same for an ATtiny24A on USB1
./build.sh MCU=attiny24a AVRDUDE_PART=t24
./flash.sh --fuses MCU=attiny24a AVRDUDE_PART=t24 PORT=USB1
```
