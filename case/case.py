"""Chord controller case, parametric CadQuery source.

Run:  python3 case.py          (needs: pip install cadquery)
Writes STL and STEP files next to this script and prints a fit check.

Coordinates: x to the right, y to the REAR (y = -z of the KiCad board
coordinates in kicad/generator/build_pcb.py), z up. z = 0 is the PCB top face.
All dimensions in mm.
"""
import os
import cadquery as cq

# ----------------------------------------------------------------------------
# Parameters. "MEASURE" marks values to check on the real part before printing.
# ----------------------------------------------------------------------------
# Board (from kicad/README.md "Mechanical reference for the case", rev 0.3)
PCB_X0, PCB_X1 = -68.0, 68.0
PCB_Y0, PCB_Y1 = -33.0, 37.0          # front, rear
PCB_R = 3.0
PCB_T = 1.6
HOLES = [(-66, 35), (66, 35), (-66, -31), (66, -31), (-18, -4)]   # M2 mounting holes
KEYS = [(-54 + i * 18, -23) for i in range(7)] + \
       [(-54, -4), (-36, -4), (0, -4), (18, -4), (36, -4), (54, -4), (8, 16.5), (26, 16.5)]
ENC = (56, 16.5)
LED = (-4, 24)
OLED_HDR = (-60.0, 19.5)              # centre of the header the display is soldered to: J4 at x = -60.0, J5 at x = -56.3
USB_X, SW_X, JACK_OUT_X, JACK_IN_X = -41, -14, 14, 32

# Shell
CLR = 0.5            # gap between PCB edge and tray wall
WALL = 2.0
FLOOR = 2.0
PLATE_T = 1.2        # Choc v1 plate thickness (1.2 to 1.3)
PLATE_GAP = 1.0      # PCB top to plate underside (plate top is 2.2 above PCB: fixed by Choc v1)
KEY_CUT = 13.9       # Choc cutout, nominal 13.8. Tune with plate_test.stl
DEPTH = 8.9          # PCB underside to tray floor: sockets 1.85 + foam 1.5 + battery 5.5

# Fasteners: M2 x 8 countersunk screws from the top into heat-set inserts in the tray posts
SCREW_D = 2.3
CSK_D = 4.2          # countersink diameter at the top face
INSERT_D = 3.2       # MEASURE: hole for your M2 heat-set insert (usually 3.2 for a 3.5 mm insert)
INSERT_DEPTH = 5.0
POST_D = 6.5

# Encoder (EC11 / PEC11 body comes up through the plate)
ENC_OPEN = (13.2, 13.8)   # MEASURE: x, y opening for the encoder body

# OLED, 0.91" 128x32 module lying flat on a 4-pin header at its left end
OLED_L, OLED_W = 38.0, 12.0   # MEASURE: module PCB length, width (Waveshare: 36 x 12.5)
OLED_HDR_INSET = 1.6          # MEASURE: header centre line to the module's left edge
OLED_STANDOFF = 2.5           # MEASURE: PCB top to module underside (2.5 = header plastic)
OLED_PCB_T = 1.2              # MEASURE
OLED_GLASS_T = 1.6            # MEASURE: glass (and header pin stubs) above the module PCB
OLED_WIN = (24.0, 7.0)        # window size
OLED_WIN_OFF = (1.5, 0.0)     # MEASURE: window centre relative to module centre (x toward the right, y to the rear).
                              # Guess: the 30 mm glass starts after the header, and the lit area is centred on the glass
BEZEL_WALL, BEZEL_ROOF, BEZEL_CLR = 1.2, 1.0, 0.4

# Rear ports (heights are z of the port centre; all parts hang under the PCB)
USB_Z = -4.3                  # MEASURE: USB-C centre below PCB top (PCB 1.6 + XIAO board ~1.1 + half connector 1.6)
USB_OPEN = (13.0, 7.5)        # big enough for a cable's plastic overmold
JACK_H = 5.0                  # MEASURE: SJ1-3523N body height below the board (not in the datasheet text; 5 to 6)
JACK_Z = -PCB_T - JACK_H / 2  # MEASURE: plug axis, assumed at half the body height
JACK_D = 7.0                  # hole for the 6 mm nose, which ends 0.1 mm proud of the wall
JACK_NECK = (9.0, 0.8)        # neck width, and how far it reaches past the board edge
SW_LEVER_Z = -PCB_T - 2.35    # MEASURE: OS102011MA1QN1 lever centre (assumed half the 4.7 mm body)
SW_LEVER_T = 2.0              # MEASURE: lever thickness (1.5 to 2 assumed)
SW_SLOT_X = (-16.5, -11.5)    # lever 2 mm wide, centre at x = -15 or -13; tip is 3.9 mm past the board edge
SW_RECESS = (22.0, 0.8)       # width and depth of the shallow finger scoop around the lever

# Battery (flat on the tray floor under the keys, to the right of the centre post)
BATT = (62.0, 35.0, 5.5)      # MEASURE: length x, width y, thickness
BATT_POS = (18.5, -14.25)     # pocket centre
BATT_CLR = 0.6
RIB_H, RIB_T = 3.0, 1.2

FOOT_D, FOOT_DEPTH = 8.5, 0.6
FEET = [(-58, -27), (58, -27), (-58, 29), (58, 29)]
LABEL_H = 0.5        # relief of the rear OUT / IN labels (raised)
RESET_HOLES = [(USB_X - 6.6, 35.1), (USB_X + 6.6, 35.1)]   # MEASURE: paperclip holes in the floor under the XIAO's
                     # reset button and charge light, which sit either side of the USB-C socket about 2 mm from the
                     # board's end. Positions are from photos of the XIAO, not from a drawing. Set to [] to leave them out
RESET_D = 2.6
SHUT_CLR = 0.25      # side gap between a port shutter (on the plate) and its notch in the tray wall
SHUT_GAP = 0.7       # air between a shutter and the jack nose / switch lever under it
TEST_Y = 29.5        # the fit-test strips are the case behind this line
TOP_LABEL_DEPTH = 0.2   # one layer, so the plate stays 0.4 mm thick where a label sits over a relief pocket

# Relief pockets in the plate underside, over the solder joints of through-hole parts that sit
# under the board (their leads stick up through it) and over the encoder's terminals.
# (x0, x1, y0, y1), from the pad positions in the board file plus 0.6 mm.
RELIEF_DEPTH = 0.6            # leaves 0.6 mm of plate; gives 1.6 mm above the board. Trim leads to 1.5 mm
RELIEFS = [(7.2, 20.8, 26.5, 35.1), (25.2, 38.8, 26.5, 35.1),      # jacks J1, J2
           (39.8, 50.2, 26.6, 34.4),                                # optocoupler U2
           (-26.5, -21.5, 29.5, 32.5),                              # battery socket J3
           (-20.4, -7.6, 32.4, 37.0),                               # power switch SW16
           (47.3, 49.7, 10.0, 23.0), (61.8, 64.2, 10.0, 23.0)]      # encoder terminals. MEASURE their height

# ----------------------------------------------------------------------------
# Derived
# ----------------------------------------------------------------------------
IX0, IX1 = PCB_X0 - CLR, PCB_X1 + CLR
IY0, IY1 = PCB_Y0 - CLR, PCB_Y1 + CLR
OX0, OX1, OY0, OY1 = IX0 - WALL, IX1 + WALL, IY0 - WALL, IY1 + WALL
CX, CY = (OX0 + OX1) / 2, (OY0 + OY1) / 2
OUT_L, OUT_W = OX1 - OX0, OY1 - OY0
R_IN, R_OUT = PCB_R + CLR, PCB_R + CLR + WALL
Z_PLATE0, Z_PLATE1 = PLATE_GAP, PLATE_GAP + PLATE_T
Z_PCB_BOT = -PCB_T
Z_FLOOR = Z_PCB_BOT - DEPTH
Z_BOT = Z_FLOOR - FLOOR
OLED_X0 = OLED_HDR[0] - OLED_HDR_INSET
OLED_C = (OLED_X0 + OLED_L / 2, OLED_HDR[1])
OLED_TOP = OLED_STANDOFF + OLED_PCB_T + OLED_GLASS_T
BEZ_IN = (OLED_L + 2 * BEZEL_CLR, OLED_W + 2 * BEZEL_CLR)
BEZ_OUT = (BEZ_IN[0] + 2 * BEZEL_WALL, BEZ_IN[1] + 2 * BEZEL_WALL)
BEZ_TOP = OLED_TOP + 0.3 + BEZEL_ROOF
BEZ_LIP = 0.8


def rrect(l, w, r, h, cx=0, cy=0, z=0):
    return (cq.Workplane("XY").workplane(offset=z).center(cx, cy)
            .rect(l, w).extrude(h).edges("|Z").fillet(r))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def ycyl(x, z, d, y0, y1):
    """Cylinder along y."""
    return (cq.Workplane("XZ").workplane(offset=-y1).center(x, z).circle(d / 2).extrude(y1 - y0))


def text3d(s, size, h):
    return cq.Workplane("XY").text(s, size, h, halign="center", valign="center", kind="bold")


# ----------------------------------------------------------------------------
# Top plate
# ----------------------------------------------------------------------------
def shutters():
    """(x0, x1, outer y, bottom z) of the tabs that close the port notches above the parts."""
    out = [(USB_X - USB_OPEN[0] / 2 + SHUT_CLR, USB_X + USB_OPEN[0] / 2 - SHUT_CLR, OY1, USB_Z + USB_OPEN[1] / 2)]
    for x in (JACK_OUT_X, JACK_IN_X):
        out.append((x - JACK_D / 2 + SHUT_CLR, x + JACK_D / 2 - SHUT_CLR, OY1, JACK_Z + 3.0 + SHUT_GAP))
    out.append((SW_SLOT_X[0] - 0.3 + SHUT_CLR, SW_SLOT_X[1] + 0.3 - SHUT_CLR, OY1 - SW_RECESS[1],
                SW_LEVER_Z + SW_LEVER_T / 2 + SHUT_GAP))
    return out


def top_plate():
    p = rrect(OUT_L, OUT_W, R_OUT, PLATE_T, CX, CY, Z_PLATE0)
    p = p.faces(">Z").edges().chamfer(0.4)
    # locating lip that drops inside the tray wall and rests on the PCB edge (left, right, front only)
    lip = rrect(IX1 - IX0 - 0.4, IY1 - IY0 - 0.4, R_IN - 0.2, PLATE_GAP, CX, CY, 0).cut(
        rrect(IX1 - IX0 - 0.4 - 3.2, IY1 - IY0 - 0.4 - 3.2, R_IN - 1.8, PLATE_GAP, CX, CY, 0))
    lip = lip.cut(box(OX0, OX1, 28, OY1, -1, 3))
    p = p.union(lip)
    # stiffening ribs between the key rows
    for y in (-13.5, 6.25):
        p = p.union(box(IX0 + 0.2, IX1 - 0.2, y - 1, y + 1, 0, PLATE_GAP))
    # bosses (spacers) at the mounting holes
    for (x, y) in HOLES:
        p = p.union(cyl(x, y, 5.5, 0, PLATE_GAP))
    # keep the rear corners inside the tray
    p = p.intersect(rrect(OUT_L, OUT_W, R_OUT, 10, CX, CY, 0).cut(
        rrect(OUT_L + 1, OUT_W + 1, R_OUT, PLATE_GAP, CX, CY, 0).cut(
            rrect(IX1 - IX0 - 0.4, IY1 - IY0 - 0.4, R_IN - 0.2, PLATE_GAP, CX, CY, 0))))
    # shutters: tabs under the rear edge that close the top of each port notch in the tray wall
    for (x0, x1, y1, zb) in shutters():
        p = p.union(box(x0, x1, IY1 + 0.2, y1, zb, Z_PLATE0 + 0.1))
    for (x, y) in HOLES:
        p = p.cut(cyl(x, y, SCREW_D, -1, 5))
        csk = (cq.Workplane("XY").workplane(offset=Z_PLATE1).center(x, y)
               .circle(CSK_D / 2).workplane(offset=-(CSK_D - SCREW_D) / 2).circle(SCREW_D / 2).loft())
        p = p.cut(csk)
    for (x, y) in KEYS:
        p = p.cut(box(x - KEY_CUT / 2, x + KEY_CUT / 2, y - KEY_CUT / 2, y + KEY_CUT / 2, -1, 5))
    p = p.cut(box(ENC[0] - ENC_OPEN[0] / 2, ENC[0] + ENC_OPEN[0] / 2,
                  ENC[1] - ENC_OPEN[1] / 2, ENC[1] + ENC_OPEN[1] / 2, -1, 5))
    bo = (BEZ_OUT[0] + 0.4, BEZ_OUT[1] + 0.4)
    p = p.cut(rrect(bo[0], bo[1], 1.0, 6, OLED_C[0], OLED_C[1], -1))
    p = p.cut(cyl(LED[0], LED[1], 2.0, -1, 5))
    for (x0, x1, y0, y1) in RELIEFS:
        p = p.cut(box(x0, x1, y0, y1, -1, Z_PLATE0 + RELIEF_DEPTH))
    # labels on the top face, above the jacks (engraved)
    for s, x in (("OUT", JACK_OUT_X), ("IN", JACK_IN_X)):
        p = p.cut(text3d(s, 3.5, TOP_LABEL_DEPTH + 0.1).translate((x, 33.5, Z_PLATE1 - TOP_LABEL_DEPTH)))
    return p


# ----------------------------------------------------------------------------
# OLED bezel: drops over the module from below the plate, trapped by its lip
# ----------------------------------------------------------------------------
def oled_bezel():
    b = rrect(BEZ_OUT[0], BEZ_OUT[1], 1.0, BEZ_TOP - 0.1, OLED_C[0], OLED_C[1], 0.1)
    b = b.faces(">Z").edges().chamfer(0.5)
    # 45 degree retaining lip under the plate
    lip = (cq.Workplane("XY").workplane(offset=0.1).center(*OLED_C)
           .rect(BEZ_OUT[0] + 2 * BEZ_LIP, BEZ_OUT[1] + 2 * BEZ_LIP)
           .workplane(offset=BEZ_LIP).rect(BEZ_OUT[0], BEZ_OUT[1]).loft())
    b = b.union(lip)
    b = b.cut(box(OLED_C[0] - BEZ_IN[0] / 2, OLED_C[0] + BEZ_IN[0] / 2,
                  OLED_C[1] - BEZ_IN[1] / 2, OLED_C[1] + BEZ_IN[1] / 2, -1, BEZ_TOP - BEZEL_ROOF))
    wx, wy = OLED_C[0] + OLED_WIN_OFF[0], OLED_C[1] + OLED_WIN_OFF[1]
    b = b.cut(box(wx - OLED_WIN[0] / 2, wx + OLED_WIN[0] / 2, wy - OLED_WIN[1] / 2, wy + OLED_WIN[1] / 2, 0, 20))
    return b


# ----------------------------------------------------------------------------
# Bottom tray
# ----------------------------------------------------------------------------
def tray():
    t = rrect(OUT_L, OUT_W, R_OUT, Z_PLATE0 - Z_BOT, CX, CY, Z_BOT)
    t = t.faces("<Z").edges().chamfer(0.6)
    t = t.cut(rrect(IX1 - IX0, IY1 - IY0, R_IN, 30, CX, CY, Z_FLOOR))
    # posts with heat-set insert holes; the PCB rests on them
    for (x, y) in HOLES:
        t = t.union(cyl(x, y, POST_D, Z_FLOOR - 0.1, Z_PCB_BOT))
    # battery pocket ribs, open at the left end for the lead
    bx, by = BATT_POS
    hl, hw = BATT[0] / 2 + BATT_CLR, BATT[1] / 2 + BATT_CLR
    ring = box(bx - hl - RIB_T, bx + hl + RIB_T, by - hw - RIB_T, by + hw + RIB_T, Z_FLOOR - 0.1, Z_FLOOR + RIB_H)
    ring = ring.cut(box(bx - hl, bx + hl, by - hw, by + hw, Z_FLOOR - 1, Z_FLOOR + 10))
    ring = ring.cut(box(bx - hl - 5, bx - hl + 0.1, by - 8, by + 8, Z_FLOOR, Z_FLOOR + 10))
    ring = ring.intersect(box(IX0, IX1, IY0, IY1, Z_BOT, 0))
    t = t.union(ring)
    for (x, y) in HOLES:
        t = t.cut(cyl(x, y, INSERT_D, Z_PCB_BOT - INSERT_DEPTH, 1))
    # rear ports: U-notches open to the top so board and plate lift straight out
    ya, yb = IY1 - 1, OY1 + 1
    usb = (cq.Workplane("XZ").workplane(offset=-yb).center(USB_X, USB_Z)
           .rect(USB_OPEN[0], USB_OPEN[1]).extrude(yb - ya).edges("|Y").fillet(2.0))
    t = t.cut(usb).cut(box(USB_X - USB_OPEN[0] / 2, USB_X + USB_OPEN[0] / 2, ya, yb, USB_Z, 5))
    for x in (JACK_OUT_X, JACK_IN_X):
        t = t.cut(ycyl(x, JACK_Z, JACK_D, ya, yb)).cut(box(x - JACK_D / 2, x + JACK_D / 2, ya, yb, JACK_Z, 5))
        # pocket on the inside of the wall for the jack's neck
        nw = JACK_NECK[0] / 2 + 0.4
        t = t.cut(box(x - nw, x + nw, ya, PCB_Y1 + JACK_NECK[1] + 0.4, Z_PCB_BOT - JACK_H - 1.5, 5))
    sz0 = SW_LEVER_Z - SW_LEVER_T / 2 - 0.6
    t = t.cut(box(SW_SLOT_X[0] - 0.3, SW_SLOT_X[1] + 0.3, ya, yb, sz0, 5))
    t = t.cut(box(SW_X - SW_RECESS[0] / 2, SW_X + SW_RECESS[0] / 2, OY1 - SW_RECESS[1], yb, sz0 - 2.5, 5)
              .edges("|Y").fillet(2.0))
    # feet
    for (x, y) in FEET:
        t = t.cut(cyl(x, y, FOOT_D, Z_BOT - 1, Z_BOT + FOOT_DEPTH))
    # paperclip holes under the XIAO's reset button and charge light, countersunk on the outside
    for (x, y) in RESET_HOLES:
        t = t.cut(cyl(x, y, RESET_D, Z_BOT - 1, Z_FLOOR + 1))
        t = t.cut(cq.Workplane("XY").workplane(offset=Z_BOT).center(x, y).circle(RESET_D / 2 + 0.8)
                  .workplane(offset=0.8).circle(RESET_D / 2).loft())
    return t


def tray_labels():
    """Raised OUT / IN on the rear wall, a separate body so it can take its own colour."""
    zt = (JACK_Z - JACK_D / 2 + Z_BOT) / 2
    lab = None
    for s, x in (("OUT", JACK_OUT_X), ("IN", JACK_IN_X)):
        l = (text3d(s, 2.8, LABEL_H).rotate((0, 0, 0), (1, 0, 0), 90)
             .rotate((0, 0, 0), (0, 0, 1), 180).translate((x, OY1, zt)))
        lab = l if lab is None else lab.union(l)
    return lab


def top_labels():
    """Inlay that fills the engraved OUT / IN in the top face, a separate body for a second colour."""
    lab = None
    for s, x in (("OUT", JACK_OUT_X), ("IN", JACK_IN_X)):
        l = text3d(s, 3.5, TOP_LABEL_DEPTH).translate((x, 33.5, Z_PLATE1 - TOP_LABEL_DEPTH))
        lab = l if lab is None else lab.union(l)
    return lab


def plate_test():
    """Three cutouts (-0.1, nominal, +0.1) to tune KEY_CUT on your printer."""
    p = box(0, 60, 0, 22, 0, PLATE_T)
    for i, d in enumerate((-0.1, 0.0, 0.1)):
        c = KEY_CUT + d
        x = 11 + i * 19
        p = p.cut(box(x - c / 2, x + c / 2, 11 - c / 2, 11 + c / 2, -1, 5))
        for k in range(i + 1):   # 1, 2 or 3 notches mark which is which
            p = p.cut(box(x - 3 + k * 2.5, x - 2 + k * 2.5, 0, 1.2, -1, 5))
    return p


def rear_test(part):
    """Rear strip of the tray or plate: a quick print to try the built board against the ports,
    the rear screws and the inserts before printing the whole case."""
    return part.intersect(box(OX0 - 1, OX1 + 1, TEST_Y, OY1 + 2, Z_BOT - 1, 10))


# ----------------------------------------------------------------------------
# Keep-out model of the board and parts, for the fit check and renders
# ----------------------------------------------------------------------------
def electronics():
    parts = {}
    parts["pcb"] = rrect(PCB_X1 - PCB_X0, PCB_Y1 - PCB_Y0, PCB_R, PCB_T, 0, (PCB_Y0 + PCB_Y1) / 2, Z_PCB_BOT)
    sw = None
    for (x, y) in KEYS:
        s = box(x - 6.9, x + 6.9, y - 6.9, y + 6.9, 0, Z_PLATE1).union(box(x - 7.5, x + 7.5, y - 7.5, y + 7.5, Z_PLATE1, Z_PLATE1 + 3.0))
        s = s.union(box(x - 7, x + 7, y - 7, y + 7, Z_PCB_BOT - 1.85, Z_PCB_BOT))
        sw = s if sw is None else sw.union(s)
    parts["switches"] = sw
    parts["xiao"] = box(USB_X - 8.9, USB_X + 8.9, 16, 37, Z_PCB_BOT - 2.6, Z_PCB_BOT).union(
        box(USB_X - 4.5, USB_X + 4.5, 37, 38.5, USB_Z - 1.6, USB_Z + 1.6))
    j = None
    for x in (JACK_OUT_X, JACK_IN_X):
        b = box(x - 6, x + 6, 25.6, 36.6, Z_PCB_BOT - JACK_H, Z_PCB_BOT).union(
            box(x - 4.5, x + 4.5, 36.6, 37.8, Z_PCB_BOT - JACK_H, Z_PCB_BOT)).union(ycyl(x, JACK_Z, 6.0, 37.8, 39.6))
        j = b if j is None else j.union(b)
    parts["jacks"] = j
    parts["power_switch"] = box(SW_X - 4.3, SW_X + 4.3, 32.5, 36.9, Z_PCB_BOT - 4.7, Z_PCB_BOT).union(
        box(SW_X - 2, SW_X + 2, 36.9, 40.9, SW_LEVER_Z - SW_LEVER_T / 2, SW_LEVER_Z + SW_LEVER_T / 2))
    parts["jst"] = box(-27, -19, 24, 33, Z_PCB_BOT - 5.0, Z_PCB_BOT)
    parts["opto"] = box(41, 49, 26, 35, Z_PCB_BOT - 4.6, Z_PCB_BOT)
    parts["expander"] = box(-24, -6, 7.3, 17.7, Z_PCB_BOT - 2.65, Z_PCB_BOT)
    parts["encoder"] = box(ENC[0] - 6.2, ENC[0] + 6.2, ENC[1] - 6.6, ENC[1] + 6.6, 0, 6.5).union(
        cyl(ENC[0], ENC[1], 6, 6.5, 20)).union(box(ENC[0] - 7.5, ENC[0] + 7.5, ENC[1] - 7.5, ENC[1] + 7.5, Z_PCB_BOT - 2.5, Z_PCB_BOT))
    parts["oled"] = box(OLED_X0, OLED_X0 + OLED_L, OLED_C[1] - OLED_W / 2, OLED_C[1] + OLED_W / 2,
                        OLED_STANDOFF, OLED_TOP).union(
        box(OLED_HDR[0] - 1.27, OLED_HDR[0] + 1.27, OLED_HDR[1] - 5.08, OLED_HDR[1] + 5.08, 0, OLED_STANDOFF))
    bx, by = BATT_POS
    parts["battery"] = box(bx - BATT[0] / 2, bx + BATT[0] / 2, by - BATT[1] / 2, by + BATT[1] / 2, Z_FLOOR, Z_FLOOR + BATT[2])
    return parts


def vol(a, b):
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = lambda n: os.path.join(here, n)
    top, bez, tr, test = top_plate(), oled_bezel(), tray(), plate_test()
    tlab, rlab = top_labels(), tray_labels()
    el = electronics()
    print(f"outer size {OUT_L:.1f} x {OUT_W:.1f} x {Z_PLATE1 - Z_BOT:.1f} mm (without feet, keys, knob)")
    print(f"OLED bezel stands {BEZ_TOP - Z_PLATE1:.1f} mm above the top face")
    bad = 0
    for name, part in (("top", top), ("bezel", bez), ("tray", tr)):
        for en, e in el.items():
            v = vol(part, e)
            if v > 0.01:
                bad += 1
                print(f"  INTERFERENCE {name} / {en}: {v:.2f} mm3")
    for a, b, n in ((top, tr, "top/tray"), (top, bez, "top/bezel"), (el["battery"], el["switches"], "battery/sockets")):
        v = vol(a, b)
        if v > 0.01:
            bad += 1
            print(f"  INTERFERENCE {n}: {v:.2f} mm3")
    print("fit check:", "OK, no interference" if not bad else f"{bad} problem(s)")
    # print orientation: plate and bezel turned over (rotated, never mirrored) so the top face is on the bed; tray floor down
    exports = {
        "top_plate": top.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z_PLATE1)),
        "oled_bezel": bez.rotate((0, 0, 0), (1, 0, 0), 180).translate((-OLED_C[0], OLED_C[1], BEZ_TOP)),
        "bottom_tray": tr.union(rlab).translate((0, 0, -Z_BOT)),
        "plate_test": test,
        "rear_test_tray": rear_test(tr).translate((0, 0, -Z_BOT)),
        "rear_test_plate": rear_test(top).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z_PLATE1)),
        # single-colour bodies and their label bodies, same position, for multi-colour printing
        "multicolour/top_plate_body": top.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z_PLATE1)),
        "multicolour/top_plate_labels": tlab.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z_PLATE1)),
        "multicolour/bottom_tray_body": tr.translate((0, 0, -Z_BOT)),
        "multicolour/bottom_tray_labels": rlab.translate((0, 0, -Z_BOT)),
    }
    os.makedirs(out("multicolour"), exist_ok=True)
    for n, s in exports.items():
        cq.exporters.export(s, out(n + ".stl"), tolerance=0.02, angularTolerance=0.2)
        if "/" not in n:
            cq.exporters.export(s, out(n + ".step"))
    # assembled, for viewing and renders only
    os.makedirs(out("view"), exist_ok=True)
    asm = {"top_plate": top, "oled_bezel": bez, "bottom_tray": tr, "labels": tlab.union(rlab)}
    for n, s in asm.items():
        cq.exporters.export(s, out(f"view/{n}.stl"), tolerance=0.05, angularTolerance=0.3)
    print("exported")
