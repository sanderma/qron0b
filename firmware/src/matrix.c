#include "matrix.h"
#include "gpio.h"

#include <avr/io.h>
#include <util/atomic.h>
#include <util/delay.h>

// Initialize shift register
void shift_register_init() {
    // Set pins as outputs
    PIN_OUTPUT(DDRA, REG_SER);
    PIN_OUTPUT(DDRB, REG_SRCLK);
    PIN_OUTPUT(DDRB, REG_RCLK);
    PIN_OUTPUT(DDRB, REG_SRCLR);

    // Pulse reset
    PIN_LOW(PORTB, REG_SRCLR);
    _delay_us(1);
    PIN_HIGH(PORTB, REG_SRCLR);
}

// Write data to the shift register
void shift_register_write(uint8_t data) {
    for (uint8_t i = 0; i < 8; i++) {
        // Send data MSB
        if (data & 0x80)
            PIN_HIGH(PORTA, REG_SER);
        else
            PIN_LOW(PORTA, REG_SER);

        _delay_us(1);

        // Pulse clock
        PIN_HIGH(PORTB, REG_SRCLK);
        _delay_us(1);
        PIN_LOW(PORTB, REG_SRCLK);

        data <<= 1; // Shift  left
    }

    // Pulse latch
    PIN_HIGH(PORTB, REG_RCLK);
    _delay_us(1);
    PIN_LOW(PORTB, REG_RCLK);
}

// Display a pattern
// Pattern format: Each set of 4 bits corresponds to a row pattern
void matrix_display_pattern(uint16_t pattern) {
    // Column bytes: all columns OFF (Q4-Q7 = HIGH) except column `col`
    // (Q4+col = LOW); rows (Q0-Q3) are added below.
    uint8_t frame[4] = { 0b01110000, 0b10110000, 0b11010000, 0b11100000 };

    // Build all four column bytes first (8-bit ops only, ~0.15 ms), so the
    // computation neither lengthens one column's on-time nor delays the
    // frame much after the 1 ms tick that started it.
    // Pattern bit (row*4 + col) -> column `col`, row `row` (Q0-Q3)
    for (uint8_t row_bit = 0x01; row_bit < 0x10; row_bit <<= 1) {
        uint8_t nibble = pattern & 0x0F;
        pattern >>= 4;
        for (uint8_t col = 0; col < 4; col++) {
            if (nibble & 0x01) frame[col] |= row_bit;
            nibble >>= 1;
        }
    }

    // Each column is lit from its latch pulse to the next latch pulse:
    // MATRIX_COL_US + one shift_register_write(), the same for all four.
    // Interrupts are held off so the 1 ms tick ISR cannot stretch one
    // column; a pending tick runs right after the blank. The main loop
    // idles until a tick before each frame, so this ~1 ms block starts
    // shortly after a tick and spans only one tick edge: no tick is lost.
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        for (uint8_t col = 0; col < 4; col++) {
            shift_register_write(frame[col]);
            _delay_us(MATRIX_COL_US);
        }

        // Blank the matrix so no column stays latched on while the caller
        // idles or does other work.
        matrix_all_off();
    }
}

// Display time (hours and minutes) in BCD format
void matrix_display_time(uint8_t hours, uint8_t minutes) {
    uint16_t pattern = 0;
    pattern |= (hours/10) << 12;
    pattern |= (hours % 10) << 8;
    pattern |= (minutes/10) << 4;
    pattern |= (minutes % 10);

    matrix_display_pattern(pattern);
}

// Display time while blinking the specified column
void matrix_blink_time(uint8_t hours, uint8_t minutes, uint8_t col, uint16_t time_ms) {
    // Blink at ~1 Hz based on time in ms (512 ms off / 512 ms on;
    // a bit test instead of a 16-bit division saves flash)
    uint8_t blink_state = (time_ms & 512) == 0;

    uint16_t pattern = 0;
    if (!(blink_state && col == 0)) pattern |= (hours/10) << 12;
    if (!(blink_state && col == 1)) pattern |= (hours % 10) << 8;
    if (!(blink_state && col == 2)) pattern |= (minutes/10) << 4;
    if (!(blink_state && col == 3)) pattern |= (minutes % 10);

    matrix_display_pattern(pattern);
}


// Turn off all LEDs
void matrix_all_off() {
    shift_register_write(0xF0); // Columns HIGH rows LOW
}

// Turn on all LEDs
void matrix_all_on() {
    shift_register_write(0x0F); // Columns LOW rows HIGH
}
