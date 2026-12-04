#include "init.h"
#include "matrix.h"
#include "rtc.h"
#include "key.h"
#include "gpio.h"

#include <avr/eeprom.h>
#include <avr/io.h>
#include <avr/interrupt.h>
#include <util/atomic.h>
#include <util/delay.h>
#include <avr/wdt.h>

// Flag to set comptime only on first boot after flash
#define COMPTIME_FLAG_ADDR 0x00

// Timing (ms)
#define DISPLAY_TIME_MS 10000 // Show the time for 10 s after a wake-up
#define EDIT_TIMEOUT_MS 30000 // Leave edit mode after 30 s without input
#define RTC_REFRESH_MS  1000  // Re-read the RTC once per second

// Free-running system uptime (in ms), incremented by the TIM1 ISR.
// Wraps every 65.5 s: only ever use differences of two readings.
volatile uint16_t uptime = 0;

// Watch state management
typedef enum {
    STATE_DISPLAY,
    STATE_EDIT
} State;

static State state = STATE_DISPLAY;
static uint8_t h, m, s;

// Uptime at display start (display) or at the last key input (edit)
static uint16_t state_start;
// Uptime of the last RTC read
static uint16_t last_refresh;

// Edit mode management
typedef enum {
    EDIT_HOUR_TENS,
    EDIT_HOUR_ONES,
    EDIT_MINUTE_TENS,
    EDIT_MINUTE_ONES,
} EditMode;

static EditMode edit_mode = EDIT_HOUR_TENS;
static uint8_t edit_h = 0;
static uint8_t edit_m = 0;
static void state_display(uint16_t now);
static void state_edit(KeyEvent key_ev, uint16_t now);
static void show_time(void);
static void enter_edit(void);

// Read the 16-bit uptime atomically (it is updated by the TIM1 ISR)
static uint16_t get_uptime(void) {
    uint16_t t;
    ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
        t = uptime;
    }
    return t;
}

int main(void) {
    MCUSR = 0;
    wdt_disable();
        
    // Hardware init
    disable_unused();
    setup_wakeup_pin();
    shift_register_init();
    rtc_init();
    timer_init();
    
    // Enable watchdog timer
    wdt_enable(WDTO_2S);

    sei(); // Enable interrupts

    if (eeprom_read_byte(COMPTIME_FLAG_ADDR) == 0xFF) {
        // First boot after flashing: use compile time clock
        get_compile_time(&h, &m, &s);
        rtc_set_time(h, m, s);
        // Update flag
        eeprom_update_byte(COMPTIME_FLAG_ADDR, 0x00);
        show_time();
    } else if (!rtc_time_valid()) {
        // RTC halted (CH set, e.g. after a battery change), in 12 h mode or
        // holding garbage: start it at 00:00:00 in 24 h mode and let the
        // user set the time.
        rtc_set_time(0, 0, 0);
        show_time();
        enter_edit();
    } else {
        show_time();
    }

    // Main loop
    while (1) {
        wdt_reset();

        uint16_t now = get_uptime();
        KeyEvent key_ev = read_key(now);

        switch (state) {
            case STATE_DISPLAY:
                // Switch to edit mode if key long pressed on display mode
                if (key_ev == KEY_LONG_PRESS) {
                    enter_edit();
                } else {
                    state_display(now);
                }
            break;
            case STATE_EDIT:
                // Any key event restarts the inactivity timeout. A key that is
                // held down (e.g. pressed in a pocket) does not, so the watch
                // still times out and sleeps.
                if (key_ev != KEY_NONE) {
                    state_start = now;
                }
                state_edit(key_ev, now);
            break;
        }

        // Matrix is blanked here; wait for the next 1 ms tick
        idle_until_tick();
    }
}

// (Re)start the display state: read the RTC and show it for DISPLAY_TIME_MS
static void show_time(void) {
    rtc_get_time(&h, &m, &s);
    state = STATE_DISPLAY;
    state_start = last_refresh = get_uptime();
}

// Enter edit mode, starting from the currently displayed time
static void enter_edit(void) {
    // Switch mode and state
    edit_mode = EDIT_HOUR_TENS;
    state = STATE_EDIT;

    // Initialize edit buffers
    edit_h = h;
    edit_m = m;

    // Visual cue for edit mode enter
    matrix_all_on();
    _delay_ms(500);
    matrix_all_off();
    _delay_ms(250);

    state_start = get_uptime(); // Start inactivity timeout
}

// Blank the display and deep sleep until the key is pressed
static void go_to_sleep(void) {
    matrix_all_off();
    wdt_disable(); // WDT must be off in power-down (0.13 uA vs 4 uA typ.)
    enter_deep_sleep();
    // After sleep
    wdt_enable(WDTO_2S); // Re-enable WDT
    show_time();
}

// Display state
static void state_display(uint16_t now) {
    // Show display for 10 seconds
    if ((uint16_t)(now - state_start) < DISPLAY_TIME_MS) {
        // Refresh time each second
        if ((uint16_t)(now - last_refresh) >= RTC_REFRESH_MS) {
            last_refresh = now;
            rtc_get_time(&h, &m, &s);
        }

        matrix_display_time(h, m);
    } else {
        go_to_sleep();
    }
}

// Edit state
static void state_edit(KeyEvent key_ev, uint16_t now) {
    // No input for EDIT_TIMEOUT_MS: discard edits and go to sleep
    if ((uint16_t)(now - state_start) >= EDIT_TIMEOUT_MS) {
        go_to_sleep();
        return;
    }

    switch (edit_mode) {
        // Editing first digit of hour
        case EDIT_HOUR_TENS:
            if (key_ev == KEY_PRESS) {
                uint8_t tens = edit_h / 10;
                tens = (uint8_t)(tens + 1) % 3; // 0-2
                if (tens == 2 && (edit_h % 10) > 3) {
                    edit_h = 23;
                } else {
                    edit_h = tens * 10 + (edit_h % 10);
                }
            }

            if (key_ev == KEY_LONG_PRESS) edit_mode = EDIT_HOUR_ONES;
            break;

        // Editing second digit of hour
        case EDIT_HOUR_ONES:
            if (key_ev == KEY_PRESS) {
                uint8_t tens = edit_h / 10;
                uint8_t ones = edit_h % 10;
                ones = (uint8_t)(ones + 1) % 10;
                if (tens == 2 && ones > 3) ones = 0;
                edit_h = tens * 10 + ones;
            }

            if (key_ev == KEY_LONG_PRESS) edit_mode = EDIT_MINUTE_TENS;
            break;

        // Editing first digit of minute
        case EDIT_MINUTE_TENS:
            if (key_ev == KEY_PRESS) {
                uint8_t tens = edit_m / 10;
                tens = (uint8_t)(tens + 1) % 6; // 0-5
                edit_m = tens * 10 + (edit_m % 10);
            }

            if (key_ev == KEY_LONG_PRESS) edit_mode = EDIT_MINUTE_ONES;
            break;

        // Editing second digit of minute
        case EDIT_MINUTE_ONES:
            if (key_ev == KEY_PRESS) {
                uint8_t tens = edit_m / 10;
                uint8_t ones = edit_m % 10;
                ones = (uint8_t)(ones + 1) % 10;
                edit_m = tens * 10 + ones;
            }

            // Save new time to RTC and show it for the normal display time
            if (key_ev == KEY_LONG_PRESS) {
                rtc_set_time(edit_h, edit_m, 0);
                show_time();
                return;
            }
            break;
    }

    matrix_blink_time(edit_h, edit_m, (uint8_t)edit_mode, now);
}

// Wakeup interrupt
ISR(PCINT0_vect) {}

// TIM1 interrupt
ISR(TIM1_COMPA_vect) {
    uptime++;
}
