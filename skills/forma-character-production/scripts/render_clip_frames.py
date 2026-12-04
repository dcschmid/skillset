# Render evenly spaced frames of named clips from a driver master, for animation review. Never saves the .blend.
#
# blender -b <slug>_master.blend --python render_clip_frames.py -- --out DIR --driver-rig RIG --driver-mesh MESH \
#     [--vehicle-rig RIG --vehicle-prefix kart_] --clips name,name [--frames 8] [--views front3q,side,face]
#     [--size 640x720] [--engine EEVEE|WORKBENCH] [--head-bone head] [--fit all|driver] [--scene NAME]
#
# Writes DIR/<clip>/<view>/<clip>_<view>_fNNN.png (frame numbers are the action's own). Feed a folder to
# contact_sheet.py to review a clip in one image. Views: front3q, side, back, face (framed on --head-bone), top.
# Framing comes from the evaluated meshes at the clip's first frame, so it works for any proportions.
# Only the driver mesh(es), the vehicle (for clips with a vehicle action) and lights are rendered; if the file has
# no light, a temporary sun + fill is added. Blender convention of the pilot: character and vehicle face -Y, Z up.
# Machine note: never run more than 3 EEVEE renders in parallel (6 hung the NVIDIA driver during the pilot).
import argparse
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--driver-rig", required=True)
ap.add_argument("--driver-mesh", required=True)
ap.add_argument("--vehicle-rig")
ap.add_argument("--vehicle-prefix", default="kart_")
ap.add_argument("--clips", required=True)
ap.add_argument("--frames", type=int, default=8)
ap.add_argument("--views", default="front3q,side,face")
ap.add_argument("--size", default="640x720")
ap.add_argument("--engine", default="EEVEE", choices=["EEVEE", "WORKBENCH"])
ap.add_argument("--head-bone", default="head")
ap.add_argument("--scene")
ap.add_argument("--fit", default="all", choices=["all", "driver"], help="frame driver + vehicle, or the driver only (closer seated review)")
a = ap.parse_args(argv)

if a.scene:
    bpy.context.window.scene = bpy.data.scenes[a.scene]
sc = bpy.context.scene
rig = bpy.data.objects[a.driver_rig]
meshes = [bpy.data.objects[n] for n in a.driver_mesh.split(",")]
veh = bpy.data.objects[a.vehicle_rig] if a.vehicle_rig else None
veh_meshes = []
if veh:
    vc = set(veh.users_collection)
    veh_meshes = [o for o in bpy.data.objects if o.parent == veh and o.type == "MESH" and vc & set(o.users_collection)]
W, H = (int(x) for x in a.size.split("x"))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.image_settings.file_format = "PNG"
sc.render.film_transparent = False
try:
    sc.render.engine = "BLENDER_EEVEE" if a.engine == "EEVEE" else "BLENDER_WORKBENCH"
except TypeError:
    sc.render.engine = "BLENDER_EEVEE"
if a.engine == "EEVEE":
    try:
        sc.eevee.taa_render_samples = 16
    except AttributeError:
        pass
sc.view_settings.view_transform = "Standard"      # AgX shifted saturated reds toward orange in the pilot
lights = [o for o in sc.objects if o.type == "LIGHT" and not o.hide_render]
if not lights:
    for name, rot, energy in (("_tmp_key", (50, 0, 35), 4.0), ("_tmp_fill", (65, 0, -140), 1.5)):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy = energy
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = [math.radians(x) for x in rot]
        sc.collection.objects.link(lo)
cd = bpy.data.cameras.new("_tmp_cam")
cd.lens = 50
cam = bpy.data.objects.new("_tmp_cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
DIRS = {"front3q": Vector((0.55, -1.0, 0.18)), "side": Vector((1.0, -0.02, 0.08)), "back": Vector((-0.45, 1.0, 0.2)),
        "face": Vector((0.35, -1.0, 0.06)), "top": Vector((0.0, -0.25, 1.0))}


def play(name, frame):
    rig.animation_data_create()
    act = bpy.data.actions[name]
    rig.animation_data.action = act
    rig.animation_data.action_slot = act.slots[0]
    va = bpy.data.actions.get(a.vehicle_prefix + name) if veh else None
    if veh:
        veh.animation_data_create()
        veh.animation_data.action = va
        if va:
            veh.animation_data.action_slot = va.slots[0]
    sc.frame_set(int(frame))
    return va is not None


def world_points(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        pts += [o.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    return pts


def frame_camera(view, pts):
    if view == "face":
        c = rig.matrix_world @ rig.pose.bones[a.head_bone].head + Vector((0, 0, 0.09))
        pts = [c + Vector((x, y, z)) for x in (-0.22, 0.22) for y in (-0.22, 0.22) for z in (-0.25, 0.25)]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    T = (lo + hi) / 2
    corners = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    f = -DIRS[view].normalized()                       # camera looks along f
    r = f.cross(Vector((0, 0, 1)))
    r = r.normalized() if r.length > 1e-6 else Vector((1, 0, 0))
    u = r.cross(f)
    half = 18.0 / cd.lens                              # sensor 36 mm on the longer image side (sensor_fit AUTO)
    tan_h, tan_v = (half, half * H / W) if W >= H else (half * W / H, half)
    margin = 1.08
    dist = max(max(abs((c - T).dot(r)) * margin / tan_h, abs((c - T).dot(u)) * margin / tan_v) - (c - T).dot(f) for c in corners)
    P = T - f * dist
    cam.matrix_world = Matrix.Translation(P) @ Matrix((r, u, -f)).transposed().to_4x4()
    cd.clip_start, cd.clip_end = 0.01, dist * 4


keep = set(meshes) | set(veh_meshes) | {cam} | {o for o in sc.objects if o.type == "LIGHT"}
hidden = {o.name: o.hide_render for o in sc.objects}
for name in a.clips.split(","):
    act = bpy.data.actions.get(name)
    if act is None:
        print("RENDER_SKIP no action", name)
        continue
    f0, f1 = (int(round(x)) for x in act.frame_range)
    n = max(2, a.frames)
    frames = sorted({round(f0 + (f1 - f0) * i / (n - 1)) for i in range(n)})
    seated = play(name, f0)
    for o in sc.objects:
        o.hide_render = o not in keep or (o in veh_meshes and not seated)
    pts = world_points(meshes + (veh_meshes if seated and a.fit == "all" else []))
    for view in a.views.split(","):
        frame_camera(view, pts)
        for f in frames:
            play(name, f)
            sc.render.filepath = os.path.join(a.out, name, view, f"{name}_{view}_f{f:03d}.png")
            bpy.ops.render.render(write_still=True)
        print("RENDERED", name, view, len(frames), "frames")
for o in sc.objects:
    if o.name in hidden:
        o.hide_render = hidden[o.name]
print("RENDER_DONE")
