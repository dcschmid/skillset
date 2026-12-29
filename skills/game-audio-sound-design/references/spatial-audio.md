# Spatial audio

Use Godot's native AudioStreamPlayer3D for spatial sources.
In Defold the generated Lua adapter computes pan and linear gain.

| Feature | Defold 1.14.2 | Godot 4.8 |
|---|---|---|
| 2D panning | `sound.set_pan` (−1..1, CP) | Player2D `max_distance`/panning |
| 3D positional | no source API — compute pan+gain in Lua | Player3D + listener (camera/AudioListener3D) |
| distance model | manual falloff formula (adapter: base / (1 + distance)) | `AudioStreamPlayer3D` `unit_size`, `attenuation_model`, `doppler_tracking` |
| occlusion/reverb | none — extension/manual | occlusion via raycast + volume, Reverb buses |
| multi-listener / split-screen | fallback below | fallback below (one listener/viewport type) |

## Computed fallback (both engines, adapter emits this)

Use listener-relative (x, z) with distance d. Set pan to x/d or zero at
the listener. Use linear gain base/(1+d), with base in [0, 1]. Recalculate
when either the emitter or listener moves.

## Split-screen / 2 players

Choose a listener policy and measure its cost.
1. shared "action center" listener (coop friendly, cheapest)
2. per-player mix priority: only nearest N sounds per player; UI sounds
   global (no duplicate UI voices)
3. second viewport + own bus tree (Godot) — heavier, test budgets
Never double-play a positional sound for two listeners without a rule for
which one the player hears where.

## QA (per engine adapter)

listener follows camera on scene change · no duplicate voices in co-op ·
pause keeps positions · critical gameplay cues survive distance (min-gain
clamp) · AUDIO_REVIEW_REQUIRED for direction readability.
