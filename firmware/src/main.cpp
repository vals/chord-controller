// Chord controller firmware for the Seeed XIAO nRF52840 Plus.
// All musical behaviour is in lib/chordcore (tested on a computer). This
// file only moves events between the hardware and that core.
#include <Arduino.h>

#include "config.h"
#include "hw.h"

static cc::Controller* ctl;

uint64_t micros64() {
  static uint32_t last = 0;
  static uint64_t high = 0;
  uint32_t now = micros();
  if (now < last) high += 1ull << 32;
  last = now;
  return high | now;
}

void setup() {
  pinMode(PIN_BEAT_LED, OUTPUT);
  digitalWrite(PIN_BEAT_LED, LOW);

  cc::MidiSink& sink = midiBegin();  // first: USB must be set up early
  keysBegin();
  encoderBegin();
  powerBegin();
  displayBegin();
  storageBegin();

  static cc::Controller controller(sink);
  ctl = &controller;
  cc::Settings settings;
  storageLoadSettings(settings);  // keeps the defaults if nothing is saved
  ctl->begin(settings, micros64());
  storageLoadSlot(*ctl, ctl->settings().loopSlot);
}

void loop() {
  static bool led = false;
  uint64_t now = micros64();

  midiPoll(*ctl);
  keysScan(*ctl, now);
  int detents = encoderTakeDetents();
  if (detents) ctl->encoderTurn(detents, now);
#ifdef ENC_DEBUG
  encoderDebugService(now, detents);
#endif
  ctl->update(now);

  bool wantLed = ctl->beatLed();
  if (wantLed != led) {
    led = wantLed;
    digitalWrite(PIN_BEAT_LED, led ? HIGH : LOW);
  }

  displayService(*ctl, now, batteryPercent());
  storageService(*ctl, now);
  powerService(*ctl, now);

  delay(1);  // lets the CPU sleep between passes; the loop runs at about 1 kHz
}
