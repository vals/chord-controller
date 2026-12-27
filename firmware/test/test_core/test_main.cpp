// Host unit tests for the hardware-free core. Run with: pio test -e native
#include <unity.h>

#include <stdlib.h>
#include <string.h>
#include <string>
#include <vector>

#include "controller.h"

using namespace cc;

// ---- Test doubles ----------------------------------------------------------

struct Msg {
  char type;  // 'n' on, 'f' off, 'c' cc, 'r' realtime
  uint8_t ch, a, b;
};

struct FakeSink : MidiSink {
  std::vector<Msg> log;
  bool on[17][128] = {};
  int errors = 0;       // double note-ons or offs for silent notes
  int clocks = 0, starts = 0, stops = 0;
  void noteOn(uint8_t ch, uint8_t note, uint8_t vel) override {
    if (on[ch][note]) errors++;
    on[ch][note] = true;
    log.push_back({'n', ch, note, vel});
  }
  void noteOff(uint8_t ch, uint8_t note) override {
    if (!on[ch][note]) errors++;
    on[ch][note] = false;
    log.push_back({'f', ch, note, 0});
  }
  void controlChange(uint8_t ch, uint8_t cc, uint8_t v) override {
    log.push_back({'c', ch, cc, v});
  }
  void realtime(uint8_t s) override {
    if (s == 0xF8) clocks++;
    if (s == 0xFA) starts++;
    if (s == 0xFC) stops++;
    log.push_back({'r', 0, s, 0});
  }
  // Notes sounding on a channel, as "60 64 67".
  std::string sounding(uint8_t ch = 1) const {
    std::string s;
    for (int n = 0; n < 128; n++) {
      if (!on[ch][n]) continue;
      if (!s.empty()) s += " ";
      s += std::to_string(n);
    }
    return s;
  }
  int count(uint8_t ch = 1) const {
    int c = 0;
    for (int n = 0; n < 128; n++) c += on[ch][n];
    return c;
  }
};

static std::string notesStr(const NoteSet& ns) {
  std::string s;
  for (int i = 0; i < ns.n; i++) {
    if (i) s += " ";
    s += std::to_string(ns.notes[i]);
  }
  return s;
}

static std::string nameOf(const Settings& s, uint8_t degree, uint8_t mods = 0) {
  char buf[24];
  ChordSpec c = {degree, mods, 0};
  chordName(s, c, nullptr, buf, sizeof(buf));
  return buf;
}

static std::string row(const Settings& s, uint8_t mods = 0) {
  std::string out;
  for (int d = 0; d < 7; d++) {
    if (d) out += " ";
    out += nameOf(s, (uint8_t)d, mods);
  }
  return out;
}

static Settings rootPos() {
  Settings s;
  s.inversion = INV_ROOT;
  return s;
}

#define EQ_STR(expected, actual) \
  do { \
    std::string eq_actual = (actual); \
    TEST_ASSERT_EQUAL_STRING(expected, eq_actual.c_str()); \
  } while (0)

void setUp() {}
void tearDown() {}

// ---- Chord engine ----------------------------------------------------------

void test_major_scale_triads() {
  Settings s = rootPos();
  EQ_STR("C Dm Em F G Am Bdim", row(s));
  EQ_STR("Cmaj7 Dm7 Em7 Fmaj7 G7 Am7 Bm7b5", row(s, MOD_7));
  ChordSpec c = {0, 0, 0};
  EQ_STR("60 64 67", notesStr(voiceChord(s, c, nullptr, nullptr)));
  c.degree = 4;
  EQ_STR("67 71 74", notesStr(voiceChord(s, c, nullptr, nullptr)));
  c.degree = 6;
  c.mods = MOD_7;
  EQ_STR("71 74 77 81", notesStr(voiceChord(s, c, nullptr, nullptr)));
}

void test_minor_and_modes() {
  Settings s = rootPos();
  s.keyRoot = 9;
  s.scale = SCALE_NATURAL_MINOR;
  EQ_STR("Am Bdim C Dm Em F G", row(s));
  s.scale = SCALE_HARMONIC_MINOR;
  EQ_STR("Am Bdim Caug Dm E F G#dim", row(s));
  EQ_STR("AmM7 Bm7b5 Cmaj7#5 Dm7 E7 Fmaj7 G#dim7", row(s, MOD_7));
  s.scale = SCALE_MELODIC_MINOR;
  EQ_STR("Am Bm Caug D E F#dim G#dim", row(s));
  s.keyRoot = 2;
  s.scale = SCALE_DORIAN;
  EQ_STR("Dm Em F G Am Bdim C", row(s));
  s.keyRoot = 4;
  s.scale = SCALE_PHRYGIAN;
  EQ_STR("Em F G Am Bdim C Dm", row(s));
  s.keyRoot = 5;
  s.scale = SCALE_LYDIAN;
  EQ_STR("F G Am Bdim C Dm Em", row(s));
  s.keyRoot = 7;
  s.scale = SCALE_MIXOLYDIAN;
  EQ_STR("G Am Bdim C Dm Em F", row(s));
  s.keyRoot = 11;
  s.scale = SCALE_LOCRIAN;
  EQ_STR("Bdim C Dm Em F G Am", row(s));
}

void test_note_spelling() {
  Settings s = rootPos();
  s.keyRoot = 3;
  EQ_STR("Eb Fm Gm Ab Bb Cm Ddim", row(s));
  s.keyRoot = 6;
  EQ_STR("F# G#m A#m B C# D#m E#dim", row(s));
  s.keyRoot = 0;
  s.scale = SCALE_NATURAL_MINOR;
  EQ_STR("Cm Ddim Eb Fm Gm Ab Bb", row(s));
}

void test_modifiers_on_V() {
  Settings s = rootPos();
  EQ_STR("G7", nameOf(s, 4, MOD_7));
  EQ_STR("Gsus4", nameOf(s, 4, MOD_SUS));
  EQ_STR("Gadd9", nameOf(s, 4, MOD_ADD9));
  EQ_STR("G9", nameOf(s, 4, MOD_7 | MOD_ADD9));
  EQ_STR("Gm", nameOf(s, 4, MOD_FLIP));
  EQ_STR("G7sus4", nameOf(s, 4, MOD_7 | MOD_SUS));
  EQ_STR("Gsus2", nameOf(s, 4, MOD_SUS | MOD_ADD9));

  ChordSpec c = {4, MOD_SUS, 0};
  EQ_STR("67 72 74", notesStr(voiceChord(s, c, nullptr, nullptr)));
  c.mods = MOD_SUS | MOD_ADD9;
  EQ_STR("67 69 74", notesStr(voiceChord(s, c, nullptr, nullptr)));
  c.mods = MOD_7 | MOD_ADD9;
  EQ_STR("67 71 74 77 81", notesStr(voiceChord(s, c, nullptr, nullptr)));
  c.mods = MOD_ADD9;
  EQ_STR("67 71 74 81", notesStr(voiceChord(s, c, nullptr, nullptr)));
}

void test_flip() {
  Settings s = rootPos();
  EQ_STR("Cm D E Fm Gm A Bm", row(s, MOD_FLIP));
  EQ_STR("Fm7", nameOf(s, 3, MOD_FLIP | MOD_7));   // borrowed iv7
  EQ_STR("D7", nameOf(s, 1, MOD_FLIP | MOD_7));    // secondary dominant
  EQ_STR("Bm7", nameOf(s, 6, MOD_FLIP | MOD_7));
  // sus4 on IV uses a perfect 4th (Bb), not the scale's B.
  ChordSpec c = {3, MOD_SUS, 0};
  EQ_STR("65 70 72", notesStr(voiceChord(s, c, nullptr, nullptr)));
}

void test_inversions_octave_bass() {
  Settings s = rootPos();
  ChordSpec c = {0, 0, 0};
  s.inversion = INV_1;
  NoteSet voiced;
  EQ_STR("64 67 72", notesStr(voiceChord(s, c, nullptr, &voiced)));
  char buf[24];
  chordName(s, c, &voiced, buf, sizeof(buf));
  TEST_ASSERT_EQUAL_STRING("C/E", buf);
  s.inversion = INV_2;
  EQ_STR("67 72 76", notesStr(voiceChord(s, c, nullptr, nullptr)));
  s.inversion = INV_3;  // a triad has no 3rd inversion; stays at 2nd
  EQ_STR("67 72 76", notesStr(voiceChord(s, c, nullptr, nullptr)));
  c.mods = MOD_7;
  EQ_STR("71 72 76 79", notesStr(voiceChord(s, c, nullptr, nullptr)));

  s.inversion = INV_ROOT;
  c.mods = 0;
  c.octave = -1;
  EQ_STR("48 52 55", notesStr(voiceChord(s, c, nullptr, nullptr)));
  c.octave = 2;
  s.bass = 1;
  EQ_STR("72 84 88 91", notesStr(voiceChord(s, c, nullptr, nullptr)));

  // Keys G to B sit below middle C so every key stays in a similar range.
  s.bass = 0;
  c.octave = 0;
  s.keyRoot = 7;
  EQ_STR("55 59 62", notesStr(voiceChord(s, c, nullptr, nullptr)));
}

static int totalMove(const NoteSet& a, const NoteSet& b) {
  int cost = 0;
  for (int i = 0; i < b.n; i++) {
    int best = 99;
    for (int j = 0; j < a.n; j++) {
      int d = abs((int)a.notes[j] - (int)b.notes[i]);
      if (d < best) best = d;
    }
    cost += best;
  }
  return cost;
}

void test_auto_voice_leading() {
  Settings s;  // Auto is the default
  NoteSet prev, cur;
  ChordSpec c = {0, 0, 0};
  NoteSet first = voiceChord(s, c, nullptr, &prev);
  EQ_STR("60 64 67", notesStr(first));  // no previous chord: root position
  c.degree = 4;                          // C -> G keeps G, moves by a step
  EQ_STR("59 62 67", notesStr(voiceChord(s, c, &prev, &cur)));
  prev = cur;
  c.degree = 5;                          // G -> Am
  EQ_STR("60 64 69", notesStr(voiceChord(s, c, &prev, &cur)));

  // A long random progression never drifts out of range and always moves
  // less than the root-position voicing would.
  srand(1);
  Settings fixed = rootPos();
  prev = cur;
  for (int i = 0; i < 500; i++) {
    ChordSpec r = {(uint8_t)(rand() % 7), (uint8_t)(rand() % 16), 0};
    NoteSet a = voiceChord(s, r, &prev, &cur);
    NoteSet plain = voiceChord(fixed, r, nullptr, nullptr);
    TEST_ASSERT_TRUE(totalMove(prev, a) <= totalMove(prev, plain));
    TEST_ASSERT_EQUAL(plain.n, a.n);
    for (int k = 0; k < a.n; k++) {
      TEST_ASSERT_TRUE(a.notes[k] >= 48 && a.notes[k] <= 98);
    }
    prev = cur;
  }
}

// ---- Voice -----------------------------------------------------------------

void test_voice_legato_and_strum() {
  FakeSink sink;
  Voice v(sink);
  NoteSet c = {3, {60, 64, 67}};
  NoteSet am = {3, {60, 64, 69}};
  v.setNotes(c, 1, 100, 0, 0);
  TEST_ASSERT_EQUAL(3, (int)sink.log.size());
  v.setNotes(am, 1, 100, 0, 0);  // only G -> A changes
  TEST_ASSERT_EQUAL(5, (int)sink.log.size());
  EQ_STR("60 64 69", sink.sounding());
  v.allOff();
  TEST_ASSERT_EQUAL(0, sink.count());

  v.setNotes(c, 1, 100, 10, 1000);  // strum, 10 ms apart
  EQ_STR("60", sink.sounding());
  v.update(1000 + 10000);
  EQ_STR("60 64", sink.sounding());
  v.setNotes(am, 1, 100, 10, 12000);  // change before the strum finished
  v.update(100000);
  EQ_STR("60 64 69", sink.sounding());
  v.setNotes(c, 2, 100, 0, 100000);  // channel change ends the old notes
  TEST_ASSERT_EQUAL(0, sink.count(1));
  EQ_STR("60 64 67", sink.sounding(2));
  TEST_ASSERT_EQUAL(0, sink.errors);
}

// ---- Clock -----------------------------------------------------------------

void test_clock_internal() {
  Clock c;
  c.setBpm(120);
  c.resetPhase(0);
  int ticks = 0;
  for (usec_t t = 0; t <= 60000000; t += 700) ticks += c.update(t);
  ticks += c.update(60000000);
  TEST_ASSERT_EQUAL(120 * 96, ticks);  // exact over a minute
}

void test_clock_external() {
  Clock c;
  c.setBpm(120);
  c.resetPhase(0);
  int ticks = 0;
  usec_t t = 0;
  usec_t pulse = 60000000 / (100 * 24);  // 100 BPM from outside
  for (int p = 0; p < 240; p++) {
    c.onExternalPulse(t);
    for (int k = 0; k < 50; k++) ticks += c.update(t + pulse * k / 50);
    t += pulse;
  }
  TEST_ASSERT_TRUE(c.external());
  TEST_ASSERT_EQUAL(100, c.bpm());
  TEST_ASSERT_INT_WITHIN(1, 240 * 4, ticks);
  // The clock stops arriving: fall back to the internal tempo.
  ticks += c.update(t + 2000000);
  TEST_ASSERT_FALSE(c.external());
  TEST_ASSERT_TRUE(c.takeExternalLost());
  TEST_ASSERT_EQUAL(120, c.bpm());
}

void test_clock_manual_handoff() {
  Clock c;
  c.resetPhase(0);
  c.onExternalPulse(100000);
  TEST_ASSERT_EQUAL(1, c.update(100000));
  // Three interpolated ticks are still pending when the user switches.
  c.setAllowExternal(false, 100000);
  TEST_ASSERT_FALSE(c.external());
  TEST_ASSERT_FALSE(c.takeExternalLost());
  TEST_ASSERT_EQUAL(0, c.update(100000));
  c.onExternalPulse(101000);  // ignored while Internal is selected
  TEST_ASSERT_EQUAL(0, c.update(105208));
  TEST_ASSERT_EQUAL(1, c.update(105209));
  c.setAllowExternal(true, 106000);
  c.onExternalPulse(106000);
  TEST_ASSERT_EQUAL(1, c.update(106000));
  TEST_ASSERT_EQUAL(3, c.update(106000 + 3 * 5208));
}

// ---- Whole instrument --------------------------------------------------------

struct Rig {
  FakeSink sink;
  Controller ctl;
  usec_t now = 1000;
  Rig() : ctl(sink) {
    Settings s;
    s.inversion = INV_ROOT;
    s.metronome = MET_LED;
    ctl.begin(s, now);
  }
  explicit Rig(const Settings& s) : ctl(sink) { ctl.begin(s, now); }
  void run(double ms) {
    usec_t end = now + (usec_t)(ms * 1000);
    while (now < end) {
      now += 250;
      ctl.update(now);
    }
  }
  void down(uint8_t k) { ctl.keyEvent(k, true, now); }
  void up(uint8_t k) { ctl.keyEvent(k, false, now); }
  void tap(uint8_t k, double ms = 20) { down(k); run(ms); up(k); }
  void turn(int d) { ctl.encoderTurn(d, now); }
  void menuTo(uint8_t item) {
    while (ctl.menuItem() != item) tap(KEY_ENC, 5);
  }
  std::string chord() {
    DisplayModel m;
    ctl.fillDisplay(m);
    return m.chord;
  }
  TransportState state() { return ctl.looper().state(); }
};

static const double BEAT = 500;  // ms at 120 BPM

void test_hold_mode() {
  Rig r;
  r.down(0);
  EQ_STR("60 64 67", r.sink.sounding());
  r.down(5);  // legato switch to Am: only G -> A changes... in root position:
  EQ_STR("69 72 76", r.sink.sounding());
  r.up(5);    // falls back to the key still held
  EQ_STR("60 64 67", r.sink.sounding());
  r.down(KEY_MOD_7);  // modifier re-voices live
  EQ_STR("60 64 67 71", r.sink.sounding());
  EQ_STR("Cmaj7", r.chord());
  r.up(KEY_MOD_7);
  EQ_STR("60 64 67", r.sink.sounding());
  r.up(0);
  TEST_ASSERT_EQUAL(0, r.sink.count());
  EQ_STR("", r.chord());
  TEST_ASSERT_EQUAL(0, r.sink.errors);
}

void test_release_after_key_change() {
  Rig r;
  r.menuTo(MENU_KEY);
  r.down(KEY_CHORD_1);
  EQ_STR("60 64 67", r.sink.sounding());
  r.turn(2);
  EQ_STR("60 64 67", r.sink.sounding());
  r.up(KEY_CHORD_1);
  TEST_ASSERT_EQUAL(0, r.sink.count());
  r.down(KEY_CHORD_1);
  EQ_STR("62 66 69", r.sink.sounding());
  r.up(KEY_CHORD_1);
  TEST_ASSERT_EQUAL(0, r.sink.count());
  TEST_ASSERT_EQUAL(0, r.sink.errors);
}

void test_latch_mode() {
  Rig r;
  r.down(KEY_ENC);
  r.run(600);  // long press toggles to Latch
  r.up(KEY_ENC);
  TEST_ASSERT_EQUAL(MODE_LATCH, r.ctl.settings().playMode);
  TEST_ASSERT_EQUAL(MENU_HOME, r.ctl.menuItem());

  r.tap(0);
  EQ_STR("60 64 67", r.sink.sounding());  // keeps sounding after release
  r.tap(4);
  EQ_STR("67 71 74", r.sink.sounding());  // another key switches
  r.down(KEY_MOD_7);
  EQ_STR("67 71 74", r.sink.sounding());  // modifiers alone change nothing
  r.tap(4);
  EQ_STR("67 71 74 77", r.sink.sounding());  // same key, new modifiers: re-voice
  r.up(KEY_MOD_7);
  EQ_STR("67 71 74 77", r.sink.sounding());
  r.tap(4);
  EQ_STR("67 71 74", r.sink.sounding());  // G7 -> G is still a change
  r.tap(KEY_OCT_UP);
  EQ_STR("79 83 86", r.sink.sounding());  // octave re-voices the latched chord
  r.menuTo(MENU_KEY);
  r.turn(2);
  EQ_STR("79 83 86", r.sink.sounding());  // key change leaves it alone
  r.tap(5);
  EQ_STR("83 86 90", r.sink.sounding());  // next press uses the new key (D: Bm)
  r.tap(5);
  TEST_ASSERT_EQUAL(0, r.sink.count());   // same key, same modifiers: release

  r.tap(2);
  TEST_ASSERT_EQUAL(3, r.sink.count());
  r.down(KEY_ENC);
  r.run(600);  // back to Hold releases everything
  r.up(KEY_ENC);
  TEST_ASSERT_EQUAL(0, r.sink.count());
  TEST_ASSERT_EQUAL(0, r.sink.errors);
}

void test_octave_keys_and_panic() {
  Rig r;
  r.tap(KEY_OCT_UP);
  r.tap(KEY_OCT_UP);
  r.tap(KEY_OCT_UP);  // clamps at +2
  r.down(0);
  EQ_STR("84 88 91", r.sink.sounding());
  r.up(0);
  // Both together, briefly: back to 0.
  r.down(KEY_OCT_DOWN);
  r.down(KEY_OCT_UP);
  r.run(100);
  r.up(KEY_OCT_UP);
  r.up(KEY_OCT_DOWN);
  TEST_ASSERT_EQUAL(0, r.ctl.performer().octave());
  // Both + encoder changes the key and keeps the octave.
  r.tap(KEY_OCT_DOWN);
  r.down(KEY_OCT_DOWN);
  r.down(KEY_OCT_UP);
  r.turn(-1);
  r.up(KEY_OCT_DOWN);
  r.up(KEY_OCT_UP);
  TEST_ASSERT_EQUAL(11, r.ctl.settings().keyRoot);
  TEST_ASSERT_EQUAL(-1, r.ctl.performer().octave());

  // Panic: latch a chord, hold both octave keys for a second.
  r.down(KEY_ENC);
  r.run(600);
  r.up(KEY_ENC);
  r.tap(0);
  TEST_ASSERT_EQUAL(3, r.sink.count());
  r.down(KEY_OCT_DOWN);
  r.down(KEY_OCT_UP);
  r.run(1100);
  TEST_ASSERT_EQUAL(0, r.sink.count());
  int allNotesOff = 0;
  for (const Msg& m : r.sink.log) allNotesOff += m.type == 'c' && m.a == 123;
  TEST_ASSERT_EQUAL(1, allNotesOff);
  r.up(KEY_OCT_DOWN);
  r.up(KEY_OCT_UP);
  TEST_ASSERT_EQUAL(-1, r.ctl.performer().octave());  // panic is not a reset
  TEST_ASSERT_EQUAL(0, r.sink.errors);
}

void test_menu_and_settings() {
  Rig r;
  r.turn(10);  // home: tempo
  TEST_ASSERT_EQUAL(130, r.ctl.settings().bpm);
  TEST_ASSERT_TRUE(r.ctl.takeSettingsDirty());
  TEST_ASSERT_FALSE(r.ctl.takeSettingsDirty());
  r.menuTo(MENU_SCALE);
  r.turn(1);
  TEST_ASSERT_EQUAL(SCALE_NATURAL_MINOR, r.ctl.settings().scale);
  DisplayModel m;
  r.ctl.fillDisplay(m);
  TEST_ASSERT_TRUE(m.menuOpen);
  TEST_ASSERT_EQUAL_STRING("Scale", m.menuLabel);
  TEST_ASSERT_EQUAL_STRING("Nat minor", m.menuValue);
  r.run(5100);  // menu times out to the home screen
  TEST_ASSERT_EQUAL(MENU_HOME, r.ctl.menuItem());
  r.menuTo(MENU_SLOT);
  r.turn(2);
  uint8_t from, to;
  TEST_ASSERT_TRUE(r.ctl.takeSlotChange(from, to));
  TEST_ASSERT_EQUAL(0, from);
  TEST_ASSERT_EQUAL(2, to);
}

// Records I (2 beats), V (2 beats), then two beats of silence... in Hold mode.
static void recordTwoChords(Rig& r) {
  r.tap(KEY_REC);
  TEST_ASSERT_EQUAL(T_ARMED, r.state());
  r.run(777);  // waiting does not matter: recording starts on the first chord
  r.down(0);
  TEST_ASSERT_EQUAL(T_RECORDING, r.state());
  r.run(2 * BEAT - 30);
  r.up(0);
  r.run(30);
  r.down(4);
  r.run(2 * BEAT - 30);
  r.up(4);
  r.run(30);
}

void test_looper_record_and_play() {
  Rig r;
  recordTwoChords(r);         // 4 beats played
  r.run(3.4 * BEAT);          // 7.4 beats in: rounds to 2 bars
  r.tap(KEY_REC, 5);
  TEST_ASSERT_EQUAL(T_PLAYING, r.state());
  TEST_ASSERT_EQUAL(2 * 384, r.ctl.looper().lengthTicks());
  TEST_ASSERT_EQUAL(1, r.sink.starts);
  r.run(0.6 * BEAT - 5 + 10);  // just past the bar line: loop restarts
  EQ_STR("60 64 67", r.sink.sounding());
  r.run(2 * BEAT);
  EQ_STR("67 71 74", r.sink.sounding());
  r.run(2 * BEAT);
  TEST_ASSERT_EQUAL(0, r.sink.count());
  r.run(4 * BEAT);            // second pass
  EQ_STR("60 64 67", r.sink.sounding());

  // Changing key transposes the loop from its next chord.
  r.menuTo(MENU_KEY);
  r.turn(2);
  r.run(2 * BEAT);
  EQ_STR("69 73 76", r.sink.sounding());  // V of D = A

  // Play/Stop silences and sends MIDI stop.
  r.tap(KEY_PLAY, 5);
  TEST_ASSERT_EQUAL(T_STOPPED, r.state());
  TEST_ASSERT_EQUAL(0, r.sink.count());
  TEST_ASSERT_EQUAL(1, r.sink.stops);
  r.tap(KEY_PLAY, 5);         // starts from the top
  EQ_STR("62 66 69", r.sink.sounding());
  TEST_ASSERT_EQUAL(2, r.sink.starts);
  TEST_ASSERT_EQUAL(0, r.sink.errors);
}

void test_looper_rounds_down_and_keeps_time() {
  Rig r;
  recordTwoChords(r);         // 4 beats
  r.run(0.5 * BEAT);          // pressed half a beat late: 1 bar
  r.tap(KEY_REC, 5);
  TEST_ASSERT_EQUAL(384, r.ctl.looper().lengthTicks());
  // Already half a beat into the loop, so chord I is sounding.
  EQ_STR("60 64 67", r.sink.sounding());
  r.run(1.5 * BEAT + 10);     // beat 3: chord V, still on the original grid
  EQ_STR("67 71 74", r.sink.sounding());
}

void test_looper_quantise_on_playback() {
  Rig r;
  r.tap(KEY_REC);
  r.down(0);                  // beat 1
  r.run(BEAT + 60);           // second chord 60 ms late
  r.up(0);
  r.down(4);
  r.run(BEAT - 60 - 80);      // third chord 80 ms early
  r.up(4);
  r.down(5);
  r.run(2 * BEAT + 80);
  usec_t t0 = r.now;          // the bar line
  r.tap(KEY_REC, 5);          // closes exactly on the bar; I restarts
  r.up(5);
  TEST_ASSERT_EQUAL(384, r.ctl.looper().lengthTicks());
  auto at = [&](double ms) { r.run(ms - (double)(r.now - t0) / 1000.0); };

  at(BEAT + 30);              // unquantised: V has not started yet
  EQ_STR("60 64 67", r.sink.sounding());
  at(BEAT + 70);
  EQ_STR("67 71 74", r.sink.sounding());
  r.menuTo(MENU_QUANTISE);
  r.turn(3);                  // 1/4 note
  TEST_ASSERT_EQUAL(Q_4, r.ctl.settings().quantise);
  at(5 * BEAT + 10);          // V now lands on beat 2
  EQ_STR("67 71 74", r.sink.sounding());
  at(6 * BEAT - 20);          // 20 ms before beat 3: still V
  EQ_STR("67 71 74", r.sink.sounding());
  at(6 * BEAT + 20);          // Am on beat 3, not 80 ms early
  EQ_STR("69 72 76", r.sink.sounding());
  r.turn(-3);                 // quantise off again: nothing was burned in
  at(9 * BEAT + 30);
  EQ_STR("60 64 67", r.sink.sounding());
  at(9 * BEAT + 70);
  EQ_STR("67 71 74", r.sink.sounding());
  TEST_ASSERT_EQUAL(0, r.sink.errors);
}

void test_looper_override_undo_clear() {
  Rig r;
  recordTwoChords(r);
  r.run(4 * BEAT);
  r.tap(KEY_REC, 5);          // 2 bars: I, V, silence
  r.run(BEAT);
  EQ_STR("60 64 67", r.sink.sounding());

  // Playing along overrides the loop until its next chord after release.
  r.down(3);
  EQ_STR("65 69 72", r.sink.sounding());
  r.run(1.5 * BEAT);          // the loop's V passes silently
  EQ_STR("65 69 72", r.sink.sounding());
  r.up(3);
  TEST_ASSERT_EQUAL(0, r.sink.count());
  r.run(5.5 * BEAT + 10);     // next pass: loop is back
  EQ_STR("60 64 67", r.sink.sounding());

  // New take replaces the loop.
  r.tap(KEY_REC, 5);
  TEST_ASSERT_EQUAL(T_ARMED, r.state());
  EQ_STR("60 64 67", r.sink.sounding());  // old loop plays until the first chord
  r.run(BEAT - 5 + 20);       // 20 ms after beat 2
  r.down(1);
  TEST_ASSERT_EQUAL(T_RECORDING, r.state());
  EQ_STR("62 65 69", r.sink.sounding());
  r.run(4 * BEAT - 20);
  r.tap(KEY_REC, 5);
  r.up(1);
  TEST_ASSERT_EQUAL(384, r.ctl.looper().lengthTicks());
  EQ_STR("62 65 69", r.sink.sounding());
  TEST_ASSERT_EQUAL(1, r.sink.starts);    // transport never stopped

  // Double press of Rec: undo brings the two-bar loop back.
  r.run(1000);
  r.tap(KEY_REC, 5);
  r.run(100);
  r.tap(KEY_REC, 5);
  TEST_ASSERT_EQUAL(T_PLAYING, r.state());
  TEST_ASSERT_EQUAL(768, r.ctl.looper().lengthTicks());
  // A slow second press only cancels the arm.
  r.tap(KEY_REC, 5);
  r.run(600);
  r.tap(KEY_REC, 5);
  TEST_ASSERT_EQUAL(768, r.ctl.looper().lengthTicks());

  // Rec + Play held for a second clears; undo restores.
  r.down(KEY_REC);
  r.down(KEY_PLAY);
  r.run(1100);
  r.up(KEY_REC);
  r.up(KEY_PLAY);
  TEST_ASSERT_FALSE(r.ctl.looper().hasLoop());
  TEST_ASSERT_EQUAL(T_STOPPED, r.state());
  TEST_ASSERT_EQUAL(0, r.sink.count());
  r.tap(KEY_PLAY, 5);         // nothing to play
  TEST_ASSERT_EQUAL(T_STOPPED, r.state());
  r.tap(KEY_REC, 5);
  r.run(100);
  r.tap(KEY_REC, 5);
  TEST_ASSERT_EQUAL(768, r.ctl.looper().lengthTicks());
  TEST_ASSERT_EQUAL(0, r.sink.errors);
}

void test_looper_latch_chord_across_boundary() {
  Settings s;
  s.inversion = INV_ROOT;
  s.playMode = MODE_LATCH;
  Rig r(s);
  r.tap(KEY_REC);
  r.tap(0);                   // latched I, never released
  r.run(2 * BEAT);
  r.tap(4);                   // V held to the end and over the loop boundary
  r.run(2 * BEAT - 60);
  r.tap(KEY_REC, 5);
  EQ_STR("67 71 74", r.sink.sounding());
  r.run(40);                  // wraps: I again, legato
  EQ_STR("60 64 67", r.sink.sounding());
  r.run(2 * BEAT);
  EQ_STR("67 71 74", r.sink.sounding());
  r.tap(KEY_PLAY, 5);
  TEST_ASSERT_EQUAL(0, r.sink.count());
  TEST_ASSERT_EQUAL(0, r.sink.errors);
}

void test_count_in_and_click() {
  Settings s;
  s.inversion = INV_ROOT;
  s.countIn = 1;
  s.metronome = MET_LED_CLICK;
  Rig r(s);
  r.tap(KEY_REC, 5);
  TEST_ASSERT_EQUAL(T_COUNT_IN, r.state());
  r.run(4 * BEAT - 100);
  TEST_ASSERT_EQUAL(T_COUNT_IN, r.state());
  r.down(0);                  // pressed 95 ms early: recorded on beat one
  r.run(110);
  TEST_ASSERT_EQUAL(T_RECORDING, r.state());
  r.run(4 * BEAT);
  r.up(0);
  r.tap(KEY_REC, 5);
  TEST_ASSERT_EQUAL(384, r.ctl.looper().lengthTicks());
  TEST_ASSERT_EQUAL(0, r.ctl.loop().events[0].tick);
  int clicks = 0;
  for (const Msg& m : r.sink.log) clicks += m.type == 'n' && m.ch == 10;
  TEST_ASSERT_TRUE(clicks >= 8);
  r.tap(KEY_PLAY, 5);
  TEST_ASSERT_EQUAL(0, r.sink.count(10));
  TEST_ASSERT_EQUAL(0, r.sink.errors);
}

void test_midi_clock_out() {
  Rig r;
  r.sink.clocks = 0;
  r.run(10000);               // 10 s at 120 BPM = 20 beats = 480 clocks
  TEST_ASSERT_INT_WITHIN(1, 480, r.sink.clocks);
}

void test_external_clock_and_transport() {
  Rig r;
  recordTwoChords(r);
  r.run(4 * BEAT);
  r.tap(KEY_REC, 5);
  r.tap(KEY_PLAY, 5);
  TEST_ASSERT_EQUAL(T_STOPPED, r.state());
  int starts = r.sink.starts, stops = r.sink.stops;

  // An external sequencer at 90 BPM takes over.
  usec_t pulse = 60000000 / (90 * 24);
  auto pulses = [&](int n) {
    for (int i = 0; i < n; i++) {
      r.ctl.midiRealtimeIn(0xF8, r.now);
      r.run(pulse / 1000.0);
    }
  };
  pulses(48);
  DisplayModel m;
  r.ctl.fillDisplay(m);
  TEST_ASSERT_TRUE(m.externalClock);
  TEST_ASSERT_INT_WITHIN(1, 90, m.bpm);
  r.sink.clocks = 0;
  r.ctl.midiRealtimeIn(0xFA, r.now);
  TEST_ASSERT_EQUAL(T_PLAYING, r.state());
  EQ_STR("60 64 67", r.sink.sounding());
  pulses(48 + 2);             // two beats of their clock later: chord V
  EQ_STR("67 71 74", r.sink.sounding());
  r.ctl.midiRealtimeIn(0xFC, r.now);
  TEST_ASSERT_EQUAL(T_STOPPED, r.state());
  TEST_ASSERT_EQUAL(0, r.sink.count());
  // While following, the device does not send its own clock or transport.
  TEST_ASSERT_EQUAL(0, r.sink.clocks);
  TEST_ASSERT_EQUAL(starts, r.sink.starts);
  TEST_ASSERT_EQUAL(stops, r.sink.stops);

  // Clock disappears mid-loop: notes end, internal clock resumes.
  pulses(4);
  r.ctl.midiRealtimeIn(0xFA, r.now);
  TEST_ASSERT_EQUAL(3, r.sink.count());
  r.run(1500);
  TEST_ASSERT_EQUAL(T_STOPPED, r.state());
  TEST_ASSERT_EQUAL(0, r.sink.count());
  r.ctl.fillDisplay(m);
  TEST_ASSERT_FALSE(m.externalClock);
  TEST_ASSERT_EQUAL(0, r.sink.errors);
}

// Random key mashing for a long time must never produce a doubled note-on,
// an off for a silent note, more notes than one chord, or a stuck note.
void test_fuzz_no_stuck_notes() {
  for (int seed = 1; seed <= 30; seed++) {
    srand(seed);
    Settings s;
    s.playMode = seed % 2;
    s.strumMs = (seed % 3) * 10;
    s.bass = seed % 2;
    s.countIn = (seed % 5) == 0;
    s.metronome = MET_LED_CLICK;
    s.quantise = seed % Q_COUNT;
    Rig r(s);
    bool held[KEY_COUNT] = {};
    for (int i = 0; i < 3000; i++) {
      int action = rand() % 100;
      if (action < 80) {
        uint8_t k = (uint8_t)(rand() % KEY_COUNT);
        if (k == KEY_REC && rand() % 3) k = 0;  // keep some loops alive
        held[k] = !held[k];
        r.ctl.keyEvent(k, held[k], r.now);
      } else if (action < 90) {
        r.turn(rand() % 5 - 2);
      } else if (action < 93) {
        static const uint8_t rt[] = {0xF8, 0xFA, 0xFC};
        r.ctl.midiRealtimeIn(rt[rand() % 3], r.now);
      }
      r.run(rand() % 400);
      TEST_ASSERT_EQUAL(0, r.sink.errors);
      int total = 0;
      for (int ch = 1; ch <= 16; ch++) if (ch != 10) total += r.sink.count((uint8_t)ch);
      TEST_ASSERT_TRUE(total <= MAX_NOTES);
    }
    // Let go of everything, switch to Hold, stop the transport.
    for (uint8_t k = 0; k < KEY_COUNT; k++) if (held[k]) r.ctl.keyEvent(k, false, r.now);
    r.run(6000);
    if (r.ctl.settings().playMode == MODE_LATCH) {
      r.down(KEY_ENC);
      r.run(600);
      r.up(KEY_ENC);
    }
    if (r.state() != T_STOPPED) r.tap(KEY_PLAY, 5);
    if (r.state() != T_STOPPED) r.tap(KEY_PLAY, 5);
    r.run(100);
    TEST_ASSERT_EQUAL(T_STOPPED, r.state());
    for (int ch = 1; ch <= 16; ch++) TEST_ASSERT_EQUAL(0, r.sink.count((uint8_t)ch));
    TEST_ASSERT_TRUE(r.ctl.idle());
  }
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_major_scale_triads);
  RUN_TEST(test_minor_and_modes);
  RUN_TEST(test_note_spelling);
  RUN_TEST(test_modifiers_on_V);
  RUN_TEST(test_flip);
  RUN_TEST(test_inversions_octave_bass);
  RUN_TEST(test_auto_voice_leading);
  RUN_TEST(test_voice_legato_and_strum);
  RUN_TEST(test_clock_internal);
  RUN_TEST(test_clock_external);
  RUN_TEST(test_clock_manual_handoff);
  RUN_TEST(test_hold_mode);
  RUN_TEST(test_release_after_key_change);
  RUN_TEST(test_latch_mode);
  RUN_TEST(test_octave_keys_and_panic);
  RUN_TEST(test_menu_and_settings);
  RUN_TEST(test_looper_record_and_play);
  RUN_TEST(test_looper_rounds_down_and_keeps_time);
  RUN_TEST(test_looper_quantise_on_playback);
  RUN_TEST(test_looper_override_undo_clear);
  RUN_TEST(test_looper_latch_chord_across_boundary);
  RUN_TEST(test_count_in_and_click);
  RUN_TEST(test_midi_clock_out);
  RUN_TEST(test_external_clock_and_transport);
  RUN_TEST(test_fuzz_no_stuck_notes);
  return UNITY_END();
}
