#!/usr/bin/env python3
"""Evidence checks for long-form fiction. Existing editorial tools are independent."""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

from hw_rules import scan
from hw_text import PROTECT_RE, damaged_joins

TOKEN = re.compile(r"[^\W_]+(?:[’'-][^\W_]+)*", re.UNICODE)
DIMENSIONS = ("grammar", "punctuation", "naturalness", "pacing", "dialogue", "character", "continuity",
              "repetition", "scene", "tension", "emotion", "originality", "plot", "effect")
SEVERITIES = ("blocking", "editorial", "note")
CONTRAST = {
    "en": re.compile(r"\b(?:not\s+(?:just|merely|only)\b|(?:wasn|weren|isn|aren)[’']t(?:\s+just)?\b)"
                     r"[^\n.!?]{1,160}?(?:[;,—–]\s*|\bbut\s+)(?:[a-z]+\s+){0,5}[a-z]+", re.I),
    "de": re.compile(r"\b(?:nicht nur|nicht bloß|nicht allein|kein(?:e|er|en)?)[^\n.!?]{1,160}?"
                     r"(?:,|[—–;])\s*(?:sondern|vielmehr)\b[^\n.!?]{3,90}", re.I),
}
CLOCK = re.compile(r"\b([01]?\d|2[0-3]):([0-5]\d)(?:\s*([ap])\.?m\.?)?\b", re.I)
WARDROBE = {
    "en": re.compile(r"\b(?:skirt|dress|trousers|jeans|pants|coat|jacket|sweater)\b[^.!?\n]{0,40}?"
                     r"\b(?:through|beneath|under)\b[^.!?\n]{0,25}?"
                     r"\b(?:trousers|jeans|pants|skirt|dress|coat|jacket|sweater)\b", re.I),
    "de": re.compile(r"\b(?:rock|kleid|hose|jeans|mantel|jacke|pullover)\b[^.!?\n]{0,40}?"
                     r"\b(?:durch|unter)\b[^.!?\n]{0,25}?"
                     r"\b(?:rock|kleid|hose|jeans|mantel|jacke|pullover)\b", re.I),
}


def evidence(text, quote):
    """Return a verifiable span using zero-based character offsets and one-based lines."""
    if not isinstance(quote, str) or not quote.strip():
        return None
    start = text.find(quote)
    if start == -1:
        return None
    return {"quote": quote, "start": start, "end": start + len(quote),
            "line": text.count("\n", 0, start) + 1}


def normalized(text):
    return tuple(word.group().casefold() for word in TOKEN.finditer(text))


def protected(quote, motifs):
    words = normalized(quote)
    for motif in motifs:
        if motif and any(words[i:i + len(motif)] == motif for i in range(len(words) - len(motif) + 1)):
            return True
    return False


def repetitions(chapters, motifs=(), limit=24, *, width=8):
    """Index word windows and join adjacent repetitions into one finding."""
    motifs = [normalized(motif) for motif in motifs]
    indexes = defaultdict(list)
    reports = []
    for identifier, text in chapters.items():
        tokens = list(TOKEN.finditer(text))
        words = [token.group().casefold() for token in tokens]
        covered = 0
        for i in range(len(words) - width + 1):
            key = tuple(words[i:i + width])
            if width < 8 and sum(len(word) >= 6 for word in key) < 2:
                continue
            matches = indexes[key]
            if i >= covered:
                prior = next(((doc, offset, first, size) for doc, offset, first, size in matches
                              if doc != identifier or i >= offset + width), None)
                if prior:
                    doc, offset, first, size = prior
                    length = width
                    while i + length < len(words) and offset + length < len(first) and words[i + length] == first[offset + length]:
                        length += 1
                    quote = text[tokens[i].start():tokens[i + length - 1].end()]
                    original = chapters[doc][size[offset].start():size[offset + length - 1].end()]
                    start = tokens[i].start()
                    if protected(quote, motifs):
                        covered = i + length
                    else:
                        reports.append({"chapter": identifier, "category": "repetition",
                                        "severity": "editorial" if length >= 8 else "note",
                                        "issue": "Repeated wording within or across chapters.", "quote": quote,
                                        "status": "confirmed" if length >= 8 else "unconfirmed",
                                        "method": "word_overlap", "correction": "Keep intentional echoes and review the repeated wording.",
                                        "start": start, "end": tokens[i + length - 1].end(),
                                        "line": text.count("\n", 0, start) + 1,
                                        "related": {"chapter": doc, "quote": original, "start": size[offset].start()}})
                        covered = i + length
                        if len(reports) >= limit:
                            return reports
            # The earliest occurrences give evidence for repeats, including at nearby offsets.
            if len(matches) < 8:
                matches.append((identifier, i, words, tokens))
    return reports


def validate_findings(findings, chapters):
    """Reject unsupported model observations, including invented quotations."""
    if not isinstance(findings, list):
        raise ValueError("fiction_findings_invalid")
    verified = []
    for finding in findings:
        if not isinstance(finding, dict):
            continue
        chapter = finding.get("chapter")
        issue = finding.get("issue")
        if (not isinstance(chapter, str) or chapter not in chapters or not isinstance(issue, str)
                or not issue.strip() or finding.get("category") not in DIMENSIONS
                or finding.get("severity") not in SEVERITIES):
            continue
        span = evidence(chapters[chapter], finding.get("quote"))
        if span:
            verified.append({**finding, **span})
    return verified


# Local indicators require an exact span. A model's severity is a claim until checked.
CENTRAL = frozenset(("continuity", "character", "plot", "scene"))
SENTENCE = re.compile(r"[^\s].*?(?:[.!?]+(?=\s|$)|(?=\n|$))")
PROTECTED = re.compile(r'“[^”\n]+”|„[^“\n]+“|"[^"\n]+"|`[^`]+`|\[[^\]]+\]\([^)]*\)|\b\d+(?:[.,:]\d+)*\b')
HOURS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "eleven": 11, "twelve": 12, "eins": 1, "ein": 1, "zwei": 2, "drei": 3, "vier": 4,
    "fünf": 5, "sechs": 6, "sieben": 7, "acht": 8, "neun": 9, "zehn": 10, "elf": 11, "zwölf": 12,
}
ROUGH_CLOCK = re.compile(
    r"\b(?P<before>not even |(?:was|were|is|are)n[’']t even |before |shortly before |noch nicht |kurz vor |vor )?"
    r"(?P<hour>2[0-3]|[01]?[0-9]|" + "|".join(sorted(HOURS, key=len, reverse=True)) + r")"
    r"(?P<minute>:[0-5]\d)?(?P<mark>\s*(?:o[’']clock|uhr|a\.?m\.?|p\.?m\.?|in the morning|in the afternoon|in the evening|vormittags|nachmittags))?\b", re.I,
)
ROUGH_DURATION = re.compile(r"\b(a few|ein paar|wenige|einige|about four|rund vier)\s+(?:hours|stunden)\b", re.I)


def protected_facts(text):
    return (
        PROTECTED.findall(text),
        [match[0] for match in ROUGH_CLOCK.finditer(text)
         if match["before"] or match["mark"] or match["minute"]],
    )


def temporal_fit(quote, related):
    """Check compatibility only. Never infer an exact time from an ambiguous clock phrase."""
    if not ROUGH_DURATION.search(quote + " " + related):
        return False
    def clocks(value):
        for match in ROUGH_CLOCK.finditer(value):
            if match["before"] or match["mark"] or match["minute"]:
                hour = match["hour"].lower()
                minutes = int(match["minute"][1:]) if match["minute"] else 0
                mark = re.sub(r"[^a-z]", "", (match["mark"] or "").lower())
                yield 60 * (int(hour) if hour.isdigit() else HOURS[hour]) + minutes, mark
    ending, beginning = (quote, related) if ROUGH_DURATION.search(quote) else (related, quote)
    if not re.search(r"\b(?:until|bis)\b", ending, re.I):
        return False
    start_clocks, end_clocks = list(clocks(beginning)), list(clocks(ending))
    if len(start_clocks) != 1 or len(end_clocks) != 1:
        return False
    left, right = start_clocks[0], end_clocks[0]
    def candidates(clock):
        minutes, mark = clock
        if mark in ("am", "inthemorning", "vormittags"):
            return (minutes % 720,)
        if mark in ("pm", "intheafternoon", "intheevening", "nachmittags"):
            return (minutes % 720 + 720,)
        return (minutes,) if minutes >= 780 else (minutes % 720, minutes % 720 + 720)
    # A possible same-day interpretation suffices to refute a claim that the two statements conflict.
    return any(120 <= end - start <= 320 for start in candidates(left) for end in candidates(right))


def substantive(value):
    return isinstance(value, str) and len(normalized(value)) >= 4


def qualify_findings(findings, chapters, canon="", *, observations=False):
    """Keep rejected claims for diagnostics and require independent verification for central blockers."""
    if not isinstance(findings, list):
        raise ValueError("fiction_findings_invalid")
    reports = []
    for item in findings:
        if not isinstance(item, dict):
            continue
        chapter = str(item.get("chapter", ""))
        quote = item.get("quote") if isinstance(item.get("quote"), str) else ""
        related = item.get("related_quote") if isinstance(item.get("related_quote"), str) else ""
        issue = item.get("issue") if isinstance(item.get("issue"), str) else ""
        correction = item.get("correction") if isinstance(item.get("correction"), str) else ""
        category = item.get("category")
        proposed = item.get("severity")
        span = evidence(chapters.get(chapter, ""), quote)
        paired = bool(related.strip() and related != quote and
                      (related in canon or any(related in body for body in chapters.values())))
        report = {"chapter": chapter, "quote": quote, "related_quote": related, "issue": issue,
                  "correction": correction or "Review the evidence before editing.", "category": category if category in DIMENSIONS else "naturalness",
                  "severity": "note", "claimed_severity": proposed, "status": "unconfirmed",
                  "method": "model_claim", "confirmation_eligible": False}
        if span:
            report.update(span)
        if span and proposed == "blocking" and category in CENTRAL and paired and temporal_fit(quote, related):
            report.update(status="refuted", method="time_interval")
        elif span and substantive(issue) and (substantive(correction) or observations):
            if proposed == "blocking" and category in CENTRAL and paired and not observations:
                report["confirmation_eligible"] = True
            elif not observations:
                report["severity"] = "editorial"
                if category in ("grammar", "punctuation", "repetition") and proposed != "note":
                    report["confirmation_eligible"] = True
        reports.append(report)
    return reports


def sentence_echoes(text, motifs=()):
    """Find adjacent near-duplicates, also at scene boundaries."""
    from difflib import SequenceMatcher
    protected_words = [normalized(value) for value in motifs]
    previous = None
    for match in SENTENCE.finditer(text):
        this = normalized(match[0])
        if previous:
            earlier, words = previous
            if (min(len(this), len(words)) >= 8 and not protected(match[0], protected_words)
                    and not protected(earlier[0], protected_words)
                    and SequenceMatcher(None, words, this, autojunk=False).ratio() >= .86):
                yield match.start(), match.end(), earlier[0], "\n" in text[earlier.end():match.start()]
        previous = match, this


def local_quality(text, motifs=()):
    """Return evidence and minimal patches for mechanically provable repairs."""
    motifs = [normalized(motif) for motif in motifs]
    findings, edits = [], []
    protected_spans = [m.span() for pattern in (PROTECTED, PROTECT_RE) for m in pattern.finditer(text)]
    def editable(start, end, before):
        return not protected(before, motifs) and not any(start < b and end > a for a, b in protected_spans)
    def record(start, end, category, issue, correction, *, automatic=False, related=""):
        quote = text[start:end]
        findings.append({"category": category, "severity": "automatic" if automatic else "editorial",
                         "quote": quote, "start": start, "end": end, "line": text.count("\n", 0, start) + 1,
                         "issue": issue, "correction": correction if correction else "Remove the duplicated wording.",
                         "method": "local_text",
                         "status": "confirmed", "related_quote": related})
        if automatic:
            edits.append({"before": quote, "after": correction, "start": start})
    for match in damaged_joins(text):
        if editable(*match.span(), match[0]):
            record(*match.span(), "punctuation", "A full stop interrupts the comma and its conjunction.", ",", automatic=True)
    # A repeated tail introduced by a coordinating clause can be removed without deleting the distinct sentence lead.
    for line in re.finditer(r"[^\n]+", text):
        sentences = list(SENTENCE.finditer(line[0]))
        for earlier, later in zip(sentences, sentences[1:]):
            for tail in re.finditer(r",\s+(?:and|but|und|aber)\s+[^.!?]+(?=[.!?]$)", earlier[0], re.I):
                old, new = normalized(tail[0]), normalized(later[0])
                shared = 0
                for left, right in zip(reversed(old), reversed(new)):
                    if left != right:
                        break
                    shared += 1
                start, end = (line.start() + earlier.start() + n for n in tail.span())
                # Require an identical long terminal clause and a nearby damaged seam as evidence of an accidental join.
                if (shared >= 8 and len(old) - shared <= 6 and any(damaged_joins(later[0]))
                        and editable(start, end, tail[0]) and not protected(later[0], motifs)):
                    record(start, end, "repetition", "An adjacent sentence repeats the same clause while keeping a distinct lead.",
                           "", automatic=True, related=later[0])
                    break
    for start, end, related, scene_boundary in sentence_echoes(text, [" ".join(words) for words in motifs]):
        duplicate = normalized(text[start:end]) == normalized(related)
        # Preserve dialogue, motifs, and names or numbers within duplicated sentences.
        gap_start = start
        while gap_start and text[gap_start - 1] in " \t":
            gap_start -= 1
        automatic = duplicate and not scene_boundary and editable(gap_start, end, text[gap_start:end])
        record(gap_start if automatic else start, end, "repetition", "Adjacent sentences repeat the same wording.",
               "" if automatic else "Check whether both sentences are needed.", automatic=automatic, related=related)
    return findings, edits


def fiction_cues(text, lang):
    """Candidates for an editor. Presume a scene cut or wardrobe layer may be deliberate."""
    contrasts = list(CONTRAST[lang].finditer(text))
    if len(contrasts) >= 2:
        for match in contrasts:
            yield "naturalness", "editorial", "Repeated rhetorical contrast frame.", match
    for match in WARDROBE[lang].finditer(text):
        yield "continuity", "note", "Verify the clothing layers and physical action.", match
    last = None
    for match in CLOCK.finditer(text):
        hour, minute, period = match.groups()
        value = int(hour)
        if period:
            value = value % 12 + (12 if period.casefold() == "p" else 0)
        when = value * 60 + int(minute)
        if last and abs(when - last[0]) > 90:
            between = text[last[1].end():match.start()]
            if 0 < len(between) < 5500:
                yield "continuity", "note", "Check elapsed time, scene transitions or a day boundary.", match
        # An ambiguous clock without a meridiem should not become an anchor for AM/PM comparison.
        if period or value >= 13:
            last = (when, match)


def audit(chapters, lang, motifs=()):
    findings = repetitions(chapters, motifs)
    reported = {(item["chapter"], item["start"]) for item in findings}
    findings.extend(item for item in repetitions(chapters, motifs, width=3) if (item["chapter"], item["start"]) not in reported)
    protected_words = [normalized(motif) for motif in motifs]
    for identifier, text in chapters.items():
        for category, severity, issue, match in fiction_cues(text, lang):
            quote = match.group()
            if not protected(quote, protected_words):
                findings.append({"quote": quote, "start": match.start(), "end": match.end(),
                                 "line": text.count("\n", 0, match.start()) + 1, "chapter": identifier,
                                 "category": category, "severity": severity, "issue": issue})
        local, _ = local_quality(text, motifs)
        findings.extend({**item, "chapter": identifier} for item in local)
        for finding in scan(text, lang):
            if finding.rule == "damaged-join":
                continue  # local_quality already reports exact punctuation spans
            span = evidence(text, finding.excerpt)
            if span and not protected(span["quote"], protected_words):
                findings.append({**span, "chapter": identifier, "category": "naturalness", "rule": finding.rule,
                                 "severity": "editorial", "issue": finding.why})
    for item in findings:
        item.setdefault("status", "unconfirmed" if item["severity"] == "note" else "confirmed")
        item.setdefault("method", "word_overlap" if item["category"] == "repetition" else "editorial_heuristic")
        item.setdefault("correction", "Review this passage in context.")
    return {"findings": findings, "coverage": ["repetition", "punctuation", "naturalness", "continuity-cues"],
            "semantic_review": "required"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapters", nargs="+", type=Path)
    parser.add_argument("--lang", choices=("de", "en"), required=True)
    parser.add_argument("--motif", action="append", default=[])
    args = parser.parse_args()
    texts = {str(path): path.read_text(encoding="utf-8") for path in args.chapters}
    print(json.dumps(audit(texts, args.lang, args.motif), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
