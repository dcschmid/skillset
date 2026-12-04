#!/usr/bin/env python3
"""Scaffold a new driver production folder from the five inputs. Creates folders and the brief; models nothing.

usage: python3 new_driver.py --root PROJECT --id 02 --name "Nova Pulse" --genre "Synthwave"
                             --reference /path/to/sheet.png (--personality TEXT | --personality-file FILE)
                             [--vehicle kart] [--dry-run]

System Python, standard library only. Non-destructive: refuses if the driver ID or folder already exists, never
touches other drivers, copies (never moves) the reference sheet. Creates
  PROJECT/drivers/NN-slug/{reference,source/forma,source/blender,exports,previews,documentation}
  PROJECT/drivers/NN-slug/documentation/DRIVER_BRIEF.md   (inputs filled in, design-lock sections to complete)
  PROJECT/work/NN-slug/                                   (temporary working area; deleted after final approval)
Prints the paths and the next step.
"""
import argparse
import datetime
import hashlib
import json
import pathlib
import re
import shutil
import sys
import unicodedata

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
SUBDIRS = ["reference", "source/forma", "source/blender", "exports", "previews", "documentation"]


def slugify(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    if not s:
        raise SystemExit(f"cannot derive a slug from name {name!r}")
    return s


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--root", required=True, help="project root that holds drivers/ (created if missing)")
    ap.add_argument("--id", required=True, help="two-digit driver number, e.g. 02")
    ap.add_argument("--name", required=True)
    ap.add_argument("--genre", required=True)
    ap.add_argument("--reference", required=True, help="approved master reference sheet (image file)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--personality")
    g.add_argument("--personality-file")
    ap.add_argument("--vehicle", default="kart")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    if not re.fullmatch(r"\d{2}", a.id):
        raise SystemExit("--id must be two digits, e.g. 02")
    ref = pathlib.Path(a.reference).expanduser().resolve()
    if not ref.is_file():
        raise SystemExit(f"reference sheet not found: {ref}")
    if ref.suffix.lower() not in {".png", ".webp", ".jpg", ".jpeg"}:
        raise SystemExit(f"reference sheet must be png/webp/jpg, got {ref.suffix}")
    personality = a.personality if a.personality else pathlib.Path(a.personality_file).read_text().strip()
    if not personality.strip():
        raise SystemExit("personality / biography is empty")

    root = pathlib.Path(a.root).expanduser().resolve()
    drivers = root / "drivers"
    slug = slugify(a.name)
    folder = drivers / f"{a.id}-{slug}"
    file_slug = slug.replace("-", "_")
    taken = sorted(p.name for p in drivers.glob(f"{a.id}-*")) if drivers.is_dir() else []
    if taken:
        raise SystemExit(f"driver ID {a.id} already used: {taken}")
    if folder.exists():
        raise SystemExit(f"folder exists: {folder}")
    roster = sorted(p.name for p in drivers.iterdir() if p.is_dir() and re.match(r"\d{2}-", p.name)) if drivers.is_dir() else []

    std = json.loads((ASSETS / "animation_standard.json").read_text())
    rows = "\n".join(f"| `{c['name']}` | |" for c in std["clips"])
    sha = hashlib.sha256(ref.read_bytes()).hexdigest()
    ref_name = f"{file_slug}_reference_sheet{ref.suffix.lower()}"
    brief = (ASSETS / "driver_brief_template.md").read_text()
    for k, v in {"ID": a.id, "NAME": a.name, "SLUG": file_slug, "GENRE": a.genre, "VEHICLE": a.vehicle,
                 "REFERENCE": ref_name, "REFERENCE_SHA": sha, "DATE": datetime.date.today().isoformat(),
                 "PERSONALITY": personality, "ROSTER": ", ".join(roster) or "none yet", "CLIP_ROWS": rows}.items():
        brief = brief.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{\w+\}\}", brief)
    if left:
        raise SystemExit(f"template placeholders not filled: {left}")

    work = root / "work" / folder.name
    print("driver folder:", folder)
    print("work area:    ", work)
    print("slug:         ", file_slug, "(files: {0}_driver.forma, {0}_{1}.forma, {0}_master.blend, {0}_driver.glb, {0}_{1}.glb)".format(file_slug, a.vehicle))
    print("roster:       ", roster or "none")
    if a.dry_run:
        print("DRY_RUN nothing written")
        return
    for d in SUBDIRS:
        (folder / d).mkdir(parents=True, exist_ok=False)
    work.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ref, folder / "reference" / ref_name)
    (folder / "documentation" / "DRIVER_BRIEF.md").write_text(brief)
    print("SCAFFOLD_DONE", folder)
    print("next: step 1 of the skill (analyse the reference sheet) and fill documentation/DRIVER_BRIEF.md sections 2-5")


if __name__ == "__main__":
    sys.exit(main())
