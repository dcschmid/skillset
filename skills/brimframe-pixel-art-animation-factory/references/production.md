# Production workflow
## Pilot and locking
Design brief -> concept -> true directional reference -> native-resolution sprite -> in-engine scale test -> approved master + hash -> animations -> integration -> QA. For humanoids review all eight directions as stills; for large bosses review four anatomy views and all intended gameplay views. Lock palette/scale/anchor and reference before making animations. Reject illustrations masquerading as sprites. Optional AI generation is reference or draft only until pixel-cleaned and rights-checked.


## Export
Use `asset_id__action__direction__000.png` (lowercase ascii). Frame numbering starts at 000 and is contiguous per clip. Keep transparent RGBA PNGs with stable canvas; store anchor in image coordinates from top-left. Export from editable source using the editor or checked local CLI. Keep variable timing in metadata; Defold flipbooks have uniform clip FPS, so use explicit timing/custom sequence if variable timing is required. Do not use scaled previews as runtime art.

## Defold
- Use .atlas resources with separate frame PNGs and named flipbooks; .tilesource/.tilemap for terrain. Use sprite.play_flipbook for playback; manual gameplay event timeline for hit windows, cancels and invulnerability. Separate collision objects, shadow, actor sprite and optional effects. Test flipbook completion/interrupt handling.
- Default texture min/mag filter nearest; check custom materials too. Atlas extrusion/padding to prevent bleeding. Split atlases by scene/asset class; start with a 2048 max texture dimension target and profile rather than assuming it is the engine limit. Verify max GPU texture size and actual memory. Avoid compressed formats that visibly alter sprite art.
- Use stable foot-based Y sorting with tie-breakers. Terrain bottom, ground decals/shadows, sorted actors/props, overhead canopy, FX, then HUD. Test doorway, bridge, tall prop, boss overlap. Defold coordinate conventions and anchor conversion must be verified in the project.
- Fixed-size world render target, nearest integer upscale, letterbox, independent accessible UI pass. Quantize render positions consistently relative to camera. Do not quantize physics. Validate 1280x720, 1920x1080, 2560x1440, odd window sizes and HiDPI. Implement lighting only after unlit pixel pass works; maintain telegraph contrast in darkness. Limit overdraw and profile on actual iGPU.

## Tools
LibreSprite (GPL editor) or verified equivalent; optional Krita/Blender/local image service; Python + Pillow for export checks; Defold Editor and local builds. No tool license guarantees the rights to imported assets or AI outputs. Install only after user permission if necessary. No CI or remote services assumed.

## References
- https://defold.com/manuals/atlas/
- https://defold.com/manuals/flipbook-animation/
- https://defold.com/manuals/tilesource/
- https://defold.com/manuals/texture-filtering/
- https://defold.com/manuals/adapting-graphics-to-screen-size/
- https://defold.com/manuals/render/
- https://github.com/LibreSprite/LibreSprite
