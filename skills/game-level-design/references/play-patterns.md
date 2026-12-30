# Checks by play pattern

Combine relevant patterns. Derive distances and timings from the actual game.

| Pattern | Blockout and playtest |
|---|---|
| Platforming | Measure reachable height and horizontal range from rest and at speed. Show landing zones before commitment. Test short jumps, missed grabs and recovery without camera assistance. |
| Dungeon or adventure | Trace locks, keys, secret rooms and return loops. Test leaving an item behind, spending it elsewhere and reloading behind a one-way door. Make revisits recognizable from the reverse approach. |
| Puzzle | Place the clue where the player can observe cause and effect. Try a wrong order, interrupted actions and reset. Verify every reachable unsolved state has a solution or fair reset. |
| Combat or stealth | Compare exposed and covered approaches, sightlines, safe spawns and retreat routes. Walk enemy views as well as player views. Test alert and escape without changing AI rules first. |
| Open world or hub | Approach landmarks from different directions. Check what draws the player onward, where detours reconnect and which fast-travel points remain usable after world changes. |
| Strategy or multiplayer | Compare travel time to resources, high ground, choke points and reinforcement paths from each spawn. Swap sides and test asymmetric advantages under identical rules. |
| Racing or flight | Inspect the route at entry speed from the gameplay camera. Compare cue distance divided by speed with time needed to react and maneuver. Check alternate lines, clearance and wrong-way recovery. |
| Procedural generation | Retain failing seeds and generation settings. Check spawn safety, objective access and recovery across seeds. Replay outliers in-engine before accepting a generator change. |

## Worked example

A ruined library teaches a wall jump. The entrance frames a balcony above a shallow
drop. The first jump lands on a wide shelf with stairs back to the start. A second
jump crosses a gap above the same stairwell. The balcony opens a shortcut to the hub.
If players repeatedly jump toward the decorative window, shift the shelf into the
entry sightline and compare first-attempt choices before changing jump physics.
