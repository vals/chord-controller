// Real-time chord looper. Records chord starts and stops as scale degree +
// modifiers + octave against a 96 PPQN tick count, and plays them back with
// quantise applied at playback time.
#pragma once
#include "types.h"

namespace cc {

static const int MAX_LOOP_EVENTS = 512;
static const int MAX_LOOP_TICKS = 49152;  // 128 bars of 4/4

struct LoopEvent {
  uint16_t tick;
  uint8_t flags;   // bit 7: chord start (else stop); bits 4-6 degree; bits 0-3 mods
  int8_t octave;
};

struct Loop {
  uint16_t length = 0;  // ticks; 0 = empty
  uint16_t count = 0;
  LoopEvent events[MAX_LOOP_EVENTS];
};

struct LooperListener {
  virtual void loopChordOn(const ChordSpec& spec) = 0;
  virtual void loopChordOff() = 0;
  // The transport started or stopped because of a key on this device.
  virtual void transportStarted() = 0;
  virtual void transportStopped() = 0;
  // The beat should restart from now (internal clock only).
  virtual void rephase() = 0;
  // A take was closed; the live chord now belongs to the loop.
  virtual void takeClosed() = 0;
  virtual ~LooperListener() {}
};

enum TransportState : uint8_t { T_STOPPED, T_ARMED, T_COUNT_IN, T_RECORDING, T_PLAYING };

class Looper {
 public:
  static const usec_t DOUBLE_PRESS_US = 400000;

  explicit Looper(LooperListener& l);

  void setBeatsPerBar(uint8_t beats);
  void setQuantise(uint8_t quantise);
  void setCountIn(bool on) { countInOn_ = on; }
  void setExternalClock(bool external) { external_ = external; }

  void recPress(usec_t now);
  void playPress();
  void start(bool fromExternal);  // play from the top
  void stop(bool fromExternal);
  void clear();                   // empties the loop; undo brings it back
  void undo();
  void tick();                    // call once per 96 PPQN tick

  // What the player's keys are doing, for recording.
  void liveChordOn(const ChordSpec& spec);
  void liveChordOff();

  TransportState state() const;
  bool playing() const { return playing_; }
  bool recording() const { return recording_; }
  bool running() const { return playing_ || recording_; }
  bool hasLoop() const { return cur_->length > 0; }
  bool hasUndo() const { return undo_->length > 0; }
  int barTicks() const { return barTicks_; }
  int barPos() const { return barPos_; }     // tick within the current bar
  int position() const;                      // tick within loop or take
  int lengthTicks() const { return cur_->length; }

  const Loop& loop() const { return *cur_; }
  void load(const Loop& loop);               // replaces the loop; stops first
  bool takeDirty();                          // true once after the loop changed

 private:
  void beginRecording();
  void closeTake();
  void addEvent(bool start, const ChordSpec& spec);
  void buildPlaylist();
  void chase(bool emit);
  void fireDue();
  void apply(int idx, bool emit);
  int ownerOf(int idx) const;
  static ChordSpec specOf(const LoopEvent& e);

  LooperListener& listener_;
  Loop bufs_[3];
  Loop* cur_;
  Loop* undo_;
  Loop* rec_;

  struct PlayItem { uint16_t tick; uint16_t idx; };
  PlayItem playlist_[MAX_LOOP_EVENTS];
  int cursor_ = 0;
  int owner_ = -1;      // index of the start event whose chord is sounding

  int barTicks_ = 4 * TICKS_PER_QUARTER;
  int quantTicks_ = 0;
  uint8_t quantise_ = Q_OFF;
  bool countInOn_ = false;
  bool external_ = false;

  bool playing_ = false;
  bool recording_ = false;
  bool armed_ = false;
  int countIn_ = 0;
  int barPos_ = 0;
  int pos_ = 0;
  int32_t recPos_ = 0;
  bool liveActive_ = false;
  ChordSpec liveSpec_ = {0, 0, 0};
  usec_t armPressAt_ = 0;
  bool dirty_ = false;
};

}  // namespace cc
