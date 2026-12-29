# Adding a new skill

1. **Create the directory**
   `skills/<kebab-name>/` with `SKILL.md`, plus `references/`, `scripts/`,
   `assets/`, `tests/` as needed. No empty placeholder files — a missing
   directory beats a stub.

2. **Frontmatter**
   ```yaml
   ---
   name: <kebab-name>            # identical to the directory name
   description: >
       What it does and when to use it. Put the key use case first.
   ---
   ```
   - It must parse as YAML. An unquoted `: ` inside the description (for example
     `... requested changes: fetch the threads`) is a syntax error and the skill
     does not load. Use a `>` block scalar as above.
   - **The description is the trigger.** Claude Code lists every skill's name and
     description in context on every turn. Each entry (`description` plus
     `when_to_use`) is cut at 1,536 characters, and the whole listing is held to a
     budget of 1% of the context window; on overflow the descriptions of the
     least-used skills are dropped, which removes the keywords used for matching.
     So: key use case first, trigger phrases ("Use when ..."), near-miss exclusions,
     and no padding. `skill-orchestrator audit --all` prints the collection's
     listing size; `/doctor` shows the real number for a session.
   - Write it in **third person** ("Runs Semgrep ...", "Processes ..."), not "Run ..."
     or "You can ...": it is injected into the system prompt (Anthropic's skill
     authoring best practices). "Use when ..." sentences are fine.
   - Keep versions and dates out of the description: they go stale and cost listing
     budget on every turn. Baselines belong in the body or `references/`.
   - No `<` or `>` in the description: Claude Code shows them as `&lt;` / `&gt;`.
     Write `→`, "at least 90" or square brackets.
   - Portable fields are `name`, `description`, `license`, `compatibility`,
     `metadata`, `allowed-tools`. Claude Code accepts more (`argument-hint`,
     `disable-model-invocation`, `user-invocable`, `model`, `context`, `agent`,
     `hooks`, `paths`, `when_to_use`, ...), but claude.ai uploads and the Skills API
     reject unexpected keys with a hard error. Skills here are installed by symlink,
     so extensions are fine; know that they cost portability. The orchestrator scores
     them as a warning under the default `portable` profile and as host-tier info
     under `--profile claude`.

3. **SKILL.md = the workflow spine.** Trigger conditions, the ordered steps
   an agent must follow, binding quality rules, parameters with defaults,
   environment truths for the host. Keep it under 500 lines (this repo's own
   rule of thumb is ~150); anything longer belongs in `references/`, linked from
   the step that needs it. Include a short "When to use / Do not use" section so
   routing has a negative example. Explain *why* a rule exists instead of
   shouting it; the model follows reasons better than capitals.
   - Every file in `references/` must be linked from SKILL.md. An unlinked
     reference is never loaded, so it is dead weight. References over 100 lines
     start with a `## Contents` list (official guidance), so a partial read still
     shows the full scope. Link references one level deep from SKILL.md; do not
     chain reference → reference.
   - If a result vocabulary matters (verdict words, status words), define it in
     SKILL.md itself, not only in a reference.

4. **scripts/ must execute on this machine** against the real installed
   versions (probe first; record versions in AGENTS.md). Split host vs
   embedded interpreters explicitly (e.g. Blender Python vs system Python).
   Test a script against real data once (a public repo, a real log) before
   trusting fixtures: real formats differ from what you expect.

5. **tests/** at minimum one reproducible end-to-end run covering the skill's
   core promise, runnable headless, printing a parseable verdict.
   - A test runner that exits 0 without executing a single test is a failure,
     not a pass. `tools/verify.sh` reports it as one.
   - A check for a missing tool is SKIP with the reason, never PASS.
   - Anything not run against a live system (another CI provider, a forge you
     cannot reach) is labelled UNVERIFIED in the docs.

6. **Behavior evals (optional, for skills with checkable output)**
   - `tests/evals.json`: `[{"name", "prompt", "expect": [...]}]`. `expect` is
     case-insensitive; use `expect_exact` (case-sensitive) when the vocabulary is
     also ordinary English (`DEPENDENCY`, `KEEP`).
   - A case counts only if it **discriminates**: run `skill-orchestrator eval
     --skill <name> --baseline`. It repeats every case with all skills disabled; a
     case that passes either way proves nothing about the skill. In this repo's first
     round, 5 of 13 cases failed that test: natural words as expectations, or an
     answer given away in the prompt.
   - Evals run `claude -p` in an empty directory without permission to read files,
     so a case can only assert what `SKILL.md` itself says; the prompt must be
     self-contained.
   - `tests/triggers.json`: `[{"query", "should_trigger"}]`, at least one of each.
     Optional per case: `files` (relative path → text) written into the temp directory, because a
     request that names a file the agent cannot find sends it searching instead of routing; and
     `known_gap` (a reason) for a measured limitation, reported as SKIPPED and turned into a
     failure the day the case starts passing. A leading `/skill-name` cannot be tested this way:
     headless runs expand a slash command into the prompt instead of calling the Skill tool.
     Write realistic, detailed requests (file names, backstory, casual phrasing) and
     make the negatives near-misses from neighbouring skills, not obviously
     unrelated. `skill-orchestrator eval --skill <name> --triggers` checks whether
     the installed description makes the agent load the skill. Simple one-step
     requests may never trigger a skill, so keep the queries substantive.
   - Eval results come from a model and vary between runs. They never raise the
     static audit score.

7. **Install + verify**

   ```bash
   tools/install-skills.sh
   tools/verify.sh <name>                         # that skill's tests
   skills/skill-orchestrator/scripts/skill-orchestrator audit --skill <name>
   ```

8. **Project specifics** go in `skills/<name>/profiles/<project>.md`, never in the skill
   body and never outside the skill directory: only `skills/<name>` is installed, so a
   repository-level file is unreachable. Personal or employer-internal overlays stay in
   the project itself (for example a git-ignored project skill), not in this repository.

## Making small tasks load a skill (optional, Claude Code)

A description routes broad requests, but for a concrete single-turn task ("fix the N+1 in /orders",
"is this file over-engineered?") the agent often just does the work and never loads a skill. This is
worth measuring with realistic positive and negative queries. Put the task and its
scope first in the description. Repeat missed queries and retest related skills.
The [December retest](skill-live-2026-12-29.md) promoted 35 historical gaps to
ordinary regression tests after three matches each. Use `known_gap` for measured
limitations that persist and keep the original prompt when removing that marker.

`tools/claude-skill-check-hook.json` is an opt-in `UserPromptSubmit` hook that adds one sentence to
every prompt: decide whether an installed skill fits, load it first if so, load none if not. It is
not installed by `install-skills.sh`; merge it into the user or project `settings.json` yourself, or
measure it without installing anything:

```bash
skills/skill-orchestrator/scripts/skill-orchestrator eval --skill backend-api-engineering --triggers --runs 2 --settings tools/claude-skill-check-hook.json
```

Measured 2026-11-28 with 2 runs per case, same tool with and without the hook: all 40 near-miss
negatives still stayed at 0 loads; backend-api-engineering and lean-engineering gap cases moved from
0/2 to 2/2 for 4 of 5 (the fifth lean case 1/2); `known_gap` cases then report KNOWN GAP CLOSED.
Costs: about 60 tokens on every prompt, and the behaviour change applies to all your sessions.
Only two skills were re-measured with the hook through the orchestrator; ultimate-security-hardening
and ultimate-testing-qa moved less in an earlier, differently run test and are unconfirmed.
Not measured: an equivalent hint in AGENTS.md or CLAUDE.md.

## Checklist

- [ ] name == directory; frontmatter parses as YAML; description in third person,
      leads with the key use case, has trigger phrases, no versions/dates, no `<` `>`,
      well under 1,536 characters
- [ ] references over 100 lines have a `## Contents` list
- [ ] works with zero prior context beyond SKILL.md
- [ ] "When to use / Do not use" section; every reference linked from SKILL.md
- [ ] all gates produce PASS/FAIL/REVIEW_REQUIRED, not vibes
- [ ] non-destructive outputs; collisions get dated suffixes
- [ ] tests print a verdict and execute at least one test; unrun paths say UNVERIFIED
- [ ] evals (if any) discriminate against the `--baseline` control
- [ ] installer picks it up automatically (it globs `skills/*/SKILL.md`)

## Sources (verified 2026-11-27)

- Anthropic, [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices): third-person descriptions, SKILL.md under 500 lines, TOC over 100 lines, one-level references, no time-sensitive data, checklists for long workflows.
- Claude Code, [Skills](https://code.claude.com/docs/en/skills): 1,536-character listing cap, 1% listing budget, `&lt;`/`&gt;` display, portable vs Claude Code frontmatter fields.
- Agent Skills, [Evaluating skills](https://agentskills.io/skill-creation/evaluating-skills): run every case with and without the skill; review assertions that always pass.
