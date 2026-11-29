"""hw_repetition.py — repetition and generation-collapse detection for the human-writing skill.

Stdlib only. Two jobs:

* ``analyse(text)``  a full report on a finished text: exact repeated lines and sentences, identical paragraphs,
  repeating paragraph cycles, n-gram coverage, a compression ratio and a measure of narrative progress.
* ``live(text)``     a cheap check over the tail of a text that is still being generated, so a runaway model can be stopped
  instead of filling the whole output budget.

The verdicts keep deliberate literary repetition (a refrain, an echoed line of dialogue, an anaphora) apart from a generation
failure. A refrain repeats a few times, is spread through the text and the text keeps moving. A collapse repeats the same
unit many times in a row, or cycles through the same few units, and nothing new happens any more.

Evidence is quoted from the text so a finding can be checked by a person. Nothing here proves who wrote a text.
"""
from __future__ import annotations

import re
import zlib
from collections import Counter

from hw_text import PROTECT_RE, sentences, words

# A unit repeated this often in a row is a loop, whatever it says.
RUN_COLLAPSE = 5
# Share of all units that are copies of an earlier unit.
COPY_SHARE_COLLAPSE = 0.30
MIN_UNITS_FOR_SHARE = 12
# zlib ratio (compressed / raw) of a text this long that says almost nothing new.
COMPRESSION_COLLAPSE = 0.16
MIN_CHARS_FOR_COMPRESSION = 1500
NGRAM = 6


def _norm(unit: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[“”\"'‘’]", "", unit)).strip().casefold()


def _has_words(unit: str) -> bool:
    """Scene breaks (***, ---, a bare number) are separators, not repeated prose."""
    return bool(re.search(r"[^\W\d_]{2,}", unit))


def _lines(text: str) -> list[tuple[int, str]]:
    """(offset, line) for every non-empty line. In dialogue-heavy fiction a line is the natural unit."""
    out, position = [], 0
    for raw in text.split("\n"):
        if raw.strip():
            out.append((position, raw.strip()))
        position += len(raw) + 1
    return out


def _runs(units: list[str]) -> tuple[int, int, int]:
    """(longest run of the same unit, start index of that run, how many runs of >= 3 exist)."""
    best, start, count, i = 1 if units else 0, 0, 0, 0
    while i < len(units):
        j = i
        while j + 1 < len(units) and units[j + 1] == units[i]:
            j += 1
        length = j - i + 1
        if length >= 3:
            count += 1
        if length > best:
            best, start = length, i
        i = j + 1
    return best, start, count


def _cycle(units: list[str], max_period: int = 8) -> tuple[int, int, int] | None:
    """A block of units that repeats back to back: (period, repeats, start index). Needs at least 3 repeats of a block of 2 or more."""
    n = len(units)
    for period in range(2, max_period + 1):
        i = 0
        while i + period * 3 <= n:
            block = units[i:i + period]
            repeats, j = 1, i + period
            while j + period <= n and units[j:j + period] == block:
                repeats += 1
                j += period
            if repeats >= 3 and len(set(block)) >= 2:
                return period, repeats, i
            i += 1
    return None


def _ngram_coverage(tokens: list[str]) -> float:
    """Share of word positions covered by a 6-gram that occurs more than once."""
    if len(tokens) < 150:          # in a short text a refrain of one sentence would cover a large share
        return 0.0
    grams = [tuple(tokens[i:i + NGRAM]) for i in range(len(tokens) - NGRAM + 1)]
    count = Counter(grams)
    covered = [False] * len(tokens)
    for i, gram in enumerate(grams):
        if count[gram] > 1:
            for k in range(i, i + NGRAM):
                covered[k] = True
    return round(sum(covered) / len(tokens), 4)


def _progress(tokens: list[str]) -> float:
    """Share of word types in the last third of the text that did not occur earlier. 1.0 = always new words, 0 = nothing new."""
    if len(tokens) < 120:
        return 1.0
    cut = len(tokens) * 2 // 3
    seen, tail = set(tokens[:cut]), tokens[cut:]
    types = set(tail)
    return round(len(types - seen) / max(len(types), 1), 3)


def _compression(text: str) -> float:
    raw = re.sub(r"\s+", " ", text).strip().encode("utf-8")      # blank space (and blanked-out code) says nothing about repetition
    return round(len(zlib.compress(raw, 9)) / max(len(raw), 1), 4)


def _quote(unit: str, limit: int = 140) -> str:
    unit = " ".join(unit.split())
    return unit if len(unit) <= limit else unit[:limit - 1] + "…"


def analyse(text: str) -> dict:
    """Full report. ``verdict`` is ``clean``, ``refrain`` (repetition that looks intended), ``repetitive`` or ``collapse``."""
    # Code blocks, links and other protected spans may repeat lines legitimately and are not prose.
    text = PROTECT_RE.sub(lambda match: re.sub(r"[^\n]", " ", match[0]), text)
    lines = [(offset, value) for offset, value in _lines(text) if _has_words(value)]
    line_units = [_norm(value) for _, value in lines]
    para_units = [_norm(p) for p in re.split(r"\n\s*\n", text) if p.strip() and _has_words(p)]
    sent_units = [_norm(s) for s in sentences(text) if len(s.split()) >= 2]
    tokens = [w.casefold() for w in words(text)]

    reasons: list[str] = []
    evidence: list[dict] = []
    verdict = "clean"
    starts_at: int | None = None

    run_len, run_start, _ = _runs(line_units)
    if run_len >= 3:
        evidence.append({"kind": "repeated-line-run", "text": _quote(lines[run_start][1]), "count": run_len, "line": run_start + 1})
    line_counts = Counter(u for u in line_units if len(u.split()) >= 1)
    copies = sum(c - 1 for c in line_counts.values() if c > 1)
    line_share = copies / max(len(line_units), 1)
    para_counts = Counter(u for u in para_units if len(u.split()) >= 4)      # a short line of dialogue ("What?") may well repeat
    para_copies = sum(c - 1 for c in para_counts.values() if c > 1)
    sent_counts = Counter(u for u in sent_units if len(u.split()) >= 4)
    sent_copies = sum(c - 1 for c in sent_counts.values() if c > 1)
    top_line, top_count = (line_counts.most_common(1)[0] if line_counts else ("", 0))
    if top_count >= 3 and run_len < 3:
        evidence.append({"kind": "repeated-line", "text": _quote(top_line), "count": top_count})
    if para_copies:
        text_dup = next(p for p, c in para_counts.items() if c > 1)
        evidence.append({"kind": "identical-paragraph", "text": _quote(text_dup), "count": para_counts[text_dup]})
    for unit, count in sent_counts.most_common(3):
        if count >= 2:
            evidence.append({"kind": "repeated-sentence", "text": _quote(unit), "count": count})
    cycle = _cycle(line_units) or _cycle(para_units)
    if cycle:
        period, repeats, index = cycle
        evidence.append({"kind": "repeating-block", "text": _quote(lines[index][1]) if index < len(lines) else "", "count": repeats, "period": period})

    coverage = _ngram_coverage(tokens)
    progress = _progress(tokens)
    ratio = _compression(text)

    collapse_signals = []
    if run_len >= RUN_COLLAPSE:
        collapse_signals.append(f"the same line {run_len} times in a row")
        starts_at = lines[run_start][0]
    if cycle:
        collapse_signals.append(f"a block of {cycle[0]} units repeats {cycle[1]} times")
        starts_at = lines[cycle[2]][0] if cycle[2] < len(lines) else starts_at
    if len(line_units) >= MIN_UNITS_FOR_SHARE and line_share >= COPY_SHARE_COLLAPSE:
        collapse_signals.append(f"{round(100 * line_share)} % of the lines are copies of earlier lines")
    if len(para_units) >= MIN_UNITS_FOR_SHARE and para_copies / len(para_units) >= COPY_SHARE_COLLAPSE:
        collapse_signals.append(f"{round(100 * para_copies / len(para_units))} % of the paragraphs are copies")
    if len(re.sub(r"\s+", " ", text)) >= MIN_CHARS_FOR_COMPRESSION and ratio <= COMPRESSION_COLLAPSE:
        collapse_signals.append(f"the text compresses to {round(100 * ratio)} % of its size")
    if len(tokens) >= 400 and progress <= 0.04 and coverage >= 0.5:
        collapse_signals.append("the last third of the text brings no new words")
    if collapse_signals:
        verdict, reasons = "collapse", collapse_signals
    else:
        soft = []
        if run_len >= 3:
            soft.append(f"a line is repeated {run_len} times in a row")
        if sent_copies >= 3:
            soft.append(f"{sent_copies} sentence copies")
        if para_copies:
            soft.append("identical paragraphs")
        if coverage >= 0.2:
            soft.append(f"{round(100 * coverage)} % of the text sits in repeated six-word phrases")
        if soft:
            # A refrain: few copies, spread over the text, the text still moves on.
            intended = run_len < 3 and sent_copies <= 4 and not para_copies and coverage < 0.2 and progress > 0.15
            verdict = "refrain" if intended else "repetitive"
            reasons = soft
    if starts_at is None and verdict == "collapse":
        starts_at = _first_copy_offset(text)
    return {
        "verdict": verdict, "collapse": verdict == "collapse", "reasons": reasons, "evidence": evidence[:8],
        "collapse_starts_at": starts_at,
        "clean_prefix_words": len(words(text[:starts_at])) if starts_at is not None else None,
        "metrics": {"words": len(tokens), "lines": len(line_units), "longest_line_run": run_len, "line_copy_share": round(line_share, 3),
                    "paragraph_copies": para_copies, "sentence_copies": sent_copies, "ngram_coverage": coverage,
                    "new_word_share_last_third": progress, "compression_ratio": ratio},
        "note": "pattern detection on the text itself; it says nothing about who or what wrote it",
    }


def _first_copy_offset(text: str) -> int | None:
    seen: set[str] = set()
    position = 0
    for raw in text.split("\n"):
        unit = _norm(raw)
        if unit:
            if unit in seen:
                return position
            seen.add(unit)
        position += len(raw) + 1
    return None


def live(text: str, window: int = 2400) -> dict | None:
    """A quick check of the tail of a text that is still being written. Returns a reason when the output has collapsed, else None.

    Looks only at the last ``window`` characters, so it costs little to call every few hundred tokens."""
    tail = text[-window:]
    if len(tail) < 400 or tail.count("```") % 2:      # too little to judge, or inside a code block
        return None
        return None
    lines = [_norm(raw) for raw in tail.split("\n") if raw.strip() and _has_words(raw)]
    run, _, _ = _runs(lines)
    if run >= RUN_COLLAPSE + 1:
        return {"reason": f"the same line {run} times in a row", "sample": _quote(next(raw for raw in reversed(tail.split("\n")) if raw.strip()))}
    cycle = _cycle(lines) if len(lines) >= 9 else None
    if cycle and cycle[1] >= 4:
        return {"reason": f"a block of {cycle[0]} lines repeats {cycle[1]} times", "sample": _quote(tail.split("\n")[-1])}
    if len(tail) >= window - 100 and _compression(tail) <= 0.12:
        return {"reason": "the last stretch of text compresses to almost nothing", "sample": _quote(tail[-120:])}
    return None


def main(argv: list[str] | None = None) -> int:
    import argparse
    import json
    import sys
    from pathlib import Path
    parser = argparse.ArgumentParser(description="Repetition and generation-collapse report (JSON).")
    parser.add_argument("path", nargs="?", default="-")
    args = parser.parse_args(argv)
    text = sys.stdin.read() if args.path == "-" else Path(args.path).read_text(encoding="utf-8")
    report = analyse(text)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["collapse"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
