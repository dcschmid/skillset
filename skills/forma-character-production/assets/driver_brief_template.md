# Driver {{ID}}: {{NAME}} — brief and design lock

This file is the design-lock record. Steps 1–2 fill it before any modelling; every later change to a locked item needs a
new approval entry at the bottom. The reference sheet in `reference/` is the only visual source of truth.

## 1. Inputs

| Field | Value |
|---|---|
| Driver ID | {{ID}} |
| Name | {{NAME}} |
| Slug (file prefix) | `{{SLUG}}` |
| Music genre | {{GENRE}} |
| Vehicle | {{VEHICLE}} |
| Master reference sheet | `reference/{{REFERENCE}}` (sha256 `{{REFERENCE_SHA}}`) |
| Created | {{DATE}} |

**Personality and biography**

{{PERSONALITY}}

## 2. Reference analysis (step 1)

- Views on the sheet (character: front / side / back / 3/4 / face close-up / expressions; vehicle: side / top / front / rear / exploded):
- Resolution and crop scale per view (sheet units → metres):
- Where the sheet contradicts itself, and the decision taken:
- Views that must be reconstructed (flag them in every report):

## 3. Character identity lock (step 2)

Fill every row from the sheet. "Same as Mika" is not an answer; write what this driver has.

| Feature | Locked description (from the sheet) |
|---|---|
| Silhouette signature (what reads at 30 px tall) | |
| Height and head-to-body ratio | |
| Body build (shoulders, waist, hips, limb thickness) | |
| Face shape (jaw, chin, cheek planes) | |
| Eyes (shape, size, spacing, iris colour, lashes) | |
| Brows | |
| Nose | |
| Mouth and default expression | |
| Hair (mass, parting, locks, tail / bun / spikes, colour) | |
| Clothing (layers, cut, trims) | |
| Hands / gloves | |
| Footwear | |
| Accessories | |
| Palette (hex per material role) | |

## 4. Vehicle identity lock (step 2)

| Feature | Locked description (from the sheet) |
|---|---|
| Silhouette signature (side view) | |
| Body shell (nose, cowl, pods, fenders) | |
| Wheels and rims (size front/rear, spokes, colour) | |
| Engine and exhaust | |
| Cockpit, seat, steering wheel | |
| Decals and lights | |
| Palette (hex per material role) | |

## 5. Distinctness check against the existing roster

Existing drivers: {{ROSTER}}

| Driver | Silhouette | Hair | Palette | Vehicle silhouette | How {{NAME}} differs |
|---|---|---|---|---|---|

Stop and ask the reviewer if the new driver would read as a recolour or a re-hair of an existing one.

## 6. Personality → animation adaptation (planned in step 11, before steps 12–13)

One line per clip: what this driver does differently. Clip names, playback and pose contracts are fixed
(`animation_standard.json` of the skill); the motion and the face are this driver's own.

| Clip | {{NAME}}'s version |
|---|---|
{{CLIP_ROWS}}

## 7. Budgets

| Asset | Budget | Measured |
|---|---|---|
| Driver triangles | | |
| Driver materials | | |
| Vehicle triangles | | |
| Vehicle materials | | |

## 8. Approval log

| Date | Gate | Decision (APPROVED / CHANGES / REJECTED) | Evidence | Reviewer note |
|---|---|---|---|---|
