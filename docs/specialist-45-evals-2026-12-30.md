# Specialist evaluation with 45 skills · 2026-12-30

Private profile, isolated directories. The six additions appear first.
Cases are in each skill's tests/triggers.json and tests/evals.json.

| Skill | Claude selection | Claude behavior | Codex behavior |
|---|---|---|---|
| game-ai-behavior | 3/3 | PASS with control | PASS |
| game-level-design | 3/3 | PASS with control | PASS |
| game-ui-ux | 3/3 | PASS with control | PASS |
| game-release-engineering | 3/3 | PASS with control | PASS |
| architecture-review | 3/3 | PASS with control | PASS |
| cross-platform-compatibility | 3/3 | PASS with control | PASS |
| systematic-debugging | 3/3 | Previous round | PASS |
| game-feel-polish | 3/3 | Previous round | PASS |
| game-qa-playtesting | 3/3 | Previous round | PASS |
| game-design-balancing | 3/3 | Previous round | PASS |
| game-performance-profiling | 3/3 | Previous round | PASS |
| visual-regression-qa | 3/3 | Previous round | PASS |
| art-direction-consistency | 3/3 | Previous round | PASS |
| dependency-maintenance | 3/3 | Previous round | PASS |

## Interpretation

- Claude Code had only the Skill tool available, strict MCP configuration and
  no persistent sessions. The evaluator inspected early tool selection for
  two positive prompts (German and English) and one adjacent negative per skill.
  The previous eight skills repeated their original selection cases.
- Each new Claude behavior case required the domain reason code and overall
  verdict for missing evidence. The skills-disabled control missed at least
  one marker in each case. The [previous behavior results](specialist-evals-2026-12-30.md)
  for the other eight skills were recorded before this expansion.
- Codex ran each named behavior prompt once in ephemeral read-only mode.
  The check matched both required markers. It had no disabled control and
  makes no claim about spontaneous activation. Default client models were used.
- The private oh-my-pi client reported no API key for yolo-auto. No OMP
  behavior result is available. No other client substituted for it.
- A separate deterministic comparison used the router at d680281 and the
  updated router on the same expanded catalog. Of 255 earlier prompts,
  none lost a previously selected positive target. This checks regressions
  in routing logic only. It does not imply perfect routing or model recall.
- The game UI guidance subsequently clarified the distinction between focus
  and command dispatch on locked rows. The description and expected verdict
  stayed unchanged. A CLI regression test covers both outcomes.

## Evidence limits

The local smoke checks used the Iron Chorus centerline and three shortcuts,
a historical pit queue trace with a test transition policy, the menu focus
fixture and a deliberately incomplete local candidate matrix. The release
helper correctly reported missing rollback evidence. The architecture check
used a subset of direct Rust imports and the portability check used tracked
Thunderwake filenames. These inputs establish helper behavior only.
No game build, distribution, native Windows launch or controller playtest
was performed. Existing projects were read without modification.
