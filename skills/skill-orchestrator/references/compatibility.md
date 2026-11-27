# Compatibility profiles and hosts

## Profiles

| Profile | Standard | Host extensions | Repo conventions |
|---|---|---|---|
| `portable` | enforced | reported `info`, never errors | enforced |
| `claude` | enforced | Claude Code fields native | enforced |
| `codex` | enforced | Codex metadata native | enforced |

Rule: a field valid for one host is NEVER a general skill error. Unknown
fields → tier `unknown`, severity `warn` — portability note, not failure.

## Field disposition table

| Field | standard | claude | codex |
|---|---|---|---|
| name, description | required | required | required |
| license, compatibility, metadata | optional | optional | optional |
| allowed-tools | optional (experimental) | native | native |
| anything else | unknown-tier warn | warn unless registered | warn unless registered |

## This repository's verified state (measured 2026-11-27)

- 29 skills. All have `name` and `description`; 4 add `license`, 3 `metadata`, 1
  `compatibility` (standard-optional); 1 adds `argument-hint` (Claude Code only,
  reported as a warning under `portable`).
- No description exceeds the standard's 1024 characters (longest: 1020).
- Re-measure with `audit --all`; do not trust these counts after skills change.

## Hosts

- Standard (agentskills.io/specification): `name` ≤64, lowercase letters, digits and single
  hyphens, no edge hyphen, equal to the directory; `description` ≤1024; `compatibility`
  ≤500; `metadata` string map; `allowed-tools` space-separated, experimental.
- Claude Code: reads SKILL.md frontmatter; skills symlinked under `~/.claude/skills`
  (this repo's installer). Each listing entry is cut at 1,536 characters; the listing is
  held to 1% of the context window.
- Codex (learn.chatgpt.com/docs/build-skills): scans `.agents/skills` from the working
  directory up to the repository root, `$HOME/.agents/skills` and `/etc/codex/skills`,
  follows symlinked skill folders. The initial list (names, descriptions, paths) uses at
  most 2% of the context window, or 8,000 characters when unknown; descriptions are
  shortened first and skills may be omitted with a warning
  (`skills.max_context_tokens`, up to 10,000). Explicit invocation: `/skills` or `$name`.
  `agents/openai.yaml` is optional (appearance and dependencies); two skills here ship one.
- Open-standard hosts (agentskills.io clients): portable profile is the contract.

## skills-ref (official validator)

Optional extra lane. If `skills-ref` is on PATH, run it as a second
opinion; core checks are local by design so no external tool is required
for any command to complete.