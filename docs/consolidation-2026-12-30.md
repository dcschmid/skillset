# Consolidation of 45 skills · 2026-12-30

The repository catalog includes private, working and shared skills. A local
opt-out can reduce the active set. General game tasks now use project evidence
for the runtime. A Rust or Lua project alone does not establish a specific
engine. The dedicated Forma workflow still covers drivers and vehicles.
Use the [routing guide](../skills/skill-orchestrator/references/routing.md)
for combined tasks and ordering.

## Selection checks

Each row counts one Claude Code selection measurement per trigger case.
The evaluator observed the first three tool calls in a fresh temporary
directory with the Skill tool, strict MCP configuration and no persistent
session. No prompt hook was added. This checks tool selection only.

| Skill | Matching cases |
|---|---:|
| game-ai-behavior | 4/4 |
| game-design-balancing | 4/4 |
| game-feel-polish | 4/4 |
| game-performance-profiling | 4/4 |
| defold-development | 8/8 |
| godot | 8/8 |
| game-asset-pipeline-shaders | 8/8 |
| forma-character-production | 9/9 with temporary project link |

The initial Forma run missed the five positive prompts because the target
was absent from the private profile. Following the earlier evaluation method,
the repeat exposed only that target via a temporary project link alongside
the normal profile. All five positives and four negatives matched on repeat.
The user-level opt-out remains intact.

The new cases cover enemy patrol, encounter difficulty without currency,
jump timing and profiling a Rust game. The balancing CLI also accepts
encounter data without currency. The timing sample for each outcome is
reported separately.

## Scope of verification

- The static catalog audit measured 15,276 description characters across
  45 entries, down from 16,718 with the same set of entries. This is a
  character count, not the measured context cost of a client session.
- The deterministic router tests cover explicit engine choices, unrelated
  terms, game and web boundaries, and ordered combinations. Comparing the
  router at d680281 with the revised router on the same expanded catalog
  found no previously matched positive target lost across the original 255
  prompts. This is separate from the Claude selection measurements.
- Offline checks cover declaration consistency. Online probes compare 16
  baselines and three published runtime or peer requirements. Project input
  checks verify file presence only.
- No native hardware certification, game release, or new oh-my-pi model run
  is implied. See the [earlier host checks](specialist-45-evals-2026-12-30.md).
