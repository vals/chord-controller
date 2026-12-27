# Chord controller: soldering and assembly guide

As of 2026-12-15. For board **rev 0.3**, case **v0.5** (case pictures and hardware updated 2026-12-18) and the firmware in `../firmware/`.

**Read [build-notes.md](../build-notes.md) alongside this guide.** The guide was written before the first board was built, and the order of work and every position in the pictures come from the design files. One board has since been built from it. Two connections failed on that board, at step 2b (battery) and step 7 (encoder), and both steps now say what to check. Things I could not confirm are marked **Unverified** where they matter and collected in [section 6](#6-what-is-unverified).

Plan for one evening of soldering (about 2 to 3 hours) and half an hour of case assembly.

## How to read the pictures

- Board pictures are the bare-board pictures made from the KiCad file, recoloured black like your boards. Part outlines and pads are placed by script from the same board file.
- **Blue box**: the part you add in this step. **Dashed blue**: the part sits on the other side of the board. **Orange**: the pads you solder. Grey blocks are parts already fitted.
- The back of the board is always shown the way you see it after flipping the board over sideways, with the rear edge (the ports) at the top. Left and right are therefore swapped compared with the front.
- Case pictures are renders of the real case model and a block model of the board. Parts added in a step are blue.

![map of the back](images/00-map-back.png)
![map of the front](images/00-map-front.png)

The order is: flat parts first, then taller ones, and the display last because it covers two solder joints.

## 1. What you need

### Tools

| Tool | Used for |
| --- | --- |
| Soldering iron with a fine tip, about 330 to 350 C, and thin solder (0.5 to 0.8 mm) | Everything. The boards have a lead-free finish; leaded or lead-free solder both work |
| Flux pen or gel | XIAO edge pads and the two battery holes |
| Tweezers | LED, and the key test in Check B |
| Flush cutters | Trimming leads to 1.5 mm |
| Multimeter with continuity beep | The checks |
| Kapton or masking tape | Holding the XIAO while you tack it |
| Solder wick | Bridges on the XIAO pads |
| USB-C **data** cable, computer with PlatformIO | Flashing and testing |
| A MIDI monitor on the computer (for example the free MIDI Monitor app on a Mac, or any DAW) | Seeing the notes |
| 3.5 mm TRS cable or TRS to DIN MIDI cable (Type A) and something that receives MIDI | MIDI OUT test |
| 2 mm hex key, small screwdriver for the M2 screws | Knob and case |

### Parts

Tick these off before you start. Reference names are printed on the board.

| Part | Ref | Qty | Side | From |
| --- | --- | --- | --- | --- |
| Board rev 0.3 with small parts fitted | | 1 | | JLCPCB |
| Seeed XIAO nRF52840 **Plus** | U1 | 1 | back | RobotShop |
| Choc hot-swap sockets | SW1 to SW15 | 15 | back | splitkb |
| Optocoupler H11L1M | U2 | 1 | back | DigiKey |
| Battery socket S2B-PH-K-S | J3 | 1 | back | DigiKey |
| Slide switch OS102011MA1QN1 | SW16 | 1 | back | DigiKey |
| TRS jack SJ1-3523N | J1, J2 | 2 | back | DigiKey |
| LED 0805 | LED1 | 1 | front | DigiKey |
| Rotary encoder | ENC1 | 1 | front | Adafruit 377 |
| 0.91" OLED module, 4 pins, with its pin header | J4 or J5 | 1 | front | generic |
| Choc switches | | 15 | | splitkb |
| Battery 3.7 V 1200 mAh | | 1 | | Adafruit 258 |
| Knob, 20 mm | | 1 | | Adafruit 5527 |
| Keycaps (printed, or the blank backups) | | 15 | | |
| Printed top plate, tray and display bezel | | 1 each | | `../case/` |
| M2 x 8 mm flat head (countersunk) screws, black | | 5 | | Zoro FHS100208-025P1, **see note** |
| M2 heat-set inserts, ruthex RX-M2x4 or CNC Kitchen M2 x 3 | | 5 | | Amazon, **see note** |
| Stick-on feet 8 mm, soft foam 1 to 1.5 mm | | 4, 1 | | **see note** |

**Note on case hardware:** the screws, inserts, feet and foam are not on any of the six orders in `../parts-list.md`. Its section 8 and the Hardware table in `../case/README.md` say exactly what to buy.

**If your board came bare** (no chip marked U3 on the back), you also need the eleven small parts from the end of section 1 of `../parts-list.md`, and you start at step 0.

## 2. Before you solder

Three five-minute checks that are much cheaper now than later.

1. **Flash the bare XIAO.** Plug the XIAO into the computer on its own and run, in `../firmware/`:

   ```
   pio run -e xiao -t upload
   ```

   If the port is not found, press the XIAO's reset button twice quickly and try again. Afterwards the computer should list a MIDI device called "Chord Controller".

   This worked on the first build, from an Apple Silicon Mac. Details are in [flash-notes.md](../firmware/flash-notes.md).

2. **Dry-fit the XIAO over its battery holes.** Lay the XIAO on the back of the board in its outline (USB-C over the rear edge, chips facing you) and look from the front through the two small holes shown in step 2b. You should see a gold pad through each.

   **Unverified:** the hole positions come from Seeed's footprint for the Plus and were never checked on a real XIAO. Seeed's wiki says the battery pad was moved on the Plus models. If the pads are not behind the holes, stop; the fix is two short wires.

3. **Read the labels on the display module.** Rear to front, header J4 is GND, VCC, SCL, SDA and J5 is SDA, SCL, VCC, GND. Your module matches one of them when held with its screen pointing right. A module that reads VCC, GND, ... (the first two swapped) fits neither header: do not fit it.

Also print and try `plate_test.stl` and the keycap stem test before printing the full case, as described in `../case/README.md`.

## 3. Soldering

### Step 0 (only for a bare board): the small parts

Skip this if JLCPCB fitted them. If they did, do look once at U3 and D1 against this picture, because their rotation in the assembly file was **unverified**: the dot on U3 belongs at the marked corner and the stripe on D1 at the marked end.

![small parts](images/01-small-parts-back.png)

For each two-pad part: put a little solder on one pad, slide the part in with tweezers while heating that pad, then solder the other end. For U3, tack two opposite corner pins, check all 28 pins sit on their pads, then solder the rest and wick away any bridges.

### Step 1: beat LED (front)

The only small part on the front, so it goes first while the board still lies flat.

![LED](images/02-led-front.png)

The LED's cathode goes on the left pad, the one nearer the display headers. On most 0805 LEDs the cathode end has a green mark on top or the stem of a "T" underneath pointing to it; check with the multimeter's diode test if unsure (the LED glows faintly with the red probe on the anode).

### Step 2a: XIAO (back)

![XIAO](images/03-xiao-back.png)

1. Put flux on the 14 edge pads. Lay the XIAO flat in its outline with the chips and USB-C socket facing you and the USB-C socket over the rear edge. Tape it down.
2. Line up the half-holes on the XIAO's edges with the pads, tack one corner pad, and look at both long edges. If it is skewed, reheat and nudge.
3. Tack the opposite corner, then solder the other twelve. Touch the iron to the board pad and the XIAO's edge together and feed solder until it climbs the half-hole. Two to three seconds per pad.
4. The gold pads underneath the XIAO are not used. Leave them.

The top three pads on the right (in this view) are 5V, GND and 3V3 from the rear edge down. A bridge between those is the one that matters; look closely.

### Step 2b: XIAO battery pads (from the front)

![battery holes](images/03-xiao-batt-front.png)

Turn the board over. Put flux in the two small holes, hold the iron on the ring of one hole and feed thin solder until it sinks through and the hole stays full. Do the same for the other. Keep the two from bridging; they are 2 mm apart.

**The first board did not run on battery (2026-12-19), and the BAT + hole is the main suspect.** Give these joints plenty of flux and heat, and do not fit the display (step 8) until Check C passes.

These two joints end up underneath the display, which stands about 2.5 mm above the board, so keep them flatter than 2 mm. This is also why the display goes on last.

### Check A: before and after the first power-up

![check A](images/03-check-front.png)

With nothing plugged in, meter on continuity, using the display header holes as test points:

| Probe between | Expect |
| --- | --- |
| GND and 3V3 (first two holes of J4) | No beep. A very short blip from the capacitors is fine |
| The two battery holes from step 2b | No beep |
| GND hole and the XIAO's GND pad (second from the rear on the right, in the back view) | Beep |
| 3V3 hole and the XIAO's 3V3 pad (third from the rear on the right) | Beep |
| SDA hole (J5, first) and the XIAO's fifth pad from the rear on the left (D4) | Beep |
| SCL hole (J5, second) and the sixth pad on the left (D5) | Beep |

Then plug in USB and measure:

| Measure | Expect |
| --- | --- |
| Voltage from GND to 3V3 | 3.2 to 3.4 V |
| Voltage between the two battery holes | A few volts (the charger's output with no battery). 0 V suggests a battery hole is not soldered through. **Unverified** on a real XIAO; treat it as a hint, Check D is the real test |
| Touch the XIAO and U3 | Neither gets warm |
| Computer, if the firmware is on | MIDI device "Chord Controller" appears |

If 3V3 reads 0 V or something gets warm, unplug at once and look for a bridge on the XIAO's 5V, GND and 3V3 pads.

### Step 3: fifteen hot-swap sockets (back)

![sockets](images/04-sockets-back.png)

1. Put a small blob of solder on one pad of each socket position.
2. Drop a socket in. Its two plastic pegs fit the two large holes only one way. Hold it down with tweezers and reheat the blob so the metal tab sinks into it.
3. Solder the other tab. Press the socket flat while you reheat the first tab once more: a socket that sits proud will push its switch out of line.

Each tab needs a generous fillet, because pushing a switch in levers on these two joints. The exception is the marked pad of the I key: a case post passes about 1 mm from it, so keep that fillet neat and inside the pad.

### Check B: every key, without switches

![check B](images/04-check-back.png)

Without firmware: on continuity, the right-hand tab of every socket (in this view) should beep to the GND hole of J4, and the two tabs of one socket should not beep to each other.

With firmware, USB plugged in and the MIDI monitor open: bridge the two metal tabs of a socket with tweezers. The seven sockets of the front row (SW1 to SW7) should each send a chord, I to vii. The other eight keys change or control chords and send nothing on their own, so they are tested with real switches in Check E.

If no key sends anything, the expander chip U3 is not answering: check its joints and the SDA and SCL readings from Check A.

### Steps 4 to 6: the through-hole parts under the board

All five sit on the back and are soldered on the front. Fit them in this order, lowest first. For each one: push it fully home, solder one pin, check from the side that the part sits flat on the board, then solder the rest.

![through-hole parts, back](images/05-tht-back.png)

- **Step 4, optocoupler U2.** Pin 1 (the corner with the dot, at the notched end) goes in the square pad. In this view the notch points towards the keys. Solder it straight to the board without an IC socket; the case has room for the bare chip only.
- **Step 5, battery socket J3 and power switch SW16.** J3's opening faces the keys. SW16's lever points out past the rear edge. Both must sit flat and square.
- **Step 6, jacks J2 (IN) and J1 (OUT).** Their noses stick out past the rear edge and have to line up with the notches in the case wall, so press each jack flat and square against the board while you solder the first pin.

![through-hole parts, front](images/05-tht-front.png)

**Trim every lead in this picture to 1.5 mm or less above the board.** The top plate sits 1 mm above the board and has only shallow pockets over these joints. Cut first, then touch each joint with the iron again so the cut end is rounded.

### Check C: battery path, with no battery

![check C](images/05-check-front.png)

On continuity:

| Probe between | Expect |
| --- | --- |
| J3 + and the middle pin of SW16 | Beep, in both switch positions |
| J3 + and XIAO BAT + | Beep in one switch position (that is ON), silent in the other |
| J3 + and J3 - | No beep, in both positions |

Note which lever position is ON. From the board file it should be the position **towards the USB-C socket**. **Unverified** against the switch's datasheet, so trust the meter.

Now compare the battery's plug with J3 without plugging it in: the **red wire must land on J3 +**, the pad nearer the power switch. **Unverified:** I could not confirm that the Adafruit battery's wiring matches this board, and sellers differ. If it is reversed, do not plug it in. The two metal contacts can be lifted out of the plug's housing with a pin and swapped.

### Step 7: encoder (front in, solder on the back)

![encoder front](images/07-encoder-front.png)
![encoder back](images/07-encoder-back.png)

Push the encoder in from the front until its body sits flat on the board, solder one of the wide tabs, check that the shaft stands straight, then solder the rest. Trim the pins on the back to about 2 mm.

**Check it before you go on.** On the first board, two of these joints never reached the XIAO, so turning the knob did nothing. With USB unplugged, meter from the encoder's A pin (square pad) to XIAO D8, and from B to D9. Both should beep. If one does not, reheat with more solder; if that fails, add the wires shown in [build-notes.md](../build-notes.md).

### Step 8: display (front in, solder on the back)

![display front](images/08-display-front.png)

1. If the module's pin header came loose, solder it to the module first: short pins up through the module, black plastic strip underneath.
2. Before soldering to the board, **try it**: plug in USB, push the header into J4 or J5 as chosen in section 2, and tilt it slightly so the pins touch. Keep holding and press the XIAO's reset button once: the firmware sets up the display only at start-up, so all four pins must touch at that moment. A dark screen in this test proves little, because leaning pins make poor contact (on the first build it stayed dark here and worked once soldered). If the labels on the module match the labels on the board, carry on and solder; soldering one pin first and resetting is a safe halfway step.
3. Unplug USB. Seat the module so the black strip rests on the board and the module lies level, parallel to the board, with the screen end pointing right. The printed bezel assumes the module sits 2.5 mm above the board.
4. Solder the four pins on the back and trim them.

![display back](images/08-display-back.png)

The board is now finished:

![soldered board, front](images/s-board-front.png)
![soldered board, back](images/s-board-back.png)

### Check D: everything, on the bench

With USB plugged in and the firmware on the XIAO:

| Try | Expect |
| --- | --- |
| Look at the screen | Home screen with the tempo and HOLD or LATCH. "No keys!" means the expander chip U3 is not answering |
| Turn the encoder | Tempo changes, one step per click. If it runs backwards or needs two clicks per step, change `ENC_DIRECTION` or `ENC_STEPS_PER_DETENT` in `../firmware/include/config.h` |
| Press the encoder | The menu steps forward |
| TRS cable from OUT to a synth or MIDI interface, then bridge a front-row socket | The chord arrives over the cable |
| Optional: MIDI clock into IN | The device follows the tempo |

Then the battery, once the polarity in Check C is confirmed:

1. Switch OFF, USB unplugged. Plug the battery into J3.
2. Switch ON. The screen should come on.
3. Plug in USB. The small charge light on the XIAO should come on while the battery charges. The switch must be ON for the battery to charge. This is the last time you can see that light: in the case the XIAO faces the tray floor.
4. Switch OFF and unplug the battery again for the case assembly.

**Unverified:** all of this behaviour is from the firmware source and Seeed's documentation, not from a running device.

## 4. Case assembly

Check the "Measure these on the real parts before printing" table in `../case/README.md` against your soldered board before you print the full case. The display height and position, the jack height and the switch lever height in the case are assumed values.

### Step 9: threaded inserts

![inserts](images/09-inserts.png)

Set the iron to about 230 C. Stand an insert on a post, rest the tip in it and let it sink under its own weight until it is flush with the top of the post or 0.2 mm below. Keep it upright. Five posts: four corners and one in the middle.

### Step 10: bezel and top plate

![bezel and plate](images/10-plate-bezel.png)

Lay the bezel over the display. Lower the top plate over the board so the bezel comes up through its window and the encoder through its opening. The engraved OUT and IN are at the rear, above the jacks. The plate should lie level, about 1 mm above the board. If it rocks, a lead from steps 4 to 6 is too long.

### Step 11: switches

![switches](images/11-switches.png)

Check that both pins of each switch are straight. Push each switch through the plate into its socket while **supporting the socket from below with a finger**, until the switch clicks into the plate. A switch that will not go down has a bent pin: pull it, straighten the pin, try again.

### Check E: all fifteen keys, before the case is closed

On USB, with the MIDI monitor open:

| Press | Expect |
| --- | --- |
| I to vii, one at a time | Seven different chords |
| Hold 7, sus, add9 or flip and press a chord key | The chord changes |
| Oct - and Oct + , then a chord key | The chord moves an octave |
| Rec, play a few chords, Rec again, Play | The loop plays back. The beat LED shows the tempo |

A dead key at this point is a bent switch pin nine times out of ten. It is far easier to fix now than after step 13.

### Step 12: battery

![battery](images/12-battery.png)

With the power switch OFF, lay the battery in its pocket with the lead leaving at the left end, towards the centre post. Put the foam pad on top. Plug the lead into J3 on the board, which you hold above the tray.

**Unverified:** the pocket is modelled for a 62 x 35 x 5.5 mm cell. Measure yours; it must be no thicker than 5.5 mm.

### Step 13: close the case

![close](images/13-close.png)

Lower the board into the tray rear edge first, so the two jack noses, the USB-C socket and the switch lever drop into their notches, then let the front down. The four small tabs under the plate's rear edge go into the same notches, above the parts. Make sure the battery lead is not pinched under a post. Fit the five screws and tighten them gently, a little at a time in turn: they pull a 1.2 mm plate down onto small spacers and will crack it if forced.

### Step 14: keycaps, knob, feet

![keycaps and knob](images/14-caps-knob.png)

Push the keycaps straight down onto the switches in the layout shown. Slide the knob onto the encoder shaft with its set screw facing the flat of the shaft, leave about 1 mm of air under it so the encoder can still be pressed, and tighten the screw with the 2 mm hex key. A drop of clear glue in the small hole above the beat LED makes a light pipe.

![feet](images/15-feet.png)

Stick the four feet into the recesses underneath. The two small holes near the USB-C corner are for a straightened paperclip: one reaches the XIAO's reset button, the other shows its charge light.

![finished](images/16-done-front.png)
![finished, rear](images/16-done-rear.png)

Last test: switch on from the battery, play a chord over USB or Bluetooth, and plug in USB to charge.

## 5. If something does not work

| Symptom | Look at |
| --- | --- |
| No 3.3 V, or the XIAO gets warm | Bridge between the XIAO's 5V, GND and 3V3 pads. Unplug first |
| XIAO not seen by the computer | Charge-only USB cable; then press reset twice and flash again |
| Screen dark | If the display is only leaning in its holes, solder it first (see step 8). Press reset: the display is set up only at start-up, and it switches off after 30 s without a key press. Then: module on the wrong header (compare the labels), a pin not soldered, or a module with VCC and GND swapped |
| Screen says "No keys!" | U3 joints, and SDA and SCL from Check A |
| One key dead | Bent switch pin, or an unsoldered socket tab |
| Several keys dead | U3 pins bridged or unsoldered |
| Works on USB but not on battery | The two battery holes of step 2b, the power switch position, J3 joints. See [build-notes.md](../build-notes.md) for how to measure it |
| Turning the knob does nothing, pressing it works | Encoder pins A and B have no connection to XIAO D8 and D9. See [build-notes.md](../build-notes.md) |
| No MIDI on the TRS OUT | Jack J1 joints; a Type B cable or adapter (this device is Type A) |
| MIDI IN ignored | U2 the wrong way round, or its leads |
| Plate will not sit flat, or the case will not close | A lead longer than 1.5 mm on the front; a jack or the switch not flush with the board |

## 6. What is unverified

The first build confirmed the firmware, the display and its header, the keys and the encoder circuit (with repair wires). These points were open when the guide was written, and nobody has recorded an answer to them, except where noted:

1. **Firmware:** settled. It compiles, flashes and runs.
2. **XIAO battery pad positions** under the two holes (section 2, check 2). The battery path was open on the first board.
3. **Rotation of U3 and D1** as placed by JLCPCB (step 0 picture).
4. **Whether JLCPCB assembly was ordered at all.** This guide assumes it was, as the order list recommends.
5. **Battery plug polarity** against J3 (Check C). Measured right on the first board (+3.9 V), but check yours: sellers differ.
6. **Which lever position is ON** (Check C).
7. **The 0 V or few-volts reading on the battery holes** in Check A is my expectation, not a measured fact.
8. **Display module**: pin order, size, and how high it stands; the bezel is modelled for a 38 x 12 mm module 2.5 mm above the board.
9. **Case fit**: jack height, USB-C height, switch lever height, encoder opening, insert hole size, battery size, keycap stems. See the measure-first table in `../case/README.md`.
10. **Soldering times and temperatures** are ordinary practice, not tested on these parts.
11. In the pictures, part outlines are the drawing outlines from the board file and the 3D parts are simple blocks. Real parts look different; positions are right.

What was checked by script is listed in the next section.

## 7. How the pictures were made

| File | What it does |
| --- | --- |
| `src/steps2d.py` | Soldering pictures: takes `../kicad/board-front.png` and `board-back.png`, and draws part outlines and pads from `../case/check/board.json` (read from the KiCad board file by `board_extract.py`). Only the label positions are set by hand |
| `src/scene.html`, `src/shoot.js`, `src/shots.json` | Case pictures: the STL files in `../case/view/`, rendered with three.js. Inserts, foam and feet are drawn as simple solids at the positions in `../case/case.py` |
| `src/title3d.py` | Adds the title strips |

What was checked on 2026-12-15:

- All 179 pad positions used in the soldering pictures land on pad copper in the bare-board pictures, on both sides. This confirms the pictures are not mirrored or shifted.
- In the board file, the right-hand tab (back view) of all 15 sockets is on ground, and SW1 to SW7 carry the keys I to vii, as Check B says.
- Polarity and pin statements (LED, U2 pin 1, U3 pin 1, D1, J3, the XIAO's pads, the display headers, the power switch pins) were read from the pad nets in the board file.
- The case fit check in `../case/check/fit-report.txt` (outline, holes, switches, ports, no overlaps) was not re-run, because neither the board nor the case changed.
- One thing the check turned up that the case notes did not have: the two XIAO battery joints lie under the display, so they must be soldered before the display and kept low. The guide's order follows that.

To regenerate after a board or case change: re-run `board_extract.py` and `check_fit.py` in `../case/check/`, then

```
python3 src/steps2d.py ../kicad/board-front.png ../kicad/board-back.png ../case/check/board.json images
# copy ../case/view/*.stl into src/view/, npm install three in src/, then:
node src/shoot.js src/shots.json images && python3 src/title3d.py images
```
