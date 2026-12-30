# Game Level Design

Design and review playable 2D and 3D spaces. Start with the player's decisions,
movement and camera. Use [play patterns](references/play-patterns.md) to choose tests.

Scope — Private. Excludes shader optimization, opponent policy or world lore.

## Invocation
In Claude Code use `/game-level-design` followed by the request. In Codex use
`$game-level-design`. In oh-my-pi ask `Use the game-level-design skill`.

- Entwirf einen Tempel mit einem Rätselraum, einem versteckten Rückweg und zwei Ausgängen.
- Block out an arena with safe spawns and compare routes to the central objective.
- Check racing shortcuts and flight corridors at gameplay speed.

## Direct tools
From this skill directory run `python3 scripts/check.py input.json`.
Each node lists its outgoing destinations. Declare leaf nodes with empty lists.
For example, a hub lets players revisit the workshop and reach two objectives.

```json
{
  "start": "hub",
  "edges": {
    "hub": ["workshop", "garden"],
    "workshop": ["tower"],
    "tower": ["hub"],
    "garden": ["hub"]
  },
  "goals": ["tower", "garden"],
  "required": ["workshop"]
}
```

The garden can be reached without the workshop. The tower cannot. Read
`bypassable_by_goal` against design intent. A bypass can be intentional.
`trapped` lists reachable nodes from which no goal is accessible. To check
returns, set the hub as the only goal. Run the check for each entry or respawn.

A node alone cannot represent persistent progress. Split a room into states
such as `hall_empty` and `hall_with_key`. Connect the locked exit only to the
second state. Include item consumption, resets and irreversible changes.
The helper checks connectivity, not the order of objectives or whether every
objective can be completed in one visit. Exit 0 indicates a completed analysis,
2 indicates invalid input or a read error.

For a linear route keep the original terminal `finish` format. A circuit needs
distinct start and finish nodes. The original result fields remain available.

```json
{"edges":{"start":["gate"],"gate":["finish"],"finish":[]},"start":"start","finish":"finish","required":["gate"]}
```

## Verify
From the repository root run `tools/verify.sh game-level-design`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill game-level-design --triggers`
and `eval --skill game-level-design --baseline` with the same executable.
