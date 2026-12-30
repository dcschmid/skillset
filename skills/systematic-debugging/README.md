# Systematic Debugging

Diagnoses reproducible or intermittent bugs, isolates root causes and verifies fixes. Use for Fehlersuche, Ursachenanalyse or a regression that needs a minimal reproducer.

Scope — Private and Working. Excludes CI queue administration, generic reviews or adding tests without a reported fault.

## Invocation
In Claude Code use `/systematic-debugging` followed by the request. In Codex use
`$systematic-debugging`. In oh-my-pi ask `Use the systematic-debugging skill`.

- Der Import bricht sporadisch ab. Kannst du die Ursache mit einem minimalen Repro eingrenzen und einen Gegenversuch planen?
- Isolate the root cause of intermittent duplicate saves with a minimal reproducer and a controlled regression test.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py runs.json` with a list of paired trial objects, e.g. `[{"case":"save","before":"fail","after":"pass"}]`. Use unique case IDs including seed and repetition. Outcomes are pass or fail.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

## Interpreting the evidence
Use [Git bisect](https://git-scm.com/docs/git-bisect) when a known-good revision exists. A bisect run script returns 0 for good, 125 for untestable and 1 for the reproduced failure. Check the build step separately so a compiler error cannot masquerade as the bug.

## Verify
From the repository root run `tools/verify.sh systematic-debugging`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill systematic-debugging --triggers`
and `eval --skill systematic-debugging --baseline` with the same executable.
