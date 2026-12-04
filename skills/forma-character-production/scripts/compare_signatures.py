#!/usr/bin/env python3
"""Compare two design signatures (from design_signature.py): the design-lock check for a .blend master.

usage: python3 compare_signatures.py APPROVED.json CANDIDATE.json [--allow-new] [--out diff.json]

System Python. Read-only. Lists every changed, missing and added item per section (meshes, objects, materials,
armatures, actions, shape-key drivers, images by pixel hash, counts). Image *paths* are reported but never count as a
change: relinking textures (absolute -> //textures/) is allowed, changing their pixels is not.

--allow-new   items that exist only in the candidate (e.g. new actions of the current task) are listed as ADDED but
              do not fail the check. Changed or missing approved items always fail.
Verdict: IDENTICAL / ADDITIONS_ONLY / CHANGED. Exit 0 for IDENTICAL, and for ADDITIONS_ONLY with --allow-new.
"""
import argparse
import json
import sys


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("approved")
    ap.add_argument("candidate")
    ap.add_argument("--allow-new", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    A, B = json.load(open(a.approved)), json.load(open(a.candidate))
    changed, missing, added, notes = [], [], [], []
    for sec in sorted(set(A) | set(B)):
        va, vb = A.get(sec), B.get(sec)
        if sec == "counts":
            continue                                   # derived; the per-item sections carry the evidence
        if sec == "images":
            for n, v in (va or {}).items():
                w = (vb or {}).get(n)
                if w is None:
                    missing.append(f"images/{n}")
                elif w.get("file_sha") != v.get("file_sha"):
                    changed.append(f"images/{n} (pixels)")
                elif w.get("filepath") != v.get("filepath"):
                    notes.append(f"images/{n} path {v.get('filepath')} -> {w.get('filepath')}")
            added += [f"images/{n}" for n in (vb or {}) if n not in (va or {})]
            continue
        if not isinstance(va, dict) or not isinstance(vb, dict):
            if va != vb:
                changed.append(sec)
            continue
        for n, v in va.items():
            if n not in vb:
                missing.append(f"{sec}/{n}")
            elif vb[n] != v:
                if isinstance(v, dict):
                    keys = sorted(k for k in set(v) | set(vb[n]) if v.get(k) != vb[n].get(k))
                    changed.append(f"{sec}/{n} [{', '.join(keys)}]")
                else:
                    changed.append(f"{sec}/{n}")
        added += [f"{sec}/{n}" for n in vb if n not in va]
    if changed or missing:
        verdict = "CHANGED"
    elif added:
        verdict = "ADDITIONS_ONLY"
    else:
        verdict = "IDENTICAL"
    for tag, items in (("CHANGED", changed), ("MISSING", missing), ("ADDED", added), ("NOTE", notes)):
        for x in items[:60]:
            print(f"{tag:8} {x}")
        if len(items) > 60:
            print(f"{tag:8} ... {len(items) - 60} more")
    if a.out:
        json.dump({"verdict": verdict, "changed": changed, "missing": missing, "added": added, "notes": notes}, open(a.out, "w"), indent=1)
    print("VERDICT", verdict, f"(changed {len(changed)}, missing {len(missing)}, added {len(added)})")
    ok = verdict == "IDENTICAL" or (verdict == "ADDITIONS_ONLY" and a.allow_new)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
