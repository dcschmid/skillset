# Engine integration

## Detection

`game.project` → Defold · `project.godot` → Godot · else generic (asset
delivery + manifest only; adapters idle). Version from project files or the
defold/godot skills' probes — never assume.

## Defold (baseline 1.14.2, sha 6e41e89)

Use `engine_defold.py --facts` for inventory. Supply a manifest entry with an
existing project-relative WAV or OGG path. The [component schema](https://github.com/defold/defold/blob/1.14.2/engine/gamesys/proto/gamesys/sound_ddf.proto)
uses integer looping (0 for `--sound`, 1 for `--music`). Set up
[streaming](https://defold.com/manuals/sound-streaming/) separately.
The Lua manager uses [linear gain](https://defold.com/ref/sound/) from 0 to 1.
Set the voice cap with `[sound] max_sound_instances`. Use pan and gain for
positional fallbacks and test group gain ramps in the running project.

## Godot (baseline 4.8)

`engine_godot.py --facts` (version/features, audio file count, bus layout) ·
`--sound` → res:// path + import note · `--gd` AudioDirector autoload
(AudioStreamPlayer pool, `AudioServer.get_bus_index/set_bus_volume_db/
set_bus_mute`, Player2D/3D). Import: editor or headless `--import`
(godot skill's headless_check exists for projects). One listener per
viewport type — split-screen per spatial-audio.md ladder.

## Generic / adapter-ready

Unity/Unreal: no implementation shipped (no API verified, no test target —
state as adapter-ready, never claim). Interface = manifest + measured facts
+ per-engine loudness/loop conventions; an adapter consumes manifest and
emits engine-native references behind the same QA gates.

## Integration QA (all engines)

missing references = audit engine finding · post-integration: play every
state (menu→gameplay→pause→scene-change) and confirm no double/orphan audio ·
volume sliders affect intended buses only.
