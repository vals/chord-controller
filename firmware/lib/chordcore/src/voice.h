// The single chord voice: turns "these notes should sound" into the minimum
// set of note-on and note-off messages, with optional strum.
#pragma once
#include "types.h"

namespace cc {

class Voice {
 public:
  explicit Voice(MidiSink& sink) : sink_(sink) {}

  // Notes already sounding and still wanted are left alone (legato).
  // New notes start now, or one after another strumMs apart.
  void setNotes(const NoteSet& notes, uint8_t channel, uint8_t velocity,
                uint8_t strumMs, usec_t now);
  void allOff();
  void update(usec_t now);  // sends strummed notes that are due
  bool anyActive() const { return active_ > 0; }
  bool isOn(uint8_t note) const { return note < 128 && state_[note] == ON; }

 private:
  enum : uint8_t { OFF, PENDING, ON };
  struct Pending { uint8_t note; uint8_t vel; usec_t due; };
  MidiSink& sink_;
  uint8_t state_[128] = {};
  Pending pending_[MAX_NOTES];
  uint8_t pendingCount_ = 0;
  uint8_t channel_ = 1;
  uint8_t active_ = 0;
};

}  // namespace cc
