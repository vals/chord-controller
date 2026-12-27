#include "chord.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

namespace cc {

static const uint8_t kScales[SCALE_COUNT][7] = {
    {0, 2, 4, 5, 7, 9, 11},  // major
    {0, 2, 3, 5, 7, 8, 10},  // natural minor
    {0, 2, 3, 5, 7, 8, 11},  // harmonic minor
    {0, 2, 3, 5, 7, 9, 11},  // melodic minor (ascending)
    {0, 2, 3, 5, 7, 9, 10},  // dorian
    {0, 1, 3, 5, 7, 8, 10},  // phrygian
    {0, 2, 4, 6, 7, 9, 11},  // lydian
    {0, 2, 4, 5, 7, 9, 10},  // mixolydian
    {0, 1, 3, 5, 6, 8, 10},  // locrian
};
static const char* const kScaleNames[SCALE_COUNT] = {
    "Major", "Nat minor", "Harm minor", "Mel minor", "Dorian",
    "Phrygian", "Lydian", "Mixolydian", "Locrian"};
static const char* const kScaleShort[SCALE_COUNT] = {
    "Maj", "Min", "HMin", "MMin", "Dor", "Phr", "Lyd", "Mix", "Loc"};
static const char* const kKeyNames[12] = {"C", "Db", "D", "Eb", "E", "F",
                                          "F#", "G", "Ab", "A", "Bb", "B"};
static const uint8_t kKeyLetter[12] = {0, 1, 1, 2, 2, 3, 3, 4, 5, 5, 6, 6};
static const uint8_t kNatural[7] = {0, 2, 4, 5, 7, 9, 11};

int scaleSemitone(uint8_t scale, int step) {
  if (scale >= SCALE_COUNT) scale = SCALE_MAJOR;
  return kScales[scale][step % 7] + 12 * (step / 7);
}
const char* scaleName(uint8_t scale) {
  return kScaleNames[scale < SCALE_COUNT ? scale : 0];
}
const char* scaleShortName(uint8_t scale) {
  return kScaleShort[scale < SCALE_COUNT ? scale : 0];
}
const char* keyName(uint8_t keyRoot) { return kKeyNames[keyRoot % 12]; }

ChordQuality chordQuality(uint8_t scale, uint8_t degree, uint8_t mods) {
  int d = degree % 7;
  int r = scaleSemitone(scale, d);
  ChordQuality q;
  q.third = (int8_t)(scaleSemitone(scale, d + 2) - r);
  q.fifth = (int8_t)(scaleSemitone(scale, d + 4) - r);
  q.seventh = (mods & MOD_7) ? (int8_t)(scaleSemitone(scale, d + 6) - r) : 0;
  q.sus = 0;
  q.ninth = 0;

  if (mods & MOD_FLIP) {
    if (q.third == 4) {
      // Major (or augmented) becomes minor. The 7th becomes a minor 7th, so
      // Cmaj7 flips to Cm7 and Fmaj7 to Fm7 (the borrowed iv7).
      q.third = 3;
      q.fifth = 7;
      if (q.seventh) q.seventh = 10;
    } else if (q.fifth == 6) {
      // Diminished becomes minor.
      q.fifth = 7;
      if (q.seventh) q.seventh = 10;
    } else {
      // Minor becomes major. The 7th stays, so Dm7 flips to D7.
      q.third = 4;
    }
  }
  if (mods & MOD_SUS) {
    // sus alone is sus4 (perfect 4th); sus + add9 is sus2 (major 2nd).
    q.sus = (mods & MOD_ADD9) ? 2 : 5;
    q.third = 0;
  } else if (mods & MOD_ADD9) {
    q.ninth = (int8_t)(scaleSemitone(scale, d + 8) - r);
  }
  return q;
}

int chordRootNote(const Settings& s, uint8_t degree) {
  int key = s.keyRoot % 12;
  int tonic = 60 + key;        // C4..F#4 for C..F#
  if (key > 6) tonic -= 12;    // G3..B3 for G..B, to stay around middle C
  return tonic + scaleSemitone(s.scale, degree % 7);
}

static void sortNotes(int* a, int n) {
  for (int i = 1; i < n; i++) {
    int v = a[i], j = i - 1;
    while (j >= 0 && a[j] > v) { a[j + 1] = a[j]; j--; }
    a[j + 1] = v;
  }
}

static int movement(const int* a, int na, const NoteSet& prev) {
  int cost = 0;
  for (int i = 0; i < na; i++) {
    int best = 1000;
    for (int j = 0; j < prev.n; j++) {
      int dist = abs(a[i] - (int)prev.notes[j]);
      if (dist < best) best = dist;
    }
    cost += best;
  }
  for (int j = 0; j < prev.n; j++) {
    int best = 1000;
    for (int i = 0; i < na; i++) {
      int dist = abs(a[i] - (int)prev.notes[j]);
      if (dist < best) best = dist;
    }
    cost += best;
  }
  return cost;
}

static void invert(const int* base, int n, int k, int shift, int* out) {
  for (int i = 0; i < n; i++) out[i] = base[i] + (i < k ? 12 : 0) + shift;
  sortNotes(out, n);
}

NoteSet voiceChord(const Settings& s, const ChordSpec& c, const NoteSet* prev,
                   NoteSet* voicedOut) {
  ChordQuality q = chordQuality(s.scale, c.degree, c.mods);
  int root = chordRootNote(s, c.degree);
  int base[5];
  int n = 0;
  base[n++] = root;
  base[n++] = root + (q.sus ? q.sus : q.third);
  base[n++] = root + q.fifth;
  if (q.seventh) base[n++] = root + q.seventh;
  if (q.ninth) base[n++] = root + q.ninth;

  int voiced[5];
  if (s.inversion == INV_AUTO) {
    invert(base, n, 0, 0, voiced);
    if (prev && prev->n > 0) {
      int best = movement(voiced, n, *prev);
      int cand[5];
      for (int shift = 0; shift >= -12; shift -= 12) {
        for (int k = 0; k < n; k++) {
          invert(base, n, k, shift, cand);
          int cost = movement(cand, n, *prev);
          if (cost < best) {
            best = cost;
            memcpy(voiced, cand, sizeof(voiced));
          }
        }
      }
    }
  } else {
    int k = s.inversion;
    if (k > n - 1) k = n - 1;
    invert(base, n, k, 0, voiced);
  }

  if (voicedOut) {
    voicedOut->n = (uint8_t)n;
    for (int i = 0; i < n; i++) voicedOut->notes[i] = (uint8_t)voiced[i];
  }

  int all[MAX_NOTES];
  int m = 0;
  int shift = 12 * c.octave;
  if (s.bass) all[m++] = root - 12 + shift;
  for (int i = 0; i < n; i++) all[m++] = voiced[i] + shift;
  sortNotes(all, m);

  NoteSet out;
  out.n = 0;
  for (int i = 0; i < m; i++) {
    if (all[i] < 0 || all[i] > 127) continue;
    if (out.n && out.notes[out.n - 1] == all[i]) continue;
    out.notes[out.n++] = (uint8_t)all[i];
  }
  return out;
}

static void rootName(const Settings& s, uint8_t degree, char* buf, size_t size) {
  int key = s.keyRoot % 12;
  int d = degree % 7;
  int pc = (key + kScales[s.scale < SCALE_COUNT ? s.scale : 0][d]) % 12;
  int letter = (kKeyLetter[key] + d) % 7;
  int acc = ((pc - kNatural[letter] + 18) % 12) - 6;
  if (acc < -1 || acc > 1) {
    snprintf(buf, size, "%s", kKeyNames[pc]);  // avoid double accidentals
    return;
  }
  snprintf(buf, size, "%c%s", "CDEFGAB"[letter],
           acc == 1 ? "#" : acc == -1 ? "b" : "");
}

void chordName(const Settings& s, const ChordSpec& c, const NoteSet* voiced,
               char* buf, size_t size) {
  ChordQuality q = chordQuality(s.scale, c.degree, c.mods);
  char root[4];
  rootName(s, c.degree, root, sizeof(root));

  const char* fifthAlt = "";
  char body[20];
  const char* ninthAlt = q.ninth == 13 ? "b9" : q.ninth == 15 ? "#9" : "";

  if (q.seventh) {
    const char* num = q.ninth == 14 ? "9" : "7";
    if (q.sus) {
      snprintf(body, sizeof(body), "%s%ssus%c", q.seventh == 11 ? "maj" : "",
               num, q.sus == 2 ? '2' : '4');
    } else if (q.third == 3 && q.fifth == 6 && q.seventh == 9) {
      snprintf(body, sizeof(body), "dim7%s", q.ninth == 14 ? "add9" : ninthAlt);
    } else {
      const char* prefix;
      if (q.third == 4) {
        prefix = q.seventh == 11 ? "maj" : "";
        fifthAlt = q.fifth == 8 ? "#5" : q.fifth == 6 ? "b5" : "";
      } else {
        prefix = q.seventh == 11 ? "mM" : "m";
        fifthAlt = q.fifth == 6 ? "b5" : "";
      }
      snprintf(body, sizeof(body), "%s%s%s%s", prefix, num, fifthAlt, ninthAlt);
    }
  } else {
    const char* tri;
    if (q.sus) tri = q.sus == 2 ? "sus2" : "sus4";
    else if (q.third == 4) tri = q.fifth == 8 ? "aug" : q.fifth == 6 ? "(b5)" : "";
    else tri = q.fifth == 6 ? "dim" : "m";
    const char* add = q.ninth == 14 ? "add9" : q.ninth == 13 ? "addb9"
                    : q.ninth == 15 ? "add#9" : "";
    snprintf(body, sizeof(body), "%s%s", tri, add);
  }

  int rootPc = chordRootNote(s, c.degree) % 12;
  if (voiced && voiced->n && (voiced->notes[0] % 12) != rootPc) {
    snprintf(buf, size, "%s%s/%s", root, body, kKeyNames[voiced->notes[0] % 12]);
  } else {
    snprintf(buf, size, "%s%s", root, body);
  }
}

}  // namespace cc
