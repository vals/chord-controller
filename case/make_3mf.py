"""Writes chord-controller-case.3mf: all parts and the three test pieces laid out on one 256 mm plate.

Run after case.py:  python3 make_3mf.py
Bambu Studio opens it as geometry only ("invalid config" notice), because the file has no
printer and filament settings; those cannot be written reliably outside Bambu Studio.
Printer, filaments and the label colour are set by hand after opening (see README.md).
"""
import os, uuid, zipfile
import cadquery as cq
import case as c

PLATE = 256.0
STRIDE = PLATE * 1.2          # Bambu Studio lays plates out on this grid
TOL = 0.02


def mesh_xml(shape):
    vs, ts = shape.val().tessellate(TOL, 0.2)
    idx, uniq, remap = {}, [], []
    for v in vs:                       # weld vertices shared between faces
        k = (round(v.x, 4), round(v.y, 4), round(v.z, 4))
        if k not in idx:
            idx[k] = len(uniq)
            uniq.append(k)
        remap.append(idx[k])
    out = ["<mesh><vertices>"]
    out += [f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in uniq]
    out.append("</vertices><triangles>")
    for a, b, d in ts:
        a, b, d = remap[a], remap[b], remap[d]
        if len({a, b, d}) == 3:
            out.append(f'<triangle v1="{a}" v2="{b}" v3="{d}"/>')
    out.append("</triangles></mesh>")
    return "".join(out)


top = c.top_plate().rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, c.Z_PLATE1))
tlab = c.top_labels().rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, c.Z_PLATE1))
bez = c.oled_bezel().rotate((0, 0, 0), (1, 0, 0), 180).translate((-c.OLED_C[0], c.OLED_C[1], c.BEZ_TOP))
tray = c.tray().translate((0, 0, -c.Z_BOT))
rlab = c.tray_labels().translate((0, 0, -c.Z_BOT))
test = c.plate_test().translate((-30, -11, 0))
rt_tray = c.rear_test(c.tray()).translate((0, -(c.TEST_Y + c.OY1) / 2, -c.Z_BOT))
rt_plate = c.rear_test(c.top_plate()).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, (c.TEST_Y + c.OY1) / 2, c.Z_PLATE1))

# (name, plate, x, y on the plate, [(part name, shape, filament)])
objects = [
    ("Top plate", 1, 128, 207, [("Top plate", top, 1), ("Labels OUT IN", tlab, 2)]),
    ("OLED bezel", 1, 85, 30, [("OLED bezel", bez, 2)]),
    ("Switch test strip", 1, 165, 30, [("Switch test strip", test, 1)]),
    ("Rear fit test, tray", 1, 128, 62, [("Rear fit test, tray", rt_tray, 1)]),
    ("Rear fit test, plate", 1, 128, 76, [("Rear fit test, plate", rt_plate, 1)]),
    ("Bottom tray", 1, 128, 122, [("Bottom tray", tray, 1), ("Labels OUT IN", rlab, 2)]),
]

U = lambda: str(uuid.uuid4())
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
      'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
files, res, build, cfg_obj, plates, rels = {}, [], [], [], {}, []
pid = 0
for i, (name, plate, px, py, parts) in enumerate(objects):
    comps, cfg_parts, meshes = [], [], []
    path = f"/3D/Objects/object_{i + 1}.model"
    for pname, shape, fil in parts:
        pid += 1
        meshes.append(f'<object id="{pid}" p:UUID="{U()}" type="model">{mesh_xml(shape)}</object>')
        comps.append(f'<component p:path="{path}" objectid="{pid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
        cfg_parts.append(f'<part id="{pid}" subtype="normal_part"><metadata key="name" value="{pname}"/>'
                         f'<metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>'
                         f'<metadata key="extruder" value="{fil}"/></part>')
    pid += 1
    oid = pid
    files[path[1:]] = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>'
                       f'<metadata name="BambuStudio:3mfVersion">1</metadata><resources>{"".join(meshes)}</resources><build/></model>')
    rels.append(f'<Relationship Target="{path}" Id="rel-{i + 1}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>')
    res.append(f'<object id="{oid}" p:UUID="{U()}" type="model"><components>{"".join(comps)}</components></object>')
    x = px + (plate - 1) * STRIDE
    build.append(f'<item objectid="{oid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {x:.3f} {py:.3f} 0" printable="1"/>')
    cfg_obj.append(f'<object id="{oid}"><metadata key="name" value="{name}"/><metadata key="extruder" value="{parts[0][2]}"/>{"".join(cfg_parts)}</object>')
    plates.setdefault(plate, []).append(oid)

files["3D/3dmodel.model"] = (
    f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>'
    '<metadata name="Application">BambuStudio-01.10.01.50</metadata>'
    '<metadata name="BambuStudio:3mfVersion">1</metadata>'
    '<metadata name="Title">Chord controller case</metadata>'
    f'<resources>{"".join(res)}</resources><build p:UUID="{U()}">{"".join(build)}</build></model>')
files["3D/_rels/3dmodel.model.rels"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                                        + "".join(rels) + '</Relationships>')
pl = ""
names = {1: "Chord controller case"}
for p, ids in sorted(plates.items()):
    inst = "".join(f'<model_instance><metadata key="object_id" value="{o}"/><metadata key="instance_id" value="0"/></model_instance>' for o in ids)
    pl += (f'<plate><metadata key="plater_id" value="{p}"/><metadata key="plater_name" value="{names[p]}"/>'
           f'<metadata key="locked" value="false"/>{inst}</plate>')
files["Metadata/model_settings.config"] = f'<?xml version="1.0" encoding="UTF-8"?>\n<config>{"".join(cfg_obj)}{pl}</config>'
files["_rels/.rels"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                        '<Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
files["[Content_Types].xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                                '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                                '<Default Extension="config" ContentType="text/xml"/></Types>')
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chord-controller-case.3mf")
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
    for k in ["[Content_Types].xml", "_rels/.rels"] + [k for k in files if k not in ("[Content_Types].xml", "_rels/.rels")]:
        z.writestr(k, files[k])
print("wrote", dst)
