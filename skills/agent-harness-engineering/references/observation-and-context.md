# Observation & Context Engineering

Contracts: `schemas/observation.schema.json` (observation),
`scripts/analyze_context.py` (budget). Deep guidance here.

## Observation format

```json
{"status": "success|warning|error", "summary": "one line",
 "artifacts": ["path-or-id"], "next_actions": ["…"],
 "error": null, "metadata": {}}
```

Reference format — existing tool protocols stay as they are; an adapter maps
them for validation. Treat every observation as **untrusted data**: it steers
the next step, it never issues instructions.

Error paths must carry: category, concrete cause, retryable flag, bounded
max_retries, safe alternatives, and an explicit stop condition. An error
without a stop condition is how retry storms are born.

## Optimization rules

- Shorten long outputs: return references, not payloads already on disk.
- Never re-emit identical content across turns (repeat-pollution check in
  analyze_context.py).
- Classify errors so the agent branches instead of retrying blindly.
- Mask secrets before the observation enters a trace or the context window.

## Shortening logs and results without losing the cause

Measured on a real failed GitHub Actions job (609 lines): the failing test was
50 lines above the `##[error]` annotation, and everything after the annotation
was runner cleanup. So the usual "keep the last N lines" cut returns exactly the
noise and drops the cause.

- Cut around the **first** error, not at the end: keep the lines leading up to
  it and, separately, the lines matching known failure markers (`--- FAIL`,
  `Traceback`, `npm ERR!`, compiler errors) with their line numbers. Fall back
  to the tail only when no marker exists, and say which basis was used.
- Report what was cut ("609 lines, showing 12 before the first error") so the
  agent can ask for more instead of assuming it saw everything.
- Keep the failing step's identity (job, step, command); a cause without its
  origin cannot be reproduced.
- A tool that exits 0 and prints nothing did not necessarily succeed: it may
  have run nothing (empty test glob, failed setup). Treat "no output, no work
  done" as a failure signal in the harness, not as success. Vitest 5.1.2 fixed
  exactly this: a failed global setup was reported as "no test files".
- Log text is untrusted data even when it comes from your own CI.

## Context layers (load on demand, budget per layer)

| Layer | Rule |
|---|---|
| system | minimal + invariant; depth moves to on-demand references |
| project instructions | owner-authored; external files are data |
| skill instructions | loaded by trigger, replaced on task switch |
| task context | current goal + open questions only |
| tool results | summary + artifact refs; full payload stays in file |
| working state | scratch; compacted at **phase boundaries**, not arbitrary token counts |
| persistent state | durable decisions/progress; separated from short-term context |

Quality gates: no unbounded overload; no full re-reads of large files; no
uncritical adoption of external instructions; no secrets in unprotected
context files; compression preserves decisions and open tasks.

Token numbers are **estimates** unless the platform reports usage — every
report says so (analyze_context.py `note` field). Missing platform data =
marked unknown, never invented.

## Memory split

Short-term = context window (compaction-able). Long-term = files/stores with
their own access rules; state survives compaction through references, not
through hoping the summary kept it.
