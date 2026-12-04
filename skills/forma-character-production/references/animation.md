# Animation standard and production (steps 11–13)

The machine-readable standard is `assets/animation_standard.json` (names, group, stance, playback, vehicle track,
start / end pose, intent, pilot durations). This file explains how to produce clips that meet it.

## Contents
- The standard at a glance
- Pose contracts and transitions
- Personality adaptation (mandatory)
- Authoring method that held in the pilot
- Driving clips
- Personality clips
- Clearance and contact
- Per-clip validation numbers
- Review previews

## The standard at a glance

60 fps. Playback: `loop` (seamless, last frame = first), `once` (one-shot, ends on its end pose), `hold` (hold the
last frame until gameplay moves on). Vehicle track = a vehicle clip of the same name that must start together with the
driver clip.

| Clip | Stance | Playback | Vehicle | Start → end |
|---|---|---|---|---|
| `drive_idle` | seated | loop | yes | SEATED → SEATED |
| `accelerate` | seated | once | yes | SEATED → SEATED |
| `steer_left` / `steer_right` | seated | hold | yes | SEATED → full lock (release: reverse or crossfade) |
| `brake` | seated | once | yes | SEATED → SEATED |
| `drift_left` / `drift_right` | seated | loop | yes | drift pose loop (crossfade 0.15–0.2 s in / out) |
| `bump_left` / `bump_right` | seated | once | yes | SEATED → SEATED |
| `jump_airborne` | seated | hold | yes | SEATED → airborne hold |
| `jump_landing` | seated | once | yes | airborne hold → SEATED |
| `boost` | seated | loop | yes | boost pose loop (crossfade 0.2 s) |
| `reverse` | seated | loop | yes | reverse pose loop (crossfade 0.2 s) |
| `standing_idle` | standing | loop | no | STANDING → STANDING |
| `victory_podium` | standing | once | no | STANDING → hero pose on the podium (hold) + podium prop GLB |
| `victory_jubilation` | standing | once | no | STANDING → `victory_idle` frame 1 |
| `victory_idle` | standing | loop | no | victory pose loop |
| `defeat` | standing | once | no | STANDING → `defeat_idle` frame 1 |
| `defeat_idle` | standing | loop | no | defeat pose loop |
| `angry_reaction` | standing | once | no | STANDING → STANDING |
| `character_select` | standing | once | no | STANDING → STANDING |
| `seated_victory` / `seated_defeat` / `seated_frustration` | seated | once | yes | SEATED → SEATED |
| `seated_pre_race` | seated | loop | yes | SEATED (face may differ) loop |

SEATED = `drive_idle` frame 1, STANDING = `standing_idle` frame 1. In Blender the driver action carries the plain
name, the vehicle action `kart_<name>` (the GLBs both use the plain name). Each action has custom properties
`playback`, `duration_s`, `fps`.

## Pose contracts and transitions

- Every one-shot starts on its start pose and ends exactly on its end pose; loops close seamlessly (pilot seams
  ≤ 0.06°). Measure it, do not eyeball it.
- Chained clips are blended in the source: the last 0.3–0.4 s of `victory_jubilation` / `defeat` blend all channels
  (or the hair chain) onto the next loop's first frame, so the engine can switch without a crossfade (pilot 0.04° /
  0.1°). Blend Euler channels on the nearest 2π branch.
- `jump_landing` starts exactly on `jump_airborne`'s last frame.

## Personality adaptation (mandatory)

Names and contracts are shared; motion, timing, face and gestures are the driver's own. Before authoring, fill
section 6 of `DRIVER_BRIEF.md`: one line per clip. Sources, in order: the sheet (poses and expressions it shows), the
biography, the music genre.

- **Genre → rhythm.** Loops that groove (`victory_idle`, `boost`, `seated_pre_race`) take the genre's tempo and
  gesture: the pilot (rock) used 120 bpm knee bounces, head nods and "horns"; synthwave might sway half-time, hip-hop
  bounce on the off-beat, classical conduct. Write the chosen bpm into the brief.
- **Temperament → amplitude and timing.** Exuberant: big arcs, overshoot, fast attack. Cool / precise: small, crisp,
  economical, held poses. Shy: delayed reactions, self-contact (hand to neck). Aggressive: forward lean, sharp stops.
- **Signature moments.** `character_select`, `victory_podium`, `victory_jubilation` and `angry_reaction` carry the
  identity; design each as a distinct gesture, not a re-timed copy of Mika's (fist pumps, hand on hip, wink).
- **Face.** Each driver's default expression and the expression per clip come from the sheet's expression row.
- **Reuse rule.** Shared *techniques* and helper code are encouraged. Copying another driver's key-pose tables, even
  re-timed, is not allowed. A clip counts as adapted when its key poses, gestures, timing and face were chosen for this
  driver. A clip that is only mirrored or re-timed does not count. Exception: the physical vehicle reactions (chassis
  pitch, roll, heave) may share curves, scaled to the vehicle.

## Authoring method that held in the pilot

- **Clips as functions of time over a base pose**: driving clips on top of `POSE_seated` (chassis heave / pitch /
  roll, steering, trunk lean, head, gaze, face, hair); personality clips from key poses.
- **Key poses as high-level parameters**: pelvis offset; spine / chest / neck / head angles; hand targets in pelvis,
  chest or head space (position, finger direction, palm normal); foot targets (position, yaw, pitch, roll); finger
  presets; face values; eye target; hair lift. Values carry forward from key to key.
- **Always sort keys by time** before expanding (unsorted keys once made a hand jump 14 cm in 2 frames).
- **Interpolation**: monotone cubic (Fritsch–Carlson; periodic for loops) for scalar channels, so poses never
  overshoot; per-part time lags (pelvis 0, spine +17 ms, chest +33, neck +50, head +67, hands +50, fingers +83) for
  overlap, faded out at the end of one-shots; **hand orientation as quaternions** (linear interpolation of direction
  vectors flipped a hand up to 178° per frame).
- **Solve and record**: per frame, apply trunk FK, read the anchor bones, place IK targets, evaluate, record the basis
  values of every channel; unwrap Euler channels by 2π. Store with fake user and the custom properties.
- **Feet**: heel raises pivot about the ball of the foot, the toe segment stays flat while the ball is grounded.
  A leg reach guard lowers the pelvis just enough when a foot target is out of reach (read the *computed* target, not
  the bone matrix: Blender returns a stale matrix until the next depsgraph update).
- **Mirrored clips** (`*_right`): mirror the left clip and swap left / right face shapes. Re-run clearance, because
  asymmetric hair or accessories do not clear the same way on both sides.
- **Never write into the approved master from an authoring script** except through one dedicated store script that
  hashes all existing actions before and after (pilot: 32 existing actions, 0 changed).

Monotone cubic, the core of the interpolation (from the pilot `lib08.py`):

```python
def mono(ts, vs, t, period=None):
    n = len(ts)
    if n == 1: return vs[0]
    if period:                      # keys cover [0, period], last == first
        t = t % period
        ts = [ts[-2] - period] + list(ts) + [ts[1] + period]; vs = [vs[-2]] + list(vs) + [vs[1]]; n = len(ts)
    if t <= ts[0]: return vs[0]
    if t >= ts[-1]: return vs[-1]
    d = [(vs[i+1] - vs[i]) / (ts[i+1] - ts[i]) for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i-1] * d[i] > 0:
            w1 = 2*(ts[i+1]-ts[i]) + (ts[i]-ts[i-1]); w2 = (ts[i+1]-ts[i]) + 2*(ts[i]-ts[i-1])
            m[i] = (w1 + w2) / (w1/d[i-1] + w2/d[i])
    i = max(j for j in range(n - 1) if ts[j] <= t); h = ts[i+1] - ts[i]; u = (t - ts[i]) / h
    return ((2*u**3 - 3*u**2 + 1)*vs[i] + (u**3 - 2*u**2 + u)*h*m[i]
            + (-2*u**3 + 3*u**2)*vs[i+1] + (u**3 - u**2)*h*m[i+1])
```

## Driving clips

- Vehicle clips key only `chassis` and `CTRL_steer`. Root, wheels and wheel spin belong to the game and are stripped
  from the vehicle GLB.
- Strong, readable reactions: the pilot's first pass was too subtle at game distance. Reviewed values: accelerate
  ≈ 19° total trunk lean back, 3.2° pitch; brake ≈ 25° forward (mostly neck and head, the rim limits the trunk), 3.8°
  pitch; bump 4.5° roll jolt, 8° steering kick, 22° head snap; landing 4.2° nose dip, 11 mm chassis drop, ≈ 29°
  follow-through; boost 2.2° pitch with hair streaming. Scale to the driver's temperament.
- Driving face: eyes open on the road. Use the sheet's driving expression; closed-eye "happy arcs" are for
  celebrations only.

## Personality clips

- Standing: `in_kart = 0`, `hands_on_wheel = 0`, feet IK on the floor, root at the rig origin. Seated: both switches 1,
  on top of `POSE_seated`, hand targets solved with the vehicle at rest.
- `victory_podium` needs a podium prop exported as its own GLB (`<slug>_podium.glb`, origin = driver root). Model it
  in the driver's palette.
- Keep the face readable in every key pose: the pilot's goggles covered the eyes when the head bowed more than ~15°,
  so trunk and shoulders lowered instead.

## Clearance and contact

- Driving: per frame, test hair / tail against seat, engine, exhausts; back and hair against the seat; arms against
  the steering wheel. Correct by scaling body offsets back toward the seated pose or lifting the hair chain, smoothed
  over time; loops stay closed, one-shots still start and end on neutral.
- Seated personality clips: per frame inside test (5 rays) of the driver mesh against every vehicle part. Only
  approved baseline contacts may remain (pilot: 2 boot-rim vertices 0.3 mm in the footwell).

## Per-clip validation numbers

Measure on every clip (pilot final values as the bar):

| Check | Pilot result |
|---|---|
| Hand IK error | ≤ 0.039 mm |
| Foot IK error | ≤ 0.057 mm |
| Floor penetration | ≤ 0.03 mm |
| Foot sliding on planted feet | ≤ 6.9 mm |
| Centre of mass outside the support polygon (static) | 0 frames |
| Loop seam | ≤ 0.06° |
| Start / end vs contract pose, chained transitions | ≤ 0.1° |
| Glove-to-head distance (no hand through the face) | > 0 |
| Seated: driver inside any vehicle part | only approved baseline contacts |

## Review previews

- `scripts/render_clip_frames.py` renders evenly spaced frames per clip and view (front3q, side, face; `--fit driver`
  for close seated review); `scripts/contact_sheet.py` puts a clip on one image. Look at every sheet; the numbers do
  not show whether a gesture reads or whether the personality comes through.
- For the reviewer: per-clip videos and two showcase videos (driving, personality) with ffmpeg; loops play twice so
  the seam is visible. Render at most 3 EEVEE jobs in parallel.
