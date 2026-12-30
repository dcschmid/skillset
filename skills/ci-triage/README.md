# ci-triage

Read actual job logs and CI configuration, distinguish code regressions from infrastructure, dependency, and permission problems, and reproduce the relevant failure locally when possible.

Profile: Private and Working. Preparation: Provide the PR, branch, job link, or logs. State whether you want a local fix.

Expected result: An evidence-backed cause, a local fix when requested, and results from relevant checks.

Requirements and limits: Remote access requires an authenticated forge tool. A local fix request does not automatically authorize pushing, rerunning jobs, or changing secrets and protection rules.

## ci-triage: Installation and examples

Install from the repository root:

```bash
tools/install-skills.sh ci-triage
```

Try these prompts in your target project:

**Claude Code:**

```text
Use the ci-triage skill. Analyze the failing GitHub Actions job linked in this PR. Find the first relevant cause, fix it locally, and run the appropriate check.
```

**Codex:**

```text
Use the ci-triage skill. The build fails only in CI. Compare the workflow, lockfile, and local runtime. Separate an environment issue from a code regression.
```

**oh-my-pi:**

```text
Use the ci-triage skill. Analyze these GitLab CI logs without remote access. Explain the cause supported by the logs and identify what remains unverified.
```

## What to verify

Compare the first failing step with the same job on the base branch before assigning the failure to the change. See [failure classification](references/classification.md).

## ci-triage: Self-test

From the repository root, `tools/verify.sh ci-triage` runs the skill’s local tests.
The following command runs the individual test from the same directory.

```bash
python3 skills/ci-triage/tests/test_skill.py
```

## Files and further reading

Start with [SKILL.md](SKILL.md) for the binding agent workflow. This README
contains the usage guide, host examples, and direct tool instructions.

- [references/classification.md](references/classification.md): Cause signals, base-branch checks, GitLab notes.
- [scripts/ci_failures.py](scripts/ci_failures.py): Read-only listing of failing GitHub Actions checks with log context.
- [tests/](tests/): Self-test, fixtures, and `evals.json` behavior cases.

## List the failing checks directly

Needs an authenticated `gh`. Read-only: it never reruns jobs or changes settings.

Start at the skillset repository root. Set the tool path before switching to
the target checkout. Replace the example paths and identifiers before running.
Without explicit identifiers, `gh` uses the target checkout and its current branch.

```bash
tool="$PWD/skills/ci-triage/scripts/ci_failures.py"
(
  cd /path/to/target-project || exit 1
  python3 "$tool"                      # PR of this branch
  python3 "$tool" --repo OWNER/NAME --pr 123
  python3 "$tool" --repo OWNER/NAME --run 45714459990
)
```

For each failing job it shows the `##[error]` annotations, failure markers
(`--- FAIL`, tracebacks, `npm ERR!` and similar) with their line numbers, the
lines leading up to the first error, and the latest runs of the same workflow
on the base branch. The cause is usually above the final `##[error]` line, not
in the cleanup that follows it. Exit 2 means nothing could be fetched; work
from supplied logs and treat remote state as unverified. GitLab is described
in the classification reference and is not verified against a live pipeline.

The skill ends in exactly one cause word: `REGRESSION`, `PRE-EXISTING`,
`DEPENDENCY`, `INFRASTRUCTURE`, `CONFIG`, `PERMISSION`, `FLAKE` or `UNKNOWN`.

## Work without remote access

Supply the relevant log excerpt and workflow in the request. The agent can use
them to investigate the cause and run local checks. Remote job status and results
remain unverified without access. This skill supplies no forge client or credentials.

## Behavior evals

`tests/evals.json` holds four cases (dependency conflict, empty secret on a
fork, network timeout, failure that already exists on the base branch). They run
through an installed agent CLI and cost model calls:

```bash
python3 skills/skill-orchestrator/scripts/skill-orchestrator eval --skill ci-triage
```
