# BrimFrame Pixel Art & Animation Factory

Plan, produce and review Defold sprites, terrain and animations. Keep the approved
master and editable sources. Load the Fenrir profile only for that project.

See [SKILL.md](SKILL.md) for the production workflow.

## Use

Run `tools/install-skills.sh brimframe-pixel-art-animation-factory` from the
repository for private Codex and oh-my-pi. For Claude Code, sync the private
profile with `tools/install-skills.sh --claude private`.

- Codex — `$brimframe-pixel-art-animation-factory Review this sprite atlas.`
- Claude Code — `/brimframe-pixel-art-animation-factory Check the walk cycle.`
- oh-my-pi — Ask for `brimframe-pixel-art-animation-factory` to plan a terrain pilot.

## What to verify

Compare the animation at gameplay scale against the approved master. Keep the visual decision separate from structural validation. See [asset quality gates](references/quality-gates.md).

## Validate

From the repository root, `tools/verify.sh brimframe-pixel-art-animation-factory` runs the skill’s local tests.

With Python 3 and Pillow, run from this directory. Adapt
`templates/asset-manifest.json` beside the asset's source and frames.
The template deliberately fails until completed.

```bash
python3 scripts/validate_asset.py /path/to/asset-manifest.json
python3 tests/test_skill.py
```

Exit 0 confirms structural checks only. Verify rights, visual approval and
Defold runtime evidence separately.
