// Chord engine: scales, chord building, voicing and chord names.
#pragma once
#include "types.h"

namespace cc {

// Semitones above the key root for a scale step. Steps past 6 continue into
// the next octave (step 7 = root + 12).
int scaleSemitone(uint8_t scale, int step);
const char* scaleName(uint8_t scale);       // long, for the menu
const char* scaleShortName(uint8_t scale);  // up to 5 chars, for the home screen
const char* keyName(uint8_t keyRoot);

// Intervals of a chord in semitones above its root. 0 means "not present".
struct ChordQuality {
  int8_t third;    // 3 or 4, 0 when suspended
  int8_t sus;      // 0, 2 (sus2) or 5 (sus4)
  int8_t fifth;    // 6, 7 or 8
  int8_t seventh;  // 0, 9, 10 or 11
  int8_t ninth;    // 0, 13, 14 or 15
};
ChordQuality chordQuality(uint8_t scale, uint8_t degree, uint8_t mods);

// MIDI note of the chord root at octave 0, in root position.
int chordRootNote(const Settings& s, uint8_t degree);

// Builds the notes to play. `prev` is the previous chord's voicing at
// octave 0 without the bass note (may be null); it is what auto voice
// leading moves from. `voicedOut` (may be null) receives this chord's
// voicing in the same form, to pass as `prev` next time.
NoteSet voiceChord(const Settings& s, const ChordSpec& c, const NoteSet* prev,
                   NoteSet* voicedOut);

// Writes a name such as "Am7/C" into buf. `voiced` (may be null) is the
// voicing from voiceChord, used for the slash note.
void chordName(const Settings& s, const ChordSpec& c, const NoteSet* voiced,
               char* buf, size_t size);

}  // namespace cc
