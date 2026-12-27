# Printable keycaps (v0.1)

As of 2026-12-06. Fifteen Choc v1 keycaps with two-colour legends, for the Bambu X1 Carbon with AMS. The first controller uses blank store-bought caps with [stick-on labels](../key-labels/README.md) instead; there is no record of these being printed, so test the stem fit on a real switch first.

![top view](../renders/case-top.png)

## Legends

Chord row: I, ii, iii, IV, V, vi, vii. Modifiers: 7, sus, add9, flip. Octave: Oct-, Oct+. Looper: Rec, Play. These are the key names in the design proposal and firmware.

The numerals show the chord qualities of a major scale. In other scales the same keys play different qualities, so plain 1 to 7 would be the neutral choice. To change any legend, edit `LEGENDS` in `keycaps.py` and run it again.

## Shape

| | |
| --- | --- |
| Size | 17.5 x 16.5 mm, flat top, 3.4 mm tall. Gaps between neighbouring caps are 0.5 mm |
| Top | 1.4 mm thick; legend inlaid 0.4 mm (two layers) |
| Stem | Two prongs, 1.2 x 3.0 mm, 5.7 mm apart, 3.2 mm long |

## Files

| File | What it is |
| --- | --- |
| `stem-test.3mf` | Three blank caps with prongs 1.1, 1.2 and 1.3 mm thick (one, two or three dots inside). Print this first |
| `chord-controller-keycaps.3mf` | All 15 caps and the three test caps on one plate, each cap as a body plus a legend part |
| `stl/NN_name_body.stl`, `stl/NN_name_legend.stl` | The same caps as STL pairs |
| `stl/blank.stl` | A cap without legend |
| `keycaps.py` | Source (CadQuery). `python3 keycaps.py` rewrites everything |

All parts are already turned top face down.

## Printing

1. Print `stem-test.3mf` in the cap filament. Push each cap onto a switch. The right one goes on with firm pressure, sits level and does not fall off when you turn the switch over. If it is not the two-dot cap, set `PRONG_W` in `keycaps.py` and run it again.
2. Open `chord-controller-keycaps.3mf`. As with the case file, Bambu Studio shows the "invalid config, load geometry data only" notice; click OK. Choose printer and two filaments, then set every part named "Legend ..." to filament 2. To do it in one go, type "Legend" in the object list's search box, select all results, and change the filament once. Delete the three test caps or untick Printable.
3. Settings: 0.2 mm layers (0.16 for a finer legend edge), 3 walls, no supports. Slow the first layer to about 30 mm/s; the legends are on it.

- The top face takes the texture of the build plate. A smooth plate gives the sharpest legends; a textured plate hides fingerprints.
- Filament: the prongs are thin and stand upright, so they can snap if a cap is pulled off at an angle. PETG is tougher than PLA here. Pull caps straight up.
- With two colours on the first two layers, the AMS purges once per layer for two layers only, so waste is small.
- Use a light cap with a dark legend or the reverse. A light legend only two layers thick over a dark cap can look grey; if so, raise `LEGEND_DEPTH` to 0.6.

## Keep the blank caps on the order

Yes, keep them as a backup. They cost about $2 for the set, and printed stems are the one part here that may need a few tries.
