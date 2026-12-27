#include "controller.h"

#include <stdio.h>
#include <string.h>

namespace cc {

Controller::Controller(MidiSink& sink)
    : sink_(sink), voice_(sink), performer_(*this), looper_(*this) {}

void Controller::begin(const Settings& settings, usec_t now) {
  settings_ = settings;
  now_ = lastActivity_ = now;
  applySettings();
  clock_.resetPhase(now);
}

void Controller::applySettings() {
  Settings& s = settings_;
  s.keyRoot %= 12;
  if (s.scale >= SCALE_COUNT) s.scale = SCALE_MAJOR;
  if (s.inversion >= INV_COUNT) s.inversion = INV_AUTO;
  if (s.playMode > MODE_LATCH) s.playMode = MODE_HOLD;
  if (s.strumMs > 50) s.strumMs = 50;
  if (s.velocity < 1) s.velocity = 1;
  if (s.velocity > 127) s.velocity = 127;
  if (s.channel < 1 || s.channel > 16) s.channel = 1;
  if (s.bpm < 40) s.bpm = 40;
  if (s.bpm > 240) s.bpm = 240;
  if (s.quantise >= Q_COUNT) s.quantise = Q_OFF;
  if (s.metronome >= MET_COUNT) s.metronome = MET_LED;
  if (s.beatsPerBar != 3) s.beatsPerBar = 4;
  if (s.clockSource > CLOCK_AUTO) s.clockSource = CLOCK_AUTO;
  if (s.loopSlot > 3) s.loopSlot = 0;

  performer_.setMode((PlayMode)s.playMode);
  clock_.setBpm(s.bpm);
  clock_.setAllowExternal(s.clockSource == CLOCK_AUTO, now_);
  looper_.setBeatsPerBar(s.beatsPerBar);
  looper_.setQuantise(s.quantise);
  looper_.setCountIn(s.countIn != 0);
}

// ---- Sound ---------------------------------------------------------------

void Controller::play(const ChordSpec& spec) {
  NoteSet voiced;
  NoteSet notes = voiceChord(settings_, spec, prevVoicing_.n ? &prevVoicing_ : nullptr, &voiced);
  prevVoicing_ = voiced;
  voice_.setNotes(notes, settings_.channel, settings_.velocity, settings_.strumMs, now_);
  sounding_ = true;
  soundingSpec_ = spec;
  chordName(settings_, spec, &voiced, chordName_, sizeof(chordName_));
}

void Controller::silence() {
  voice_.allOff();
  sounding_ = false;
  chordName_[0] = 0;
}

void Controller::liveChordOn(const ChordSpec& spec) {
  liveActive_ = true;           // before the looper call: it may stop the loop
  looper_.liveChordOn(spec);
  play(spec);
}

void Controller::liveChordOff() {
  liveActive_ = false;
  looper_.liveChordOff();
  silence();                    // the loop comes back in at its next chord
}

void Controller::panic() {
  if (liveActive_) looper_.liveChordOff();
  liveActive_ = false;
  silence();
  sink_.controlChange(settings_.channel, 123, 0);  // all notes off
}

void Controller::loopChordOn(const ChordSpec& spec) {
  if (!liveActive_) play(spec);  // a chord played by hand overrides the loop
}

void Controller::loopChordOff() {
  if (!liveActive_) silence();
}

void Controller::transportStarted() {
  if (clock_.external()) return;
  sink_.realtime(0xFA);
  sink_.realtime(0xF8);  // first clock of the song goes with the start
}

void Controller::transportStopped() {
  performer_.reset();
  liveActive_ = false;
  silence();
  clickOff();
  if (!clock_.external()) sink_.realtime(0xFC);
}

void Controller::rephase() { clock_.resetPhase(now_); }

void Controller::takeClosed() {
  // The chord under the player's fingers is now the loop's. Forget it as a
  // live chord so it does not override playback; the looper re-states it.
  performer_.reset();
  liveActive_ = false;
}

// ---- Time ----------------------------------------------------------------

void Controller::clickOff() {
  if (clickTicks_ > 0) sink_.noteOff(CLICK_CHANNEL, CLICK_NOTE);
  clickTicks_ = 0;
}

void Controller::onTick() {
  looper_.tick();
  int barPos = looper_.barPos();
  if (!clock_.external() && barPos % 4 == 0) sink_.realtime(0xF8);

  if (clickTicks_ > 0 && --clickTicks_ == 0) sink_.noteOff(CLICK_CHANNEL, CLICK_NOTE);
  if (barPos % TICKS_PER_QUARTER == 0 && settings_.metronome == MET_LED_CLICK &&
      looper_.state() != T_STOPPED) {
    clickOff();
    sink_.noteOn(CLICK_CHANNEL, CLICK_NOTE, barPos == 0 ? 127 : 90);
    clickTicks_ = 12;
  }
}

void Controller::update(usec_t now) {
  now_ = now;
  looper_.setExternalClock(clock_.external());
  int ticks = clock_.update(now);
  for (int i = 0; i < ticks; i++) onTick();
  if (clock_.takeExternalLost()) looper_.stop(true), transportStopped();

  performer_.update(now);
  voice_.update(now);

  if (encHeld_ && !encLongDone_ && now - encSince_ >= ENC_LONG_PRESS_US) {
    encLongDone_ = true;
    settings_.playMode = settings_.playMode == MODE_HOLD ? MODE_LATCH : MODE_HOLD;
    performer_.setMode((PlayMode)settings_.playMode);
    settingsDirty_ = true;
  }
  if (recHeld_ && playHeld_ && !clearDone_ && now - bothSince_ >= CLEAR_HOLD_US) {
    clearDone_ = true;
    looper_.clear();
  }
  if (menu_ != MENU_HOME && now - menuTouched_ >= MENU_TIMEOUT_US) menu_ = MENU_HOME;
}

void Controller::midiRealtimeIn(uint8_t status, usec_t now) {
  now_ = now;
  if (settings_.clockSource != CLOCK_AUTO) return;
  switch (status) {
    case 0xF8:
      clock_.onExternalPulse(now);
      break;
    case 0xFA:  // start
    case 0xFB:  // continue: treated as start, there is no song position
      looper_.setExternalClock(true);
      looper_.start(true);
      break;
    case 0xFC:
      if (looper_.running()) {
        looper_.stop(true);
        transportStopped();
      }
      break;
  }
}

// ---- Keys and encoder ----------------------------------------------------

void Controller::keyEvent(uint8_t key, bool down, usec_t now) {
  now_ = lastActivity_ = now;
  if (key <= KEY_CHORD_7) {
    performer_.chordKey(key, down);
    return;
  }
  switch (key) {
    case KEY_OCT_DOWN: performer_.octKey(-1, down, now); break;
    case KEY_OCT_UP: performer_.octKey(+1, down, now); break;
    case KEY_MOD_7: performer_.modKey(MOD_7, down); break;
    case KEY_MOD_SUS: performer_.modKey(MOD_SUS, down); break;
    case KEY_MOD_ADD9: performer_.modKey(MOD_ADD9, down); break;
    case KEY_MOD_FLIP: performer_.modKey(MOD_FLIP, down); break;
    case KEY_REC:
    case KEY_PLAY: {
      bool& held = key == KEY_REC ? recHeld_ : playHeld_;
      if (held == down) break;
      held = down;
      if (!down) break;
      if (recHeld_ && playHeld_) {
        bothSince_ = now;
        clearDone_ = false;
      }
      if (key == KEY_REC) looper_.recPress(now);
      else looper_.playPress();
      break;
    }
    case KEY_ENC:
      if (down && !encHeld_) {
        encHeld_ = true;
        encLongDone_ = false;
        encSince_ = now;
      } else if (!down && encHeld_) {
        encHeld_ = false;
        if (!encLongDone_) {  // short press: next menu item
          menu_ = (uint8_t)((menu_ + 1) % MENU_ITEMS);
          menuTouched_ = now;
        }
      }
      break;
  }
}

static int clampi(int v, int lo, int hi) { return v < lo ? lo : v > hi ? hi : v; }
static int wrapi(int v, int n) { return ((v % n) + n) % n; }

void Controller::encoderTurn(int detents, usec_t now) {
  if (!detents) return;
  now_ = lastActivity_ = now;
  if (performer_.bothOctHeld()) {
    // Shortcut: both octave keys + turn changes the key.
    performer_.octGestureUsed();
    settings_.keyRoot = (uint8_t)wrapi(settings_.keyRoot + detents, 12);
    settingsDirty_ = true;
    return;
  }
  menuTouched_ = now;
  changeSetting(detents);
}

void Controller::changeSetting(int d) {
  Settings& s = settings_;
  Settings before = s;
  switch (menu_) {
    case MENU_HOME:
      if (clock_.external()) return;  // tempo comes from outside
      s.bpm = (uint16_t)clampi(s.bpm + d, 40, 240);
      break;
    case MENU_KEY: s.keyRoot = (uint8_t)wrapi(s.keyRoot + d, 12); break;
    case MENU_SCALE: s.scale = (uint8_t)wrapi(s.scale + d, SCALE_COUNT); break;
    case MENU_MODE: s.playMode = (uint8_t)clampi(s.playMode + d, 0, 1); break;
    case MENU_INVERSION: s.inversion = (uint8_t)clampi(s.inversion + d, 0, INV_COUNT - 1); break;
    case MENU_BASS: s.bass = (uint8_t)clampi(s.bass + d, 0, 1); break;
    case MENU_STRUM: s.strumMs = (uint8_t)clampi(s.strumMs + d * 5, 0, 50); break;
    case MENU_VELOCITY: s.velocity = (uint8_t)clampi(s.velocity + d, 1, 127); break;
    case MENU_CHANNEL: s.channel = (uint8_t)clampi(s.channel + d, 1, 16); break;
    case MENU_QUANTISE: s.quantise = (uint8_t)clampi(s.quantise + d, 0, Q_COUNT - 1); break;
    case MENU_METRONOME: s.metronome = (uint8_t)clampi(s.metronome + d, 0, MET_COUNT - 1); break;
    case MENU_COUNT_IN: s.countIn = (uint8_t)clampi(s.countIn + d, 0, 1); break;
    case MENU_TIME_SIG: s.beatsPerBar = d > 0 ? 4 : 3; break;
    case MENU_CLOCK: s.clockSource = (uint8_t)clampi(s.clockSource + d, 0, 1); break;
    case MENU_SLOT: s.loopSlot = (uint8_t)clampi(s.loopSlot + d, 0, 3); break;
  }
  if (memcmp(&before, &s, sizeof(s)) == 0) return;
  settingsDirty_ = true;

  if (s.channel != before.channel) {
    // Notes must end on the channel they started on.
    performer_.releaseAll();
    silence();
  }
  if (s.loopSlot != before.loopSlot) {
    looper_.stop(false);
    if (!slotChanged_) slotFrom_ = before.loopSlot;
    slotChanged_ = true;
  }
  applySettings();
}

bool Controller::takeSettingsDirty() {
  bool d = settingsDirty_;
  settingsDirty_ = false;
  return d;
}

bool Controller::takeSlotChange(uint8_t& from, uint8_t& to) {
  if (!slotChanged_) return false;
  slotChanged_ = false;
  from = slotFrom_;
  to = settings_.loopSlot;
  return from != to;
}

// ---- Output state --------------------------------------------------------

bool Controller::idle() const {
  return !sounding_ && !voice_.anyActive() && looper_.state() == T_STOPPED;
}

bool Controller::beatLed() const {
  if (settings_.metronome == MET_OFF) return false;
  int barPos = looper_.barPos();
  int phase = barPos % TICKS_PER_QUARTER;
  return phase < (barPos < TICKS_PER_QUARTER ? 24 : 10);  // longer on beat one
}

static const char* const kMenuLabels[MENU_ITEMS] = {
    "Tempo", "Key", "Scale", "Play mode", "Inversion", "Bass", "Strum",
    "Velocity", "Channel", "Quantise", "Metronome", "Count-in", "Time sig",
    "Clock", "Loop slot"};

void Controller::fillDisplay(DisplayModel& m) const {
  const Settings& s = settings_;
  memset(&m, 0, sizeof(m));
  snprintf(m.key, sizeof(m.key), "%s", keyName(s.keyRoot));
  snprintf(m.scale, sizeof(m.scale), "%s", scaleShortName(s.scale));
  snprintf(m.chord, sizeof(m.chord), "%s", chordName_);
  m.playMode = s.playMode;
  m.octave = performer_.octave();
  m.transport = looper_.state();
  int bar = looper_.barTicks();
  int pos = looper_.position();
  m.bar = (uint16_t)(pos / bar + 1);
  m.bars = (uint16_t)(looper_.lengthTicks() / bar);
  m.beat = (uint8_t)(looper_.barPos() / TICKS_PER_QUARTER + 1);
  m.bpm = clock_.bpm();
  m.externalClock = clock_.external();
  m.hasLoop = looper_.hasLoop();
  m.slot = (uint8_t)(s.loopSlot + 1);
  m.menuOpen = menu_ != MENU_HOME;
  snprintf(m.menuLabel, sizeof(m.menuLabel), "%s", kMenuLabels[menu_]);

  static const char* const inv[] = {"Root", "1st", "2nd", "3rd", "Auto"};
  static const char* const quant[] = {"Off", "1/16", "1/8", "1/4", "1 bar"};
  static const char* const met[] = {"Off", "LED", "LED+click"};
  char* v = m.menuValue;
  size_t n = sizeof(m.menuValue);
  switch (menu_) {
    case MENU_HOME: snprintf(v, n, "%u", (unsigned)m.bpm); break;
    case MENU_KEY: snprintf(v, n, "%s", keyName(s.keyRoot)); break;
    case MENU_SCALE: snprintf(v, n, "%s", scaleName(s.scale)); break;
    case MENU_MODE: snprintf(v, n, "%s", s.playMode == MODE_LATCH ? "Latch" : "Hold"); break;
    case MENU_INVERSION: snprintf(v, n, "%s", inv[s.inversion]); break;
    case MENU_BASS: snprintf(v, n, "%s", s.bass ? "Root -1 oct" : "Off"); break;
    case MENU_STRUM: snprintf(v, n, "%u ms", (unsigned)s.strumMs); break;
    case MENU_VELOCITY: snprintf(v, n, "%u", (unsigned)s.velocity); break;
    case MENU_CHANNEL: snprintf(v, n, "%u", (unsigned)s.channel); break;
    case MENU_QUANTISE: snprintf(v, n, "%s", quant[s.quantise]); break;
    case MENU_METRONOME: snprintf(v, n, "%s", met[s.metronome]); break;
    case MENU_COUNT_IN: snprintf(v, n, "%s", s.countIn ? "1 bar" : "Off"); break;
    case MENU_TIME_SIG: snprintf(v, n, "%u/4", (unsigned)s.beatsPerBar); break;
    case MENU_CLOCK: snprintf(v, n, "%s", s.clockSource == CLOCK_AUTO ? "Auto ext" : "Internal"); break;
    case MENU_SLOT: snprintf(v, n, "%u", (unsigned)m.slot); break;
  }
}

}  // namespace cc
