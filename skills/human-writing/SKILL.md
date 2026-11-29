---
name: human-writing
description: >
    Human writing and anti-AI-slop skill for generating, rewriting, auditing
    and calibrating prose in German and English: blog posts, docs, READMEs,
    marketing copy, UX texts, creative writing, dialogue, emails, reports.
    Use when asked to write/humanize/de-slop/audit text, audit or rewrite
    website content (single URL, sitemap, crawl, local Astro/React/Markdown
    project), or preserve a personal voice. Ships offline Python linter
    (scripts/lint_text.py), website auditor with SSRF-guarded crawler
    (scripts/website_audit.py), and safe project rewrite tool with dry-run
    default (scripts/project_audit.py). Detection and rules only: reports
    never assert authorship; rewriting is authored by the agent, applied
    only after approval.
license: MIT
metadata:
    author: danielschmid
    version: "1.4.0"
compatibility: Python 3.10+, stdlib only. Network only for public URL audits;
    all text analysis works offline. Fixtures mode for offline crawl tests.
---

# Human Writing & Anti-AI-Slop

Improve actual writing quality. Never disguise text for detectors, never
assert or deny who wrote something, never rewrite what already works.

## When this skill activates

Activate for any prose task: write/rewrite/audit human-facing text (DE or EN)
— articles, docs, READMEs, changelogs, emails, marketing, UX strings, stories,
dialogue — or website content audit/rewrite via the scripts below. Do NOT
activate for pure code edits, config, or commit messages with no prose intent.

## Mode selection (first decision, always)

| Task | Mode | Details |
|---|---|---|
| Write new text | A Generate | section below + `references/style-{de,en}.md` per language |
| Improve existing text | B Rewrite | `references/fidelity-rules.md` first |
| Report problems, no edit | C Audit | `references/patterns-core.md` + linter |
| Audit a live site | D Website Audit | `scripts/website_audit.py`, `references/website-audit.md` |
| Rewrite site content | E Website Rewrite | D then `references/website-rewrite.md` |
| Plan, audit or revise connected fiction | G Long-form fiction | `references/long-form-fiction.md` + `scripts/fiction_audit.py` |
| Learn a user's voice | F Voice Calibration | `references/voice-calibration.md` |

Before any write: internally settle genre, audience, language, intent. Load
only the references the task needs (progressive disclosure; do not read all
of `references/` per small edit). Never rewrite unasked; never open with a
question that a default would answer.

## Binding rules (all modes)

1. Meaning first: a rewrite may not change, invent, or drop facts. Missing
   facts get reported as missing — never fabricated.
2. Density decides severity: one flagged phrase is noise; clusters are worth
   fixing. Isolated hits are reported as informational, not errors.
3. What stays untouched: quotes, code, numbers, links, protected technical
   spans, deliberate literary/rhetorical devices, domain terminology.
4. No authorship verdicts, no "X% human" scores. Scores count findings only.
5. Linter output serves the text; text never serves the linter. If a rule
   fires on a good sentence, the sentence wins.
6. Priority: facts > intent > user instructions > voice profile > genre rules
   > style rules > linter.
7. Rewrite loops terminate: max 2 passes; then keep the better version, don't
   grind linter numbers.
8. DE and EN have separate rule sets; DE is not translated EN rules. Default
   de-DE; honor configured AT/CH variants, US/EN variants.
9. Site work: dry-run first, apply only approved edits, protected regions
   (code, frontmatter, ARIA, URLs, slugs, canonicals) never edited silently.

## Generate discipline (Mode A)

Draft with the reader and subject fixed: specific claims over important-
sounding ones, varied sentence lengths, direct verbs, genre-appropriate
register. No staged openers, no booster adjectives without evidence, no
conclusion that only echoes. Good text is finished in pass one — the rewrite
modes are for existing text, not a license to churn fresh drafts.

## Tools (run; don't reimplement)

```bash
python3 scripts/lint_text.py FILE... --lang de|en|auto   # offline linter; JSON/text; CI exit codes
python3 scripts/website_audit.py URL [--crawl|--sitemap --max-pages N]   # public site audit
python3 scripts/project_audit.py audit|plan|apply|validate DIR           # local project; dry-run default
```

`website_audit.py --fixtures DIR` runs offline against local fixtures (used
by tests). Rewrites in project mode arrive as agent-authored proposals in a
patch JSON; `apply` validates protected spans and applies — dry-run unless
`--write`. See `references/agent-integration.md` for Claude Code / Codex
activation, limitations and honest capability notes (Python never rewrites
prose productively).

## English editorial audit (since 1.4.0)

For English text the order is original, audit, targeted revision, verification. Load `references/editorial-profiles-en.md` for the profile of
the text kind (fiction, long-form fiction, NPC dialogue and game narrative, article or devlog, website copy, rewrite job). Keep the
original untouched and stored; the revision is a separate text.

```bash
python3 scripts/lint_text.py FILE --lang en --format json      # rule findings, density score, repetition and spelling-variant findings
python3 scripts/hw_repetition.py FILE                          # repetition and generation-collapse report (exit 1 on collapse)
python3 scripts/hw_fidelity.py ORIGINAL REVISED                # does the revision keep facts, names, quotes, order, length? (exit 1 = reject)
```

* A generation collapse (a line repeated many times in a row, a cycling block, a text that stops moving) is a failed generation: keep the
  original, report it, do not edit the loop. A refrain the author planned is not a collapse.
* A revision is accepted only when `hw_fidelity.py` finds no hard failure: no changed or added numbers or names, no changed quoted dialogue,
  no length change beyond 25 % (beyond 10 % is a warning), no broken order of points, no more repetition than before. It counts as improved
  only when the weighted pattern findings dropped or a repetition problem went away; many changes alone are not an improvement.
* Maximum two revision passes; if a pass makes the text worse, keep the better earlier version and report the conflict.
* The score counts findings. It is not evidence of who wrote a text and not a detector probability. Do not push a good text to 100.
* Keep one spelling variant (en-US or en-GB) per text.

## Language review

Check grammar, tense, syntax, punctuation and idiom in the original language.
Quote the exact affected passage and distinguish an error from an optional
change. Look for literal translations, accidental repetition, damaged joins
and empty framing. Inspect repeated contrast frames in context. Preserve
isolated, purposeful contrasts, dialogue fragments and intentional repetition.

## Long-form fiction (Mode G)

When available, use `story-writing` for story planning and canonical review,
and `article-writing` for article structure, sources and fact checking. Keep
the following workflow for existing fiction integrations.

Use a versioned plan and evidence-backed continuity ledger. Review scenes,
chapters and the manuscript for continuity, voice, pacing and repetition.
Use the exact-quotation evidence contract in `references/long-form-fiction.md`.
The offline CLI adds evidence for repeated wording and style candidates.
Require exact excerpts, an actionable correction and a reason before acting
on findings. Verify central conflicts independently and treat approximate
clock expressions as ranges. Check the sentence boundaries around a patch
and reject any candidate that introduces a new duplicate or breaks fidelity.
Narrative judgment requires the supplied plan and a semantic review.

```bash
python3 scripts/fiction_audit.py chapter-01.md chapter-02.md --lang en
```

## Reading list (load per task, not per session)

- `references/patterns-core.md` — 15 pattern categories + what stays allowed
- `references/style-de.md` / `style-en.md` — per-language rule sets
- `references/genre-guides.md` — docs, business, editorial, marketing, UX, creative
- `references/creative-writing.md` — dialogue, POV, pacing (separate law)
- `references/fidelity-rules.md` — what a rewrite may not touch
- `references/quality-gates.md` — the 11 gates, pass criteria
- `references/voice-calibration.md` + `assets/voice-profile.template.md`
- `references/website-audit.md` / `website-rewrite.md` / `website-voice.md`
- `references/seo-content.md` · `references/accessibility-content.md`
- `references/editorial-profiles-en.md` — English profiles: fiction, long-form, NPC/game narrative, articles/devlogs, rewrite jobs
- `references/agent-integration.md` — per-agent activation + integration table
- `references/sources.md` — OSS lineage, licenses, attribution
