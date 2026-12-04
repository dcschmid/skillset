# forma-character-production

Produce a complete low-poly game driver and their vehicle from an approved reference sheet: Forma modelling, Blender
refinement, rigs, face controls, the 25 standard animations, validated GLB exports and a clean driver folder. Built
from the approved Mika Blaze pilot of Riff Racers, which stays the quality benchmark.

Profile: Private. Preparation: Forma CLI, Blender with the Blender MCP add-on (or background Blender), Python 3 with
numpy and Pillow, ffmpeg for preview videos. Provide the driver ID, name, music genre, personality / biography and the
approved master reference sheet.

Expected result: a reviewed driver folder `drivers/NN-name/` with Forma sources, the Blender master, driver and
vehicle GLBs, previews and documentation, produced through nine review gates (design lock, Forma vehicle, Forma
character, Blender masters, rigs and face, seated pose, driving clips, personality clips, delivery).

Requirements and limits: the reference sheet is the only design source; Mika is never a template. Every gate stops
for the reviewer. Scores need rendered comparison images; otherwise the result is `VISUAL_REVIEW_REQUIRED`. Defold
runtime behaviour is not tested by this skill (see `references/export-validation.md`). At most 3 EEVEE renders in
parallel on this machine.

## forma-character-production: Installation and examples

Install from the repository root:

```bash
tools/install-skills.sh forma-character-production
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
python3 scripts/validate_glb.py --driver X_driver.glb --vehicle X_kart.glb --max-tris-driver 7500 --max-tris-vehicle 5000 \
    --max-materials-driver 24 --max-materials-vehicle 8
python3 scripts/compare_glb.py APPROVED_driver.glb NEW_driver.glb

# final folder
python3 scripts/check_driver_dir.py drivers/02-nova-pulse --stage final --blender blender
```

## forma-character-production: Self-test

Run from the repository root:

```bash
python3 skills/forma-character-production/tests/test_skill.py
```

The test checks structure, frontmatter, reference links and the animation standard, then runs the scripts on
generated GLB fixtures and a temporary project (validator PASS / FAIL, compare IDENTICAL / DIFFERENT, signature diff,
scaffold refusals, directory checker). With `forma` installed it also builds, previews and rebuild-checks a small
two-part Forma model; without it those checks are SKIP.

Verified against the real pilot on 2026-12-03 (not part of the self-test, the pilot folder is outside the
repository): `bake_export.py` re-exported the Mika Blaze driver GLB byte-identical and the kart within 0.0001 mm;
`validate_glb.py` PASS (one WARN: the 14 known `.001` kart mesh names); `forma_rebuild_check.py` 47/47 and 30/30
surface-identical; `compare_signatures.py` against the Task 08 baseline IDENTICAL except the three relinked texture
paths; `check_driver_dir.py` PASS on every item except the brief, which the pilot predates.

## Files and further reading

Start with [SKILL.md](SKILL.md) for the binding agent workflow. This README contains the usage guide, host examples,
and direct tool instructions.
