#!/usr/bin/env python3
"""Render review views of a multi-part Forma source with Forma's own renderer.

usage: python3 forma_previews.py SOURCE.forma OUT_DIR --kind character|vehicle
                                 [--closeup part,part,...] [--size 2048] [--forma /path/to/forma]

System Python with Pillow; needs the `forma` CLI (FORMA env var or --forma). Read-only on the source.
  character: front, side, back, front_3q (+ closeup_front, closeup_3q, closeup_side when --closeup is given)
  vehicle:   front, side, front_3q, top, rear_3q, rear
Also writes forma_4view.png (the raw first render).

Why it exists: `forma render` draws only the LAST assigned part, in four fixed panels
(F = from -Y, R = from +X, T = from +Z, ISO = from +X/-Y/+Z). The script appends a preview-only union of every
part, rotates it so each wanted view lands in a panel, renders non-strict (coincident faces between separate parts
leave seam edges in a union; each exported part is still checked strictly on its own) and crops / trims the panels.
No geometry is created or altered outside Forma. Part names are every top-level assignment that is not a plain
number (`k = 0.184` scale factors are skipped). Origin: Mika Blaze pilot render_previews_driver/kart.py.
"""
import argparse
import os
import pathlib
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops

BOXES = {"F": (0, 0), "R": (1, 0), "T": (0, 1), "ISO": (1, 1)}
PASSES = {
    "character": [("all", "rot(0,0,0)", {"F": "front", "R": "side"}),
                  ("all", "rot(0,0,90)", {"ISO": "front_3q"}),
                  ("all", "rot(0,0,180)", {"F": "back"}),
                  ("closeup", "rot(0,0,0)", {"F": "closeup_front", "R": "closeup_side"}),
                  ("closeup", "rot(0,0,28)", {"F": "closeup_3q"})],
    "vehicle": [("all", "rot(0,0,0)", {"F": "front", "R": "side", "ISO": "front_3q"}),
                ("all", "rot(0,0,-90)", {"T": "top", "ISO": "rear_3q"}),
                ("all", "rot(0,0,180)", {"F": "rear"})],
}


def part_names(code):
    names = []
    for m in re.finditer(r"^([A-Za-z_]\w*)\s*=\s*(.*)$", code, re.M):
        name, rhs = m.group(1), m.group(2).strip()
        if re.fullmatch(r"[-+]?\d+(\.\d*)?([eE][-+]?\d+)?", rhs):
            continue
        if name not in names:
            names.append(name)
    return names


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("source")
    ap.add_argument("out_dir")
    ap.add_argument("--kind", choices=sorted(PASSES), required=True)
    ap.add_argument("--closeup", default="", help="comma list of parts for the face close-up (head, eyes, brows, mouth, hair ...)")
    ap.add_argument("--size", type=int, default=2048, help="full 4-panel image size (forma caps it at 2048)")
    ap.add_argument("--forma", default=os.environ.get("FORMA", "forma"))
    a = ap.parse_args()
    src = pathlib.Path(a.source)
    out = pathlib.Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    code = src.read_text()
    parts = part_names(code)
    close = [p for p in a.closeup.split(",") if p]
    unknown = [p for p in close if p not in parts]
    if unknown:
        sys.exit(f"unknown close-up parts: {unknown}")
    groups = {"all": parts, "closeup": [p for p in parts if p in close]}
    for i, (grp, rot, wanted) in enumerate(PASSES[a.kind]):
        names = groups[grp]
        if not names:
            continue
        union = names[0] + "".join(f" | add({p})" for p in names[1:])
        with tempfile.TemporaryDirectory() as td:
            f = pathlib.Path(td) / "preview.forma"
            f.write_text(code + f"\n__preview = {union} | {rot}\n")
            png = pathlib.Path(td) / "grid.png"
            r = subprocess.run([a.forma, "render", "--no-strict", "--size", str(a.size), "--out", str(png), str(f)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                sys.exit(r.stdout + r.stderr)
            im = Image.open(png).convert("RGB")
            panel = im.width // 2
            if i == 0:
                im.save(out / "forma_4view.png")
            for key, name in wanted.items():
                cx, cy = BOXES[key]
                v = im.crop((cx * panel + 2, cy * panel + 24, (cx + 1) * panel - 2, (cy + 1) * panel - 2))
                bg = v.getpixel((4, v.height - 4))
                d = ImageChops.difference(v, Image.new("RGB", v.size, bg)).convert("L").point(lambda x: 255 if x > 18 else 0)
                box = d.getbbox() or (0, 0, v.width, v.height)
                pad = 24
                v.crop((max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, v.width), min(box[3] + pad, v.height))).save(out / f"{name}.png")
                print("wrote", out / f"{name}.png")
    print("PREVIEWS_DONE", len(parts), "parts")


if __name__ == "__main__":
    main()
