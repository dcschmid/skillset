#!/usr/bin/env python3
"""Defold runtime test for a finished driver folder (system Python; needs Java and Defold's bob.jar).

Builds a throw-away Defold project from drivers/NN-slug/exports/*.glb, bundles it for Linux, runs the engine and
checks what only the engine can show:
  - every standard clip of the driver and every vehicle clip plays (Defold takes ONE animation per GLB file in an
    animation set, named after the file, so the clips are split into one GLB per clip; the delivered GLBs stay as
    they are);
  - the morph targets arrive (model.get_blend_weights length = target count) and the clips animate them;
  - the vehicle's rigid bone children and the podium load;
  - optional screenshots of fixed clip frames (overview, vehicle steering close-up, face close-ups) for a visual check.

The test material is a minimal studio shader (base colour factor + one key light) with Defold's morph target texture
(manual: model-animation#shader-support) and GPU skinning. It is a check, not the game's look.

Usage:
  defold_runtime_test.py DRIVER_DIR --bob BOB_JAR --out WORK_DIR [--engine-run] [--shot-cmd 'spectacle -b -n -a -o {out}']
Exit code 0 and "VERDICT PASS" when the build, the engine start and every clip / morph check pass. The engine run
needs a display; without --engine-run only the bob build is checked (VERDICT BUILD_ONLY).
Verified with Defold 1.14.1 (Vulkan, RADV) on 2026-12-06. Writes only inside WORK_DIR.
"""
import argparse, json, os, re, shutil, struct, subprocess, sys, threading, time

VP_SKINNED = """#version 140
in highp vec4 position;
in mediump vec3 normal;
in mediump vec4 bone_weights;
in mediump vec4 bone_indices;
out mediump vec3 var_wn;
uniform vs_uniforms {
    highp mat4 mtx_worldview;
    highp mat4 mtx_proj;
    highp mat4 mtx_world;
    mediump vec4 animation_data;
    mediump vec4 morph_targets_weights[%(slots)d];
};
uniform sampler2DArray morph_targets;
#include "/builtins/materials/skinning.glsl"
void main() {
    vec3 dp = vec3(0.0); vec3 dn = vec3(0.0);
    ivec3 ts = textureSize(morph_targets, 0);
    int vi = gl_VertexIndex;
    vec2 uv = vec2((float(vi %% ts.x) + 0.5) / float(ts.x), (float(vi / ts.x) + 0.5) / float(ts.y));
    for (int t = 0; t < %(count)d; ++t) {
        float w = morph_targets_weights[t / 4][t %% 4];
        if (w != 0.0) {
            dp += w * texture(morph_targets, vec3(uv, float(t * 3 + 0))).xyz;
            dn += w * texture(morph_targets, vec3(uv, float(t * 3 + 1))).xyz;
        }
    }
    vec4 p = get_skinned_position(vec4(position.xyz + dp, 1.0));
    var_wn = normalize(mat3(mtx_world) * get_skinned_normal(normalize(normal + dn)));
    gl_Position = mtx_proj * (mtx_worldview * vec4(p.xyz, 1.0));
}
"""
VP_STATIC = """#version 140
in highp vec4 position;
in mediump vec3 normal;
out mediump vec3 var_wn;
uniform vs_uniforms {
    highp mat4 mtx_worldview;
    highp mat4 mtx_proj;
    highp mat4 mtx_world;
};
void main() {
    var_wn = normalize(mat3(mtx_world) * normal);
    gl_Position = mtx_proj * (mtx_worldview * vec4(position.xyz, 1.0));
}
"""
FP = """#version 140
in mediump vec3 var_wn;
out vec4 out_fragColor;
struct PbrMetallicRoughness { vec4 baseColorFactor; vec4 metallicAndRoughnessFactor; vec4 metallicRoughnessTextures; };
uniform PbrMaterial {
    vec4 pbrAlphaCutoffAndDoubleSidedAndIsUnlit;
    vec4 pbrCommonTextures;
    vec4 pbrEmissiveFactorAndStrength;
    vec4 pbrNormalScaleAndOcclusionStrength;
    PbrMetallicRoughness pbrMetallicRoughness;
};
void main() {
    vec3 n = normalize(var_wn);
    float l = 0.42 + 0.58 * max(dot(n, normalize(vec3(-0.45, 0.75, 0.55))), 0.0)
               + 0.12 * max(dot(n, normalize(vec3(0.6, 0.2, -0.4))), 0.0);
    vec3 c = pbrMetallicRoughness.baseColorFactor.rgb * l + pbrEmissiveFactorAndStrength.rgb * pbrEmissiveFactorAndStrength.w;
    out_fragColor = vec4(pow(c, vec3(1.0 / 2.2)), 1.0);
}
"""
MATERIAL = """name: "%(name)s"
tags: "model"
vertex_program: "/main/%(vp)s"
fragment_program: "/main/studio.fp"
vertex_space: VERTEX_SPACE_LOCAL
vertex_constants { name: "mtx_worldview" type: CONSTANT_TYPE_WORLDVIEW }
vertex_constants { name: "mtx_proj" type: CONSTANT_TYPE_PROJECTION }
vertex_constants { name: "mtx_world" type: CONSTANT_TYPE_WORLD }
%(extra)s"""
MORPH_SAMPLER = ('samplers { name: "morph_targets" wrap_u: WRAP_MODE_CLAMP_TO_EDGE wrap_v: WRAP_MODE_CLAMP_TO_EDGE '
                 'filter_min: FILTER_MODE_MIN_NEAREST filter_mag: FILTER_MODE_MAG_NEAREST }\n')
GAME_PROJECT = """[project]
title = %(title)s

[bootstrap]
main_collection = /main/main.collectionc
render = /builtins/render/default.renderc

[display]
width = 1280
height = 720
high_dpi = 0

[input]
game_binding = /builtins/input/all.input_bindingc

[model]
max_count = 32

[shader]
output_spirv = 1
"""
# shot plan: (label, stand clip, stand offset, seat clip, seat offset, podium clip, podium offset, camera)
SHOTS = [
    ("overview_1", "character_select", 0.55, "drive_idle", 0.3, "victory_podium", 0.6, "overview"),
    ("overview_2", "standing_idle", 0.25, "steer_left", 0.6, "victory_jubilation", 0.45, "overview"),
    ("kart_idle", "standing_idle", 0.25, "drive_idle", 0.3, "victory_podium", 0.6, "kart"),
    ("kart_steer_left", "standing_idle", 0.25, "steer_left", 0.95, "victory_podium", 0.6, "kart"),
    ("face_standing_idle", "standing_idle", 0.0, "drive_idle", 0.3, "victory_podium", 0.6, "face"),
    ("face_angry_reaction", "angry_reaction", 0.35, "drive_idle", 0.3, "victory_podium", 0.6, "face"),
    ("face_character_select", "character_select", 0.55, "drive_idle", 0.3, "victory_podium", 0.6, "face"),
]
SCRIPT = """-- generated by defold_runtime_test.py (test only)
local DRIVER_CLIPS = %(dclips)s
local KART_CLIPS = %(kclips)s
local SHOTS = %(shots)s
local function play(id, a, off) model.play_anim(id .. "#model", a, go.PLAYBACK_ONCE_FORWARD, { offset = off, playback_rate = 0 }) end
local function weights(id)
  local ok, w = pcall(model.get_blend_weights, id .. "#model")
  if not ok or type(w) ~= "table" then return -1, 0 end
  local n, mx = 0, 0
  for _, v in pairs(w) do n = n + 1; if v > mx then mx = v end end
  return n, mx
end
function init(self)
  self.t = 0; self.i = 0; self.next = 2.0; self.morph_max = 0
  local n = weights("/stand"); print("RT_TARGETS", n)
  for _, c in ipairs(DRIVER_CLIPS) do print("RT_CLIP driver", c); play("/stand", c, 0.5) end
  for _, c in ipairs(KART_CLIPS) do print("RT_CLIP kart", c); play("/kart", c, 0.5) end
  print("RT_CLIPS_DONE")
end
local function camera(kind)
  if kind == "overview" then go.set_position(vmath.vector3(0.9, 1.25, 7.6), "/cam"); go.set_rotation(vmath.quat(), "/cam")
  elseif kind == "kart" then go.set_position(vmath.vector3(0.95, 1.9, 3.2), "/cam"); go.set_rotation(vmath.quat_rotation_x(-0.42), "/cam")
  else
    local ok, head = pcall(model.get_go, "/stand#model", "head")
    local p = ok and go.get_world_position(head) or vmath.vector3(-1.55, 1.4, 0)
    go.set_position(p + vmath.vector3(0.0, 0.08, 1.05), "/cam"); go.set_rotation(vmath.quat(), "/cam")
  end
end
function update(self, dt)
  self.t = self.t + dt
  if self.mark and self.t >= self.mark then
    local n, mx = weights("/stand"); if mx > self.morph_max then self.morph_max = mx end
    print("RT_SHOT", SHOTS[self.i][1], string.format("morph_max=%%.3f", mx)); self.mark = nil
  end
  if self.t >= self.next then
    self.i = self.i + 1
    local s = SHOTS[self.i]
    if s then
      play("/stand", s[2], s[3]); play("/seat", s[4], s[5]); play("/kart", s[4], s[5]); play("/pod_nia", s[6], s[7]); camera(s[8])
      self.mark = self.t + 0.6; self.next = self.next + 2.0
    else
      print("RT_MORPH_MAX", string.format("%%.3f", self.morph_max)); print("RT_DONE"); self.next = 1e9
      timer.delay(1.0, false, function() sys.exit(0) end)
    end
  end
end
"""
Y = 'rotation { x: 0.0 y: -0.2164 z: 0.0 w: 0.9763 }'


def read_glb(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[20 + n:]


def write_glb(path, j, rest):
    s = json.dumps(j, separators=(",", ":")).encode()
    s += b" " * ((4 - len(s) % 4) % 4)
    body = struct.pack("<II", len(s), 0x4E4F534A) + s + rest
    open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 12 + len(body)) + body)


def lua_list(xs):
    return "{" + ", ".join('"%s"' % x for x in xs) + "}"


def build_project(driver_dir, out):
    exp = os.path.join(driver_dir, "exports")
    glbs = {}
    for f in sorted(os.listdir(exp)):
        for kind in ("driver", "podium"):
            if f.endswith("_%s.glb" % kind):
                glbs[kind] = f
    vehicles = [f for f in sorted(os.listdir(exp)) if f.endswith(".glb") and f not in glbs.values()]
    # the vehicle is the GLB with animations that is not the driver (props such as crates have none)
    for f in vehicles:
        if read_glb(os.path.join(exp, f))[0].get("animations"):
            glbs["kart"] = f
    missing = [k for k in ("driver", "kart", "podium") if k not in glbs]
    if missing:
        sys.exit("missing export(s): %s" % missing)
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(os.path.join(out, "main")); os.makedirs(os.path.join(out, "assets"))
    info = {}
    for kind, f in glbs.items():
        j, rest = read_glb(os.path.join(exp, f))
        shutil.copy(os.path.join(exp, f), os.path.join(out, "assets", f))
        clips = [a["name"] for a in j.get("animations", [])]
        targets = max([len(m.get("extras", {}).get("targetNames", [])) for m in j["meshes"]] or [0])
        skinned = any("skin" in n and "mesh" in n for n in j["nodes"])
        info[kind] = dict(file=f, clips=clips, targets=targets, skinned=skinned,
                          materials=[m["name"] for m in j.get("materials", [])])
        if clips:
            d = os.path.join(out, "assets", kind + "_clips"); os.makedirs(d)
            for a in j["animations"]:
                k = dict(j); k["animations"] = [a]
                write_glb(os.path.join(d, a["name"] + ".glb"), k, rest)
            open(os.path.join(out, "main", kind + ".animationset"), "w").write(
                "".join('animations { animation: "/assets/%s_clips/%s.glb" }\n' % (kind, c) for c in clips))
    count = max(info["driver"]["targets"], 1)
    w = lambda name, s: open(os.path.join(out, name), "w").write(s)
    w("game.project", GAME_PROJECT % dict(title="runtime_test"))
    w("main/studio_skinned.vp", VP_SKINNED % dict(slots=(count + 3) // 4, count=count))
    w("main/studio.vp", VP_STATIC)
    w("main/studio.fp", FP)
    w("main/studio_skinned.material", MATERIAL % dict(name="studio_skinned", vp="studio_skinned.vp", extra=MORPH_SAMPLER))
    w("main/studio.material", MATERIAL % dict(name="studio", vp="studio.vp", extra=""))
    for kind, d in info.items():
        mat = "studio_skinned" if d["skinned"] else "studio"
        s = 'mesh: "/assets/%s"\n' % d["file"]
        s += "".join('materials { name: "%s" material: "/main/%s.material" }\n' % (m, mat) for m in d["materials"])
        if d["clips"]:
            s += 'skeleton: "/assets/%s"\nanimations: "/main/%s.animationset"\ndefault_animation: "%s"\n' % (
                d["file"], kind, d["clips"][0])
        w("main/%s.model" % kind, s)
        w("main/%s.go" % kind, 'components { id: "model" component: "/main/%s.model" }\n' % kind)
    w("main/cam.camera", "aspect_ratio: 1.0\nfov: 0.55\nnear_z: 0.05\nfar_z: 100.0\nauto_aspect_ratio: 1\n")
    w("main/cam.go", 'components { id: "camera" component: "/main/cam.camera" }\n')
    w("main/ctl.go", 'components { id: "script" component: "/main/main.script" }\n')
    w("main/main.collection", "\n".join([
        'name: "main"',
        'instances { id: "stand" prototype: "/main/driver.go" position { x: -1.55 y: 0.0 z: 0.0 } %s }' % Y,
        'instances { id: "kart" prototype: "/main/kart.go" position { x: 0.95 y: 0.0 z: -0.6 } %s }' % Y,
        'instances { id: "seat" prototype: "/main/driver.go" position { x: 0.95 y: 0.0 z: -0.6 } %s }' % Y,
        'instances { id: "podium" prototype: "/main/podium.go" position { x: 3.6 y: 0.0 z: -1.0 } %s }' % Y,
        'instances { id: "pod_nia" prototype: "/main/driver.go" position { x: 3.6 y: 0.0 z: -1.0 } %s }' % Y,
        'instances { id: "cam" prototype: "/main/cam.go" position { x: 0.9 y: 1.25 z: 7.6 } }',
        'instances { id: "ctl" prototype: "/main/ctl.go" }', ""]))
    shots = "{" + ", ".join('{"%s", "%s", %s, "%s", %s, "%s", %s, "%s"}' % s for s in SHOTS) + "}"
    w("main/main.script", SCRIPT % dict(dclips=lua_list(info["driver"]["clips"]), kclips=lua_list(info["kart"]["clips"]),
                                        shots=shots))
    return info


def main():
    ap = argparse.ArgumentParser(description="Defold runtime test for a finished driver folder")
    ap.add_argument("driver_dir"); ap.add_argument("--bob", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--engine-run", action="store_true"); ap.add_argument("--shot-cmd", default="")
    ap.add_argument("--timeout", type=float, default=60.0)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    info = build_project(os.path.abspath(a.driver_dir), out)
    print("PROJECT", out)
    for k, d in info.items():
        print("GLB %-6s %s clips=%d morph_targets=%d skinned=%s materials=%d" % (
            k, d["file"], len(d["clips"]), d["targets"], d["skinned"], len(d["materials"])))
    r = subprocess.run(["java", "-jar", a.bob, "--root", out, "--platform", "x86_64-linux", "--variant", "debug",
                        "--archive", "--bundle-output", os.path.join(out, "bundle"), "build", "bundle"],
                       capture_output=True, text=True)
    open(os.path.join(out, "bob.log"), "w").write(r.stdout + r.stderr)
    errors = [l for l in (r.stdout + r.stderr).splitlines() if "ERROR" in l]
    print("BOB exit=%d errors=%d" % (r.returncode, len(errors)))
    for l in errors[:10]:
        print("  " + l)
    if r.returncode != 0:
        print("VERDICT FAIL"); return 1
    if not a.engine_run:
        print("VERDICT BUILD_ONLY (engine not run)"); return 0
    exe = [os.path.join(dp, f) for dp, _, fs in os.walk(os.path.join(out, "bundle")) for f in fs if f.endswith(".x86_64")][0]
    log = []
    p = subprocess.Popen([exe], cwd=os.path.dirname(exe), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    t0 = time.time()
    assert p.stdout is not None
    for line in p.stdout:
        line = line.rstrip("\n"); log.append(line)
        m = re.search(r"RT_SHOT\s+(\S+)", line)
        if m and a.shot_cmd:
            cmd = a.shot_cmd.format(out=os.path.join(out, "shot_%s.png" % m.group(1)))
            threading.Thread(target=lambda c=cmd: (time.sleep(0.3), subprocess.run(c, shell=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))).start()
        if time.time() - t0 > a.timeout:
            p.kill(); log.append("RT_TIMEOUT"); break
    p.wait(); time.sleep(1.5)
    open(os.path.join(out, "engine.log"), "w").write("\n".join(log) + "\n")
    ignore = ("web-server", "gamepad", "swapchain")
    eng_err = [l for l in log if l.startswith(("ERROR", "WARNING")) and not any(i in l for i in ignore)]
    missing = [l for l in eng_err if "has no animation named" in l]
    targets = next((int(l.split()[-1]) for l in log if "RT_TARGETS" in l), -1)
    morph_max = next((float(l.split()[-1]) for l in log if "RT_MORPH_MAX" in l), 0.0)
    done = any("RT_DONE" in l for l in log)
    tried = sum(1 for l in log if "RT_CLIP " in l)
    print("ENGINE done=%s errors=%d clips_tried=%d clips_missing=%d morph_targets=%d (glb %d) morph_max_in_clips=%.3f" % (
        done, len(eng_err), tried, len(missing), targets, info["driver"]["targets"], morph_max))
    for l in eng_err[:10]:
        print("  " + l)
    ok = (done and not eng_err and tried == len(info["driver"]["clips"]) + len(info["kart"]["clips"])
          and targets == info["driver"]["targets"] and (morph_max > 0.5 or info["driver"]["targets"] == 0))
    print("VERDICT %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
