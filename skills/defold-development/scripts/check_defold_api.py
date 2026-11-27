#!/usr/bin/env python3
"""check_defold_api.py — flag Defold Lua API references that the official API
reference of a Defold version does not contain. Works on skill docs and on
project code (.lua/.script/.gui_script/.render_script/.md).

Source of truth: `ref-doc.zip` attached to the GitHub release of that version
(github.com/defold/defold/releases). It is downloaded once into
~/.cache/defold-ref/<version>/ (JSON only is read; nothing in it is executed).

- ERROR: a call `ns.name(...)` or a constant `ns.NAME` that is not in the reference
  (enum members count). These are invented APIs.
- UNCONFIRMED: a lowercase `ns.name` without a call; it may be a game.project key
  (`html5.heap_size`) or a message field. Listed, not failed.
No network and no cache -> SKIP (exit 0), never a pass.

Usage: check_defold_api.py [--version 1.14.1] [--ref-doc ZIP] PATH [PATH ...]
Exit: 0 clean or skipped · 1 errors · 2 usage
"""
from __future__ import annotations
import argparse, io, json, re, sys, urllib.request, zipfile
from pathlib import Path

LUA_STD = {"self", "M", "string", "table", "math", "os", "io", "coroutine", "debug", "package", "utf8", "bit"}
SUFFIXES = (".lua", ".script", ".gui_script", ".render_script", ".editor_script", ".md")


def load_names(version: str, ref_doc: str | None) -> set[str] | None:
    cache = Path.home() / ".cache" / "defold-ref" / version / "names.json"
    if ref_doc is None and cache.is_file():
        return set(json.loads(cache.read_text()))
    try:
        data = Path(ref_doc).read_bytes() if ref_doc else urllib.request.urlopen(
            f"https://github.com/defold/defold/releases/download/{version}/ref-doc.zip", timeout=60).read()
    except OSError as exc:
        print(f"SKIP cannot get ref-doc.zip for {version}: {exc}; API references NOT CHECKED")
        return None
    names: set[str] = set()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for n in z.namelist():
            if n.startswith("/") or ".." in n or not n.endswith("_doc.json"):
                continue
            try:
                doc = json.loads(z.read(n))
            except (ValueError, KeyError):
                continue
            for e in doc.get("elements", []):
                if e.get("name"):
                    names.add(e["name"])
                for m in e.get("members", []) or []:
                    if m.get("name"):
                        names.add(m["name"])
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(sorted(names)))
    return names


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--version", default="1.14.1")
    ap.add_argument("--ref-doc", help="use a local ref-doc.zip instead of downloading")
    a = ap.parse_args(argv)
    names = load_names(a.version, a.ref_doc)
    if names is None:
        return 0
    modules = {n.split(".")[0] for n in names if "." in n and re.match(r"^[a-z][a-z0-9_]*\.", n)} - LUA_STD
    ref = re.compile(r"(?<![\w.:])(" + "|".join(sorted(modules, key=len, reverse=True)) + r")\.([A-Za-z_][A-Za-z0-9_]*)(\s*\()?")
    files = []
    for p in map(Path, a.paths):
        files += [p] if p.is_file() else [f for f in p.rglob("*") if f.suffix in SUFFIXES]
    errors, unconfirmed, checked = [], [], 0
    for f in files:
        for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in ref.finditer(line):
                full, call = f"{m.group(1)}.{m.group(2)}", bool(m.group(3))
                checked += 1
                if full in names or any(x.startswith(full + ".") for x in names):
                    continue
                if call or m.group(2).isupper():
                    errors.append(f"{f}:{n}: {full}{'()' if call else ''} is not in the Defold {a.version} API reference")
                else:
                    unconfirmed.append(f"{f}:{n}: {full}")
    print(f"Defold {a.version}: {len(names)} API names; {len(files)} files; {checked} references checked")
    print("\n".join(errors) if errors else "OK no unknown API calls or constants")
    if unconfirmed:
        print(f"UNCONFIRMED (not a call; may be a game.project key or a message field): {len(unconfirmed)}")
        print("\n".join("  " + u for u in unconfirmed[:20]))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
