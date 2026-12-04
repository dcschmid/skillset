#!/usr/bin/env python3
"""Validate a driver GLB (and its vehicle GLB) against the common animation standard and the export rules.

usage: python3 validate_glb.py --driver X_driver.glb [--vehicle X_kart.glb] [--out report.json]
                               [--free-nodes REGEX] [--max-tris-driver N] [--max-tris-vehicle N]
                               [--max-materials-driver N] [--max-materials-vehicle N]

System Python with numpy. Read-only. Prints one line per check (PASS / WARN / FAIL) and a final `VERDICT PASS|FAIL`.
Exit code 0 only on PASS. WARN never fails the run but must be read and either fixed or written into the report.

Checks (driver): 25 standard clips present (extra clips WARN), duration > 0, one key per frame at the standard fps,
LINEAR/STEP interpolation only (baked), one skin, at most 4 influences, face morph targets present, no
extensionsRequired, names without `.001` suffixes or spaces (WARN), triangle budget (if given).
Checks (vehicle): exactly the standard clips with vehicle_track, durations equal to the driver clip of the same name
(they start together in the engine), no channel animates a gameplay-owned node (--free-nodes, default root / wheel
spin), triangle budget (if given).
"""
import argparse
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gltf_eval import GLB  # noqa: E402

STD = json.load(open(os.path.join(HERE, "..", "assets", "animation_standard.json")))
FPS = STD["fps"]
ALL = [c["name"] for c in STD["clips"]]
VEH = [c["name"] for c in STD["clips"] if c["vehicle_track"]]

results = []


def rec(status, name, detail=""):
    results.append({"status": status, "check": name, "detail": detail})
    print(f"{status:4}  {name}" + (f"  {detail}" if detail else ""))


def stats(g):
    tris = verts = 0
    maxinf = 0
    morphs = set()
    for nd in g.N:
        if "mesh" not in nd:
            continue
        for p in g.g["meshes"][nd["mesh"]]["primitives"]:
            n = g.g["accessors"][p["attributes"]["POSITION"]]["count"]
            verts += n
            tris += (g.g["accessors"][p["indices"]]["count"] if "indices" in p else n) // 3
            morphs.add(len(p.get("targets", [])))
            if "WEIGHTS_0" in p["attributes"]:
                w = g.acc(p["attributes"]["WEIGHTS_0"])
                maxinf = max(maxinf, int((w > 1e-6).sum(1).max()))
                if "WEIGHTS_1" in p["attributes"]:
                    maxinf = max(maxinf, 5)
    return tris, verts, maxinf, morphs


def clip_checks(g, label, expected):
    names = [a.get("name") for a in g.g.get("animations", [])]
    missing = [n for n in expected if n not in names]
    extra = [n for n in names if n not in expected]
    dup = sorted({n for n in names if names.count(n) > 1})
    rec("FAIL" if missing else "PASS", f"{label}.clips_present", f"{len(expected) - len(missing)}/{len(expected)}" + (f" missing {missing}" if missing else ""))
    if extra:
        rec("WARN", f"{label}.extra_clips", str(extra))
    if dup:
        rec("FAIL", f"{label}.duplicate_clip_names", str(dup))
    bad_interp, bad_keys, durs = [], [], {}
    for a in g.g.get("animations", []):
        n = a.get("name")
        durs[n] = g.duration(n)
        interp = {s.get("interpolation", "LINEAR") for s in a["samplers"]}
        if interp - {"LINEAR", "STEP"}:
            bad_interp.append(n)
        keys = g.g["accessors"][a["samplers"][0]["input"]]["count"]
        if keys != int(round(durs[n] * FPS)) + 1:
            bad_keys.append(f"{n}:{keys}keys/{durs[n]:.3f}s")
    zero = [n for n, d in durs.items() if d <= 0]
    rec("FAIL" if zero else "PASS", f"{label}.durations_positive", str(zero) if zero else "")
    rec("FAIL" if bad_interp else "PASS", f"{label}.baked_interpolation", str(bad_interp) if bad_interp else "LINEAR/STEP only")
    rec("WARN" if bad_keys else "PASS", f"{label}.one_key_per_frame_at_{FPS}fps", str(bad_keys[:6]) if bad_keys else "")
    return durs


def common_checks(g, label, max_tris, max_mats=None):
    tris, verts, maxinf, morphs = stats(g)
    req = g.g.get("extensionsRequired", [])
    rec("FAIL" if req else "PASS", f"{label}.no_required_extensions", str(req) if req else "")
    names = [n.get("name", "") for n in g.N] + [m.get("name", "") for m in g.g.get("materials", [])] \
        + [m.get("name", "") for m in g.g.get("meshes", [])]
    bad = [x for x in names if re.search(r"\.\d{3}$|\s", x)]
    rec("WARN" if bad else "PASS", f"{label}.clean_names", f"{len(bad)} with .NNN suffix or space: {bad[:5]}" if bad else "")
    if max_tris:
        rec("FAIL" if tris > max_tris else "PASS", f"{label}.triangle_budget", f"{tris} / {max_tris}")
    if max_mats is not None:
        n_mats = len(g.g.get("materials", []))
        rec("FAIL" if n_mats > max_mats else "PASS", f"{label}.material_budget", f"{n_mats} / {max_mats}")
    return {"triangles": tris, "vertices": verts, "max_influences": maxinf, "morph_target_counts": sorted(morphs),
            "materials": len(g.g.get("materials", [])), "nodes": len(g.N), "bytes": g.size,
            "extensions_used": g.g.get("extensionsUsed", [])}


def bounds(g):
    world, _ = g.pose()
    pts = [g.mesh_points(i, world) for i, nd in enumerate(g.N) if "mesh" in nd]
    P = np.vstack(pts)
    return [round(float(x), 4) for x in P.max(0) - P.min(0)], round(float(P[:, 1].min()), 4)


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--driver", required=True)
    ap.add_argument("--vehicle")
    ap.add_argument("--out")
    ap.add_argument("--free-nodes", default=r"^(root|wheel_.*|CTRL_wheel_spin)$",
                    help="regex of vehicle node names the game drives (never animated in a clip)")
    ap.add_argument("--max-tris-driver", type=int)
    ap.add_argument("--max-tris-vehicle", type=int)
    ap.add_argument("--max-materials-driver", type=int)
    ap.add_argument("--max-materials-vehicle", type=int)
    a = ap.parse_args()
    report = {"standard_fps": FPS}

    d = GLB(a.driver)
    ddur = clip_checks(d, "driver", ALL)
    info = common_checks(d, "driver", a.max_tris_driver, a.max_materials_driver)
    skins = d.g.get("skins", [])
    rec("PASS" if len(skins) == 1 else "FAIL", "driver.one_skin", f"{len(skins)} skins, joints {[len(s['joints']) for s in skins]}")
    rec("PASS" if 0 < info["max_influences"] <= 4 else "FAIL", "driver.max_4_influences", str(info["max_influences"]))
    rec("PASS" if max(info["morph_target_counts"] or [0]) > 0 else "FAIL", "driver.face_morph_targets", str(info["morph_target_counts"]))
    size, floor = bounds(d)
    info.update({"size_gltf_m": size, "lowest_y_m": floor})
    rec("PASS" if size[1] > 0.3 else "FAIL", "driver.plausible_height", f"bind-pose extent x,y,z = {size} m (glTF Y-up)")
    report["driver"] = {**info, "durations_s": ddur}

    if a.vehicle:
        v = GLB(a.vehicle)
        vdur = clip_checks(v, "vehicle", VEH)
        vinfo = common_checks(v, "vehicle", a.max_tris_vehicle, a.max_materials_vehicle)
        mism = [n for n in VEH if n in vdur and n in ddur and abs(vdur[n] - ddur[n]) > 1e-3]
        rec("FAIL" if mism else "PASS", "pair.durations_match_driver", str(mism) if mism else "")
        free = re.compile(a.free_nodes)
        hits = sorted({v.N[c["target"]["node"]].get("name") for an in v.g.get("animations", []) for c in an["channels"]
                       if "node" in c["target"] and free.match(v.N[c["target"]["node"]].get("name", ""))})
        rec("FAIL" if hits else "PASS", "vehicle.gameplay_nodes_not_animated", str(hits) if hits else f"pattern {a.free_nodes}")
        present = [n.get("name") for n in v.N if free.match(n.get("name", ""))]
        rec("PASS" if present else "WARN", "vehicle.gameplay_nodes_exist", str(present) if present else "no node matches; wheels cannot be spun by the game")
        size, floor = bounds(v)
        vinfo.update({"size_gltf_m": size, "lowest_y_m": floor})
        rec("PASS" if abs(floor) < 0.02 else "WARN", "vehicle.on_ground", f"lowest point y = {floor} m")
        report["vehicle"] = {**vinfo, "durations_s": vdur}

    verdict = "FAIL" if any(r["status"] == "FAIL" for r in results) else "PASS"
    report["checks"] = results
    report["verdict"] = verdict
    if a.out:
        json.dump(report, open(a.out, "w"), indent=1)
    print("VERDICT", verdict, f"({sum(r['status'] == 'FAIL' for r in results)} fail, {sum(r['status'] == 'WARN' for r in results)} warn)")
    sys.exit(0 if verdict == "PASS" else 1)


if __name__ == "__main__":
    main()
