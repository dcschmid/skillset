# Visual Regression Qa

Compares UI screenshots against approved baselines across responsive breakpoints. Use for visual regression, Screenshot-Vergleich, Layoutabweichungen or pixel diffs.

Scope — Private and Working. Excludes creating a design identity, art direction or accessibility conformance alone.

## Invocation
In Claude Code use `/visual-regression-qa` followed by the request. In Codex use
`$visual-regression-qa`. In oh-my-pi ask `Use the visual-regression-qa skill`.

- Vergleiche die UI-Screenshots mit der freigegebenen Baseline und prüfe Layoutabweichungen an mobilen Breakpoints.
- Run visual regression QA on responsive screenshots and isolate a shifted checkout button against the approved baseline.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py approved.png candidate.png` with Pillow installed. Compare single-frame same-size PNGs pixel by pixel in decoded RGBA. The box uses exclusive right and bottom bounds. Inspect color profiles separately.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

## Interpreting the evidence
Use [Playwright visual comparisons](https://playwright.dev/docs/test-snapshots) for browser baselines. Capture the locator when testing a component and the full page for reflow. Confirm the baseline already exists before running a snapshot assertion and keep first-run candidates separate from approved images.

## Verify
From the repository root run `tools/verify.sh visual-regression-qa`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill visual-regression-qa --triggers`
and `eval --skill visual-regression-qa --baseline` with the same executable.
