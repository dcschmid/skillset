# Routing engine

Task text → auditable plan. Deterministic scoring; a model may refine a
plan but plans must stand without one. `route`/`plan` never mutate —
they answer "which skills, why, in what order" and stop.

## Signals (in scoring order)

1. **Explicit selection** (`--skill X`) — score 100, always in.
   Specific German or English phrases in SPECIALIST_TERMS add 35 points for
   debugging, gameplay QA, game feel, balancing, frame analysis, visual regression,
   art direction, package maintenance, NPC decisions, level design, game interfaces, audio settings,
   game releases, architecture or platform compatibility. Match at most once per specialist.
2. **Tech named in task** (astro, react, godot, defold, blender…) — +30.
3. **Domain tokens** (accessibility, security, testing, seo, i18n,
   design, writing, 3d-assets, game, web) — +15 per mapped skill.
4. **Skill id literally in task** — +25.
5. **Graph dependencies** of selected skills — pulled in as `dependency`.

Threshold: ≥10 to be considered; primary ≥25; support ≥10; cap 8
(precision over coverage — selection is never "everything enabled").

## Exclusion rules (verified against repo conventions)

- A specific gameplay task can proceed without guessing an engine. An explicitly
  named engine remains available alongside the specialist.
- Engine exclusivity: godot ↔ defold-development — naming one suppresses
  the other. Explicit comparisons keep both engines.
- Defold pixel art and walk cycles rank BrimFrame as a primary skill.
  Godot pixel art stays with Godot unless BrimFrame is explicitly requested.
- Framework respect: react/next project never triggers astro migration;
  naming one web framework suppresses the rival unless both are named.
- Web-domain skills (seo-performance) do not hijack game tasks:
  "Optimiere ein Godot-Spiel" routes to godot only.
- Web/UI design skills (design-authenticity) do not hijack 3D asset work:
  "looks like a mannequin" in a model task is rejected with a reason unless
  the task also names a web context.
- Driver + vehicle production (forma-character-production) leads whenever its
  tokens match, even if Blender is named: it owns the gates and the design
  lock; lowpoly-reference-to-blender joins as support for Blender modelling.
- Runtime cost and export truth (triangle / material counts, draw calls,
  glTF validity, VRAM, shaders) score game-asset-pipeline-shaders above the
  modelling skill.
- A skill's declared scope wins: `accessibility` owns a11y across all
  frameworks; framework skills own framework specifics.

## Plan output

`selected` (skill, score, role, reason), `considered_rejected`
(skill + why — near misses are part of the audit trail),
`execution_order` (declared dependencies first, then applicable handoffs,
then layer and selection priority),
`quality_gates` (only gates relevant to the selection),
`expected_results`.

## Combining specialists

Use only the requested disciplines. A sequence does not activate extra skills.
Engine-specific skills own APIs and version checks. For Rust and other runtimes
use the project's actual crates, build commands and test harness. A generic
game request supplies no evidence for choosing either Godot or Defold.

| Combined task | Evidence to pass on |
|---|---|
| Level layout and NPC behavior | Identify reachable routes before testing path decisions. |
| Frame pacing and game feel | Establish a stable timing baseline before tuning response. |
| UI, audio or balancing and gameplay tests | Give the replay runner observable state and expected outcomes. |
| Platform checks and game release | Feed native results for the same build into candidate review. |
| Web UI and visual regression | Render the project implementation before comparing captures. |

## Integration mechanism (documented limit)

A skill cannot force other agents to load it. Invocation is through real,
supported surfaces: SKILL.md `description` triggers (Claude Code/Codex
discovery), explicit "Use <skill> to …" phrasing, and per-project
AGENTS.md/CLAUDE.md pointers. The orchestrator writes plans — the host
agent executes them with its own skills.