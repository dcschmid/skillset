# forma-character-production

Produce a complete low-poly game driver and their vehicle from an approved reference sheet: reference analysis,
adaptive modelling (Forma for vehicles and technical parts, direct Blender mesh modelling for faces, anatomy, hair,
clothing and footwear, hybrids allowed), rigs, face controls, the 25 standard animations, validated GLB exports and a
clean driver folder. Built from the approved Mika Blaze pilot of Riffcharged Racing (formerly Riff Racers), which stays the quality benchmark;
workflow V2.0 (2026-12-05) adds what Daniel Stormforge and Tex Rivers taught.

Profile: Private. Preparation: Forma CLI, Blender with the Blender MCP add-on (or background Blender), Python 3 with
numpy and Pillow, ffmpeg for preview videos. Provide the driver ID, name, music genre, personality / biography and the
approved master reference sheet.

Expected result: a reviewed driver folder `drivers/NN-name/` with the Blender master and its builder scripts, Forma
sources where Forma was used, driver and vehicle GLBs, previews and documentation, produced through eleven review
gates: G1 design lock, D vehicle, A base silhouette, B head and identity, C clothing and final character geometry,
E final visual approval (before any rigging), G5 rigs and face, G6 seated pose, G7 driving clips, G8 personality
clips, G9 delivery.

Workflow V2.0 compared with V1:

| V1 (Mika pilot) | V2.0 |
|---|---|
| Forma first for vehicle and character, Blender refinement afterwards | method per component in a component plan; Forma where it fits, direct mesh modelling where organic shape needs it |
| Gates G2 Forma vehicle, G3 Forma character, G4 Blender masters | Gates D, A, B, C, E (component gates, final visual approval before rigging) |
| refine until 90 or a "documented Forma limit" | two non-improving rounds → root cause → switch method → still no gain → reviewer |
| one character score | split rubric; facial identity, anatomy and silhouette are critical rows that accessories cannot compensate |
| light, camera and geometry changes judged together | geometry judged under constant light and matched cameras; presentation reported separately |

Requirements and limits: the reference sheet is the only design source; Mika is never a template. Every gate stops
for the reviewer. The direct-mesh techniques come from the Tex Rivers corrective pass: their meshes are clean, but
the look was not yet approved at a gate when V2.0 was written (status "Used" in the references). Scores need rendered comparison images; otherwise the result is `VISUAL_REVIEW_REQUIRED`. Defold
runtime behavior requires a separate run of `scripts/defold_runtime_test.py` or the game. At most 3 EEVEE renders in
parallel on this machine.

## forma-character-production: Installation and examples

Check the local `.disabled-skills` file first. If it lists this skill, the installer
respects that opt-out. The repository tests still work without installation.

For an enabled private profile, run from the repository root. The second command
synchronizes the entire private profile for Claude Code.

```bash
tools/install-skills.sh forma-character-production
tools/install-skills.sh --claude private
```

Try these prompts in the production project (the folder that holds `drivers/`):

**Claude Code:**

```text
Use the forma-character-production skill for Riff Racers. Start driver 02: name "Nova Pulse", genre Synthwave,
biography in notes/nova_pulse.md, approved sheet reference/nova_pulse_sheet.png. Scaffold the folder, analyse the
sheet and fill the design lock. Stop at gate G1.
```

**Codex:**

```text
Use the forma-character-production skill. Driver 02 is at gate G6. Fit the seated pose to the approved kart and
report penetration, IK error and seat contact with renders. Do not change the kart.
```

**oh-my-pi:**

```text
Use the forma-character-production skill. Validate drivers/02-nova-pulse: exports against the animation standard,
the master against the last approved design signature, and the folder against the directory standard. Report only.
```

## Direct tools

Run from the skill directory (`skills/forma-character-production/`); paths are examples.

```bash
# start a driver (dry run first)
python3 scripts/new_driver.py --root ~/dev/github/forma-test --id 02 --name "Nova Pulse" --genre Synthwave \
    --reference sheet.png --personality-file bio.md --dry-run

# geometry measurement: silhouette width per height, reference vs render (independent of light)
python3 scripts/profile_cmp.py work/02-nova-pulse/refs/ref_front_fig.png work/02-nova-pulse/alpha_front.png --height 263.5

# direct mesh modelling: import the library inside a Blender builder script
#   import sys; sys.path.insert(0, '<skill>/scripts'); from mesh_lib import loft, full_ring, project, retire, to_object

# Forma: review views and rebuild proof
python3 scripts/forma_previews.py drivers/02-nova-pulse/source/forma/nova_pulse_driver.forma work/02-nova-pulse/fp \
    --kind character --closeup head,eye_whites,irises,pupils,brows,mouth
python3 scripts/forma_rebuild_check.py SOURCE.forma forma_export/nova_pulse_driver_forma.glb
python3 scripts/contact_sheet.py work/02-nova-pulse/compare.png ref_front.png work/02-nova-pulse/fp/front.png

# design lock of the master (Blender + Python)
blender -b MASTER.blend --python scripts/design_signature.py -- work/02-nova-pulse/sig_now.json
python3 scripts/compare_signatures.py documentation/validation_data/design_signature_G4.json work/02-nova-pulse/sig_now.json --allow-new

# animation review frames
blender -b MASTER.blend --python scripts/render_clip_frames.py -- --out work/02-nova-pulse/frames \
    --driver-rig NovaPulse_rig --driver-mesh NovaPulse_body --vehicle-rig NovaPulse_Kart_rig --clips drive_idle,boost

# export + validation
blender -b MASTER.blend --python scripts/bake_export.py -- --slug nova_pulse --out-dir work/02-nova-pulse/exports \
    --driver-rig NovaPulse_rig --driver-mesh NovaPulse_body --vehicle-rig NovaPulse_Kart_rig \
    --vehicle-bake chassis,steer_fl,steer_fr,steering_column,CTRL_steer
python3 scripts/validate_glb.py --driver X_driver.glb --vehicle X_kart.glb
python3 scripts/compare_glb.py APPROVED_driver.glb NEW_driver.glb
# Defold runtime test (Java + bob.jar; --engine-run needs a display, screenshots optional)
python3 scripts/defold_runtime_test.py drivers/02-nova-pulse --bob PATH/bob.jar --out work/02-nova-pulse/defold_test \
    --engine-run --shot-cmd 'spectacle -b -n -a -o {out}'

# final folder
python3 scripts/check_driver_dir.py drivers/02-nova-pulse --stage final --blender blender
```

## What to verify

Compare each export with the approved master. Check animation playback separately in the intended runtime. See [export validation](references/export-validation.md).

## forma-character-production: Self-test

From the repository root, `tools/verify.sh forma-character-production` runs the skill’s local tests.
The following command runs the individual test from the same directory.

```bash
python3 skills/forma-character-production/tests/test_skill.py
```

The test checks structure, frontmatter, reference links and the animation standard, then runs the scripts on
generated GLB fixtures and a temporary project (validator PASS / FAIL, compare IDENTICAL / DIFFERENT, signature diff,
scaffold refusals, directory checker incl. Forma-optional assets, `profile_cmp.py` on synthetic silhouettes). With
Blender it also builds `mesh_lib.py` meshes and checks that they are closed and that `retire()` parks the old part. With `forma` installed it also builds, previews and rebuild-checks a small
two-part Forma model; without it those checks are SKIP.

Verified against the real pilot on 2026-12-03 (not part of the self-test, the pilot folder is outside the
repository): `bake_export.py` re-exported the Mika Blaze driver GLB byte-identical and the kart within 0.0001 mm;
`validate_glb.py` PASS (one WARN: the 14 known `.001` kart mesh names); `forma_rebuild_check.py` 47/47 and 30/30
surface-identical; `compare_signatures.py` against the Task 08 baseline IDENTICAL except the three relinked texture
paths; `check_driver_dir.py` PASS on every item except the brief, which the pilot predates.

`defold_runtime_test.py` needs Java and Defold's `bob.jar`. Without `--engine-run`, exit 0 means `BUILD_ONLY`. Add `--engine-run` on a machine with a display to test playback. The self-test does not run this integration. Verified on
2026-12-06 with Defold 1.14.1 (Linux, Vulkan) on the four delivered drivers (Mika, Daniel, Tex, Nia): VERDICT PASS
each, all 42 clips, morph targets 37–40, vehicle and podium.

## Files and further reading

Start with [SKILL.md](SKILL.md) for the binding agent workflow. This README contains the usage guide, host examples,
and direct tool instructions.
