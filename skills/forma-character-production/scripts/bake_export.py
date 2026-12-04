# Bake every standard clip of a driver master and export the driver GLB and the vehicle GLB. Never saves the .blend.
#
# blender -b <slug>_master.blend --python bake_export.py -- \
#     --slug mika_blaze --out-dir ../../exports \
#     --driver-rig MikaBlaze_rig --driver-mesh MikaBlaze_body \
#     --vehicle-rig MikaBlaze_Kart_rig --vehicle-bake chassis,steer_fl,steer_fr,steering_column,CTRL_steer \
#     [--vehicle-name kart] [--vehicle-prefix kart_] [--free-nodes root,wheel_fl,wheel_fr,wheel_rl,wheel_rr,CTRL_wheel_spin]
#     [--clips all|name,name] [--scene Master]
#
# Conventions it relies on (set up in the rigging/animation steps of the skill):
#   * one driver action per clip, named exactly like the standard clip; its vehicle partner is <vehicle-prefix><name>
#     (only for clips with vehicle_track in assets/animation_standard.json). Frame range of the action = the clip.
#   * driver meshes: --driver-mesh, parented to the driver rig. Vehicle meshes: mesh children of the vehicle rig that
#     share a collection with it (history copies in other collections are skipped).
# What it does (the method that held in the Mika Blaze pilot):
#   1. plays each clip and samples EVERY frame after evaluation (IK, Child Of, limits, drivers): local bone matrices
#      of the driver rig and the --vehicle-bake bones, and every shape-key value of the driver meshes
#   2. mutes constraints, removes drivers, writes the samples as linear per-frame actions on NLA tracks named after the clip
#   3. applies a non-unit vehicle armature scale (Blender's glTF reimport misplaces bone-parented meshes under a scaled
#      armature node), exports with NLA_TRACKS, then strips gameplay-owned vehicle channels with glb_strip_channels.py
#   4. writes <slug>_bake_expect.json next to the GLBs' working copy: world positions of a few bones / mesh centres per
#      6th frame, for reimport checks
import argparse
import json
import os
import subprocess
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--slug", required=True)
ap.add_argument("--out-dir", required=True)
ap.add_argument("--driver-rig", required=True)
ap.add_argument("--driver-mesh", required=True, help="comma list of skinned driver meshes")
ap.add_argument("--vehicle-rig")
ap.add_argument("--vehicle-bake", default="", help="comma list of vehicle bones to bake (everything that moves in a clip)")
ap.add_argument("--vehicle-name", default="kart")
ap.add_argument("--vehicle-prefix", default="kart_")
ap.add_argument("--free-nodes", default="root,wheel_fl,wheel_fr,wheel_rl,wheel_rr,CTRL_wheel_spin",
                help="vehicle nodes the game drives; their channels are stripped from the vehicle GLB")
ap.add_argument("--clips", default="all")
ap.add_argument("--scene")
ap.add_argument("--expect-out", help="default: <out-dir>/../documentation/validation_data/<slug>_bake_expect.json if that folder exists, else <out-dir>")
a = ap.parse_args(argv)

STD = json.load(open(os.path.join(HERE, "..", "assets", "animation_standard.json")))
FPS = STD["fps"]
VEH_TRACK = {c["name"]: c["vehicle_track"] for c in STD["clips"]}
names = [c["name"] for c in STD["clips"]] if a.clips == "all" else a.clips.split(",")
if a.scene:
    bpy.context.window.scene = bpy.data.scenes[a.scene]
sc = bpy.context.scene
sc.render.fps = FPS
rig = bpy.data.objects[a.driver_rig]
meshes = [bpy.data.objects[n] for n in a.driver_mesh.split(",")]
veh = bpy.data.objects[a.vehicle_rig] if a.vehicle_rig else None
VB = [b for b in a.vehicle_bake.split(",") if b]
os.makedirs(a.out_dir, exist_ok=True)

missing = [n for n in names if n not in bpy.data.actions]
if missing:
    sys.exit(f"BAKE_FAIL missing driver actions: {missing}")
has_veh = {n: bool(veh) and VEH_TRACK.get(n, False) and (a.vehicle_prefix + n) in bpy.data.actions for n in names}
lost = [n for n in names if veh and VEH_TRACK.get(n) and not has_veh[n]]
if lost:
    sys.exit(f"BAKE_FAIL missing vehicle actions: {[a.vehicle_prefix + n for n in lost]}")

keys = [m.data.shape_keys for m in meshes if m.data.shape_keys]
rest_veh = {}
if veh:
    for b in veh.pose.bones:
        rest_veh[b.name] = (b.location.copy(), b.rotation_quaternion.copy(), b.rotation_euler.copy(), b.scale.copy())


def play(name, frame):
    for obj, an in ((rig, name), (veh, a.vehicle_prefix + name)):
        if obj is None:
            continue
        act = bpy.data.actions.get(an) if (obj is rig or has_veh[name]) else None
        obj.animation_data_create()
        if act is None:                       # standing clip: vehicle at its stored rest pose
            obj.animation_data.action = None
            for b in obj.pose.bones:
                b.location, b.rotation_quaternion, b.rotation_euler, b.scale = rest_veh[b.name]
            continue
        obj.animation_data.action = act
        obj.animation_data.action_slot = act.slots[0]
    sc.frame_set(int(frame))


def local_basis(arm, pb):
    return arm.convert_space(pose_bone=pb, matrix=pb.matrix, from_space="POSE", to_space="LOCAL")


def vcenter(o):
    P = [o.matrix_world @ v.co for v in o.data.vertices]
    lo = Vector([min(p[i] for p in P) for i in range(3)])
    hi = Vector([max(p[i] for p in P) for i in range(3)])
    return list((lo + hi) / 2)


veh_meshes = []
if veh:
    vcols = set(veh.users_collection)
    veh_meshes = [o for o in bpy.data.objects if o.parent == veh and o.type == "MESH" and vcols & set(o.users_collection)]
probe_bones = [b.name for b in rig.pose.bones if b.bone.use_deform][:: max(1, len(rig.pose.bones) // 10)]
probe_veh = [o.name for o in veh_meshes[:4]]

baked, expect = {}, {}
for name in names:
    act = bpy.data.actions[name]
    f0, f1 = (int(round(x)) for x in act.frame_range)
    drv = {b.name: [] for b in rig.pose.bones}
    kv = {b: [] for b in VB}
    skv = [{kb.name: [] for kb in k.key_blocks[1:]} for k in keys]
    ex = {}
    for f in range(f0, f1 + 1):
        play(name, f)
        dg = bpy.context.evaluated_depsgraph_get()
        for b in rig.pose.bones:
            drv[b.name].append(local_basis(rig, b).copy())
        if has_veh[name]:
            for b in VB:
                kv[b].append(local_basis(veh, veh.pose.bones[b]).copy())
        for k, store in zip(keys, skv):
            ke = k.evaluated_get(dg)
            for kn in store:
                store[kn].append(ke.key_blocks[kn].value)
        if (f - f0) % 6 == 0 or f == f1:
            ex[f - f0] = {"bones": {b: list(rig.matrix_world @ rig.pose.bones[b].head) for b in probe_bones},
                          "vehicle_mesh_centres": {o: vcenter(bpy.data.objects[o]) for o in probe_veh} if has_veh[name] else {}}
    baked[name] = (f1 - f0, drv, kv, skv)
    expect[name] = ex
    print("BAKED", name, f1 - f0 + 1, "frames", "vehicle" if has_veh[name] else "")

# ---- mute everything Blender-only (constraints, drivers, shape-key values, pose)
for arm in [x for x in (rig, veh) if x]:
    for b in arm.pose.bones:
        for c in b.constraints:
            c.enabled = False
        b.location = (0, 0, 0)
        b.rotation_mode = "QUATERNION"
        b.rotation_quaternion = (1, 0, 0, 0)
        b.scale = (1, 1, 1)
    if arm.animation_data:
        for d in list(arm.animation_data.drivers):
            arm.animation_data.drivers.remove(d)
        for t in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(t)
        arm.animation_data.action = None
for k in keys:
    if k.animation_data:
        for d in list(k.animation_data.drivers):
            k.animation_data.drivers.remove(d)
        for t in list(k.animation_data.nla_tracks):
            k.animation_data.nla_tracks.remove(t)
    for kb in k.key_blocks[1:]:
        kb.value = 0.0


def baked_action(aname, idb, idtype, chans, n):
    act = bpy.data.actions.new(aname)
    slot = act.slots.new(id_type=idtype, name=idb.name)
    cb = act.layers.new("L").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
    for path, idx, vals in chans:
        fc = cb.fcurves.new(path, index=idx)
        kp = fc.keyframe_points
        kp.add(n + 1)
        kp.foreach_set("co", [c for i, v in enumerate(vals) for c in (i + 1, v)])
        for k in kp:
            k.interpolation = "LINEAR"
        fc.update()
    act.use_frame_range = True
    act.frame_start, act.frame_end = 1, n + 1
    return act, slot


def bone_chans(mats_by_bone):
    ch = []
    for bn, mats in mats_by_bone.items():
        q = []
        for m in mats:
            qq = m.to_quaternion()
            if q and q[-1].dot(qq) < 0:       # keep quaternions on one hemisphere: no 360-degree flips
                qq.negate()
            q.append(qq)
        loc = [m.to_translation() for m in mats]
        sca = [m.to_scale() for m in mats]
        ch += [(f'pose.bones["{bn}"].location', i, [v[i] for v in loc]) for i in range(3)]
        ch += [(f'pose.bones["{bn}"].rotation_quaternion', i, [v[i] for v in q]) for i in range(4)]
        ch += [(f'pose.bones["{bn}"].scale', i, [v[i] for v in sca]) for i in range(3)]
    return ch


for obj in [x for x in (rig, veh) if x] + keys:
    obj.animation_data_create()
    obj.animation_data.action = None
for name, (n, drv, kv, skv) in baked.items():
    tracks = [(rig, "OBJECT", bone_chans(drv))]
    if has_veh[name]:
        tracks.append((veh, "OBJECT", bone_chans(kv)))
    for k, store in zip(keys, skv):
        tracks.append((k, "KEY", [(f'key_blocks["{kn}"].value', 0, v) for kn, v in store.items()]))
    for obj, idt, chans in tracks:
        act, slot = baked_action(f"{name}|{obj.name}", obj, idt, chans, n)
        tr = obj.animation_data.nla_tracks.new()
        tr.name = name
        st = tr.strips.new(name, 1, act)
        st.action_slot = slot

# ---- vehicle: unit armature scale, object scale of bone children moved into (copied) mesh data; world placement unchanged
if veh and max(abs(x - 1.0) for x in veh.scale) > 1e-6:
    ks = veh.scale.x
    kmw = {o.name: o.matrix_world.copy() for o in veh_meshes}
    for o in bpy.context.view_layer.objects:
        o.select_set(o == veh)
    bpy.context.view_layer.objects.active = veh
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True, properties=False)
    bpy.context.view_layer.update()
    for o in veh_meshes:
        o.matrix_world = kmw[o.name]
    for act in bpy.data.actions:
        if act.name.endswith("|" + veh.name):
            for fc in act.layers[0].strips[0].channelbags[0].fcurves:
                if fc.data_path.endswith(".location"):
                    for kp in fc.keyframe_points:
                        kp.co.y *= ks
    print("vehicle armature scale applied", ks)
for o in veh_meshes:
    sv = o.scale.copy()
    if max(abs(x - 1.0) for x in sv) > 1e-6:
        mw = o.matrix_world.copy()
        o.data = o.data.copy()
        o.data.transform(Matrix.Diagonal(sv).to_4x4())
        o.matrix_world = mw @ Matrix.Diagonal(Vector((1 / sv.x, 1 / sv.y, 1 / sv.z))).to_4x4()
        bpy.context.view_layer.update()


def select(objs):
    for o in bpy.context.view_layer.objects:
        o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]


common = dict(export_format="GLB", use_selection=True, export_yup=True, export_apply=False, export_skins=True,
              export_all_influences=False, export_materials="EXPORT", export_extras=True, export_animations=True,
              export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_frame_step=1,
              export_anim_slide_to_zero=True, export_optimize_animation_size=False, export_reset_pose_bones=True,
              export_def_bones=False)
sc.frame_set(1)
out_driver = os.path.join(a.out_dir, f"{a.slug}_driver.glb")
select([rig] + meshes)
bpy.ops.export_scene.gltf(filepath=out_driver, export_morph=True, export_morph_normal=False, export_morph_animation=True, **common)
print("EXPORTED", out_driver)
if veh:
    out_veh = os.path.join(a.out_dir, f"{a.slug}_{a.vehicle_name}.glb")
    tmp = out_veh + ".unstripped.glb"
    select([veh] + veh_meshes)
    bpy.ops.export_scene.gltf(filepath=tmp, export_morph=False, **common)
    r = subprocess.run([sys.executable if "python" in os.path.basename(sys.executable) else "python3",
                        os.path.join(HERE, "glb_strip_channels.py"), tmp, out_veh, a.free_nodes], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip())
    if r.returncode != 0:
        sys.exit("BAKE_FAIL vehicle channel strip failed")
    os.remove(tmp)
    print("EXPORTED", out_veh)
exp = a.expect_out
if not exp:
    vd = os.path.join(a.out_dir, "..", "documentation", "validation_data")
    exp = os.path.join(vd if os.path.isdir(vd) else a.out_dir, f"{a.slug}_bake_expect.json")
json.dump(expect, open(exp, "w"))
print("BAKE_DONE", len(baked), "clips; expect", exp)
