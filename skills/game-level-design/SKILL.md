---
name: game-level-design
description: >
  Designs and reviews 2D and 3D game levels, from blockouts to playtests.
  Use for Leveldesign, Raumaufbau, Spielerführung, pacing, platforming,
  dungeon layouts, puzzle rooms, combat arenas, open worlds, racing lines,
  Streckenführung or flight corridors.
---

# Game Level Design

## When to use
Create or improve playable spaces, objective placement, route choices and encounter flow.
Do not use for world lore, menu layout, opponent logic or isolated rendering work.

## Workflow
1. Establish what players should learn, decide or feel. Identify the camera, movement abilities,
   interaction range, player count, starting state and success conditions from the project.
   Allow multiple goals, return visits or free exploration. Label assumptions.
2. Sketch a spatial plan before adding detail. Name each area, its purpose, connections,
   sightlines and recovery paths. Mark where a new mechanic is introduced, practiced and
   combined under pressure. Alternate intense beats with room to observe or regroup.
3. For a new level, block out the smallest playable sequence with the actual player controller.
   For an existing level, reproduce confusion or failure from the player's viewpoint first.
   Follow editable source conventions and preserve approved art, landmarks and shortcuts.
4. Choose relevant checks from [play patterns](references/play-patterns.md). Test how players
   find goals through framing, contrast, sound and landmarks. Check camera occlusion,
   traversal margins, one-way transitions and returns after death, reload or sequence breaks.
5. Play the intended path, an unexpected route and a recovery attempt. Record where players
   hesitate, miss cues, repeat actions or lose control. Distinguish intentional challenge from
   accidental friction. Change one spatial variable and repeat under comparable conditions.

## Deliverable and verdict
For a concept, provide a labeled layout, a walkthrough of player choices, the main risk
and a playable test for it. For a review, cite the location, observed effect, proposed
change and retest. Keep proposals separate from measured results.
When physical clearance lacks a traversal test, report exactly
`REVIEW_REQUIRED — TRAVERSAL_UNVERIFIED` followed by the missing check.
When a required key, ability or switch state is absent from the model, report
`REVIEW_REQUIRED — STATE_UNVERIFIED` and identify the missing transition.
Report PASS only for verified criteria, FAIL for a demonstrated breach and REVIEW_REQUIRED
for missing evidence. Preserve originals and use a fresh directory for captures.

## Optional connectivity check
Run `python3 scripts/check.py input.json` from this skill directory using the
[examples and limits](README.md). Use [the graph helper](scripts/check.py) for discrete
connections. A graph cannot establish physical feasibility, readability or enjoyment.
For an open sandbox, check representative journeys only when useful.

## Project profiles
Load only when explicitly named. [Riffcharged Racing](profiles/riff-racers.md)
covers circuit checks. [Thunderwake](profiles/thunderwake.md) covers flight paths.
