"""Run python3 scripts/check.py input.json. Use {"build":"b1","required":{"linux":["launch"]},"results":[{"build":"b1","target":"linux","gate":"launch","status":"PASS","evidence":"launch.log"}]}. Evidence paths are relative to the JSON folder. Use PASS, FAIL or UNTESTED. Review log contents and artifact identity manually."""

import argparse
import json
from pathlib import Path


def require(valid, message):
    if not valid:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(data, source):
    base = source.parent

    build = data["build"]
    targets = data["required"]
    records = data["results"]
    require(
        isinstance(build, str)
        and build.strip()
        and isinstance(targets, dict)
        and targets
        and isinstance(records, list),
        "invalid candidate",
    )
    pending = set()
    for target, gates in targets.items():
        require(
            target.strip() and isinstance(gates, list) and gates, "missing target gates"
        )
        for gate in gates:
            require(isinstance(gate, str) and gate.strip(), "blank gate")
            pending.add((target, gate))
    required = pending.copy()
    seen = set()
    failed = []
    for row in records:
        if row["build"] != build:
            continue
        key = row["target"], row["gate"]
        if key not in required:
            continue
        require(key not in seen, "duplicate candidate result")
        seen.add(key)
        status = row["status"]
        require(status in ("PASS", "FAIL", "UNTESTED"), "invalid status")
        if status == "FAIL":
            failed.append(key)
            pending.remove(key)
        elif status == "PASS":
            evidence = Path(row["evidence"])
            require(
                not evidence.is_absolute() and ".." not in evidence.parts,
                "invalid evidence path",
            )
            log = (base / evidence).resolve()
            require(log.is_relative_to(base), "evidence escapes input folder")
            if log.is_file() and log.stat().st_size > 0 and log != source:
                pending.remove(key)
    return {
        "build": build,
        "failed": sorted(failed),
        "unverified": sorted(pending),
        "status": "FAIL"
        if failed
        else "REVIEW_REQUIRED"
        if pending
        else "EVIDENCE_PRESENT",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs=1)
    args = parser.parse_args()
    try:
        print(
            json.dumps(
                check(load(args.files[0]), args.files[0].resolve()), allow_nan=False
            )
        )
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        ImportError,
        ArithmeticError,
    ) as error:
        parser.error(str(error))
