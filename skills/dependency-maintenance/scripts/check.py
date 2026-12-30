"""Run python3 scripts/check.py before/package.json after/package.json for a section-aware direct dependency diff. Inspect the lockfile separately for resolved versions. For Rust use cargo tree --locked and review Cargo.lock alongside Cargo.toml."""

import argparse
import json
from pathlib import Path


def require(valid, message):
    if not valid:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(before, after):

    def project(doc):
        require(isinstance(doc, dict), "expected package.json object")
        out = {}
        for section in (
            "dependencies",
            "devDependencies",
            "optionalDependencies",
            "peerDependencies",
            "engines",
        ):
            deps = doc.get(section, {})
            require(isinstance(deps, dict), "invalid " + section)
            for key, value in deps.items():
                require(isinstance(value, str), "invalid version for " + key)
                out[(section, key)] = value
        if "packageManager" in doc:
            require(isinstance(doc["packageManager"], str), "invalid packageManager")
            out[("packageManager", "packageManager")] = doc["packageManager"]
        return out

    a, b = project(before), project(after)
    changes = []
    for key in sorted(a.keys() | b.keys()):
        if a.get(key) != b.get(key):
            changes.append(
                dict(section=key[0], name=key[1], before=a.get(key), after=b.get(key))
            )
    return changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs=2)
    args = parser.parse_args()
    try:
        print(json.dumps(check(*(load(p) for p in args.files)), allow_nan=False))
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        ImportError,
        ArithmeticError,
    ) as error:
        parser.error(str(error))
