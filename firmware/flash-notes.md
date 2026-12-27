# First build and flash, 2026-12-15

First time the firmware was compiled for the real board. It built and flashed
to a bare XIAO nRF52840 Plus (no PCB) from the Mac mini.

## Result

| Step | Outcome |
|---|---|
| Build (`pio run -e xiao`) | Success. Flash 156,944 bytes (19.4%), RAM 28,220 bytes (11.9%). |
| Upload (`pio run -e xiao -t upload`) | Success over USB serial DFU. The 1200 baud reset worked, so no double-tap of reset was needed. |
| After reboot | Enumerates as "Chord Controller" by "DIY", with a USB serial port and a USB MIDI port. It stayed connected without resetting. |
| Serial output | None. The firmware has no serial prints, so silence is expected. |

Not tested: keys, encoder, OLED, TRS MIDI, BLE MIDI, battery sense, saving
loops. Those need the PCB.

## The one change needed

`platformio.ini` gained one line:

```ini
platform_packages = platformio/toolchain-gccarmnoneeabi@~1.120301.0
```

Seeed's platform defaults to GCC 7.2.1, which only ships as an Intel binary
and fails on this Mac with "Bad CPU type in executable". GCC 12.3.1 has a
native Apple Silicon build. No source file needed changing. The board id
`seeed-xiao-afruitnrf52-nrf52840` is correct and its pin names match the Plus
for D0 to D10.

## How to repeat it

PlatformIO was installed with `uv tool install platformio` (lands in
`~/.local/bin`). The build output goes to a
cache folder, which is optional:

```bash
cd firmware
export PLATFORMIO_WORKSPACE_DIR=~/.cache/chord-controller-pio
pio run -e xiao -t upload
```

## Things to know with a bare board

- After 10 minutes with no key press the firmware turns the chip off
  (`DEEP_SLEEP_MS` in `include/config.h`). The USB device disappears. Press
  the reset button once to bring it back.
- If an upload ever cannot find the port, double-tap reset to enter the
  bootloader (a `XIAO-SENSE` style drive appears) and upload again.

# Encoder debugging, 2026-12-17

Symptom on the assembled board: turning the knob changes nothing (tempo, key,
scale); the push works. Play mode appeared to change on "press and turn", but
that is the half-second long-press shortcut, not the turn. The menu falling
back to the home screen after 5 s is the menu timeout, because no turn is
ever seen.

## Debug build

`platformio.ini` has a new environment, `xiao-encdebug`, which is the normal
firmware plus a serial log (`ENC_DEBUG` in `src/encoder.cpp`). It reads A (D8), B (D9)
and the push (D2) about 1000 times a second, with pull-ups, with pull-downs,
and with one pin driven low to see if the encoder links A to B. It prints a
line whenever anything changes and an `idle` line every 2 s.

```bash
cd firmware
export PLATFORMIO_WORKSPACE_DIR=~/.cache/chord-controller-pio
pio run -e xiao-encdebug -t upload
```

Read the log from `/dev/cu.usbmodem*` at 115200 baud.

## Measurement

About 5 clicks clockwise, 5 anticlockwise, then one press:

| Signal | Seen |
|---|---|
| A (D8) | Stayed high the whole time. No edges. |
| B (D9) | Stayed high the whole time. No edges. |
| Interrupt count | 0 |
| Push (D2) | Went low for 189 ms and back. Works. |

## What it turned out to be (2026-12-18)

The first two guesses were wrong (a bad joint on the common pin, then a dead
encoder). What the tests showed, in order:

- Unpowered, the encoder is fine: middle leg (C) to ground beeps, and C to A
  and C to B beep on and off when turning.
- A self-test build showed the XIAO's D8 and D9 pins were alive (they follow
  the internal pull-up and pull-down) but never saw ground or each other
  while the knob turned.
- Grounding the XIAO's D8 and D9 pads with a paperclip registered. Grounding
  the encoder's A and B legs did not.
- Unpowered meter check, encoder leg A to the XIAO D8 joint and leg B to the
  D9 joint: no continuity on either.

So on this board neither encoder signal had a copper path to the XIAO. The
board file is correct (ENC_A and ENC_B are fully routed). Both traces leave
the encoder pads on the front copper, under the encoder, while the legs are
soldered on the back, so the suspected cause is damaged plating in those two
holes. That cause is a guess; it was not inspected.

**Fix:** two wires on the back of the board, encoder leg A to XIAO D8 and
leg B to XIAO D9. After that the recording showed clean quadrature in both
directions. The wires are drawn in
[build-notes.md](../build-notes.md).

Lessons for next time:

- Meter only with USB unplugged and the power switch off. Readings taken
  on the powered board were misleading in both directions.
- `xiao-encdebug` drives the encoder pins for its self-test, so the knob is
  jumpy while it is flashed. It is a diagnostic only. The normal `xiao`
  build was put back on the board afterwards.
- Stop any serial logger before `pio run -t upload`. A logger that reopens
  the port grabbed the bootloader's port mid-flash and left the board stuck
  in the bootloader until reset was double-tapped. Note that pio still
  printed SUCCESS for the failed upload; look for "Device programmed".
