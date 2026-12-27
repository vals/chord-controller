// Battery reading, screen sleep and deep sleep.
#include <nrf_soc.h>

#include "config.h"
#include "hw.h"

static int percent = -1;
static uint64_t lastRead = 0;
static bool everRead = false;

void powerBegin() {
#if HAS_BATTERY_SENSE
  pinMode(VBAT_ENABLE, OUTPUT);
  digitalWrite(VBAT_ENABLE, LOW);  // divider on; never drive this pin high
  analogReference(AR_INTERNAL_3_0);
  analogReadResolution(12);
#endif
}

int batteryPercent() { return percent; }

static void readBattery() {
#if HAS_BATTERY_SENSE
  float volts = analogRead(PIN_VBAT) * (3.0f / 4096.0f) * VBAT_DIVIDER;
  // Straight line between empty and full: rough, but enough for a gauge.
  float level = (volts - VBAT_EMPTY) / (VBAT_FULL - VBAT_EMPTY);
  int p = (int)(level * 100.0f + 0.5f);
  p = p < 0 ? 0 : p > 100 ? 100 : p;
  // Round to 5 % so the screen does not redraw on noise.
  percent = (p + 2) / 5 * 5;
#endif
}

void powerService(cc::Controller& ctl, uint64_t now) {
  if (!everRead || now - lastRead > 10000000) {
    everRead = true;
    lastRead = now;
    readBattery();
  }

  uint64_t idleMs = (now - ctl.lastActivity()) / 1000;
  bool quiet = ctl.idle();
  displaySleep(quiet && idleMs > OLED_SLEEP_MS);

#if ENABLE_DEEP_SLEEP
  // Never while plugged into a computer, connected over Bluetooth, or
  // while anything is sounding or looping.
  if (quiet && idleMs > DEEP_SLEEP_MS && !midiUsbMounted() && !midiBleConnected()) {
    displaySleep(true);
    digitalWrite(PIN_BEAT_LED, LOW);
    keysPrepareWake();
    sd_power_system_off();  // any key wakes the chip, which then reboots
  }
#endif
}
