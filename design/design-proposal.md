# Chord controller: design proposal v0.8

> Kept for the reasoning behind the design. The built controller differs in places; the [main README](../README.md) links to the current files.

As of 2026-12-06. The microcontroller is settled: Seeed XIAO nRF52840 Plus (an ESP32-S3 version was considered in v0.2 and dropped). Latch play mode is in (section 2). v0.5 makes the real-time chord looper part of the design (section 6), which adds Rec and Play keys for 15 keys in total. v0.6 settles the looper choices (tempo-first, replace with one undo) and adds a MIDI in jack for external clock. v0.8 moves the build from hand wiring to a custom PCB with hot-swap switch sockets (section 3 and 5). First pass for us to react to. Choices marked **(your call)** are open; everything else is a recommendation you can override.

## 1. Summary

A pocket-sized, battery-powered chord box. Seven keys play the seven diatonic chords of the chosen key and scale. Four modifier keys change the chord type while held. One push encoder and a small screen set the key, scale, inversion and other settings. MIDI goes out on a 3.5 mm TRS Type A jack. USB MIDI and Bluetooth MIDI come free from the same board.

| Choice | Recommendation | Why |
| --- | --- | --- |
| Chord keys | 7, one per scale degree (I to vii) (decided) | One key per diatonic chord, no shift layer needed |
| Modifier keys | 4, held with a chord key | Common variations (7th, sus, add9, flip quality) without menus |
| Other controls | Push encoder, 2 octave keys, 0.91" OLED | Key and scale change rarely, so they live in a menu. Octave changes live, so it gets keys |
| Looper | Real-time loop recorder with Rec and Play/Stop keys (decided: real-time, not step) | Record a progression as played and loop it; see section 6 |
| Switches | Choc v1 low-profile, silent linear (Ambients Twilight, 35 gf) | Thin housing, standard 18 x 17 mm spacing, quiet enough to play next to a microphone |
| Build | One custom PCB with Kailh Choc hot-swap sockets (decided) | Switches pull out and push in without soldering; no hand wiring |
| Microcontroller | Seeed XIAO nRF52840 Plus (decided) | Built-in LiPo charger, USB-C, Bluetooth, about 20 GPIO, 21 x 17.8 mm, very low power |
| Battery | 1S LiPo, 500 to 1000 mAh | Tens of hours of play; charges over USB-C |
| MIDI out | 3.5 mm TRS Type A, 3.3 V drive per MIDI spec CA-033 | Type A is the MIDI Association standard |
| MIDI in | Second 3.5 mm TRS Type A jack with an optocoupler (decided: in) | Lets the looper follow an external clock; about 5 parts and one pin |
| Firmware | Arduino C++ (Seeed/Adafruit nRF52 core) | Mature libraries for serial, USB and BLE MIDI and the OLED |

## 2. Interaction design

### Panel layout (about 140 x 70 mm top face)

```
 +--------------------------------------------------------------+
 |  [ OLED  "C  Major   Am7/C" ]      [Rec] [Play]   ( ENC )    |
 |                                                              |
 |  [Oct-] [Oct+]            [ 7 ] [sus] [add9] [flip]          |
 |                                                              |
 |  [ I ] [ ii ] [ iii ] [ IV ] [ V ] [ vi ] [ vii ]            |
 +--------------------------------------------------------------+
   rear: USB-C, 3.5 mm MIDI out, 3.5 mm MIDI in, power switch
```

Left hand rests on the modifiers and octave keys, right hand plays the chord row (or the reverse; layout is mirror-able).

### Chord mapping

Key *n* plays the triad built on scale degree *n* by stacking scale thirds: degrees n, n+2, n+4 of the current scale. So the chord quality always comes out right for the scale.

| Key | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C major | C | Dm | Em | F | G | Am | Bdim |
| C major + 7 | Cmaj7 | Dm7 | Em7 | Fmaj7 | G7 | Am7 | Bm7b5 |
| A minor | Am | Bdim | C | Dm | Em | F | G |

### Selecting key and scale

The encoder is a menu. Press to step through parameters, turn to change the value, shown on the OLED. Settings persist in flash.

1. **Key**: C to B (12 roots).
2. **Scale**: Major, Natural minor, Harmonic minor, Melodic minor, Dorian, Phrygian, Lydian, Mixolydian. All seven-note scales so the 7 keys always map cleanly. **(your call: add pentatonic/blues?** They have 5 or 6 notes and need a different mapping.)
3. **Play mode**: Hold or Latch (see "Play modes" below).
4. **Inversion / voicing**: Root, 1st, 2nd, 3rd, or **Auto** (see below).
5. **Bass note**: off / root one octave down.
6. **Strum**: 0 to 50 ms between notes.
7. **Velocity**: fixed value, 1 to 127.
8. **MIDI channel**: 1 to 16.

Shortcut: hold Oct- and Oct+ together and turn the encoder to change the key directly, without going into the menu.

### Octave

Oct- and Oct+ shift the whole chord by one octave, range -2 to +2. Both pressed together briefly resets to 0. The OLED shows the current offset.

### Inversions

Inversion is a setting (root, 1st, 2nd, 3rd). The most musical option is **Auto voice leading**: for each new chord, the firmware picks the inversion whose notes move the least from the previous chord. Progressions then sound smooth with no effort. I recommend Auto as the default.

### Variations (modifier keys, held with a chord key, combinable)

| Modifier | Effect | Example on degree V in C |
| --- | --- | --- |
| 7 | Add the diatonic 7th | G becomes G7 |
| sus | Replace the 3rd with the 4th (sus4) | Gsus4 |
| add9 | Add the diatonic 9th | Gadd9; with 7 it becomes G9 |
| flip | Swap major and minor (dim becomes minor) | G becomes Gm; lets you play borrowed chords such as iv in a major key |
| 7 + sus | 7sus4 | G7sus4 |
| sus + add9 | sus2 (drop the 4th) | Gsus2 |

Pressing or releasing a modifier while a chord is held re-voices it live, which is good for rhythmic variation.

### Play modes

There are two play modes. A long press on the encoder (about half a second) toggles between them from anywhere, and the OLED shows HOLD or LATCH. The mode is also in the menu and is remembered across power cycles.

**Hold (press to play)**

- A chord sounds while its key is held and stops on release.
- Pressing a new chord key while one is held switches chords legato: only notes that change get note-off/note-on.
- Pressing or releasing a modifier while a chord is held re-voices it live.

**Latch**

- Pressing a chord key starts the chord, and it keeps sounding after you let go.
- Pressing a different chord key switches to that chord and keeps holding. The change is legato, as in Hold mode.
- Pressing the same chord key again releases it (silence).
- Modifiers are read at the moment you press the chord key, so you can let go of everything afterwards. Pressing the same key with a different modifier combination re-voices the chord and keeps holding; only the same key with the same modifiers releases.
- Octave keys re-voice the latched chord at the new octave.
- Changing key or scale does not touch the sounding chord; the next press uses the new setting.
- Switching back to Hold mode, or pressing both octave keys for one second, releases everything (a panic button, in case a synth gets a stuck note).

**Both modes**

- Keys are not velocity sensitive, so velocity is fixed. **(your call:** Hall-effect analog switches could add velocity and aftertouch later, at extra cost and complexity.)

## 3. Electronics

### Microcontroller: Seeed XIAO nRF52840 Plus (decided)

- Built-in LiPo charger and battery pads, USB-C, Bluetooth LE.
- The Plus version adds GPIO via extra castellated pads ([cnx-software](https://www.cnx-software.com/2025/01/13/seeed-studio-xiao-plus-series-adds-more-gpio-castellated-holes/), [Zephyr board doc](https://docs.zephyrproject.org/latest/boards/seeed/xiao_nrf52840_plus/doc/index.html), [Seeed wiki](https://wiki.seeedstudio.com/XIAO_BLE/)).
- Pin budget: 14 of the keys are read through an MCP23017 I/O expander chip on the same I2C bus as the OLED, with no diodes. Play and the encoder push go straight to the XIAO. This uses only the XIAO's 11 edge pins (one spare), because the extra pins of the Plus are underside pads that cannot be hand-soldered. Details are in [`pin-map-and-schematic.md`](../pin-map-and-schematic.md).
- Charge current on the XIAO is low (50 or 100 mA selectable), so a 1000 mAh cell takes about 10 hours to charge. A 500 mAh cell halves that. **(your call:** runtime versus charge time.)
- Considered and dropped: the XIAO ESP32-S3 Plus also works, but draws roughly 30 to 50 mA active against 5 to 15 mA here, cutting battery life to about a third.

### Switches and controls

- 15 x Choc v1 low-profile switches (7 chord + 4 modifiers + 2 octave + Rec + Play). Recommended: **Ambients Twilight**, a silent linear at 35 gf. Any Choc v1 switch fits the same plate cutout and keycaps, so this can be changed later, even per key.

| Choc v1 option | Type | Force | Sound |
| --- | --- | --- | --- |
| **Ambients Twilight** (recommended) | Silent linear | 35 gf | Dampened on both press and release |
| Ambients Nocturnal | Silent linear | 20 gf | Same, but very light; easy to trigger a chord by resting a finger |
| Ambients Bokeh | Silent linear | 50 gf | Same, firmer |
| Ambients Sunrise | Silent tactile | 40 gf | Dampened, with a bump; availability unclear |
| Kailh Choc Red / Brown | Linear / tactile | about 50 / 60 gf (from memory) | Not clicky, but not dampened: a soft clack on bottom-out |
| Kailh Choc White / Jade / Navy | Clicky | - | Loud click; avoid |

Ambients details are from [splitkb](https://splitkb.com/collections/all/products/ambients-kailh-low-profile-choc-switches), [mechboards](https://mechboards.co.uk/products/lowprokb-ambients-twilight) and [kbd.news](https://kbd.news/Ambients-Silent-Choc-switches-2363.html), read 2026-12-05. Listed prices were EUR 8.47 per 10 before tax (splitkb) and GBP 11.00 per 10 (mechboards); stock status on both pages was unclear, so check before ordering. **(your call:** 35 gf or the firmer 50 gf Bokeh. Lighter is faster; firmer is harder to press by accident.)
- 15 x Kailh Choc hot-swap sockets and one MCP23017 expander chip (SOIC-28) for the keys, all on the main PCB.
- 1 LED for the beat (a hole or light pipe in the top shell).
- Choc keycaps (1u, 18 x 17 mm).
- EC11 rotary encoder with push switch.
- 0.91" 128 x 32 SSD1306 OLED, I2C.

### Power

- 1S LiPo with JST-PH connector and built-in protection circuit, for example a 503450 cell (about 1000 mAh, 50 x 34 x 5 mm).
- A slide switch in the battery positive line. The XIAO has no power switch of its own.
- Battery voltage is read through the XIAO's on-board divider and shown on the OLED.
- Expected draw is about 5 to 15 mA with the OLED on, so roughly 60+ hours on 1000 mAh (estimate, to be measured). The OLED sleeps after 30 s idle and the board goes to deep sleep after 10 min, waking on any key.

### MIDI out on 3.5 mm TRS, Type A

Type A is the MIDI Association standard (RP-054) and what most current gear uses. Some older gear (some Arturia and Novation units) uses Type B, which swaps tip and ring ([Roland note on Type A/B](https://support.roland.com/hc/en-us/articles/21521734217499-BMIDI-BCC-series-Is-the-TRS-MIDI-specification-of-the-BMIDI-series-and-BCC-series-Type-A-or-Type-B)).

| TRS | Type A role | MIDI DIN pin | Connection (3.3 V) |
| --- | --- | --- | --- |
| Tip | Current sink (data) | 5 | UART TX through 10 ohm |
| Ring | Current source | 4 | 3.3 V through 33 ohm |
| Sleeve | Shield / ground | 2 | GND |

Resistor values follow the 3.3 V transmitter in the MIDI 1.0 electrical update CA-033 ([midi.org PDF](https://midi.org/wp-content/uploads/wpforo/default_attachments/1709416667-ca33-MIDI-10-Electrical-Specification-Update.pdf)). UART runs at 31,250 baud. Optional ferrite beads on tip and ring.

Optional: a tiny DPDT slide switch that swaps tip and ring gives Type A/B support for about $0.50. **(your call.)**

### MIDI in on a second 3.5 mm TRS jack, Type A

This is a small addition: one optocoupler, three passive parts, a second jack and one more pin (UART RX). It is used for external clock, start and stop, so the looper can follow a drum machine or sequencer.

| TRS | MIDI DIN pin | Connection |
| --- | --- | --- |
| Ring | 4 (current source) | 220 ohm resistor to the optocoupler LED anode |
| Tip | 5 (current sink) | Optocoupler LED cathode |
| Sleeve | 2 | Not connected on an input (per the MIDI spec, to avoid ground loops) |

- Optocoupler: H11L1, which works at 3.3 V and has a clean logic output. A 1N4148 diode across the LED protects against reversed cables, and a pull-up resistor (about 1 k) goes from the output to 3.3 V.
- Output goes to the XIAO's UART RX pin.
- These parts sit on the main PCB next to the jacks.
- The two jacks need clear markings on the housing (OUT and IN), since they look identical.

### Main PCB

One two-layer board, about 136 x 70 mm and 1.6 mm thick (see [`pcb-render.jpg`](pcb-render.jpg) for the planned placement), replaces all hand wiring. Everything except the battery is soldered to it, so the electronics become a single part that screws to the top shell.

| On the board | Mounting | Notes |
| --- | --- | --- |
| 15 Kailh Choc hot-swap sockets | SMD, underside | Switches plug in from the top through the plate |
| MCP23017 I/O expander (SOIC-28) | SMD, underside, centre | Reads 14 of the keys over I2C; no diodes needed |
| XIAO nRF52840 Plus | Soldered flat by its castellated edges, underside, at the rear edge | USB-C faces out of the rear wall. No copper under its antenna |
| Encoder (EC11) | Through-hole, top side | Body pokes up through the top shell, hidden under the knob |
| OLED module | 4-pin header, top side | Lies flat above the board behind a window |
| 2 TRS jacks (PJ-320A style) | Underside, at the rear edge | MIDI out and MIDI in |
| MIDI parts (H11L1, diode, 4 resistors) | SMD or through-hole | Beside the jacks |
| Power slide switch (right-angle) | At the rear edge | In the battery + line |
| JST-PH battery connector | Underside | Battery plugs in, no soldering to the cell |
| Beat LED | Top side | Shines through a hole or light pipe |

- **Hot swap needs the plate**: sockets grip only the two switch pins, so the printed plate in the top shell is what holds each switch down. The board bolts to the top shell so plate and sockets stay aligned.
- **Parts are hand-solderable**: the expander (1.27 mm pin pitch), sockets and 0805 resistors are all doable with a normal iron. Paying the fab to assemble the small SMD parts is an option. **(your call.)**
- **Design tool**: KiCad. I can draft the schematic and pin map as files for you to open and check; the board layout and its design-rule check need to be done and reviewed in KiCad itself.
- **Cost**: boards over 100 x 100 mm fall outside the cheapest price tier at most fabs. From memory, expect roughly $10 to 25 for five boards plus shipping; I have not checked current prices.
- **Settled during schematic work**: only the XIAO's edge pins are used; its battery pads sit over plated holes and are soldered through from the other side.

### Rough bill of materials (approximate prices from memory, not checked, except the switches)

| Part | Qty | Approx. cost |
| --- | --- | --- |
| Custom PCB | 1 (minimum order is usually 5) | $10 to 25 plus shipping |
| XIAO nRF52840 Plus | 1 | $10 to 12 |
| Choc v1 Ambients Twilight switches | 15 (two packs of 10) | about $20 to 25 |
| Kailh Choc hot-swap sockets | 15 (buy 20) | $5 |
| MCP23017-E/SO expander, beat LED | 1 + 1 | $3 |
| Choc keycaps | 15 | $9 to 17 |
| EC11 encoder + knob | 1 | $2 |
| 0.91" SSD1306 OLED | 1 | $3 |
| 1000 mAh LiPo, JST-PH | 1 | $8 |
| 2 x 3.5 mm TRS jacks (PJ-320A style), H11L1, diode, resistors | 1 set | $4 |
| Slide switch, JST-PH socket, M2 heat-set inserts and screws | - | $4 |
| **Total** | | **about $80 to 110** |

## 4. Firmware approach

- **Platform**: Arduino IDE or PlatformIO with the Seeed nRF52 board package (based on Adafruit's nRF52 core).
- **Libraries**: Arduino MIDI Library (serial TRS out), Adafruit TinyUSB (USB MIDI device), Bluefruit BLEMidi (Bluetooth MIDI), U8g2 (OLED), a simple encoder reader.
- **Structure**:
  1. **Input scan**: the expander raises an interrupt when a key changes; keys are read over I2C and debounced (5 ms), producing key press/release events.
  2. **State**: key root, scale, octave, inversion mode, bass, strum, velocity, channel, held chord key, held modifiers.
  3. **Chord engine**: a pure function `(scale, root, degree, modifiers, inversion, octave, previousChord) -> list of MIDI notes`. Scales are interval arrays; chord tones are scale steps `degree, degree+2, degree+4 (+6 for 7th, +8 for 9th)` wrapped by octave. Auto voicing picks the inversion with the smallest total movement from the previous chord.
  4. **Output**: diffs the new note list against what is sounding and sends note-on/off to TRS, USB and BLE at once. Strum delays successive note-ons.
  5. **UI**: OLED shows key, scale, current chord name, octave, battery.
  6. **Persistence**: settings saved to flash a few seconds after the last change.
- **Testing**: the chord engine has no hardware dependencies, so it can be unit-tested on a laptop before any hardware exists.
- **Alternative**: CircuitPython is quicker to tinker with (edit a file on the USB drive), but BLE MIDI and latency are weaker. **(your call;** I lean Arduino.)

## 5. Housing constraints (3D printed)

The PCB changes the housing from "a box that parts are wired into" to "two shells around one board".

- **Outer size**: 140 x 74 mm footprint. The depth grew by 4 mm at the rear so the jacks, power switch and USB-C sit in a strip behind the Rec and Play sockets and do not collide with them. Height can drop from 20 mm to about 16 mm, because the board and sockets take less room than hand wiring. The final height comes out of the PCB layout.
- **Stack, top to bottom** (approximate): switch plate top face, 2.2 mm down to the PCB top (fixed by the Choc switch), 1.6 mm PCB, 1.9 mm sockets, then about 6 mm for the battery, then a 2 mm floor.
- **Top shell with integrated switch plate**: 1.2 mm thick at the switch cutouts, which is what Choc switches are made to clip into; Choc v1 cutout 13.8 x 13.8 mm; pitch 18 mm horizontally, 17 mm vertically. The plate must match the PCB's socket positions, so the cutout positions come from the PCB file. Test-print a small plate first, since printer tolerance varies by about 0.1 mm.
- **PCB mounting**: the board screws to 4 to 6 short bosses under the top shell (M2, heat-set inserts), about 1 mm tall so the board sits 2.2 mm below the plate's top face.
- **Bottom tray**: now a simple cover that holds the battery in a pocket (1 mm clearance, foam pad, no pressure on the cell, away from screws). It screws to the top shell at the four corners.
- **Rear ports**: USB-C, both jacks and the power switch are all on the underside of the PCB at its rear edge, so they line up at one height, a few millimetres below the board. They exit through U-shaped notches where the two shells meet. OUT and IN are embossed beside the jacks.
- **Encoder**: its body stands about 6.5 mm above the board, so it comes up through a 12.5 mm square opening in the top shell and stands about 4 mm proud, hidden under a knob with a wide skirt. A low printed collar can tidy the edge.
- **OLED window**: about 23 x 7 mm over the active area. The module stands slightly taller than the plate, so the window gets a raised bezel of about 1 mm.
- **Beat LED and charge LED**: small holes or clear-filament light pipes.
- **Material**: PETG over PLA, because PLA softens in a hot car. 0.2 mm layers; print the top face down on the bed for a flat, clean surface.
- **Feet**: 4 recesses for 8 mm rubber bumpers.
- **Renders**: [`concept-render.jpg`](concept-render.jpg) still shows the exterior well, apart from the lower height and the port positions. [`internals-render.jpg`](internals-render.jpg) shows the earlier hand-wired layout and is out of date.

## 6. Chord looper (real-time loop recording)

You record a chord progression by playing it, and the device loops it back in time. It records exactly what the chord keys do, including modifiers, octave changes and Latch behaviour. Step recording was considered and dropped in favour of this.

I suggest building the core instrument first and the looper as the second firmware milestone. The hardware for it (two keys, a beat LED) goes in from the start.

### Controls

| Control | Action |
| --- | --- |
| **Rec** key | Stopped: arm recording. Recording: close the loop and start playback. Playing: arm a new take that replaces the loop. |
| **Play/Stop** key | Start or stop the loop. Stopping always silences the sounding chord. |
| **Rec + Play** held 1 s | Clear the loop. |
| **Rec** double press | Undo: bring back the previous take (one level). |
| **Encoder** while playing or armed | Tempo, 40 to 240 BPM. |
| **Menu** | Quantise (off, 1/16, 1/8, 1/4, 1 bar), metronome (off, LED only, LED + MIDI click), count-in (off, 1 bar), time signature (4/4 or 3/4), loop slot (1 to 4). |

### Recording a loop

1. Set the tempo with the encoder. The beat LED blinks, and with the MIDI click on, a rim-shot note goes out on channel 10 so a drum machine or synth can sound the metronome.
2. Press **Rec**. The device is armed and waits. Recording starts on your first chord press, so there is no rush (or use the 1-bar count-in instead).
3. Play the progression.
4. Press **Rec** again to close the loop. The length is rounded to the nearest whole bar, and playback starts immediately from the top.

Tempo-first recording is decided. The looper-pedal style, where a free first take defines the tempo, was considered and dropped.

### What is stored

- Each event is a chord start or stop with a timestamp at 96 ticks per quarter note.
- A chord is stored as *scale degree + modifiers + octave*, not as notes. Changing key or scale transposes the whole loop, and auto voice leading still applies on playback.
- Quantise is applied on playback, not burned in, so you can change or switch it off after recording.
- Tempo can be changed after recording; the loop follows.
- Up to 512 events per loop and 4 loop slots saved in flash. An event is about 4 bytes, so memory is not a constraint.

### Playing along

- Pressing a chord key during playback overrides the loop with that chord. In Hold mode the loop takes over again at its next chord after you release; in Latch mode it takes over after you release the latch.
- The device has one chord voice, so there is no layering of takes. A new take replaces the loop, with one level of undo (decided). A punch-in mode could be added in firmware later.

### Sync

- The device sends MIDI clock, start and stop on all outputs, so drum machines and arpeggiators follow its tempo.
- It can also follow an external clock from the MIDI in jack, USB or Bluetooth. A menu setting picks the clock source: internal, or external with automatic detection. With external clock, the encoder no longer sets tempo, and external start/stop drives the transport.
- Timing over TRS and USB is tight (under 1 ms). Bluetooth MIDI has around 10 ms of jitter by nature, which is fine for chords but worth knowing.

### Firmware work

1. Tempo clock on a hardware timer, 96 ticks per quarter note, also driving MIDI clock out.
2. Event recorder with timestamps and a fixed-size buffer; loop length rounding.
3. Player that walks the event list each loop, applies quantise, and handles the edge cases: a chord held across the loop boundary, clean note-offs on stop, and live override.
4. Transport state machine: stopped, armed, recording, playing.
5. Metronome, undo buffer, save/load of loop slots.
6. External clock follower: count incoming clock pulses (24 per quarter note) and interpolate to 96 ticks; handle start, stop and a clock that disappears.
7. Screen: bar and beat position, REC/PLAY state, tempo.

My estimate is that the looper adds about half again to the core firmware, and most of the testing effort goes into the edge cases in step 3. Like the chord engine, the recorder and player can be unit-tested on a laptop with simulated key presses. Battery life is unaffected.

## 7. Open decisions for you

2. **Switch type**: Choc low-profile with silent linear switches (my pick, thinner) or full-size MX (more keycap choice, taller box).
3. **Screen**: OLED (my pick) or none, using LEDs and key combos for settings. No screen saves cost and power but makes key/scale selection blind.
4. **Wireless**: keep BLE MIDI (free with this board) or ignore it.
5. **TRS**: Type A only, or a Type A/B switch.
6. **Scales**: the 8 seven-note scales, or also pentatonic/blues.
8. **Modifiers**: the four I picked (7, sus, add9, flip) or a different set, such as dom7 or dim.
9. **Looper controls**: dedicated Rec and Play keys (my pick, now in the design) or key combinations to stay at 13 keys.

Decided so far: custom PCB with hot-swap sockets, 7 chord keys, XIAO nRF52840 Plus, Hold and Latch play modes, real-time looper with tempo-first recording and replace-with-one-undo, MIDI in jack.

## 8. Suggested next steps

Done so far: pin map and block schematic ([`pin-map-and-schematic.md`](../pin-map-and-schematic.md), [`schematic-diode-matrix.jpg`](schematic-diode-matrix.jpg), an early version with a diode matrix) and a parts list with checked prices ([`parts-list.md`](../parts-list.md)). The parts list supersedes the rough bill of materials in section 3.

1. Breadboard: XIAO nRF52840 Plus + a few buttons + TRS jack, and send a C major chord to a synth. This proves the MIDI circuit and the pin choices before any board is ordered.
2. Write and unit-test the chord engine (can run in parallel, no hardware needed).
3. Pin map and schematic in KiCad: key matrix, encoder, OLED, MIDI out and in, power.
4. **PCB design** (new): place sockets on the 18 x 17 mm grid, place rear-edge parts, route, run the design-rule check, and review before ordering. Order five boards.
5. Housing CAD built around the PCB outline and its mounting holes, starting with a switch-plate test print.
6. Assemble one board, flash the core firmware, then add the looper.
