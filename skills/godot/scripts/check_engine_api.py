#!/usr/bin/env python3
"""check_engine_api.py — flag `Class.member` references that the installed Godot
engine does not have. Works on skill docs and on project code (.gd/.md/.cs).

The engine is the source of truth: `godot --headless --doctool` dumps its class
reference, and every `EngineClass.member` found in the given files is checked
against that class and its ancestors. Only engine classes are checked (your own
`class_name` types are skipped); `.new()` is the GDScript constructor and always
valid. No godot on PATH -> SKIP (exit 0, says so), never a pass.

Usage: check_engine_api.py PATH [PATH ...]      exit 0 clean/skip, 1 unknown refs
"""
from __future__ import annotations
import os, re, shutil, subprocess, sys, tempfile, xml.etree.ElementTree as ET
from pathlib import Path

REF = re.compile(r"\b([A-Z][A-Za-z0-9]+)\.([a-z_][a-z0-9_]*|[A-Z_][A-Z0-9_]+)\b(\s*\()?")
TAGS = ("method", "member", "signal", "constant", "theme_item", "annotation", "constructor")


def load_reference(godot: str) -> tuple[dict, dict]:
    classes, parent = {}, {}
    with tempfile.TemporaryDirectory(prefix="godot-doc-") as td:
        subprocess.run([godot, "--headless", "--doctool", td], cwd=td, capture_output=True, timeout=300)
        for f in Path(td).rglob("*.xml"):
            try:
                r = ET.parse(f).getroot()
            except ET.ParseError:
                continue
            if r.tag != "class":
                continue
            names = {e.get("name") for t in TAGS for e in r.iter(t)}
            names |= {e.get("enum") for e in r.iter("constant") if e.get("enum")}
            classes[r.get("name")] = names
            parent[r.get("name")] = r.get("inherits")
    return classes, parent


def has(classes, parent, cls, member) -> bool:
    for _ in range(40):
        if not cls:
            return False
        if member in classes.get(cls, ()):
            return True
        cls = parent.get(cls)
    return False


def _chain(parent, cls):
    for _ in range(40):
        if not cls:
            return
        yield cls
        cls = parent.get(cls)


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__.split("\n\n")[-1]); return 2
    godot = os.environ.get("GODOT_BIN") or shutil.which("godot")
    if not godot:
        print("SKIP no godot binary (set GODOT_BIN or PATH); API references NOT CHECKED"); return 0
    classes, parent = load_reference(godot)
    if not classes:
        print("SKIP --doctool produced no class reference; NOT CHECKED"); return 0
    files = []
    for a in argv:
        p = Path(a)
        files += [p] if p.is_file() else [f for f in p.rglob("*") if f.suffix in (".gd", ".md", ".cs")
                                           and ".godot" not in f.parts]
    bad, checked = [], 0
    for f in files:
        for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in REF.finditer(line):
                cls, member = m.group(1), m.group(2)
                if cls not in classes or member == "new":
                    continue
                checked += 1
                wildcard = line[m.end(2):m.end(2) + 1] == "*"    # `load_threaded_*` = prefix
                if wildcard and any(x and x.startswith(member) for c in _chain(parent, cls)
                                    for x in classes.get(c, ())):
                    continue
                if not has(classes, parent, cls, member):
                    bad.append(f"{f}:{n}: {cls}.{member} is not in the engine's {cls} (or its ancestors)")
    print(f"engine classes: {len(classes)}; files: {len(files)}; engine references checked: {checked}")
    print("\n".join(bad) if bad else "OK no unknown engine references")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
