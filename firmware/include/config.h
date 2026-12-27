// Every pin and hardware constant lives here. If the pin map changes, this
// is the only file to edit. Matches pin-map-and-schematic.md v0.2.
#pragma once
#include <Arduino.h>

// ---- Keys. Fourteen keys are on an MCP23017 I/O expander on the I2C bus;
// Play and the encoder push go straight to the XIAO. Every key connects its
// input to ground when pressed, with internal pull-ups. No diodes.
// Key numbers are cc::Key in lib/chordcore/src/types.h.
static const uint8_t EXPANDER_I2C_ADDRESS = 0x20;  // A0, A1, A2 to GND
static const uint8_t PIN_EXPANDER_INT = D0;        // INTA, active low, both ports
static const uint8_t EXPANDER_KEYS = 14;
// Expander input for keys 0..13: 0-7 = GPA0-GPA7, 8-15 = GPB0-GPB7.
// Port A is reversed (GPA6 is key 0). GPA7 and GPB7 are not used.
static const uint8_t EXPANDER_KEY_BIT[EXPANDER_KEYS] = {
    6, 5, 4, 3, 2, 1, 0,        // I ii iii IV V vi vii
    8, 9, 10, 11, 12, 13, 14};  // Oct-, Oct+, 7, sus, add9, flip, Rec
static const uint8_t PIN_KEY_PLAY = D1;            // key 14
static const uint8_t PIN_KEY_ENC = D2;             // key 15, encoder push
static const uint32_t DEBOUNCE_US = 5000;
static const uint32_t I2C_HZ = 400000;             // shared by expander and OLED

// ---- Encoder rotation (the push switch is PIN_KEY_ENC above)
static const uint8_t PIN_ENC_A = D8;
static const uint8_t PIN_ENC_B = D9;
static const int8_t ENC_STEPS_PER_DETENT = 4;  // EC11: usually 4, some are 2
static const int8_t ENC_DIRECTION = 1;         // set to -1 if it turns backwards

// ---- OLED: SSD1306 128x32 on the default I2C pins (D4 SDA, D5 SCL)
static const uint8_t OLED_I2C_ADDRESS = 0x3C;
static const bool OLED_FLIP_180 = false;

// ---- MIDI: Serial1 is D6 (TX) and D7 (RX), 31250 baud
#define MIDI_SERIAL Serial1

// ---- Beat LED: anode to the pin through 1 k
static const uint8_t PIN_BEAT_LED = D10;

// ---- Battery sense, built into the XIAO: P0.31 through a 1M / 510k
// divider, enabled by pulling P0.14 low. P0.14 must never be driven high
// while a battery is connected (it would put battery voltage on P0.31).
#if defined(PIN_VBAT) && defined(VBAT_ENABLE)
#define HAS_BATTERY_SENSE 1
static const float VBAT_DIVIDER = 1510.0f / 510.0f;
static const float VBAT_EMPTY = 3.3f;
static const float VBAT_FULL = 4.15f;
#else
#define HAS_BATTERY_SENSE 0
#endif

// ---- Power saving
static const uint32_t OLED_SLEEP_MS = 30000;        // screen off after idle
static const uint32_t DEEP_SLEEP_MS = 10 * 60000;   // system off after idle
#define ENABLE_DEEP_SLEEP 1                         // wake = any key (reboots)

// ---- Names shown to computers and phones
#define DEVICE_NAME "Chord Controller"
#define DEVICE_MAKER "DIY"
