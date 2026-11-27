# Classifying a CI failure

Signals, not rules. Quote the log line that decides the cause; if no line
does, the cause is `UNKNOWN`.

## Signals per cause

| Cause | Typical evidence |
| --- | --- |
| `REGRESSION` | A failing test, type error or lint rule names code the change touches; the base branch is green; the failure reproduces locally. |
| `PRE-EXISTING` | The same job on the base branch (or an older commit) failed with the same message. |
| `DEPENDENCY` | `ERESOLVE`, unsatisfied peer dependency, lockfile out of date, `No matching distribution`, a version that no longer exists, a checksum mismatch. |
| `INFRASTRUCTURE` | `ETIMEDOUT`, `EAI_AGAIN`, `ECONNRESET`, HTTP 5xx from a registry or the forge, "runner lost communication", out-of-disk, no code involved. |
| `CONFIG` | YAML/schema error, unknown action input, wrong working directory or path filter, a step referencing a missing file or job output. |
| `PERMISSION` | "Resource not accessible by integration", an empty secret on a fork or `pull_request` from a fork, a token without the needed scope, an environment approval that never happened. |
| `FLAKE` | A passing and a failing run exist for the **same commit**, or the test is known intermittent in the repo. A single red run is not a flake. |
| `UNKNOWN` | Logs expired, truncated or absent; the failing line gives no cause. Name what would decide it. |

## Checks that separate the causes

- **Base branch:** `ci_failures.py` prints the latest runs of the same workflow
  there. Same failure on base ⇒ `PRE-EXISTING`.
- **Same commit, other runs:** if a rerun passed, that supports `FLAKE`; a
  rerun is a remote action and needs authorization.
- **Failure markers vs. final error:** the `##[error]` line only says the step
  exited non-zero. The reason is usually earlier (a `--- FAIL`, a traceback, an
  `npm ERR!`).
- **Several red jobs:** one shared line (same dependency, same missing secret)
  usually means one cause, not N.
- **Fork or `pull_request_target`:** secrets and write tokens are withheld on
  purpose; that is `PERMISSION`, and not something to "fix" by exposing a
  secret.

## GitHub without the script

```bash
gh pr checks <n> --json name,bucket,link,workflow   # verified with gh 2.103
gh run view <run-id> --json jobs,conclusion,headSha # verified
gh run view <run-id> --log-failed                   # verified: TAB-separated job, step, line
gh run list --branch <base> --workflow "<name>" --limit 3 --json conclusion,headSha,url
```

`--log-failed` can answer "log not found" for old runs; state that as a limit.

## GitLab (UNVERIFIED here: not run against a live pipeline)

`glab` is installed on this machine, but no GitLab pipeline was queried while
writing this skill. Its `ci` subcommands include `view`, `status`, `get`,
`trace [<job-id>|<job-name>]` and `retry`. Check the flags with
`glab ci <command> --help` before use; `trace` streams a job log, so for a
finished job prefer the log you can download or the one the user supplied.
`retry` and `run` are remote actions that need authorization.

## Supplied logs only

Work from the excerpt, name the job and step it came from, and mark everything
about the remote run (status, other jobs, base branch) as UNVERIFIED.
