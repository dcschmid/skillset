#!/usr/bin/env python3
"""Check a driver folder against the directory standard and the cleanup rules (step 15 / 16 of the skill).

usage: python3 check_driver_dir.py drivers/NN-slug [--stage scaffold|final] [--vehicle kart] [--blender /path/to/blender]
                                   [--out report.json]

System Python, standard library only; read-only. --stage scaffold checks only the skeleton and the brief.
--stage final (default) also requires every deliverable, forbids temporary leftovers and warns while the work area
still exists. Forma is optional per asset (workflow V2.0): a Forma source needs its approved export and vice versa;
an asset with neither is reported as WARN "Blender-only" (correct only if the brief's component plan says so). --blender additionally opens the master in the background and fails on missing files, absolute paths
and linked libraries (the pilot once shipped absolute texture paths into an old stage folder).
Prints PASS / WARN / FAIL lines and `VERDICT PASS|FAIL`; exit 0 only on PASS.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys

STD_DIRS = ["reference", "source/blender", "exports", "previews", "documentation"]
LEFTOVER = [r"\.blend\d+$", r"\.blend@$", r"(^|/)__pycache__(/|$)", r"(^|/)(build|frames|tmp|temp|_work)(/|$)",
            r"\.unstripped\.glb$", r"\.tmp$", r"(^|/)\.DS_Store$", r"(^|/)untitled[^/]*$", r"\.pyc$"]
results = []


def rec(status, name, detail=""):
    results.append({"status": status, "check": name, "detail": detail})
    print(f"{status:4}  {name}" + (f"  {detail}" if detail else ""))


def need(path, label):
    rec("PASS" if path.exists() else "FAIL", label, str(path.name) if path.exists() else f"missing {path}")


def blender_deps(blender, blend):
    expr = ("import bpy, json, os\n"
            "paths = sorted(set(bpy.utils.blend_paths(absolute=False)))\n"
            "absp = sorted(set(bpy.utils.blend_paths(absolute=True)))\n"
            "out = {'linked_libraries': [l.filepath for l in bpy.data.libraries],"
            " 'absolute': [p for p in paths if not p.startswith('//') and not p.endswith('.blend')],"
            " 'missing': [p for p in absp if not p.endswith('.blend') and not os.path.exists(p)]}\n"
            "print('DEPS ' + json.dumps(out))\n")
    r = subprocess.run([blender, "-b", str(blend), "--python-expr", expr], capture_output=True, text=True, timeout=300)
    line = next((ln for ln in r.stdout.splitlines() if ln.startswith("DEPS ")), None)
    return json.loads(line[5:]) if line else None


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--stage", choices=["scaffold", "final"], default="final")
    ap.add_argument("--vehicle", default="kart")
    ap.add_argument("--blender")
    ap.add_argument("--out")
    a = ap.parse_args()
    d = pathlib.Path(a.folder).resolve()
    m = re.fullmatch(r"(\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)", d.name)
    rec("PASS" if m else "FAIL", "folder_name", d.name if m else f"{d.name} is not NN-driver-name (lowercase, hyphens)")
    if not m or not d.is_dir():
        print("VERDICT FAIL")
        sys.exit(1)
    slug, veh = m.group(2).replace("-", "_"), a.vehicle
    for s in STD_DIRS:
        rec("PASS" if (d / s).is_dir() else "FAIL", f"dir {s}/")
    if not (d / "source" / "forma").is_dir():
        rec("WARN", "dir source/forma/", "absent: no Forma components")
    extra = sorted(p.name for p in d.iterdir() if p.name not in {"README.md", "reference", "source", "exports", "previews", "documentation"})
    rec("WARN" if extra else "PASS", "no_unexpected_top_level_entries", str(extra) if extra else "")
    refs = [p for p in (d / "reference").glob("*") if p.suffix.lower() in {".png", ".webp", ".jpg", ".jpeg"}] if (d / "reference").is_dir() else []
    rec("PASS" if refs else "FAIL", "reference_sheet", ", ".join(p.name for p in refs) or "no image in reference/")
    need(d / "documentation" / "DRIVER_BRIEF.md", "design_lock_brief")

    if a.stage == "final":
        need(d / "README.md", "driver_readme")
        for asset, label in ((f"{slug}_driver", "driver"), (f"{slug}_{veh}", "vehicle")):
            src = d / "source" / "forma" / f"{asset}.forma"
            exp = d / "source" / "forma" / "forma_export" / f"{asset}_forma.glb"
            if src.exists() or exp.exists():
                need(src, f"forma_source_{label}")
                need(exp, f"approved_forma_export_{label}")
            else:
                rec("WARN", f"forma_{label}", "no Forma source or export: Blender-only asset (check the brief's component plan)")
        need(d / "source" / "blender" / f"{slug}_master.blend", "blender_master")
        need(d / "exports" / f"{slug}_driver.glb", "export_driver")
        need(d / "exports" / f"{slug}_{veh}.glb", "export_vehicle")
        for p in (f"{slug}_hero.png", f"{slug}_character_turnaround.png", f"{slug}_{veh}_turnaround.png",
                  f"{slug}_expression_sheet.png", f"{slug}_driving_showcase.mp4", f"{slug}_personality_showcase.mp4"):
            need(d / "previews" / p, f"preview {p}")
        for p in ("CHARACTER_PRODUCTION.md", "animation_inventory.md", "technical_validation_report.md"):
            need(d / "documentation" / p, f"doc {p}")
        files = [p for p in d.rglob("*")]
        bad = sorted(str(p.relative_to(d)) for p in files if any(re.search(rx, str(p.relative_to(d))) for rx in LEFTOVER))
        rec("FAIL" if bad else "PASS", "no_temporary_leftovers", str(bad[:10]) if bad else "")
        empty = sorted(str(p.relative_to(d)) for p in files if p.is_dir() and not any(p.iterdir()))
        rec("WARN" if empty else "PASS", "no_empty_folders", str(empty) if empty else "")
        work = d.parent.parent / "work" / d.name
        rec("WARN" if work.exists() else "PASS", "work_area_removed", f"{work} still exists (delete after final approval)" if work.exists() else "")
        if a.blender:
            blend = d / "source" / "blender" / f"{slug}_master.blend"
            deps = blender_deps(a.blender, blend) if blend.exists() else None
            if deps is None:
                rec("FAIL", "master_dependencies", "could not read the master with Blender")
            else:
                probs = deps["linked_libraries"] + deps["absolute"] + deps["missing"]
                rec("FAIL" if probs else "PASS", "master_dependencies", json.dumps(deps) if probs else "all relative, none missing, no linked libraries")
        else:
            rec("WARN", "master_dependencies", "not checked (pass --blender)")
    total = sum(p.stat().st_size for p in d.rglob("*") if p.is_file())
    verdict = "FAIL" if any(r["status"] == "FAIL" for r in results) else "PASS"
    if a.out:
        json.dump({"folder": str(d), "stage": a.stage, "bytes": total, "checks": results, "verdict": verdict}, open(a.out, "w"), indent=1)
    print(f"size {total / 1e6:.1f} MB")
    print("VERDICT", verdict, f"({sum(r['status'] == 'FAIL' for r in results)} fail, {sum(r['status'] == 'WARN' for r in results)} warn)")
    sys.exit(0 if verdict == "PASS" else 1)


if __name__ == "__main__":
    main()
