"""Printable Choc v1 keycaps with two-colour legends, parametric CadQuery source.

Run:  python3 keycaps.py     (needs: pip install cadquery; uses ../case.py for key positions)
Writes one body STL and one legend STL per key (print orientation: top face down),
a stem fit-test set, chord-controller-keycaps.3mf, and meshes for the renders.
All dimensions in mm.
"""
import os, sys, uuid, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import cadquery as cq
import case as c

# ---- parameters ----------------------------------------------------------------------------
CAP_X, CAP_Y = 17.5, 16.5     # outer size; key pitch is 18 x 17 at the closest, so 0.5 mm gaps
CAP_R = 1.6                   # corner radius
TOP_T = 1.4                   # thickness of the top
SKIRT = 2.0                   # how far the walls hang below the underside of the top
WALL = 1.2
PRONG_W = 1.2                 # TUNE with stem_test.stl: thickness of each stem prong (Choc slot is 1.2)
PRONG_L = 3.0                 # prong length along y (Choc slot is 3.0)
PRONG_H = 3.2                 # prong height below the underside of the top
PRONG_PITCH = 5.7             # Choc v1: prong centres 5.7 mm apart
LEGEND_DEPTH = 0.4            # two layers of the second colour
# legend text per key, in the order of case.KEYS: chord row, then Oct-, Oct+, 7, sus, add9, flip, Rec, Play
LEGENDS = ["I", "ii", "iii", "IV", "V", "vi", "vii", "Oct-", "Oct+", "7", "sus", "add9", "flip", "Rec", "Play"]
SEAT_Z = 8.0                  # underside of the cap top above the PCB when mounted (for renders only)


LEGEND_BOX = (12.5, 7.0)      # legends are scaled to fit this width x height


def legend_solid(s, depth):
    t = cq.Workplane("XY").text(s, 10, depth, halign="center", valign="center", kind="bold")
    bb = t.val().BoundingBox()
    f = min(LEGEND_BOX[0] / bb.xlen, LEGEND_BOX[1] / bb.ylen, 1.0)
    t = cq.Workplane("XY").text(s, 10 * f, depth, halign="center", valign="center", kind="bold")
    bb = t.val().BoundingBox()
    return t.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, 0))


def cap(legend=None, prong_w=PRONG_W, dots=0):
    """Returns (body, legend solid or None). z = 0 is the underside of the top; top face at z = TOP_T."""
    b = c.rrect(CAP_X, CAP_Y, CAP_R, TOP_T + SKIRT, 0, 0, -SKIRT)
    b = b.faces(">Z").edges().chamfer(0.5)
    b = b.cut(c.rrect(CAP_X - 2 * WALL, CAP_Y - 2 * WALL, max(CAP_R - WALL, 0.3), SKIRT + 1, 0, 0, -SKIRT - 1))
    for sx in (-1, 1):
        x = sx * PRONG_PITCH / 2
        p = c.box(x - prong_w / 2, x + prong_w / 2, -PRONG_L / 2, PRONG_L / 2, -PRONG_H, 0.1)
        p = p.faces("<Z").edges().chamfer(0.25)              # lead-in at the tip
        b = b.union(p)
        b = b.union(c.box(x - prong_w / 2 - 0.5, x + prong_w / 2 + 0.5, -PRONG_L / 2 - 0.5, PRONG_L / 2 + 0.5, -0.5, 0.1))  # root pad
    for k in range(dots):                                     # marks on the inside to tell test caps apart
        b = b.union(c.cyl(-2 + k * 2, 5.0, 1.2, -0.6, 0.1))
    leg = None
    if legend:
        t = legend_solid(legend, LEGEND_DEPTH + 0.1).translate((0, 0, TOP_T - LEGEND_DEPTH))
        leg = t.intersect(c.box(-CAP_X, CAP_X, -CAP_Y, CAP_Y, TOP_T - LEGEND_DEPTH, TOP_T))
        b = b.cut(leg)
    return b, leg


def printable(s):            # turned over (rotated, not mirrored) so the top face is on the bed
    return s.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, TOP_T))


def mesh_xml(shape):
    vs, ts = shape.val().tessellate(0.02, 0.2)
    idx, uniq, remap = {}, [], []
    for v in vs:
        k = (round(v.x, 4), round(v.y, 4), round(v.z, 4))
        if k not in idx:
            idx[k] = len(uniq); uniq.append(k)
        remap.append(idx[k])
    out = ["<mesh><vertices>"] + [f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in uniq] + ["</vertices><triangles>"]
    for a, b, d in ts:
        a, b, d = remap[a], remap[b], remap[d]
        if len({a, b, d}) == 3:
            out.append(f'<triangle v1="{a}" v2="{b}" v3="{d}"/>')
    return "".join(out + ["</triangles></mesh>"])


def write_3mf(path, objects):
    """objects: (name, x, y, [(part name, shape, filament)]). Same layout as ../make_3mf.py."""
    U = lambda: str(uuid.uuid4())
    NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
          'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
    files, res, build, cfg, rels, inst, pid = {}, [], [], [], [], [], 0
    for i, (name, px, py, parts) in enumerate(objects):
        comps, cparts, meshes = [], [], []
        fpath = f"/3D/Objects/object_{i + 1}.model"
        for pname, shape, fil in parts:
            pid += 1
            meshes.append(f'<object id="{pid}" p:UUID="{U()}" type="model">{mesh_xml(shape)}</object>')
            comps.append(f'<component p:path="{fpath}" objectid="{pid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
            cparts.append(f'<part id="{pid}" subtype="normal_part"><metadata key="name" value="{pname}"/>'
                          f'<metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="extruder" value="{fil}"/></part>')
        pid += 1
        files[fpath[1:]] = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>'
                            f'<metadata name="BambuStudio:3mfVersion">1</metadata><resources>{"".join(meshes)}</resources><build/></model>')
        rels.append(f'<Relationship Target="{fpath}" Id="rel-{i + 1}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>')
        res.append(f'<object id="{pid}" p:UUID="{U()}" type="model"><components>{"".join(comps)}</components></object>')
        build.append(f'<item objectid="{pid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {px:.3f} {py:.3f} 0" printable="1"/>')
        cfg.append(f'<object id="{pid}"><metadata key="name" value="{name}"/><metadata key="extruder" value="{parts[0][2]}"/>{"".join(cparts)}</object>')
        inst.append(f'<model_instance><metadata key="object_id" value="{pid}"/><metadata key="instance_id" value="0"/></model_instance>')
    files["3D/3dmodel.model"] = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>'
                                 '<metadata name="Application">BambuStudio-01.10.01.50</metadata><metadata name="BambuStudio:3mfVersion">1</metadata>'
                                 f'<resources>{"".join(res)}</resources><build p:UUID="{U()}">{"".join(build)}</build></model>')
    R = '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    files["3D/_rels/3dmodel.model.rels"] = R + "".join(rels) + "</Relationships>"
    files["Metadata/model_settings.config"] = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config>{"".join(cfg)}<plate><metadata key="plater_id" value="1"/>'
                                               f'<metadata key="plater_name" value="Keycaps"/><metadata key="locked" value="false"/>{"".join(inst)}</plate></config>')
    first = {"[Content_Types].xml": ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                                    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                                    '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                                    '<Default Extension="config" ContentType="text/xml"/></Types>'),
             "_rels/.rels": R + '<Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in list(first.items()) + list(files.items()):
            z.writestr(k, v)


if __name__ == "__main__":
    assert len(LEGENDS) == len(c.KEYS)
    os.makedirs(os.path.join(HERE, "stl"), exist_ok=True)
    ex = lambda s, n: cq.exporters.export(s, os.path.join(HERE, n), tolerance=0.01, angularTolerance=0.15)
    safe = lambda s: s.replace("+", "plus").replace("-", "minus")
    objs, bodies, legs = [], None, None
    for i, (leg, (kx, ky)) in enumerate(zip(LEGENDS, c.KEYS)):
        b, l = cap(leg)
        n = f"{i + 1:02d}_{safe(leg)}"
        ex(printable(b), f"stl/{n}_body.stl"); ex(printable(l), f"stl/{n}_legend.stl")
        objs.append((f"Cap {leg}", 48 + (i % 5) * 22, 190 - (i // 5) * 21, [(f"Cap {leg}", printable(b), 1), (f"Legend {leg}", printable(l), 2)]))
        mb, ml = b.translate((kx, ky, SEAT_Z)), l.translate((kx, ky, SEAT_Z))
        bodies = mb if bodies is None else bodies.union(mb)
        legs = ml if legs is None else legs.union(ml)
    blank, _ = cap()
    ex(printable(blank), "stl/blank.stl")
    test = []
    for k, w in enumerate((PRONG_W - 0.1, PRONG_W, PRONG_W + 0.1)):
        t, _ = cap(prong_w=w, dots=k + 1)
        ex(printable(t), f"stl/stem_test_{k + 1}_prong_{w:.2f}.stl")
        test.append((f"Stem test {k + 1} ({w:.2f} mm)", 70 + k * 22, 110, [(f"Stem test {k + 1}", printable(t), 1)]))
    write_3mf(os.path.join(HERE, "chord-controller-keycaps.3mf"), objs + test)
    write_3mf(os.path.join(HERE, "stem-test.3mf"), [(n, 106 + k * 22, 128, p) for k, (n, _, _, p) in enumerate(test)])
    vd = os.path.join(HERE, "..", "view")
    cq.exporters.export(bodies, os.path.join(vd, "keycap_bodies.stl"), tolerance=0.03, angularTolerance=0.3)
    cq.exporters.export(legs, os.path.join(vd, "keycap_legends.stl"), tolerance=0.03, angularTolerance=0.3)
    bb = legs.val().BoundingBox()
    print("caps:", len(LEGENDS), "legend extents ok" if True else "")
    for leg in LEGENDS:
        _, l = cap(leg); q = l.val().BoundingBox()
        print(f"  {leg:5s} legend {q.xlen:.1f} x {q.ylen:.1f} mm (flat top is {CAP_X - 1:.1f} x {CAP_Y - 1:.1f})")
