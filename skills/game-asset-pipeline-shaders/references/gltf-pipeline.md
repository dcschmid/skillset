# glTF 2.0 / GLB pipeline

`scripts/gltf_validate.py` does the JSON/container checks; this file carries
the rules. Primary interchange = glTF 2.0/GLB; others only when the adapter
proves reliability.

## Extension gate (each: engine + version + platform before use)

| Extension | Domain | Notes |
|---|---|---|
| KHR_draco_mesh_compression | mesh geometry only | needs a Draco decoder at import |
| KHR_meshopt_compression / EXT_meshopt_compression | any bufferView: geometry, morph targets, animation, instancing data | KHR_ is Release Candidate, EXT_ is the older vendor form; the two must not share a bufferView or buffer |
| KHR_mesh_quantization | vertex attribute storage | loader must accept quantized types |
| KHR_texture_basisu | textures (KTX2/Basis) | independent of buffer and mesh codecs |
| EXT_mesh_gpu_instancing | instancing | engine + GPU feature |
| KHR_materials_* | material extras | per-engine support varies; `KHR_materials_pbrSpecularGlossiness` is archived: use `KHR_materials_specular` + `KHR_materials_ior` |

Status read from the Khronos glTF repository on 2026-11-27 (extensions/2.0/Khronos, Vendor, Archived).
A codec reduces download or memory size; it never changes how a texture looks or is sampled:
never claim a texture effect from a mesh codec, or the reverse.

Unknown support → UNVERIFIED → engine docs or import test decides.

## Validate before shipping

container magic/version · buffers resolve · images resolve · accessors
in-range · materials reference existing textures · UVs present where sampled
· normals where lit · skin joints are valid NODE indices, inverseBindMatrices a valid accessor · animations target live
nodes · quantization/draco requires decoder at import. `KHR_materials_*`
passthrough gaps degrade visually, not fatally — report class.

## Round-trip protocol

Blender export → `gltf_validate.py` → engine headless import → render
`RENDER` screenshot → `pipeline_runner.py compare`. Assert: materials visually
equal, transforms, anim plays, skin complete, textures load, references
stable. Any level not run = `NOT_RUN` in report.
