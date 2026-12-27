# Chord controller

A small MIDI controller that plays chords. Seven keys play the seven chords of whichever key and scale you pick, four more change the chord while you hold them, and a looper records what you play. It sends MIDI over a 3.5 mm jack, USB and Bluetooth.

<img src="photos/2026-12-21-labelled-keys.jpg" width="480" alt="the finished controller">

> **Before you build one:** the first board needed two repair wires for the encoder, and it did not run on battery when last measured (19 December 2026). Both are explained in [build-notes.md](build-notes.md).

## What is here

| Folder or file | What it is |
| --- | --- |
| [firmware/](firmware/) | PlatformIO project for the Seeed XIAO nRF52840 Plus, with unit tests |
| [kicad/](kicad/) | Schematic, routed board (rev 0.3) and the files to order it |
| [case/](case/) | 3D-printable case, keycaps and key labels |
| [parts-list.md](parts-list.md) | Every part, with part numbers, links and prices |
| [ordering.md](ordering.md) | Step-by-step ordering checklist for someone who doesn't know the project |
| [assembly-guide/](assembly-guide/assembly-guide.md) | Soldering and assembly, with a picture for each step |
| [build-notes.md](build-notes.md) | What went wrong on the first board, and the fixes |
| [pin-map-and-schematic.md](pin-map-and-schematic.md) | Which pin does what, and why |
| [design/](design/design-proposal.md) | The original design proposal and concept renders. Where it differs from the files above, they are right |

## Build one

1. **Order the parts and the board.** Follow [ordering.md](ordering.md). The board upload is [chord-controller-rev0.3-gerbers.zip](kicad/gerbers/chord-controller-rev0.3-gerbers.zip), with [bom.csv](kicad/jlcpcb/bom.csv) and [cpl.csv](kicad/jlcpcb/cpl.csv) if JLCPCB fits the small parts. Screws, inserts and feet for the case are in [section 8 of the parts list](parts-list.md#8-not-ordered-yet). Prices and stock are from December 2026.
2. **Print the test pieces, then the case.** Settings, files and what to measure first are in [case/README.md](case/README.md).
3. **Flash the bare XIAO** before soldering it. See below.
4. **Solder and assemble** with the [assembly guide](assembly-guide/assembly-guide.md), with [build-notes.md](build-notes.md) open next to it.
5. **Label the keys** with [printed two-colour keycaps](case/keycaps/README.md) or [stick-on labels](case/key-labels/README.md).

## Flash the firmware

Install [PlatformIO](https://platformio.org/install/cli), plug in the XIAO over USB-C, then:

```
cd firmware
pio run -e xiao -t upload
```

If the port isn't found, press the XIAO's reset button twice quickly and run it again. The computer should then list a MIDI device called "Chord Controller".

To run the unit tests on your computer, without any hardware: `pio test -e native`.

## Play it

| Control | What it does |
| --- | --- |
| I to vii | Play the chord on that step of the scale |
| 7, sus, add9, flip | Hold with a chord key to change the chord. Flip swaps major and minor |
| Oct-, Oct+ | Move an octave. Both together: back to the middle; hold both for a second to silence everything |
| Knob | Turn for tempo. Press to step through the menu (key, scale, inversion, channel and more), turn to change |
| Knob, long press | Switch between Hold (sounds while pressed) and Latch (keeps sounding) |
| Rec | Arm recording; it starts on your first chord. Press again to close the loop |
| Play | Start or stop the loop |
| Rec twice | Undo the last take |
| Rec + Play for a second | Clear the loop |

Details are in [firmware/README.md](firmware/README.md).

## Change something

- **Board:** open `kicad/chord-controller.kicad_pro` in KiCad 7 or newer.
- **Case and keycaps:** `pip install cadquery`, edit the values at the top of `case/case.py` or `case/keycaps/keycaps.py`, and run it.
- **Pins and hardware settings:** `firmware/include/config.h`.

After a board change, rerun the fit check described in [case/README.md](case/README.md).
