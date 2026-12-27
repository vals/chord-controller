// The whole instrument without the hardware: feed it key events, encoder
// turns, incoming MIDI realtime bytes and the time, and it sends MIDI to a
// MidiSink and describes what the screen should show.
#pragma once
#include "chord.h"
#include "clock.h"
#include "looper.h"
#include "performer.h"
#include "types.h"
#include "voice.h"

namespace cc {

enum MenuItem : uint8_t {
  MENU_HOME,  // turning the encoder sets the tempo
  MENU_KEY, MENU_SCALE, MENU_MODE, MENU_INVERSION, MENU_BASS, MENU_STRUM,
  MENU_VELOCITY, MENU_CHANNEL, MENU_QUANTISE, MENU_METRONOME, MENU_COUNT_IN,
  MENU_TIME_SIG, MENU_CLOCK, MENU_SLOT, MENU_ITEMS
};

struct DisplayModel {
  char key[4];
  char scale[8];
  char chord[20];        // empty when silent
  uint8_t playMode;
  int8_t octave;
  uint8_t transport;     // TransportState
  uint16_t bar, bars;    // 1-based position and loop length in bars
  uint8_t beat;          // 1-based
  uint16_t bpm;
  bool externalClock;
  bool hasLoop;
  uint8_t slot;          // 1-based
  bool menuOpen;
  char menuLabel[12];
  char menuValue[14];
};

class Controller : private PerformerListener, private LooperListener {
 public:
  static const usec_t ENC_LONG_PRESS_US = 500000;
  static const usec_t CLEAR_HOLD_US = 1000000;
  static const usec_t MENU_TIMEOUT_US = 5000000;
  static const uint8_t CLICK_CHANNEL = 10;
  static const uint8_t CLICK_NOTE = 37;  // rim shot

  explicit Controller(MidiSink& sink);

  void begin(const Settings& settings, usec_t now);
  void keyEvent(uint8_t key, bool down, usec_t now);
  void encoderTurn(int detents, usec_t now);
  void midiRealtimeIn(uint8_t status, usec_t now);
  void update(usec_t now);

  const Settings& settings() const { return settings_; }
  bool takeSettingsDirty();
  bool takeLoopDirty() { return looper_.takeDirty(); }
  // True once when the loop slot setting changed. The caller saves the
  // current loop under `from` and loads slot `to` with loadLoop().
  bool takeSlotChange(uint8_t& from, uint8_t& to);
  const Loop& loop() const { return looper_.loop(); }
  void loadLoop(const Loop& loop) { looper_.load(loop); }

  bool beatLed() const;
  void fillDisplay(DisplayModel& m) const;
  uint8_t menuItem() const { return menu_; }
  usec_t lastActivity() const { return lastActivity_; }
  // True when nothing is sounding or running, so it is safe to block
  // (flash writes) or sleep.
  bool idle() const;

  Looper& looper() { return looper_; }
  Performer& performer() { return performer_; }

 private:
  // PerformerListener
  void liveChordOn(const ChordSpec& spec) override;
  void liveChordOff() override;
  void panic() override;
  // LooperListener
  void loopChordOn(const ChordSpec& spec) override;
  void loopChordOff() override;
  void transportStarted() override;
  void transportStopped() override;
  void rephase() override;
  void takeClosed() override;

  void play(const ChordSpec& spec);
  void silence();
  void onTick();
  void applySettings();
  void changeSetting(int delta);
  void clickOff();

  MidiSink& sink_;
  Settings settings_;
  Voice voice_;
  Performer performer_;
  Looper looper_;
  Clock clock_;

  usec_t now_ = 0;
  usec_t lastActivity_ = 0;
  bool liveActive_ = false;
  bool sounding_ = false;
  ChordSpec soundingSpec_ = {0, 0, 0};
  char chordName_[20] = "";
  NoteSet prevVoicing_ = {0, {0}};

  uint8_t menu_ = MENU_HOME;
  usec_t menuTouched_ = 0;
  bool settingsDirty_ = false;
  bool slotChanged_ = false;
  uint8_t slotFrom_ = 0;

  bool encHeld_ = false, encLongDone_ = false;
  usec_t encSince_ = 0;
  bool recHeld_ = false, playHeld_ = false, clearDone_ = false;
  usec_t bothSince_ = 0;
  int clickTicks_ = 0;
};

}  // namespace cc
