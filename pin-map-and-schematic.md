# Chord controller: pin map and schematic v0.3

As of 2026-12-05. Companion to [the design proposal](design/design-proposal.md). The KiCad schematic and board in `kicad/` use the same pin assignments and net names; if a pin changes, this file is updated first.

**Changed in v0.2**: the 4x4 diode matrix is gone. Fourteen keys now go through an MCP23017 I2C expander, and Play and the encoder push go straight to the XIAO. Reason: the XIAO Plus's D11 to D19 are small pads on its underside that cannot be reached with a soldering iron, so the design now uses only the edge pins.

**Changed in v0.3** (no pin or firmware change): jacks are now SJ1-3523N TRS jacks, the power switch is a C&K OS102011MA1QN1 with a 4 mm lever, and the display has two headers (J4, J5) so either direction of the common pin order fits.

![Schematic](kicad/chord-controller-schematic.png)

## 1. XIAO nRF52840 Plus pin map

Pin names are from the Seeed wiki's pin map for the Plus ([wiki](https://wiki.seeedstudio.com/XIAO_BLE/)).

| XIAO pin | nRF52840 | Net | Used for |
| --- | --- | --- | --- |
| D0 | P0.02 | EXP_INT | Expander interrupt (MCP23017 INTA), active low |
| D1 | P0.03 | KEY_PLAY | Play key, to GND when pressed, internal pull-up |
| D2 | P0.28 | ENC_SW | Encoder push, to GND when pressed, internal pull-up |
| D3 | P0.29 | - | Spare |
| D4 | P0.04 | SDA | I2C: OLED (0x3C) and expander (0x20) |
| D5 | P0.05 | SCL | I2C |
| D6 | P1.11 | MIDI_TX | MIDI out (UART TX) |
| D7 | P1.12 | MIDI_RX | MIDI in (UART RX) |
| D8 | P1.13 | ENC_A | Encoder A, internal pull-up |
| D9 | P1.14 | ENC_B | Encoder B, internal pull-up |
| D10 | P1.15 | BEAT_LED | Beat LED |
| D11 to D19 | - | - | Underside pads, not used |
| D16 | P0.31 | - | Internal battery voltage sense (enable is P0.14, active low) |
| 3V3 | - | +3V3 | Powers OLED, expander, MIDI out, optocoupler |
| GND | - | GND | |
| 5V | - | - | Not connected |
| BAT+ / BAT- | - | VBAT_SW / GND | Battery, through the power switch (underside pads over plated holes) |

**Pin budget**: 10 of the 11 edge pins are used. D3 is spare.

## 2. Keys and the expander

Part: **MCP23017-E/SO** (SOIC-28), U3. I2C address **0x20** (A0, A1, A2 all tied to GND). RESET tied to 3V3. Same bus as the OLED, 400 kHz is fine. R6 and R7 are 4.7 k pull-ups on SDA and SCL; leave them off if the OLED module has its own.

Every key connects its input to GND when pressed. There are no diodes and no external pull-up resistors: turn on the chip's internal pull-ups (GPPUA, GPPUB) and the XIAO's internal pull-ups for D1 and D2. A pressed key reads 0.

| Key no. | Key | Switch | Input |
| --- | --- | --- | --- |
| 0 | I | SW1 | Expander GPA6 |
| 1 | ii | SW2 | Expander GPA5 |
| 2 | iii | SW3 | Expander GPA4 |
| 3 | IV | SW4 | Expander GPA3 |
| 4 | V | SW5 | Expander GPA2 |
| 5 | vi | SW6 | Expander GPA1 |
| 6 | vii | SW7 | Expander GPA0 |
| 7 | Oct - | SW8 | Expander GPB0 |
| 8 | Oct + | SW9 | Expander GPB1 |
| 9 | 7 | SW10 | Expander GPB2 |
| 10 | sus | SW11 | Expander GPB3 |
| 11 | add9 | SW12 | Expander GPB4 |
| 12 | flip | SW13 | Expander GPB5 |
| 13 | Rec | SW14 | Expander GPB6 |
| 14 | Play | SW15 | XIAO D1 |
| 15 | Encoder push | ENC1 | XIAO D2 |

Notes for firmware:

- Port A is in reverse order (GPA6 is key 0). That order made the board routing clean.
- GPA7 and GPB7 are not connected. Microchip's current datasheet lists them as output-only on the MCP23017, which is why Play and the encoder push are on the XIAO instead. Do not depend on reading them.
- INTA goes to D0. Set IOCON.MIRROR so INTA covers both ports, leave it push-pull and active low (the defaults), and enable interrupt-on-change for the 14 key bits. The line stays low until INTCAP or GPIO is read.
- Wake from deep sleep: D0, D1 and D2 are all port 0 pins and can each wake the nRF52840 on a low level. The expander stays powered in sleep (about 1 uA standby per its datasheet).

## 3. Circuits

### MIDI out (J1, TRS Type A)

| From | Through | To |
| --- | --- | --- |
| MIDI_TX (D6) | R2, 10 ohm | Tip (DIN pin 5) |
| 3V3 | R1, 33 ohm | Ring (DIN pin 4) |
| GND | - | Sleeve |

Values are the 3.3 V transmitter values from the MIDI electrical spec update CA-033.

### MIDI in (J2, TRS Type A)

| From | Through | To |
| --- | --- | --- |
| Ring (DIN pin 4) | R3, 220 ohm | H11L1 pin 1 (anode) |
| Tip (DIN pin 5) | - | H11L1 pin 2 (cathode) |
| H11L1 pin 2 | D1, 1N4148 (anode on pin 2) | H11L1 pin 1 |
| H11L1 pin 6 (VCC) | C1, 100 nF to GND | 3V3 |
| H11L1 pin 5 | - | GND |
| H11L1 pin 4 (output) | R4, 1 k pull-up to 3V3 | MIDI_RX (D7) |
| Sleeve | - | Not connected |

The H11L1's supply range is 3 to 15 V per DigiKey's listing, so it runs from the 3V3 rail.

### Power

Battery + goes from the JST-PH socket (J3) through the slide switch (SW16) to the XIAO BAT+ pad. Battery - goes to ground. The XIAO's BQ25101 charger charges the cell from USB-C and the XIAO makes the 3V3 rail.

- The switch must be on for the battery to charge.
- Charge current is 100 mA according to CNX Software's write-up of the board, so a 1200 mAh cell takes about 12 hours from empty.
- Battery voltage is read on P0.31 after pulling P0.14 low.

### Encoder, OLED, LED

| Part | Pin | Net |
| --- | --- | --- |
| Encoder | A | ENC_A (D8), internal pull-up |
| Encoder | B | ENC_B (D9), internal pull-up |
| Encoder | C | GND |
| Encoder | Push switch | ENC_SW (D2) and GND |
| OLED | VCC, GND | 3V3, GND |
| OLED | SCL, SDA | SCL (D5), SDA (D4) |
| Beat LED | Anode | BEAT_LED (D10) through R5, 1 k; cathode to GND |

## 4. Display headers

| Pin | J4 | J5 |
| --- | --- | --- |
| 1 (towards the rear edge) | GND | SDA |
| 2 | VCC (3V3) | SCL |
| 3 | SCL | VCC (3V3) |
| 4 | SDA | GND |

Fit the display on the header whose board labels match the module's labels, with the module body pointing towards the centre of the board.

## 5. Open items

1. One board has been built and works on USB. See [build-notes.md](build-notes.md) for the two faults found.
2. The XIAO's battery pad positions come from Seeed's footprint. On the first board the connection from J3 + to BAT+ was open (2026-12-19), cause not confirmed; see [build-notes.md](build-notes.md).
