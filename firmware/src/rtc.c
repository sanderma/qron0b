#include "rtc.h"
#include "gpio.h"

#include <avr/io.h>
#include <util/delay.h>

// DS1302 register addresses (write address; read address = write | 0x01)
#define RTC_REG_SEC     0x80
#define RTC_REG_MIN     0x82
#define RTC_REG_HOUR    0x84
#define RTC_REG_CONTROL 0x8E // Bit 7 = WP (write protect)
#define RTC_REG_TRICKLE 0x90

#define RTC_WP 0x80

// Configure the RTC pins (used at boot and after every wake-up)
void rtc_pins_init() {
    PIN_OUTPUT(DDRA, RTC_CE);
    PIN_OUTPUT(DDRA, RTC_SCLK);
    PIN_OUTPUT(DDRA, RTC_IO);
    PIN_LOW(PORTA, RTC_CE);
    PIN_LOW(PORTA, RTC_SCLK);
}

// Initialize RTC (once at boot)
void rtc_init() {
    rtc_pins_init();

    // WP state is undefined at power-up (DS1302 datasheet) and a set WP bit
    // blocks writes to every other register, including the trickle register.
    rtc_write_register(RTC_REG_CONTROL, 0x00); // Clear WP
    // Disable trickle charger (TCS) to reduce standby current
    rtc_write_register(RTC_REG_TRICKLE, 0x00);
    rtc_write_register(RTC_REG_CONTROL, RTC_WP); // Set WP again
}

// Write a single byte to the RTC
void rtc_write_byte(uint8_t data) {
    for (uint8_t i = 0; i < 8; i++) {
        // Send data LSB
        if (data & 0x01)
            PIN_HIGH(PORTA, RTC_IO);
        else
            PIN_LOW(PORTA, RTC_IO);

        _delay_us(1);

        // Pulse clock
        PIN_HIGH(PORTA, RTC_SCLK);
        _delay_us(1);
        PIN_LOW(PORTA, RTC_SCLK);
        
        data >>= 1; // Shift data right
    }
}

// Read a single byte from the RTC
uint8_t rtc_read_byte() {
    uint8_t data = 0;
    PIN_LOW(PORTA, RTC_IO);
    PIN_INPUT(DDRA, RTC_IO);

    for (uint8_t i = 0; i < 8; i++) {
        data >>= 1; // Shift data right
        
        // Read and set data MSB
        if (IS_PIN_HIGH(PINA, RTC_IO))
            data |= 0x80;

        // Pulse clock
        PIN_HIGH(PORTA, RTC_SCLK);
        _delay_us(1);
        PIN_LOW(PORTA, RTC_SCLK);
    }

    PIN_OUTPUT(DDRA, RTC_IO);
    return data;
}

// Write specified data to an RTC register
void rtc_write_register(uint8_t reg, uint8_t data) {
    PIN_HIGH(PORTA, RTC_CE);
    _delay_us(1);
    rtc_write_byte(reg);
    rtc_write_byte(data);
    _delay_us(1);
    PIN_LOW(PORTA, RTC_CE);
}

// Read data from an RTC register
uint8_t rtc_read_register(uint8_t reg) {
    uint8_t data;

    PIN_HIGH(PORTA, RTC_CE);
    _delay_us(1);
    rtc_write_byte(reg);
    data = rtc_read_byte();
    _delay_us(1);
    PIN_LOW(PORTA, RTC_CE);

    return data;
}

// Set the current RTC time
// Writing the seconds register with bit 7 = 0 clears CH (starts the
// oscillator); writing the hours register with bit 7 = 0 selects 24 h mode.
void rtc_set_time(uint8_t hours, uint8_t minutes, uint8_t seconds) {
    rtc_write_register(RTC_REG_CONTROL, 0x00); // Disable write protection
    rtc_write_register(RTC_REG_SEC, binary_to_bcd(seconds) & 0x7F); // CH = 0
    rtc_write_register(RTC_REG_MIN, binary_to_bcd(minutes) & 0x7F);
    rtc_write_register(RTC_REG_HOUR, binary_to_bcd(hours) & 0x3F); // 24 h
    rtc_write_register(RTC_REG_CONTROL, RTC_WP); // Enable write protection
}

// Get the current time from RTC
// Mask the raw register values (CH bit, 12/24 h bit) before BCD conversion.
// The RTC is always kept in 24 h mode (see rtc_time_valid / rtc_set_time).
void rtc_get_time(uint8_t *hours, uint8_t *minutes, uint8_t *seconds) {
    *seconds = bcd_to_binary(rtc_read_register(RTC_REG_SEC | 0x01) & 0x7F);
    *minutes = bcd_to_binary(rtc_read_register(RTC_REG_MIN | 0x01) & 0x7F);
    *hours = bcd_to_binary(rtc_read_register(RTC_REG_HOUR | 0x01) & 0x3F);
}

// Check a raw BCD register value: valid digits and value <= max (BCD)
static uint8_t bcd_valid(uint8_t bcd, uint8_t max) {
    return (bcd & 0x0F) <= 9 && bcd <= max;
}

// Check that the RTC is running and holds a valid 24 h time.
// Returns 0 if the clock is halted (CH = 1, e.g. after power-up), in
// 12 h mode, or holds out-of-range / non-BCD values.
// CH (seconds bit 7) and the 12/24 h bit (hours bit 7) make the raw value
// exceed the max, so they are caught by the range check.
uint8_t rtc_time_valid() {
    return bcd_valid(rtc_read_register(RTC_REG_SEC | 0x01), 0x59)
        && bcd_valid(rtc_read_register(RTC_REG_MIN | 0x01), 0x59)
        && bcd_valid(rtc_read_register(RTC_REG_HOUR | 0x01), 0x23);
}

// Convert BCD to binary
uint8_t bcd_to_binary(uint8_t bcd) {
    return ((bcd >> 4) * 10) + (bcd & 0x0F);
}

// Convert binary to BCD
uint8_t binary_to_bcd(uint8_t bin) {
    return ((bin / 10) << 4) | (bin % 10);
}
