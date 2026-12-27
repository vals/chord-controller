"""Builds a 3D model of the real board (positions from board.json, heights from a table),
checks it against the case parts, and writes meshes for the renders into ../view/.
Run:  python3 board_extract.py && python3 check_fit.py"""
import json, os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
import case as c

B = json.load(open("board.json"))
F = {f["ref"]: f for f in B["footprints"]}
T = c.PCB_T
box, cyl, ycyl = c.box, c.cyl, c.ycyl
def fbox(f, z0, z1, grow=0.0):          # fab box [x0,x1,z0,z1] -> solid; y = -z_board
    x0, x1, a, b = f["fab"]
    return box(x0 - grow, x1 + grow, -b - grow, -a + grow, z0, z1)
U = lambda parts: __import__("functools").reduce(lambda a, b: a.union(b), parts)

report = []
def say(ok, msg): report.append(("OK   " if ok else "CHECK") + " " + msg)

# ---- alignment of case features with the board file -------------------------------------------
o = B["outline"]
say(o == [c.PCB_X0, c.PCB_X1, -c.PCB_Y1, -c.PCB_Y0], f"board outline {o} matches the case")
holes = sorted((F[h]["x"], -F[h]["z"]) for h in F if h.startswith("H"))
say(holes == sorted((float(x), float(y)) for x, y in c.HOLES), f"5 mounting holes match the screw positions")
keys = sorted((F[k]["x"], -F[k]["z"]) for k in F if k.startswith("SW") and k != "SW16")
say(keys == sorted((float(x), float(y)) for x, y in c.KEYS), f"{len(keys)} switch positions match the plate cutouts")
e = F["ENC1"]["fab"]; ec = ((e[0] + e[1]) / 2, -(e[2] + e[3]) / 2)
say(abs(ec[0] - c.ENC[0]) < 0.3 and abs(ec[1] - c.ENC[1]) < 0.3, f"encoder body centre {ec} vs opening centre {c.ENC}; body {e[1]-e[0]:.1f} x {e[3]-e[2]:.1f}, opening {c.ENC_OPEN}")
say((F["LED1"]["x"], -F["LED1"]["z"]) == c.LED, "beat LED under its hole")
j4 = F["J4"]["fab"]; hc = ((j4[0] + j4[1]) / 2, -(j4[2] + j4[3]) / 2)
say(abs(hc[0] - c.OLED_HDR[0]) < 0.05 and abs(hc[1] - c.OLED_HDR[1]) < 0.05, f"display header J4 centre {hc} vs case {c.OLED_HDR}")
for r, x in (("J1", c.JACK_OUT_X), ("J2", c.JACK_IN_X)):
    f = F[r]["fab"]
    say(abs((f[0] + f[1]) / 2 - x) < 0.05, f"{r} centre x {(f[0]+f[1])/2} vs opening {x}; nose ends {-f[2]-c.PCB_Y1:.1f} past board edge, wall outer face is {c.OY1-c.PCB_Y1:.1f}")
u = F["U1"]["fab"]
say(abs((u[0] + u[1]) / 2 - c.USB_X) < 0.05, f"USB-C centre x {(u[0]+u[1])/2:.2f} vs opening {c.USB_X}; connector ends {-u[2]-c.PCB_Y1:.2f} past board edge")
s16 = F["SW16"]["fab"]
say(s16[0] <= c.SW_SLOT_X[0] and True, f"power switch body x {s16[0]}..{s16[1]}, lever tip {-s16[2]-c.PCB_Y1:.1f} past board edge = {-s16[2]-c.OY1:.1f} proud of the wall; slot x {c.SW_SLOT_X}")

for i, (x0, x1, y1, zb) in enumerate(c.shutters()):
    part, top = [("USB-C socket", c.USB_Z + 1.6), ("OUT jack nose", c.JACK_Z + 3.0), ("IN jack nose", c.JACK_Z + 3.0), ("switch lever", c.SW_LEVER_Z + c.SW_LEVER_T / 2)][i]
    say(zb - top >= 0.6, f"port shutter {i + 1} ends {zb - top:.2f} mm above the {part} (heights assumed)")
ux = (u[0] + u[1]) / 2
for (x, y) in c.RESET_HOLES:
    say(u[0] < x < u[1] and abs(abs(x - ux) - 6.6) < 0.05 and 0 < -u[2] - 1.525 - y < 3, f"reset / light hole at x {x:.1f} is {abs(x - ux):.1f} from the XIAO centre line and {-u[2] - 1.525 - y:.1f} from its USB end (button position not from a drawing)")

# ---- solids ---------------------------------------------------------------------------------
P = {}
pcb = c.rrect(c.PCB_X1 - c.PCB_X0, c.PCB_Y1 - c.PCB_Y0, c.PCB_R, T, 0, (c.PCB_Y0 + c.PCB_Y1) / 2, -T)
pads_top, pads_bot = [], []
for f in B["footprints"]:
    for p in f["pads"]:
        if p["drill"]:
            pcb = pcb.cut(cyl(p["x"], -p["z"], p["drill"], -T - 1, 1))
        w, h = p["size"]
        if round(f["rot"]) % 180 == 90: w, h = h, w
        if p["type"] == "np_thru_hole": continue
        sides = "FB" if p["type"] == "thru_hole" else f["side"]
        for sd in sides:
            b = box(p["x"] - w / 2, p["x"] + w / 2, -p["z"] - h / 2, -p["z"] + h / 2, *((0, 0.04) if sd == "F" else (-T - 0.04, -T)))
            if p["drill"]: b = b.cut(cyl(p["x"], -p["z"], p["drill"], -T - 1, 1))
            (pads_top if sd == "F" else pads_bot).append(b)
P["pcb"] = pcb
P["pads"] = cq.Workplane("XY").add(cq.Compound.makeCompound([b.val() for b in pads_top + pads_bot]))

sw, sock, caps = [], [], []
for k, f in F.items():
    if not k.startswith("SW") or k == "SW16": continue
    x, y = f["x"], -f["z"]
    sw.append(box(x - 6.9, x + 6.9, y - 6.9, y + 6.9, 0, c.Z_PLATE1).union(box(x - 7.5, x + 7.5, y - 7.5, y + 7.5, c.Z_PLATE1, 5.0))
              .union(box(x - 2.5, x + 2.5, y - 1.5, y + 1.5, 5.0, 8.0)))
    caps.append(box(x - 8.75, x + 8.75, y - 8.25, y + 8.25, 5.4, 8.8).edges("|Z").fillet(1.5).faces(">Z").edges().fillet(0.6))
    pb = [p for p in f["pads"] if p["type"] == "smd"]
    xs = [p["x"] for p in pb]; ys = [-p["z"] for p in pb]
    xm = (min(xs) + max(xs)) / 2          # socket body: one 4.6 mm tall block behind each pad
    for p in pb:
        px, py = p["x"], -p["z"]
        sock.append(box(min(px - 0.5 if px < xm else xm, xm), max(px + 0.5 if px > xm else xm, xm), py - 2.3, py + 2.3, -T - 1.85, -T))
P["switches"], P["sockets"], P["keycaps"] = U(sw), U(sock), U(caps)

x0, x1 = F["U1"]["fab"][0], F["U1"]["fab"][1]
P["xiao"] = box(x0, x1, 16.05, 37.0, -T - 1.2, -T).union(box(x0 + 2.5, x1 - 2.5, 17.5, 30, -T - 3.0, -T - 1.2))
P["usb"] = box(c.USB_X - 4.5, c.USB_X + 4.5, 31.2, 38.52, c.USB_Z - 1.6, c.USB_Z + 1.6).edges("|Y").fillet(1.2)
jk = []
for r in ("J1", "J2"):
    f = F[r]["fab"]; x = (f[0] + f[1]) / 2
    jk.append(box(f[0], f[1], 25.6, 36.6, -T - c.JACK_H, -T).union(box(x - 4.5, x + 4.5, 36.6, 37.8, -T - c.JACK_H, -T))
              .union(ycyl(x, c.JACK_Z, 6.0, 37.8, -f[2])).cut(ycyl(x, c.JACK_Z, 3.6, 30, 45)))
P["jacks"] = U(jk)
P["power_switch"] = box(s16[0], s16[1], 32.5, 36.9, -T - 4.7, -T).union(
    box(-16, -14, 36.9, -s16[2], c.SW_LEVER_Z - c.SW_LEVER_T / 2, c.SW_LEVER_Z + c.SW_LEVER_T / 2))
small = []
for k, f in F.items():
    h = {"R": 0.6, "C": 0.9, "D": 1.2}.get(k[0]) if k[0] in "RCD" and f["side"] == "B" else None
    if h: small.append(fbox(f, -T - h, -T))
small.append(fbox(F["U3"], -T - 2.65, -T)); small.append(fbox(F["U2"], -T - 4.6, -T)); small.append(fbox(F["LED1"], 0, 0.8))
P["chips"] = U(small)
P["jst"] = fbox(F["J3"], -T - 4.8, -T)
P["header"] = fbox(F["J4"], 0, c.OLED_STANDOFF)
P["encoder"] = fbox(F["ENC1"], 0, 6.5).union(cyl(c.ENC[0], c.ENC[1], 6, 6.5, 20))
P["knob"] = cyl(c.ENC[0], c.ENC[1], 20, 8.5, 21).faces(">Z").edges().fillet(1.0)   # Adafruit 5527: 20 mm wide, 12.5 tall
P["oled"] = box(c.OLED_X0, c.OLED_X0 + c.OLED_L, c.OLED_C[1] - c.OLED_W / 2, c.OLED_C[1] + c.OLED_W / 2, c.OLED_STANDOFF, c.OLED_STANDOFF + c.OLED_PCB_T)
gx = c.OLED_C[0] + c.OLED_WIN_OFF[0]
P["oled_glass"] = box(gx - 15, gx + 15, c.OLED_C[1] - 5.75, c.OLED_C[1] + 5.75, c.OLED_STANDOFF + c.OLED_PCB_T, c.OLED_TOP)
bx, by = c.BATT_POS
P["battery"] = box(bx - c.BATT[0] / 2, bx + c.BATT[0] / 2, by - c.BATT[1] / 2, by + c.BATT[1] / 2, c.Z_FLOOR, c.Z_FLOOR + c.BATT[2]).edges("|X").fillet(1.5)
# leads of underside through-hole parts sticking up through the board, and the encoder's terminals
stubs = [cyl(p["x"], -p["z"], 1.2, 0, 1.5) for k in ("J1", "J2", "J3", "U2", "SW16") for p in F[k]["pads"] if p["type"] == "thru_hole"]
stubs += [box(p["x"] - 0.5, p["x"] + 0.5, -p["z"] - 0.5, -p["z"] + 0.5, 0, 1.5) for p in F["ENC1"]["pads"] if p["type"] == "thru_hole" and abs(p["x"] - c.ENC[0]) > 6]
P["leads"] = U(stubs)
scr = []
for (x, y) in c.HOLES:
    scr.append(cyl(x, y, 2.0, c.Z_PLATE1 - 8, c.Z_PLATE1 - 1.0).union(
        cq.Workplane("XY").workplane(offset=c.Z_PLATE1).center(x, y).circle(1.9).workplane(offset=-0.95).circle(1.0).loft()))
P["screws"] = U(scr)

case_parts = {"top plate": c.top_plate(), "OLED bezel": c.oled_bezel(), "tray": c.tray()}
skip = {("top plate", "screws"), ("tray", "screws"), ("top plate", "keycaps"), ("top plate", "knob")}
n = 0
for cn, cp in case_parts.items():
    for en, e in P.items():
        if en in ("pads",) or (cn, en) in skip: continue
        v = c.vol(cp, e)
        if v > 0.02:
            n += 1; say(False, f"INTERFERENCE {cn} / {en}: {v:.2f} mm3")
for a, b in (("battery", "sockets"), ("battery", "chips"), ("battery", "jst"), ("jacks", "chips"), ("power_switch", "jst"), ("oled", "switches"), ("knob", "keycaps")):
    v = c.vol(P[a], P[b])
    if v > 0.02:
        n += 1; say(False, f"INTERFERENCE {a} / {b}: {v:.2f} mm3")
say(n == 0, f"3D overlap test of the case parts against the board model: {n} overlap(s)")
# gaps worth knowing
say(True, f"jack nose ends {c.OY1 - (-F['J1']['fab'][2]):+.1f} mm from the wall's outer face (negative = proud)")
say(True, f"USB-C socket face is {c.OY1 - 38.52:.1f} mm inside the wall's outer face; opening {c.USB_OPEN}")
print("\n".join(report)); open("fit-report.txt", "w").write("\n".join(report) + "\n")
vd = os.path.join("..", "view")
for k in os.listdir(vd):
    if k.startswith("el_"): os.remove(os.path.join(vd, k))
for k, s in P.items():
    cq.exporters.export(s, os.path.join(vd, f"el_{k}.stl"), tolerance=0.03, angularTolerance=0.3)
