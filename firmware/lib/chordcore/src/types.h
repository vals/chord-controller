// Shared types for the chord controller core. No hardware dependencies.
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace cc {

typedef uint64_t usec_t;  // microseconds since boot, never wraps in practice

static const int TICKS_PER_QUARTER = 96;

enum Mod : uint8_t { MOD_7 = 1, MOD_SUS = 2, MOD_ADD9 = 4, MOD_FLIP = 8 };

enum Scale : uint8_t {
  SCALE_MAJOR, SCALE_NATURAL_MINOR, SCALE_HARMONIC_MINOR, SCALE_MELODIC_MINOR,
  SCALE_DORIAN, SCALE_PHRYGIAN, SCALE_LYDIAN, SCALE_MIXOLYDIAN, SCALE_LOCRIAN,
  SCALE_COUNT
};

enum PlayMode : uint8_t { MODE_HOLD, MODE_LATCH };
enum Inversion : uint8_t { INV_ROOT, INV_1, INV_2, INV_3, INV_AUTO, INV_COUNT };
enum Quantise : uint8_t { Q_OFF, Q_16, Q_8, Q_4, Q_BAR, Q_COUNT };
enum Metronome : uint8_t { MET_OFF, MET_LED, MET_LED_CLICK, MET_COUNT };
enum ClockSource : uint8_t { CLOCK_INTERNAL, CLOCK_AUTO };

// Physical keys, numbered as in pin-map-and-schematic.md.
enum Key : uint8_t {
  KEY_CHORD_1 = 0, KEY_CHORD_7 = 6,
  KEY_OCT_DOWN = 7, KEY_OCT_UP = 8,
  KEY_MOD_7 = 9, KEY_MOD_SUS = 10, KEY_MOD_ADD9 = 11, KEY_MOD_FLIP = 12,
  KEY_REC = 13, KEY_PLAY = 14, KEY_ENC = 15, KEY_COUNT = 16
};

// A chord as the player asked for it. This is also what the looper stores,
// so loops follow later changes of key and scale.
struct ChordSpec {
  uint8_t degree;  // 0..6
  uint8_t mods;    // Mod bits
  int8_t octave;   // -2..+2
  bool operator==(const ChordSpec& o) const {
    return degree == o.degree && mods == o.mods && octave == o.octave;
  }
};

static const int MAX_NOTES = 6;
struct NoteSet {
  uint8_t n;
  uint8_t notes[MAX_NOTES];  // ascending
};

struct Settings {
  uint8_t keyRoot = 0;                // 0 = C .. 11 = B
  uint8_t scale = SCALE_MAJOR;
  uint8_t playMode = MODE_HOLD;
  uint8_t inversion = INV_AUTO;
  uint8_t bass = 0;                   // 1 = add root one octave down
  uint8_t strumMs = 0;                // 0..50
  uint8_t velocity = 100;             // 1..127
  uint8_t channel = 1;                // 1..16
  uint16_t bpm = 120;                 // 40..240
  uint8_t quantise = Q_OFF;
  uint8_t metronome = MET_LED;
  uint8_t countIn = 0;                // 1 = one bar
  uint8_t beatsPerBar = 4;            // 4 or 3
  uint8_t clockSource = CLOCK_AUTO;
  uint8_t loopSlot = 0;               // 0..3
};

// Everything the core sends goes through this. The hardware layer fans it
// out to TRS, USB and BLE. Channels are 1..16.
struct MidiSink {
  virtual void noteOn(uint8_t ch, uint8_t note, uint8_t vel) = 0;
  virtual void noteOff(uint8_t ch, uint8_t note) = 0;
  virtual void controlChange(uint8_t ch, uint8_t cc, uint8_t value) = 0;
  virtual void realtime(uint8_t status) = 0;  // 0xF8 clock, 0xFA start, 0xFC stop
  virtual ~MidiSink() {}
};

}  // namespace cc
