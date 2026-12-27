"""Step pictures for the soldering guide.

Base pictures are kicad/board-front.png and board-back.png (made from the rev 0.3 board file by
kicad/generator/render2d.py). Part outlines and pads come from case/check/board.json, which
board_extract.py reads from the same board file. Nothing is positioned by hand except the labels.

Run:  python3 steps2d.py <board-front.png> <board-back.png> <board.json> <outdir>
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FRONT, BACK, BJSON, OUT = sys.argv[1:5]
S = 12.0            # px per mm in the base pictures
OX, OY = 36, 48     # board left/top edge in the base pictures
TOP = 96            # title strip height
CYAN, ORANGE, INK = (0, 200, 255), (255, 140, 0), (24, 26, 28)
FB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FR = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
f_title, f_lab, f_small, f_leg = (ImageFont.truetype(FB, 34), ImageFont.truetype(FB, 24),
                                  ImageFont.truetype(FR, 17), ImageFont.truetype(FR, 22))

B = json.load(open(BJSON))
F = {f["ref"]: f for f in B["footprints"]}
KEYS = [f"SW{i}" for i in range(1, 16)]


def recolour(im):
    """Green board -> black board (the boards were ordered in black). Soft nearest-palette map."""
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    src = np.array([(244, 244, 240), (22, 78, 52), (30, 104, 68), (150, 125, 80), (218, 180, 70), (240, 240, 235), (40, 34, 24)], np.float32)
    dst = np.array([(244, 244, 240), (22, 23, 26), (40, 42, 47), (150, 125, 80), (218, 180, 70), (236, 236, 232), (14, 14, 14)], np.float32)
    d = ((a[:, :, None, :] - src[None, None]) ** 2).sum(-1)
    w = np.exp(-(d - d.min(-1, keepdims=True)) / 600.0)
    w /= w.sum(-1, keepdims=True)
    return Image.fromarray((w[..., None] * dst[None, None]).sum(2).clip(0, 255).astype(np.uint8))


BASE = {"F": recolour(Image.open(FRONT)), "B": recolour(Image.open(BACK))}
W, H = BASE["F"].size


def px(x, z, side):
    return (OX + ((x + 68) if side == "F" else (68 - x)) * S, OY + (z + 37) * S)


def rect(box, side, grow=0.0):
    x0, x1, z0, z1 = box
    a, b = px(x0 - grow, z0 - grow, side), px(x1 + grow, z1 + grow, side)
    return (min(a[0], b[0]), a[1], max(a[0], b[0]), b[1])


def pads(ref, only=None):
    f = F[ref]; out = []
    for p in f["pads"]:
        if p["type"] == "np_thru_hole" or (only and p["n"] not in only): continue
        w, h = p["size"]
        if round(f["rot"]) % 180 == 90: w, h = h, w
        out.append((p["x"] - w / 2, p["x"] + w / 2, p["z"] - h / 2, p["z"] + h / 2, p["n"]))
    return out


def body(ref):
    f = F[ref]
    if ref in KEYS:                       # hot-swap socket: between its two pads, as in check_fit.py
        pb = [p for p in f["pads"] if p["type"] == "smd"]
        xs = [p["x"] for p in pb]; zs = [p["z"] for p in pb]
        return (min(xs) - 1.3, max(xs) + 1.3, min(zs) - 2.3, max(zs) + 2.3)
    if ref == "ENC1":
        return (48.0, 64.0, -23.0, -10.0)   # body plus its terminals
    return tuple(f["fab"])


def label(d, xy, text, anchor="lt", target=None, font=None):
    font = font or f_lab
    l, t, r, b = d.multiline_textbbox((0, 0), text, font=font, spacing=4)
    w, h = r - l, b - t
    x, y = xy
    if "r" in anchor: x -= w
    if "c" in anchor: x -= w / 2
    if "b" in anchor: y -= h
    x = max(12, min(W - w - 12, x)); y = max(12, min(H - h - 14, y))
    box = (x - 9, y - 7, x + w + 9, y + h + 9)
    if target:
        cx = min(max(target[0], box[0]), box[2]); cy = min(max(target[1], box[1]), box[3])
        d.line((cx, cy, target[0], target[1]), fill=(255, 255, 255), width=5)
        d.line((cx, cy, target[0], target[1]), fill=INK, width=2)
        d.ellipse((target[0] - 5, target[1] - 5, target[0] + 5, target[1] + 5), fill=(255, 255, 255), outline=INK, width=2)
    d.rounded_rectangle(box, 7, fill=(255, 255, 255), outline=INK, width=2)
    d.multiline_text((x - l, y - t), text, font=font, fill=INK, spacing=4)


def dashed(d, r, col, width=4, dash=14):
    x0, y0, x1, y1 = r
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        n = max(1, int((abs(b[0] - a[0]) + abs(b[1] - a[1])) / dash))
        for i in range(0, n, 2):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
            q = (a[0] + (b[0] - a[0]) * min(i + 1, n) / n, a[1] + (b[1] - a[1]) * min(i + 1, n) / n)
            d.line((p, q), fill=col, width=width)


def picture(name, side, title, place=(), under=(), solder=(), fitted=(), labels=(), probes=()):
    """place: parts that go on THIS side now (cyan box). under: parts sitting on the other side
    (dashed cyan). solder: (ref, pad names or None) joints to solder on this side (orange).
    fitted: parts already on this side (grey blocks). probes: (x, z, text, anchor, dx, dy)."""
    base = BASE[side].copy()
    d = ImageDraw.Draw(base, "RGBA")
    for ref in fitted:                                    # already-fitted parts as grey blocks
        r = rect(body(ref), side)
        d.rectangle(r, fill=(92, 97, 105, 235), outline=(170, 175, 182, 255), width=2)
        if ref not in KEYS:
            d.text(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2), ref, font=f_small, fill=(225, 228, 232), anchor="mm")
    full = np.asarray(base.convert("RGB")).astype(np.float32)
    mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
    md.rounded_rectangle((OX, OY, OX + 136 * S, OY + 70 * S), radius=3 * S, fill=255)
    for ref in list(place) + list(under):
        md.rectangle(rect(body(ref), side, 0.8), fill=0)
    for ref, only in solder:
        for p in pads(ref, only): md.rectangle(rect(p[:4], side, 0.7), fill=0)
    for (x, z, *_r) in probes:
        c = px(x, z, side); md.ellipse((c[0] - 16, c[1] - 16, c[0] + 16, c[1] + 16), fill=0)
    m = (np.asarray(mask).astype(np.float32) / 255)[..., None]
    dim = full * 0.42 + np.array([60, 62, 66], np.float32) * 0.18
    img = Image.fromarray((full * (1 - m) + dim * m).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    for ref in place:
        d.rectangle(rect(body(ref), side, 0.5), outline=CYAN, width=5)
    for ref in under:
        dashed(d, rect(body(ref), side, 0.5), CYAN)
    for ref, only in solder:
        for p in pads(ref, only):
            d.rounded_rectangle(rect(p[:4], side, 0.35), 5, outline=ORANGE, width=4)
    for (x, z, text, anchor, dx, dy) in probes:
        c = px(x, z, side)
        d.ellipse((c[0] - 13, c[1] - 13, c[0] + 13, c[1] + 13), outline=(255, 60, 90), width=5)
        label(d, (c[0] + dx, c[1] + dy), text, anchor, target=c)
    for (ref, text, anchor, dx, dy) in labels:
        if isinstance(ref, str):
            r = rect(body(ref), side); c = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
            lx, ly = c[0] + dx, c[1] + dy          # leader ends on the box edge nearest the label
            tgt = (min(max(lx, r[0]), r[2]), min(max(ly, r[1]), r[3]))
        else:
            c = tgt = px(ref[0], ref[1], side)
        if anchor.startswith("@"):
            if isinstance(ref, str): tgt = (min(max(dx, r[0]), r[2]), min(max(dy, r[1]), r[3]))
            label(d, (dx, dy), text, anchor[1:], target=tgt)
        else:
            label(d, (c[0] + dx, c[1] + dy), text, anchor, target=tgt)
    canvas = Image.new("RGB", (W, H + TOP), (244, 244, 240))
    canvas.paste(img, (0, TOP))
    d = ImageDraw.Draw(canvas)
    d.text((OX, 14), title, font=f_title, fill=INK)
    sub = ("FRONT of the board (key side). Rear edge with the ports is at the top." if side == "F" else
           "BACK of the board, as you see it after flipping it over sideways. Rear edge at the top.")
    d.text((OX, 60), sub, font=f_leg, fill=(70, 72, 78))
    x = W - 36
    for col, txt, dash in ((ORANGE, "solder these pads", False), (CYAN, "part is under the board", True), (CYAN, "part goes here", False)):
        if (dash and not under) or (txt == "part goes here" and not place) or (col == ORANGE and not solder): continue
        tw = d.textlength(txt, font=f_leg); x -= tw
        d.text((x, 20), txt, font=f_leg, fill=INK); x -= 44
        if dash: dashed(d, (x, 22, x + 32, 44), col, 4, 8)
        else: d.rounded_rectangle((x, 22, x + 32, 44), 4, outline=col, width=4)
        x -= 26
    canvas.save(f"{OUT}/{name}.png", optimize=True)
    print(name)


SMD = ["U3", "R1", "R2", "R3", "R4", "R5", "R6", "R7", "C1", "C2", "D1"]
THT_B = ["U2", "J3", "SW16", "J1", "J2"]

# 0 overview maps
picture("00-map-back", "B", "Map of the back: what you solder there, in order",
        place=["U1"] + KEYS + THT_B, fitted=SMD,
        labels=[("U1", "2  XIAO", "ct", 0, 150), ("SW14", "3  Fifteen key sockets", "@ct", 680, 425),
                ("U2", "4  Optocoupler U2", "@lt", 50, 262),
                ("J3", "5  Power switch SW16,\nbattery socket J3", "@ct", 1000, 222), ("SW16", "5  Power switch SW16,\nbattery socket J3", "@ct", 1000, 222),
                ("J2", "6  MIDI IN and MIDI OUT jacks", "@ct", 576, 212), ("J1", "6  MIDI IN and MIDI OUT jacks", "@ct", 576, 212),
                ((-15, -12.5), "Small parts: fitted by JLCPCB\n(step 0 only if your board came bare)", "ct", 0, 95)])
picture("00-map-front", "F", "Map of the front: what you solder there, in order",
        place=["LED1", "ENC1", "J4", "J5"],
        solder=[("U1", ("28", "29"))],
        labels=[("LED1", "1  Beat LED", "cb", 0, -60), ("ENC1", "7  Encoder", "ct", 0, 110),
                ("J4", "8  Display, on J4 or J5", "ct", 60, 95), ((-41, -21), "2  XIAO battery holes,\nfilled from this side", "lb", 60, -60)])

# 1 optional SMD
picture("01-small-parts-back", "B", "Step 0 (only for a bare board): small parts",
        place=SMD, solder=[(r, None) for r in SMD],
        labels=[((-23.3, -17.1), "U3 pin 1 is this corner\n(dot on the chip)", "lb", 40, -110), ((38.35, -20.5), "D1 stripe at this end", "lt", 60, 60),
                ("R6", "R6, R7  4.7 k", "rt", -40, 40), ("C2", "C2  100 nF", "rb", -60, -40), ("R5", "R5  1 k", "lb", 40, -50),
                ("R2", "R2  10 ohm (rear)\nR1  33 ohm", "lb", 10, -5), ("R4", "R4  1 k, R3  220 ohm\nC1  100 nF, D1", "rt", -40, 120)])
# 2 LED
picture("02-led-front", "F", "Step 1: beat LED", place=["LED1"], solder=[("LED1", None)],
        labels=[((-5.025, -24), "Cathode pad (to ground).\nThe LED's marked end goes here", "rt", -40, 60),
                ((-2.975, -24), "Anode pad", "lb", 50, -50)])
# 3 XIAO
picture("03-xiao-back", "B", "Step 2a: XIAO, flat on the back", place=["U1"], fitted=SMD,
        solder=[("U1", tuple(str(i) for i in range(1, 15)))],
        labels=[((-41, -37.5), "USB-C socket hangs\nover the rear edge", "@lt", 1490, 30),
                ((-49.7, -18.8), "Tack this corner\npad first", "@lt", 1490, 300),
                ("U1", "Chips and USB socket face up, towards you.\nSolder the 14 edge pads only", "@rt", 1190, 190)])
picture("03-xiao-batt-front", "F", "Step 2b: XIAO battery pads, through the board", under=["U1"],
        solder=[("U1", ("28", "29"))],
        labels=[((-40.006, -20.942), "BAT +", "lb", 50, -50), ((-42.006, -20.942), "BAT - (ground)", "rb", -50, -50), ((-41, -20.4), "Fill both holes with solder from this side\nso it wets the XIAO pads underneath.\nKeep the blobs flatter than 2 mm", "ct", 120, 90)])
picture("03-check-front", "F", "Check A: before and after the first power-up", probes=[
        (-60, -23.31, "GND", "rb", -30, -30), (-60, -20.77, "3V3", "rt", -40, 40),
        (-56.3, -23.31, "SDA", "lb", 40, -40), (-56.3, -20.77, "SCL", "lt", 60, 30)])
# 4 sockets
picture("04-sockets-back", "B", "Step 3: fifteen hot-swap sockets", place=KEYS, fitted=SMD + ["U1"],
        solder=[(k, None) for k in KEYS],
        labels=[("SW15", "Each socket has two pegs that drop\ninto the two large holes: one way only", "@lt", 60, 210),
                ((-62.275, 26.75), "I key, pad by the corner post:\nkeep this joint small", "rb", -40, -60)])
picture("04-check-back", "B", "Check B: every key, with tweezers", fitted=SMD + ["U1"] + KEYS,
        solder=[(k, None) for k in KEYS],
        labels=[("SW4", "Bridge the two metal ends of one socket\nwith tweezers: its chord should sound", "cb", 0, -80)])
# 5 THT under the board
picture("05-tht-back", "B", "Steps 4 to 6: push in from the back...", place=THT_B, fitted=SMD + ["U1"] + KEYS,
        labels=[((41.19, -27.96), "4  U2: pin 1 (dot or notch end)\nat the square pad", "@lt", 40, 275),
                ("J3", "5  J3: opening\nfaces the keys", "@lt", 1085, 225), ("SW16", "5  SW16: lever sticks out\npast the rear edge", "@ct", 930, 232),
                ("J2", "6  J2 (IN), J1 (OUT):\nnoses past the rear edge", "@ct", 540, 215), ("J1", "6  J2 (IN), J1 (OUT):\nnoses past the rear edge", "@ct", 540, 215)])
picture("05-tht-front", "F", "...then solder on the front and trim to 1.5 mm", under=THT_B,
        solder=[(r, None) for r in THT_B],
        labels=[("J1", "Every lead in this picture: cut to 1.5 mm\nor less above the board. The top plate\nsits 1 mm above, with 0.6 mm pockets here", "ct", 0, 150),
                ((-23, -31), "J3 battery +", "rt", -60, 110), ((-25, -31), "J3 battery -", "rt", -150, 50)])
picture("05-check-front", "F", "Check C: battery path, before any battery is plugged in", probes=[
        (-23, -31, "J3 +", "rt", -30, 60), (-14, -34.7, "SW16 middle pin", "lb", 40, -8),
        (-40.006, -20.942, "XIAO BAT +\n(the right-hand hole)", "lt", 60, 60)])
# 7 encoder
picture("07-encoder-front", "F", "Step 7: encoder, pushed in from the front", place=["ENC1"],
        labels=[("ENC1", "Three pins on the left, two on the right,\ntwo wide tabs top and bottom.\nSeat it flat before soldering", "rt", -140, 130)])
picture("07-encoder-back", "B", "...and soldered on the back", under=["ENC1"], solder=[("ENC1", None)],
        fitted=SMD + ["U1"] + KEYS + THT_B,
        labels=[("ENC1", "Seven joints. The two tabs take\nmore heat than the pins", "lt", 120, 150)])
# 8 display
picture("08-display-front", "F", "Step 8: display on J4 or J5", place=["J4", "J5"],
        labels=[((-60, -19.5), "J4, rear to front:\nGND VCC SCL SDA", "@lt", 40, 330),
                ((-56.3, -19.5), "J5, rear to front: SDA SCL VCC GND.\nUse the header whose labels match your module.\nThe screen end points right, towards the encoder", "@lt", 330, 175)])
picture("08-display-back", "B", "...and soldered on the back", under=["J4"], solder=[("J4", None)],
        fitted=SMD + ["U1"] + KEYS + THT_B,
        labels=[("J4", "Four joints (shown for J4;\nJ5 is the row 3.7 mm to its left here)", "rt", -60, 150)])
