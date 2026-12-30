# human-writing

Write and revise English and German documentation, website copy, articles, UX text, and creative prose. Preserve facts, terminology, and the author’s voice.

Profile: Private and Working. Preparation: Provide the text or path, audience, language, and purpose. Include representative writing samples when voice matters.

Expected result: A revision or audit with concrete observations. Python tools detect patterns; the agent writes the replacement prose.

Requirements and limits: Lint findings do not identify authorship. Protect code, URLs, technical terms, and facts. Project rewrites start as dry runs and are applied within the approval already given.

## human-writing: Installation and examples

Install from the repository root:

```bash
tools/install-skills.sh human-writing
```

Try these prompts in your target project:

**Claude Code:**

```text
Use the human-writing skill. Rewrite README.md in English for developers seeing the project for the first time. Preserve commands, links, and facts, and replace filler with concrete explanations.
```

**Codex:**

```text
Use the human-writing skill. Audit these three posts for repetition and empty phrasing. Report only, with a suggested improvement for each finding.
```

**oh-my-pi:**

```text
Use the human-writing skill. Rewrite the introduction using my supplied samples as a voice reference. Preserve my tone and do not invent product promises.
```

## What to verify

Compare the revision with the source for names, amounts, dates and qualifications. Flag uncertain meaning instead of silently resolving it. See [fidelity rules](references/fidelity-rules.md).

## human-writing: Self-test

Run `tools/verify.sh human-writing` from the repository root for the full suite.
For the text linter alone, run the following command there.

```bash
python3 skills/human-writing/tests/test_lint_text.py
```

## Files and further reading

Start with [SKILL.md](SKILL.md) for the binding agent workflow. This README
contains the usage guide, host examples, and direct tool instructions.

- [references/](references/): Detailed guidance and rules.
- [assets/](assets/): Support files and templates.
- [examples/](examples/): Worked examples.
- [tests/](tests/): Self-tests and fixtures.

These files are present in the skill directory. Check the relevant workflow
or command help before running a tool directly. Helper modules are not
standalone CLI entry points.

- [hw_extract.py](scripts/hw_extract.py)
- [hw_http.py](scripts/hw_http.py)
- [hw_report.py](scripts/hw_report.py)
- [hw_rules.py](scripts/hw_rules.py)
- [hw_text.py](scripts/hw_text.py)
- [lint_text.py](scripts/lint_text.py)
- [project_audit.py](scripts/project_audit.py)
- [website_audit.py](scripts/website_audit.py)

## Run tools directly

Run these examples from this skill directory, for example after
`cd skills/human-writing` from the repository root. Replace `/path/...` with
existing paths. Set up required programs before running the commands.

```bash
python3 scripts/lint_text.py /path/to/README.md --lang de
python3 scripts/project_audit.py audit /path/to/project
```

## Long-form fiction in 1.2.0

Use Mode G with a plan and the established facts for the story. The optional
`fiction_audit.py` command reports repeated passages with chapter and character
offsets. Pass `--motif` for deliberate repetitions. A semantic review assesses
continuity, pacing, character knowledge and literary quality with exact quotations.
Version 1.2.0 adds checks for damaged sentence joins, nearby repetitions,
localized repairs, rough time intervals, and evidence quality. Each finding
records a verification method and status. The article, website and project
audit commands keep their existing interfaces.

```bash
python3 scripts/fiction_audit.py chapter-01.md chapter-02.md --lang en
python3 tests/test_fiction_audit.py
```

`hw_text.editorial_orthography(text, language)` proposes narrow German technical compound and nominalization repairs. It preserves quoted material and code, never rewrites files, and requires contextual verification before application.

## What is new in 1.4.0

English editorial audit: `scripts/hw_repetition.py` (repetition and generation-collapse detection), `scripts/hw_fidelity.py` (revision against
original: facts, names, quotes, order, length, repetition, pattern weight), `scripts/hw_variant.py` (American or British spelling), more English
pattern rules in `hw_rules.py` (intensifier stacks, self-answered questions, uplifting endings, stock emotions, dash density) and a score that
looks at findings in total instead of per axis. `references/editorial-profiles-en.md` holds the profiles. Tests: `tests/test_repetition_fidelity.py`.
