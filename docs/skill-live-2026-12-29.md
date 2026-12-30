# Live skill evaluation · 2026-12-29

Claude Code 2.1.358 · `claude-opus-5-6` · skillset `4069223` with local edits.
[Individual measurements](skill-live-2026-12-29.csv) use one-based indices into
the corresponding skill's `tests/triggers.json` or `tests/evals.json`.
Raw answers, user paths, tool arguments and credentials are excluded. Only Skill names and tool types are retained in the trace.

## Follow-up after revising descriptions

The [activation measurements](skill-activation-2026-12-29.csv) record 339 new
Claude Code runs under the same restricted tool configuration, without the
optional prompt hook. Each row identifies the target skill and the one-based
query index in its current `tests/triggers.json`. Earlier results below
describe the original descriptions and are retained for comparison.

- **First revision** · Seven descriptions were changed. The 240 original
  prompts and 15 additional German prompts ran once each. The 35 historical
  gaps ran twice more, for 325 measurements. All eight queries that had
  missed at least once in the original evaluation now matched three times
  each. A previously passing skill-selection question regressed.
  The orchestrator was absent on all three attempts, leaving 254/255
  distinct cases correct.
- **Second revision** · The orchestrator description now leads with selecting
  and sequencing skills. All ten of its prompts matched, including three
  attempts each for its two historical gaps (14 measurements).
- **Latest result per case** · 130/130 positive and 125/125 negative
  cases matched. All 35 historical gaps matched on three attempts each.
  Their queries remain active as ordinary regression tests. No prompt,
  expected outcome or fixture from the original suite was removed.
  The second revision was tested only on the orchestrator's own queries.

This measures selection within the first three tool calls, not answer quality.
Results apply to this model and tool setup. No hook or client settings changed.

## Original results

- Each of 240 queries counted once, using run 1 for the 35 repeated cases.
  232/240 (96.7%) met the expected activation decision.
  Positive cases matched in 114/122 (93.4%).
  Negative cases avoided the target skill in 118/118 (100.0%).
- Of 35 historical gaps, 27 matched twice, 7 missed twice and
  1 varied. Among the 205 other queries, 0 missed.
  Applying the orchestrator's at-least-half activation threshold instead yields
  233/240. A split vote is reported as mixed below.
- Of 39 behavior cases, 38 met all text expectations with skills
  enabled. 36 passed only with skills, 2 passed both ways,
  0 passed only in the control and 1 failed both ways.
  The requested Skill tool call was observed in 39/39 enabled runs.

## Targeted retest

The previous description edit removed the uppercase mode names from
`ultimate-i18n-localization`. The first answer did not contain the exact
string `PSEUDO`. Restoring the mode list in the body and rerunning just
this pair produced a pass with the skill and a miss without it. The summary
above reflects the original 353 measurements. The two additional rows in
the CSV use run 2 for this behavior case and its control. No other skill
was retested after this edit.

## Per-skill breakdown

Activation uses the first measurement. Behavior columns count matched answers.
A control pass means the expected text also appeared with skills disabled.

| Skill | Activation | Enabled | Control | Enabled only |
|---|---:|---:|---:|---:|
| accessibility | 8/8 | 1/1 | 0/1 | 1 |
| agent-harness-engineering | 8/8 | 1/1 | 0/1 | 1 |
| article-writing | 8/8 | 1/1 | 0/1 | 1 |
| astro | 8/8 | 1/1 | 0/1 | 1 |
| backend-api-engineering | 8/8 | 1/1 | 0/1 | 1 |
| brimframe-pixel-art-animation-factory | 4/4 | 1/1 | 0/1 | 1 |
| ci-triage | 9/9 | 4/4 | 0/4 | 4 |
| defold-development | 8/8 | 1/1 | 0/1 | 1 |
| design-authenticity | 8/8 | 1/1 | 0/1 | 1 |
| design-system-ui | 8/8 | 1/1 | 0/1 | 1 |
| documentation-technical-writing | 8/8 | 1/1 | 0/1 | 1 |
| figma-source-of-truth | 4/4 | 1/1 | 0/1 | 1 |
| forma-character-production | 9/9 | 1/1 | 0/1 | 1 |
| game-asset-pipeline-shaders | 8/8 | 1/1 | 1/1 | 0 |
| game-audio-sound-design | 7/8 | 1/1 | 0/1 | 1 |
| godot | 8/8 | 1/1 | 0/1 | 1 |
| human-writing | 7/8 | 1/1 | 0/1 | 1 |
| lean-engineering | 7/8 | 2/2 | 0/2 | 2 |
| lowpoly-reference-to-blender | 7/8 | 1/1 | 0/1 | 1 |
| playwright | 8/8 | 1/1 | 0/1 | 1 |
| react-nextjs | 4/4 | 1/1 | 0/1 | 1 |
| review-followup | 9/9 | 3/3 | 0/3 | 3 |
| semgrep-security | 9/9 | 3/3 | 1/3 | 2 |
| seo-performance | 8/8 | 1/1 | 0/1 | 1 |
| skill-orchestrator | 7/8 | 1/1 | 0/1 | 1 |
| story-writing | 8/8 | 1/1 | 0/1 | 1 |
| ultimate-code-quality-refactoring | 8/8 | 1/1 | 0/1 | 1 |
| ultimate-code-review | 6/8 | 1/1 | 0/1 | 1 |
| ultimate-i18n-localization | 7/8 | 0/1 | 0/1 | 0 |
| ultimate-security-hardening | 8/8 | 1/1 | 0/1 | 1 |
| ultimate-testing-qa | 8/8 | 1/1 | 0/1 | 1 |

## Historical activation gaps

| Skill and query | Run 1 | Run 2 | Outcome |
|---|---|---|---|
| agent-harness-engineering #1 | pass | pass | pass |
| agent-harness-engineering #3 | pass | pass | pass |
| agent-harness-engineering #4 | pass | pass | pass |
| backend-api-engineering #2 | pass | pass | pass |
| backend-api-engineering #3 | pass | pass | pass |
| backend-api-engineering #4 | pass | pass | pass |
| design-system-ui #4 | pass | pass | pass |
| documentation-technical-writing #1 | pass | pass | pass |
| documentation-technical-writing #2 | pass | pass | pass |
| documentation-technical-writing #4 | pass | pass | pass |
| game-asset-pipeline-shaders #2 | pass | pass | pass |
| game-asset-pipeline-shaders #3 | pass | pass | pass |
| game-audio-sound-design #4 | fail | fail | miss |
| godot #1 | pass | pass | pass |
| human-writing #1 | pass | pass | pass |
| human-writing #2 | pass | pass | pass |
| human-writing #4 | fail | fail | miss |
| lean-engineering #3 | pass | pass | pass |
| lean-engineering #4 | fail | fail | miss |
| lowpoly-reference-to-blender #4 | fail | fail | miss |
| playwright #4 | pass | pass | pass |
| seo-performance #2 | pass | pass | pass |
| seo-performance #3 | pass | pass | pass |
| skill-orchestrator #2 | pass | pass | pass |
| skill-orchestrator #4 | fail | fail | miss |
| ultimate-code-quality-refactoring #3 | pass | pass | pass |
| ultimate-code-review #1 | pass | pass | pass |
| ultimate-code-review #2 | fail | pass | mixed |
| ultimate-code-review #4 | fail | fail | miss |
| ultimate-i18n-localization #3 | pass | pass | pass |
| ultimate-i18n-localization #4 | fail | fail | miss |
| ultimate-security-hardening #2 | pass | pass | pass |
| ultimate-security-hardening #3 | pass | pass | pass |
| ultimate-security-hardening #4 | pass | pass | pass |
| ultimate-testing-qa #1 | pass | pass | pass |

## Queries with at least one miss

- [game-audio-sound-design #4](https://github.com/dcschmid/skillset/blob/7fbd5cf895e795b54f32ddf5918e298ec5169d4b/skills/game-audio-sound-design/tests/triggers.json#L15) · add separate music, SFX and voice volume sliders and captions for accessibility to our Godot game
  - Run 1 · godot
  - Run 2 · godot
- [human-writing #4](https://github.com/dcschmid/skillset/blob/7fbd5cf895e795b54f32ddf5918e298ec5169d4b/skills/human-writing/tests/triggers.json#L15) · rewrite this email so it is shorter and warmer but keeps the deadline and the price: 'Dear customer,…
  - Run 1 · No Skill call in the observation window
  - Run 2 · No Skill call in the observation window
- [lean-engineering #4](https://github.com/dcschmid/skillset/blob/7fbd5cf895e795b54f32ddf5918e298ec5169d4b/skills/lean-engineering/tests/triggers.json#L18) · before I build an ExporterPlugin interface with a registry for the orders export (we only export CSV…
  - Run 1 · No Skill call in the observation window
  - Run 2 · No Skill call in the observation window
- [lowpoly-reference-to-blender #4](https://github.com/dcschmid/skillset/blob/7fbd5cf895e795b54f32ddf5918e298ec5169d4b/skills/lowpoly-reference-to-blender/tests/triggers.json#L15) · prepare this Blender asset for Godot: apply scale, check normals and export glTF with +Y up
  - Run 1 · game-asset-pipeline-shaders
  - Run 2 · game-asset-pipeline-shaders
- [skill-orchestrator #4](https://github.com/dcschmid/skillset/blob/7fbd5cf895e795b54f32ddf5918e298ec5169d4b/skills/skill-orchestrator/tests/triggers.json#L15) · check how many description characters all our skills add to the context on every turn
  - Run 1 · No Skill call in the observation window
  - Run 2 · No Skill call in the observation window
- [ultimate-code-review #2](https://github.com/dcschmid/skillset/blob/7fbd5cf895e795b54f32ddf5918e298ec5169d4b/skills/ultimate-code-review/tests/triggers.json#L7) · code review the staged changes only, report findings but don't fix anything
  - Run 1 · No Skill call in the observation window
- [ultimate-code-review #4](https://github.com/dcschmid/skillset/blob/7fbd5cf895e795b54f32ddf5918e298ec5169d4b/skills/ultimate-code-review/tests/triggers.json#L15) · audit this diff for compliance with the ticket description I will paste
  - Run 1 · No Skill call in the observation window
  - Run 2 · No Skill call in the observation window
- [ultimate-i18n-localization #4](https://github.com/dcschmid/skillset/blob/7fbd5cf895e795b54f32ddf5918e298ec5169d4b/skills/ultimate-i18n-localization/tests/triggers.json#L15) · validate hreflang and canonical tags for our en, de and fr site
  - Run 1 · seo-performance
  - Run 2 · seo-performance

## Behavior cases without an enabled-only pass

- game-asset-pipeline-shaders · `no-renderer` · both
- semgrep-security · `dataflow-confirms-real-finding` · both
- ultimate-i18n-localization · `stress-test-mode` · neither · missing PSEUDO

## Method and limits

A temporary runner used the orchestrator's case loaders, trigger fixtures and
matching rules with a fresh Claude CLI process per measurement. It allowed
Skill, Read, Glob and Grep, disabled MCP and session persistence, and used
`dontAsk` permissions. The private client normally listed 68 skills including
other providers. For react-nextjs, figma-source-of-truth and the disabled
forma-character-production, a temporary project link exposed the target only
for that skill's enabled tests. The permanent installation was unchanged.

Activation means a Skill call naming the target within the first three tool
calls. Runs stop when this is determined or the model finishes. A negative
pass does not establish that the best alternative was selected. Behavior tests
compare the final answer against every supplied substring, respecting
`expect_exact` case. Controls used `--disable-slash-commands` and listed zero
skills. Matching text alone does not establish correctness or causation.

This is a Claude measurement with a restricted tool set. The earlier gap
observations used different conditions. Two matches alone cannot establish
a permanent fix. The original run left the historical markers in place. Codex and OMP
discovery were checked separately in the [static review](skill-audit-2026-12-29.md).
