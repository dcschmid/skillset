#!/usr/bin/env python3
"""Rebuild a Forma source and prove it still produces the approved Forma export, part by part.

usage: python3 forma_rebuild_check.py SOURCE.forma APPROVED_forma.glb [--out result.json] [--forma /path/to/forma]

System Python with numpy; needs the `forma` CLI. Writes nothing except --out (the rebuild goes to a temp dir).
Forma (0.4.2) writes vertices in a different order on every run and may split a flat polygon along the other
diagonal, so rebuilt GLBs are never byte-identical. This compares SURFACES per part (glTF node, matched by name):
unique vertex set, area per face plane, enclosed volume, plus strict cleanliness and material names.
Verdict SURFACE_IDENTICAL (exit 0) or DIFFERENT (exit 1). Origin: Mika Blaze pilot check_forma_rebuild.py.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltf_eval import GLB  # noqa: E402


def parts(path):
    g = GLB(path)
    out = {}
    for nd in g.N:
        if "mesh" not in nd:
            continue
        pr = g.g["meshes"][nd["mesh"]]["primitives"][0]
        P = g.acc(pr["attributes"]["POSITION"])
        idx = g.acc(pr["indices"]).astype(np.int64)
        out[nd["name"]] = P[idx.reshape(-1, 3)]
    return out, [m.get("name") for m in g.g.get("materials", [])]


def surface(t):
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    a2 = np.linalg.norm(n, axis=1)
    ok = a2 > 1e-12
    nn = n[ok] / a2[ok, None]
    d = np.einsum("ij,ij->i", nn, t[ok, 0])
    planes = {}
    for k, ar in zip(map(tuple, np.round(np.c_[nn, d], 3)), a2[ok] / 2):
        planes[k] = planes.get(k, 0.0) + ar
    return {"verts": np.unique(np.round(t.reshape(-1, 3), 5), axis=0), "area": a2.sum() / 2,
            "volume": np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6, "planes": planes, "tris": len(t)}


def compare(a, b):
    A, B = surface(a), surface(b)
    same_v = A["verts"].shape == B["verts"].shape and np.array_equal(A["verts"], B["verts"])
    pd = max([abs(A["planes"].get(k, 0) - B["planes"].get(k, 0)) for k in set(A["planes"]) | set(B["planes"])] or [0.0])
    same_tri = a.shape == b.shape and np.allclose(np.sort(np.round(a.reshape(len(a), 9), 5), 0), np.sort(np.round(b.reshape(len(b), 9), 5), 0))
    return {"triangles": [A["tris"], B["tris"]], "vertex_set_identical": bool(same_v), "max_plane_area_diff": float(pd),
            "volume_diff": float(abs(A["volume"] - B["volume"])), "same_triangulation": bool(same_tri)}


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("source")
    ap.add_argument("approved")
    ap.add_argument("--out")
    ap.add_argument("--forma", default=os.environ.get("FORMA", "forma"))
    a = ap.parse_args()
    ver = subprocess.run([a.forma, "--version"], capture_output=True, text=True).stdout.strip()
    with tempfile.TemporaryDirectory() as td:
        glb = os.path.join(td, "rebuild.glb")
        r = subprocess.run([a.forma, "eval", "--strict", "--scene", "--out", glb, a.source], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(glb):
            print(r.stdout[-2000:], r.stderr[-2000:])
            print("VERDICT DIFFERENT (rebuild failed)")
            sys.exit(1)
        new, mats_new = parts(glb)
    old, mats_old = parts(a.approved)
    lines = [ln for ln in r.stdout.splitlines() if "WT=" in ln]
    res = {n: compare(new[n], old[n]) for n in old if n in new}
    same = sorted(n for n, v in res.items() if v["vertex_set_identical"] and v["max_plane_area_diff"] < 1e-9 and v["volume_diff"] < 1e-9)
    out = {"forma": ver, "source": a.source, "approved": a.approved,
           "parts_strict_clean": sum("WT=ok NM=0 B=0" in ln for ln in lines), "parts_reported": len(lines),
           "parts_approved": len(old), "parts_rebuilt": len(new),
           "missing_parts": sorted(set(old) - set(new)), "new_parts": sorted(set(new) - set(old)),
           "materials_identical": mats_new == mats_old, "surface_identical": len(same),
           "retriangulated_only": sorted(n for n in same if not res[n]["same_triangulation"]),
           "different_surface": sorted(set(res) - set(same)), "per_part": res}
    ok = not out["missing_parts"] and not out["new_parts"] and not out["different_surface"] and out["materials_identical"]
    out["verdict"] = "SURFACE_IDENTICAL" if ok else "DIFFERENT"
    if a.out:
        json.dump(out, open(a.out, "w"), indent=1)
    print(f"{ver}: strict clean {out['parts_strict_clean']}/{out['parts_reported']}, surface identical {out['surface_identical']}/{out['parts_approved']},"
          f" retriangulated {out['retriangulated_only']}, different {out['different_surface']}, missing {out['missing_parts']}, new {out['new_parts']},"
          f" materials identical {out['materials_identical']}")
    print("VERDICT", out["verdict"])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
