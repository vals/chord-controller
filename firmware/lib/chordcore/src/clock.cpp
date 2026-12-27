#include "clock.h"

namespace cc {

// One tick lasts 60e6 / (bpm * 96) us, so a tick is due each time
// elapsed_us * bpm reaches 625000. Integer maths, no drift.
static const uint64_t TICK_UNITS = 60000000ull / TICKS_PER_QUARTER;

void Clock::setAllowExternal(bool allow, usec_t now) {
  allowExternal_ = allow;
  if (!allow && external_) endExternal(now);
}

void Clock::endExternal(usec_t now) {
  external_ = false;
  pulseInterval_ = 0;
  owed_ = 0;
  subRemaining_ = 0;
  resetPhase(now);
}

void Clock::resetPhase(usec_t now) {
  last_ = now;
  acc_ = 0;
  started_ = true;
}

uint16_t Clock::bpm() const {
  if (external_ && pulseInterval_) {
    return (uint16_t)((60000000ull + pulseInterval_ * 12) / (pulseInterval_ * 24));
  }
  return bpm_;
}

bool Clock::takeExternalLost() {
  bool l = lost_;
  lost_ = false;
  return l;
}

void Clock::onExternalPulse(usec_t now) {
  if (!allowExternal_) return;
  if (external_ && now - lastPulse_ < EXTERNAL_TIMEOUT_US / 2) {
    usec_t interval = now - lastPulse_;
    pulseInterval_ = pulseInterval_ ? (pulseInterval_ * 3 + interval) / 4 : interval;
  }
  external_ = true;
  lastPulse_ = now;
  // Each pulse is 4 ticks: one now, three spread over the expected gap.
  owed_ += subRemaining_ + 1;
  subRemaining_ = 3;
  subStep_ = (pulseInterval_ ? pulseInterval_ : TICK_UNITS * 4 / bpm_) / 4;
  subNextAt_ = now + subStep_;
}

int Clock::update(usec_t now) {
  if (external_) {
    if (now - lastPulse_ > EXTERNAL_TIMEOUT_US) {
      endExternal(now);
      lost_ = true;
      return 0;
    }
    int ticks = owed_;
    owed_ = 0;
    while (subRemaining_ > 0 && now >= subNextAt_) {
      ticks++;
      subRemaining_--;
      subNextAt_ += subStep_;
    }
    return ticks;
  }

  if (!started_) resetPhase(now);
  acc_ += (now - last_) * bpm_;
  last_ = now;
  int ticks = 0;
  while (acc_ >= TICK_UNITS) {
    acc_ -= TICK_UNITS;
    if (++ticks >= 16) {  // far behind (a long stall): drop the backlog
      acc_ = 0;
      break;
    }
  }
  return ticks;
}

}  // namespace cc
