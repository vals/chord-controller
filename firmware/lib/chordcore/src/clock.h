// Tempo clock at 96 ticks per quarter note. Runs from its own tempo, or
// follows incoming MIDI clock (24 per quarter note) and fills in the ticks
// between pulses.
#pragma once
#include "types.h"

namespace cc {

class Clock {
 public:
  static const usec_t EXTERNAL_TIMEOUT_US = 1000000;

  void setBpm(uint16_t bpm) { bpm_ = bpm < 20 ? 20 : bpm; }
  void setAllowExternal(bool allow, usec_t now);
  void resetPhase(usec_t now);  // internal: next tick is one tick from now

  // Returns the number of ticks that have become due.
  int update(usec_t now);
  void onExternalPulse(usec_t now);

  bool external() const { return external_; }
  uint16_t bpm() const;                 // tempo in use (measured if external)
  bool takeExternalLost();              // true once after the clock vanished

 private:
  void endExternal(usec_t now);
  uint16_t bpm_ = 120;
  bool allowExternal_ = true;
  bool external_ = false;
  bool lost_ = false;
  bool started_ = false;
  usec_t last_ = 0;
  uint64_t acc_ = 0;                    // elapsed us * bpm, internal clock
  usec_t lastPulse_ = 0;
  usec_t pulseInterval_ = 0;            // smoothed, 0 = unknown
  int owed_ = 0;                        // ticks to hand out on next update
  int subRemaining_ = 0;                // interpolated ticks left this pulse
  usec_t subNextAt_ = 0;
  usec_t subStep_ = 0;
};

}  // namespace cc
