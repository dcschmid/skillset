# Art Direction Consistency

Audits art direction across game assets and worlds against approved reference art. Use for Stilbruch, Bildsprache, Stiltreue and cross-asset consistency.

Scope — Private. Excludes pixel-exact web UI comparisons, asset generation or technical export validation.

## Invocation
In Claude Code use `/art-direction-consistency` followed by the request. In Codex use
`$art-direction-consistency`. In oh-my-pi ask `Use the art-direction-consistency skill`.

- Prüfe die Stiltreue unserer Spielwelt und finde Stilbrüche zwischen Fahrzeugen, Gebäuden und Referenzbildern.
- Audit art direction consistency across game characters and props against approved concept art at gameplay scale.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py reference.png candidate.png` with Pillow installed. It summarizes alpha-weighted RGB channel means and visible bounds per PNG. Backgrounds and lighting affect these values. Inspect both images directly.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

## Interpreting the evidence
For a silhouette mismatch, compare the projected outer edges at equal scale before changing geometry. For a value mismatch, inspect neutral lighting and the final scene. Channel averages can remain similar even if a focal accent moves to the background.

## Verify
From the repository root run `tools/verify.sh art-direction-consistency`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill art-direction-consistency --triggers`
and `eval --skill art-direction-consistency --baseline` with the same executable.
