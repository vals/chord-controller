# Chord controller: KiCad project (rev 0.3)

As of 2026-12-06. Made with KiCad 7.0.11; newer KiCad versions open it and convert it.

| File | What it is |
| --- | --- |
| `chord-controller.kicad_sch` | Schematic. 41 parts, 34 nets. |
| `chord-controller.kicad_pcb` | Routed 2-layer board, 136 x 70 mm, ground pour on both sides. |
| `chord-controller-schematic.pdf` / `.png` | Schematic print. |
| `board-front.png`, `board-back.png` | Pictures of the bare board, generated from the board file. The back is shown as you see it when you flip the board over. |
| `drc-report.txt` | KiCad design-rule check of the board. |
| `gerbers/` | Manufacturing files (Gerbers, drill file, part positions) and `chord-controller-rev0.3-gerbers.zip` for upload to the fab. |
| `chord.kicad_sym`, `chord.pretty/` | Project symbols and footprints. |
| `generator/` | The scripts that produced the schematic, placement and routing. |

## State

- **One board has been built (December 2026).** It works on USB. Two connections failed: the encoder signals, repaired with wires, and the battery path, open when last measured on 2026-12-19. See [build-notes.md](../build-notes.md) before ordering more.

- Design-rule check: 0 unconnected pads, 0 clearance or short-circuit errors. The 18 remaining items are silkscreen warnings (labels that touch pads or the board edge), which do not affect function.
- Electrical rules check (ERC) of the schematic has not been run: the KiCad 7 command line has no ERC. The netlist is checked by script against the intended connection list instead (`generator/check.py`, passes).
- Rules used: 0.25 mm tracks, 0.2 mm clearance, 0.6 mm vias with 0.3 mm holes. Any board house can make this.

## Layout

- Front: the 15 key switches, encoder, display headers (J4, J5), beat LED.
- Back: everything else. Hot-swap sockets, XIAO (soldered flat by its edge pads, USB-C to the rear edge), MCP23017 expander (U3), both jacks, power switch, battery connector, optocoupler, passives.
- The XIAO's underside signal pads are not used. Its two battery pads sit over plated holes, to be soldered through from the other side.

## Mechanical reference for the case (rev 0.3)

Coordinates are in mm, board centre origin as in the generator scripts: x from -68 (left, seen from the front) to +68, z from -37 (rear edge) to +33 (front edge). In the KiCad file, add (150, 100). The outline (136 x 70, 3 mm corner radius) and the five M2 holes at (-66, -35), (66, -35), (-66, 31), (66, 31) and (-18, 4) are unchanged from rev 0.2.

Changed since rev 0.2: both jacks (new part, same centres), power switch (new part, same centre), second display header J5 added.

| Item | Position and size | Source of the numbers |
| --- | --- | --- |
| Power switch SW16, C&K OS102011MA1QN1, underside | Body 8.6 wide (x -18.3 to -9.7) by 4.4 deep; its front face is 0.1 mm inside the rear edge. Body height 4.7 mm below the board. Lever is about 2 mm wide and its tip is **3.9 mm past the board's rear edge**. Lever centre is at x = -15 in one position and x = -13 in the other (2 mm travel), so the slot should span about x = -16.5 to -11.5. Lever centre height below the board underside: about 2.35 mm (half the body height) | Body, travel and 4.0 mm lever length from the C&K datasheet and KiCad footprint. Lever thickness and exact lever height were NOT found; treat as about 1.5 to 2 mm thick, centred on the body height, and leave the slot generous |
| MIDI OUT jack J1, SJ1-3523N, underside | Centre x = 14. Body 12 wide (x 8 to 20) by 11 deep, front face 0.4 mm inside the rear edge. A 9 mm wide neck reaches 0.8 mm past the edge, then a round nose about 6 mm in diameter reaches **2.6 mm past the board's rear edge** | Outline from the KiCad library footprint. Jack height and the height of the plug axis below the board were NOT readable from the datasheet. Expect a body of 5 to 6 mm and the axis near its middle; confirm on the part or the manufacturer's 3D model |
| MIDI IN jack J2, same part | Centre x = 32, otherwise as J1 | |
| Display headers J4, J5, front | 4-pin 2.54 mm headers, vertical rows, pin 1 at z = -23.31 and pin 4 at z = -15.69. J4 at x = -60.0, J5 at x = -56.3. The module's long axis points towards +x. Which header is used depends on the module, so the display can sit 3.7 mm further right | Board file |
| Rec, Play keys and encoder | Rec (8, -16.5), Play (26, -16.5), encoder centre (56, -16.5). Moved 4.5 mm towards the front in rev 0.2 | Board file |
| Other keys | Front row z = 23, x = -54 to 54 in 18 mm steps. Middle row z = 4 at x = -54, -36, 0, 18, 36, 54 | Board file |
| USB-C (XIAO), underside | Centre x = -41, at the rear edge | Board file |
| Battery socket J3, underside | Centre about (-23, -31) | Board file |
| Beat LED, front | (-4, -24) | Board file |

## Open items

1. ERC has not been run (see State).
2. XIAO battery pads (U1 pads 28, 29): positions come from Seeed's footprint; the through-holes are my change. The battery path was open on the first board (2026-12-19), and the BAT+ hole is the main suspect.
3. Display: a module with VCC and GND swapped relative to GND, VCC, SCL, SDA fits neither header.
4. Routing was done by a simple script router, so the tracks are correct but not pretty.
5. The jack footprint is KiCad's SJ1-3523N footprint with the three slotted holes changed to 1.5 mm round holes, which every fab can drill.

## Footprint sources

- `XIAO-nRF52840-Plus-SMD`: pad positions from Seeed-Studio/OPL_Kicad_Library, rewritten for KiCad 7; edge pads lengthened 0.8 mm for hand soldering; battery pads changed to plated holes.
- `Kailh_socket_PG1350`: from daprice/keyswitches.pretty, CC BY-SA 4.0.
- `Jack_3.5mm_CUI_SJ1-3523N_RoundHoles`: KiCad standard library footprint with round holes instead of slots.
- All others: KiCad standard libraries.

## Regenerating

```
cd generator
python3 gen.py                      # schematic, symbols, expected.json
kicad-cli sch export netlist -o chord-controller.net chord-controller.kicad_sch
python3 check.py chord-controller.net
python3 build_pcb.py                # placement
python3 route.py chord-controller.kicad_pcb chord-controller.kicad_pcb   # routing and ground pours
python3 render2d.py chord-controller.kicad_pcb
```

The scripts expect the project files and `chord.pretty` in the working directory.
