#!/usr/bin/env python3
"""Silhouette width profile: reference figure vs render, row by row, in sheet units.

usage: python3 profile_cmp.py REF.png RENDER.png [--height 263.5] [--z0 0] [--z1 260] [--step 6] [--json OUT.json]

System Python (numpy, Pillow); read-only. Both images are cropped to their own silhouette and scaled so the figure is
`--height` units tall (ground z = 0). Reference background = near-white pixels; render background = alpha < 128
(film-transparent render) or near-white if the image has no alpha. For every height the filled runs are printed as
[left, right] around the horizontal centre of the silhouette, e.g. `z 220 REF [-34,+34] OURS [-20,+20]`.
Per row, delta = (ours outer width) - (reference outer width). Prints `MAXDELTA` and the five worst rows.

Use it before and after a geometry change: it measures shape, not light, so a lighting change cannot fake an
improvement. Limits: the centre is the bounding-box centre, so a one-sided protrusion (a flying scarf tail, a
holster) shifts it; side views of figures whose front and back silhouettes differ need care. Reference crops of
~270 px give ~1 unit resolution, not better.
"""
import argparse
import json
import sys

import numpy as np
from PIL import Image


def ref_mask(path):
    a = np.array(Image.open(path).convert("RGB")).astype(int)
    return ~((a.min(2) > 222) & ((a.max(2) - a.min(2)) < 16))


def render_mask(path):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA") or "transparency" in im.info:
        return np.array(im.convert("RGBA"))[:, :, 3] > 128
    return ref_mask(path)


def runs(m, z, height):
    ys, xs = np.where(m)
    if not len(ys):
        return []
    top, bot = ys.min(), ys.max()
    s = height / max(1, bot - top)
    c = (xs.min() + xs.max()) / 2
    row = int(round(bot - z / s))
    if row < 0 or row >= m.shape[0]:
        return []
    r = m[row]
    out, i = [], 0
    while i < len(r):
        if r[i]:
            j = i
            while j < len(r) and r[j]:
                j += 1
            out.append(((i - c) * s, (j - 1 - c) * s))
            i = j
        else:
            i += 1
    return out


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("ref")
    ap.add_argument("render")
    ap.add_argument("--height", type=float, default=263.5, help="figure height in sheet units (default 263.5)")
    ap.add_argument("--z0", type=float, default=0.0)
    ap.add_argument("--z1", type=float)
    ap.add_argument("--step", type=float, default=6.0)
    ap.add_argument("--json")
    a = ap.parse_args()
    R, C = ref_mask(a.ref), render_mask(a.render)
    if not R.any() or not C.any():
        print("FAIL empty silhouette in " + ("reference" if not R.any() else "render"))
        sys.exit(1)
    z1 = a.z1 if a.z1 is not None else a.height - a.step / 2
    fmt = lambda rs: " ".join(f"[{l:+.0f},{r:+.0f}]" for l, r in rs)
    rows, z = [], z1
    while z >= a.z0 - 1e-9:
        rr, cc = runs(R, z, a.height), runs(C, z, a.height)
        wr = (rr[-1][1] - rr[0][0]) if rr else 0.0
        wc = (cc[-1][1] - cc[0][0]) if cc else 0.0
        rows.append({"z": round(z, 2), "ref": rr, "ours": cc, "delta": round(wc - wr, 2)})
        print(f"z{z:6.1f} REF {fmt(rr):40s} OURS {fmt(cc):40s} d{wc - wr:+5.0f}")
        z -= a.step
    worst = sorted(rows, key=lambda r: -abs(r["delta"]))[:5]
    print("WORST " + "  ".join(f"z{r['z']:.0f}:{r['delta']:+.0f}" for r in worst))
    print(f"MAXDELTA {max(abs(r['delta']) for r in rows):.1f} units")
    if a.json:
        with open(a.json, "w") as f:
            json.dump({"ref": a.ref, "render": a.render, "height": a.height, "rows": rows}, f, indent=1)


if __name__ == "__main__":
    main()
