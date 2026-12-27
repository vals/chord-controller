"""Reads the real KiCad board file and writes board.json: every footprint's side, position and
outline box (from its Fab-layer drawing), plus holes, in board-centre coordinates
(x right, z towards the front; KiCad minus (150, 100))."""
import sys, json, math, re
PCB = sys.argv[1] if len(sys.argv) > 1 else "../../kicad/chord-controller.kicad_pcb"
def parse(text):
    tok = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+'); stack = [[]]
    for m in tok.finditer(text):
        t = m.group()
        if t == '(': stack.append([])
        elif t == ')': l = stack.pop(); stack[-1].append(l)
        else: stack[-1].append(t)
    return stack[0][0]
kids = lambda n, name: [k for k in n if isinstance(k, list) and k and k[0] == name]
first = lambda n, name: (kids(n, name) or [None])[0]
s = lambda v: v.strip('"')
tree = parse(open(PCB).read())
out = []
for fp in kids(tree, "footprint"):
    at = first(fp, "at"); ax, ay = float(at[1]), float(at[2]); rot = float(at[3]) if len(at) > 3 else 0.0
    r = math.radians(rot); c, sn = math.cos(r), math.sin(r)
    g = lambda lx, ly: (ax + lx * c + ly * sn - 150.0, ay - lx * sn + ly * c - 100.0)
    ref = ""
    for t in kids(fp, "fp_text"):
        if t[1] == "reference": ref = s(t[2])
    for t in kids(fp, "property"):
        if s(t[1]) == "Reference": ref = s(t[2])
    pts = {"fab": [], "crt": []}
    for kind in ("fp_line", "fp_rect", "fp_circle", "fp_arc", "fp_poly"):
        for e in kids(fp, kind):
            lay = s(first(e, "layer")[1])
            key = "fab" if lay.endswith(".Fab") else "crt" if lay.endswith(".CrtYd") else None
            if not key: continue
            if kind == "fp_circle":
                cx, cy = map(float, first(e, "center")[1:3]); ex, ey = map(float, first(e, "end")[1:3])
                rad = math.hypot(ex - cx, ey - cy)
                pts[key] += [g(cx - rad, cy - rad), g(cx + rad, cy + rad), g(cx - rad, cy + rad), g(cx + rad, cy - rad)]
            elif kind == "fp_rect":
                x0, y0 = map(float, first(e, "start")[1:3]); x1, y1 = map(float, first(e, "end")[1:3])
                pts[key] += [g(x0, y0), g(x1, y1), g(x0, y1), g(x1, y0)]
            elif kind == "fp_poly":
                pts[key] += [g(float(p[1]), float(p[2])) for p in kids(first(e, "pts"), "xy")]
            else:
                for nm in ("start", "mid", "end"):
                    p = first(e, nm)
                    if p: pts[key].append(g(float(p[1]), float(p[2])))
    pads = []
    for p in kids(fp, "pad"):
        pa = first(p, "at"); sz = first(p, "size"); dr = first(p, "drill")
        x, z = g(float(pa[1]), float(pa[2]))
        d = None
        if dr: d = max(float(v) for v in dr[1:] if re.match(r"^[\d.]+$", str(v))) if any(re.match(r"^[\d.]+$", str(v)) for v in dr[1:]) else None
        pads.append({"n": s(p[1]), "type": p[2], "x": round(x, 3), "z": round(z, 3), "drill": d,
                     "size": [float(sz[1]), float(sz[2])]})
    box = lambda P: [round(min(p[0] for p in P), 3), round(max(p[0] for p in P), 3),
                     round(min(p[1] for p in P), 3), round(max(p[1] for p in P), 3)] if P else None
    out.append({"ref": ref, "fp": s(fp[1]), "side": "B" if s(first(fp, "layer")[1]).startswith("B") else "F",
                "x": round(ax - 150, 3), "z": round(ay - 100, 3), "rot": rot,
                "fab": box(pts["fab"]), "crt": box(pts["crt"]), "pads": pads})
edge = []
for kind in ("gr_line", "gr_arc", "gr_rect"):
    for e in kids(tree, kind):
        if s(first(e, "layer")[1]) == "Edge.Cuts":
            for nm in ("start", "mid", "end"):
                p = first(e, nm)
                if p: edge.append((float(p[1]) - 150, float(p[2]) - 100))
json.dump({"outline": [min(p[0] for p in edge), max(p[0] for p in edge), min(p[1] for p in edge), max(p[1] for p in edge)],
           "footprints": out}, open("board.json", "w"), indent=1)
if __name__ == "__main__":
    print("outline", [round(v, 2) for v in json.load(open("board.json"))["outline"]])
    for f in sorted(out, key=lambda f: f["ref"]):
        print(f["ref"].ljust(6), f["side"], f["fp"].split(":")[-1][:34].ljust(34), "at", f["x"], f["z"], "fab", f["fab"])
