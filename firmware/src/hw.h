// Hardware layer interfaces. Each block is implemented in its own .cpp.
#pragma once
#include <Arduino.h>

#include "controller.h"

uint64_t micros64();

// keys.cpp
void keysBegin();
void keysScan(cc::Controller& ctl, uint64_t now);
bool keysExpanderFound();  // false if the MCP23017 does not answer
void keysPrepareWake();    // any key wakes the chip from system off

// encoder.cpp
void encoderBegin();
int encoderTakeDetents();
#ifdef ENC_DEBUG
void encoderDebugService(uint64_t now, int detentsTaken);  // serial log
#endif

// midi_io.cpp
cc::MidiSink& midiBegin();
void midiPoll(cc::Controller& ctl);  // reads clock/start/stop from TRS, USB, BLE
bool midiUsbMounted();
bool midiBleConnected();

// display.cpp
void displayBegin();
void displayService(const cc::Controller& ctl, uint64_t now, int batteryPercent);
void displaySleep(bool sleep);

// storage.cpp
void storageBegin();
bool storageLoadSettings(cc::Settings& s);
void storageService(cc::Controller& ctl, uint64_t now);
void storageLoadSlot(cc::Controller& ctl, uint8_t slot);

// power.cpp
void powerBegin();
int batteryPercent();  // -1 if unknown
void powerService(cc::Controller& ctl, uint64_t now);
