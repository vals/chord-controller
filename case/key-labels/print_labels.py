#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["pillow"]
# ///
"""Print the chord controller key labels on a Brother P-touch Cube (PT-P300BT), without Brother's app.

    uv run print_labels.py                 write preview.png only
    uv run print_labels.py --print         print the full strip
    uv run print_labels.py --print --only Rec Play     print just these keys
    uv run print_labels.py --print --wait 60            keep trying for 60 minutes until the printer is on, print once
    uv run print_labels.py --status        ask the printer what tape is loaded

Needs uv, Xcode's command line tools, and the printer paired with this Mac.
Protocol notes: https://gist.github.com/stecman/ee1fd9a8b1b6f0fdd170ee87ba2ddafd
"""
import argparse, ast, os, plistlib, subprocess, sys, time
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.expanduser("~/.cache/chord-controller-labels")
KEYCAPS = os.path.join(HERE, "..", "keycaps", "keycaps.py")

# ---- layout, in mm ----
CELL = 13.0          # label length along the tape; the cap is 17.5 mm wide
WORD_W = 11.0        # widest word legend is scaled to this
NUMERAL_H = 6.0      # capital height of the chord numerals
WORD_H = 4.0         # most the capital height of the word legends may be
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

# ---- printer ----
DPMM = 180 / 25.4
HEAD = 128           # dots per raster line
BAND = 64            # dots in the middle that reach the 12 mm tape (9 mm)
NUMERALS = {"I", "ii", "iii", "IV", "V", "vi", "vii"}
TAPE_BG = {1: "white", 3: "clear", 8: "black", 9: "clear"}
TAPE_FG = {1: "white", 8: "black"}
px = lambda mm: round(mm * DPMM)


def legends():
    """LEGENDS from keycaps.py, so labels and printed caps cannot drift apart."""
    for node in ast.parse(open(KEYCAPS).read()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "LEGENDS":
            return ast.literal_eval(node.value)
    sys.exit("LEGENDS not found in keycaps.py")


def font_for(cap_mm, words=(), max_w=None):
    """Largest font whose capitals are at most cap_mm high and whose words fit max_w mm."""
    for size in range(120, 5, -1):
        f = ImageFont.truetype(FONT, size)
        b = f.getbbox("I", anchor="ls")
        if -b[1] <= px(cap_mm) and all(f.getlength(w) <= px(max_w) for w in words):
            return f, -b[1]


def strip(keys, all_keys):
    words = [k for k in all_keys if k not in NUMERALS]
    fonts = {True: font_for(NUMERAL_H), False: font_for(WORD_H, words, WORD_W)}
    cell = px(CELL)
    img = Image.new("1", (cell * len(keys) + 2, HEAD), 0)     # 1 = ink
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    for i, k in enumerate(keys):
        f, cap = fonts[k in NUMERALS]
        x0, _, x1, _ = f.getbbox(k, anchor="ls")
        d.text((i * cell + 1 + (cell - (x1 - x0)) / 2 - x0, HEAD / 2 + cap / 2), k, font=f, fill=1, anchor="ls")
    top, bot = (HEAD - BAND) // 2, (HEAD + BAND) // 2 - 1
    for i in range(len(keys) + 1):                            # cut ticks at both tape edges
        x = i * cell
        d.rectangle((x, top, x + 1, top + 7), fill=1)
        d.rectangle((x, bot - 7, x + 1, bot), fill=1)
    ink = img.getbbox()
    assert ink[1] >= top and ink[3] <= bot + 1, "a legend runs outside the printable band"
    return img


def preview(img, path, per_row=8):
    """How the labels look on black caps: 17.5 x 16.5 mm caps, 12 mm tape shown slightly lighter."""
    s, cell = 3, px(CELL)
    n = (img.width - 2) // cell
    cw, ch, gap = px(17.5), px(16.5), 5
    rows = -(-n // per_row)
    out = Image.new("RGB", ((cw + gap) * min(n, per_row) + gap, (ch + gap) * rows + gap), (205, 205, 200))
    d = ImageDraw.Draw(out)
    th = px(12)
    for i in range(n):
        x, y = gap + (i % per_row) * (cw + gap), gap + (i // per_row) * (ch + gap)
        d.rounded_rectangle((x, y, x + cw, y + ch), 11, fill=(22, 22, 22))
        lx, ly = x + (cw - cell) // 2, y + (ch - th) // 2
        d.rectangle((lx, ly, lx + cell, ly + th), fill=(42, 42, 42))
        m = img.crop((i * cell + 2, (HEAD - th) // 2, (i + 1) * cell, (HEAD + th) // 2))
        out.paste((245, 245, 245), (lx + 2, ly), m)
    out.resize((out.width * s, out.height * s), Image.NEAREST).save(path)


def raster(img):
    """One 16-byte line per dot along the tape, leftmost column first, top of the label in the high bit."""
    t = img.transpose(Image.Transpose.TRANSPOSE)
    b = t.tobytes()
    return [b[i:i + 16] for i in range(0, len(b), 16)]


def job(lines, media=1):
    """Everything after the reset, with the tape type (1 = laminated) in front for the helper to check."""
    out = b"\x1biz" + bytes([0xC4, media, 12, 0]) + len(lines).to_bytes(4, "little") + b"\0\0"
    out += b"\x1biK\x08" + b"\x1biM\x00" + b"\x1bid\x00\x00" + b"M\x02"
    out += b"".join(b"G\x11\x00\x0f" + ln for ln in lines)     # packbits: one literal run of 16 bytes
    return bytes([media]) + out + b"\x1a"


def helper():
    """Build bt_link.swift into a small app, outside Google Drive. It must be an app of its own because macOS
    grants Bluetooth access per app; the first run asks for it."""
    src, app = os.path.join(HERE, "bt_link.swift"), os.path.join(CACHE, "Key Label Printer.app")
    exe = os.path.join(app, "Contents", "MacOS", "bt_link")
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        os.makedirs(os.path.dirname(exe), exist_ok=True)
        with open(os.path.join(app, "Contents", "Info.plist"), "wb") as f:
            plistlib.dump({"CFBundleIdentifier": "local.chord-controller.key-label-printer",
                           "CFBundleName": "Key Label Printer", "CFBundleExecutable": "bt_link",
                           "CFBundlePackageType": "APPL", "CFBundleVersion": "1", "LSUIElement": True,
                           "NSBluetoothAlwaysUsageDescription":
                               "Sends the chord controller key labels to the P-touch Cube label printer."}, f)
        subprocess.run(["swiftc", "-O", "-o", exe, src], check=True)
        subprocess.run(["codesign", "--force", "-s", "-", app], check=True, capture_output=True)
    return app


def talk(minutes, data=None):
    """Run the helper, show its log as it goes, and return the last status and the last log line."""
    app = helper()
    log, jobfile = os.path.join(CACHE, "log.txt"), os.path.join(CACHE, "job.bin")
    open(log, "w").close()
    args = [log, str(minutes)]
    if data:
        with open(jobfile, "wb") as f:
            f.write(data)
        args.append(jobfile)
    p = subprocess.Popen(["open", "-W", "-n", app, "--args"] + args)
    status, last, seen = None, "stop: the helper app did not start", 0
    while True:
        running = p.poll() is None
        lines = open(log).read().splitlines()
        for ln in lines[seen:]:
            print(time.strftime("%H:%M:%S"), ln, flush=True)
            last = ln
            if ln.startswith("status "):
                status = bytes.fromhex(ln[7:])
        seen = len(lines)
        if not running:
            return status, last
        time.sleep(0.3)


def describe(r):
    print(f"Tape: {r[10]} mm, {TAPE_BG.get(r[24], hex(r[24]))} with {TAPE_FG.get(r[25], hex(r[25]))} text. "
          f"Error flags: {r[8]:02x} {r[9]:02x}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--print", action="store_true", dest="go")
    p.add_argument("--status", action="store_true")
    p.add_argument("--only", nargs="+", metavar="KEY")
    p.add_argument("--wait", type=float, metavar="MINUTES", default=1)
    a = p.parse_args()
    if a.status:
        st, last = talk(a.wait)
        sys.exit(describe(st) if st else last)
    names = legends()
    keys = a.only or names
    if set(keys) - set(names):
        sys.exit(f"Unknown key: {set(keys) - set(names)}. Known: {' '.join(names)}")
    img = strip(keys, names)
    if not a.only:
        preview(img, os.path.join(HERE, "preview.png"))
    print(f"{len(keys)} labels, {img.width / DPMM:.0f} mm of printing")
    if a.go:
        _, last = talk(a.wait, job(raster(img)))
        sys.exit(0 if last == "printed" else last)
