# Character Modeling

Highest-priority specialty. Generic Blender character passes produce weak
faces; these passes exist to prevent that.

## Character build passes

### Pass 1 — Silhouette

- Head, torso, hips, limbs at final proportions. Block with primitives only
  as scaffolding — every primitive gets edited into its designed form before
  Pass 1 ends.
- Head:body ratio is identity-bearing. Measure it against the reference in
  front view before adding anything.
- Pose is neutral A- or T-pose for export; posing is engine-side or via
  later rig.
- Exit test: front + side renders match the reference silhouette at squint
  distance. No materials yet.

### Pass 2 — Character identity

- Work `face-modeling.md` in full.
- Hair / helmet / headwear as designed shapes, not primitives dropped on the
  skull.
- Signature features from the feature inventory (goggles, scarf, markings)
  exist as actual geometry or explicitly-documented texture decisions.
- Exit test: the character is recognizable from the front render alone,
  compared side-by-side with the reference.

### Pass 3 — Polish

- Materials per `materials-and-uv.md`; palette locked to reference samples.
- Bevel transitions, hard edges, small details.
- No shape changes to Pass 1/2 geometry without a re-run of the view gate.

## Construction methods (organic parts)

Primitives are scaffolding at most. The forms that carry identity are built
from vertices placed on measured landmarks:

- **Head lattice:** horizontal half rings (front centre → side → back centre)
  at every landmark height (chin, jaw corner, mouth, cheekbone, eye line, brow
  ridge, forehead, crown), each with points at the nose bridge, outer eye,
  cheekbone corner, side and back; mirror, loft into quads, fan caps for chin
  and crown. The planes then fall where the reference paints them.
- **Features as surface slabs:** trace eyes, lids, brows, mouth in the front
  view, ray-cast each vertex onto the head (BVH), keep a small offset, extrude
  into the surface. Layer order = offset (white < iris < pupil < glint; lids
  and brows on top). They follow the facets and never float.
- **Shells** for beard, hair cap, scarves, vest panels: a grid of surface
  points pushed out along the local normal (outer) and slightly in (inner),
  closed by boundary walls.
- **Locks and knots:** convex hull of a few placed points (root, bent middle,
  tip); few and bold.
- **Hat brims:** rings between crown base and outer edge, height per vertex
  from a curl function with separate side lift, front dip and rear droop.
- **Cloth rolls, collars, boot shafts:** tubes of rings with small radius
  jitter, placed from measured joint points and overlapping the next part.

```python
# bmesh pattern: loft mirrored half rings (sheet units, front = -Y), flat shaded
def ring(half, z): return [(x, y, z) for x, y in half] + [(-x, y, z) for x, y in reversed(half[1:-1])]
vs = [[bm.verts.new(p) for p in ring(h, z)] for z, h in HEAD]
for a, b in zip(vs[:-1], vs[1:]):
    for i in range(len(a)): bm.faces.new((a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]))
```

Measure before building: hair and headwear often widen the head's silhouette
far beyond the face (a cowboy reference: hair ±34 units at ear height, face
±15). Status: these methods replaced primitive-based parts in a production
corrective pass (clean meshes, closer to the reference in matched renders);
that look had not been approved by the reviewer yet when this was written.

## Proportions checklist

- Head height in BU and as body fraction (`head_up` value)
- Eye line sits at the correct head-height fraction for the stylization
  (stylized characters: lower/larger eyes — but consistent with reference)
- Shoulder width, arm length, hip width relative to reference

## Character Multi-View Gate

Front, exact left side, back. Hero view optional. Each render compared to the
matching reference; unseen views documented as reconstruction.

## Failure patterns to reject

- Pretty-in-one-angle character shipped without side/back verification
- Face as smooth blob with painted eyes (unless the project is explicitly
  flat-shaded-paper style — then it is a documented design choice, not a shortcut)
- Hair/helmet floating off the scalp
- Identity features dropped because "low poly"
- Mannequin assembly: cylinder limbs, a box torso, block fists, slab hair
- Blanket bevel or subdivision applied to make blocky parts "softer": it hides
  wrong shapes; observed in production, the reviewer still saw the same
  differences at 10× the triangles
