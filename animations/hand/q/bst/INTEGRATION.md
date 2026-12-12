# Claw Drag (Beast T): wiring the Blender clips into the game

These clips were built 2026-12-11 from `design/kits/plans_v2/claw_drag_plan.md` with **body B** (the low lunge), in this
folder. None of them is exported, uploaded or wired. This note lists what each clip is, where its bake is, its markers,
and every code change the plan needs, so the wiring session can do it without re-reading the plan.
Section numbers (2.2, 8.5, 12 item 3 and so on) are the plan's.

## The clips

All bakes use the `jet_dash.json` format (`id = "new"`, `name` = the clip name, keys at 60 a second). Each also has a
`<Clip>_check.json` (id = name) for `gold/anim/smooth.py` and `knees.py`. Masters are `<Clip>.blend` here and each has a
`<Clip>_journal.md` listing every edit.

| Clip | Bake | Frames | Markers for `blender_moves.py` | Other fields (plan 2.3 / 12 item 11) |
|---|---|---|---|---|
| `BstT` | `animations/hand/out/BstT.json` | 0-78 | `strike=6, free=38`, `arriveAt=40` | whole, Action2, `limb="Left Arm"`, `stop="BstTStop"`, `early="stop"`, `syncStuds=0`, `wallReach=4.2`, `remoteStopSpeed=6`, `walkFree=6` |
| `BstTStop` | `animations/hand/out/BstTStop.json` | 0-40 | `strike=0, free=6` | whole, Action2, `walkFree=6` |
| `BstTClose` | `animations/hand/out/BstTClose.json` | 0-8 | `strike=6` | whole, Action2, `limb="Left Arm"`; its frame 6 is `BstTDrag` frame 2 (the slam) |
| `BstTDrag` | `animations/hand/out/BstTDrag.json` | 0-60 | `strike=0`, no free | whole, Action2, `dragClock = { wait_start=6, wait_end=12, loop_start=44, loop_end=60, framesPerStud=2 }` |
| `BstTHeave` | `animations/hand/out/BstTHeave.json` | 0-12 | `strike=0` | whole, Action2; swap back to `BstT` at frame 10 (4-frame fade) |

What each clip shows:

- **BstT, frames 0-78.** Frame 0 is today's stance.
  - Frames 4-6: the coil and set-off.
  - Three left-claw bites land on 5, 13 and 21. Each claw is held in the world for 3 frames, slipping 0.08 to 0.19 studs.
  - The right (groove) claw trails on the floor, about 2.65 out and 0.3 behind, from frame 4 to 24.
  - Skid from 29 to 40: both claws on the floor ahead at plus or minus 2.6 out, 3.0 ahead.
  - Buck at 42; crouch held still from 46 to 56.
  - Rise from 56 to 70, then the stance from 70 to 78.
- **BstTStop, frames 0-40.** Feet in the air on frames 0-6. Both claws slam on frame 3 at 2.28 ahead and 3.17 out. The buck tops out on 5.
  - The feet land on frames 7 and 8; the crouch is held still from 8 to 20.
  - Rise from 20 to 34, then the stance from 34 to 40. Nothing passes 2.4 ahead before the arms go home.
- **BstTClose, frames 0-8.** From the run's stretched pose into the drag's slam. Frames 4-8 are `BstTDrag` frames 0-2 with the same keys (retimed by `bst_retime.py`).
- **BstTDrag, frames 0-60.**
  - Ram: 0 the duck, 2 the left claw slams.
  - Strain held still from 6 to 12; frame 12 equals frame 6.
  - Drive: the left claw rakes on 12, 20, 28, 36, 44 and 52. It stays pinned for 4 frames at the 0.5 studs a frame of a 2-frames-a-stud carry, then is torn free and cocked by frame 18 (26, and so on).
  - The groove claw stays on the floor behind, at 3.1 out and 0.5 behind.
  - Loop 44-60; frame 60 equals 44 on every control.
- **BstTHeave, frames 0-12.** Frame 0 is the drag's strain pose (`BstTDrag` 6, same keys).
  - 0-3: sink. Both claws hook forward low.
  - 4-6: heave. Claws up and forward, chest up to 40, head tossed up.
  - 7: extreme.
  - 8-12: drop into `BstT`'s bite-1 stretch pose (its frame 9). This is the plan's default resume (8.7), not question 5's next-bite resume.

Films (real speed, behind + side side by side) and frame sheets: `design/kits/out/claw_drag/<Clip>_film.mp4`,
`<Clip>_sheet_b.jpg`, `<Clip>_sheet_s.jpg`. Film script: `bst_film.py` (claws drawn as slabs on the arms) via `film.sh`.

## Code changes the plan needs (section 12; none made here)

1. **`animations/hand/blender_moves.py` `MOVES`:** add the five clips with the markers above.
   - It needs to write the extra fields (`stop`, `arriveAt`, `limb`, `dragClock`, `syncStuds`, `wallReach`, `remoteStopSpeed`, `walkFree`, priority per clip).
   - Today it writes only strike, free and early, and always `loop = false`.
   - `reachBody` and `reachWall` arrays for `BstT` (79 numbers) and `BstTClose` (9) are **not computed**: the plan's `reach` check (12 item 1) was not built. Until it exists, `QClip.reachCut` has no input.
2. **`gold/anim/to_game.py` line 67:** remove `T=6` for the Beast when `BstT` moves to `BlenderMoves.luau`. Otherwise `tests/QClip.spec.luau` fails on the duplicate name. That file has another session's uncommitted edits: coordinate first (12 item 11).
3. **Clips reaching `Clips` (12 item 8):** `ClipBuild.luau` lines 96-109 only take a BlenderMoves clip that has an `AnimClipsKitStyles` entry of the same name. `BstTStop`, `BstTClose`, `BstTDrag` and `BstTHeave` have none. Either add a stub each in `design/kits/pose_kit_styles.luau`, or land the Jet Dash's item 9 (`ClipBuild` takes `remade` clips with no stub, plus a spec).
4. **`Core/QClip` endings (12 item 2):**
   - Add `stop` and `arriveAt` to the `Clip` type, and the `"swap"` outcome in `onRunEnd`: "arrived" before `arriveAt` swaps to `BstTStop`.
   - Near a wall: `nearWall` in the flight spec swaps on any end except a stun or a knock, with a 1-frame fade (`STOP_FADE_WALL`).
   - `remoteStop` reads `remoteStopSpeed`.
   - Add the spec cases listed in 12 item 2.
5. **Distance-played `BstT` and `BstTDrag` (12 item 3):**
   - `MovementController.QFlightState()` getter returning `inFlight`, `heldBehind`, `shapeT`, `runDist`, `carryDist` and `moved`, plus `faceAhead`, `closing`, `nextStep` and `wallGap`, and an `spec.onStep` callback.
   - The pure `QShape.timeAt` and `QClip.dragTime`, with specs. `dragTime` follows this clip's markers: wall time 0-6, the strain 6-12 wrapped while not moved, then `12 + 2 x carryDist`, wrapping 60 back to 44.
   - The sync in `AnimController`, guarded so time never goes backward and never jumps more than 3 frames in one rendered frame.
   - FREE_AFTER (about lines 843-851) stays quiet while `inFlight`.
   - The `walkFree` fade.
   - The pure `QClip.reachCut` and `QClip.closeAtPress`.
   - `drawnDist` for other players' Beasts.
6. **Carry swaps in `AnimController` (12 item 4):** a `swapSwing(fighter, to, at, fade)` helper, used for these swaps:
   - On the press, when `closeAtPress` finds someone: `BstT` to `BstTClose` at 0.
   - On a body cut: `BstT` to `BstTDrag` at 0, held on frame 0 until `heldBehind`. If `BstTClose` is playing, cut it to `BstTDrag` at 2.
   - On a wall cut: `BstT` to `BstTStop` at 0, 1-frame fade.
   - No carry signal by the strain's 12th wall-time frame: `BstTDrag` to `BstTStop` at 0, 5-frame fade.
   - A late carry signal: `BstTStop` back to `BstTDrag` at 12, 4-frame fade.
   - `thrown`: `BstTDrag` to `BstTHeave`, 3-frame fade. At Heave frame 10, back to `BstT` at the shape's time, 4-frame fade.
   - Any other "off": `BstTStop`.
7. **Carry signal (12 item 5):** a new remote in `src/shared/Net.luau`, fired from `SpecialService` `run.BeastLeap`'s carry loop.
   - **on**, with `alongside` when the caught fighter was more than 3 studs across.
   - **off**, with a reason: `thrown` (fired before the throw's `HitConfirmed`), `cancelled`, `lost`, `dropped` (the fighter 6 studs below the Beast) or `ended`.
   - `HT_DraggedBy` is taken, so use new names.
8. **Mappings (12 item 6):** in `AnimController`, `play.BeastLeap` (about line 560) and the remote mapping (about line 762) go from `"DashPunch"` to `"KitT"`.
9. **Strike limb (12 item 7):** in `AnimController`, line 151 becomes `CLIP_ARMS[prefix .. "T"] = Clips[prefix .. "T"] and Clips[prefix .. "T"].limb or "Right Arm"`. `BstT` gets `limb = "Left Arm"`. Add a spec.
10. **`OWN_LEGS` (line 73):** add `BstT`, `BstTStop`, `BstTClose`, `BstTDrag` and `BstTHeave`.
11. **`PlaySwing` (lines 1100-1104):** a KitT-family clip stopped past its `free` fades over 5 frames instead of 2 (12 item 10).
12. **Shape spec in `tests/` (12 item 12):** `BstT` strike within 1 of 6; free after 35.9 and before arrive; arrive within 1 of 40.3; length at least 74. `BstTDrag`: loop 16 frames, wait 6 frames.
13. **`AnimAssetIds`:** `BstT` gets a new id (replacing 109816013555116), and `BstTStop`, `BstTClose`, `BstTDrag` and `BstTHeave` get ids once uploaded.

**Gameplay answers taken from the plan's own suggestions (section 18; the owner approved the plans):**

- Q4: the run ends "blocked" after 0.25 s held with no carry. The hold applies only to the fighter being carried, and only during the carry.
- Q5: the plan suggests resuming at the start of the next bite after a throw. `BstTHeave` is keyed for the default resume (bite-1 stretch, frame 9). If Q5 is wired, re-key Heave frames 8-12 toward the next bite's coil (`BstT` 12 or 20).
- Q6: the server pulls a side-caught fighter onto the Beast's line over about 0.1 s.
- Q7: a press from a run digs in, the ground speed easing to 0 over the startup.
- Q13: keep the 2.5 wall margin.
- Q14: keep the 3.0 hold distance.
- Q9 (caught-fighter clips): no, per the plan's answer.
- **Q10 (the air) and Q12 (over the edge) have no suggestion in the plan.** Today's code is kept; they are the owner's call.

## Simplified from the plan (today's rules: simple, not lively; R6 references only)

- **Body B, with higher hips.** The plan's horizontal knee does not exist on `q_rig` (`Knee` slides along the pitched body, so it moves the leg top down), and `q_rig` is not mine to edit. The hips therefore sit at 1.85-2.2 instead of 1.45-1.65. There is no R6 all-fours reference (`study/refs/claw_drag_r6/`), and Shadow1-1's low hand-planted pose (frames 22-34) is the closest match, which is why body A was dropped.
- **No groove-arm micro-actions.** The dig, jolt, hitch and bank on every bite and rake are gone: the groove claw is held still in root space.
- **No skid catches** at 32 and 36. **No breathing or re-grips** in the crouches; the holds are still.
- **The front leg trails** instead of tucking under the belly.
- **Feet are carried, not pinned.** They are keyed just off the floor (soles 0 to -0.14) instead of the plan's toe plants and pushes, so there is no foot drive per bite or rake. Pins are root-fixed and wrong during travel, and there are no world-travel foot pins.
- **Heave:** no separate foot drive at 4-6; both claws scoop together. Its 8-12 drop targets the default resume, not question 5's.
- **Claw pins are solved by `bst_claw.py`** (the arm turned so the tip meets the spot, with up to 0.4 slide). There are no real claw pins on the rig.

## Not measured or not checked

- The rig has no stand-in fighter, so the `pair` check (Beast against victim) and the carry contact line (8.3) are unchecked.
- `reach` arrays and the 2.4 / 2.45 reach rule are computed by eye only. `BstTStop` keeps the claws at 2.28 ahead; `BstTDrag`'s head was not measured against a fighter.
- `knees.py` skips torsos tipped past about 41 degrees, which is most of these clips.
- `knees.py`: `BstT` "on the heel 38%", at most 0.44 in front. That is the stance's own left foot, 0.45 ahead of its knee at frames 0-1 and 70-78 (the stance as it is in the game). `BstTStop` reads 28%, at most 0.56, at frame 34 (the left foot stepping onto its stance spot). Close, Drag and Heave read clean.
- The plan's `knee`, `splay`, `legtorso`, `headtorso` and `claws`-mesh checks were not built; the claw is drawn as a slab.
- Small claw dips: tips reach up to 0.16 under the floor on single frames (Drag rakes, Close 5, Heave 1-2). They read as the hook biting.
- `smooth.py` reports some kinks on the bite and rake frames (`BstT`, `BstTDrag`); these are the strikes' sharp contacts.
- The worst spin is 14 degrees in a frame (`BstT` Left Arm at frame 2, the set-off), under the 17 limit.
- Every Studio measurement in the plan was skipped (14 step 10):
  - real claw slip in game, which the plan wants at 0.3 or less;
  - the carry's real start time and speed (`syncStuds`, `_hMeasured`);
  - the order the carry remote arrives in against `HitConfirmed`;
  - other players' screens;
  - the wall films.
- **Stance:** frames 0 and the rises use today's Wolverine `BstStance` (from `KitMoves/Beast.luau`, read at frame 0). Once the wide-A stance lands, re-key these stance-bound frames: `BstT` 0 and 66-78, `BstTStop` 30-40, `BstTClose` 0, and Heave's end if it is ever keyed to the stance.

## Tools in this folder

- `bst_setup.py <Clip> <end>`: makes a new master from today's stance.
- `qb.sh <Clip> "<q_edit edits>"`: runs q_edit edits on a master.
- `bst_claw.py -- F:L|R:x:y:z`: keys the claw tip onto a spot.
- `bst_feet.py -- F:L|R[:lift]`: keys a carried foot just off the floor.
- `bst_unplant.py -- F:L|R`: sets a foot's plant to 0 on a frame.
- `bst_retime.py -- <Clip> A B SHIFT END`: makes a master from another's keys.
- `bst_bake.py`: bakes a master.
- `bst_claws.py <Clip> [F0 F1] [--run]`: prints claw tips per frame.
- `bst_run.py`: the run's distance curve.
- `bst_film.py` / `film.sh <Clip> <run|still|carry:S>`: real-speed film and sheets.
- `ref_sheets.py`: R6 reference sheets.
