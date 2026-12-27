// Turns chord, modifier and octave key presses into "play this chord" and
// "stop" according to the play mode (Hold or Latch).
#pragma once
#include "types.h"

namespace cc {

struct PerformerListener {
  virtual void liveChordOn(const ChordSpec& spec) = 0;  // also used to re-voice
  virtual void liveChordOff() = 0;
  virtual void panic() = 0;
  virtual ~PerformerListener() {}
};

class Performer {
 public:
  static const usec_t PANIC_HOLD_US = 1000000;

  explicit Performer(PerformerListener& l) : listener_(l) {}

  void chordKey(uint8_t degree, bool down);
  void modKey(uint8_t modBit, bool down);
  void octKey(int dir, bool down, usec_t now);  // dir is -1 or +1
  void update(usec_t now);

  void setMode(PlayMode mode);  // switching to Hold releases a latched chord
  PlayMode mode() const { return mode_; }
  void releaseAll();            // stops the chord and tells the listener
  void reset();                 // forgets the chord without telling the listener

  bool active() const { return active_; }
  const ChordSpec& current() const { return current_; }
  int8_t octave() const { return octave_; }
  uint8_t mods() const { return mods_; }
  bool bothOctHeld() const { return octHeld_[0] && octHeld_[1]; }
  // Call when the encoder was turned with both octave keys held, so that
  // releasing them does not also reset the octave.
  void octGestureUsed() { gestureUsed_ = true; }

 private:
  void play(uint8_t degree, uint8_t mods);
  void setOctave(int octave);

  PerformerListener& listener_;
  PlayMode mode_ = MODE_HOLD;
  uint8_t mods_ = 0;
  int8_t octave_ = 0;
  bool active_ = false;
  ChordSpec current_ = {0, 0, 0};
  uint8_t held_[7];          // Hold mode: chord keys down, oldest first
  uint8_t heldCount_ = 0;
  bool octHeld_[2] = {false, false};
  bool gesture_ = false;     // both octave keys went down together
  bool gestureUsed_ = false;
  int8_t octBeforeGesture_ = 0;
  usec_t gestureSince_ = 0;
};

}  // namespace cc
