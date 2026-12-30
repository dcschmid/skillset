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

## What to verify

Record the ruleset and scan scope. Distinguish findings introduced by the change from those already present on the comparison branch. See [finding triage](references/triage.md).

## semgrep-security: Self-test

From the repository root, `tools/verify.sh semgrep-security` runs the skill’s local tests.
The following command runs the individual test from the same directory.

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

Start at the skillset repository root. Set the tool path before switching to
the target checkout. Replace the example paths and identifiers before running.

```bash
tool="$PWD/skills/semgrep-security/scripts/run_semgrep.py"
(
  cd /path/to/target-project || exit 1
  python3 "$tool" --config .semgrep.yml src/
  python3 "$tool" --baseline-commit origin/main
  python3 "$tool" --json-out /tmp/semgrep.json
)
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
