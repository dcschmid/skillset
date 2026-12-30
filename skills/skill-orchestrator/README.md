# skill-orchestrator

Inventory actual skills, validate their structure, and investigate overlap. Produce a reasoned skill selection and sequence for a concrete task.

Profile: Private and Working. Preparation: Provide the collection or skill and the requested check. For routing, describe the task and its requirements.

Expected result: A reproducible report, routing plan, or repair proposal with explicit verification limits.

Requirements and limits: Read-only by default. Repairs remain proposals until approved. Agent evaluations that were not run remain UNAVAILABLE; test files do not count as executed tests.

## skill-orchestrator: Installation and examples

Install from the repository root:

```bash
tools/install-skills.sh skill-orchestrator
```

Try these prompts in your target project:

**Claude Code:**

```text
Use the skill-orchestrator skill. Audit this skill collection using the portable profile. Report structural errors, overlaps, and areas you could not evaluate.
```

**Codex:**

```text
Use the skill-orchestrator skill. Which skills fit an accessible Astro website with localization? Explain selection and order without activating the entire collection.
```

**oh-my-pi:**

```text
Use the skill-orchestrator skill. Check human-writing and documentation-technical-writing for conflicting responsibilities. Propose focused corrections without editing files.
```

## What to verify

Check selection and execution order separately. Explicit dependencies take precedence over suggested handoffs. A generic gameplay task does not select an engine by itself. See [routing and handoffs](references/routing.md).

## skill-orchestrator: Self-test

From the repository root, `tools/verify.sh skill-orchestrator` runs the skill’s local tests.
The following command runs the individual test from the same directory.

```bash
python3 skills/skill-orchestrator/tests/test_orchestrator.py
```

## Files and further reading

Start with [SKILL.md](SKILL.md) for the binding agent workflow. This README
contains the usage guide, host examples, and direct tool instructions.

- [references/](references/): Detailed guidance and rules.
- [tests/](tests/): Self-tests and fixtures.

These files are present in the skill directory. Check the relevant workflow
or command help before running a tool directly. Helper modules are not
standalone CLI entry points.

- [skill-orchestrator](scripts/skill-orchestrator)

## Run tools directly

Run these examples from this skill directory, for example after
`cd skills/skill-orchestrator` from the repository root. Replace `/path/...` with
existing paths. Set up required programs before running the commands.

```bash
python3 scripts/skill-orchestrator --help
python3 scripts/skill-orchestrator scan
```

## Inventory versus evaluation

`test --all` validates the format of supplied trigger and behavior cases. Use `eval` for live model responses.

From the repository root, try the routing and maintenance checks directly.

```bash
skills/skill-orchestrator/scripts/skill-orchestrator route "Rust game frame pacing, game feel and gameplay playtest"
skills/skill-orchestrator/scripts/skill-orchestrator test --all
python3 tools/check_freshness.py --online
```

The route should put profiling before game feel and the playtest last.
The freshness checker belongs to the repository and is independent of model evaluations.

The launcher works without package installation and reads the actual collection
files. Check subcommand help before use. A scan inventories files; executing
tests and evaluating agent behavior are separate steps.

## Behavior evals

`eval` runs a skill's cases through an installed agent CLI (`claude -p` or
`codex exec`) in an empty temporary directory.

```bash
python3 scripts/skill-orchestrator eval --skill semgrep-security
python3 scripts/skill-orchestrator eval --all
python3 scripts/skill-orchestrator eval --all --baseline      # control: skills disabled
python3 scripts/skill-orchestrator eval --skill ci-triage --triggers --runs 2
python3 scripts/skill-orchestrator eval --skill X --prompt "..." --expect WORD
```

A skill ships cases in `skills/<name>/tests/evals.json`: a list of
`{"name", "prompt", "expect": ["..."]}`. `expect` matches case-insensitively;
`expect_exact` is case-sensitive, for vocabulary that is also ordinary English. A
case passes only when every expected string appears in the agent's answer (for
`claude`, the `result` field, not run metadata). A run without expectations is
`SKIPPED`, because nothing was asserted. Results are model output and can vary
between runs; they are not counted in the static audit score. Prompts must be
self-contained, since the agent starts in an empty directory. In a run restricted to the Skill tool, reference files cannot be opened. Keep expectations for that setup in `SKILL.md` and record the tool permissions used.

**Baseline control (`--baseline`, Claude CLI only).** Every case is repeated with all
skills disabled (`--disable-slash-commands`). The extra `:control` row says
`DISCRIMINATING` (passes with the skill, fails without) or `NON-DISCRIMINATING`
(passes either way, so it does not show that the skill matters). In this
collection's first round 5 of 13 cases were non-discriminating: ordinary English
words as expectations, or the answer given away in the prompt.

**Trigger evals (`--triggers`).** `tests/triggers.json` is a list of
`{"query", "should_trigger"}`. By default each query runs once. The evaluator counts a Skill call naming the
target within the first three tool calls. Each case runs in a temporary
directory with any supplied project and case fixtures. With `--runs N`,
activation requires at least half the conclusive runs. Prefer an odd number
and review mixed results before promoting a historical gap. A passing
negative means the target stayed inactive within that window. It does not
identify the best alternative. A `known_gap` that starts passing is reported
as a failure so the maintainer can remove the marker and keep the query.

## Listing budget

`audit --all` ends with a `listing:` line: how many description characters the
collection adds to every session (chars/4 as a token estimate). Claude Code caps
each entry (`description` plus `when_to_use`) at 1,536 characters and holds the
listing to 1% of the context window, dropping the least-used descriptions on
overflow. `/doctor` shows the real number for a session.
