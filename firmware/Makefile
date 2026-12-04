# --- CONFIGURATION ---
# Default target is the ATtiny44A (4 KB flash). The firmware also fits the
# pin-compatible ATtiny24A (2 KB flash):
#   make MCU=attiny24a AVRDUDE_PART=t24
#   make flash MCU=attiny24a AVRDUDE_PART=t24
# Build output goes to build/<MCU>/, so both targets can coexist.

MCU ?= attiny44a
AVRDUDE_PART ?= t44
F_CPU = 1000000UL
PROGRAMMER ?= arduino
PORT ?= USB0
BAUD ?= 19200

# Low fuse 0x62 = factory default (8 MHz internal RC, CKDIV8 -> 1 MHz)
LFUSE = 0x62

BUILD_DIR = build/$(MCU)
SRC_DIR = src

TARGET = $(BUILD_DIR)/main

SRCS = $(wildcard $(SRC_DIR)/*.c)
OBJS = $(SRCS:$(SRC_DIR)/%.c=$(BUILD_DIR)/%.o)
DEPS = $(OBJS:.o=.d)

# --- FLAGS ---

CFLAGS = -mmcu=$(MCU) -Os -DF_CPU=$(F_CPU)
CFLAGS += -include src/config.h
CFLAGS += -flto
CFLAGS += -ffunction-sections -fdata-sections
CFLAGS += -fvisibility=hidden
CFLAGS += -Wall -Wextra
CFLAGS += -MMD -MP

LDFLAGS = -mmcu=$(MCU) -Os -flto -Wl,--gc-sections

AVRDUDE = avrdude -c $(PROGRAMMER) -p $(AVRDUDE_PART) -P /dev/tty$(PORT) -b $(BAUD) -B 50

# --- BUILD RULES ---

all: $(TARGET).hex size

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(BUILD_DIR)/%.o: $(SRC_DIR)/%.c | $(BUILD_DIR)
	@echo "Compiling $<..."
	@avr-gcc $(CFLAGS) -c $< -o $@

$(TARGET).elf: $(OBJS)
	@echo "Linking..."
	@avr-gcc $(LDFLAGS) $(OBJS) -o $@

$(TARGET).hex: $(TARGET).elf
	@echo "Creating HEX..."
	@avr-objcopy -O ihex -R .eeprom $< $@

-include $(DEPS)

# --- UTILITIES ---

size: $(TARGET).elf
	@avr-size -C --mcu=$(MCU) $(TARGET).elf

flash: $(TARGET).hex
	@echo "Flashing firmware to /dev/tty$(PORT)..."
	$(AVRDUDE) -e -U flash:w:$(TARGET).hex:i

flash_fuses: $(TARGET).hex
	@echo "Flashing fuses & firmware /dev/tty$(PORT)..."
	$(AVRDUDE) -e -U lfuse:w:$(LFUSE):m -U flash:w:$(TARGET).hex:i

clean:
	rm -rf build

.PHONY: all flash flash_fuses clean size
