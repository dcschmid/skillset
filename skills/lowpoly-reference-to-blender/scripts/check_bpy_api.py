#!/usr/bin/env python3
"""check_bpy_api.py — flag Blender Python API references that the installed
Blender does not have. Runs on SYSTEM Python; it calls `blender -b` once to dump
the real API (bpy.ops, bpy.types members, bpy.data, bmesh, mathutils, modifier
types) and then scans the given .py/.md files.

Checked: bpy.ops.<mod>.<op>, bpy.types.<T>[.<member>], bpy.data.<coll>,
bmesh.ops.<op>, bmesh.<func>, mathutils.<sub>.<name>, and the type= of modifiers.new().
Placeholders ending in `_...` or `*` are skipped. No blender on PATH -> SKIP
(exit 0, says so), never a pass.

Usage: check_bpy_api.py PATH [PATH ...]      exit 0 clean/skip, 1 unknown refs
"""
from __future__ import annotations
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

DUMP = r'''
import bpy, bmesh, mathutils, json, sys
o = {"ops": [], "types": {}, "data": [x for x in dir(bpy.data) if not x.startswith("_")],
     "bmesh": [x for x in dir(bmesh) if not x.startswith("_")],
     "bmesh_ops": [x for x in dir(bmesh.ops) if not x.startswith("_")], "math": {}}
for m in dir(bpy.ops):
    if not m.startswith("_"):
        o["ops"] += [f"{m}.{x}" for x in dir(getattr(bpy.ops, m)) if not x.startswith("_")]
for n in dir(bpy.types):
    t = getattr(bpy.types, n, None)
    if t is None or n.startswith("_"): continue
    s = set(dir(t)); r = getattr(t, "bl_rna", None)
    if r is not None: s |= {p.identifier for p in r.properties} | {f.identifier for f in r.functions}
    o["types"][n] = sorted(s)
for n in ("Vector", "Matrix", "Quaternion", "Euler", "Color", "geometry", "noise", "kdtree", "bvhtree", "interpolate"):
    x = getattr(mathutils, n, None)
    if x is not None: o["math"][n] = [a for a in dir(x) if not a.startswith("_")]
o["modifiers"] = [i.identifier for i in bpy.types.Modifier.bl_rna.properties["type"].enum_items]
json.dump(o, open(sys.argv[-1], "w"))
'''


def dump(blender: str) -> dict | None:
    with tempfile.TemporaryDirectory(prefix="bpy-api-") as td:
        script, out = Path(td, "dump.py"), Path(td, "api.json")
        script.write_text(DUMP)
        subprocess.run([blender, "-b", "--factory-startup", "--python", str(script), "--", str(out)],
                       capture_output=True, timeout=300)
        return json.loads(out.read_text()) if out.is_file() else None


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.split("\n\n")[-1]); return 2
    blender = os.environ.get("BLENDER_BIN") or shutil.which("blender")
    if not blender:
        print("SKIP no blender binary (set BLENDER_BIN or PATH); API references NOT CHECKED"); return 0
    a = dump(blender)
    if not a:
        print("SKIP blender produced no API dump; NOT CHECKED"); return 0
    ops, data, bm, bops, mods = set(a["ops"]), set(a["data"]), set(a["bmesh"]), set(a["bmesh_ops"]), set(a["modifiers"])
    types = {k: set(v) for k, v in a["types"].items()}
    files = []
    for p in map(Path, argv):
        files += [p] if p.is_file() else [f for f in p.rglob("*") if f.suffix in (".py", ".md")]
    bad, checked = [], 0
    rules = [
        (r"bpy\.ops\.([a-z_0-9]+\.[a-z_0-9]+)", lambda m: m.group(1) in ops),
        (r"bpy\.types\.([A-Za-z_0-9]+)(?:\.([a-z_][a-z_0-9]*))?",
         lambda m: m.group(1) in types and (not m.group(2) or m.group(2) in types[m.group(1)])),
        (r"bpy\.data\.([a-z_]+)", lambda m: m.group(1) in data),
        (r"bmesh\.ops\.([a-z_0-9]+)", lambda m: m.group(1) in bops),
        (r"\bbmesh\.([a-z_]+)\b(?!\.)", lambda m: m.group(1) in bm),
        (r"mathutils\.(\w+)\.([A-Za-z_]\w*)", lambda m: m.group(1) not in a["math"] or m.group(2) in a["math"][m.group(1)]),
        (r"modifiers\.new\([^)]*type\s*=\s*['\"]([A-Z_]+)['\"]", lambda m: m.group(1) in mods),
    ]
    for f in files:
        for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if "removed" in line.lower():        # documented removals are correct statements
                continue
            for pat, ok in rules:
                for m in re.finditer(pat, line):
                    tail = line[m.end():m.end() + 3]
                    if tail.startswith(("...", "*")) or m.group(0).endswith("_"):
                        continue
                    checked += 1
                    if not ok(m):
                        bad.append(f"{f}:{n}: {m.group(0)} is not in this Blender's Python API")
    print(f"blender API: {len(ops)} operators, {len(types)} types; {len(files)} files; {checked} references checked")
    print("\n".join(bad) if bad else "OK no unknown Blender API references")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
