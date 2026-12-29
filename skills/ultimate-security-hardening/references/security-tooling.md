# Security tooling orchestration (probe CLI before running)

Order: run `scripts/check-tools.sh` first — it reports what actually runs
here. Tools upgrade coverage; fallback scanners never depend on them. A
tool error surfaces as a coverage gap, never as PASS (SKILL.md rule 4).
All tools local-first; sources/secrets/results stay on the machine; cloud or
licensed features are opt-in, never silent.

## Tool availability

Run `bash scripts/check-tools.sh .` before selecting tools. Check the actual
command and scope separately. An installed executable alone gives no coverage.

## SAST lane

Follow repository rules, exclusions and CI settings. For a project with a
local `.semgrep.yml`, run from the project root:

```bash
semgrep scan --config .semgrep.yml --metrics=off --json .
```

If no rules are set, ask which rules to use and mark the scan NOT RUN.
[Registry configurations](https://semgrep.dev/docs/metrics) require network
access. Do not silently substitute a registry pack for local rules.
Treat findings as candidates for validation. A failed scan leaves a coverage gap.

## SCA / dependency lane

Ecosystem dispatcher (fallback scanner `deps` does this without tools):
npm `npm audit --json`/`pnpm audit --json`; python `pip-audit -r lock
--format json`; rust `cargo audit`; go `govulncheck ./...`. Enrich: KEV +
EPSS for CVEs (cite snapshot date), direct-vs-transitive, fix availability,
reachable-in-deploy judgment → `dependency-security.md`.

## Secret lane

`gitleaks dir --redact .` checks current files. For Git history use
`gitleaks git --redact .`. Keep reports private and never paste secret values.
The fallback scanner checks patterns in current files only.

## DAST lane (only authorized, ideally isolated targets)

`zap-baseline.py -t <url> -r report.md -I` = passive baseline; automation
framework for suites. Passive crawling still issues requests: exclude
writes/destructive endpoints, never target foreign/unknown systems, prod
gets extra care, no exploiting to read user data. No ZAP here ⇒ fallback:
header/cookie inspection via curl + module §E checks; record coverage gap.

## Config/IaC lane

`trivy config <dir>`, `checkov -d <dir> --output json` (IaC present only);
fallback: IaC manual checklist (infrastructure-hardening.md).

## Test runners (regression lane)

Reuse project's: vitest/jest/pytest/playwright — security tests join the
existing suite, never a parallel private framework.

## Install appendix (only with apt/pipx; never silent)

gitleaks: GitHub releases binary → `~/.local/bin`; osv-scanner: GitHub
release binary or `go install github.com/google/osv-scanner/v2/cmd/osv-scanner@latest`;
trivy: release binary; zap-baseline: `pipx install zaproxy` or OWASP docker
image; pip-audit `pipx install pip-audit`; govulncheck `go install
golang.org/x/vuln/cmd/govulncheck@latest`; checkov `pipx install checkov`.
Recommend → wait for approval → install → re-probe with `--version`.
Versions recorded in report header.

## Non-negotiables

1. Verify `--help` syntax before invoking anything unverified.
2. No tool output forwarded to external/cloud endpoints.
3. One lane's failure = gap report, not a full-scan claim.
4. Duplicate detectors: skip (no value), note once.
