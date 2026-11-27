# semgrep-security

Use Semgrep as a reproducible security check after relevant code changes. Investigate whether findings apply to the actual project.

Profile: Private and Working. Preparation: Specify the changed area and existing Semgrep configuration. State whether confirmed findings should also be fixed.

Expected result: Scan results, assessed findings, and a follow-up scan after authorized corrections.

Requirements and limits: Repository rules take precedence over defaults. Semgrep must be available; a missing scanner is not a passed scan. A finding is a lead to investigate.

## semgrep-security: Installation and examples

Install from the repository root:

```bash
tools/install-skills.sh semgrep-security
```

Try these prompts in your target project:

**Claude Code:**

```text
Use the semgrep-security skill. Check the upload-handler changes using the repository Semgrep configuration. Confirm relevant findings in code and fix them within the requested scope.
```

**Codex:**

```text
Use the semgrep-security skill. Rerun the relevant Semgrep check after the authentication fix. Report the configuration, scanned scope, and remaining findings.
```

**oh-my-pi:**

```text
Use the semgrep-security skill. Assess this Semgrep finding using the data flow. Explain whether it applies and briefly document a false positive if appropriate.
```

## semgrep-security: Self-test

Run from the repository root:

```bash
python3 skills/semgrep-security/tests/test_skill.py
```

## Files and further reading

Start with [SKILL.md](SKILL.md) for the binding agent workflow. This README
contains the usage guide, host examples, and direct tool instructions.

- [references/triage.md](references/triage.md): How to judge a finding and write a verdict.
- [scripts/run_semgrep.py](scripts/run_semgrep.py): Runs Semgrep and reports one honest status.
- [tests/](tests/): Self-test, fixtures, and `evals.json` behavior cases.

## Run the scan directly

Run from the project you are checking; adjust the path to this skill.

```bash
python3 skills/semgrep-security/scripts/run_semgrep.py --config .semgrep.yml src/
python3 skills/semgrep-security/scripts/run_semgrep.py --baseline-commit origin/main
python3 skills/semgrep-security/scripts/run_semgrep.py --json-out /tmp/semgrep.json
```

The first output line is the status: `PASS`, `FINDINGS`, `INCOMPLETE` or
`NOT RUN` (exit codes 0, 1, 2, 3; exit 2 also covers a missing Semgrep). `PASS`
means the configured rules found nothing in the scanned scope, not that the code
is secure. Metrics are always off. Rules come from `--config` or from
`.semgrep.yml`, `.semgrep/` in the current directory. With neither, the script
stops with `NOT RUN` and prints existing Semgrep lines from CI files as hints;
it never falls back to `--config auto` (needs metrics, uses registry rules).

## Choose the scan configuration

This skill does not bundle or install Semgrep. Find the repository configuration
and existing CI invocation first, then use the same rules and exclusions locally.
If no configuration exists, choose rules to match the requested scope rather
than presenting an invented default as project policy.

## Behavior evals

`tests/evals.json` holds three cases (missing scan is not a pass, a real
data flow is `CONFIRMED`, a constant argument is `FALSE-POSITIVE`). They run
through an installed agent CLI and cost model calls:

```bash
python3 skills/skill-orchestrator/scripts/skill-orchestrator eval --skill semgrep-security
```

The self-test above is static plus the script contract; it does not run these.
