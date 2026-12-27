// Key reading. Fourteen keys sit on an MCP23017 I/O expander, which pulls
// its interrupt line low whenever one of them changes; Play and the encoder
// push are ordinary pins. All of it is debounced here and handed to the
// controller as key numbers.
#include <Wire.h>
#include <nrf_gpio.h>

#include "config.h"
#include "hw.h"

namespace {

// MCP23017 registers (IOCON.BANK = 0, the power-on layout).
enum : uint8_t {
  REG_IODIRA = 0x00,    // then IODIRB
  REG_GPINTENA = 0x04,  // then GPINTENB
  REG_INTCONA = 0x08,   // then INTCONB
  REG_IOCON = 0x0A,
  REG_GPPUA = 0x0C,     // then GPPUB
  REG_GPIOA = 0x12,     // then GPIOB
};
const uint8_t IOCON_MIRROR = 0x40;  // INTA reports both ports
const uint8_t KEY_PINS = 0x7F;      // bits 0-6 of each port carry keys
const uint64_t RETRY_US = 1000000;
const uint64_t SAFETY_POLL_US = 50000;

bool found = false;
uint16_t expanderPressed = 0;  // bit = EXPANDER_KEY_BIT, 1 = pressed
uint64_t lastRead = 0, lastTry = 0;
bool stable[cc::KEY_COUNT];
uint64_t since[cc::KEY_COUNT];

bool writePair(uint8_t reg, uint8_t a, uint8_t b) {
  Wire.beginTransmission(EXPANDER_I2C_ADDRESS);
  Wire.write(reg);
  Wire.write(a);
  Wire.write(b);
  return Wire.endTransmission() == 0;
}

bool writeOne(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(EXPANDER_I2C_ADDRESS);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}

// Reads both ports. Reading also releases the interrupt line.
bool readPorts() {
  Wire.beginTransmission(EXPANDER_I2C_ADDRESS);
  Wire.write(REG_GPIOA);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(EXPANDER_I2C_ADDRESS, (uint8_t)2) != 2) return false;
  uint8_t a = (uint8_t)Wire.read();
  uint8_t b = (uint8_t)Wire.read();
  uint16_t levels = (uint16_t)(((b & KEY_PINS) << 8) | (a & KEY_PINS));
  expanderPressed = (uint16_t)(~levels & ((KEY_PINS << 8) | KEY_PINS));  // pressed reads 0
  return true;
}

bool setupExpander() {
  // GPA7 and GPB7 are unconnected; made outputs, as the datasheet asks.
  return writeOne(REG_IOCON, IOCON_MIRROR) &&
         writePair(REG_IODIRA, KEY_PINS, KEY_PINS) &&
         writePair(REG_GPPUA, KEY_PINS, KEY_PINS) &&       // internal pull-ups
         writePair(REG_INTCONA, 0, 0) &&                    // interrupt on any change
         writePair(REG_GPINTENA, KEY_PINS, KEY_PINS) &&
         readPorts();
}

void debounce(cc::Controller& ctl, uint8_t key, bool pressed, uint64_t now) {
  if (pressed == stable[key]) {
    since[key] = now;
  } else if (now - since[key] >= DEBOUNCE_US) {
    stable[key] = pressed;
    since[key] = now;
    ctl.keyEvent(key, pressed, now);
  }
}

}  // namespace

bool keysExpanderFound() { return found; }

void keysBegin() {
  pinMode(PIN_EXPANDER_INT, INPUT_PULLUP);
  pinMode(PIN_KEY_PLAY, INPUT_PULLUP);
  pinMode(PIN_KEY_ENC, INPUT_PULLUP);
  Wire.begin();
  Wire.setClock(I2C_HZ);
  found = setupExpander();
}

void keysScan(cc::Controller& ctl, uint64_t now) {
  if (!found) {
    // Not answering (not fitted yet, or a bad joint): keep trying.
    if (now - lastTry >= RETRY_US) {
      lastTry = now;
      found = setupExpander();
    }
    expanderPressed = 0;
  } else if (digitalRead(PIN_EXPANDER_INT) == LOW || now - lastRead >= SAFETY_POLL_US) {
    // The bus is only touched when a key changed, plus a slow poll in case
    // the interrupt line is not working.
    lastRead = now;
    if (!readPorts()) found = false;
  }

  for (uint8_t key = 0; key < EXPANDER_KEYS; key++) {
    debounce(ctl, key, (expanderPressed >> EXPANDER_KEY_BIT[key]) & 1, now);
  }
  debounce(ctl, cc::KEY_PLAY, digitalRead(PIN_KEY_PLAY) == LOW, now);
  debounce(ctl, cc::KEY_ENC, digitalRead(PIN_KEY_ENC) == LOW, now);
}

void keysPrepareWake() {
  if (found) readPorts();  // make sure the interrupt line is released
  const uint8_t pins[] = {PIN_EXPANDER_INT, PIN_KEY_PLAY, PIN_KEY_ENC};
  for (uint8_t pin : pins) {
    nrf_gpio_cfg_sense_input(g_ADigitalPinMap[pin], NRF_GPIO_PIN_PULLUP, NRF_GPIO_PIN_SENSE_LOW);
  }
}
