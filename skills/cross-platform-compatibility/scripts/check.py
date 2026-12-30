"""Run python3 scripts/check.py input.json. Use ["assets/Kart.png","assets/kart.png"] with forward-slash relative paths. The helper flags potential Unicode, case and Windows naming conflicts. Confirm findings on the actual filesystem."""

import argparse
import json
from pathlib import Path

import re
import unicodedata


def require(valid, message):
    if not valid:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(data):

    require(isinstance(data, list) and data, "empty manifest")
    seen = {}
    files = set()
    dirs = set()
    issues = []
    for path in data:
        require(isinstance(path, str) and path, "expected relative path strings")
        parts = path.split("/")
        prefix = []
        for i, part in enumerate(parts):
            if part in ("", ".", ".."):
                issues.append([path, "invalid segment"])
                break
            if any(ord(c) < 32 or c in '<>:"|?*\\' for c in part) or part.endswith(
                (" ", ".")
            ):
                issues.append([path, "invalid Windows name", part])
            stem = part.split(".")[0].rstrip(" ").upper()
            if re.fullmatch(r"CON|PRN|AUX|NUL|(?:COM|LPT)[1-9¹²³]", stem):
                issues.append([path, "reserved name", part])
            prefix.append(unicodedata.normalize("NFC", part).casefold())
            key = "/".join(prefix)
            original = "/".join(parts[: i + 1])
            previous = seen.setdefault(key, original)
            if previous != original:
                issues.append([original, "possible collision", previous])
            if i == len(parts) - 1:
                if key in dirs or key in files:
                    issues.append([path, "duplicate or directory conflict"])
                files.add(key)
            else:
                if key in files:
                    issues.append([path, "file as parent"])
                dirs.add(key)
    return {"paths": len(data), "issues": issues}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs=1)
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
