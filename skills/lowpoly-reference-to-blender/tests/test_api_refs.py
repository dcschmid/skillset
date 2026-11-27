#!/usr/bin/env python3
"""test_api_refs.py — runs on system Python. Checks that check_bpy_api.py flags
invented Blender API references and that this skill's own docs and scripts have
none. Needs a blender binary; prints SKIP otherwise (never a pass)."""
import shutil, subprocess, sys, tempfile, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHK = ROOT / "scripts" / "check_bpy_api.py"
if not (shutil.which("blender") or os.environ.get("BLENDER_BIN")):
    print("SKIP no blender binary; API references NOT CHECKED")
    sys.exit(0)
fails = 0
def check(name, ok, detail=""):
    global fails
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  " + detail))
    fails += 0 if ok else 1
d = Path(tempfile.mkdtemp())
(d / "t.py").write_text("import bpy, bmesh\nbpy.ops.mesh.primitive_cube_add()\nbpy.ops.mesh.make_lowpoly()\n"
                        "a = bmesh.calc_area(f)\nobj.modifiers.new(\"d\", type=\"DECIMATE\")\n")
r = subprocess.run([sys.executable, str(CHK), str(d)], capture_output=True, text=True, timeout=400)
check("flags invented operator and bmesh function",
      r.returncode == 1 and "make_lowpoly" in r.stdout and "bmesh.calc_area" in r.stdout
      and "primitive_cube_add" not in r.stdout and "DECIMATE" not in r.stdout, r.stdout[-300:])
r = subprocess.run([sys.executable, str(CHK), str(ROOT / "SKILL.md"), str(ROOT / "references"), str(ROOT / "scripts")],
                   capture_output=True, text=True, timeout=400)
check("skill docs and scripts use only real API", r.returncode == 0, r.stdout[-300:])
print("VERDICT:", "PASS" if not fails else "FAIL")
sys.exit(1 if fails else 0)
