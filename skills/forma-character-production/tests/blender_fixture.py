# Build a tiny driver + kart master with every standard clip, for the end-to-end test. Blender only.
# blender -b --factory-startup --python blender_fixture.py -- OUT.blend
# Driver: 3-bone armature (root, pelvis, head) + skinned box with one driven shape key ("smile" on face_ctrl).
# Kart: root, chassis, steer_fl/fr, wheel_fl/fr/rl/rr, steering_column, CTRL_steer, CTRL_wheel_spin; rigid bone-child
# meshes. Actions: 25 driver clips (plain names) + kart_<name> for clips with a vehicle track, as the skill expects.
import json
import os
import sys

import bpy

out = sys.argv[sys.argv.index("--") + 1]
STD = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "animation_standard.json")))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = STD["fps"]


def armature(name, bones):
    arm = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, arm)
    sc.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    for bn, parent, head, tail, deform in bones:
        b = arm.edit_bones.new(bn)
        b.head, b.tail, b.use_deform = head, tail, deform
        if parent:
            b.parent = eb[parent]
        eb[bn] = b
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def box(name, size, at):
    me = bpy.data.meshes.new(name)
    x, y, z = (s / 2 for s in size)
    v = [(at[0] + sx * x, at[1] + sy * y, at[2] + sz * z) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(v, [], f)
    m = bpy.data.materials.new(name + "_mat")
    m.diffuse_color = (0.8, 0.2, 0.2, 1)
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


rig = armature("Test_rig", [("root", None, (0, 0, 0), (0, 0.1, 0), False), ("pelvis", "root", (0, 0, 0.9), (0, 0, 1.2), True),
                            ("head", "pelvis", (0, 0, 1.4), (0, 0, 1.7), True), ("face_ctrl", "head", (0, -0.2, 1.5), (0, -0.2, 1.6), False)])
rig.pose.bones["face_ctrl"]["smile"] = 0.0
body = box("Test_body", (0.5, 0.3, 1.7), (0, 0, 0.85))
body.parent = rig
body.modifiers.new("Armature", "ARMATURE").object = rig
for bn in ("pelvis", "head"):
    vg = body.vertex_groups.new(name=bn)
    vg.add([i for i, v in enumerate(body.data.vertices) if (v.co.z > 1.2) == (bn == "head")], 1.0, "REPLACE")
body.shape_key_add(name="Basis")
sk = body.shape_key_add(name="smile")
for d in sk.data:
    d.co.x *= 1.2
fc = body.data.shape_keys.driver_add('key_blocks["smile"].value')
var = fc.driver.variables.new()
var.targets[0].id = rig
var.targets[0].data_path = 'pose.bones["face_ctrl"]["smile"]'
fc.driver.expression = var.name

kart = armature("Test_Kart_rig", [
    ("root", None, (0, 0, 0), (0, 0.2, 0), False), ("chassis", "root", (0, 0, 0.3), (0, 0.5, 0.3), False),
    ("steer_fl", "chassis", (0.6, -0.8, 0.28), (0.6, -0.8, 0.5), False), ("wheel_fl", "steer_fl", (0.6, -0.8, 0.28), (0.8, -0.8, 0.28), False),
    ("steer_fr", "chassis", (-0.6, -0.8, 0.28), (-0.6, -0.8, 0.5), False), ("wheel_fr", "steer_fr", (-0.6, -0.8, 0.28), (-0.8, -0.8, 0.28), False),
    ("wheel_rl", "chassis", (0.6, 0.8, 0.28), (0.8, 0.8, 0.28), False), ("wheel_rr", "chassis", (-0.6, 0.8, 0.28), (-0.8, 0.8, 0.28), False),
    ("steering_column", "chassis", (0, -0.4, 0.7), (0, -0.5, 0.8), False), ("CTRL_wheel_spin", "chassis", (0, 1.0, 0.3), (0, 1.1, 0.3), False),
    ("CTRL_steer", "root", (0, -1.2, 0.3), (0, -1.3, 0.3), False)])
for name, bone, size, at in (("kart_body_shell", "chassis", (1.0, 2.0, 0.4), (0, 0, 0.45)), ("kart_wheel_fl", "wheel_fl", (0.2, 0.56, 0.56), (0.6, -0.8, 0.28)),
                             ("kart_wheel_fr", "wheel_fr", (0.2, 0.56, 0.56), (-0.6, -0.8, 0.28)), ("kart_wheel_rl", "wheel_rl", (0.2, 0.56, 0.56), (0.6, 0.8, 0.28)),
                             ("kart_wheel_rr", "wheel_rr", (0.2, 0.56, 0.56), (-0.6, 0.8, 0.28)), ("kart_steering_wheel", "steering_column", (0.3, 0.05, 0.3), (0, -0.45, 0.75))):
    ob = box(name, size, at)
    mw = ob.matrix_world.copy()
    ob.parent, ob.parent_type, ob.parent_bone = kart, "BONE", bone
    bpy.context.view_layer.update()
    ob.matrix_world = mw

for c in STD["clips"]:
    n = int(round(c["pilot_duration_s"] * STD["fps"]))
    for ob, aname in ((rig, c["name"]), (kart, "kart_" + c["name"])):
        if ob is kart and not c["vehicle_track"]:
            continue
        ob.animation_data_create()
        act = bpy.data.actions.new(aname)
        act.use_fake_user = True
        ob.animation_data.action = act
        pbn = "pelvis" if ob is rig else "chassis"
        pb = ob.pose.bones[pbn]
        for f, z in ((1, 0.0), (1 + n // 2, 0.05), (n + 1, 0.0)):
            pb.location = (0, 0, z)
            pb.keyframe_insert("location", frame=f)
            if ob is rig:
                ob.pose.bones["face_ctrl"]["smile"] = z * 20
                ob.pose.bones["face_ctrl"].keyframe_insert('["smile"]', frame=f)
        act.use_frame_range = True
        act.frame_start, act.frame_end = 1, n + 1
        act["playback"], act["duration_s"], act["fps"] = c["playback"], c["pilot_duration_s"], STD["fps"]
        ob.animation_data.action = None
        pb.location = (0, 0, 0)
rig.pose.bones["face_ctrl"]["smile"] = 0.0
bpy.ops.wm.save_as_mainfile(filepath=out)
print("FIXTURE_SAVED", out, len(bpy.data.actions), "actions")
