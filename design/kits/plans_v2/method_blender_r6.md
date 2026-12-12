# The Blender method for this project's R6 clips, written once for the four mobility moves (2026-12-07, for the owner's review)

**What this is.** A method, not a move. It says how every Q mobility clip (the Inferno's Jet Dash `InfT`, the Beast's
Claw Drag pair `BstT`, the Dragon's Wingbeat `DrgT`, the Trickster's Roll `TrkT`) is to be keyed in Blender the way the
owner asked: "make animations in Blender and use it fully, not just plain keys: f-curves and their handles, IK and foot
locking (constraints), NLA layers, motion paths, onion skin (Grease Pencil or ghosting) and curve cleanup ... never compute
a body from formulas or type it as a stream of numbers ... scripts may only read and measure what was keyed." It was
written because the Jet Dash's fifth attempt was restarted by the independent review, and one of its findings (number 7)
was the method itself: `animations/hand/jet_dash_blender.py` built the clip from an empty scene out of typed poses, a
Python leg solver, handles set by rule, an overlap table and a formula "life" loop.

The owner's newest rule (2026-12-07, universal) is "focus 90% of our power on planning and the rest can do execution once
we have planned to perfection. our plans must be ambitious to the highest degree, no cut corners." So this method tries to
leave nothing for the person executing it to guess: every rig part, every switch, every tool, every check and its pass
value, and every piece of tooling that does not exist yet.

**What it is based on.** Read for this method:
- the review: `design/kits/plans_v2/research/jet_dash_J5_review.md` (all ten findings, finding 7 in full);
- the move plan: `design/kits/ringout_mobility_anims_v1.md` sections 0, 1, 2, 6, 7, 8;
- the project's rig and helpers: `animations/hand/r6_rig.py`, `hand_actions.py`, `build_rig.py`, `motion_checks.py`,
  `onion.py`, `paths.py`, `blender_moves.py`, `jet_dash_blender.py`, `jet_dash_film.py`;
- the other Blender work in the repo (read only): `animations/hand/tempest_round_blender.py`,
  `tempest_stance_blender.py`, `tempest_stance_tkd.py`, `flashover_attacker.py`, and
  `study/masterclass/tools/bruiser_blender.py`, `bruiser_up_blender.py`, `bruiser_up20_setup.py`, `moon_blender.py`;
- how clips reach the game: `lune/export_hand_rbxm.luau`, `animations/upload_clips.py`, `src/shared/Core/QClip.luau`,
  `src/shared/Core/QShape.luau`, the `free` wiring in `src/client/Controllers/AnimController.luau`, the run in
  `SpecialController.luau`, the camera's widening in `FxController.luau` and `CombatConfig.luau` (`Combust`, `Camera`);
- the check tools: `gold/anim/knees.py`, `leg_timing.py`, `smooth.py`, `gold/tools/r6_clips.py`, and in
  `study/masterclass/tools/`: `bodycheck.py`, `blendclip.py`, `wobble.py`, `flowcheck.py`, `bodystats.py`, `leg_room.py`,
  `legs_in_game.py`, `turns.py`, `pin.py`, `flowcopy.py`;
- the vault (LihFolk Vault V2): `08 Animation/06 Pipelines and Tooling/Blender Mastery 1 - Haymaker R6 Animation
  Pipeline, Taste and Self-Checks.md`; `14 3D Modeling/Blender Mastery 0 - Start Here and Rules for Driving Blender.md`
  (sections 2, 2b, 3); `08 Animation/03 Authoring/How a Pro R6 Body Moves - Rebuilt From Downloads.md`;
  `08 Animation/03 Authoring/Pro Motion Measured - The Stroke, Follow-Through and Real Easing.md`;
  `08 Animation/03 Authoring/Roblox Animation Guide 8 - A Model of Flow, and What We Do Not Know.md` (its summary);
  `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md` ("Dash"); `56 Field Notes/R6 Leg Poses - Rotate on the
  Hip and Plant Every Frame.md` (all of it, including the Bruiser uppercut lessons 16 to 19); `56 Field Notes/Posing R6
  From Reference Stills - Match the Camera and the Stride Line.md`; `56 Field Notes/Robotic Animation - Act the Character,
  Do Not Tune the Path.md`; `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md` (its last
  two sections, the lessons from this piece); `56 Field Notes/Repeat Mistakes Checklist.md` ("Every piece",
  "Animation"); `08 Animation/06 Pipelines and Tooling/Blender Mastery 2 - Haymaker Cutscene Camera Pipeline, Taste and
  Self-Checks.md` (its section 2, the camera conventions verified in 5.2.3, used in section 14 here);
  `56 Field Notes/Session Review - Cross Burn remake and Moonburst (2026-12-06).md` (the body that "snapped mid-flight"
  from "old keys left after re-keying", and its rebuild rule "bodies keyed in Blender with pinned feet").

**What was verified, and how.** Every Blender name in this document was checked in Blender 5.2.3 LTS itself
(`C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`), headless, by six probe scripts that also built and
tested the rig proposed here on the project's own `r6_rig.py`. They and their results are kept in
`C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\blender_method\` (`probe.py` to
`probe6.py`, `probe.json` to `probe6.json`; probe 6 tested the plant switches as edits and Blender's own IK solver on
a one-bone leg). The scratch folder can be cleared by a reboot: `q_rig_proofs.py` (section 15) turns these probes into a
repo file before any key is set. Results quoted below are marked **(probe)**. Numbers read from files are
marked **(measured)**, the vault's **(vault)**, the owner's words **(owner)**, and my own choices **(mine)**. Nothing here
was played in Studio. Studio is not needed for any of it except the two measurements named in section 14.

**Where older notes disagree with this method, and which I follow.**
- `Blender Mastery 1`, section 2, allows pose helpers (`ArmPlacer`, `lock_feet`, the `Feet` solver that bisects the hip
  tilt on every frame) and calls rig IK controls "an option if hand-posing gets slow". The owner's universal rule of
  2026-12-06 and the Bruiser uppercut lessons (attempts 16 to 18 in the R6 Leg Poses note: "When an animation fails,
  don't write a new solver") replaced that. Here IK controls are the default and no per-frame solver is allowed.
- The `Repeat Mistakes Checklist` still says "keyed in Eclipse" (line 24) and "The body started from one real clip,
  re-timed" (line 30). Both are superseded by the 2026-12-06 rules (Eclipse dropped; "learn r6 principles so that we can
  make our own just from looking at a video"). The reviewer should read those lines as "keyed in Blender" and "posed from
  the reference by eye, using the written R6 principles".
- The move plan (section 0) says the clips reach the game through `animations/export_hand_clips.py`, and that foot locking
  uses "Child Of / IK constraints". In fact `InfT` went through `animations/hand/blender_moves.py` ->
  `src/shared/Config/KitMoves/BlenderMoves.luau` -> `lune/export_hand_rbxm.luau` -> `animations/upload_clips.py`
  (measured: `AnimAssetIds.luau` line 123). This method uses that real route. It also does not use Child Of or Blender's
  IK solver, for the reasons in section 3.1.
- The repo has two "game cameras": Blender Mastery 1's measured one (12.1 studs behind the root, 4.7 up, about 15 degrees
  down, 70 degrees vertical field of view) and the reel's (`gold/anim/reel.py`, used by `bruiser_up20_setup.py`: 9.5
  behind, 3.4 up, 2.2 to the right, 60 degrees). Mastery 1's was measured in a play test; the game uses Roblox's stock
  camera (no camera controller in `src/client/Controllers` sets an offset). I follow Mastery 1's, as one definition in one
  file (section 14).

---

## 1. What was wrong with `jet_dash_blender.py`, and what replaces each part

The review's finding 7 in its own words: the script "builds headless from an empty scene: poses typed as numbers
(pitch=67, wings(0.6, 0.34)), legs aimed at foot targets by a Python function instead of Blender IK, curve handles set by
code, the overlap made by shifting keys in code, the 'life' layer a formula loop; no IK or foot locking, no motion paths,
no onion skin, no curve cleanup". And: "J5 was made by editing J3's script, not rebuilt from the plan." Read line by line
(measured, `jet_dash_blender.py`):

- **The poses were a table of numbers.** `KEYS` (lines 199 to 247) holds every pose as `pitch`, `yaw`, `hip`, `head`
  and per-limb `("aim", direction)` or `("leg", (fx, fz), top_dz, top_dy)`. Nobody looked at a pose while choosing it;
  the numbers were edited between runs. *Replaced by:* poses set one control at a time in a saved `.blend`, each change
  looked at from the game camera and the side next to the reference frame before the next one (section 6).
- **The legs were solved by Python.** `pose()` contains a `leg()` function that computes each leg's angle from a foot
  point and a slid "knee", and for a planted foot iterates four times to put its lowest corner on the floor. That is the
  "computed body" the owner forbade, and it is also where the leg tops slid up to 1.42 studs into the torso (finding 6):
  the function let the top slide wherever the maths sent it. *Replaced by:* a constraint rig in Blender (section 3), in
  which a leg's top physically cannot slide up into the torso, a planted foot is pinned in the world by a constraint, and
  the animator moves controls.
- **No foot locking at all.** The docstring says so: "No foot controls: the feet are carried, never planted ... A foot
  locked to the floor would slide 1 to 2 studs a frame in the clip's own space." That sentence is true only because the
  script had no picture of the body travelling. *Replaced by:* a `Travel` bone that carries the whole rig along the run's
  real path, from the game's own `QShape`, so a pinned foot stays still in the world while the body moves over it, and
  the animator sees on screen exactly how many frames a foot can stay down at that speed (section 3.7).
- **Handles set by rule.** Lines 276 to 280 set every key's handles to Auto or Auto Clamped from a list of frame numbers
  (`THROUGH`). *Replaced by:* handles shaped per beat in the Graph Editor, each change looked at on the curve and on the
  spacing chart (section 7).
- **Overlap from a table.** Lines 266 to 275 slide keys by a dict (`LATE = {9: {R: -1, L: -1, RL: 1, LL: 1, "Head": 2}}`)
  that nobody judged on screen. *Replaced by:* keys slid per part in the Dope Sheet, each slide judged on the motion paths
  and the onion skin (section 8).
- **The "life" layer and the thrusts were formula loops.** Lines 292 to 327 write a judder whose size grows by
  `1 + 1.5 * (f - 11) / 20` every 3 frames, and put both thrusts on that additive layer as small pulses on a held flight
  pose. The review's finding 1 is the result: "the flight is still a held leaning pose that slides", the pushes reading as
  "the arms flapping". *Replaced by:* every push is a key pose of its own on the body layer, so the flight changes shape
  with each push; the NLA life layer is keyed by hand and carries only secondary motion, with a mute test that proves no
  beat lives on it (section 9).
- **One clip with a stop after `free`.** Frames 38 to 54 held a wall stop that played during every run's fade-out
  (finding 2), and a run cut short jumped the clip's time to frame 38 (finding 3). *Replaced by:* two endings as two
  separate actions in the same file, the run-off continuing straight on after `free`, and a preview of both hand-offs in
  Blender's NLA before anything goes to the game (section 9.4).
- **No motion paths, no onion skin, no curve cleanup.** *Replaced by:* sections 10 and 11.
- **Rebuilt by editing the last script.** *Replaced by:* a rule. A rejected clip's `.blend` is archived and never opened
  to make the next one; the next attempt starts from a fresh rig file (`q_rig.py`) and the move's plan (section 5.4).

## 2. The line between keying and scripting

The owner's rule draws a line; this method needs it sharp, because I key through scripts and the Blender connection, not
with a mouse. The test is: **the `.blend` is the only source of the motion.** If deleting the master `.blend` would lose
the animation, it was keyed. If a script could make it again from nothing, it was typed.

**What scripts may do** (each as a tool an animator would use, never as a generator of poses):
- build the rig, its controls, constraints, drivers, bone collections and colours, and prove it (section 3.10);
- bring the game's own data into the file as locked data: the kit's stance as the first and last pose, the run's travel
  from `QShape`, the clip the move hands over to (the Sprint), the camera's measured numbers (section 4);
- apply ONE edit that I chose while looking: move one control by an amount along one of its axes, turn one bone about one
  axis, set or slide one key, set one handle, flip one switch, run one Blender tool (the Breakdowner, Push, Relax, a Graph
  Editor slider, Clean Channels, Euler Filter) on chosen keys; each edit is followed by a render that I look at before the
  next (section 6);
- snap a control to where it already is under a constraint at a switch frame (Blender's "Visual Transform"), which moves
  nothing on screen;
- read and measure (positions, speeds, the checks), bake the evaluated rig to the clip format, render films and sheets.

**What scripts may not do:** hold a pose table; compute a limb or a body from angles, from a target point or from a
formula, on any frame; write values in a loop over frames (judder, pulses, noise, "life"); shift keys by a table; set
handles over a whole action by a rule; add Noise or Generator F-modifiers to body channels; rebuild the clip from an
empty scene.

Numbers still appear when I key (a control is moved "0.3 studs back", a bone is turned "12 degrees"), exactly as an
animator types `G Z 0.3` or `R X 12` in the viewport. The difference from J5 is not the absence of numbers. It is that
each number is chosen after looking at the current pose next to the reference, one at a time, and the result lives in the
file, not in a script.

---

## 3. The rig (no Studio)

### 3.1 The R6 facts that decide the rig

- **Six rigid parts.** Torso 2 x 2 x 1, head 1.2, arms and legs 1 x 2 x 1. Each part hangs off the torso by one Motor6D.
  A limb is one block: no elbow, no knee. What the owner calls the knee is the top of the leg ("the top of an R6 leg is
  the KNEE", R6 Leg Poses note).
- **A Motor6D Transform carries a translation**, so a limb can slide off its joint. That slide is the R6 animator's one
  extra freedom: the owner's "MOVE the entire leg forward using the position editor and BEND the leg backwards". The pros
  slide a leg's top 0.2 to 0.8 studs ahead of the hip when the foot is ahead of the hip (vault, How a Pro R6 Body Moves,
  section 2), walks slide it up to 1.3 (R6 Leg Poses note), and "it never slides sideways and never behind its hip". A
  slide upward into the torso is the fault the review found (finding 6).
- **The project's rig** (`r6_rig.py`) makes each bone's rest frame the joint frame, so a bone's local pose IS the Motor6D
  Transform (proved by `build_rig.py`; Mastery 1). Its bones point along the joint frame's axes: **the torso and head bones
  point along +Y of their joint frame and the four limb bones along the joint's up axis, as 0.4-stud stubs** (probe:
  limb bone directions `(0, 0, 1)` in Blender axes, i.e. up from the shoulder or hip). So a bone's tail is never the hand
  or the sole.
- **What "IK" means for a one-bone limb.** Blender's IK constraint on a one-bone chain does one thing: it turns the bone
  so its tail points at the target. On this rig that would aim the upward stub, not the limb (probe: the constraint
  exists, `KinematicConstraint` with `chain_count`, `use_tail`, `use_stretch`, `pole_target`, but the bone axes are
  wrong for it). And a rigid limb cannot bend to reach: if the target is nearer or further than the limb's length, either
  the end misses the target or the top leaves its joint. So on R6, "IK and foot locking" is three things, each a Blender
  constraint: **aim** (the limb points from its top to its end control: `DAMPED_TRACK`), **pin** (a planted end is held
  on a world spot: `COPY_TRANSFORMS` to a pin), and **reach** (the limb's length is enforced, and any mismatch shows up
  as the top leaving its socket, where it can be seen and measured: `LIMIT_DISTANCE` in `LIMITDIST_ONSURFACE` mode). The
  animator's experience is the same as with IK: move the foot control, the leg follows; plant it, and it stays in the
  world while the body moves.
- **Blender's own IK solver was tried for the aim, and it is the same aim without the roll** (probe 6). A mechanism
  bone drawn from the leg's top to its sole (2.0 long) with an `IK` constraint (`chain_count` 1, `use_tail` on,
  `use_stretch` off, target the Foot) pointed exactly where the `DAMPED_TRACK` aim points: 0.000 degrees apart at all
  five foot spots tried. But its roll about the leg's length stayed fixed while the foot turned 0, 20 and 45 degrees
  (its x axis read (1, 0, 0) at all three), where the `COPY_ROTATION` then `DAMPED_TRACK` aim turned the leg with the
  foot ((-1, 0, 0), (-0.94, -0.32, -0.11), (-0.71, -0.67, -0.24)). On a one-bone limb the IK solver only swings; it
  would need a second constraint to carry the heading, which is what the aim stack already does in one. So the rig
  keeps the aim stack, and where this document says "IK" it means that stack. If the owner wants the word `IK` on the
  constraint itself, the swap needs a second constraint after it that rolls the leg with the Foot's heading (not built
  or tested), and it must pass the same proofs (3.10) plus a roll test like probe 6's.
- **The lengths the rig uses** (probe, from `r6_rig.JOINTS`): a leg's top centre to its sole centre is 2.0 studs; the hip
  Motor6D's pivot to the sole centre is 2.06; the shoulder pivot to the hand end's centre is 1.58. The leg rig works with
  the top centre and the sole centre, as the existing leg rigs do (`bruiser_up_blender.py`, `U.pt(m, (0, 1, 0))` and
  `(0, -1, 0)`).
- **Why not Child Of.** A Child Of constraint holds one inverse matrix, so each new plant spot would need its own
  constraint and a "Set Inverse" at the right frame, a known source of pops. A pin bone keyed with constant
  interpolation (one spot per plant) is simpler and was proved (probe).
- **Why bones and not empties.** The existing leg rigs (`tempest_round_blender.py`, `bruiser_up_blender.py`) use empties
  as controls. Empties work (probe 1 and 2 proved the same mechanism with empties), but each empty carries its own
  action and its own NLA stack, and Blender's pose tools work only on pose bones: the Breakdowner, Push, Relax, Propagate,
  Copy and Paste Flipped (`pose.breakdown`, `pose.push`, `pose.relax`, `pose.propagate`, `pose.copy`, `pose.paste` with
  `flipped`). With every control a bone in the one R6 armature, one action holds the whole clip (probe 3: the plant
  switch and the travel were F-curves of the same action), the Dope Sheet shows every control together, NLA layers apply
  to the whole body at once, and the pose tools work. So every control is a bone.

### 3.2 The armature: `r6_rig.build_rig()` unchanged, plus control bones

The six deform bones are `r6_rig.py`'s, unchanged, so the bake maths and its proofs stay valid. A new setup script adds
the controls (the script is section 15's `q_rig.py`). Every rest frame below is in Roblox root space at rest (x right,
y up, z back; the character faces -z), turned into Blender's axes by `r6_rig.M` exactly as `r6_rig.py` does, so every
control's own axes are Roblox-native: a control's location channels read "right, up, back" in the part it belongs to.
All rotation channels use the rig's `ZYX` Euler order (Blender's `ZYX` is `CFrame.Angles`), except where section 16 says
otherwise.

| Bone | Parent | Rest frame | What the animator keys | Constraints and drivers |
|---|---|---|---|---|
| `Travel` | none | the HumanoidRootPart (identity), 3 studs above the floor | nothing: game data, F-curves locked | none |
| `Torso` (deform) | `Travel` | RootJoint C0, as `r6_rig` | nothing (channels locked) | `COPY_TRANSFORMS` from `MCH-TorsoJoint` |
| `Body` | `Travel` | the torso part, moved to its bottom centre (the hip line) | location, rotation | none |
| `MCH-TorsoJoint` | `Body` | RootJoint C0 | nothing | none |
| `Head` (deform) | `Torso` | as `r6_rig` | rotation (location locked) | none |
| `Right Arm`, `Left Arm` (deform) | `Torso` | as `r6_rig` | rotation; location (the shoulder slide) only inside a box | `LIMIT_LOCATION` (the box); in contact phases, see 3.5 |
| `Knee.L`, `Knee.R` | `Torso` | the torso part moved to the leg top's socket, (-0.5, -1, 0) and (0.5, -1, 0) | location z only (the forward slide) | `LIMIT_LOCATION`, local space: x and y fixed, z from -1.3 to 0 (see 3.6 for the stance's own values) |
| `Foot.L`, `Foot.R` | `Travel` | the leg part moved to its sole centre | location, rotation (the heading and the sole's tilt), and a custom property `plant` (0 or 1) | `COPY_TRANSFORMS` named `Plant` from `PIN-Foot.*`, influence driven by `plant` |
| `PIN-Foot.L`, `PIN-Foot.R` | none (the world) | as the foot | location and rotation, constant interpolation: one spot per plant | none |
| `MCH-LegTop.*` | none | the leg part moved to its top centre | nothing | `COPY_LOCATION` from `Knee.*`; `LIMIT_DISTANCE` named `Reach` to `Foot.*`, `LIMITDIST_ONSURFACE`, distance 2.0, influence driven by `plant` |
| `MCH-LegAim.*` | none | the leg part moved to its top centre | nothing | `COPY_LOCATION` from `MCH-LegTop.*`; `COPY_ROTATION` from `Foot.*`; `DAMPED_TRACK` to `Foot.*`, axis `TRACK_NEGATIVE_Y` |
| `MCH-LegJoint.*` | `MCH-LegAim.*` | the hip Motor6D's frame (leg part times C1) | nothing | none |
| `Right Leg`, `Left Leg` (deform) | `Torso` | as `r6_rig` | nothing (channels locked) | `COPY_TRANSFORMS` from `MCH-LegJoint.*` |
| `TRK-*` trackers | the deform bone of their part | points on the parts: each hand end (0, -1, 0), each sole centre, toe and heel, the head's top, the chest's top | nothing | none |

The armature object stays still in the world at the root's height; the `Travel` bone moves. The pins have no parent,
so they stay still in the world. **The bake is still relative to the HumanoidRootPart** (probe 3: with `Torso` parented to
`Travel` and `Travel` moved 6 studs, the torso's evaluated Motor6D Transform stayed exactly the identity, 0.0 on every
channel), because `r6_rig.local_transform` measures a bone against its parent, and the parent of `Torso` is now the
travelling root.

### 3.3 `Travel`: the run's real path, from the game

The game moves the HumanoidRootPart; the clip only moves the parts on it. So the root's path is not the animator's to
key. It is imported from the game's own `QShape` module, frame by frame at 60 a second, by a Lune script that requires
`src/shared/Core/QShape.luau` and the move's entry in `CombatConfig.Specials` (`Combust` and the others) and writes the
root's forward distance, height (the Wingbeat's arc, `QShape.rise`) and speed for every frame from the press: the
startup (0.08 s for the Jet Dash: the root does not move on frames 0 to 5), the shape (`QShape.pace`), the flight's
extra 0.05 s (`QClip.FlightExtra`), and the run-off at the exit speed (`ExitRun` 1.6 times the running speed, measured
79 studs a second). How that exit speed eases back to a run is not in the code's shapes; the move plan already lists it
for the Studio visit. Until it is measured, the run-off's travel is held at the exit speed and the film says so.

That data is keyed onto `Travel` (one key per frame, linear), its F-curves set to `lock = True`, in its own action on the
lowest NLA track (section 9). Nothing about it is chosen by eye. For steering tests (A and D turn the Jet Dash by up to
90 degrees a second; measured about 35 over one dash), a second travel action turns `Travel` about the vertical by the
measured amount, again from the game's numbers.

When a run ends early at a wall, the root does something the shape does not describe. The flight's distance is clipped
at the start (`SpecialController`, `clip(root.Position, dir, QShape.distance(cfg))`), so the travel follows the shape and
stops when the clipped distance is used up. What the root does on that frame (stops dead, or slides) must be read from
`MovementController`'s flight before the stop ending is keyed (no Studio). It becomes a third travel action,
`GAME_Travel_Stop`, with one variant per test cut frame (section 9.4).

### 3.4 `Body`: the hips, the lean and the turn, pivoting at the hip line

The torso's own bone turns about the torso's centre, the belly. An animator leaning a body forward wants it to tip about
the hips, or the hips swing back as the chest goes down. So the torso is driven by `Body`, a control at the hip line,
and `Torso` copies `MCH-TorsoJoint`, which sits one stud up on `Body`. Probe 2 and 3: tipping `Body` 40 degrees left the
hip line exactly where it was (0, -1, 0) while the chest's top moved forward 1.29 studs; the Motor6D then carries the
torso's translation (0.643, -0.234 in the joint frame) as a real R6 lean does. **Signs (probe):** turning `Body` about
its own X by a negative amount tips the chest forward; a positive amount leans it back. The rig proof prints this sign
table for every control (section 3.10), because the R6 Limb Angles note's lesson is "measure the sign first".

`Body` is keyed for the hips' height, forward and back, the lean, the turn and the bank. The legs then follow from the
feet and the knees. This is the reverse of J5, which typed a hip height and then solved legs to fit it.

### 3.5 Head and arms: forward kinematics, with pins only for contact

The vault is clear that arms are animated by turning joints, not by dragging hands: "Animators turn each part at its own
joint. Dragging hand positions around makes arms float, bend and change length" (How a Pro R6 Body Moves, section 3),
and "the chest throws the arm" (the owner's settled memory). So the head and both arms are keyed as rotations of their
own deform bones. The arm's location channels (the slide off the shoulder) are open only inside a `LIMIT_LOCATION` box,
because the pros slide an arm 0.5 to 0.7 studs "only on purpose" in a strike (same note). The box per kit is set at rig
setup: 0.7 studs forward and up, none sideways out of the torso, none down into it (mine, from the vault's range).

**Hand pins** are needed only where a hand must hold a spot in the world: the Claw Drag's bites and the Roll's hand plant.
They use the leg's mechanism (3.6) with the arm's own length: `Hand.*` (child of `Travel`), `PIN-Hand.*` (no parent), a
`MCH-ArmTop` held at the shoulder by `COPY_LOCATION` with a `LIMIT_DISTANCE` of 1.58 studs (the shoulder pivot to the
hand end), an aim bone whose -Y points from the pivot to the hand end (a fixed offset from the arm's part frame, computed
once at setup from `r6_rig.JOINTS`), and the arm bone taking that aim through a `COPY_TRANSFORMS` whose influence is the
hand's `plant`. With `plant` at 0 the arm is pure forward kinematics. **This arm version is not built or tested yet**; it
is the first job of the Claw Drag and must pass the same proofs as the leg (3.10) before any key is set on it.

### 3.6 Legs: foot locking, reach and the socket

This is the part J5 lacked, and it is proved (probes 1 to 3, the bone version in probe 3).

**How it is put together, in words.** Each leg has three controls the animator touches: the **Foot** (where the sole
is and which way it faces), the **Knee** (the leg's top: how far it slides forward of its socket), and the **plant**
switch on the foot. Under them, mechanism bones the animator never touches turn those into the leg:
- the Foot is carried by `Travel`, so with `plant` at 0 it moves with the body;
- with `plant` at 1 the Foot copies its world pin, so it stays still in the world while the body moves on;
- the leg's top starts where the Knee is; with `plant` at 1 it is then pulled onto the surface of a 2-stud sphere around
  the Foot (`Reach`), so the rigid leg always exactly reaches the planted foot;
- the leg is aimed from its top at the Foot (`DAMPED_TRACK`, after first taking the Foot's rotation, so the leg's roll
  about its own length follows the foot's heading and the sole never twists on its own);
- the deform leg copies the result.

**What that gives (probe 3, the bone rig, the root travelling forward while the left foot is planted):**
- the sole stayed exactly on its pin, 0.0000 studs off, on every planted frame;
- the leg stayed exactly 2.0000 studs long on every frame;
- the leg's top was pulled off its Knee by 0.022 studs when the body had moved 0.3 studs, 0.088 at 0.6, and 0.332 at
  1.2 (probe 1). That distance is the **socket error**: how far the planted leg had to leave its socket to reach. It
  is shown on screen (the Knee control and the leg's top separate), it is measured by the checks (section 13), and the
  animator removes it by posing the body, not by a solver: as the leg tilts back under a body moving forward, `Body` is
  lowered so the hip stays 2 cos(tilt) above the sole (a leg tilted 40 degrees back holds the hips 1.53 studs above the
  sole, 0.47 lower than upright). That drop IS the push-off's look: the hips sink as the rear leg drives.
- with `plant` at 0, the leg's top sat exactly on its Knee (0.0) and the foot went with the body.

**The leg's top can never slide into the torso.** The Knee's `LIMIT_LOCATION` fixes its sideways and vertical place and
lets it move only forward, up to 1.3 studs, never behind the socket (the pros' and the owner's rules above). The review's
finding 6 (a leg's top pushed 1.0 to 1.42 studs up the front of the torso) cannot be keyed on this rig. **One exception
must be handled at setup:** the kit's stance may already slide a leg's top. The Inferno stance's own Transforms (as
`jet_dash_blender.py` copied them from `InfStance` frame 0) slide the right leg 0.26 studs and the left 0.11 studs **up**,
into the torso (measured: the leg Motor6D's translation y, its up axis). The clip must start and end on the stance
exactly, so the Knee's box for that kit fixes the vertical place at the stance's own value, constant for the whole clip:
the clip never adds to it. Whether the stance itself should be fixed first is the owner's call (the review's finding 10
already lists the stance's own faults: the left foot 0.85 studs in front of its knee, the right fist 0.19 to 0.24 into
the head, the soles 0.06 to 0.08 under the floor). Until then, the first and last frames carry those faults and the
report says so.

**Knee in front, foot behind** (the owner's first leg rule) is read straight off the controls on every frame: the Knee is
the leg's top, so "the foot is never in front of it" means the Foot control, measured along the way the leg faces, is
never ahead of the Knee by more than 0.12 studs (`knees.py`'s `ALLOWED`). The readout (section 6.3) prints it per leg
while posing.

**The plant switch, and the pop it can make.** `plant` is a custom property on the Foot bone, keyed with constant
interpolation, and two drivers (type `AVERAGE` of one `SINGLE_PROP` variable, which needs no Python and evaluates
headless) set both constraints' influence from it. Probe 3 shows the trap: at the frame the switch went from 1 to 0, the
sole jumped 1.5 studs in one frame, the whole distance the body had moved since the plant began, because the carried
Foot control was still where it had been keyed before the plant. **So every switch is a three-step edit, always the
same:** on the last planted frame, snap the Foot to where it is under the pin (Blender's `pose.visual_transform_apply`,
which writes the constrained result into the channels), key it; then key `plant` 0 on the next frame. At a landing, the
reverse: key the Foot where it touches down, move the pin to that spot (a key on the pin, constant interpolation, on the
landing frame), then key `plant` 1 there. The check in section 13 measures every switch frame: no sole moves more than
its own speed over the frames either side.

**Probe 6 tested both switches as edits, and found two more rules** (the body travelling 0.3 studs a frame):
- *Lift-off.* `pose.visual_transform_apply` runs headless (result `FINISHED`). With the snap, the sole's step on the
  release frame was 0.57 studs against 0.34 on the frames after it; without the snap, 1.16. The rest of the 0.57 is the
  socket error being let go: when `plant` drops to 0, `Reach` lets go too, and the leg's top springs back onto its Knee,
  carrying the sole with it. In the probe the body had travelled 1.2 studs over the planted foot without the hips being
  lowered, so the socket error on the last planted frame was about 0.33 (probe 1's figure at 1.2), and the pop was about
  that. **Rule: the socket error on the last planted frame must be under 0.05 studs (mine), which the animator gets by
  posing `Body` (and the Knee) on that frame before the release, never by a solver.** The readout prints it on every
  planted frame, in red on a last planted frame.
- *Landing.* With the carried Foot control 0.4 studs nearer the knee than the leg's length (the sole is always 2.0 from
  the leg's top, so a carried Foot control is only the leg's aim and need not sit on the sole), keying `plant` 1 with the
  pin on the control made the leg's top jump 0.5 studs on the landing frame against 0.3 either side, and the sole land
  0.4 off where it was heading. **Rule: on the landing frame, with `plant` still 0, the Foot control is first snapped
  onto the evaluated sole (its pose matrix set to the `TRK-Sole` tracker's, the same as Blender's Snap Selection to
  Active), keyed, the pin put on that same spot, and only then `plant` 1 keyed.** Done that way the steps were 0.3, 0.3,
  0.3 through the landing and the Foot control sat 0.000 from the sole. The readout prints the **reach gap** (the
  carried Foot control's distance from the sole) so a landing is never keyed on a gap.

The edit tool (5.2) has these two as single commands, `lift Foot.L` and `land Foot.L`, each doing exactly the steps
above on the current frame and nothing else, then printing the switch frame's steps.

**Floor.** The planted pin is on the floor by placing it there (its height 0). A carried foot can still dip a corner
below the floor when it tilts; that is measured on every frame (section 13) and fixed by posing, not by a `FLOOR`
constraint, because a constraint that pushed the foot up would silently change the leg's angle.

### 3.7 What the speeds allow: how long a foot or a hand can stay planted

This is the reason the `Travel` bone matters so much for these four moves. A planted end stays still in the world while
the body moves over it, and a rigid R6 limb can only sweep so far before it would have to leave its socket. Taking a
usable sweep of about 1.6 studs for a leg (from 0.3 in front of its hip to 1.3 behind, with the hips dropping as above)
(mine, to be read exactly off the rig):

| Moment | Body speed | Studs a frame | Frames a pin can hold |
|---|---|---|---|
| Jet Dash, set-off push (frame 5 on) | 50 studs/s | 0.83 | about 2 |
| Jet Dash, run-off strides | about 80 | 1.33 | about 1 |
| Wingbeat, take-off | 90 forward | 1.5 | about 1 |
| Roll, the hand on the floor | about 110 to 135 | 1.8 to 2.25 | under 1 |
| Claw Drag, a bite's surge | 148 | 2.47 | under 1 |

So at these speeds nothing stays planted for long once the body moves. The contact beats that read as weight are the
ones while the root is still (the 3 to 6 startup frames), the first one or two frames of a push, and the landings after
a stop. In flight the legs are carried. This has consequences for the moves' own plans, which this method does not
decide but flags:
- the Jet Dash plan's acceptance line "the first stride landing on the floor and not sliding" can only mean a touch of
  about one frame at 80 studs a second;
- the Claw Drag plan's "the right claws rake back along the floor under the chest" over frames 6 to 9 means, in the
  world, the claws sliding forward about 5 studs across the floor in 3 frames: it will read as a drag, not a bite that
  holds. The Claw Drag's plan must choose between a one-frame bite and a claw that drags.

### 3.8 Trackers

The deform bones' heads are joints, not the hands or the soles, and motion paths and checks need the ends. So each part
gets tracker bones (`TRK-Hand.R`, `TRK-Hand.L`, `TRK-Sole.L`, `TRK-Toe.L`, `TRK-Heel.L` and the right leg's three,
`TRK-HeadTop`, `TRK-ChestTop`), children of their deform bone, placed on the part. Probe 3 calculated a motion path on
`TRK-Sole.L` headless: on the planted frames 0 to 6 the path was one point, (0.5, 0, 0); at frame 12 it was 6 studs on.

### 3.9 Dressing the rig so a person can read it

- Bone collections (`armature.collections.new`, `assign`): `Controls` (Body, Head, arms, Knees, Feet, Hands; visible),
  `Pins` (visible, drawn differently), `Mechanism` (hidden), `Deform` (hidden while posing, the mesh shows the body),
  `Trackers` (hidden), `Game` (`Travel`; visible, not selectable).
- Colours (`pose_bone.color.palette`, theme sets `THEME01` and on): left controls blue, right controls orange (matching
  `r6_rig.py`'s body colours), Body yellow, pins grey.
- Custom shapes (`pose_bone.custom_shape` and its scale and offset): a circle under each sole for the Foot, a small sphere
  for the Knee, a box round the hips for Body, crosses for the pins. The armature drawn as `STICK` behind the body
  (`r6_rig.py` already sets `show_in_front` and `STICK`).
- Locks (`pose_bone.lock_location`, `lock_rotation`, `lock_scale`): every channel nobody should key is locked, so a stray
  edit cannot key it (deform legs and torso, the mechanism, the Knee's x and y, every scale).
- Each control has a short custom-property note in plain words ("Body: X negative tips the chest forward"), written by the
  proof script from the measured sign table.

### 3.10 The rig's proofs, run before any key

1. `animations/hand/build_rig.py` (exists): its three proofs of the R6 maths (rest frames, forward maths over 91 poses,
   round trips). "Never key on an unproved rig" (Mastery 1).
2. A new proof script (section 15, `q_rig_proofs.py`) that builds the control rig in an empty file and asserts, exiting 1
   on any failure (`--python-exit-code 1`):
   - the torso's Transform stays relative to the HumanoidRootPart while `Travel` moves (probe 3: 0.0);
   - a planted sole stays on its pin while the root travels 0.3, 0.6 and 1.2 studs (probe: 0.0);
   - every leg is exactly 2.0 studs long on every frame (probe: 2.0000);
   - with `plant` 0 the leg's top sits on its Knee (probe: 0.0);
   - the Knee cannot be keyed up, down or sideways, or behind its socket (set it there; read it back);
   - tipping `Body` leaves the hip line where it was (probe: 0, -1, 0);
   - a bake read back onto a plain `r6_rig` puts the sole back on the pin (probe 1: 0.0);
   - `lift` with the socket error under 0.05 gives a release-frame sole step no larger than the run's own step plus
     0.05; `land` gives a landing-frame leg-top step equal to the run's step and a reach gap of 0.000 (probe 6);
   - the leg's roll follows the Foot's heading at 0, 20 and 45 degrees (probe 6);
   - the arm pins, once built (3.5), pass the same proofs with their 1.58-stud reach;
   - it prints the sign table: for each control and each axis, which way a positive move sends the hand, the sole, the
     chest's top, in plain words.

---

## 4. The game's data in the file (no Studio, except the camera)

Each of these is reading, not keying. Each lands in the file locked.

- **The kit's stance, as the first and last pose.** The clip must start and end on the stance exactly, or the game shows
  a snap (Repeat Mistakes Checklist: "the first and last poses match the clips before and after it"). The stance's
  Transforms are read from the kit's clip module (for the Inferno, `InfStance` frame 0, as `jet_dash_blender.py` already
  copied them). Because the torso and legs are now driven by controls, the stance cannot be keyed straight onto the
  deform bones. Instead: a second, plain `r6_rig` is posed with the stance (`r6_rig.set_pose`), and each control is
  snapped onto it (Body onto the stance's hip line, each Foot onto the stance's sole, each Knee onto the stance's leg
  top, the head and arms copied as rotations with `hand_actions.key_values`, which writes each rotation as the nearest
  equivalent so no Euler channel jumps a turn), then keyed on the first and last frame. A check then compares the
  evaluated rig with the stance on both frames: every joint within 0.5 degrees and 0.01 studs (Mastery 1's start-and-end
  check).
- **The travel**, from `QShape` (3.3).
- **The markers.** The beats that come from the code are timeline markers (`scene.timeline_markers.new`), placed from the
  same Lune output: `go` (the startup's end, the set-off: frame 5 for the Jet Dash), the shape's end (frame 30.2), the
  flight's end (frame 33.2), and whatever else the move's plan names (the Claw Drag's three bite frames, the Wingbeat's
  arc top). The clip's own markers that the game reads (`strike`, `free`, the carry loop's `loop_start` and `loop_end`,
  the Wingbeat's `fall`) are pose markers on the clip's action (`action.pose_markers.new`), so they travel with the
  action into the bake (section 12) instead of being typed into `blender_moves.py`'s `MOVES` dict as they are today.
- **The clip the move hands over to.** For the Jet Dash's run-off, the Sprint (`src/shared/Config/AnimClips.luau`,
  `Sprint`), read the way `jet_dash_film.py` already reads it and keyed every frame onto the six deform bones in an
  action of its own, `GAME_Sprint`, used only on a preview track (section 9). The game plays it at its top stride, 1.8
  times (as `jet_dash_film.py` measured), which on the NLA strip is `scale` 1/1.8, about 0.556, with `repeat` set so it
  covers the film. For stop previews, the kit's stance loop (`InfStance`) is imported the same way as `GAME_Stance`.
- **The camera.** The game camera's place is Mastery 1's measurement (12.1 studs behind the root, 4.7 up, looking about
  15 degrees down, 70 degrees vertical: `sensor_fit` `VERTICAL`). During a Q move the view also widens: the move's own
  push-in (`FxController:MoveFov`: `FovPerSpeed` 0.06 per stud a second above running, for the Jet Dash) on top of the
  speed widening (`MoveController`, `CombatConfig.Camera`: from 35 to 100 studs a second, up to 16 degrees, eased at 6 a
  second). The speed widening is computed in a client controller, not in a shared module Lune can run, so the honest
  source is a measurement: in the move plan's Studio visit, record the camera's field of view and its offset from the
  root on every frame of a Jet Dash, and import that as the film camera's keys. **Studio.** Until then the film uses
  Mastery 1's fixed camera and says on screen that the push-in and any follow lag are missing (the review could not check
  them either).

---

## 5. The file, its versions, and where the keying happens

### 5.1 One master file per clip family

- `animations/hand/q/<Clip>_v###.blend`: the master, one per move (`InfT_v001.blend` and on). A new version is saved
  after every edit session (`bpy.ops.wm.save_as_mainfile`; the `copy` option writes a checkpoint without changing the
  open file's path, probe 5). Versions are never edited after they are saved; the newest is the master.
- `animations/hand/q/<Clip>_journal.md`: the posing journal. One line per edit: the frame, the control, the change, why
  (what the reference showed, what the render showed), and the render file it produced. It is the audit trail the
  reviewer reads. It is not a recipe: it does not hold whole poses and no script reads it.
- In the file: collections `Rig` (the armature and `R6_Body`), `Game` (the floor of 4-stud tiles in the arena's colour,
  the cameras that copy the game's), `Reference` (the reference camera and its background), `Look` (the onion skin and
  ghost objects, section 10). Scene at 60 frames a second (`r6_rig.FPS`), frame 0 the press, the end at the clip's last
  frame. One Blender unit is one stud.
- Several clips live in the one file as separate actions on the one armature: the main clip and each other ending (the
  Jet Dash's `InfT` and `InfTStop`; the Wingbeat's falling ending; the Claw Drag's two bodies and its carry loop; the
  Roll's forward and backward versions). Each is baked to its own clip.

### 5.2 Headless edits on the saved file (the default)

The owner's Blender window may be in use, and several sessions run at once, so the default place to key is the saved
master, edited by a small tool (section 15, `q_edit.py`). One run of it:
1. opens the newest version headless (`blender.exe -b <file> --python-exit-code 1 --python q_edit.py -- <edits>`);
2. applies the edits given on its command line, in a small fixed vocabulary that mirrors the viewport: `frame 12`,
   `move Foot.L z -0.3`, `turn "Right Arm" x 12`, `key Foot.L`, `lift Foot.L`, `land Foot.L` (3.6), `slide "Left Arm"
   9 +1` (slide one part's key at frame 9 by one frame), `handle Body rot_x 9 right type ALIGNED`, `breakdown Head 0.3`
   (the Breakdowner between the neighbouring keys), `type 9 EXTREME`;
3. saves the next version;
4. renders the frame from the game camera, the side and the front, next to the reference frame for that beat, as one
   sheet, and prints the readout (6.3);
5. appends the journal line.

The vocabulary has no "pose" command: there is no way to set a whole pose in one go.

### 5.3 The owner's live Blender window (only with the owner's word)

The Blender connection's tools act inside whatever file is open in the owner's Blender. Keying there lets the owner
watch, and gives real viewport screenshots of the Graph Editor and the motion paths. It is used only when the owner has
the master open themselves or says to open it. The rules from Blender Mastery 0, section 3: never reset, wipe or open
another file in that window; work only on the master's own objects; checkpoint before each session
(`save_as_mainfile(copy=True)`); return numbers from every call; look with `get_screenshot_of_area_as_image` and
`render_viewport_to_path`. The same edit functions as `q_edit.py` are run through `execute_blender_code`, one edit per
call, and the same journal line is written.

### 5.4 A rejected attempt is archived, never edited

When the reviewer or the owner rejects a clip, its last version is moved to `animations/hand/q/rejected/` with one line
in the journal on why it failed as a whole (the owner's restart rule). The next attempt starts from a fresh rig file made
by `q_rig.py`, with the stance and the game data imported again, and is posed from the move's plan and the reference. The
old file may be opened to measure what went wrong, never to copy keys from.

---

## 6. Posing a beat

### 6.1 Before the first key of a move

- The move's plan is agreed and names its beats with their frames (from the shape) and the reference for each beat.
- The Blender tool that will make it is named in the plan (the owner's art rule: "Before making any art, name the
  Blender tool that will make it"): for these clips, the `q_rig.py` rig in a saved master, keyed through `q_edit.py`
  headless or the Blender connection live (5.2, 5.3).
- The vault's `56 Field Notes` are searched for `Session Review` notes on the same kind of piece and their checklists
  followed (the owner's session-review rule). For Blender-keyed bodies today that is the Cross Burn and Moonburst review:
  its body "snapped mid-flight" because "old keys left after re-keying, and IK keys built on them", and its fix was
  "delete or overwrite every old frame ... sample every frame". Here that means: a re-keyed beat has its old keys on
  every channel of every control in that range deleted first (Dope Sheet, select the range, delete), and the bake is
  checked every frame (`bodycheck.py` jumps), never only at the keys.
- The acting sentence is written (Robotic Animation note: "Before any key, write the actor"), and for every beat one line
  per part says what that part DOES in it, legs included (the Bruiser attempt 16 lesson: "Before keying, write one line
  per beat on what each leg does").
- The reference is in the file. For a reference that has a camera we can match (a Roblox clip filmed from behind or the
  side), its frames are the reference camera's background: an image sequence loaded as an image with source `SEQUENCE`,
  set on `camera.background_images` (properties `source` `IMAGE`, `image`, `image_user` with `frame_start`,
  `frame_offset`, `frame_duration`, and `alpha`, all verified), offset so the reference's set-off lands on our set-off
  frame. The camera is matched first, as the Posing R6 From Reference Stills note says ("render from the stills' camera
  first"; its solved-camera method: a 70 degree vertical lens, the pitch from the horizon, the distance from R6 part
  sizes). For references with no matching camera (anime footage, like the Jet Dash's Bakugo and Jinwoo references), the
  comparison is a side-by-side sheet: the reference frame beside our render from the nearest view.

### 6.2 The order of controls within one pose

From the centre outward, because "in an action, motion travels from the body's centre outward (hips, torso, arm,
weapon)" (vault, Guide 8):
1. `Travel` is given (it is the game's).
2. **Feet**: which are planted on this frame (the `plant` switches and pins), and where the carried ones are.
3. **Body**: the hips' height and place, then the lean, the turn and the bank. With planted feet, watch the socket error
   and the knee readout while moving it: lower or move the hips until the planted legs sit in their sockets.
4. **Knees**: the forward slide of each leg's top, so each knee is ahead of its foot.
5. **Head**: where the eyes aim.
6. **Arms**: turned at the shoulder, chest first in mind ("the chest throws the arm"), then a slide only on purpose.
7. **Hands**: pins, only where a hand holds a spot.

Every touched control gets a key on all of its open channels (`keyframe_insert` on location and rotation, or
`anim.keyframe_insert`), never one channel alone: a part keyed on some channels and not others is how stale keys appear
(Repeat Mistakes Checklist: "No stale keys").

### 6.3 What I look at after every edit

- **The sheet** from 5.2: the game camera, the side and the front, beside the reference frame.
- **The readout**, printed by the edit tool (reading only): per leg, the knee's lead over the foot along the leg's facing
  (must be 0 or more, and the foot never more than 0.12 ahead), the socket error (planted legs: target 0, never above
  0.10 studs, and under 0.05 on a last planted frame, mine, 3.6), the reach gap of a carried foot (3.6), the sole's
  lowest corner above the floor (never below -0.01, Mastery 1), the `plant` state; per arm,
  the slide off the shoulder; the deepest overlap of any two parts (arm and arm, arm and leg, leg and leg, arm and head,
  the lower limb against the torso), in studs.
- **The flight's shape against the last extreme** (for travel beats): how far each part's end has moved in the root's
  space since the previous extreme. The review measured J5's flight as a held shape: for 22 frames the torso's top and
  the head moved under 0.33 studs while the body sped from 68 to 140 studs a second. Every push in a flight must change
  the silhouette; the move's plan sets how much (it is a design number), and the readout prints it.

### 6.4 Blocking

Key poses are set in `CONSTANT` interpolation first (Mastery 1, step 3), with keyframe types that say what each key is
(`Keyframe.type`, verified: `KEYFRAME`, `BREAKDOWN`, `MOVING_HOLD`, `EXTREME`, `JITTER`, `GENERATED`): `EXTREME` for a
push's or a throw's furthest pose, `BREAKDOWN` for the pose that decides the arc between two extremes, `KEYFRAME` for
contacts and passing poses. About 6 poses a second per joint rebuild a whole pro performance to within 0.2 studs (vault,
How a Pro R6 Body Moves), so a 0.9-second clip has roughly 5 or 6 keys per control, not one key per frame.

The blocking is judged as a pose sheet of every key (game camera, side, front, the reference above each) before any
spline. The blocking checks: the beats sit on the shape's markers; each push is its own extreme with a visibly different
silhouette; the start and end are the stance; the planted feet and their switches are where the plan says; the plan's
own beat checks (for the Jet Dash: the hands behind the hips before the body moves, the review's finding 8).

**Breakdowns** between two key poses are made with Blender's Breakdowner, not typed: `pose.breakdown` with a `factor`
(how far toward the next pose) on the chosen bones, then nudged by eye. Probe 4: run with `prev_frame` and `next_frame`
given, a factor of 0.8 between a head at 0 and 30 degrees gave exactly 24.0; **run without them, headless, it gave 0.67,
wrong**. So the edit tool always passes the neighbouring key frames. Push and Relax (`pose.push`, `pose.relax`) take the
same arguments and get the same treatment.

---

## 7. Splining: f-curves and handles, beat by beat

After the blocking passes, the keys go to `BEZIER`. From then on each beat's curves are shaped on purpose. Handle types
(verified): `AUTO_CLAMPED` (never overshoots a key: the default, right for settles and holds), `AUTO` (smooth, may
overshoot: right where the motion runs through a key), `ALIGNED` (the two handles stay in line so the curve stays smooth,
but their lengths are free: the animator's main tool), `VECTOR` (points at the neighbouring key: a sharp corner, only for
a deliberate snap), `FREE` (broken handles: a corner on purpose, rare). Easing per key (`easing` `EASE_IN`,
`EASE_OUT`, `EASE_IN_OUT`) applies to the non-Bezier interpolations; on Bezier keys the handles are the easing.

What each kind of beat asks of the curve, with the vault's numbers as starting values (the move's plan may say otherwise):
- **A coil or wind-up (anticipation).** The curve eases into the coil's extreme: the incoming handle long and flat
  (`AUTO_CLAMPED` or `ALIGNED` flat), so the body settles into the load. It is short in these moves (3 to 6 startup
  frames), so the ease is a frame or two, not a stop.
- **A push or a snap.** The speed peaks ON the push frame (the strike rule: "arriving at full speed: peak speed on the
  contact frame, never easing in", Mastery 1). The coil key's outgoing handle is short; the push extreme's incoming
  handle is steep. The pros' stroke shape: "about 4 frames in, 2.5 frames out, and the last 20% of the distance spread
  over a 10-frame tail" (vault, Pro Motion Measured), and two frames after the peak the pros are still at 26 to 71% of
  their top speed where our old clips were at 3%. So after a push, the curve must not stop dead.
- **An overshoot and settle.** The vault's dash reference: "an extra key at 0.045 s (upper body pushed 45% further) and a
  settle at 0.255 s that goes 18% past upright before returning. That small overshoot made the dash read as momentum
  rather than a slide" (Timing Spacing and Frame Charts, "Dash"). In Blender the overshoot is either its own `EXTREME`
  key past the travel pose with `AUTO` handles, or the travel key given `AUTO` (unclamped) handles so the curve sails
  past it. The settle back is `ALIGNED` and long.
- **A flight that changes shape with each push** (the review's finding 1). Each push in a flight is an extreme and its
  recoil, on the body layer, each part with its own frames (section 8). Between pushes the curve is never flat: the
  recoil of one push runs into the load of the next.
- **A plant (a contact or a landing).** The planted foot needs no curve: the pin holds it. What matters is that the
  carried foot's curve arrives at the pin's spot ON the contact frame with the speed the run has (the snap rule in 3.6),
  and that `Body` takes the weight over the following frames (a landing compresses 2 to 4 frames and recovers in 4 to 8,
  vault, Timing Spacing "Jump and landing").
- **A hand-off to another clip** (the Jet Dash's `free`). The game fades the clip out over 0.2 s while it keeps playing
  (`AnimController` `FREE_FADE`, finding 2). So the frames after `free` must continue the motion that is handed over,
  at the speed it has: `AUTO` handles through `free`, at least 12 more frames of the run-off, no settle.

**How a curve is shaped without a mouse.** Headless, a handle is set through the keyframe's own properties
(`handle_left_type`, `handle_right_type`, `handle_left`, `handle_right`), which is what dragging it in the Graph Editor
does, followed by `fcurve.update()` (Blender Mastery 0: without it, bulk-written handles sit at (0, 0) and the curve
evaluates to nonsense). In the live window, the Graph Editor's own tools do the same with a factor: `graph.ease`
(factor, sharpness), `graph.blend_to_ease`, `graph.match_slope`, `graph.push_pull`, `graph.blend_offset`,
`graph.scale_average`, `graph.shear`, `graph.breakdown`, `graph.blend_to_neighbor`, `graph.time_offset` (all verified
present in 5.2; they need a Graph Editor area, so they are live-window tools, not headless ones).

**What I look at after each curve change:** the channel's curve (a screenshot of the Graph Editor live; headless, a plot
of the sampled channel, which is reading), the spacing chart of each part's end (studs a frame, frame by frame: "the
numbers behind 'snappy', 'floaty' and 'stiff'", Mastery 0), and, once per move, the **beats against the shape**: the
shape's speed from the `Travel` import drawn under the clip's extremes, so that every push sits on a rise in speed and
every float on a fall (the move plan, section 1, check 5). Curves are tested every frame, never only at the midpoint
between keys ("a check at the midpoint cannot tell linear from eased motion", Mastery 0).

---

## 8. Overlap: offsetting each part's keys

A body that hits every pose with every part on the same frame reads as a block (the Flashover build 6 lesson in
`flashover_attacker.py`: "one pose table keyed every part on the same frames, so the body snapped as one block"). The
parts must take turns.

**The principle, from the vault.** In an action the motion goes from the centre outward: hips, torso, arm, hand. In a
reaction it goes from the struck point inward (Guide 8). So for each beat the move's plan says which part leads and which
lag, and why: in a push by the hands (the Jet Dash) the hands fire first and the body is the reaction, so the hands lead
and the chest, the head and the legs follow; in a claw bite the claw lands and the body is pulled after it; in the
Wingbeat's downstroke the chest leads the arms.

**How it is done.** In the Dope Sheet, the keys of one part at one beat are selected and slid along time by one to three
frames (`transform.transform` with `mode` `TIME_TRANSLATE` on the selected keys, or `graph.time_offset` to slide a whole
channel). One slide per edit, judged before the next on the motion paths and the onion skin (section 10). Then the
measures: `gold/anim/smooth.py` (no stop between poses) and `study/masterclass/tools/turns.py` ("Do body parts take
turns? ... share of its travel done before / during / after the torso's turn"). The starting offsets are a design
choice for each move's plan, never a table in a script.

---

## 9. NLA layers

### 9.1 Why NLA

An action in Blender 5.2 can hold only one layer (probe 1: a second `action.layers.new` was refused, "An Action may not
have more than one layer"). So layers of animation are NLA tracks: each track plays an action, and tracks stack with a
blend type (`REPLACE`, `COMBINE`, `ADD`, `SUBTRACT`, `MULTIPLY`, verified) and an influence that can itself be keyed
(`use_animated_influence`). Because every control is a bone of the one armature (3.1), one NLA stack covers the whole
body. In Blender 5.x every strip must be pointed at its action's slot (`strip.action_slot`), as `jet_dash_blender.py`
already did.

### 9.2 The tracks, bottom to top

1. `GAME_Travel`: the travel action (3.3). Locked track (`lock`), never edited.
2. `GAME_Stance` / `GAME_Sprint`: preview only. What the game plays underneath or after the clip (9.4). Muted for the
   bake.
3. `BODY`: the clip's action (`InfT`). Every beat lives here.
4. `LIFE`: an action blended with `COMBINE`, keyed by hand: secondary motion only. Small things that make the body alive
   between beats: a hand's small give as each burst fires, the head settling a frame after the chest, the trailing foot's
   drift, the fingers-less fist turning a little. Each key is placed by hand on a frame chosen for that push, with its own
   timing; the keys come from looking at the body, never from a loop.
5. `ENDING_*`: preview only. The other endings, for hand-off tests (9.4). Muted for the bake.

Editing a strip in context (seeing the layers above and below while keying it) is Blender's tweak mode
(`nla.tweakmode_enter` with `use_upper_stack_evaluation`, verified). A layer's effect is judged by muting it
(`track.mute`) and rendering both.

### 9.3 The mute test

With `LIFE` muted, **every beat must still read**: every push, every throw, every landing. If muting `LIFE` makes a push
disappear, the push was keyed on the wrong layer. That is exactly how J5 failed (its two thrusts were small pulses on
the additive layer over a held flight). The mute test is rendered as a pair (with and without) from the game camera and
is part of the reviewer's input. The life layer's size is also bounded: it never moves a part's end more than about a
third of what the body layer moves it in the same beat (mine), so it stays secondary.

### 9.4 Endings and hand-offs: separate actions, previewed in the NLA

The review's core: "The run-off and the wall stop must be separate endings, so the stop never plays during a run", and
"no time-jump inside a clip". In the file:
- **The main clip** (`InfT`) runs from the press through the travel into the run-off. After `free` it simply goes on
  running for at least the fade's 12 frames.
- **Each other ending is its own action** (`InfTStop`; the Wingbeat's falling ending; the Roll's backward version), keyed
  on the same rig, from its own first pose. It is a separate clip in the game.

**Previewing what the game will show, before anything goes to the game:**
- *The run-off into the Sprint.* `GAME_Sprint` plays under `BODY`; from `free`, the `BODY` strip's influence is keyed
  from 1 to 0 over 12 frames (0.2 s) while it keeps playing, which is what the game does (`swing:Stop(FREE_FADE)`). The
  Sprint loops in the background in the game, so its phase at the hand-off varies; the review tested three phases and
  saw the fault in all three. So the preview is rendered at three phases (the Sprint strip started at three offsets,
  `action_frame_start`). Roblox blends a fading higher-priority track over a lower one by its weight, which an NLA
  `REPLACE` strip with animated influence imitates; whether the two match exactly is not checked (the review could not
  check it either) and is confirmed on the in-game film (section 14).
- *The wall stop.* The code must play `InfTStop` crossfaded from wherever the flight is, instead of jumping the clip's
  time to `free` (today `QClip.onRunEnd` returns `"jump"` to `free`). In Blender: `BODY` fading out from a cut frame
  while `ENDING_Stop` fades in over the same frames, over `GAME_Stance` underneath, with the stop's travel
  (`GAME_Travel_Stop`, 3.3), at four cut frames spread over the flight (for the Jet Dash, frames 10, 16, 22 and 28,
  mine), and at two fade lengths (6 and 12 frames, mine) until the code plan fixes one. The middle of a fade is an
  average of two poses (Guide 8: "the middle of a fade is an average pose that may belong to neither clip"), so the
  stop's first pose must be one the flight can blend into from any push: that is a design question for each move's plan,
  answered by these previews.
- The game code for this is not part of this method; it is listed in section 15 as a dependency, because without it the
  separate ending cannot reach the game.

---

## 10. Seeing the motion: motion paths and onion skin

### 10.1 Motion paths

Motion paths are calculated on the tracker bones (`pose.paths_calculate` with `display_type` `RANGE`, `range` `SCENE`,
`bake_location` `HEADS`; probe 3 ran it headless and read the path's points back from `pose_bone.motion_path.points`).
The settings are on `rig.pose.animation_visualization.motion_path` (verified: `type`, `range`, `frame_start`,
`frame_end`, `frame_step`, `frame_before`, `frame_after`, `show_frame_numbers`, `show_keyframe_highlight`,
`show_keyframe_numbers`, `bake_location`, `use_camera_space_bake`). Three kinds, each answering its own question:
- **World paths** (the default): is a planted end still? A planted sole's path is one point (probe 3). Does a carried
  foot skate along the floor at body speed (finding 2: "the feet sit under the hips on the floor and skate at body
  speed")?
- **Root-space paths** (`GAME_Travel` muted): the body's own arcs, without the run. Hands, head, chest top, soles. Here
  spacing is read (dots far apart: fast; bunched: slow; piled: a hold) and arcs are judged: a hand path that is a straight
  line or reverses in small zig-zags is a fault (wobble).
- **Camera paths** (`use_camera_space_bake` on, with the game camera active): "Motion path points will be baked into the
  camera space of the active camera. This means they will only look right when looking through that camera" (Blender's
  manual and API, verified). This shows the arcs as the player sees them from behind, which is where a push that is a
  shove in the side view can read as "the arms flapping up level with the shoulders" (finding 1).

Live, the paths are drawn in the viewport (the overlay's `show_motion_paths`). Headless, they are drawn as a still by a
script that reads the path points and places small dots (the method of `animations/hand/paths.py`, which already draws
"dots coloured by time, blue at the first frame through green and yellow to red at the last"), from the game camera, the
side and the front.

### 10.2 Onion skin

**Blender 5.2 has no onion skin for armatures** (probe 1: the armature has no ghost properties; `AnimViz` holds only the
motion path settings). It has two routes, and this method uses both:
- **Grease Pencil onion skin, live.** A Grease Pencil object with a Line Art modifier (`LINEART`, source the body
  `R6_Body`) draws the body's outline on every frame; `object.lineart_bake_strokes` turns those outlines into real strokes
  on each frame (probe 2, headless: strokes on all 21 frames of the test range, 21 strokes on the first). Grease Pencil's
  own onion skinning then shows the frames before and after as faded outlines in the viewport while posing (its settings,
  verified: `onion_mode`, `ghost_before_range`, `ghost_after_range`, `onion_factor`, `use_onion_fade`,
  `use_ghost_custom_colors`, `before_color`, `after_color`; the viewport overlay `show_onion_skins`). The outlines must be
  baked again after each edit (`object.lineart_clear`, then bake), so this is a live-window tool for the posing sessions.
- **Ghost renders, for the record.** See-through copies of the evaluated body every few frames, tinted by time, made with
  `bpy.data.meshes.new_from_object` on the evaluated mesh: exactly what `animations/hand/onion.py` already does from a
  bake (two views, the game camera and the true side, with the key poses drawn solid underneath). These are the sheets
  that go to the reviewer and the owner.

**What to look for in both:** the spacing between ghosts (even spacing everywhere reads mechanical; the strokes of
section 7 should show as spread ghosts at a push and bunched ones at a settle), the silhouette changing at each push, the
order in which parts move (overlap), and any part passing through another.

---

## 11. Curve cleanup

The cleanup is a pass over a list of known curve faults, each with the Blender tool that fixes it and the measure that
proves it. It is run after the splines are judged good, and again after any late change.

1. **Euler flips.** A rotation channel that jumps by a whole turn between keys makes a limb spin the long way. Prevented
   when keys are written as the nearest equivalent (`hand_actions.key_values`, which carries the last rotation per bone);
   removed live with `graph.euler_filter`. Measured: no channel changes by more than 180 degrees between neighbouring
   frames (Mastery 1's note on comparing rotations mod 360 and as matrices).
2. **Kinks.** A corner in a curve where none was meant: broken handles (`FREE`, `VECTOR`) left on a key the motion runs
   through. Fixed by `ALIGNED` or `AUTO` handles there. Measured by `gold/anim/smooth.py` (its `kinks`: "a hand, foot or
   the head turns more than 50 degrees in one frame while really moving").
3. **Unwanted overshoot.** `AUTO` handles on a key that should settle. Fixed with `AUTO_CLAMPED`. Measured on the spacing
   chart (a reversal right after a settle key).
4. **A limb rolling about its own length.** Between two keys a limb takes the shortest turn, which can roll it (the owner,
   2026-12-03: "rotating limbs"; `gold/anim/unspin.py`). The review found the left arm rolling 22 degrees in one frame
   where good clips stay under about 17 (finding 3). Fixed by keying the roll on purpose at the key poses. Measured: the
   largest roll of any limb per frame, under 17 degrees.
5. **Stale keys.** A part that jumps away from its neighbouring frames and back: an old key left behind. Measured by
   `study/masterclass/tools/bodycheck.py`'s `jumps`.
6. **Redundant keys.** Keys that change nothing. Removed live with Clean Channels (`graph.clean` or `action.clean`,
   `threshold` small); never by a script of my own that deletes keys.
7. **Dead tails.** The body creeping nearly still before the end (Mastery 1: no run of 6 or more frames with nothing
   faster than 0.12 studs a frame, outside a hold). Fixed by re-timing the settle.
8. **Switch pops.** At each `plant` switch, no sole or hand moves further in that frame than in the frames either side
   (3.6).

After the cleanup the clip is baked before and after and compared: the cleanup must not change the motion by more than
0.03 studs or 0.75 degrees anywhere (Mastery 1's limit for a thinned clip against its dense bake), unless the change was
the point.

---

## 12. Baking to the r6 clip format

A new bake tool (section 15, `q_bake.py`) replaces the bake code that every keying script carries today. It opens the
master headless, mutes every `GAME_*` and `ENDING_*` preview track, and for each clip action in the file (assigned in
turn to the `BODY` strip) evaluates every frame and reads each of the six deform bones with `r6_rig.local_transform` (the
evaluated Motor6D Transform, constraints and drivers included). Probe 3 shows this is relative to the HumanoidRootPart
even while `Travel` moves. It writes:
- `animations/hand/out/<Clip>.json`: the r6 clip format the project's tools read (`[{id, name, loop, keys: [{t, poses:
  {part: {cf: [x, y, z, r00 ... r22], style, dir}}}]}]`, the same as `jet_dash_blender.py` wrote). **The `id` and the
  `name` are both the game's clip name** (`InfT`). The review found that `knees.py` and `leg_timing.py` pick clips by
  name and `smooth.py` by id, and that a bake named after its attempt ("J5") made `knees.py ... new` check nothing and
  print a false pass. With both equal to the clip name, every tool finds it, and a check that finds 0 clips is a failure;
- `animations/hand/out/<Clip>_bodies.json`: the same frames in the layout `study/masterclass/tools/blendclip.py` reads
  (`{rig: [ {part: 16 numbers} ]}`), because `bodycheck.py` and `wobble.py` take that layout, not the clip format;
- `animations/hand/out/<Clip>_markers.json`: the clip's pose markers (`strike`, `free`, and any loop or fall markers) in
  frames, the master version it was baked from, and the date.

Then `animations/hand/blender_moves.py` (changed, section 15) writes `src/shared/Config/KitMoves/BlenderMoves.luau` from
those files, reading the markers from the bake instead of from its own `MOVES` dict, and picking the clip by its name
instead of `c["id"] == "new"`; `lune run export_hand_rbxm <Clip>` makes the `.rbxm`; `animations/upload_clips.py`
uploads it (the owner's standing permission covers uploading finished animations in Haymaker).

---

## 13. The checks, in order, with their pass values

Run on the bake (no Studio), before any film is shown. Any failure means the piece is fixed (one tiny change) or thrown
away and rebuilt (anything more), per the owner's restart rule. A tool that reports 0 clips is a failure, never a pass.

| Check | Tool | Pass |
|---|---|---|
| Knee in front, foot behind | `gold/anim/knees.py animations/hand/out/<Clip>.json <Clip>` | 0 standing frames with the foot more than 0.12 studs ahead of its leg's top; at least 1 clip found |
| Legs keep time with the torso | `gold/anim/leg_timing.py <bake> <Clip>` | inside the bank's punches' and walks' values it prints |
| No stops between poses, no kinks | `gold/anim/smooth.py <bake> <Clip>` | 0 near-stops between beats (J5 had 4); no kink |
| Flow like the pros | `study/masterclass/tools/flowcheck.py <bake>:<Clip>` | fewer than 3 misses |
| Body numbers inside the pros' range | `study/masterclass/tools/bodystats.py <bake>` | every value inside, or each outside value explained by the move's kind in the report |
| Wobble | `study/masterclass/tools/wobble.py <Clip>_bodies.json <Clip>` | no part's small reversals a second above the pros' worst tenth |
| Limbs through each other, floor, jumps, frozen | `study/masterclass/tools/bodycheck.py <Clip>_bodies.json <Clip>` | no pair deeper than its limit; no sole below the floor; no jump; no frozen stretch |
| Roughness | `flowcopy.jerk` on the bodies file | 0.03 to 0.06 (a set-off may spike, the whole clip may not) |
| What the game's live legs do to it | `study/masterclass/tools/legs_in_game.py <bake> <Clip>` | the game's leg bend changes no planted foot; report what it changes |
| **New:** leg tops never in the torso | `q_checks.py` (sockets) | every frame: no leg top above its socket beyond the stance's own value; no sideways slide; forward slide 0 to 1.3; planted socket error under 0.10 |
| **New:** feet skating | `q_checks.py` (skate), in the world, travel included | no sole within 0.03 of the floor while unplanted and moving faster than 0.1 studs a frame |
| **New:** held flight shape | `q_checks.py` (held) | no window of the travel longer than the move's plan allows in which every part's end stays within the plan's radius (J5: 22 frames within 0.33) |
| **New:** hand-offs | `q_checks.py` (handoff), on the NLA previews | no part's end moves further in one frame across a fade than in the frames before it (J5's jump: 2.2 to 2.96 studs in one frame) |
| **New:** limb roll | `q_checks.py` (roll) | under 17 degrees a frame for every limb |
| **New:** plant switches | `q_checks.py` (switches), in the world | at every lift-off and landing, no sole and no leg top moves further on the switch frame than the run's own step plus 0.05 studs (probe 6: an unsnapped landing jumped 0.5 against 0.3) |
| **New:** beats against the shape | `q_checks.py` (beats) | every push extreme on a rise of `QShape.pace`, every float on a fall, within 1 frame |
| Start and end | `q_checks.py` (ends) | first and last frames within 0.5 degrees and 0.01 studs of the stance |
| Visible from the game camera | `animations/hand/motion_checks.py` (in Blender, adapted to the travelling root) | the parts the beat is about at least half visible from the game camera |

The new rows are tooling to write (section 15). Their numbers marked "plan" come from each move's own plan; the others are
the vault's or the review's.

---

## 14. Films from the game's camera

A new film tool (section 15, `q_film.py`) renders from the master `.blend` itself, so the film shows exactly what is
keyed, with the rig moving along `Travel`: not a rebuild of boxes from the bake as `jet_dash_film.py` does today.
- **Cameras.** `GameCam` follows the `Travel` bone at Mastery 1's measured offset, 70 degrees vertical (`sensor_fit`
  `VERTICAL`), with its field of view keyed from the measured push-in once it exists (section 4). `SideCam` follows
  beside the body at the root's height. The floor is 4-stud tiles in the arena's colour, so the speed reads (Mastery 1's
  `stud_floor`). Workbench, `Standard` view transform, the avatar's colours once read (Mastery 1, open gap).
- **Camera facts from Blender Mastery 2** (verified there in 5.2.3): Roblox's `FieldOfView` is vertical, so
  `sensor_fit` `VERTICAL` and `lens = (sensor_height / 2) / tan(fov / 2)`; a field of view that changes is keyed on
  `data.lens`, because `keyframe_insert("angle")` raises "not animatable"; a Roblox camera CFrame becomes the Blender
  camera's world matrix as `M @ CFrame`, nothing more; fresh render settings burn the file path and date into every
  frame (`use_stamp_*`), which `render_side_by_side` clears and `q_film.py` must clear too; how big the body is on
  screen is measured from every vertex of the posed mesh, never from its height in studs.
- **Real speed only**, 60 frames a second (the owner cannot judge slowed takes; settled memory "Films at real speed").
- **What is filmed:** the whole clip into the run-off and the Sprint fade, at the three Sprint phases (9.4); the wall
  stop at the four cut frames (9.4); the steering version; the `LIFE` mute pair (9.3); and a side-by-side with the
  reference (Mastery 1's `render_side_by_side`).
- **Sheets** alongside: every frame over each push and each hand-off (from 4 before to 3 after), every second frame
  elsewhere, from the game camera and the side; the onion sheets (10.2); the path sheets (10.1).

**Studio** comes only after this, in the move plan's one visit (its step 4): export, upload, sync, film the real game at
real speed, and measure the two things Blender cannot know (the camera's push-in and follow, the run-off's easing). The
reviewer then gets the in-game film, the Blender films, the sheets, the plan and the reference, never my opinion of it
(the owner's self-review rule). What the Blender film cannot show, and the report must say: the game's live leg pass
during a run (measured by `legs_in_game.py`, seen only in game), whether Roblox's blending matches the NLA preview, the
camera's real lag, and the effects.

---

## 15. What exists, and what must be written first

**Exists and is used as it is:**
- `animations/hand/r6_rig.py` (the rig and its maths), `build_rig.py` (its proofs), `hand_actions.py` (5.2 actions,
  slots and channelbags; nearest-equivalent keys for importing the stance).
- `animations/hand/onion.py` (ghost sheets), `paths.py` (path dot sheets), `shots.py` and Mastery 1's
  `render_side_by_side`, `render_mp4`, `stud_floor` (renders and films).
- The check tools in section 13 that are not marked new.
- `lune/export_hand_rbxm.luau` and `animations/upload_clips.py` (to the game).

**Exists, needs changing:**
- `animations/hand/blender_moves.py`: pick clips by name, take markers from the bake's markers file, take several clips
  per move (the endings). Small.
- `lune/export_hand_rbxm.luau`: it exports a `KitMoves` clip only if its name is in `AnimClipsKitStyles` (lines 139 to
  150: it loops over `AnimClipsKitStyles` and takes `remade[name]`). An ending clip such as `InfTStop` would be skipped.
  Either the loop also takes `KitMoves` clips that have no `AnimClipsKitStyles` entry, or each ending gets an entry. Small.
- `animations/hand/motion_checks.py`: its sole slide and hover checks assume a root that stays still; with the bone rig
  they read the trackers in the world instead. Small.

**Missing, to write before the first key (all no Studio), in this order:**
1. `animations/hand/q_rig.py`: builds the control rig of section 3 on `r6_rig.build_rig()` (bones, constraints, drivers,
   collections, colours, shapes, locks, the floor, the cameras, the reference camera) and saves a fresh master.
2. `animations/hand/q_rig_proofs.py`: section 3.10's proofs, exit 1 on failure, and the sign table. The probes in the
   scratch folder are its first draft.
3. `lune/q_track.luau`: per frame of a Q move, from the game's own `QShape` and `CombatConfig`: the root's distance,
   height and speed, the startup, the flight's extra time, the markers (3.3, 4).
4. `animations/hand/q_import.py` (runs in Blender): the travel, the markers, the stance on the controls (4), the Sprint
   and stance preview actions, all locked.
5. `animations/hand/q_edit.py`: the edit vocabulary of 5.2, the sheet and the readout of 6.3, the journal line. Its
   functions are the same ones used through the live connection.
6. `animations/hand/q_bake.py`: section 12.
7. `animations/hand/q_checks.py`: runs every check of section 13 in order and prints pass or fail, including the new
   measures (sockets, skate, held, handoff, roll, beats, ends).
8. `animations/hand/q_film.py`: section 14.
9. The arm pins (3.5), built and proved, before the Claw Drag and the Roll.

**Game code the endings need (not Blender, and not designed here):** `AnimController` and `QClip` must play an ending
clip (such as `InfTStop`) crossfaded when a run ends early, instead of jumping the main clip's time to `free`; with a spec
in `tests/` and the four checks. Until that exists, the stop ending cannot reach the game, and the main clip must not
carry a stop after `free`.

**Studio:** none for any of the above. The camera and run-off measurements (section 4 and 14) happen in the move plan's
existing visit.

---

## 16. How the method applies to each move

This method does not design the moves; their plans do. What each needs from the method:
- **Jet Dash (`InfT`, `InfTStop`).** Feet planted on the startup frames (0 to 5) and the first one or two frames of the
  push (3.7); carried through the flight; one-frame touches in the run-off strides. Hands by forward kinematics, no hand
  pins. Two endings (9.4). The flight's pushes are body-layer extremes that change the silhouette (6.3, 7, 9.3).
- **Claw Drag (`BstT`, two bodies for the pair film).** Hand pins for the bites (3.5, built first), with the decision
  from 3.7 made in its plan (a one-frame bite or a dragging claw). The two candidate bodies (all fours, and the low lunge
  with a raking claw) are two actions in one file, filmed as a pair. The carry loop is a third section with `loop_start`
  and `loop_end` pose markers; its loop must close (first and last frames equal, which the checks measure). The claws
  (`design/kits/out/export/beast_claws.glb`) are added to the arm bones in the file to judge the hands.
- **Wingbeat (`DrgT`).** `Travel` carries the arc's height from `QShape.rise`; the falling ending is its own action
  (9.4), with its travel falling. Feet planted for the take-off's startup, then carried until the two-step landing.
  Arms by forward kinematics; their paths in camera space show whether the beat reads from behind.
- **Roll (`TrkT`, and the backward version).** The body turns a long way in few frames, so `Body`'s rotation needs care
  against gimbal lock: if its `ZYX` channels flip during the roll, `Body` alone is switched to quaternion rotation (a
  setting of the control, not of the clip: the bake reads matrices), and no two keys are more than about 120 degrees
  apart (move plan, section 1, check 4). The hand plant is a pin of under one frame (3.7). The forward and backward rolls
  are two actions in one file.

---

## 17. How to tell this method is being followed (the acceptance check for the method itself)

Open the master `.blend` of any of the four moves and look:
- there is a `Travel` bone moving the whole rig along the run, and its F-curves are locked game data;
- the legs are driven by Foot, Knee, `plant` and pin controls through the constraints of section 3, and the rig's proofs
  pass when re-run;
- the clip's action has a few keys per control (about 6 a second), typed `EXTREME`, `BREAKDOWN` or `KEYFRAME`, with
  handles of different types where the beats differ; not one key per frame and not identical handles everywhere;
- the NLA stack has `GAME_Travel`, `BODY`, `LIFE` and the preview tracks, and muting `LIFE` leaves every beat readable;
- each ending is its own action;
- the motion paths and the Grease Pencil onion skin are in the file, or their sheets are beside it;
- the journal has one line per edit, each with a render;
- no script in the repo can make the clip again from an empty scene: the only scripts that touch the file build the
  rig, import game data, apply single edits, measure, bake and film.

## 18. What I am unsure of, and what I could not check

- The arm pins (3.5) are designed but not built or proved.
- The usable sweep of a planted leg (1.6 studs, 3.7) is my estimate; the rig will show the real number per pose.
- The 0.10-stud limit on the socket error, the life layer's one-third bound, the stop previews' cut frames and fade
  lengths are mine, to be confirmed or changed by the owner.
- Whether Roblox's fade matches an NLA strip's animated influence is not checked; it is confirmed on the in-game film.
- The game camera's push-in and follow during a Q move are not measured yet (section 4); the first Blender films will
  lack them and say so.
- The Graph Editor tools (`graph.ease` and the rest) were checked to exist in 5.2 but not run, because they need a
  Graph Editor area; headless shaping uses the keyframe handles directly. Running them would need the live window.
- Grease Pencil onion skinning was proved as far as baking the Line Art strokes headless; how it looks in the viewport
  while posing was not seen.
- The Pose Breakdowner works headless only with its neighbouring frames given (probe 4); Push and Relax were run the same
  way but their values were not checked against an expected result.
- In Blender 5.2 a bone's selection is on the pose bone (`pose_bone.select`); `bone.select` raised an error in the probe.
  Any older script that selects bones the old way will fail.
- `pose.visual_transform_apply` was run headless and the lift-off and landing edits were measured (probe 6), but only on
  one leg, at one speed (0.3 studs a frame), with the Foot's rotation unchanged. The 0.05-stud limits for the socket
  error at a release and for a switch-frame step are mine.
- Blender's IK constraint aims a one-bone leg exactly like the aim stack but does not roll it with the foot (probe 6);
  if the owner wants the `IK` constraint by name, the roll fix after it is not built or tested.
- The Inferno stance's own faults (legs slid up into the torso 0.26 and 0.11, and the review's finding 10) will show in
  the first and last frames until the stance is fixed as its own piece; that is the owner's call.
