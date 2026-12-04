# Design-lock signature of a .blend: hashes everything that defines an approved look and rig. Read-only, never saves.
# blender -b <file.blend> --python design_signature.py -- <out.json>
# Compare two signatures with compare_signatures.py (system Python). Origin: Mika Blaze pilot, unchanged logic.
# Per mesh: vertex coordinates, polygons, UVs, shape keys, vertex-group weights, material slots.
# Per material: node types + input default values. Per armature: bone rest matrices + parents.
# Per action: every F-curve keyframe. Per object: transform, parent, constraints, drivers.
# Image file paths are recorded separately (they may change when textures are relinked; pixels are hashed).
import bpy, sys, json, hashlib

def h(*parts):
    m = hashlib.sha256()
    for p in parts: m.update(p if isinstance(p, bytes) else repr(p).encode())
    return m.hexdigest()[:20]
def r(v, n=6): return tuple(round(float(x), n) for x in v)

out = {"meshes": {}, "materials": {}, "armatures": {}, "actions": {}, "objects": {}, "images": {}}
for me in bpy.data.meshes:
    co = [r(v.co) for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    uvs = {l.name: h([r(d.uv) for d in l.data]) for l in me.uv_layers}
    sk = {}
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            sk[kb.name] = h([r(d.co) for d in kb.data], kb.relative_key.name, round(kb.slider_min, 6), round(kb.slider_max, 6))
    out["meshes"][me.name] = {"verts": len(co), "polys": len(polys), "geo": h(co, polys), "uv": uvs, "shape_keys": sk,
                              "materials": [m.name if m else None for m in me.materials]}
for o in bpy.data.objects:
    e = {"type": o.type, "parent": o.parent.name if o.parent else None, "parent_bone": o.parent_bone, "data": o.data.name if o.data else None,
         "matrix": h([r(c) for c in o.matrix_basis]), "constraints": [(c.type, c.name) for c in o.constraints]}
    if o.type == "MESH":
        names = [g.name for g in o.vertex_groups]
        e["weights"] = h([[(names[g.group], round(g.weight, 6)) for g in v.groups] for v in o.data.vertices])
        e["modifiers"] = [(m.type, m.name) for m in o.modifiers]
    if o.type == "ARMATURE":
        e["pose_constraints"] = h([(b.name, [(c.type, c.name, round(getattr(c, "influence", 1.0), 6)) for c in b.constraints]) for b in o.pose.bones])
        e["custom_props"] = h([(b.name, sorted(k for k in b.keys())) for b in o.pose.bones])
    if o.animation_data:
        e["drivers"] = h([(d.data_path, d.array_index, d.driver.expression, [(v.name, [(t.id.name if t.id else None, t.data_path, t.bone_target) for t in v.targets]) for v in d.driver.variables]) for d in o.animation_data.drivers])
    out["objects"][o.name] = e
for key in bpy.data.shape_keys:
    if key.animation_data:
        out.setdefault("shape_key_drivers", {})[key.user.name] = h([(d.data_path, d.driver.expression, [(v.name, [(t.id.name if t.id else None, t.data_path, t.bone_target, t.transform_type) for t in v.targets]) for v in d.driver.variables]) for d in key.animation_data.drivers])
for m in bpy.data.materials:
    nodes = []
    if m.node_tree:
        for n in sorted(m.node_tree.nodes, key=lambda n: n.name):
            ins = []
            for i in n.inputs:
                dv = getattr(i, "default_value", None)
                try: dv = r(dv)
                except TypeError: dv = round(float(dv), 6) if isinstance(dv, float) else repr(dv)
                ins.append((i.identifier, dv))
            nodes.append((n.bl_idname, n.name, ins, n.image.name if getattr(n, "image", None) else None))
        links = sorted((l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier) for l in m.node_tree.links)
    else: links = []
    out["materials"][m.name] = h(nodes, links, r(m.diffuse_color))
for a in bpy.data.armatures:
    out["armatures"][a.name] = {"bones": len(a.bones), "rest": h([(b.name, b.parent.name if b.parent else None, [r(c) for c in b.matrix_local], b.use_deform) for b in a.bones])}
for a in bpy.data.actions:
    fc = []
    for layer in getattr(a, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                for f in cb.fcurves: fc.append((f.data_path, f.array_index, [r(k.co) for k in f.keyframe_points]))
    if not fc and hasattr(a, "fcurves"):
        for f in a.fcurves: fc.append((f.data_path, f.array_index, [r(k.co) for k in f.keyframe_points]))
    fc.sort(key=lambda x: (x[0], x[1]))
    out["actions"][a.name] = {"fcurves": len(fc), "keys": h(fc), "frame_range": r(a.frame_range, 3),
                              "props": {k: a[k] for k in a.keys() if isinstance(a[k], (int, float, str))}}
for im in bpy.data.images:
    if im.source != "FILE": continue
    px = h(open(bpy.path.abspath(im.filepath), "rb").read()) if not im.packed_file else h(im.packed_file.data)
    out["images"][im.name] = {"filepath": im.filepath, "file_sha": px, "packed": bool(im.packed_file)}
out["counts"] = {"objects": len(bpy.data.objects), "meshes": len(bpy.data.meshes), "materials": len(bpy.data.materials),
                 "actions": len(bpy.data.actions), "armatures": len(bpy.data.armatures), "texts": sorted(t.name for t in bpy.data.texts),
                 "scenes": sorted(s.name for s in bpy.data.scenes)}
path = sys.argv[sys.argv.index("--") + 1]
json.dump(out, open(path, "w"), indent=1, sort_keys=True)
print("SIGNATURE", path, {k: len(v) for k, v in out.items() if isinstance(v, dict)})
