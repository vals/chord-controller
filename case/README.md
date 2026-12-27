# Chord controller case (v0.5)

As of 2026-12-18. Built around PCB rev 0.3 (136 x 70 mm), with the new power switch (C&K OS102011MA1QN1) and jacks (SJ1-3523N). A case has been printed and used on the first controller; which version it was, and how each clearance turned out, was not recorded. The notes below were written before that print. The case is checked by script against the part positions read from the real board file (`check/fit-report.txt`): outline, screw holes, all 15 switches, encoder, LED, display header, jacks, USB-C and power switch line up, and there are no overlaps. Part heights in that check are assumptions, listed under "Measure these".

Outer size: 141 x 75 x 14.7 mm without feet, keycaps and knob. It is 1 mm larger than the 140 x 74 mm in the proposal, because a 136 x 70 mm board needs 0.5 mm of air and a 2 mm wall on each side.

![what each printed part is for](renders/case-parts.png)
![assembled](renders/case-front.png)
![rear](renders/case-rear.png)
![rear, close](renders/case-rear-close.png)
![underside](renders/case-bottom.png)
![exploded](renders/case-explode.png)
![board in tray](renders/case-open.png)
![board top](renders/case-pcb-top.png)
![board underside](renders/case-pcb-bottom.png)

The board in these pictures is built from the footprint positions and pad holes in the KiCad file, with simple blocks for the parts. Tracks and silkscreen are not drawn.

**If you downloaded `top_plate.stl`, `oled_bezel.stl` or the 3MF before 1:41 AM Pacific on 2026-12-06, discard them.** Those versions were mirror images (flipped the wrong way for printing), so the plate would not have matched the board. The files here are corrected. The tray and the test strip were not affected.

## What changed in v0.5 (2026-12-18)

1. **The port notches are closed at the top.** The plate now carries four small tabs under its rear edge, one per port. They drop into the notches in the tray wall and fill the part above the USB-C socket, the two jacks and the switch lever, so the rear no longer shows open slots under the plate. The plate, switches and board still lift out as one block. The tabs keep 0.7 mm of air above the jack noses and the switch lever and 2.2 mm above the USB-C socket, at the assumed part heights.
2. **Two paperclip holes under the XIAO.** The tray floor has two 2.6 mm holes, one either side of the USB-C socket, under the XIAO's reset button and charge light. A straightened paperclip through the reset one wakes the controller after its 10 minute auto power-off, or (two quick presses) puts it in firmware-update mode, without opening the case. The charge light is visible through the other. Their positions come from photos of the XIAO, not from a drawing, so they are the first thing to check on the test strip. `RESET_HOLES = []` in `case.py` removes them.
3. **A rear fit test.** `rear_test_tray.stl` and `rear_test_plate.stl` are the rear 10 mm of the tray and the plate. They print in a few minutes and take the real, soldered board, so every unverified height at the ports is checked before the full case is printed. See "Print the test pieces first".
4. **Hardware is now specific** (see "Hardware").

Nothing else moved: outline, screws, switch cutouts, display bezel, battery pocket and the single-colour and two-colour files are as in v0.4. A v0.4 print is not wrong; it only lacks the items above.

The built board has two repair wires on the back, from the encoder legs to the XIAO's D8 and D9. The tray has 8.9 mm of free height there and no ribs or posts between the encoder and the XIAO, so the wires fit as long as they lie flat against the board and run behind the Rec and Play sockets (not over the battery, which fills the front right).

## What changed from the proposal

1. **The board is clamped, not screwed to the top.** A Choc switch fixes the plate top at 2.2 mm above the board, which leaves no depth for a threaded insert in the top part. Instead, five M2 screws go down from the top face, through the plate and the board's mounting holes, into heat-set inserts in posts in the tray. The screw heads sit flush in the top face.
2. **The top is a flat plate, the tray carries the walls.** The plate has a short lip that drops inside the tray wall. All ports are U-shaped notches open to the top of the tray wall, so plate, switches and board lift straight out as one block once the screws are out. Cables must be unplugged first.
3. **The OLED gets a separate bezel.** On a standard pin header the module stands about 5 mm above the board, 3 mm higher than the plate. The bezel is a small cap that goes up through the plate from below and is trapped by a lip. It stands 4.4 mm above the top face, which is still lower than the keycaps. Printing it separately keeps the plate flat on the bed, and it can be a different colour.
4. **Power switch.** The lever of the new switch comes out through a slot in the rear wall and stands about 1.4 mm proud of the wall, in a shallow 22 mm wide scoop (2.2 mm proud of the scoop floor), so a fingertip can slide it.

## Files

| File | What it is | Print orientation (already set in the file) |
| --- | --- | --- |
| `top_plate.stl` | Switch plate and top face | Top face down on the bed |
| `bottom_tray.stl` | Walls, floor, posts, battery pocket | Floor down |
| `oled_bezel.stl` | Cap over the OLED | Top face down |
| `plate_test.stl` | 60 x 22 mm strip with three switch cutouts | Flat |
| `rear_test_tray.stl`, `rear_test_plate.stl` | Rear 10 mm of the tray and of the plate, for trying the built board against the ports, screws and inserts | Floor down; top face down |
| `chord-controller-case.3mf` | All four parts and the three test pieces on one plate for Bambu Studio, labels as separate parts. See "Opening the 3MF" below | Set |
| `multicolour/*.stl` | Each two-colour part as a body and a label body, in case the project file does not open | Set |
| `*.step` | Same parts as STEP (Bambu Studio opens these too, with smoother curves) | |
| `case.py`, `make_3mf.py` | Parametric source (CadQuery). `pip install cadquery`, then `python3 case.py` rewrites every STL and STEP and prints the fit check, and `python3 make_3mf.py` rewrites the Bambu project | |
| `keycaps/` | Printable keycaps with legends; see `keycaps/README.md` | |
| `check/` | `board_extract.py` reads the KiCad board file, `check_fit.py` checks the case against it and writes `fit-report.txt` | |
| `view/` | Assembled parts and a simple model of the electronics, for viewing only. Do not print | |

## Opening the 3MF in Bambu Studio

`chord-controller-case.3mf` has all four parts and the three test pieces laid out on one plate, in print orientation. It was written by a script and carries no printer or filament settings, so Bambu Studio says "The 3mf file has invalid config, load geometry data only" when it opens. That notice is expected: click OK. A complete Bambu project can only be saved by Bambu Studio itself.

Then, once:

1. Choose the printer (X1 Carbon, 0.4 nozzle) and PETG as filament 1. Click the + beside Filament to add filament 2 in the label colour.
2. In the Objects list on the left, open "Top plate" and "Bottom tray". Each should show a part called "Labels OUT IN". Click the coloured number beside it and choose 2. Do the same for "OLED bezel" if you want it in the accent colour.
3. Save the project (Cmd+S). From then on it is a normal Bambu project.

If the label parts are not listed separately, right-click the object, choose Split, then To parts, and continue with step 2. If the parts arrive stacked on top of each other, press A to arrange them. To print only the test pieces first, right-click the plate, tray and bezel and untick Printable.

Fallback without the 3MF: drag `multicolour/top_plate_body.stl` and `multicolour/top_plate_labels.stl` into Bambu Studio together and answer Yes to "load as a single object with multiple parts", then set the label part to filament 2. Do the same for the two tray files. The single-colour STLs print fine as they are.

## Print settings (Bambu X1 Carbon)

- PETG, 0.4 mm nozzle, 0.2 mm layers, 3 walls, 15 % infill (there is little infill; most of it is solid walls).
- No supports for any part. No brim needed; if the tray corners lift, add a 5 mm brim.
- Textured PEI plate gives the top face a matte grain. A smooth plate gives a glossy face and shows the engraved OUT and IN more sharply.
- The plate is 1.2 mm thick, which is six layers. Do not change the layer height to something that does not divide 1.2 mm evenly (0.12, 0.2 and 0.24 are fine), because the switch clips depend on that thickness.
- Colours with the AMS: the OUT and IN labels are engraved 0.2 mm (one layer) into the top face and raised 0.5 mm on the rear wall. Set them to filament 2 as described above. On the top face that is a colour change in the first layer only, so it costs little. The tray labels change colour over about 14 layers; for less waste, print the tray in one colour.
- Turn on "elephant foot compensation" (the default 0.15 mm is fine), since the switch cutouts are on the first layer.

## Print the test pieces first

**Switch strip.** 
`plate_test.stl` has three cutouts: 13.8, 13.9 and 14.0 mm, marked with one, two and three notches. Push a switch into each. The right one clicks in with firm thumb pressure and does not rattle. The model uses 13.9 mm. If another fits better, set `KEY_CUT` in `case.py` and run it again.

**Rear strips.** Print `rear_test_tray.stl` and `rear_test_plate.stl` (about 15 minutes together). Then, with the soldered board:

1. Set an insert into each of the two posts of the tray strip. This is also the practice run for the inserts.
2. Lower the board's rear edge into the tray strip. The jack noses, USB-C socket and switch lever should drop into their notches without force, and the board should sit flat on both posts.
3. Lay the plate strip on top and fit the two screws. The four tabs should go into the notches without touching a jack, the USB-C socket or the lever, and the lever should still slide.
4. Plug in a USB-C cable and a MIDI cable. Both should seat fully.
5. Turn it over. Push a straightened paperclip through each of the two small holes in the floor: one should click the reset button (the display restarts). With USB plugged in, the charge light should be visible through the other.

If something binds, change the matching parameter in the table under "Measure these" and run `case.py` again.

## Hardware

| Item | Need | Buy | Notes |
| --- | --- | --- | --- |
| M2 heat-set inserts for 3D prints | 5 | ruthex RX-M2x4 (M2 x 4 mm, pack of 70, about $8 to 9; [ruthex store on Amazon](https://www.amazon.com/stores/ruthex/page/59A519BF-8EDD-479D-8968-5A2149CD8DE0)). Equivalent: CNC Kitchen M2 x 3 mm | Both makers specify a 3.2 mm hole and at least 1.3 mm of wall. The posts have a 3.2 mm hole, 5 mm deep, with 1.65 mm of wall, so `INSERT_D` stays as it is. Avoid straight-sided "M2 x 3 x 3.2" knurled nuts: they are made for moulding and go in crooked |
| M2 x 8 mm flat head (countersunk, 90 degree) screws, black | 5 | [Zoro FHS100208-025P1, 25 for $3.89](https://www.zoro.com/zoro-select-m2-040-socket-head-cap-screw-flat-black-oxide-steel-8-mm-length-25-pk-fhs100208-025p1/i/G3185962) | 4 mm head, 1.2 mm tall, sits flush in the 4.2 mm countersink. Takes a 1.3 mm hex key. A Phillips M2 x 8 flat head (DIN 965) fits the same. 4.2 mm of the screw goes into the insert |
| Round stick-on feet, 8 mm wide, about 2 mm tall | 4 | 3M Bumpon SJ5302 (7.9 x 2.2 mm) or any 8 mm bumper | Recesses are 8.5 mm wide, 0.6 mm deep |
| Soft foam, 1 to 1.5 mm thick, about 60 x 33 mm | 1 | Any craft or packing foam | Between battery and the switch sockets above it |

Dimensions of the inserts and the screw were read from the sellers' pages on 2026-12-18. Stock and the Amazon price were not checked.

Press the inserts in with a soldering iron at about 230 C, from the top of each post, until they are flush or 0.2 mm below.

## Assembly

1. Solder the board, including the OLED on its header. Trim the leads of the jacks, optocoupler, battery socket and power switch to 1.5 mm or less above the board's top face: the plate sits 1 mm above the board and has 0.6 mm deep pockets over those joints.
2. Push the bezel up through the plate from below, lay the plate on the board, and push the 15 switches through the plate into the sockets. The switches hold plate and board together.
3. Lay the battery in its pocket in the tray (right of the centre post), with the lead leaving at the left end, and put the foam on top. Plug it into the board.
4. Lower the board into the tray, rear edge first so the jack noses and USB-C drop into their notches. Fit the five screws. Tighten gently: the screws pull the 1.2 mm plate down onto small spacers.

## Fit clearances built in

| Where | Clearance |
| --- | --- |
| Board edge to tray wall | 0.5 mm all round |
| Plate lip to tray wall | 0.2 mm |
| Bezel to plate opening | 0.2 mm each side |
| Bezel inside to OLED module | 0.4 mm each side, 0.3 mm above the glass |
| Battery to its ribs | 0.6 mm each side |
| Battery top to socket undersides | 1.5 mm (for the foam) |
| Screw holes | 2.3 mm for M2 |

## Measure these on the real parts before printing

Each is a named parameter at the top of `case.py`. The first four are the ones most likely to be wrong.

| Parameter | Assumed | What to measure |
| --- | --- | --- |
| `OLED_L`, `OLED_W`, `OLED_HDR_INSET`, `OLED_HDR` | 38 x 12 mm, header 1.6 mm from the left edge, on header J4 | Module outline, and the distance from the pin row to the near short edge. If your module goes on J5 instead of J4, set the x in `OLED_HDR` to -56.3 |
| `OLED_STANDOFF`, `OLED_PCB_T`, `OLED_GLASS_T` | 2.5, 1.2, 1.6 mm | Height from the main board to the module underside once soldered, module board thickness, and glass height. These set the bezel height |
| `OLED_WIN_OFF` | Window centre 1.5 mm right of the module centre | Where the lit area sits on the module. This one is a guess |
| `ENC_OPEN` | 13.2 x 13.8 mm | Encoder body width and depth including the metal tabs, plus 0.6 mm |
| `BATT` | 62 x 35 x 5.5 mm | The cell you buy. It must stay right of the centre post, so at most about 64 mm long, 36 mm wide and 5.5 mm thick. For a thicker cell raise `DEPTH` by the same amount |
| `USB_Z` | 4.3 mm below the board's top face | Centre of the USB-C socket once the XIAO is soldered on. The 13 x 7.5 mm opening forgives about 1 mm |
| `JACK_H` | Jack body 5.0 mm tall, plug axis at half of that | Height of the SJ1-3523N body and of the centre of its nose above the board. I could not read these from the datasheet. The 7 mm hole forgives about 0.5 mm |
| `SW_LEVER_Z`, `SW_LEVER_T` | Lever centre 2.35 mm below the board underside, 2 mm thick | Lever height and thickness on the real switch. The slot is open upwards, so only a lever that sits lower than assumed is a problem |
| `RELIEFS` | Encoder terminals stay under 1.6 mm above the board beside the body | Height of the encoder's solder terminals where they leave the body |
| `INSERT_D` | 3.2 mm | Right for ruthex M2 x 4 and CNC Kitchen M2 x 3. Change it only for another make |
| `RESET_HOLES` | 6.6 mm either side of the USB-C centre line, 1.9 mm in from the XIAO's USB end | Where the reset button and the charge light really are. From photos, not from a drawing. The test strip shows it |
| `SHUT_GAP` | 0.7 mm of air between each tab and the jack nose or switch lever below it | Covered by the heights above: a jack or lever that sits higher than assumed would touch its tab |

## Known limits

- The front-left tray post passes about 1 mm from the solder pad of the I key's socket. Keep that joint tidy.

- The XIAO's reset button and charge light face the tray floor. They are reached and seen only through the two paperclip holes, whose positions are unverified.
- The beat LED shines through a 2 mm hole in the plate. A drop of clear glue or a piece of clear filament makes a light pipe.
- The knob on the order (Adafruit 5527, 20 mm wide) covers the encoder opening, whose diagonal is 19.1 mm, with under 0.5 mm to spare at the corners. It clears the flip keycap by about 2 mm.
