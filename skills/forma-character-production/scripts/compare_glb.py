#!/usr/bin/env python3
"""Compare a GLB against an approved GLB: the design-lock check for exports.

usage: python3 compare_glb.py APPROVED.glb CANDIDATE.glb [--tol-mm 0.01] [--samples 12] [--out diff.json]

System Python with numpy. Read-only. Matches nodes, meshes and clips by name and reports:
  geometry   per mesh node: vertex count, triangle count, max vertex deviation (bind space for skinned meshes,
             world space at rest otherwise), independent of vertex order
  materials  baseColor / metallic / roughness / emissive values and texture presence per material name
  rig        joint names of every skin, morph target names
  animation  clip set, durations, and for every common clip the max deviation of every node's world position
             (mm) and every morph weight at --samples evenly spaced times
Verdict: IDENTICAL (all within --tol-mm and exact sets), DIFFERENT otherwise. A clip that exists only in the
candidate is reported (new work), never counted as a regression; a missing or changed approved item is.
Exit 0 on IDENTICAL, 1 on DIFFERENT.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltf_eval import GLB  # noqa: E402


def mesh_nodes(g):
    return {nd.get("name", str(i)): i for i, nd in enumerate(g.N) if "mesh" in nd}


def tri_count(g, i):
    return sum((g.g["accessors"][p["indices"]]["count"] if "indices" in p else g.g["accessors"][p["attributes"]["POSITION"]]["count"]) // 3
               for p in g.g["meshes"][g.N[i]["mesh"]]["primitives"])


def max_point_dev(A, B):
    """Max distance from each point of A to the nearest point of B and back (order independent)."""
    if len(A) == 0 or len(B) == 0:
        return float("inf")
    def one_way(P, Q):
        worst = 0.0
        for s in range(0, len(P), 2048):
            d = np.sqrt(((P[s:s + 2048, None, :] - Q[None, :, :]) ** 2).sum(-1)).min(1)
            worst = max(worst, float(d.max()))
        return worst
    return max(one_way(A, B), one_way(B, A))


def material_values(g):
    out = {}
    for m in g.g.get("materials", []):
        pbr = m.get("pbrMetallicRoughness", {})
        out[m.get("name")] = {"base": [round(x, 5) for x in pbr.get("baseColorFactor", [1, 1, 1, 1])],
                              "metallic": round(pbr.get("metallicFactor", 1.0), 5), "roughness": round(pbr.get("roughnessFactor", 1.0), 5),
                              "emissive": [round(x, 5) for x in m.get("emissiveFactor", [0, 0, 0])],
                              "base_texture": "baseColorTexture" in pbr, "extensions": sorted(m.get("extensions", {}))}
    return out


def morph_names(g):
    names = {}
    for nd in g.N:
        if "mesh" in nd:
            t = g.g["meshes"][nd["mesh"]].get("extras", {}).get("targetNames")
            if t:
                names[nd.get("name")] = t
    return names


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("approved")
    ap.add_argument("candidate")
    ap.add_argument("--tol-mm", type=float, default=0.01)
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--out")
    a = ap.parse_args()
    A, B = GLB(a.approved), GLB(a.candidate)
    tol = a.tol_mm / 1000.0
    problems = []
    rep = {"approved": a.approved, "candidate": a.candidate, "tol_mm": a.tol_mm}

    wa, _ = A.pose()
    wb, _ = B.pose()
    ma, mb = mesh_nodes(A), mesh_nodes(B)
    geo = {}
    for n, i in ma.items():
        if n not in mb:
            problems.append(f"mesh node missing in candidate: {n}")
            continue
        j = mb[n]
        pa, pb = A.mesh_points(i, wa), B.mesh_points(j, wb)
        dev = max_point_dev(np.unique(np.round(pa, 7), axis=0), np.unique(np.round(pb, 7), axis=0))
        geo[n] = {"verts": [len(pa), len(pb)], "tris": [tri_count(A, i), tri_count(B, j)], "max_dev_mm": round(dev * 1000, 5)}
        if dev > tol or geo[n]["tris"][0] != geo[n]["tris"][1]:
            problems.append(f"geometry changed: {n} {geo[n]}")
    for n in mb:
        if n not in ma:
            problems.append(f"mesh node added in candidate: {n}")
    rep["geometry"] = geo

    mta, mtb = material_values(A), material_values(B)
    for n, v in mta.items():
        if mtb.get(n) != v:
            problems.append(f"material changed or missing: {n}: {v} -> {mtb.get(n)}")
    rep["materials"] = {"approved": len(mta), "candidate": len(mtb)}

    ja = [[A.N[k].get("name") for k in s["joints"]] for s in A.g.get("skins", [])]
    jb = [[B.N[k].get("name") for k in s["joints"]] for s in B.g.get("skins", [])]
    if ja != jb:
        problems.append("skin joints differ")
    if morph_names(A) != morph_names(B):
        problems.append("morph target names differ")
    rep["rig"] = {"skins": [len(x) for x in ja], "morph_meshes": {k: len(v) for k, v in morph_names(A).items()}}

    ca = [x.get("name") for x in A.g.get("animations", [])]
    cb = [x.get("name") for x in B.g.get("animations", [])]
    anim = {}
    for n in ca:
        if n not in cb:
            problems.append(f"clip missing in candidate: {n}")
            continue
        da, db = A.duration(n), B.duration(n)
        worst_pos, worst_w, where = 0.0, 0.0, ""
        for t in np.linspace(0, min(da, db), a.samples):
            fa, Wa = A.pose(n, t)
            fb, Wb = B.pose(n, t)
            for name, i in A.byname.items():
                j = B.byname.get(name)
                if j is None:
                    continue
                d = float(np.linalg.norm(fa(i)[:3, 3] - fb(j)[:3, 3]))
                if d > worst_pos:
                    worst_pos, where = d, f"{name}@{t:.3f}s"
            for i, w in Wa.items():
                j = B.byname.get(A.N[i].get("name"))
                if j in Wb and len(Wb[j]) == len(w):
                    worst_w = max(worst_w, float(np.abs(Wb[j] - w).max()))
        anim[n] = {"duration_s": [round(da, 4), round(db, 4)], "max_node_dev_mm": round(worst_pos * 1000, 5), "at": where,
                   "max_morph_dev": round(worst_w, 6)}
        if abs(da - db) > 1e-3 or worst_pos > tol or worst_w > 1e-3:
            problems.append(f"clip changed: {n} {anim[n]}")
    rep["animations"] = anim
    rep["clips_only_in_candidate"] = [n for n in cb if n not in ca]

    rep["problems"] = problems
    rep["verdict"] = "IDENTICAL" if not problems else "DIFFERENT"
    if a.out:
        json.dump(rep, open(a.out, "w"), indent=1)
    for p in problems[:40]:
        print("DIFF ", p)
    worst = max([v["max_dev_mm"] for v in geo.values()] or [0])
    worst_anim = max([v["max_node_dev_mm"] for v in anim.values()] or [0])
    print(f"meshes {len(geo)} (max dev {worst} mm), clips {len(anim)} compared (max node dev {worst_anim} mm), "
          f"new clips {rep['clips_only_in_candidate']}")
    print("VERDICT", rep["verdict"])
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
