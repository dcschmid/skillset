#!/usr/bin/env python3
"""test_skill.py — self-test of forma-character-production. Non-destructive (temp dirs only).

1. static: frontmatter, references linked and with Contents, animation standard = the 25 required names,
   py_compile of every script, the mono() snippet in references/animation.md really is monotone and loop-closed
2. system Python on generated fixtures: validate_glb PASS / FAIL, compare_glb IDENTICAL / DIFFERENT,
   compare_signatures verdicts, new_driver scaffold + refusals, check_driver_dir scaffold / final / leftovers,
   contact_sheet
3. forma (SKIP without the CLI): build a two-part model, forma_previews, forma_rebuild_check identical / different
4. Blender end-to-end (SKIP without blender): fixture master with all 25 clips -> bake_export -> validate_glb PASS,
   driven shape key baked, design_signature stable, render_clip_frames writes frames
5. V2.0 modelling tools: profile_cmp width delta on synthetic silhouettes; mesh_lib builders give closed meshes and
   retire() parks the replaced part (Blender, SKIP without it)
Prints PASS / FAIL / SKIP per check; exit 0 only if nothing failed and at least one check ran.
Usage: python3 tests/test_skill.py [--no-blender]   (or NO_BLENDER=1)
"""
import json
import os
import pathlib
import py_compile
import re
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
S = ROOT / "scripts"
NO_BLENDER = "--no-blender" in sys.argv or os.environ.get("NO_BLENDER") == "1"
n_pass = n_fail = n_skip = 0
REQUIRED = ["drive_idle", "accelerate", "steer_left", "steer_right", "brake", "drift_left", "drift_right", "bump_left",
            "bump_right", "jump_airborne", "jump_landing", "boost", "reverse", "standing_idle", "victory_podium",
            "victory_jubilation", "victory_idle", "defeat", "defeat_idle", "angry_reaction", "character_select",
            "seated_victory", "seated_defeat", "seated_frustration", "seated_pre_race"]


def check(name, ok, detail=""):
    global n_pass, n_fail
    if ok:
        n_pass += 1
        print(f"PASS {name}")
    else:
        n_fail += 1
        print(f"FAIL {name} {detail}".rstrip())


def skip(name, why):
    global n_skip
    n_skip += 1
    print(f"SKIP {name}: {why}")


def run(*args, cwd=None):
    return subprocess.run([str(a) for a in args], capture_output=True, text=True, cwd=cwd, timeout=900)


def py(script, *args):
    return run(sys.executable, S / script, *args)


# ------------------------------------------------------------------ 1. static
skill = (ROOT / "SKILL.md").read_text()
fm = re.match(r"^---\n(.*?)\n---\n", skill, re.S)
check("frontmatter.present", bool(fm))
front = fm.group(1) if fm else ""
check("frontmatter.name_matches_dir", re.search(r"^name: forma-character-production$", front, re.M) is not None)
desc = re.search(r"description: >\n(.*)", front, re.S)
d = " ".join(desc.group(1).split()) if desc else ""
check("description.length", 200 < len(d) < 1536, str(len(d)))
check("description.no_angle_brackets", "<" not in d and ">" not in d)
check("description.third_person", d.startswith("Produces"))
check("skill_md.under_500_lines", skill.count("\n") < 500, str(skill.count("\n")))
check("skill_md.when_to_use", "## When to use / Do not use" in skill)
for f in sorted((ROOT / "references").glob("*.md")):
    rel = f"references/{f.name}"
    check(f"linked {rel}", rel in skill)
    text = f.read_text()
    if text.count("\n") > 100:
        check(f"contents {rel}", "## Contents" in text)
for f in [ROOT / "profiles" / "riff-racers.md", ROOT / "assets" / "animation_standard.json", ROOT / "assets" / "driver_brief_template.md"]:
    check(f"exists+linked {f.relative_to(ROOT)}", f.exists() and (f.name in skill))
for f in sorted(S.glob("*.py")):
    check(f"linked scripts/{f.name}", f"scripts/{f.name}" in skill)
std = json.loads((ROOT / "assets" / "animation_standard.json").read_text())
names = [c["name"] for c in std["clips"]]
check("standard.exact_25_names", names == REQUIRED, str(set(names) ^ set(REQUIRED)))
check("standard.groups", sum(c["group"] == "driving" for c in std["clips"]) == 13 and sum(c["group"] == "personality" for c in std["clips"]) == 12)
check("standard.fields", all({"stance", "playback", "vehicle_track", "start", "end", "intent"} <= set(c) for c in std["clips"])
      and all(c["playback"] in ("loop", "once", "hold") for c in std["clips"]))
check("standard.vehicle_tracks", [c["name"] for c in std["clips"] if c["vehicle_track"]] ==
      [n for n in REQUIRED if not n.startswith(("standing", "victory", "defeat", "angry", "character"))])
anim_md = (ROOT / "references" / "animation.md").read_text()
check("animation_md.lists_every_clip", all(f"`{n}`" in anim_md for n in REQUIRED))
for f in sorted(list(S.glob("*.py")) + list((ROOT / "tests").glob("*.py"))):
    try:
        py_compile.compile(str(f), doraise=True)
        check(f"compile {f.relative_to(ROOT)}", True)
    except py_compile.PyCompileError as e:
        check(f"compile {f.relative_to(ROOT)}", False, str(e))
code = re.search(r"```python\n(def mono.*?)```", anim_md, re.S)
if code:
    ns = {}
    exec(code.group(1), ns)
    mono = ns["mono"]
    ts, vs = [0, 1, 2, 3], [0.0, 1.0, 1.0, 3.0]
    samples = [mono(ts, vs, i / 100) for i in range(301)]
    check("mono.passes_keys", all(abs(mono(ts, vs, t) - v) < 1e-12 for t, v in zip(ts, vs)))
    check("mono.no_overshoot", all(0.0 - 1e-12 <= s <= 3.0 + 1e-12 for s in samples) and all(abs(mono(ts, vs, 1 + i / 100) - 1.0) < 1e-12 for i in range(101)))
    lt, lv = [0, 1, 2], [0.0, 1.0, 0.0]
    check("mono.periodic_seam", abs(mono(lt, lv, 1.999999, period=2) - mono(lt, lv, 0.0, period=2)) < 1e-4)
else:
    check("mono.snippet_present", False)

# ------------------------------------------------------------------ 2. fixtures (system Python)
try:
    import numpy as np
except ImportError:
    np = None
tmp = pathlib.Path(tempfile.mkdtemp(prefix="fcp_test_"))


def write_glb(path, nodes, meshes, accessors_data, animations, skins=None, extra_json=None):
    """accessors_data: list of (np.array, componentType, type). Builds one buffer, one view per accessor."""
    binbuf, views, accs = bytearray(), [], []
    for arr, ct, typ in accessors_data:
        while len(binbuf) % 4:
            binbuf += b"\0"
        raw = arr.tobytes()
        views.append({"buffer": 0, "byteOffset": len(binbuf), "byteLength": len(raw)})
        a = {"bufferView": len(views) - 1, "componentType": ct, "count": int(arr.shape[0]), "type": typ}
        if typ in ("SCALAR",) and ct == 5126:
            a["min"], a["max"] = [float(arr.min())], [float(arr.max())]
        if typ == "VEC3" and ct == 5126:
            a["min"], a["max"] = arr.min(0).tolist(), arr.max(0).tolist()
        accs.append(a)
        binbuf += raw
    while len(binbuf) % 4:
        binbuf += b"\0"
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": nodes, "meshes": meshes,
         "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(binbuf)}], "animations": animations,
         "materials": [{"name": "mat_a", "pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.1, 0.1, 1]}}]}
    if skins:
        g["skins"] = skins
    g.update(extra_json or {})
    js = json.dumps(g).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    data = struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(binbuf)) + struct.pack("<II", len(js), 0x4E4F534A) + js \
        + struct.pack("<II", len(binbuf), 0x004E4942) + bytes(binbuf)
    pathlib.Path(path).write_bytes(data)


def box_pts(sx, sy, sz, y0=0.0):
    return np.array([[x, y, z] for x in (-sx, sx) for y in (y0, y0 + sy) for z in (-sz, sz)], np.float32)


BOX_IDX = None if np is None else np.array([0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3], np.uint16)


def make_driver(path, clips, shift=0.0, anim_shift=0.0):
    pts = box_pts(0.25, 1.7, 0.15)
    pts[0, 0] += shift
    acc = [(pts, 5126, "VEC3"), (BOX_IDX, 5123, "SCALAR"), (np.zeros((8, 4), np.uint8), 5121, "VEC4"),
           (np.tile(np.array([[1, 0, 0, 0]], np.float32), (8, 1)), 5126, "VEC4"), (np.full((8, 3), 0.01, np.float32), 5126, "VEC3"),
           (np.eye(4, dtype=np.float32).reshape(1, 16).repeat(2, 0), 5126, "MAT4")]
    anims = []
    for name in clips:
        dur = next(c["pilot_duration_s"] for c in std["clips"] if c["name"] == name)
        k = int(round(dur * 60)) + 1
        t = np.linspace(0, dur, k).astype(np.float32)
        tr = np.zeros((k, 3), np.float32)
        tr[:, 1] = np.sin(np.linspace(0, np.pi, k)) * 0.05 + anim_shift
        w = (np.sin(np.linspace(0, np.pi, k)) * 0.8).astype(np.float32)
        acc += [(t, 5126, "SCALAR"), (tr, 5126, "VEC3"), (w, 5126, "SCALAR")]
        i = len(acc)
        anims.append({"name": name, "samplers": [{"input": i - 3, "output": i - 2, "interpolation": "LINEAR"},
                                                 {"input": i - 3, "output": i - 1, "interpolation": "LINEAR"}],
                      "channels": [{"sampler": 0, "target": {"node": 2, "path": "translation"}},
                                   {"sampler": 1, "target": {"node": 1, "path": "weights"}}]})
    nodes = [{"name": "Rig", "children": [1, 2]}, {"name": "Body", "mesh": 0, "skin": 0},
             {"name": "root", "children": [3]}, {"name": "pelvis"}]
    meshes = [{"name": "Body", "extras": {"targetNames": ["smile"]}, "weights": [0.0],
               "primitives": [{"attributes": {"POSITION": 0, "JOINTS_0": 2, "WEIGHTS_0": 3}, "indices": 1, "material": 0, "targets": [{"POSITION": 4}]}]}]
    write_glb(path, nodes, meshes, acc, anims, skins=[{"joints": [2, 3], "inverseBindMatrices": 5}])


def make_vehicle(path, clips, animate_wheel=False):
    acc = [(box_pts(0.5, 0.3, 1.0), 5126, "VEC3"), (BOX_IDX, 5123, "SCALAR"), (box_pts(0.1, 0.56, 0.28), 5126, "VEC3")]
    anims = []
    for name in clips:
        dur = next(c["pilot_duration_s"] for c in std["clips"] if c["name"] == name)
        k = int(round(dur * 60)) + 1
        t = np.linspace(0, dur, k).astype(np.float32)
        q = np.tile(np.array([[0, 0, 0, 1]], np.float32), (k, 1))
        acc += [(t, 5126, "SCALAR"), (q, 5126, "VEC4")]
        i = len(acc)
        ch = [{"sampler": 0, "target": {"node": 1, "path": "rotation"}}]
        if animate_wheel:
            ch.append({"sampler": 0, "target": {"node": 3, "path": "rotation"}})
        anims.append({"name": name, "samplers": [{"input": i - 2, "output": i - 1, "interpolation": "LINEAR"}], "channels": ch})
    nodes = [{"name": "root", "children": [1]}, {"name": "chassis", "children": [2, 3]},
             {"name": "kart_body_shell", "mesh": 0}, {"name": "wheel_fl", "children": [4]}, {"name": "kart_wheel_fl", "mesh": 1}]
    meshes = [{"name": "kart_body_shell", "primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}]},
              {"name": "kart_wheel_fl", "primitives": [{"attributes": {"POSITION": 2}, "indices": 1, "material": 0}]}]
    write_glb(path, nodes, meshes, acc, anims)


if np is None:
    skip("fixtures", "numpy not installed")
else:
    VEH = [c["name"] for c in std["clips"] if c["vehicle_track"]]
    dr, vh = tmp / "t_driver.glb", tmp / "t_kart.glb"
    make_driver(dr, REQUIRED)
    make_vehicle(vh, VEH)
    r = py("validate_glb.py", "--driver", dr, "--vehicle", vh, "--out", tmp / "v.json")
    check("validate_glb.pass_on_complete_pair", r.returncode == 0 and "VERDICT PASS" in r.stdout, r.stdout[-600:])
    make_driver(tmp / "miss.glb", [n for n in REQUIRED if n != "boost"])
    r = py("validate_glb.py", "--driver", tmp / "miss.glb", "--vehicle", vh)
    check("validate_glb.fail_on_missing_clip", r.returncode == 1 and "missing ['boost']" in r.stdout and "pair.durations_match_driver" in r.stdout)
    make_vehicle(tmp / "wheel.glb", VEH, animate_wheel=True)
    r = py("validate_glb.py", "--driver", dr, "--vehicle", tmp / "wheel.glb")
    check("validate_glb.fail_on_animated_wheel", r.returncode == 1 and "FAIL  vehicle.gameplay_nodes_not_animated" in r.stdout)
    r = py("validate_glb.py", "--driver", dr, "--max-tris-driver", "5")
    check("validate_glb.fail_on_budget", r.returncode == 1 and "FAIL  driver.triangle_budget" in r.stdout)
    r = py("validate_glb.py", "--driver", dr, "--vehicle", vh, "--max-materials-driver", "1", "--max-materials-vehicle", "1")
    check("validate_glb.material_budget_pass", r.returncode == 0 and "PASS  driver.material_budget" in r.stdout)
    r = py("validate_glb.py", "--driver", dr, "--max-materials-driver", "0")
    check("validate_glb.fail_on_material_budget", r.returncode == 1 and "FAIL  driver.material_budget" in r.stdout)

    r = py("compare_glb.py", dr, dr)
    check("compare_glb.identical", r.returncode == 0 and "VERDICT IDENTICAL" in r.stdout, r.stdout[-400:])
    make_driver(tmp / "moved.glb", REQUIRED, shift=0.001)
    r = py("compare_glb.py", dr, tmp / "moved.glb")
    check("compare_glb.detects_1mm_vertex", r.returncode == 1 and "geometry changed: Body" in r.stdout)
    make_driver(tmp / "anim.glb", REQUIRED, anim_shift=0.002)
    r = py("compare_glb.py", dr, tmp / "anim.glb")
    check("compare_glb.detects_clip_change", r.returncode == 1 and "clip changed: drive_idle" in r.stdout)

    sig = {"meshes": {"Body": {"geo": "a", "uv": {}}}, "materials": {"m": "x"}, "actions": {"drive_idle": {"keys": "k"}},
           "images": {"pal": {"filepath": "/abs/pal.png", "file_sha": "p"}}, "counts": {"objects": 1}}
    (tmp / "a.json").write_text(json.dumps(sig))
    s2 = json.loads(json.dumps(sig))
    s2["images"]["pal"]["filepath"] = "//textures/pal.png"
    s2["counts"]["objects"] = 2
    (tmp / "b.json").write_text(json.dumps(s2))
    r = py("compare_signatures.py", tmp / "a.json", tmp / "b.json")
    check("signatures.path_change_is_note_only", r.returncode == 0 and "VERDICT IDENTICAL" in r.stdout and "NOTE" in r.stdout)
    s2["actions"]["boost"] = {"keys": "n"}
    (tmp / "c.json").write_text(json.dumps(s2))
    r = py("compare_signatures.py", tmp / "a.json", tmp / "c.json")
    check("signatures.additions_need_allow_new", r.returncode == 1 and "ADDITIONS_ONLY" in r.stdout)
    r = py("compare_signatures.py", tmp / "a.json", tmp / "c.json", "--allow-new")
    check("signatures.allow_new", r.returncode == 0)
    s2["meshes"]["Body"]["geo"] = "changed"
    del s2["materials"]["m"]
    (tmp / "d.json").write_text(json.dumps(s2))
    r = py("compare_signatures.py", tmp / "a.json", tmp / "d.json", "--allow-new")
    check("signatures.change_fails_even_with_allow_new", r.returncode == 1 and "meshes/Body [geo]" in r.stdout and "MISSING  materials/m" in r.stdout)

# scaffold + directory checker (standard library only)
proj = tmp / "proj"
(proj / "drivers" / "01-mika-blaze").mkdir(parents=True)
sheet = tmp / "sheet.png"
sheet.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\0" * 64)
base = ["--root", proj, "--name", "Nova Pulse", "--genre", "Synthwave", "--reference", sheet, "--personality", "Cool and precise."]
r = py("new_driver.py", "--id", "02", *base, "--dry-run")
check("new_driver.dry_run_writes_nothing", r.returncode == 0 and not (proj / "drivers" / "02-nova-pulse").exists())
r = py("new_driver.py", "--id", "02", *base)
drv = proj / "drivers" / "02-nova-pulse"
brief = (drv / "documentation" / "DRIVER_BRIEF.md").read_text() if (drv / "documentation" / "DRIVER_BRIEF.md").exists() else ""
check("new_driver.scaffold", r.returncode == 0 and (proj / "work" / "02-nova-pulse").is_dir()
      and (drv / "reference" / "nova_pulse_reference_sheet.png").exists(), r.stdout + r.stderr)
check("new_driver.brief_filled", "Nova Pulse" in brief and "01-mika-blaze" in brief and "{{" not in brief
      and all(f"`{n}`" in brief for n in REQUIRED))
check("new_driver.reference_copied_not_moved", sheet.exists())
r = py("new_driver.py", "--id", "02", *base[:2], "--name", "Other", *base[4:])
check("new_driver.refuses_taken_id", r.returncode != 0 and "already used" in (r.stderr + r.stdout))
r = py("new_driver.py", "--id", "1", *base)
check("new_driver.refuses_bad_id", r.returncode != 0)
r = py("check_driver_dir.py", drv, "--stage", "scaffold")
check("check_driver_dir.scaffold_pass", r.returncode == 0 and "VERDICT PASS" in r.stdout, r.stdout[-500:])
r = py("check_driver_dir.py", drv)
check("check_driver_dir.final_fails_on_missing", r.returncode == 1 and "missing" in r.stdout)
for rel in ["README.md", "source/forma/nova_pulse_driver.forma", "source/forma/nova_pulse_kart.forma",
            "source/forma/forma_export/nova_pulse_driver_forma.glb", "source/forma/forma_export/nova_pulse_kart_forma.glb",
            "source/blender/nova_pulse_master.blend", "exports/nova_pulse_driver.glb", "exports/nova_pulse_kart.glb",
            "previews/nova_pulse_hero.png", "previews/nova_pulse_character_turnaround.png", "previews/nova_pulse_kart_turnaround.png",
            "previews/nova_pulse_expression_sheet.png", "previews/nova_pulse_driving_showcase.mp4",
            "previews/nova_pulse_personality_showcase.mp4", "documentation/CHARACTER_PRODUCTION.md",
            "documentation/animation_inventory.md", "documentation/technical_validation_report.md"]:
    (drv / rel).parent.mkdir(parents=True, exist_ok=True)
    (drv / rel).write_text("x")
shutil.rmtree(proj / "work")
r = py("check_driver_dir.py", drv)
check("check_driver_dir.final_pass", r.returncode == 0 and "VERDICT PASS" in r.stdout, r.stdout[-800:])
# V2.0: Forma optional per asset; a source without its export fails, no Forma at all is a WARN
fsrc, fexp = drv / "source/forma/nova_pulse_kart.forma", drv / "source/forma/forma_export/nova_pulse_kart_forma.glb"
fexp.rename(fexp.with_suffix(".bak"))
r = py("check_driver_dir.py", drv)
check("check_driver_dir.forma_source_needs_export", r.returncode == 1 and "FAIL  approved_forma_export_vehicle" in r.stdout, r.stdout[-500:])
fsrc.rename(fsrc.with_suffix(".bak"))
r = py("check_driver_dir.py", drv)
check("check_driver_dir.blender_only_vehicle_warns", r.returncode == 0 and "WARN  forma_vehicle" in r.stdout, r.stdout[-500:])
fsrc.with_suffix(".bak").rename(fsrc); fexp.with_suffix(".bak").rename(fexp)
(drv / "source" / "blender" / "nova_pulse_master.blend1").write_text("x")
r = py("check_driver_dir.py", drv)
check("check_driver_dir.flags_leftovers", r.returncode == 1 and "FAIL  no_temporary_leftovers" in r.stdout)

try:
    from PIL import Image
    for i, c in enumerate([(200, 30, 30), (30, 30, 200)]):
        Image.new("RGB", (64, 96), c).save(tmp / f"img{i}.png")
    r = py("contact_sheet.py", tmp / "sheet_out.png", tmp / "img0.png", tmp / "img1.png", "--cell", "100", "--title", "t")
    check("contact_sheet.writes", r.returncode == 0 and Image.open(tmp / "sheet_out.png").size == (200, 146))
except ImportError:
    skip("contact_sheet", "Pillow not installed")

# ------------------------------------------------------------------ 3. forma
forma = shutil.which("forma")
if not forma:
    skip("forma", "forma CLI not on PATH")
elif np is None:
    skip("forma", "numpy not installed")
else:
    src = tmp / "mini.forma"
    src.write_text('shell = box(2.0, 3.0, 0.8, z0=0.3) | bevel(vertical, 0.2) | mat("body_red", color=(0.78,0.12,0.12), roughness=0.55)\n'
                   'wheel = cyl(0.35, 0.3, segs=12) | rot(0,90,0) | move(1.1,-1.0,0.35) | mirror(x) | mat("tire", color=(0.2,0.2,0.22))\n'
                   'k = 0.3\nshell = shell | scale(k,k,k)\nwheel = wheel | scale(k,k,k)\n')
    glb = tmp / "mini_forma.glb"
    r = run(forma, "eval", "--strict", "--scene", "--out", glb, src)
    check("forma.builds_fixture", r.returncode == 0 and glb.exists(), r.stdout[-300:] + r.stderr[-300:])
    if glb.exists():
        r = py("forma_rebuild_check.py", src, glb)
        check("forma_rebuild_check.identical", r.returncode == 0 and "SURFACE_IDENTICAL" in r.stdout, r.stdout[-400:])
        mod = tmp / "mini_mod.forma"
        mod.write_text(src.read_text().replace("box(2.0, 3.0", "box(2.1, 3.0"))
        r = py("forma_rebuild_check.py", mod, glb)
        check("forma_rebuild_check.detects_change", r.returncode == 1 and "different ['shell']" in r.stdout, r.stdout[-400:])
        r = py("forma_previews.py", src, tmp / "fp", "--kind", "vehicle", "--size", "512")
        views = {p.stem for p in (tmp / "fp").glob("*.png")}
        check("forma_previews.vehicle_views", r.returncode == 0 and {"front", "side", "top", "rear", "front_3q", "rear_3q"} <= views,
              r.stdout[-300:] + r.stderr[-300:])
        r = py("forma_previews.py", src, tmp / "fp2", "--kind", "character", "--closeup", "nope")
        check("forma_previews.rejects_unknown_part", r.returncode != 0 and "unknown close-up parts" in (r.stdout + r.stderr))

# ------------------------------------------------------------------ 4. Blender end-to-end
blender = shutil.which("blender")
if NO_BLENDER:
    skip("blender e2e", "--no-blender")
elif not blender:
    skip("blender e2e", "blender not on PATH")
elif np is None:
    skip("blender e2e", "numpy not installed")
else:
    fx = tmp / "fixture.blend"
    r = run(blender, "-b", "--factory-startup", "--python", ROOT / "tests" / "blender_fixture.py", "--", fx)
    check("blender.fixture_built", fx.exists() and "FIXTURE_SAVED" in r.stdout, r.stdout[-500:] + r.stderr[-500:])
    if fx.exists():
        sha_before = fx.read_bytes()
        out = tmp / "exp"
        r = run(blender, "-b", fx, "--python", S / "bake_export.py", "--", "--slug", "test", "--out-dir", out,
                "--driver-rig", "Test_rig", "--driver-mesh", "Test_body", "--vehicle-rig", "Test_Kart_rig",
                "--vehicle-bake", "chassis,steer_fl,steer_fr,steering_column,CTRL_steer")
        check("bake_export.runs", "BAKE_DONE 25 clips" in r.stdout, r.stdout[-800:] + r.stderr[-800:])
        check("bake_export.never_saves_master", fx.read_bytes() == sha_before)
        dglb, kglb = out / "test_driver.glb", out / "test_kart.glb"
        if dglb.exists() and kglb.exists():
            r = py("validate_glb.py", "--driver", dglb, "--vehicle", kglb)
            check("e2e.validate_glb_pass", r.returncode == 0, r.stdout[-800:])
            sys.path.insert(0, str(S))
            from gltf_eval import GLB
            g = GLB(dglb)
            body = g.byname["Test_body"]
            _, W = g.pose("drive_idle", g.duration("drive_idle") / 2)
            check("e2e.driven_shape_key_baked", body in W and abs(float(W[body][0]) - 1.0) < 0.02, str(W.get(body)))
            k = GLB(kglb)
            check("e2e.wheel_channels_stripped", not any(k.N[c["target"]["node"]]["name"].startswith("wheel_")
                                                         for a in k.g["animations"] for c in a["channels"]))
            r = py("compare_glb.py", dglb, dglb)
            check("e2e.compare_self_identical", r.returncode == 0)
        sigs = []
        for i in range(2):
            p = tmp / f"sig{i}.json"
            run(blender, "-b", fx, "--python", S / "design_signature.py", "--", p)
            sigs.append(p)
        if all(p.exists() for p in sigs):
            r = py("compare_signatures.py", *sigs)
            check("e2e.design_signature_stable", r.returncode == 0 and "IDENTICAL" in r.stdout, r.stdout[-300:])
        else:
            check("e2e.design_signature_written", False)
        r = run(blender, "-b", fx, "--python", S / "render_clip_frames.py", "--", "--out", tmp / "frames", "--driver-rig", "Test_rig",
                "--driver-mesh", "Test_body", "--vehicle-rig", "Test_Kart_rig", "--clips", "seated_victory,standing_idle",
                "--frames", "2", "--views", "front3q", "--size", "160x180", "--engine", "WORKBENCH")
        frames = sorted((tmp / "frames").rglob("*.png"))
        check("e2e.render_clip_frames", len(frames) == 4 and "RENDER_DONE" in r.stdout, r.stdout[-400:] + r.stderr[-400:])

# ------------------------------------------------------------------ 5. V2.0 modelling tools
try:
    from PIL import Image
except ImportError:
    Image = None
if Image is None or np is None:
    skip("profile_cmp", "numpy / Pillow not installed")
else:
    ref = np.full((200, 200, 3), 255, "uint8"); ref[0:200, 50:150] = (90, 60, 40)          # 100 px wide, 200 tall
    ren = np.zeros((400, 400, 4), "uint8"); ren[0:400, 120:280, 3] = 255                   # 160 / 400 -> 80 units
    Image.fromarray(ref).save(tmp / "pref.png"); Image.fromarray(ren).save(tmp / "pren.png")
    r = py("profile_cmp.py", tmp / "pref.png", tmp / "pren.png", "--height", "200", "--z0", "100", "--z1", "100",
           "--json", tmp / "prof.json")
    rows = json.loads((tmp / "prof.json").read_text())["rows"] if (tmp / "prof.json").exists() else []
    check("profile_cmp.width_delta", r.returncode == 0 and rows and abs(rows[0]["delta"] + 20) <= 2.5, r.stdout[-300:])
if NO_BLENDER or not shutil.which("blender"):
    skip("mesh_lib", "--no-blender" if NO_BLENDER else "blender not on PATH")
else:
    code = tmp / "ml.py"
    code.write_text(
        "import sys, bpy, bmesh\n"
        f"sys.path.insert(0, {str(S)!r})\n"
        "from mesh_lib import *\n"
        "col = bpy.context.scene.collection; bpy.data.materials.new('m')\n"
        "H = [(0, [(0,-10),(6,-8),(9,0),(6,8),(0,10)]), (20, [(0,-12),(8,-9),(11,0),(8,9),(0,12)])]\n"
        "bm = bmesh.new(); loft(bm, [full_ring(lerp_half(H, z), z) for z in (0, 10, 20)], cap0=(0,0,-3), cap1=None)\n"
        "ok = project(bm, bvh_of(bm), [(-3,8),(3,8),(3,12),(-3,12)], 'y', -1, 0.3, 0.8, cuts=1)\n"
        "objs = [to_object('head', bm, 'm', col, scale=0.01)]\n"
        "bm = bmesh.new(); shell(bm, [[(x,-12,z) for x in (-4,0,4)] for z in (0,4)], [[(x,-11,z) for x in (-4,0,4)] for z in (0,4)]); objs.append(to_object('slab', bm, 'm', col))\n"
        "bm = bmesh.new(); tube(bm, [oval(0,0,5,5,z,8) for z in (0,3)], [oval(0,0,4,4,z,8) for z in (0,3)]); objs.append(to_object('tube', bm, 'm', col))\n"
        "bm = bmesh.new(); hull(bm, [(0,0,0),(1,0,0),(0,1,0),(0,0,1),(0.2,0.2,0.2)]); objs.append(to_object('hull', bm, 'm', col))\n"
        "retire(['tube'])\n"
        "print('MESHLIB', ok, [mesh_report(o)[1:] for o in objs], bpy.data.objects['tube_forma'].users_collection[0].name)\n")
    r = run(shutil.which("blender"), "-b", "--factory-startup", "--python", code)
    line = next((ln for ln in r.stdout.splitlines() if ln.startswith("MESHLIB")), "")
    check("mesh_lib.closed_meshes_and_retire",
          line == "MESHLIB True [(0, 0, False), (0, 0, False), (0, 0, False), (0, 0, False)] _replaced_forma",
          line or r.stderr[-400:])

shutil.rmtree(tmp, ignore_errors=True)
print(f"SUMMARY pass={n_pass} fail={n_fail} skip={n_skip}")
sys.exit(1 if n_fail or n_pass == 0 else 0)
