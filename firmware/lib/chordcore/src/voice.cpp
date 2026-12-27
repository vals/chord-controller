#include "voice.h"

namespace cc {

void Voice::setNotes(const NoteSet& notes, uint8_t channel, uint8_t velocity,
                     uint8_t strumMs, usec_t now) {
  if (channel != channel_) {
    allOff();
    channel_ = channel;
  }
  bool wanted[128] = {};
  for (int i = 0; i < notes.n; i++) wanted[notes.notes[i] & 127] = true;

  for (int note = 0; note < 128 && active_; note++) {
    if (state_[note] == OFF || wanted[note]) continue;
    if (state_[note] == ON) sink_.noteOff(channel_, (uint8_t)note);
    state_[note] = OFF;
    active_--;
  }
  // Drop pending entries for notes that are no longer wanted.
  uint8_t kept = 0;
  for (int i = 0; i < pendingCount_; i++) {
    if (state_[pending_[i].note] == PENDING) pending_[kept++] = pending_[i];
  }
  pendingCount_ = kept;

  int fresh = 0;
  for (int i = 0; i < notes.n; i++) {
    uint8_t note = notes.notes[i] & 127;
    if (state_[note] != OFF) continue;
    active_++;
    if (strumMs == 0 || fresh == 0 || pendingCount_ >= MAX_NOTES) {
      sink_.noteOn(channel_, note, velocity);
      state_[note] = ON;
    } else {
      state_[note] = PENDING;
      pending_[pendingCount_++] = {note, velocity,
                                   now + (usec_t)fresh * strumMs * 1000};
    }
    fresh++;
  }
}

void Voice::update(usec_t now) {
  if (!pendingCount_) return;
  uint8_t kept = 0;
  for (int i = 0; i < pendingCount_; i++) {
    Pending& p = pending_[i];
    if (now >= p.due) {
      sink_.noteOn(channel_, p.note, p.vel);
      state_[p.note] = ON;
    } else {
      pending_[kept++] = p;
    }
  }
  pendingCount_ = kept;
}

void Voice::allOff() {
  for (int note = 0; note < 128; note++) {
    if (state_[note] == ON) sink_.noteOff(channel_, (uint8_t)note);
    state_[note] = OFF;
  }
  pendingCount_ = 0;
  active_ = 0;
}

}  // namespace cc
