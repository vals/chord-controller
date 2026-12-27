#include "looper.h"

namespace cc {

static const uint8_t EV_START = 0x80;

Looper::Looper(LooperListener& l)
    : listener_(l), cur_(&bufs_[0]), undo_(&bufs_[1]), rec_(&bufs_[2]) {}

ChordSpec Looper::specOf(const LoopEvent& e) {
  ChordSpec s = {(uint8_t)((e.flags >> 4) & 7), (uint8_t)(e.flags & 15), e.octave};
  return s;
}

void Looper::setBeatsPerBar(uint8_t beats) {
  barTicks_ = (beats == 3 ? 3 : 4) * TICKS_PER_QUARTER;
  barPos_ %= barTicks_;
  setQuantise(quantise_);
}

void Looper::setQuantise(uint8_t quantise) {
  quantise_ = quantise;
  switch (quantise) {
    case Q_16: quantTicks_ = TICKS_PER_QUARTER / 4; break;
    case Q_8: quantTicks_ = TICKS_PER_QUARTER / 2; break;
    case Q_4: quantTicks_ = TICKS_PER_QUARTER; break;
    case Q_BAR: quantTicks_ = barTicks_; break;
    default: quantTicks_ = 0;
  }
  if (hasLoop()) {
    buildPlaylist();
    if (playing_) chase(false);
  }
}

TransportState Looper::state() const {
  if (recording_) return T_RECORDING;
  if (countIn_ > 0) return T_COUNT_IN;
  if (armed_) return T_ARMED;
  if (playing_) return T_PLAYING;
  return T_STOPPED;
}

int Looper::position() const {
  if (recording_) return recPos_ < 0 ? 0 : recPos_;
  return playing_ ? pos_ : 0;
}

bool Looper::takeDirty() {
  bool d = dirty_;
  dirty_ = false;
  return d;
}

// ---- Keys ----------------------------------------------------------------

void Looper::recPress(usec_t now) {
  if (recording_) {
    closeTake();
    return;
  }
  if (armed_ || countIn_ > 0) {
    // A second press before anything was recorded cancels. Two quick
    // presses are the undo gesture.
    armed_ = false;
    countIn_ = 0;
    if (now - armPressAt_ < DOUBLE_PRESS_US) undo();
    return;
  }
  armPressAt_ = now;
  if (countInOn_) {
    if (playing_ || external_) {
      // Stay on the running beat: count to the next bar line, plus a bar
      // if that is less than half a bar away.
      int toBar = barTicks_ - barPos_;
      countIn_ = toBar < barTicks_ / 2 ? toBar + barTicks_ : toBar;
    } else {
      barPos_ = 0;
      countIn_ = barTicks_;
      listener_.rephase();
    }
  } else {
    armed_ = true;
  }
}

void Looper::playPress() {
  if (running() || armed_ || countIn_ > 0) stop(false);
  else start(false);
}

void Looper::start(bool fromExternal) {
  if (recording_ || !hasLoop()) return;
  bool was = playing_;
  playing_ = true;
  pos_ = 0;
  cursor_ = 0;
  owner_ = -1;
  barPos_ = 0;
  if (was) listener_.loopChordOff();
  if (!fromExternal) {
    if (!external_) listener_.rephase();
    if (!was) listener_.transportStarted();
  }
  fireDue();
}

void Looper::stop(bool fromExternal) {
  bool was = running();
  // Stopping during a take throws the take away and keeps the old loop.
  recording_ = false;
  playing_ = false;
  armed_ = false;
  countIn_ = 0;
  owner_ = -1;
  if (was) {
    listener_.loopChordOff();
    if (!fromExternal) listener_.transportStopped();
  }
}

void Looper::clear() {
  stop(false);
  if (!hasLoop()) return;
  Loop* t = undo_;
  undo_ = cur_;
  cur_ = t;
  cur_->length = 0;
  cur_->count = 0;
  dirty_ = true;
}

void Looper::undo() {
  if (!hasUndo() && !hasLoop()) return;
  if (recording_) return;
  Loop* t = undo_;
  undo_ = cur_;
  cur_ = t;
  dirty_ = true;
  if (!hasLoop()) {
    stop(false);
    return;
  }
  buildPlaylist();
  if (playing_) {
    pos_ %= cur_->length;
    chase(true);
  }
}

void Looper::load(const Loop& loop) {
  stop(false);
  *cur_ = loop;
  if (cur_->count > MAX_LOOP_EVENTS || cur_->length > MAX_LOOP_TICKS) {
    cur_->count = 0;
    cur_->length = 0;
  }
  undo_->length = 0;
  undo_->count = 0;
  if (hasLoop()) buildPlaylist();
}

// ---- Recording -----------------------------------------------------------

void Looper::beginRecording() {
  bool wasPlaying = playing_;
  armed_ = false;
  countIn_ = 0;
  playing_ = false;
  recording_ = true;
  owner_ = -1;
  rec_->count = 0;
  rec_->length = 0;
  if (wasPlaying) listener_.loopChordOff();
  if (!wasPlaying) listener_.transportStarted();
}

void Looper::addEvent(bool start, const ChordSpec& spec) {
  if (rec_->count >= MAX_LOOP_EVENTS) return;
  LoopEvent& e = rec_->events[rec_->count++];
  e.tick = (uint16_t)(recPos_ < 0 ? 0 : recPos_);
  e.flags = (uint8_t)((start ? EV_START : 0) | ((spec.degree & 7) << 4) | (spec.mods & 15));
  e.octave = spec.octave;
}

void Looper::liveChordOn(const ChordSpec& spec) {
  liveActive_ = true;
  liveSpec_ = spec;
  if (armed_) {
    if (playing_ || external_) {
      // The beat is already running, so the take starts on the nearest
      // beat. A slightly early press is recorded at tick 0.
      int phase = barPos_ % TICKS_PER_QUARTER;
      int offset = phase < TICKS_PER_QUARTER / 2 ? phase : phase - TICKS_PER_QUARTER;
      recPos_ = offset;
      barPos_ = (offset + barTicks_) % barTicks_;
    } else {
      // The first chord defines beat one.
      recPos_ = 0;
      barPos_ = 0;
      listener_.rephase();
    }
    beginRecording();
  }
  if (recording_) addEvent(true, spec);
}

void Looper::liveChordOff() {
  liveActive_ = false;
  if (recording_) addEvent(false, liveSpec_);
}

void Looper::closeTake() {
  int bars = (recPos_ + barTicks_ / 2) / barTicks_;
  if (bars < 1) bars = 1;
  int length = bars * barTicks_;
  if (length > MAX_LOOP_TICKS) length = (MAX_LOOP_TICKS / barTicks_) * barTicks_;

  // Events past the rounded end are dropped.
  uint16_t kept = 0;
  for (int i = 0; i < rec_->count; i++) {
    if (rec_->events[i].tick < length) rec_->events[kept++] = rec_->events[i];
  }
  rec_->count = kept;
  recording_ = false;
  if (kept == 0) {
    listener_.loopChordOff();
    listener_.transportStopped();
    return;
  }
  rec_->length = (uint16_t)length;

  Loop* t = undo_;
  undo_ = cur_;
  cur_ = rec_;
  rec_ = t;
  dirty_ = true;

  // Keep going from where the take is now, so the loop stays on the beat:
  // pressed early, the rest of the bar plays out; pressed late, the loop
  // has already wrapped.
  playing_ = true;
  pos_ = (recPos_ < 0 ? 0 : recPos_) % length;
  buildPlaylist();
  liveActive_ = false;
  listener_.takeClosed();
  chase(true);
}

// ---- Playback ------------------------------------------------------------

int Looper::ownerOf(int idx) const {
  for (int i = idx - 1; i >= 0; i--) {
    if (cur_->events[i].flags & EV_START) return i;
  }
  return -1;
}

void Looper::buildPlaylist() {
  int length = cur_->length;
  int lastStart = -1;
  for (int i = 0; i < cur_->count; i++) {
    const LoopEvent& e = cur_->events[i];
    int eff = e.tick;
    if (quantTicks_) eff = ((e.tick + quantTicks_ / 2) / quantTicks_) * quantTicks_;
    if (e.flags & EV_START) {
      lastStart = eff;
    } else if (quantTicks_ && lastStart >= 0 && eff <= lastStart) {
      eff = lastStart + quantTicks_;  // a chord lasts at least one grid step
    }
    eff = ((eff % length) + length) % length;
    // Insertion sort by tick; equal ticks stay in recorded order.
    int j = i;
    while (j > 0 && playlist_[j - 1].tick > eff) {
      playlist_[j] = playlist_[j - 1];
      j--;
    }
    playlist_[j].tick = (uint16_t)eff;
    playlist_[j].idx = (uint16_t)i;
  }
  cursor_ = 0;
  while (cursor_ < cur_->count && playlist_[cursor_].tick <= pos_) cursor_++;
}

void Looper::apply(int idx, bool emit) {
  const LoopEvent& e = cur_->events[idx];
  if (e.flags & EV_START) {
    owner_ = idx;
    if (emit) listener_.loopChordOn(specOf(e));
  } else if (owner_ >= 0 && owner_ == ownerOf(idx)) {
    // Only the chord's own stop ends it. After quantise a stop can land
    // after the next chord has started, and must not cut that one off.
    owner_ = -1;
    if (emit) listener_.loopChordOff();
  }
}

// Works out which chord should be sounding at pos_ without playing the
// events on the way there.
void Looper::chase(bool emit) {
  owner_ = -1;
  for (int i = 0; i < cur_->count; i++) apply(playlist_[i].idx, false);
  cursor_ = 0;
  while (cursor_ < cur_->count && playlist_[cursor_].tick <= pos_) {
    apply(playlist_[cursor_].idx, false);
    cursor_++;
  }
  if (!emit) return;
  if (owner_ >= 0) listener_.loopChordOn(specOf(cur_->events[owner_]));
  else listener_.loopChordOff();
}

void Looper::fireDue() {
  while (cursor_ < cur_->count && playlist_[cursor_].tick <= pos_) {
    apply(playlist_[cursor_].idx, true);
    cursor_++;
  }
}

void Looper::tick() {
  barPos_ = (barPos_ + 1) % barTicks_;
  if (countIn_ > 0 && --countIn_ == 0) {
    recPos_ = 0;
    beginRecording();
    if (liveActive_) addEvent(true, liveSpec_);
    return;
  }
  if (recording_) {
    if (++recPos_ >= MAX_LOOP_TICKS) closeTake();
  } else if (playing_) {
    if (++pos_ >= cur_->length) {
      pos_ = 0;
      cursor_ = 0;
    }
    fireDue();
  }
}

}  // namespace cc
