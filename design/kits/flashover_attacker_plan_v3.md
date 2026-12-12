# Flashover ultimate: the attacker body (InfUlt), plan v3

Written 2026-12-11. This is a plan only. Nothing has been keyed, rendered, uploaded or committed.

Every number in this plan was computed by the pose-study scripts in
`design/kits/flashover_v3_study/` (copied there from the session's scratch folder). The key poses are in `study_final.py` and the measuring is in `measure.py`. The printed results are in:

- `poses_v3_out.txt`: key frames, overlaps, speeds, and the repo's flowcheck, smooth, knees, act and bodystats;
- `cams_out.txt`, `statue_out.txt`, `cam_ref_out.txt`, `cam_insert_out.txt`: the cameras and the still-frame test;
- `lag_out.txt`: which part peaks when;
- `keys_out.txt`: every key.

The pros' figures are quoted from `design/kits/flashover_attacker_plan_check.md`, which measured them, and from `prostats.py` (75 pro clips). Each figure is labelled with its source. Where this plan says "invention", the choice is mine and has no reference behind it.

Space and units. All positions are in his root space, in studs:

- x is to his right;
- y is up, with the floor at y = -3, so "3.30 up" means y = +0.30;
- -z points at the target.

Frames run at 60 per second. Joint numbers follow fk.py:

- **Torso:** turn (+ = right shoulder forward), lean forward, lean right, then x, y, z of its centre.
- **Arms:** forward (0 = hanging, 90 = ahead, 180 = up), out, round, then the slide.
- **Head:** turn (+ = to his left), nod (+ = down), tip.

## 1. What the piece is, and what changed since v2

InfUlt is the attacker's body in the Flashover ultimate, in this order:

1. He stands lit in the Inferno stance and is ignited (0-18).
2. He vanishes at GO (18).
3. He reappears already throwing a right hand. It lands open and flat in the middle of the target's chest (HIT 47).
4. He presses it there while the heat builds (47-101).
5. The blue goes off (BOOM 101). The hand does not leave the chest.
6. He strokes into the release (119) and throws the target away.
7. He steps through and watches it fly (143-176). The game holds on him until the dip to black.

The reference is Benimaru, Ux5899n3pek 2:13.5-2:18.5 (vault `63 VFX Creation/VFX Reference Library.md`; memory "Flashover reference: Benimaru"). It shows:

- a level arm;
- an open hand flat in the middle of the chest, held;
- a gold ring, a blue ignition, then white.

Plan v2 failed review on three blockers and many majors (section 12 answers every one). The main changes in v3:

- **Reappearance and contact.** He reappears at 41, not 37, and the hand lands on his centre line at 3.30 up, 2.48 ahead.
- **The press.** The hand stays pinned to the chest from 52 to 119. The only push is a 0.12 settle at the landing.
- **The boom.** There is no white gap at the boom.
- **Shot 2 is framed like the reference.** The camera is close behind his right shoulder, along the forearm. It opens on the empty glowing chest and the hand slams in.
- **The step lands inside shot 5.**
- **The clip is longer.** It runs to 254 and covers the 1.3 s flight hold, instead of freezing its last frame.

## 2. Method, limits and how the numbers were made

**How the poses were built.** Every key pose is a set of joint turns, placed with fk.world.

- **Legs** come from footprints through steps.py. My copy, `legs2`, is the same code with the swing lift capped at 0.30. The foot rig then stands the sole on the floor (lowest corner raised to y = -3).
- **The striking arm's contact pose** was solved so that the fingertip sits on his centre line (x = 0) at the target's sternum. Every frame from 48 to 119 was then solved backwards from the hand's world pose (`numbers_for`). The chest can then move while the hand stays put.
- **The head** is aimed with `head_level`: the face on the point it looks at, the eyes level in the world (no roll).

**Measured limits.** For every frame (the visible ones are 5-254) the script measures:

- box overlaps for every pair of parts;
- the knee rule;
- the soles against the floor;
- foot slide;
- leg-top looseness;
- the per-frame speed of every part.

It then runs the repo's own checks on the whole clip and on the visible part (37-254): `flowcheck.check` and `arms`, `smooth.report`, `knees.report`, `act.check`, `bodystats.stats`.

**Overlap limits.** These come from `prostats.py` on 75 pro clips, using each clip's 95th-percentile frame:

| Pair | Limit | Basis |
|---|---|---|
| A leg inside the torso (below its top 0.25) | 0.25 | The pros' 75th percentile is +0.251; the median is +0.043 and 56% of clips are over 0. |
| Leg against leg | 0.04 | Field note: build 6 reached 0.04, and a 0.10 crotch overlap was rejected. |
| A leg top outside the torso box ("loose") | 0.33 | The pros' 75th percentile is 0.333. |
| The arm's low half inside the torso | 0.10 | The pros' median is 0.097. |
| Head against arm, arm against arm, arm against leg | -0.02 or less | They must never touch. |

A value on a limit counts as a fail. Frames 0-4 are exempt. That is the game's own InfStance easing out, and the stance itself breaks these limits: the right arm's low half is 0.23-0.28 into the torso and Head|Right Arm is 0.16 on frames 0-2.

**Result.** No visible frame is over any limit. The closest approaches are:

- legs in the torso: 0.208 (Right Leg at 137) and 0.207 (Left Leg at 63), against 0.25;
- leg against leg: 0.016 at 47, against 0.04;
- Head|Left Arm: -0.026 at 104;
- loose: 0.25 on the visible clip;
- knees: none on the heel, worst -0.02, and no planted frame over 0.10;
- soles: a planted foot is within 0.02 of the floor on 237 of 237 visible frames;
- foot slide: 0.000 per frame.

**The still-frame test** is the reviewer's test from the vault field note `56 Field Notes/Keying R6 Clips Through Eclipse Animator's MCP Bridge.md`: "a hold that changes 0 to 2 pixels a frame at 320 wide is a statue". It is run offline: every part's box is rasterised at 320x180 from each shot camera, far parts first, and the pixels whose part changes are counted. The results are in section 9.

**Keying route.** Agreed in the brief, and matching `jet_dash_blender.py`. Each key pose goes through:

1. fk.world;
2. the joints' Transforms;
3. `r6_rig.read_values`;
4. `hand_actions.key_values` on Blender F-curves.

There is one curve per joint, with Auto handles. The feet are footprints on the foot rig. Each part (torso, right arm, left arm, head) has its own key frames, so parts lead and trail (field note, build 7). There are no hand targets and no per-frame streams.

## 3. The contract with the target clip (InfUltHit) and with UltimateFlashover.luau

**Where the target is.** His root faces the target's root and is aimed at it every frame (UltimateController about line 464). So the contact must be at x = 0, and it is: the fingertip at 47 is at x -0.002.

- The fingertip lands 3.30 up (y +0.302) and 2.485 ahead (z -2.485).
- The target's chest face is 0.03 beyond it (to chest face +0.03 on every frame from 47 to 119).
- So the target's torso centre is at z -3.015 in his root space, and the GAP from root to root is **3.015**. The old GAP was 4.05.
- In anchor space (target at the origin facing +Z), his root is at (0, 0, 3.015).
- The point the hand covers is 0.30 above the target's torso centre: the sternum of an upright R6 torso.

**What InfUltHit must do, 47-119.** It must keep the target's torso front face at that point: upright, its centre at root height, facing him. If InfUltHit leans the target's chest back or forward, the face moves and the hand sinks in or floats. Then GAP must be measured again from the final target clip, not guessed. This is the one thing the two clips must agree on.

**How the target gives way.** Only at the landing, 0.12 in all, on this schedule (computed from the hand's settle):

| Frame | Push |
|---|---|
| 47 | 0 |
| 48 | 0.055 |
| 49 | 0.09 |
| 50 | 0.11 |
| 52 | 0.12 |

From 52 to 119 the target does not move. The reference's target does not give way at all during the hold (check file, "press" finding). This 0.12 is the impact settle (section 6), not a press, and it is owner question 5.

**Root keys.** His root is placed at reappearance and does not move again; there is no drift. The weight shifts, the lean and the step are in the clip, on planted footprints that slide 0.000 per frame. The old attacker drift keys (GAP-0.35, -0.5, -0.9, -1) must be deleted: under planted feet, root drift is foot slide (check-file major). The target's root keys become:

1. at GAP, then the 0.12 push over 47-52;
2. still to 119;
3. then the existing throw path, re-timed to start at 119.

**New timeline for UltimateFlashover.luau.** The code change is listed, not made.

| Setting | Old | New | Notes |
|---|---|---|---|
| Vanish | DASH 0.3 | 18/60 = 0.300 | Unchanged. |
| Reappear | — | 41/60 = 0.683 | New mark. |
| HIT | 31/60 | 47/60 = 0.783 | |
| BOOM | 64/60 | 101/60 = 1.683 | |
| THROW | BOOM+0.25 | 119/60 = 1.983 | That is BOOM + 0.30. |
| Wide shot | — | 143/60 = 2.383 | |
| Cinematic | — | ends at 176/60 = 2.933 | |
| GAP | 4.05 | 3.015 | |

- **Jolts:** keep all three and move them: HIT 0.7 at 47/60, BOOM 0.6 at 101/60, THROW 1.1 at 119/60 + 0.01.
- **HEAT 0.82 and THROWN 1.85:** I could not tell from the code what drives them at frame level. HEAT should probably follow the blue surge at 98/60 = 1.633, and THROWN the wide cut at 143/60. Check them when the code is changed.
- **Legs:** add InfUlt to OWN_LEGS in AnimController.luau. Otherwise LiveLegs re-poses the legs and destroys the footprints.
- **attackerFree:** move it to the end of the clip, 254/60 = 4.233, or to the dip if that comes first. Today it is THROWN+0.05, which would hand his body back mid-hold.

**Why the clip runs to 254.** After the cinematic the game holds on the flight (FlightSeconds 1.3 = 78 frames) before the dip. 176 + 78 = 254. A clip that ends at 176 would freeze for 1.3 s, and a frozen frame is a statue. So the clip carries a slow, breathing watch to 254 (section 8). The dip hides the exact last pose, so it does not have to meet the idle.

## 4. Lit stance and ignition, 0-18 (shot 1)

**The shot.** Shot 1 is the game's own camera, placed in his root space at (3.6, 0.5, -11.4), looking at (0, 0.1, 0), fov 30: in front of him, past the victim. From it:

- the fist is in frame on 19 of 19 frames and never hidden;
- the face is 2 to 76 degrees off the lens;
- the changed pixels a frame are at least 391 (median 794), so nothing here is close to a statue.

It is a medium close-up: his whole body is not in frame, and does not need to be.

**What happens (reference plus invention).** The first frame is exactly InfStance: torso (-24, 10, 0) at y -0.1; both arms at the stance's fk numbers. The right fist then lifts into his eyeline and is lit:

| Frame | Right arm | Chest (turn, lean) | Fist |
|---|---|---|---|
| 5 | forward 150, out 14 | -16, 4 | 4.58 up |
| 10 | forward 166, out 16 | -14, 1 | 4.78 up, 1.75 to his right |
| 14 | forward 150, out 22 | -22, 4 | |
| 18 | forward 118, out 26 | -42, 8 | 3.69 up, 0.56 behind the root |

At 14 the head snaps: the face moves off the fist to a far point 7 studs ahead. The reference's look-up before GO is a snap at 2:13.65 (check file, minor). From 14 to 18 the chest winds back to -42 and the fist drops to 3.69 up. That is GO.

**Each part:**

- **Head.** It is on the fist at 4 and 9: turn -68 and -80 against the chest. It snaps to +19 at 13 and is +42 at 18, with the face on the far target (face error 0 at 18).
- **Off arm.** It leaves the stance at 6, at forward 140 and out -10 with its slide (0.35, -0.5, -0.6) held from the stance. It is at 128/8 at 12 and 110/40 at 18, so it opens as the right fist lifts.
- **Legs.** They stay on their stance footprints, with soles at 0.000:
  - right foot at x 0.70, z 0.75, heading -13;
  - left foot at x -0.60, z -0.90, heading -14.
- **Chest.** Its x drifts -0.05 to -0.08 and its height 0.08 to 0.15 down, so the weight sinks into GO.

The fist is never inside the body after frame 2 (act.check: 0.24 deep on frames 1-2 only, which is the stance).

**Acceptance.**

- Frame 0 must equal InfStance to 0.001 in every joint.
- From 5 on, nothing breaks a limit. The worst is Left Arm|Left Leg at frame 5, -0.03 against -0.02.
- The face must be on the fist at 9 within 15 degrees (it is 13) and on the far target at 18 within 5 (it is 0).

## 5. Hidden, 19-40, and the reappearance at 41

**Hidden frames.** He is hidden from 19 to 40, but the curves must still be right there. The chest, arm and feet travel from the GO pose to the coil, and the frames at 34-41 are keyed as a held coil. So the first visible frame is already the pros' "held still" frame.

Pros' chest-speed bell, single punches (check file): about 0 deg/frame from -12 to -8, then 0.8, 3.4, 4.8, 6.9, 9.2, 12, 13 and 18.4 on the hit.

**Our coil.** Our chest turn per frame is 0.5 at 40 and 1.5 at 41, then 5.5, 8.0, 11.0, 15.0, 19.0 and 19.5 at 47. That is a 6-frame ramp to a peak on the hit, the pros' shape scaled by about 1.1-1.5.

The coil pose at 41:

- **Chest:** turn -66, lean 4.5, centre at x -0.22, y -0.17, z +0.15.
- **Right arm:** forward 94, out 45. The fist is 3.28 up, 2.06 behind the root and 1.44 to his right: behind his right hip and shoulder, not sideways and wide (check-file minor).
- **Off arm:** forward 56, out 1, the guard held low before it rises.
- **Head:** +61 against the chest, so the face is on the target's chest (face error 1).
- **Feet:** they moved while hidden.
  - Right (rear) foot at x 0.57, z 0.29, heading -95.
  - Left (front) foot at x -0.89, z -0.56, heading -24.

  The headings follow the chest at about 0.7 of its turn (field note: feet turn about 0.7 of the torso, or the thighs cross).

**Why reappear at 41.** This is owner question 1; my recommendation is 41. The evidence:

- **The reference.** It shows no approach and no wind-up. After the eye close-ups it cuts to the target's glowing chest with no hand for three frames at 30 fps, 2:13.88-2:13.97. That is about 5.4 frames at 60. Then the hand is already planted (check-file blocker evidence).
- **An earlier review.** A reviewer already failed an earlier build for a visible wind-up after the teleport.
- **At 37,** the four frames 37-40 are a held coil. The hand moves at most 0.067 per frame, so the shot would hold on a cocked fist that the reference never shows.
- **At 41,** shot 2 opens on the empty chest (section 6). The hand arrives at 46-47, which is the reference's beat almost exactly.

The cost of 41 is that the pros' slow start (-12 to -7) is never seen. Their curve's shape still drives every visible frame.

## 6. The drive and the contact, 41-47 (shot 2, first part)

**The two shot-2 cameras.** Both are new, and both are owner question 4.

- **The insert, 41-46:** (-1.5, 1.0, -2.0), looking at (0, 0.3, -2.515), the target's chest face, fov 45. It is 1.94 studs from the target's chest, to his front-left and a stud above the hand line. From it:
  - none of him is in frame at 41 or 44 (share 0.00);
  - the hand enters the frame at 46;
  - the camera stays at least 0.3 studs clear of every part of him on 41-47.

  This is the reference's empty glowing chest.
- **The press camera, from 47:** (1.18, 0.16, 0.53), looking at (0.4, 0.3, -2.48), fov 45. It is close behind his right shoulder at arm height, looking along the forearm. From it, on 47-119:
  - the hand sits 42-43% across and 50% down;
  - the target's chest is at 45-46% across;
  - his right arm fills 0.40-0.42 of the frame;
  - his head fills at most 0.06 of the frame.

  This matches the check file's measure of the reference framing: hand at about 45% across and 52% down, the arm entering from the right edge and filling 35-45%, the head not in frame.

**Why the cut must be at 47.** This camera cannot be used before 47. The arm passes through its position at 44-45: the camera is 0.00 studs outside the right-arm box on those frames. So the cut to the press camera must come on the contact frame 47. That suits the reference, where the hand appears already planted.

The game's current HIT camera (in his space (7.6, 0.4, 0.39), looking at (0, 0.15, -1.81), fov 50) also works: fist in frame 65 of 65, never hidden. It frames the beat as a side view, though, which the reference never does.

**The drive, frame by frame.** The fist (studs a frame; tip position up / ahead / side) and the chest (deg a frame):

| Frame | Fist speed | Tip up | Tip ahead | Tip side | Chest turn |
|---|---|---|---|---|---|
| 42 | 0.261 | 3.27 | -1.86 | +1.61 | 5.5 |
| 43 | 0.652 | 3.28 | -1.27 | +1.90 | 8.0 |
| 44 | 0.932 | 3.27 | -0.35 | +2.03 | 11.0 |
| 45 | 1.186 | 3.24 | +0.81 | +1.79 | 15.0 |
| 46 | 1.264 | 3.19 | +1.89 | +1.12 | 19.0 |
| 47 | 1.280 | 3.30 | +2.48 | 0.00 | 19.5 |

- The hand comes round from behind his right side and lands on the centre line.
- The hand is fastest on the contact frame (100% of its peak), as the pros' hand is (peak frame 0, check file).
- The hand stays level: 3.19 to 3.30 up through the whole drive. This is the reference's level arm.

**The chest's path, 41 to 47:**

- turn -66 to +12 (pros: 4 to 15 past square at the hit);
- lean 4.5 to 14;
- centre moved left 0.43 (x -0.22 to -0.65);
- centre dropped 0.08;
- centre forward 0.42 (z +0.15 to -0.27).

The move left keeps the head off the punching line. The leg checks forced it: a centred torso put the legs into each other.

**The striking arm against the chest.** The arm turns 61 degrees over 42-47 (geodesic, measured in chest space). The pros' figures (check file): 39 over the last five frames for all 67 strikes, middle half 27-71; 36 for single punches, middle half 17-59. So 61 is inside the all-strikes middle half and just over the single-punch one.

The arm slides 0.35 toward the target by the hit: slide z -0.05, -0.12, -0.22, -0.30, -0.35 at 43-47. The pros slide 0.3-0.5, and punch() uses -0.45. At the hit the fist is 2.37 from the torso centre and 1.09 to its right. The pros reach 2.2-2.35, 0.5-1.4 right.

**Off arm, head and legs in the drive:**

- **Off arm.** It rises from 56 to 72 forward over 41-47, then to 84 at 49 and 92 at 53. Against the chest that is 15 degrees over 42-47 (pros: 34-43, middle half 14-67 for single punches). It peaks 2 frames after the hand. That keeps "parts peaking on the same frame" at 60% (limit 80) and gives the counter-pull its own beat.
- **Head.** It turns from +61 against the chest at 41 to -29 at 47, with the eyes level and on the target's chest the whole time (face error 0-1). Its speed peaks with the chest: 22.4 deg a frame against the chest's 18.3, smoothed.

  The pros' head turns less against the chest: +16 to +19 at -10, -2 to -6 at the hit (check file). Ours turns more because the face is kept on the target while the chest turns 78 degrees. That is the "eyes on the target" choice the restage plan keeps. It is labelled unsure in section 11.
- **Legs.** They stay on the same footprints. The leg peaks come with the chest (Right Leg lag 0, Left Leg -1), so the turn reads from the ground up.

**The stop at contact.** The hand's speed falls from 1.280 at 47 to 0.055 at 48, so the hand stops in one frame. That is the snap-then-settle of the TSBG finisher (check file: TSBG is the model for a one-frame stop). The pros' free-air hand instead keeps 0.91 of its speed at +1. Our hand has hit a chest, so the body carries on while the hand does not:

- **The chest** turns 5.0, 3.5, 2.5 and 1.5 degrees a frame over 48-51. That is +12 to +25.5 by 52, the shoulder pushed 0.12 deeper.
- **The hand** settles 0.055, 0.035 and 0.02 a frame, then is still. The target gives the 0.12 described in section 3.

**Flowcheck on the visible clip.** All of these pass:

| Check | Value | Limit |
|---|---|---|
| Torso speed 4 frames before the hit | 0.28 | 0.10 |
| Torso speed 2 frames after the hit | 0.26 | |
| Arm still moving 6 frames after | 0.21 | |
| Frames the torso takes to turn | 7 | |
| Parts peaking together | 60% | 80% |
| Elbow first | none | |

One check fails, by choice: hand path over straight line is **1.18 against 1.25**. The reasons:

- flowcheck measures the hand's path from the last still chest frame to the frame the hand drops under 35% of its speed;
- the pros reach 1.25 partly with the hand travelling on after the hit;
- ours stops dead in the chest, which is the reference;
- the only way to 1.25 was a coil arm swung out 85 behind him. That passes at 1.32, but sweeps the arm 100 degrees against the chest, far over the pros' 71, as a sideways haymaker the check file rejected.

I chose the pros' range over the flowcheck path rule. This is owner question 6, and the override is listed in section 13.

**Acceptance for the drive.**

- **Contact:** the fingertip at 47 is within 0.02 of (0, 0.30, -2.485).
- **Hand speed:** peak on 46 or 47; at 48 the hand moves under 0.06.
- **Chest-turn peak:** 47, with a 6-frame ramp from at most 1.5 deg at 41.
- **Arm against the chest over 42-47:** at most 71 degrees (it is 61).
- **Off-arm peak:** 1 or 2 frames after the hand.
- **Face on the target's chest:** within 5 degrees on 41-52.
- In the insert camera, no part of him is in frame before 46.
- In the press camera, the hand sits 40-46% across and 46-54% down from 47 on.

## 7. The press, 47-101, and the boom, 101-119 (shot 2, then shot 3)

**The hand stays put.** From 52 to 119 the hand stays within 0.007 studs of one point (worst at 102). In the reference the hand does not move from 2:14.01 to 2:15.31 (under about 5 px of drift in the check file's 2x zoom). The old 0.3 deeper press is gone.

**The body is alive around the hand.** Its life is pulses of the chest about the pinned shoulder. The chest turn and lean on the keys:

| Frame | Chest turn | Lean | Beat |
|---|---|---|---|
| 57 | 27.5 | 16 | push |
| 63 | 26.3 | 15 | ease |
| 70 | 28.3 | 16.6 | push |
| 76 | 27.5 | 15.8 | ease |
| 82 | 29.3 | 17.2 | push |
| 88 | 29.1 | 17 | ease |
| 98 | 32.5 | 18.2 | surge into the blue |
| 100 | 33 | 18.4 | surge into the blue |

The roll goes from -2 to -6.5 across the press. The arm's numbers are solved every key so the hand never moves.

- **The head strains in its own rhythm,** half a beat off the chest: nod -1.5/+2.5 and a 0.10-0.12 sideways shift of its aim point at 55, 60, 66, 73, 79 and 85; then nods 3.5 and 4 at 93 and 100, eyes still on the hand. This is invention, from the owner's "alive hold" (memory "Animation taste from the jab test").
- **The off arm** clenches on the pushes (forward 91, 89, 92, 90, 93, 92 at 57-88), then rises to 97 at 98.

**It is not a statue.** From the press camera the changed pixels a frame over 47-101 are at least 24 (median 93), and no frame has 0-2. The game's HIT camera, the far side view, still gives at least 12.

Bodystats puts the torso's still share over 52-119 at 0.46, against the pros' median of 0.13. The press is a designed hold, so I judge the still-frame test the right check here, not the pros' share.

**The boom, 101-119.** There is no white gap (check-file blocker, taken). The hand stays planted. The boom reads as a change of outline in shot 3, the square side camera: the game's BOOM camera at (11, -0.6, -1.51), looking at (0, 0.3, -1.51), fov 46, with his whole body in frame on 19 of 19 frames.

- **The chest is rocked back.** From turn 33, lean 18.4 at 100 to turn 24.5, lean 10 at 104; then 24.3/10.8 at 107. The head nods back -14 at 103 and -9 at 107.
- **The off arm is flung back.** It goes 92 at 101, 10 at 103, -60 at 105, -70 at 108, then -56 at 113 and -40 at 119, with out 20-30. From shot 3 its box stands 0.07-0.08 outside the head and torso outline (screen units, -1..1) on 104-119.
- **The gather into the release.** Turn 26 / lean 13.5 at 111, 29.5/16 at 115 and 32.5/17 at 119. The chest strokes forward over the pinned hand.

The reference shows no body at this point. The rock, the fling and the stroke are invention, built so the boom reads in a silhouette shot.

**Smooth.py.** It reports one stop on a visible frame: frame 112, in the gather. I left it. It is the bottom of the rock before the stroke, a designed turnaround, but it breaks the "no stops on a visible frame" check in plan v2's acceptance. It is listed as unsure (section 11). A continuous version (keys 106/110/114) moved the stop to 114 and added two off-arm kinks, so it was worse.

**Acceptance.**

- The hand stays within 0.01 of its 52 point on every frame 52-119.
- Changed pixels in the press camera never drop to 0-2.
- From shot 3, the off arm's screen box is outside the head and torso outline by at least 0.05 on 104-119.
- Head|Left Arm stays at -0.02 or less on 101-119 (worst -0.026 at 104).

## 8. Release, step-through, follow-through and the flight hold, 119-254 (shots 4 and 5)

**Release and reach (119-143).** At the release the hand leaves the chest and follows the thrown target. The fist is aimed a few degrees above a stand-in flight path (`flying` in study.py: straight out and up from the chest point). The degrees above the path, by frame:

| Frame | 124 | 131 | 137 | 143 | 149 | 162 | 176 | 208 | 240 |
|---|---|---|---|---|---|---|---|---|---|
| Degrees | 4 | 8 | 10 | 11 | 13 | 13 | 12 | 10 | 8 |

The chest turns on from 33 at 119 to 38 at 124, 43 at 131 and 46 at 143, travelling 0.88 forward and 0.33 right.

The throw and step are not in the reference; there the target disintegrates (check-file minor). They are this plan's own.

**The step.** The right (rear) foot leaves its print at 127, swings with its lift capped at 0.30, and lands at 148:

- x 0.88, z -1.55, heading -17;
- soles 0.048 up at 131, 0.199 at 137, 0.150 at 143, 0.000 at 149.

So the step lands 5 frames into shot 5 (which starts at 143), where the check file wanted the follow-through and the step to read. Shot 5 is the game's THROW camera: (5.6, -1.5, 7.2), looking at (0.4, 3, -10), fov 68, with his whole body in frame on 34 of 34 frames.

**The off arm** settles back and low: -50/5 at 128, -60/4 at 143. That clears the head by at least 0.10 in every frame. Head|Left Arm touched at 137-168 in an earlier version, with the off arm held out to the side.

**The flight hold, 149-254.** He watches the target fly, from shot 5 and then under the game's flight hold.

- **The chest breathes on 7-8 frame half-cycles.** Lean 11.5 / 13.5 / 10.5 / 12.5 / 10 at 149-176, centre height moving 0.06-0.07. It settles from turn 46.5 to 37 by 254.
- **The fist** lowers from forward 137.5 at 149 to 119.5 at 247.
- **The off arm** swings 4-8 degrees between keys about 10-14 frames apart, out of phase with the chest.
- **The head** tracks the flying target.

The still-frame test in shot 5 over 143-254 gives at least 3 changed pixels a frame (median 24) and no frame at 0-2. An earlier version with small breathing failed it: minimum 2, median 11.

At 254 the right arm drops to forward 60 / out 14, from 119.5 at 247. That is fast (7 frames). It is meant to fall under the dip, but this is unsure; see section 11.

**Acceptance.**

- The right foot is off the floor on 128-147 only, and lands within 0.02 of the floor at 148-149 with 0 slide afterwards.
- The knee rule holds on every planted frame (worst -0.02).
- In shot 5, no frame over 143-254 has 0-2 changed pixels.
- Right Leg in the torso stays under 0.25 (worst 0.208 at 137).

## 9. Review films: cameras, in his root space

All films are rendered in Blender (Workbench, 320 wide and full size) from these cameras. They play at real speed (memory "Films at real speed"). The reference sheet goes beside each film, side by side (UNIVERSAL memory "Compare my render to the reference side by side").

| Film | Frames | Camera | Looks at | Fov | What it shows |
|---|---|---|---|---|---|
| A | 0-18 | (3.6, 0.5, -11.4) | (0, 0.1, 0) | 30 | Shot 1, the game's numbers. |
| B | 41-46 | (-1.5, 1.0, -2.0) | (0, 0.3, -2.515) | 45 | The empty-chest insert. |
| C | 47-119 | (1.18, 0.16, 0.53) | (0.4, 0.3, -2.48) | 45 | The press camera, the reference framing. |
| D | 37-101 | (4.0, 2.0, 2.0) | (0.3, 0.3, -1.2) | 50 | The restage plan's over-the-shoulder camera, only if the owner keeps the visible coil. It shows the cocked fist, the target's chest and his face on 37-101, the fist never hidden. Measured in `cam2_out.txt`. |
| E | 101-119 | (11, -0.6, -1.51) | (0, 0.3, -1.51) | 46 | Shot 3. |
| F | 143-254 | (5.6, -1.5, 7.2) | (0.4, 3, -10) | 68 | Shot 5. |
| G | 0-254 | (11, -0.6, -1.51), fov 46 | | | A plain side view of the whole clip, for the reviewer. Shot 3's camera sees his whole body. |

Shot 4 (119-143) travels with the target, so it is set by the target's flight, not by this clip. Film it in Studio.

Still-frame minimums (changed pixels a frame at 320x180) for the cameras checked by the script:

| Camera | Minimum | Median |
|---|---|---|
| Shot 1 | 391 | 794 |
| Game HIT side | 12 | 57 |
| Over the shoulder, high, (2.6, 2.3, 3.6) fov 50 | 39 | 165 |
| C (press camera) | 24 | 93 |
| Shot 3 | 51 | 94 |
| Shot 5 | 3 | 24 |

None has a frame at 0-2.

## 10. Steps, each marked Studio or no-Studio

1. **No Studio.** Copy `study_final.py`, `lib.py`, `solve.py` and `measure.py` from the scratch folder into `animations/flashover/` before anything else. The scratch folder can be cleared.
2. **No Studio.** In Blender, build the R6 rig from the game's part sizes with the build-6 foot rig. Key the four upper tracks from `study_final.build()` through fk.world, the joint Transforms, read_values and key_values, at the key frames in the appendix only, with Auto handles. Key the footprints from PR.
3. **No Studio.** Bake every frame back out of Blender and run `measure.py --repo` on the baked frames, not on the study's interpolation. Every number in sections 4-8 must come back within 0.02 studs and 1 degree. If not, Blender's curves differ from the study's and the keys must be fixed there.
4. **No Studio.** Render films A-G at real speed. Make reference sheets side by side. Send the piece to the owner and run the piece-reviewer agent in the background (one piece; give it the films, the reference sheets and this plan, not my reasoning).
5. **No Studio.** Export through the project's exporter to `r6_clips`. Change UltimateFlashover.luau and AnimController.luau as in section 3, and run the four code checks (rojo build, lune run test, selene, stylua).
6. **Studio,** one visit, after the owner's calls on sections 11-12:
   - upload the clip;
   - play the ultimate against a dummy with InfUltHit;
   - film from the game camera at real speed;
   - check the hand against the target's chest on 47-119 in play;
   - check shot 4;
   - close the window.

## 11. What I am not sure of

- **The head's turn.** It turns 90 degrees against the chest over 41-47 because the eyes stay on the target. The pros' head turns far less against the chest, and the pros' face turns 66-78% of the chest's turn. I kept the eyes on the target (the restage plan and the owner's "level aim"). A pro-style face that swings with the chest would also be defensible.
- **The stop at 112.** It may read as a hitch in the stroke from shot 3. Only the film will tell.
- **The arm drop at 247-254.** If the dip comes later than 1.3 s, it is visible and will look like a drop. Either move it after the dip or make it slow.
- **The target's chest face.** The contract assumes an upright target. InfUltHit is not built yet, and its lean decides GAP.
- **HEAT and THROWN.** I could not confirm at frame level what they drive (section 3).
- **The flight stand-in.** The fist aim after 119 uses a straight stand-in path, so the real flight will change the arm's numbers there. Re-solve them against the real throw path before keying.
- **The coil's foot step.** The rear foot turns from heading -13 to -95 while hidden. That is a big pivot. It is hidden, but if the owner keeps the visible coil (question 1) it needs a look.

## 12. Every blocker and major in the plan-check file, taken or rejected

### Taken (with where in this plan)

**The boom.**

- No white gap; the hand stays planted through the blue and the white (section 7; drift 0.007).

**The reappearance and the wind-up.**

- A visible 28-degree unwind is not "still for the cocked fist", and the reference shows no wind-up. The reappearance moves to 41 (section 5).
- The coil fist off screen in shot 2 is solved by not showing the coil: the insert, then the cut at contact (section 6).
- The coil hand was a stud and a half wide, out to the right. It is now behind his right hip and shoulder, 1.44 right and 2.06 behind, so the arm is not a sideways sweep from a wide start.

**Shot 2.**

- It is framed like the reference, along the forearm, head not in frame (section 6, camera C).
- Shot-2 visibility is measured, not asserted (section 9).

**The press.**

- The 0.3 deeper press is gone; the hand is pinned (section 7).
- The press check that passed a statue is replaced by the reviewer's own still-frame test, run offline (sections 2 and 9).
- Every part acts in every beat (sections 4-8 name what each part does per beat).

**The drive and the contact.**

- The chest bell: held, a 6-frame ramp, a peak ON the hit (section 5).
- "No two parts peak on the same frame" and the strict foot-first order are dropped. The pros peak together (median 0) and the arm joint starts first; we peak together at 60%, with the off arm 2 frames late.
- "The arm fixed against the chest" is dropped. The arm turns 61 degrees against the chest over the last 5 frames, inside the pros' range.
- Arm slide is used: 0.35 by the hit.
- The contact is on the centre line, solved, and the target is placed by GAP from the solve (section 3).
- "Stops within one frame" is reworded as snap-then-settle with a 0.12 settle (section 6).
- "The median of the 67 strikes" is not used as a recipe. The single-punch figures are cited where they differ.

**The release and the follow-through.**

- The follow-through and the step now land inside shot 5: the step lands at 148, shot 5 starts at 143.
- The rear foot's lift is from steps.py with a 0.30 cap, not a hand-typed 0.15 lift and plant.

**The stance and the end.**

- The first frame is exactly InfStance, and the stance's own overlaps are exempt only on frames 0-4, stated with numbers (section 2).
- There is no recovery to an upright stance and no dead tail: the clip runs through the flight hold to the dip (sections 3 and 8).

**Method and acceptance.**

- The feet are footprints (PR in the appendix), with knees, soles and slide measured on every frame.
- The full contact list (arm/head, arm/torso, leg/leg, arm/leg) is checked box against box on every visible frame.
- Films come from cameras given in root space.
- Side by side with the reference is a step (section 10).
- The keying route is jet_dash's route, but only after the study's keys are baked back out of Blender and measured again (step 3). The check file asked that the route not be assumed to reproduce the study.
- The fk conventions are used as fk.py defines them: the torso moves at its centre, not "at the hips". Hip moves are given as torso-centre moves.
- The flowcheck margins are reported as measured, not promised (section 6).

### Rejected, with the reason

- **The head's pro-median turn against the chest** (check file: +16..+19 at -10, about -2..-6 at the hit). Rejected for now: the eyes stay on the target, so the head turns 90 against the chest. The restage plan keeps "eyes on the target" and the owner's taste note asks for a level aim. Listed as unsure in section 11.
- **The pros' off-arm swing of 34-43 degrees against the chest** (single punches, median 34). Partly rejected: ours is 15, at the low end of the middle half (14-67). A bigger swing put the off arm into the head at 40-43 (Head|Left Arm +0.055 in an earlier version).
- **"The target gives way by the same amount" as the press** is rejected along with the press. The **"target does not give way at all"** reading is also not fully taken: the target gives 0.12 at the landing as the impact's settle. Owner question 5.
- **"The hand keeps moving after its fastest frame (0.91 of the peak at +1)."** Rejected for this strike: the hand is stopped by a chest, which is the reference. The TSBG snap-then-settle is the model, as the check file itself says.
- **Hand path at least 1.25 (flowcheck).** Rejected: 1.18 is kept, because 1.25 needs an arm sweep of 100 degrees, outside the pros' range (section 6). Owner question 6.
- **Still share against the pros' median (0.13).** Rejected for the press, a designed hold (0.46). The reviewer's still-frame test is used instead and passes.

## 13. Questions for the owner, each with my recommendation

1. **Reappear at 37 or 41?** I recommend 41: the reference shows no wind-up, and a reviewer already failed a visible wind-up after the teleport. At 41 shot 2 opens on the empty glowing chest, like the reference, and the hand slams in at 46-47. Choose 37 only if you want the cocked fist seen; then camera D shows it.
2. **The step-through after the release (lands at 148, in shot 5):** keep? I recommend yes. It is not in the reference (the target disintegrates there), but it gives the throw weight in the wide shot.
3. **Extend InfUlt to 254 to cover the 1.3 s flight hold,** and move attackerFree to the end of the clip or the dip? I recommend yes. A clip ending at 176 freezes for 78 frames.
4. **Shot 2 as two cameras:** the empty-chest insert 41-46, then the press camera along the forearm from 47. Or keep the restage plan's single over-the-shoulder camera from 37? I recommend the two cameras. The press camera cannot be used before 47 because the arm passes through its position at 44-45.
5. **The 0.12 settle of the target at the landing (47-52):** keep, or hold the target dead still like the reference? I recommend keeping it: it is how the hit lands, and it stops before the press starts.
6. **The coil arm:** out 45, which keeps the arm's sweep at 61 degrees (inside the pros) but fails flowcheck's hand path (1.18 against 1.25)? Or out 85, which passes the path (1.32) but sweeps the arm 100 degrees, a haymaker from behind? I recommend out 45. The reference is a straight level arm to the chest.

Rule overridden (one line): flowcheck's "hand path at least 1.25 times the straight line" is not met (1.18). The pros' arm-sweep range and the reference's straight arm were judged the better evidence for this pinning strike.

## Appendix: the keys (from `keys_out.txt`; the exact values are in `study_final.py`)

**Torso** (turn, lean, roll, x, y, z):

| Frame | Turn | Lean | Roll | x | y | z |
|---|---|---|---|---|---|---|
| 0 | -24 | 10 | 0 | 0 | -0.10 | 0 |
| 5 | -16 | 4 | -2 | -0.05 | -0.09 | -0.06 |
| 10 | -14 | 1 | -3 | -0.08 | -0.08 | -0.08 |
| 14 | -22 | 4 | 0 | -0.08 | -0.11 | -0.07 |
| 18 | -42 | 8 | 1 | -0.05 | -0.15 | -0.03 |
| 34 | -71 | 5 | 1 | -0.22 | -0.16 | 0.14 |
| 37 | -66 | 5 | 1 | -0.22 | -0.16 | 0.14 |
| 39 | -67 | 4.67 | 1 | -0.22 | -0.16 | 0.15 |
| 40 | -67.5 | 4.5 | 1 | -0.22 | -0.17 | 0.15 |
| 41 | -66 | 4.5 | 1 | -0.22 | -0.17 | 0.15 |
| 42 | -60.5 | 5 | 1 | -0.24 | -0.17 | 0.13 |
| 43 | -52.5 | 6 | 1 | -0.31 | -0.19 | 0.07 |
| 44 | -41.5 | 8 | 0.5 | -0.42 | -0.21 | -0.01 |
| 45 | -26.5 | 10 | 0 | -0.55 | -0.23 | -0.10 |
| 46 | -7.5 | 12 | 0 | -0.61 | -0.24 | -0.20 |
| 47 | 12 | 14 | 0 | -0.65 | -0.25 | -0.27 |
| 48 | 17 | 14.4 | -0.3 | -0.61 | -0.25 | -0.24 |
| 49 | 20.5 | 14.7 | -0.6 | -0.58 | -0.26 | -0.22 |
| 50 | 23 | 14.9 | -0.8 | -0.56 | -0.26 | -0.20 |
| 51 | 24.5 | 15 | -0.9 | -0.54 | -0.26 | -0.18 |
| 52 | 25.5 | 15.1 | -1 | -0.53 | -0.26 | -0.17 |
| 57 | 27.5 | 16 | -2 | -0.50 | -0.28 | -0.13 |
| 63 | 26.3 | 15 | -2 | -0.52 | -0.28 | -0.16 |
| 70 | 28.3 | 16.6 | -3 | -0.48 | -0.29 | -0.12 |
| 76 | 27.5 | 15.8 | -3 | -0.49 | -0.29 | -0.13 |
| 82 | 29.3 | 17.2 | -3.5 | -0.46 | -0.30 | -0.10 |
| 88 | 29.1 | 17 | -4 | -0.46 | -0.31 | -0.10 |
| 98 | 32.5 | 18.2 | -6 | -0.39 | -0.34 | -0.05 |
| 100 | 33 | 18.4 | -6.5 | -0.38 | -0.34 | -0.04 |
| 104 | 24.5 | 10 | -3 | -0.54 | -0.31 | -0.23 |
| 107 | 24 | 10.5 | -2.5 | -0.55 | -0.30 | -0.23 |
| 110 | 24.5 | 12 | -2 | -0.55 | -0.29 | -0.21 |
| 113 | 25.5 | 13.5 | -2 | -0.53 | -0.28 | -0.18 |
| 117 | 29.5 | 16 | -2 | -0.48 | -0.28 | -0.10 |
| 119 | 32.5 | 17 | -2 | -0.44 | -0.28 | -0.06 |
| 124 | 38 | 19 | -2 | -0.39 | -0.26 | -0.31 |
| 131 | 43 | 18 | -3 | -0.29 | -0.16 | -0.61 |
| 137 | 45 | 17 | -3 | -0.19 | -0.08 | -0.78 |
| 143 | 46 | 15 | -3 | -0.11 | -0.16 | -0.94 |
| 149 | 46.5 | 11.5 | -2 | -0.04 | -0.30 | -1.06 |

From 155 to 254 the torso breathes every 6-8 frames:

- turn 45.5 down to 37;
- lean between 6 and 13.5;
- centre at x 0.00, z -1.07 to -1.09, and y alternating between about -0.21 and -0.29.

**Right arm** (forward, out, round, slide):

| Frame | Forward | Out | Round | Slide |
|---|---|---|---|---|
| 0 | stance | | | |
| 5 | 150 | 14 | 0 | |
| 10 | 166 | 16 | 0 | |
| 14 | 150 | 22 | 0 | |
| 18 | 118 | 26 | 0 | |
| 34 | 94 | 44 | 0 | |
| 37 | 94 | 44 | 0 | |
| 40 | 94 | 45 | 0 | |
| 42 | 94.5 | 44.5 | 0 | |
| 43 | 97.25 | 36 | 0 | z -0.05 |
| 44 | 98.75 | 24 | 0 | z -0.12 |
| 45 | 100.5 | 11 | 0 | z -0.22 |
| 46 | 102.5 | 0 | 0 | z -0.30 |
| 47 | 109.5 | -15 | 0 | z -0.35 |

From 48 to 119 the arm is solved from the pinned hand. See `keys_out.txt`; the forward stays 105.4-113, the out -15 to +8.5. From 124 to 247 it is aimed at the flight: forward 121 rising to 137.5 and back to 119.5, out 31.5-39.5. At 254 it is forward 60, out 14.

**Left arm** (forward, out):

| Frame | Forward | Out |
|---|---|---|
| 0 | stance | |
| 6 | 140 | -10 |
| 12 | 128 | 8 |
| 18 | 110 | 40 |
| 34 | 54 | 0 |
| 38 | 55 | 1 |
| 41 | 56 | 1 |
| 44 | 60 | 2 |
| 47 | 72 | 4 |
| 49 | 84 | 5 |
| 53 | 92 | 5 |
| 57 | 91 | 5 |
| 63 | 89 | 6 |
| 70 | 92 | 5 |
| 76 | 90 | 6 |
| 82 | 93 | 5 |
| 88 | 92 | 5 |
| 98 | 97 | 4 |
| 101 | 92 | 12 |
| 103 | 10 | 30 |
| 105 | -60 | 26 |
| 108 | -70 | 30 |
| 113 | -56 | 22 |
| 119 | -40 | 20 |
| 128 | -50 | 5 |
| 143 | -60 | 4 |

From 152 to 254 it swings between -53 and -62 (out 4-6), ending at -48 at 254.

**Head** (turn, nod, tip against the chest), solved with the eyes level:

| Frame | Turn | Nod | Tip |
|---|---|---|---|
| 37 | 61.3 | 20.2 | -5.2 |
| 41 | 61.3 | 20.1 | -4.8 |
| 43 | 45.8 | 18.4 | -5.4 |
| 45 | 13.8 | 13.0 | -2.6 |
| 47 | -29.2 | 11.5 | 7.4 |
| 52 | -39.9 | 11.6 | 11.2 |

The press keys strain between -38 and -44.6, nodding 10-15. The rest are in `keys_out.txt`.

**Feet** (frames, x, z, heading in degrees with + = toes to his left):

| Foot | Frames | x | z | Heading |
|---|---|---|---|---|
| Right | 0-18 | 0.70 | 0.75 | -13 |
| Right | 33-127 | 0.57 | 0.29 | -95 |
| Right | 148 to end | 0.88 | -1.55 | -17 |
| Left | 0-18 | -0.60 | -0.90 | -14 |
| Left | 33 to end | -0.89 | -0.56 | -24 |

The swing lift is capped at 0.30, and the leg share is 0.7.
