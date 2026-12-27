# Key labels on the P-touch Cube

Fifteen stick-on legends for the blank black Choc keycaps, printed straight from the Mac to a Brother PT-P300BT over Bluetooth. Brother's app is not used.

![labels on black caps](preview.png)

## Print

```bash
uv run print_labels.py --print
```

Switch the printer on first (light green, 3 seconds on and 1 second off). It only shows as "Connected" on the Mac while it prints. Reprint single keys with `--only Rec Play`; every print also uses some blank tape at the start. `--wait 60` keeps trying for an hour. `--status` shows the loaded tape. Running it without options only updates the preview.

The first run builds a small helper app, Key Label Printer, in `~/.cache/chord-controller-labels/`, and macOS may ask to allow Bluetooth for it. The helper (`bt_link.swift`) opens the Bluetooth channel itself. The usual serial port, `/dev/cu.PT-P300BT1687`, answered once on 2026-12-21 and never again after it was closed, even with the printer on and paired again. The Mac does not need the printer added in Printers & Scanners.

## Stick

The strip has a pair of short ticks between labels, at the top and bottom edge. Cut through the ticks. Each label is 13 mm wide and 12 mm tall (the full tape height); the cap is 17.5 x 16.5 mm.

Order on the strip: I, ii, iii, IV, V, vi, vii, Oct-, Oct+, 7, sus, add9, flip, Rec, Play. That is the front row left to right, the middle row left to right, then the two looper keys at the back.

## Choices

| | |
| --- | --- |
| Tape | 12 mm clear with white text, as loaded on 2026-12-21. The script refuses other widths |
| Legend text | Read from `LEGENDS` in `../keycaps/keycaps.py` |
| Numerals | 6 mm capitals |
| Other legends | One shared size, set by the widest word (11 mm) |
| Label width | `CELL` in `print_labels.py`; lower it if the edges lift on the dished cap tops |
