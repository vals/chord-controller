#include "performer.h"

namespace cc {

void Performer::play(uint8_t degree, uint8_t mods) {
  current_ = {degree, mods, octave_};
  active_ = true;
  listener_.liveChordOn(current_);
}

void Performer::chordKey(uint8_t degree, bool down) {
  if (degree > 6) return;
  if (mode_ == MODE_LATCH) {
    if (!down) return;
    if (active_ && current_.degree == degree && current_.mods == mods_) {
      releaseAll();
    } else {
      play(degree, mods_);
    }
    return;
  }

  // Hold mode: the most recently pressed key that is still down sounds.
  int at = -1;
  for (int i = 0; i < heldCount_; i++) if (held_[i] == degree) at = i;
  if (down) {
    if (at >= 0) return;
    held_[heldCount_++] = degree;
    play(degree, mods_);
  } else {
    if (at < 0) return;  // press was before a reset; ignore the release
    bool wasTop = at == heldCount_ - 1;
    for (int i = at; i < heldCount_ - 1; i++) held_[i] = held_[i + 1];
    heldCount_--;
    if (!wasTop) return;
    if (heldCount_) play(held_[heldCount_ - 1], mods_);
    else releaseAll();
  }
}

void Performer::modKey(uint8_t modBit, bool down) {
  if (down) mods_ |= modBit; else mods_ &= (uint8_t)~modBit;
  // Hold mode re-voices live. Latch reads modifiers only on a chord press.
  if (mode_ == MODE_HOLD && active_ && current_.mods != mods_) {
    play(current_.degree, mods_);
  }
}

void Performer::setOctave(int octave) {
  if (octave < -2) octave = -2;
  if (octave > 2) octave = 2;
  if (octave == octave_) return;
  octave_ = (int8_t)octave;
  if (active_) play(current_.degree, current_.mods);
}

void Performer::octKey(int dir, bool down, usec_t now) {
  int idx = dir > 0 ? 1 : 0;
  if (down) {
    if (octHeld_[idx]) return;
    octHeld_[idx] = true;
    if (octHeld_[0] && octHeld_[1]) {
      // Second key of a two-key gesture: undo the first key's shift.
      setOctave(octBeforeGesture_);
      gesture_ = true;
      gestureUsed_ = false;
      gestureSince_ = now;
    } else {
      octBeforeGesture_ = octave_;
      setOctave(octave_ + dir);
    }
  } else {
    if (!octHeld_[idx]) return;
    octHeld_[idx] = false;
    if (gesture_) {
      gesture_ = false;
      // A brief press of both resets the octave, unless the gesture was
      // used for something else (key change or panic).
      if (!gestureUsed_) setOctave(0);
    }
    octBeforeGesture_ = octave_;
  }
}

void Performer::update(usec_t now) {
  if (gesture_ && !gestureUsed_ && now - gestureSince_ >= PANIC_HOLD_US) {
    gestureUsed_ = true;
    reset();
    listener_.panic();
  }
}

void Performer::setMode(PlayMode mode) {
  if (mode == mode_) return;
  releaseAll();
  mode_ = mode;
}

void Performer::releaseAll() {
  bool was = active_;
  reset();
  if (was) listener_.liveChordOff();
}

void Performer::reset() {
  active_ = false;
  heldCount_ = 0;
}

}  // namespace cc
