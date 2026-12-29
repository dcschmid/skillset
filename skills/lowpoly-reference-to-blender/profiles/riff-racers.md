# Profile: Riff Racers

Optional overlay for the Riff Racers project (loaded only when
`target_project=riff-racers`). The base skill stays project-independent.

## Project identity

- Game: Riff Racers — stylized low-poly racing, music theme
- Engine: **Defold** · Modeling: Blender (5.3 MCP live)
- 12 individual drivers + 12 individual karts
- Modular track/environment kit

## Style contract

- Deliberately stylized low-poly: strong readable silhouettes, clean facets,
  purposeful bevels, hard edges where the design says facet
- Faces are priority-critical: `face-modeling.md` passes run in full for every
  driver; identity preservation over speed
- Color/material: consistent palette per driver, palette locked to that
  driver's reference art

## Performance target (iGPU / weak systems)

| Asset | Polygon budget (tris) | Draw materials |
|---|---:|---|
| Driver character | adaptive, no cap (measure and report) | adaptive |
| Face region | part of the character | — |
| Kart | adaptive, no cap (measure and report) | adaptive |
| Track module | ≤ 1500 | ≤ 4, shared atlas |
| Small prop | ≤ 300 | shared |

Since 2026-12-21 drivers and karts have an adaptive geometry budget without hard
limits: reference accuracy and identity come first, geometry goes where the
sheet shows form, blanket subdivision stays out. Drivers and karts are produced
with the `forma-character-production` skill, which owns this rule, their facing
(−Y in Blender) and folder layout; this profile keeps track modules and props.
Report the measured counts and measure a full grid in Defold before promising
performance.

## Quality gates (project override)

- Final drivers and karts: **≥ 90/100** visual score required
- Multi-View Blueprint Gate mandatory: drivers front/side/back; karts
  front/side/back/top
- Animated parts (wheels, steering) keep clean pivots; per-driver animations
  are a documented later workflow, not shipped half-bound

## Delivery

- `assets/<driver>.blend` + `<driver>.glb`, `assets/<kart>.blend/.glb`
- Quality report per driver and kart from `quality-report-template.md`
- Reference art is authoritative; missing views reconstructed and flagged

## Do not

- No fixed universal poly limits beyond this table
- No second Blender install, no system-wide Blender changes
- No external generation services (TripoSR/Local-3D-Forge lineage stays out)
