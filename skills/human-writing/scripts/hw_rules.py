"""hw_rules.py — pattern registry for the human-writing skill.

Detection rules only. A rule finds candidates; it never proves authorship and
never fires on a single isolated occurrence (density and context set severity
at report time). Findings carry: rule id, category, severity, line/col,
excerpt, why, fix hint.

Categories follow the skill's pattern taxonomy (references/patterns-core.md):
formulaic-structure, artificial-contrast, rule-of-three, signposting,
promotional-inflation, empty-conclusion, synthetic-enthusiasm, rhythm,
generic-transition, pseudo-profundity, hedging, synonym-cycling,
formatting-overuse, overexplaining, emotional-overstatement, repetition.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

import hw_variant
from hw_repetition import analyse as _repetition
from hw_text import PROTECT_RE, damaged_joins, detect_lang, paragraphs, repeated_phrases, rhythm, sentences, words

# id -> (category, default severity, why)
# severity: high = near-always fix; med = context dependent; low = density-only.
RULES: dict[str, tuple[str, str, str]] = {
    "damaged-join": ("punctuation", "high", "A full stop interrupts the comma and conjunction."),
    "de-filler-opener": ("signposting", "low", "Filler opener: ceremony, no information."),
    "en-filler-opener": ("signposting", "low", "Filler opener: announces the sentence instead of saying it."),
    "de-promo": ("promotional-inflation", "med", "Marketing inflation without a checkable claim."),
    "en-promo": ("promotional-inflation", "med", "Marketing inflation without a checkable claim."),
    "contrast": ("artificial-contrast", "med", "Contrast frame: only earns its place when the contrast is the point."),
    "triad": ("rule-of-three", "low", "List of three: fine as a device, telling as a habit."),
    "enthusiasm": ("synthetic-enthusiasm", "med", "Enthusiasm without a source or evidence."),
    "conclusion": ("empty-conclusion", "med", "Conclusion that only restates."),
    "transition": ("generic-transition", "low", "Transition glue: fine rarely, noise in bulk."),
    "profundity": ("pseudo-profundity", "med", "Sounding deep without saying what."),
    "hedging": ("hedging", "low", "Hedging stack: commit or cite."),
    "repetition": ("repetition", "med", "Same wording repeated; merge or cut."),
    "rhythm": ("rhythm", "low", "Uniform sentence rhythm reads as machine default."),
    "formatting": ("formatting-overuse", "med", "Formatting doing a structure's job without the structure."),
    "enthusiasm-punct": ("synthetic-enthusiasm", "low", "Exclamation stacking."),
    "intensifier": ("synthetic-enthusiasm", "low", "Intensifiers pile up: each one weakens the next."),
    "rhetorical-question": ("formulaic-structure", "low", "A question the text answers itself in the next breath."),
    "inspirational-ending": ("empty-conclusion", "med", "Closing line that sounds uplifting and says nothing checkable."),
    "emotion-cliche": ("emotional-overstatement", "med", "Stock description of a feeling: show what this person does instead."),
    "dash-density": ("formatting-overuse", "low", "Dashes carry too many of the sentences."),
    "collapse": ("repetition", "high", "Generation collapse: the same unit repeats and nothing new happens."),
    "repeated-line": ("repetition", "med", "A line or sentence repeats; keep it only if the repetition is the point."),
    "variant-mix": ("consistency", "med", "American and British spelling are mixed in one text."),
}

# --------------------------------------------------------------- lexicons (de)
_DE = {
    "filler": [
        r"in der heutigen \w+[- ]?\w*welt", r"es ist wichtig[ ,]?\w* zu (?:betonen|erwähn\w+|unterstreich\w+)",
        r"es gilt zu beachten", r"abschließend lässt sich (?:festhalten|sagen)",
        r"zusammenfassend lässt sich sagen", r"eine entscheidende rolle spiel\w+",
        r"ein wichtiger aspekt ist", r"in diesem zusammenhang",
        r"darüber hinaus ist hervorzuheben", r"es eröffnet \w* neue möglichkeiten",
        r"ein umfassender überblick", r"ein bedeutender meilenstein",
        r"innovative\w* und zukunftsweisend\w*", r"lass(?: uns|t uns) gemeinsam? eintauchen",
        r"tauchen wir ein", r"im folgenden werden wir", r"die zukunft hat bereits begonnen",
        r"maßgeschneiderte lösung\w*", r"neue maßstäbe setzen", r"auf das nächste level",
        r"potenziale(?: voll)? ausschöpf\w+", r"wie wir alle wissen",
        r"es lohnt sich zu (?:erkennen|verstehen)", r"in anbetracht",
    ],
    "promo": [
        r"revolutionär\w*", r"bahnbrechend\w*", r"weltklasse", r"branchenführend",
        r"zukunftsweisend\w*", r"state[- ]of[- ]the[- ]art", r"nahtlos(?: e\w+| integrier\w+)",
        r"ganzheitlich\w*", r"synergien? nutzen", r"einzigartig\w* lösung\w*",
    ],
    "transition": [
        r"\b(?:außerdem|darüber hinaus|des weiteren|ferner|zudem|ebenso|gleichwohl)\b",
        r"\b(?:also|somit|folglich|mithin)\b", r"\b(?:jedoch|allerdings|dennoch|gleichzeitig)\b",
    ],
    "conclusion": [
        r"\b(?:zusammenfassend|abschließend|insgesamt|alles in allem|fazit|unterm strich)\b",
        r"letztlich zeigt sich",
    ],
    "hedge": [
        r"\b(?:in der regel|im grunde genommen|quasi|sozusagen|gewissermaßen|mehr oder weniger|"
        r"mit anderen worten|nicht zuletzt|soweit erkennbar|grundsätzlich|prinzipiell)\b",
    ],
    "profoundity": [
        r"im kern (?:geht es|bedeutet das)", r"der wahre wert liegt darin",
        r"die zukunft (?:ist|hat) bereits", r"weit mehr als nur", r"das ist mehr als (?:nur )?[\wäöüß]+",
    ],
    "enthusiasm": [
        r"\b(?:genial|grandios|beeindruckend|faszinierend|begeist(?:er|ert|erte)\w*|wunderbar)\b",
        r"\bich (?:freue mich|liebe)\b",
    ],
}
# --------------------------------------------------------------- lexicons (en)
_EN = {
    "filler": [
        r"in today['\u2019]s (?:[\w-]+ ){1,3}(?:world|era|age|landscape|economy|environment)", r"it['\u2019]s (?:important|crucial|essential|worth) to (?:note|remember|mention)",
        r"let['\u2019]s (?:dive|delve|jump|explore) (?:in|into)", r"at its core", r"here['\u2019]s the thing",
        r"needless to say", r"the ever[- ]?evolving landscape", r"the future isn['\u2019]t coming",
        r"what nobody tells you", r"the part everyone misses", r"let that sink in",
        r"this highlights the importance", r"a testament to", r"a powerful reminder",
        r"unlock(?:ing)? the (?:power|potential)", r"game[- ]changer", r"seamlessly integrat\w+",
        r"navigate the complexities", r"a vibrant tapestry", r"play(?:s|ing)? a (?:crucial|vital|key|significant) role",
        r"whether you['\u2019]re a", r"in conclusion[,.]", r"to sum(?:mary| up)[,.]",
        r"it (?:is|was) (?:important|crucial|essential|worth) to (?:note|remember|mention|recognize|recognise)",
        r"paradigm shift", r"(?:rich|vibrant|intricate) tapestry", r"\bdelv(?:e|es|ed|ing)\b(?: (?:into|deeper))?", r"ever[- ]evolving",
        r"foster(?:s|ed|ing)? (?:a sense of )?(?:collaboration|innovation|engagement|growth|connection)", r"drive(?:s|n)? (?:meaningful |deeper )?engagement",
        r"streamlin(?:e|es|ed|ing) (?:workflows|processes|operations)", r"\bthrive(?:s|d)? in (?:this|an?|the)\b", r"a brighter future",
        r"harness(?:es|ed|ing)? the power", r"in the realm of", r"a myriad of", r"\bplethora\b", r"embark(?:s|ed|ing)? on a journey",
        r"it goes without saying", r"stands? as a testament",
    ],
    "promo": [
        r"\b(?:revolutionary|groundbreaking|cutting[- ]edge|world[- ]class|industry[- ]leading|"
        r"next[- ]level|best[- ]in[- ]class|unprecedented|seamless(?:ly)?|paradigm[- ]shifting|transformative|holistic)\b",
        r"\bleverag(?:e|es|ed|ing)\b",
        r"\bunleash(?:ing)? \w+", r"\bempower(?:ing|s)? you to\b",
    ],
    "transition": [
        r"\b(?:moreover|furthermore|additionally|in addition|that being said|with that said|on top of that)\b",
        r"\b(?:however|nevertheless|nonetheless),", r"\b(?:therefore|thus|hence|consequently),",
    ],
    "conclusion": [r"\b(?:in conclusion|to summarize|in summary|all in all|at the end of the day|ultimately)[,.]"],
    "hedge": [
        r"\b(?:arguably|generally speaking|broadly speaking|it seems that|it can be said|"
        r"more often than not|to some extent|quite simply)\b",
    ],
    "profoundity": [
        r"it['\u2019]s (?:not|never) about \w+", r"at its (?:core|heart)", r"the real (?:power|value|question) lies",
        r"more than (?:just )?\w+",
    ],
    "enthusiasm": [r"\b(?:amazing|incredible|exciting|fascinating|brilliant|stunning|game[- ]changing)\b"],
}
_CONTRAST = {
    "de": [r"nicht (?:nur|um \w+ zu) .{0,60},? sondern", r"es geht nicht um .{0,50},? sondern um",
           r"\w+ ist nicht \w+[,.]?\s+es ist \w+"],
    "en": [r"not (?:just|about|only) [^.!?\n]{0,60}, (?:but|it) ",
           r"\bit\s*['\u2019]?\s*(?:is|was|s)?\s*(?:not|never)\b[^.]{0,40}\.\s*it\s+(?:is|was|['\u2019]s)?\s?\w+",
           r"\w+ rather than \w+"],
}
_LEX = {"de": _DE, "en": _EN}
_RULEID = {"filler": ("de-filler-opener", "en-filler-opener"), "promo": ("de-promo", "en-promo"),
           "transition": ("transition", "transition"), "conclusion": ("conclusion", "conclusion"),
           "hedge": ("hedging", "hedging"), "profoundity": ("profundity", "profundity"),
           "enthusiasm": ("enthusiasm", "enthusiasm")}

# Tolerated surfaces: never penalised on their own.
_TOLERATED = ("—", "–", "-", ":", ";")


@dataclass
class Finding:
    rule: str
    line: int
    col: int
    excerpt: str
    why: str
    fix: str = ""

    def as_dict(self) -> dict:
        cat, sev, _ = RULES[self.rule]
        return {"rule": self.rule, "category": cat, "severity": sev, "line": self.line,
                "col": self.col, "excerpt": self.excerpt, "why": self.why, "fix": self.fix}


def _line_offsets(text: str) -> list[int]:
    offs, pos = [0], 0
    for ln in text.splitlines():
        pos += len(ln) + 1
        offs.append(pos)
    return offs


def _locate(abspos: int, offs: list[int]) -> tuple[int, int]:
    line = 1
    for i, off in enumerate(offs):
        if off > abspos:
            break
        line = i + 1
    return line, abspos - offs[line - 1] + 1


def scan(text: str, lang: str | None = None, max_findings: int = 400) -> list[Finding]:
    """Full rule pass over prose. lang: 'de'|'en'|None=auto-detect per text."""
    if lang not in ("de", "en"):
        d = detect_lang(text)
        lang = d if d in _LEX else "en"
    lex, offs, out = _LEX[lang], _line_offsets(text), []
    seen: set[tuple] = set()

    def emit(rid: str, matched: str, abspos: int, fix: str = "") -> None:
        key = (rid, abspos)
        if key in seen:
            return
        seen.add(key)
        line, col = _locate(abspos, offs)
        out.append(Finding(rid, line, col, " ".join(matched.split())[:120], RULES[rid][2], fix))

    clean_text = PROTECT_RE.sub(lambda match: re.sub(r"[^\n]", " ", match[0]), text)
    for match in damaged_joins(clean_text):
        emit("damaged-join", match[0], match.start(), "Keep the comma and remove the extra full stop.")
    contrasts, transitions = [], []
    end = 0
    for clean in paragraphs(clean_text):
        ppos = clean_text.find(clean, end)
        end = ppos + len(clean)
        p = text[ppos:end]
        for bucket, pats in lex.items():
            rid = _RULEID[bucket][0 if lang == "de" else 1]
            for pat in pats:
                for m in re.finditer(pat, clean, re.I):
                    if bucket == "transition":
                        transitions.append((m[0], ppos + m.start()))
                    else:
                        emit(rid, m[0], ppos + m.start())
        for pat in _CONTRAST[lang]:
            contrasts.extend((m[0], ppos + m.start()) for m in re.finditer(pat, clean, re.I))
        dashes = sum(clean.count(c) for c in ("—", "–"))
        if dashes >= 3:
            emit("formatting", f"{dashes}× dash", ppos, "One dash is fine; a dash every sentence is a habit.")
        if p.count("**") >= 4:
            emit("formatting", "bold ×" + str(p.count("**") // 2), ppos, "Bold every other word and none stand out.")

    if len({position for _, position in contrasts}) >= 2:
        for value, position in contrasts:
            emit("contrast", value, position)
    transition_counts = Counter(word.casefold().rstrip(",") for word, _ in transitions)
    for value, position in transitions:
        if len(transitions) >= 4 or transition_counts[value.casefold().rstrip(",")] >= 2:
            emit("transition", value, position)

    if len(sentences(text)) >= 5:
        r = rhythm(text)
        if r["uniform"]:
            line, col = _locate(len(text) // 2, offs)
            out.append(Finding("rhythm", line, col, f"cv={r['cv']} mean={r['mean']}w",
                               RULES["rhythm"][2], "Vary sentence length; split or merge one or two."))
    for gram, cnt in repeated_phrases(text, min_count=3):
        m = re.search(r"\W+".join(re.escape(w) for w in gram.split()), text, re.I)
        line, col = _locate(m.start() if m else 0, offs)
        out.append(Finding("repetition", line, col, f"\u201c{gram}\u201d ×{cnt}", RULES["repetition"][2],
                           "Keep one instance or merge the duplicates."))
    if len(re.findall(r"!", text)) >= 4:
        out.append(Finding("enthusiasm-punct", 1, 1, "!" * 0 + "exclamations",
                           RULES["enthusiasm-punct"][2], "Cut to the one place excitement is earned."))

    if lang == "en":
        _english_extras(text, clean_text, offs, out)
    _repetition_findings(text, offs, out)
    out.sort(key=lambda f: (f.line, f.col))
    return out[:max_findings]


_INTENSIFIER = re.compile(r"\b(?:very|really|extremely|incredibly|truly|absolutely|totally|utterly|deeply|profoundly|immensely|vastly)\b", re.I)
_QUESTION_ANSWER = re.compile(r"[^.!?\n]{8,80}\?\s+(?:It|That|This|The answer|Simple|Because|Well|Yes|No)\b[^.!?\n]{0,70}[.!]")
_INSPIRING = re.compile(r"(?:a )?(?:brighter|better|new) (?:future|tomorrow|chapter|era)|only the beginning|journey (?:has )?(?:just )?begun|"
                        r"together,? (?:we|they) (?:can|will)|the future (?:is|belongs)|embrac(?:e|es|ed|ing) (?:the )?(?:future|change|flexibility)|"
                        r"thrive in (?:this|an?|the)\b", re.I)
_EMOTION = [r"heart (?:pounded|hammered|raced|skipped a beat|sank|clenched)", r"breath (?:she|he|i|they) (?:didn['\u2019]t|did not) (?:know|realize|realise)",
            r"shivers? (?:ran|crept|went|raced) (?:down|up)", r"a mixture of \w+ and \w+", r"eyes (?:sparkled|twinkled|glistened with)",
            r"tears (?:welled|pricked|stung)", r"blood (?:ran|turned) cold", r"time (?:seemed to )?(?:stood|stand|froze) still",
            r"a knot (?:formed )?in (?:her|his|my|their) stomach", r"(?:let|lets) out a breath"]


def _english_extras(text: str, clean_text: str, offs: list[int], out: list[Finding]) -> None:
    """English-only checks that need the whole text: stacked intensifiers, self-answered questions, uplifting endings, stock emotions, dashes."""
    def emit(rid: str, matched: str, position: int, fix: str = "") -> None:
        line, col = _locate(position, offs)
        out.append(Finding(rid, line, col, " ".join(matched.split())[:120], RULES[rid][2], fix))

    count = max(len(words(clean_text)), 1)
    hits = list(_INTENSIFIER.finditer(clean_text))
    if len(hits) >= 3 and 100 * len(hits) / count >= 1.2:
        emit("intensifier", f"intensifiers ×{len(hits)} (very, really, truly …)", hits[0].start(), "Keep the one that earns its place; cut the rest.")
    questions = list(_QUESTION_ANSWER.finditer(clean_text))
    if len(questions) >= 2:
        for match in questions:
            emit("rhetorical-question", match[0], match.start(), "State the point directly.")
    tail = clean_text.rstrip()[-420:]
    ending = _INSPIRING.search(tail)
    if ending and count >= 60:
        emit("inspirational-ending", ending[0], len(clean_text.rstrip()) - len(tail) + ending.start(), "End on a concrete image or the last fact instead.")
    stock = [m for pat in _EMOTION for m in re.finditer(pat, clean_text, re.I)]
    if len(stock) >= 2:
        for match in stock:
            emit("emotion-cliche", match[0], match.start(), "Name what the character does or notices instead.")
    dashes = clean_text.count("—") + clean_text.count(" – ")
    if dashes >= 4 and 100 * dashes / count >= 1.2:
        emit("dash-density", f"{dashes} dashes in {count} words", clean_text.find("—") if "—" in clean_text else 0, "Use full stops and commas for most of them.")
    mixed = hw_variant.analyse(text)
    if mixed["variant"] == "mixed":
        shown = ", ".join(list(mixed["minority"])[:4])
        emit("variant-mix", f"{mixed['dominant']} text with: {shown}", 0, "Keep one spelling variant: " + "; ".join(f"{w} → {v['suggest']}" for w, v in list(mixed["minority"].items())[:4]))


def _repetition_findings(text: str, offs: list[int], out: list[Finding]) -> None:
    report = _repetition(text)
    if report["verdict"] == "collapse":
        position = report["collapse_starts_at"] or 0
        line, col = _locate(position, offs)
        out.append(Finding("collapse", line, col, "; ".join(report["reasons"])[:120], RULES["collapse"][2],
                           "Keep the text up to this point and regenerate the rest; do not edit the loop by hand."))
    elif report["verdict"] in ("repetitive", "refrain"):
        for item in report["evidence"][:3]:
            if item["kind"] in ("repeated-line", "repeated-sentence", "identical-paragraph", "repeated-line-run"):
                found = text.casefold().find(item["text"].casefold().rstrip("…")[:40])
                line, col = _locate(max(found, 0), offs)
                out.append(Finding("repeated-line", line, col, f"\u201c{item['text'][:70]}\u201d ×{item['count']}", RULES["repeated-line"][2],
                                   "Keep it only if the repetition is deliberate."))
