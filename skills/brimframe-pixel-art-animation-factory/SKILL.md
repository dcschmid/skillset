---
name: brimframe-pixel-art-animation-factory
description: Produce, adapt, animate, validate and integrate genuine pixel-art game assets for Defold 2D projects. Use for sprites, directional animation, creatures, bosses, terrain, props, effects, HUD and asset QA. Require reproducible source files, commercial-use provenance and explicit visual approval.
---
# BrimFrame Pixel Art & Animation Factory v0.1

## Purpose
Create production-ready pixel art, not merely concept images. Use the target project art profile. Work locally on Fedora; no paid assets, cloud dependency, or CI required. English identifiers and in-game content; communicate with the user in their preferred language.

## Start here
1. Inspect the target repository and installed tools before modifying anything. Check project requirements for art, accessibility and QA. Never change unrelated projects.
2. Only when the invocation names Fenrir, load `profiles/fenrir.md`. Load `references/production.md` for the pipeline and `references/quality-gates.md` for acceptance. Use `templates/asset-manifest.json` and the validator in `scripts/`.
3. For each asset, record brief, gameplay purpose, size, direction, pivot, palette, expected animations, provenance and acceptance evidence. First validate a representative pilot in-engine; do not mass-produce before its visual and runtime approval.
4. Discover existing commercially usable assets first, prioritizing CC0; CC BY is allowed with attribution. Unknown, noncommercial, editorial-only, ripped, or paid assets are excluded. Verify actual license and dependencies; do not infer license from repository visibility. Generated assets require model/service rights and provenance checks too.
5. Create or adapt with LibreSprite or another verified local editor; optional Blender orthographic reference renders and local image service may assist. Generated concept art is never automatically a final sprite. Redraw/clean pixels and enforce consistent silhouettes, directional geometry, canvas and anchors. Keep original/editable source. No arbitrary resizing or invented missing views.
6. Produce frame PNGs, a preview contact sheet/GIF, animation metadata, provenance and Defold resource integration. Use individual PNGs for atlas animations or a properly configured tile source. JSON sprite sheet metadata is not automatically a Defold atlas. Keep contact sheets out of runtime resources.
7. Run structural validation, review at 1x and integer scale, then test in Defold with collisions, sorting, camera, lights, transitions and inputs. Animation gameplay events belong to explicit simulation timing, not visual frame guesses. Never report visual or runtime tests as passed unless actually performed.
8. Without visual comparison report `VISUAL_REVIEW_REQUIRED` instead of a score. Otherwise cite observations and score using the gates and record evidence. Require >=90/100 and all hard gates for final approval. User approves the visual master before locking it and its SHA-256. Changes invalidate dependent reviews. Deliver final assets, editable sources and license record; archive rejected iterations separately.

## Outputs per asset
- Editable source, approved master image, brief and SHA-256.
- Frame PNGs (RGBA, consistent canvas, transparent background unless terrain), contact sheet, preview animation.
- Manifest, license/provenance record, integration files, and QA report including unresolved items.
- A real gameplay screenshot or capture for runtime acceptance.

## Stop conditions
Unknown rights, missing reference approval, inconsistent identity or scale, wrong directional views, broken alpha/pivot, unreadable telegraphs, missing required frames, failed structural validation or missing runtime evidence block final approval. Do not invent results or assets. A pilot may be marked provisional with explicit blockers.
