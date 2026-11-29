"""hw_fidelity.py — does a revised text still say what the original said?

Stdlib only. ``compare(original, revised)`` returns measurable checks and a verdict, so a revision is judged by what it kept and what
it improved, never by how much it changed.

Hard failures (the revision is rejected and the original is kept): changed or missing numbers, names added or lost, a quoted line
of dialogue changed when quotes are strict, a length change beyond 25 % (beyond 10 % is a warning), a broken order of points, more repetition than before,
too little of the original vocabulary kept. Soft findings (warnings) are reported but do not reject: fewer dialogue lines, a flatter
sentence rhythm, more pattern findings than before.

A revision counts as ``improved`` only when it passes every hard check and the weighted rule findings dropped or a repetition
problem disappeared. Many changes alone never count as improvement.
"""
from __future__ import annotations

import difflib
import re
from statistics import mean, pstdev

import hw_repetition
from hw_rules import RULES, scan
from hw_text import sentences, words

NUMBER = re.compile(r"\d+(?:[.,:/-]\d+)*")
QUOTE = re.compile(r"[“\"]([^”\"\n]{12,})[”\"]")
WEIGHT = {"high": 3, "med": 2, "low": 1}
SEVERITY_RANK = {"clean": 0, "refrain": 1, "repetitive": 2, "collapse": 3}
# Words that carry no content. They never count as vocabulary that must survive.
STOP = frozenset("""about above after again against almost already also always among another around because before being between
both could does doing during each either every from further have having here however into itself just least many might more most
much must never other ought over quite rather really same should since some such than that their them then there these they this
those through under until upon very were what when where which while whose will with within without would your""".split())


def _stem(word: str) -> str:
    return word.casefold()[:5]


def _anchors(text: str) -> set[str]:
    return {_stem(w) for w in words(text) if len(w) >= 6 and w.casefold() not in STOP}


def _names(text: str, ordinary: frozenset = frozenset()) -> set[str]:
    """Capitalised words that do not open a sentence or a line: names of people, places and things. Rough on purpose; it only has to notice a change.
    A capitalised word whose lower-case form is an ordinary word of the text ("It", "The") is not a name."""
    found: set[str] = set()
    for line in text.split("\n"):
        for sentence in sentences(line):
            tokens = re.findall(r"[A-Za-z][A-Za-z'’-]*", sentence)
            for index, token in enumerate(tokens):
                if index and token[0].isupper() and token not in ("I", "I'm", "I'll", "I've", "I'd") and not token.isupper():
                    base = token[:-2] if token.endswith(("'s", "’s")) else token
                    if base.casefold() not in ordinary:
                        found.add(base)
    return found


def _ordinary(*texts: str) -> frozenset:
    """Lower-case words that occur in the texts: if "it" is there, "It" is not a name."""
    return frozenset(w.casefold() for t in texts for w in re.findall(r"\b[a-z][a-z'’-]*\b", t))


def _weight(findings) -> int:
    return sum(WEIGHT[RULES[f.rule][1]] for f in findings if f.rule not in ("rhythm", "formatting", "enthusiasm-punct"))


def _by_rule(findings) -> dict[str, int]:
    out: dict[str, int] = {}
    for f in findings:
        out[f.rule] = out.get(f.rule, 0) + 1
    return out


def _order_score(before: list[str], after: list[str]) -> float:
    """Share of neighbouring original sentences whose best matches in the revision keep their order. 1.0 = same order of points."""
    if len(before) < 3 or len(after) < 3:
        return 1.0
    sets_after = [_anchors(s) | {w.casefold() for w in words(s) if len(w) >= 4} for s in after]
    positions = []
    for s in before:
        mine = _anchors(s) | {w.casefold() for w in words(s) if len(w) >= 4}
        if not mine:
            continue
        scores = [len(mine & other) / len(mine | other) if other else 0 for other in sets_after]
        best = max(range(len(scores)), key=scores.__getitem__)
        if scores[best] >= 0.08:
            positions.append(best)
    pairs = list(zip(positions, positions[1:]))
    return round(sum(1 for a, b in pairs if b >= a) / len(pairs), 3) if pairs else 1.0


def _voice(text: str) -> dict:
    lengths = [len(words(s)) for s in sentences(text) if words(s)]
    return {"mean": round(mean(lengths), 1) if lengths else 0.0, "stdev": round(pstdev(lengths), 1) if len(lengths) > 1 else 0.0,
            "dialogue_lines": len(QUOTE.findall(text)) + len(re.findall(r"(?m)^\s*[“\"]", text)) // 2}


def compare(original: str, revised: str, *, lang: str = "en", max_length_deviation: float | None = 0.10, strict_quotes: bool = True,
            strict_names: bool = True, hard_length_deviation: float = 0.25) -> dict:
    """Checks of a revision against its original. ``max_length_deviation`` is the target (a warning beyond it), ``hard_length_deviation`` the limit
    (a rejection beyond it); ``max_length_deviation=None`` switches the length check off."""
    hard: list[dict] = []
    soft: list[dict] = []

    def fail(check: str, detail: str) -> None:
        hard.append({"check": check, "detail": detail})

    def warn(check: str, detail: str) -> None:
        soft.append({"check": check, "detail": detail})

    wb, wa = len(words(original)), len(words(revised))
    deviation = round((wa - wb) / wb, 3) if wb else 0.0
    if max_length_deviation is not None and wb and abs(deviation) > hard_length_deviation:
        fail("length", f"{wb} words became {wa} ({round(100 * deviation):+d} %); more than {round(100 * hard_length_deviation)} % is never an 'about the same length' revision")
    elif max_length_deviation is not None and wb and abs(deviation) > max_length_deviation:
        warn("length", f"{wb} words became {wa} ({round(100 * deviation):+d} %); the target is {round(100 * max_length_deviation)} %. Cutting filler shortens a text, so this is a warning")

    nb, na = set(NUMBER.findall(original)), set(NUMBER.findall(revised))
    if nb - na:
        fail("numbers-missing", "numbers that are gone: " + ", ".join(sorted(nb - na)))
    if na - nb:
        fail("numbers-added", "numbers that were not in the original: " + ", ".join(sorted(na - nb)))

    ordinary = _ordinary(original, revised)
    names_b, names_a = _names(original, ordinary), _names(revised, ordinary)
    if strict_names and names_b - names_a:
        fail("names-missing", "names that are gone: " + ", ".join(sorted(names_b - names_a)[:8]))
    if strict_names and names_a - names_b:
        fail("names-added", "names that were not in the original: " + ", ".join(sorted(names_a - names_b)[:8]))

    lines_b = {re.sub(r"\s+", " ", q).strip() for q in QUOTE.findall(original)}
    lines_a = {re.sub(r"\s+", " ", q).strip() for q in QUOTE.findall(revised)}
    if lines_b - lines_a:
        (fail if strict_quotes else warn)("quotes-changed", f"{len(lines_b - lines_a)} quoted line(s) differ, for example: {sorted(lines_b - lines_a)[0][:80]}")

    anchors_b, anchors_a = _anchors(original), _anchors(revised)
    kept = round(len(anchors_b & anchors_a) / len(anchors_b), 3) if anchors_b else 1.0
    new = round(len(anchors_a - anchors_b) / len(anchors_a), 3) if anchors_a else 0.0
    small = wb < 40          # a few sentences give too little vocabulary and too few points to judge either
    if small:
        pass
    elif kept < 0.35:
        fail("vocabulary", f"only {round(100 * kept)} % of the original's content words survive")
    elif kept < 0.5:
        warn("vocabulary", f"{round(100 * kept)} % of the original's content words survive")
    if small:
        pass
    elif new > 0.65 and wa > 40:
        fail("new-content", f"{round(100 * new)} % of the revised content words are not in the original")
    elif new > 0.5 and wa > 40:
        warn("new-content", f"{round(100 * new)} % of the revised content words are not in the original")

    order = 1.0 if small else _order_score(sentences(original), sentences(revised))
    if order < 0.6:
        fail("order", f"the order of the points changed (kept for {round(100 * order)} % of neighbouring sentences)")
    elif order < 0.8:
        warn("order", f"the order of the points partly changed (kept for {round(100 * order)} % of neighbouring sentences)")

    rep_b, rep_a = hw_repetition.analyse(original), hw_repetition.analyse(revised)
    if SEVERITY_RANK[rep_a["verdict"]] > SEVERITY_RANK[rep_b["verdict"]]:
        fail("repetition", f"the revision repeats more than the original ({rep_a['verdict']}: {'; '.join(rep_a['reasons'][:2])})")

    scan_b, scan_a = scan(original, lang), scan(revised, lang)
    wb_, wa_ = _weight(scan_b), _weight(scan_a)
    rules_b, rules_a = _by_rule(scan_b), _by_rule(scan_a)
    introduced = sorted(rule for rule in rules_a if rules_a[rule] > rules_b.get(rule, 0))
    if wa_ > wb_:
        warn("patterns", f"the revision has more generic phrasing than the original (weight {wb_} became {wa_})")

    vb, va = _voice(original), _voice(revised)
    if vb["dialogue_lines"] >= 3 and va["dialogue_lines"] < 0.7 * vb["dialogue_lines"]:
        warn("dialogue", f"dialogue lines fell from {vb['dialogue_lines']} to {va['dialogue_lines']}")
    if vb["stdev"] >= 3 and va["stdev"] < 0.5 * vb["stdev"]:
        warn("voice", f"the sentence rhythm flattened (spread {vb['stdev']} became {va['stdev']})")

    matcher = difflib.SequenceMatcher(None, [w.casefold() for w in words(original)], [w.casefold() for w in words(revised)], autojunk=False)
    changed = round(1 - matcher.ratio(), 3)
    repetition_fixed = SEVERITY_RANK[rep_a["verdict"]] < SEVERITY_RANK[rep_b["verdict"]]
    improved = not hard and (wa_ < wb_ or repetition_fixed)
    return {
        "verdict": "reject" if hard else "accept", "improved": improved, "hard_failures": hard, "warnings": soft,
        "length": {"before": wb, "after": wa, "deviation": deviation},
        "vocabulary": {"kept_share": kept, "new_share": new}, "order_kept": order,
        "patterns": {"weight_before": wb_, "weight_after": wa_, "removed": sorted(set(rules_b) - set(rules_a)), "introduced": introduced,
                     "before": rules_b, "after": rules_a},
        "repetition": {"before": rep_b["verdict"], "after": rep_a["verdict"]},
        "voice": {"before": vb, "after": va}, "changed_share": changed,
        "note": "measurements against the original text; a pass is not proof of quality",
    }


def main(argv: list[str] | None = None) -> int:
    import argparse
    import json
    from pathlib import Path
    parser = argparse.ArgumentParser(description="Compare a revision with its original (JSON).")
    parser.add_argument("original")
    parser.add_argument("revised")
    parser.add_argument("--lang", default="en")
    parser.add_argument("--max-length-deviation", type=float, default=0.10)
    args = parser.parse_args(argv)
    report = compare(Path(args.original).read_text(encoding="utf-8"), Path(args.revised).read_text(encoding="utf-8"), lang=args.lang,
                     max_length_deviation=args.max_length_deviation)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["verdict"] == "reject" else 0


if __name__ == "__main__":
    raise SystemExit(main())
