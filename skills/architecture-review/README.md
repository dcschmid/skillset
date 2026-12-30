# Architecture Review

Reviews module boundaries, dependency cycles and architectural tradeoffs. Use for Architekturreview, Modulgrenzen, Abhängigkeitszyklen or architecture decisions.

Scope — Private and Working. Excludes line-by-line patch review, formatting or package version updates.

## Invocation
In Claude Code use `/architecture-review` followed by the request. In Codex use
`$architecture-review`. In oh-my-pi ask `Use the architecture-review skill`.

- Führe ein Architekturreview der Modulgrenzen durch und prüfe Abhängigkeitszyklen und Datenhoheit.
- Review module boundaries and dependency cycles before splitting the persistence layer.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py input.json`. Use `{"imports":{"ui":["core"],"core":[]},"forbidden":[["core","ui"]]}` per edge class. Include leaf nodes. The helper lists cycles and direct forbidden edges in the supplied graph. Inspect transitive coupling separately.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

The output lists strongly connected components. Group membership alone implies no particular traversal order. Review each edge against actual source locations and separate build-time dependencies from runtime calls.

## Verify
From the repository root run `tools/verify.sh architecture-review`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill architecture-review --triggers`
and `eval --skill architecture-review --baseline` with the same executable.
