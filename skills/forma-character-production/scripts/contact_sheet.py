#!/usr/bin/env python3
"""Lay images out in one labelled grid: reference-vs-render comparisons and animation frame sheets.

usage: python3 contact_sheet.py OUT.png IMAGE_OR_DIR [IMAGE_OR_DIR ...] [--cols 4] [--cell 480] [--title TEXT]

System Python with Pillow. Directories contribute their *.png / *.jpg / *.webp files in name order. Each cell is
scaled to fit --cell pixels (aspect kept) on a neutral grey background and labelled with its file name, so a
reviewer (human or agent) can read one image instead of dozens. Put the reference crop first when comparing.
"""
import argparse
import pathlib

from PIL import Image, ImageDraw

EXT = {".png", ".jpg", ".jpeg", ".webp"}


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("out")
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--cell", type=int, default=480)
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    files = []
    for x in a.inputs:
        p = pathlib.Path(x)
        files += sorted(f for f in p.iterdir() if f.suffix.lower() in EXT) if p.is_dir() else [p]
    if not files:
        raise SystemExit("no images")
    cols = min(a.cols, len(files))
    rows = (len(files) + cols - 1) // cols
    lab, top = 18, (28 if a.title else 0)
    sheet = Image.new("RGB", (cols * a.cell, top + rows * (a.cell + lab)), (96, 98, 102))
    dr = ImageDraw.Draw(sheet)
    if a.title:
        dr.text((8, 7), a.title, fill=(255, 255, 255))
    for k, f in enumerate(files):
        im = Image.open(f).convert("RGB")
        im.thumbnail((a.cell - 4, a.cell - 4))
        x, y = (k % cols) * a.cell, top + (k // cols) * (a.cell + lab)
        sheet.paste(im, (x + (a.cell - im.width) // 2, y + lab + (a.cell - im.height) // 2))
        dr.text((x + 4, y + 3), f.stem[:60], fill=(255, 255, 255))
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out)
    print("SHEET", a.out, len(files), "images", f"{sheet.width}x{sheet.height}")


if __name__ == "__main__":
    main()
