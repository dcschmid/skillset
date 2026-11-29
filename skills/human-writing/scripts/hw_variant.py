"""hw_variant.py — which English a text is written in, and whether it stays in it.

Stdlib only. Counts American and British spellings from a list of unambiguous pairs. A text should keep one variant. Words that are
the same in both (and words where the pairs differ in meaning, like "license" and "practice") are not counted.
"""
from __future__ import annotations

import re

# (American, British). Only pairs where one form is wrong in the other variant.
PAIRS = [
    ("color", "colour"), ("colors", "colours"), ("colored", "coloured"), ("colorful", "colourful"), ("favor", "favour"),
    ("favorite", "favourite"), ("honor", "honour"), ("humor", "humour"), ("labor", "labour"), ("neighbor", "neighbour"),
    ("neighbors", "neighbours"), ("behavior", "behaviour"), ("flavor", "flavour"), ("harbor", "harbour"), ("rumor", "rumour"),
    ("vapor", "vapour"), ("savior", "saviour"), ("splendor", "splendour"), ("odor", "odour"), ("armor", "armour"), ("candor", "candour"),
    ("center", "centre"), ("centers", "centres"), ("meter", "metre"), ("theater", "theatre"), ("fiber", "fibre"), ("somber", "sombre"),
    ("luster", "lustre"), ("specter", "spectre"), ("saber", "sabre"), ("maneuver", "manoeuvre"),
    ("organize", "organise"), ("organized", "organised"), ("organization", "organisation"), ("realize", "realise"), ("realized", "realised"),
    ("recognize", "recognise"), ("recognized", "recognised"), ("apologize", "apologise"), ("emphasize", "emphasise"),
    ("summarize", "summarise"), ("criticize", "criticise"), ("authorize", "authorise"), ("civilization", "civilisation"),
    ("memorize", "memorise"), ("specialize", "specialise"), ("utilize", "utilise"), ("visualize", "visualise"), ("standardize", "standardise"),
    ("analyze", "analyse"), ("analyzed", "analysed"), ("paralyze", "paralyse"), ("catalyze", "catalyse"),
    ("defense", "defence"), ("offense", "offence"), ("pretense", "pretence"),
    ("gray", "grey"), ("traveling", "travelling"), ("traveled", "travelled"), ("traveler", "traveller"), ("canceled", "cancelled"),
    ("labeled", "labelled"), ("modeling", "modelling"), ("modeled", "modelled"), ("signaled", "signalled"), ("fueled", "fuelled"),
    ("leveled", "levelled"), ("counselor", "counsellor"), ("jewelry", "jewellery"), ("woolen", "woollen"),
    ("catalog", "catalogue"), ("dialog", "dialogue"), ("analog", "analogue"), ("program", "programme"),
    ("plow", "plough"), ("skeptic", "sceptic"), ("skeptical", "sceptical"), ("aluminum", "aluminium"), ("tire", "tyre"),
    ("pajamas", "pyjamas"), ("mold", "mould"), ("smolder", "smoulder"), ("cozy", "cosy"), ("donut", "doughnut"),
    ("ax", "axe"), ("check", "cheque"), ("curb", "kerb"), ("draft", "draught"), ("story", "storey"),
    ("toward", "towards"), ("afterward", "afterwards"), ("learned", "learnt"), ("spelled", "spelt"), ("dreamed", "dreamt"),
    ("burned", "burnt"), ("spilled", "spilt"), ("leaped", "leapt"), ("gotten", "got"),
]
# Pairs where one form is also a normal word in the other variant ("check", "story", "program", "learned", "toward") or where usage varies
# widely. They never count as evidence.
AMBIGUOUS = {"gray", "grey", "check", "draft", "story", "tire", "program", "got", "gotten", "ax", "learned", "burned", "spilled", "leaped", "dreamed", "spelled",
              "toward", "dialog", "mold", "plow", "catalog", "donut", "cozy"}
_US = {a: b for a, b in PAIRS if a not in AMBIGUOUS and b not in AMBIGUOUS}
_UK = {b: a for a, b in PAIRS if a not in AMBIGUOUS and b not in AMBIGUOUS}
_WORD = re.compile(r"[A-Za-z]+")


def analyse(text: str) -> dict:
    """``variant`` is ``en-US``, ``en-GB``, ``mixed`` or ``unknown``; ``minority`` lists the spellings that break the dominant variant."""
    us: dict[str, int] = {}
    uk: dict[str, int] = {}
    for match in _WORD.finditer(text):
        word = match.group(0).casefold()
        if word in _US:
            us[word] = us.get(word, 0) + 1
        elif word in _UK:
            uk[word] = uk.get(word, 0) + 1
    a, b = sum(us.values()), sum(uk.values())
    if not a and not b:
        variant, minority = "unknown", {}
    elif a and not b:
        variant, minority = "en-US", {}
    elif b and not a:
        variant, minority = "en-GB", {}
    else:
        variant = "mixed"
        minority = {w: (_UK[w] if w in _UK else _US[w]) for w in (uk if a >= b else us)}
    return {"variant": variant, "american": us, "british": uk, "dominant": ("en-US" if a >= b else "en-GB") if (a or b) else None,
            "minority": {w: {"suggest": s, "count": (uk if w in uk else us)[w]} for w, s in minority.items()},
            "note": "spelling pairs only; words that are the same in both variants are not evidence"}


def convert(word: str, target: str) -> str | None:
    """The spelling of ``word`` in ``target`` ("en-US" or "en-GB"), keeping its capitalisation, or None when it already fits or is not in the list."""
    low = word.casefold()
    table = _UK if target == "en-US" else _US
    other = table.get(low)
    if other is None:
        return None
    if word.isupper() and len(word) > 1:
        return other.upper()
    return other.capitalize() if word[:1].isupper() else other
