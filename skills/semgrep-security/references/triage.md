# Finding triage

A Semgrep finding is a pattern match. Whether it is a vulnerability depends on
whether attacker-influenced data can reach the matched code.

## Per finding

1. Open the matched file and line. Read the surrounding function.
2. Trace the **source** (where the value comes from: request, file, env, CLI
   argument, database) to the **sink** (the matched call). Note each file:line
   hop.
3. Look for what breaks the path: validation, an allow-list, a parameterized
   API, an escaping step, or a value that is a constant.
4. Assign one verdict:

| Verdict | Use when | Action |
| --- | --- | --- |
| `CONFIRMED` | Attacker-influenced data reaches the sink and nothing stops it. | Fix in scope; otherwise report. |
| `FALSE-POSITIVE` | The path is broken or the value is constant; you can point to the line that proves it. | Suppress inline with reason, or leave and document. |
| `NOT-APPLICABLE` | Real pattern, but outside the threat model (test fixture, generated code, local-only tool). | Document why; suggest a path exclusion only as a question. |
| `UNCERTAIN` | The source or a sanitizer lives somewhere you cannot read or run. | Say what evidence is missing. Do not guess either way. |

A verdict without a file:line reason is not a verdict.

## Fixing

- Fix the cause (parameterize the query, use the safe API, validate against an
  allow-list), not the pattern. Renaming a variable to dodge a rule is not a fix.
- Keep the diff to the finding. Do not refactor around it.
- Add a regression test when the project has a test setup. Say so if it has none.
- Never mark a finding `FALSE-POSITIVE` to make the rescan clean.

## Rescan

Run the identical command. Expected: the fixed findings are gone and no new
ones appeared. If the count did not change, the fix did not address the rule's
actual pattern: re-read the rule before trying again.

## Writing a result line

```
CONFIRMED  src/upload.py:42  rule python.lang.security.audit.dangerous-system-call
  source request.args["name"] (upload.py:31) → os.system (upload.py:42), no validation
  fix: subprocess.run([...], shell=False) with allow-listed name; test added
```
