# Chord controller firmware

Updated 2026-12-11. Firmware for the chord controller described in [the design proposal](../design/design-proposal.md) (v0.8), for the Seeed XIAO nRF52840 Plus with the pins in [`../pin-map-and-schematic.md`](../pin-map-and-schematic.md) (v0.2: keys on an MCP23017 I/O expander, no diode matrix). It is a PlatformIO project using the Arduino framework.

## Status

It compiles, flashes and runs on the first built controller. The musical logic (scales, chords, voicing, Hold and Latch, the looper, the tempo clock, the menu) also passes 25 unit tests on a computer, including a random key-mashing test that checks for stuck notes. How the first build and the encoder debugging went is in [flash-notes.md](flash-notes.md).

## Layout

| Path | What it is |
| --- | --- |
| `include/config.h` | **Every pin and hardware constant.** The only file to edit if the pin map changes |
| `lib/chordcore/src/` | The instrument, with no hardware dependencies |
| `lib/chordcore/src/chord.*` | Scales, chord building, inversions, auto voice leading, chord names |
| `lib/chordcore/src/performer.*` | Chord, modifier and octave keys; Hold and Latch; panic |
| `lib/chordcore/src/voice.*` | Sends only the note-ons and note-offs that change; strum |
| `lib/chordcore/src/looper.*` | Recording, playback, quantise, undo, clear |
| `lib/chordcore/src/clock.*` | 96 PPQN clock, internal or following MIDI clock |
| `lib/chordcore/src/controller.*` | Ties the above together; menu; what the screen shows |
| `src/` | Hardware layer: `keys`, `encoder`, `midi_io`, `display`, `storage`, `power`, `main` |
| `test/test_core/test_main.cpp` | Unit tests |

## Commands

```
pio test -e native          # unit tests on your computer (needs a C++ compiler)
pio run -e xiao             # build for the board
pio run -e xiao -t upload   # flash over USB (double-tap reset if the port is not found)
pio run -e xiao-encdebug -t upload   # diagnostic build that logs the encoder pins; the knob is jumpy in it
```

## What is and is not verified

| Part | State |
| --- | --- |
| Chord engine, Hold/Latch, looper, clock, menu | Unit tested on a computer (25 tests, also run with address and undefined-behaviour sanitizers) |
| Build and flash with PlatformIO | Done on an Apple Silicon Mac, 2026-12-15 |
| USB MIDI device, display, keys, encoder turn and push | Working on the first controller. The encoder needed two repair wires; see [build-notes.md](../build-notes.md) |
| Running from the battery | Did not work when last measured (2026-12-19), because of a connection on the board, not the firmware |
| MIDI over the 3.5 mm jacks, Bluetooth MIDI, saved loops, battery percentage, sleep and wake | No test results were written down |

### How the keys are read

- The expander is set up with internal pull-ups and interrupt-on-change on its 14 key pins, with INTA covering both ports. The firmware reads the two ports over I2C only when INTA (D0) is low, so the bus is quiet while no key moves.
- As a safety net it also reads the ports every 50 ms. Keys therefore still work, with a little lag, if the interrupt line is broken.
- Play (D1) and the encoder push (D2) are read directly every pass. All 16 keys get the same 5 ms debounce.
- If the expander stops answering, all its keys count as released and the firmware retries once a second.
- Which expander pin is which key is the table `EXPANDER_KEY_BIT` in `config.h`.

### Known risks on hardware

- **Shared I2C bus**: a key read waits if the screen is in the middle of sending one of its four parts (roughly 3 ms each, an estimate). Worst case a key press is seen a few milliseconds late while the screen redraws.

- **Timing**: the clock is polled from the main loop (about 1 kHz), not run from a hardware timer as the proposal suggested. A screen redraw is split into four parts of roughly 3 ms each, so MIDI clock jitter should stay within a few milliseconds. That is an estimate. If it is audible when syncing a drum machine, the fix is to move the display to a low-priority task or the clock to a timer.
- **Deep sleep** (`ENABLE_DEEP_SLEEP` in `config.h`): after 10 idle minutes the chip powers down and any key reboots it (the expander interrupt, Play and the encoder push are the three wake pins). It never sleeps while USB or Bluetooth is connected, so it cannot get in the way during development. Set it to 0 if it misbehaves.
- **Battery pin**: P0.14 is held low and never driven high, which is the known safe way to use the XIAO's battery divider.
- **Flash writes** block for tens of milliseconds, so they wait until the transport is stopped and nothing sounds. A take that was never stopped is lost if the power switch is turned off while it plays.

## Behaviour: choices made where the proposal left room

Each of these is easy to change.

**Chords**

- Nine scales: the eight in the proposal plus Locrian, so all the church modes are there.
- Chords sit around middle C. Keys C to F# start at C4 to F#4; keys G to B start at G3 to B3, so every key lands in a similar range.
- `sus` is always a perfect 4th and sus2 a major 2nd, not the scale's own 4th. On IV in a major key the scale's 4th would be a tritone above the root.
- `flip` with `7`: major to minor makes the 7th minor (Cmaj7 becomes Cm7, Fmaj7 becomes Fm7). Minor to major keeps the 7th (Dm7 becomes D7, a secondary dominant). Diminished becomes minor (Bm7b5 becomes Bm7).
- `add9` adds the scale's own 9th, so on iii in a major key it is a flat 9.
- Auto voice leading picks the inversion, at the normal octave or one below, that moves least from the previous chord. The first chord is in root position. It cannot drift up or down over time.
- A triad set to 3rd inversion plays 2nd inversion.

**Keys**

- Hold mode with two chord keys down: releasing the newer one goes back to the older one.
- Pressing both octave keys undoes the shift the first of the two made. Releasing them within a second resets the octave to 0. Holding for a second is panic (all notes off, plus MIDI CC 123). Turning the encoder while both are held changes the key and leaves the octave alone.
- Encoder press steps through the menu; after 5 s untouched it returns to the home screen, where turning sets the tempo. Strum changes in 5 ms steps.
- Changing MIDI channel stops the sounding chord first, so no note is left on the old channel.

**Looper**

- From stopped, with the internal clock, your first chord defines beat one: the beat LED and MIDI clock restart at that instant. When a loop is already playing or the clock is external, the take starts on the nearest beat instead, so it stays in time with what is running.
- Closing a take does not jump to the top. The loop length is rounded to the nearest bar and playback carries on from the current position: pressed early, the rest of the bar plays out; pressed late, the loop has already wrapped. This keeps it in time with the beat LED and with gear following the MIDI clock. (The proposal said "starts immediately from the top"; this is the same thing when you press on the bar line.)
- Whatever you are holding when you close the take is handed to the loop, so it does not keep overriding playback.
- Quantise moves both the start and the end of each chord to the grid, so chords played back to back stay back to back. A chord lasts at least one grid step.
- A chord still sounding at the end of the loop holds over the loop boundary until the next chord.
- Rec pressed a second time before any chord was played cancels. Two presses within 0.4 s are the undo gesture. Undo twice is redo.
- Play pressed during a take throws the take away and keeps the old loop.
- Rec + Play for a second clears the loop; undo brings it back.
- With count-in on, a chord pressed slightly before the bar line is recorded on beat one.
- Changing loop slot stops playback, saves the current loop and loads the other one. Undo does not carry across slots.
- Loops are at most 512 events and 128 bars of 4/4; a take that reaches the limit closes itself.
- The MIDI click is note 37 on channel 10, while armed, counting in, recording or playing.

**Sync**

- MIDI clock goes out all the time on the internal clock. Start is sent when recording or playback starts, stop when it stops.
- Clock source Auto (the default): the device follows MIDI clock arriving on TRS, USB or Bluetooth as soon as it appears, and returns to its own tempo one second after it disappears (stopping the loop and silencing notes). While following, it does not send its own clock, start or stop, and the encoder does not change tempo.
- Switching from Auto (while following) to Internal starts from a fresh internal clock phase. Switching back to Auto does not replay buffered ticks from the old source.
- External start plays the loop from the top; continue is treated as start; stop stops.
- Pressing Play while following an external clock starts the loop at once, not on the external bar line.

## Not implemented

- Type A/B switch, velocity sensitivity and pentatonic scales (open decisions in the proposal, none needs firmware yet).
- Punch-in recording (mentioned as a later option).
- Forwarding of incoming MIDI to the outputs.
