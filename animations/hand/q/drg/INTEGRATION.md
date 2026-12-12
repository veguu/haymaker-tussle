# Dragon Wingbeat (W1): how to wire the seven clips

Built 2026-12-11 from `design/kits/plans_v2/wingbeat_plan.md` (v6), with the owner's same-day rules applied on top:
R6 body references only, and the simplest way (holds held still). Everything here is uncommitted, not exported, not
uploaded and not in the game. Section numbers below are the plan's.

## The clips

| Clip | Master | Bake (exporter input, id "new") | Frames | Markers (as `MOVES` entries would carry them) |
|---|---|---|---|---|
| `DrgT` | `animations/hand/q/drg/DrgT.blend` | `animations/hand/out/DrgT.json` | 0-116 | `strike` 6, no `free`; `land` 27, `loop_start` 56, `loop_end` 96, `stop` "DrgTWall", `stopBefore` 40 |
| `DrgTRun` | `DrgTRun.blend` | `out/DrgTRun.json` | 0-116 | the same as `DrgT` (frames 7-116 are DrgT's keys; 0-6 the unplanted gather) |
| `DrgTLand` | `DrgTLand.blend` | `out/DrgTLand.json` | 0-26 | `contact` 4, `branch` 8, `ownUntil` 10, `free` 14, `coast` "DrgTLandCoast"; plants L 4-6, R 10-12 |
| `DrgTLandFall` | `DrgTLandFall.blend` | `out/DrgTLandFall.json` | 0-26 | the same as `DrgTLand` |
| `DrgTLandCoast` | `DrgTLandCoast.blend` | `out/DrgTLandCoast.json` | 0-50 | `free` 14, `ownUntil` 40; plants L 4-6, R 10-22, L 18-50, R 28-50 |
| `DrgTStop` | `DrgTStop.blend` | `out/DrgTStop.json` | 0-36 | `free` 12, `ownUntil` 27; plants L 4-36, R 8-36 |
| `DrgTWall` | `DrgTWall.blend` | `out/DrgTWall.json` | 0-64 | `land` 6, `loop_start` 24, `loop_end` 64 |

Every clip is `whole = true` (item 2d: no legless `Run` copies; `DrgTRun` is the keyed twin `PlaySwing` already picks
at 18 studs/s or more). The markers are the plan's (6.2) except the plant windows, which are one frame shorter than
the plan's (4-7 became 4-6, 10-13 became 10-12): with the root on the Held curve the planted leg could not reach its
sole on the plan's last frame without the hips dropping under the floor test (socket errors 0.3-0.4).

`animations/hand/blender_moves.py` today reads `bake`, `strike`, `free`, `early`. Each bake above is its own file with
one clip of id "new", so its `next(c for c in clip if c["id"] == "new")` works unchanged (item 2a is not needed this
way). What it needs (item 2c): seven `MOVES` entries and the writer for the new fields (`land`, `loopStart`, `loopEnd`,
`stop`, `stopBefore`, `branch`, `coast`, `ownUntil`, `contact`, `plants`, `sprintAt`, `sprintStride`), `strike = 0`
written as `0 / 60`. Item 2e/2f (exporter asserts that the landings share keys) does not apply: the shared frames are
keyed from the same lines of `drg_keys.py` (`landing()`), not copied between actions; they match by construction.

## Code changes the plan needs (all from section 9; none made)

1. **Exporter** `animations/hand/blender_moves.py`: the seven entries and new fields above. `lune/export_hand_rbxm.luau`
   and `src/shared/ClipBuild.luau` (item 3) skip a KitMoves clip that has no stub in `AnimClipsKitStyles`: the six new
   clips need either the Jet Dash's "Blender clips without a stub" change or a stub each in
   `design/kits/pose_kit_styles.luau`.
2. **`src/shared/Core/QClip.luau` + `tests/QClip.spec.luau`** (item 4, section 6.2 in full): the `Clip` type gains
   `land`, `loopStart`, `loopEnd`, `stopBefore`, `branch`, `coast`, `ownUntil`, `plants` (beside the Jet Dash's
   `stop`, `sprintAt`, `sprintStride`); pure `QClip.wing(clip, at, s)` returning `stop` / `leave` / `land` / `wall` /
   `branch` / `settle_free` / `wrap` / `restart` / `play` in 6.2's order; pure `QClip.latch(s, at, flatSpeed,
   downSpeed, grounded)` keeping `flown` (flat speed over 60 at or after frame 6), `slowFor` (30 or less, counted only
   at frames 8-30 once flown), `airSeen`, `touched`, `cut` (downward speed dropping by more than 3 in one update while
   over 8 down), and for a landing piece `stood`, `airFor`, `risingFor`; `QClip.over` and `QClip.running`. The fall
   loop wraps 96 back to 56 (`DrgTWall` 64 back to 24). Specs for each rule.
3. **`src/client/Controllers/AnimController.luau`** (item 4): call `QClip.latch`/`QClip.wing` in the per-fighter update
   for these clips (so other screens follow too), fill the state table (6.2's table: `knocked`, `grounded`,
   `toContact`, speeds, `blocking`, `source`/`sourceAt`), swap clips on its answers; a stun or knock must stop a clip
   that has no `free` marker; the ending clips must be stoppable by a new swing.
4. **`OWN_LEGS` and `ownUntil`** (item 7; question 7 taken as recommended, yes): add the seven clips to `OWN_LEGS`
   (AnimController line ~73) and at the `LiveLegs.update` call make the owned flag `playing and OWN_LEGS[name] == true
   and (Clips[name].ownUntil == nil or swing.TimePosition < Clips[name].ownUntil)`.
5. **The Sprint in step at `free`** (item 5): `DrgTLand`/`DrgTLandFall` carry `sprintAt` and `sprintStride` 0.84; the
   run-on keys (frames 14, 20, 26) were posed as a plain two-stride run, not matched to a Sprint frame: read `sprintAt`
   off the film when wiring, or let the fade cover it.
6. **A shape spec** (item 6) in `tests/`: the markers against `Core/QShape` (set-off 6, top 27, flip 46, air end 47).
7. **`gold/anim/dragon_moves.py`**: remove the old `DrgT` (line 69), or `to_game.py` writes it back into
   `KitMoves/DragonMoves.luau` and the duplicate check in `tests/QClip.spec.luau` fails. `gold/anim/to_game.py` has
   another session's uncommitted edits; coordinate before regenerating.
8. **Uploads and ids** (item 10): upload all seven, `DrgT` replaces its id in `AnimAssetIds`, six new entries.
9. **Shared with the Jet Dash** (item 11): `SpecialController.runT` reporting a run cut short as `"short"` (the local
   wall case). Question 12 taken as recommended: no planted-hold call added.
10. **Not built** (section 4.11): `DrgT_load8`, the 8-frame load for comparison. It never goes into the game unless the
    startup changes; skipped to keep the build to the clips the game plays.

## Not measured

The plan's Studio visit (section 11 step 0b) was skipped (no Studio). Unmeasured: where the root really is when the
Humanoid finds the floor and when the feet arrive (the landings use the plan's computed 0.78 / 0.69 / 0.34 / 0 over
frames 0-4), how the body turns in a standing press with a key held, and every crossfade timing between the clips.
The films carry the bakes along the plan's computed path (`drg_film.py`), not a game capture.

## How it was built, and where it is simpler than the plan

- References (R6 only): `study/refs/wingbeat_r6/all.png`, rendered with `animations/hand/q/inft/ref_sheets.py` from the
  toolbox set. "jump_basicstance" (9886897333) gave the open-arm glide and fall (arms spread from a T up into a V, legs
  hanging straight); "Air Down" (9955210313) the tip forward into the dive with the arms back. The plan's pose numbers
  (4.9, 5.6) agreed with them, so they were kept at the extremes.
- Keys: `drg_keys.py` holds every pose (run `./qd.sh <Clip> "$(python drg_keys.py <Clip>)"` on a fresh
  `drg_setup.py` master); `drg_euler.py`, `drg_curves.py`, `drg_bake.py`, `drg_film.py` as for the Jet Dash.
- Simpler than the plan: only the extremes are keyed (DrgT 0, 4, 6, 9, 16, 31, 41, 47, 56; the plan's breakdowns at
  2, 5, 7, 10, 14, 17, 20, 23, 27, 33, 37, 44, 52 are left to the curves). The fall loop (56-96, and DrgTWall 24-64)
  is held still: no arm trading or knee pedalling (owner 2026-12-11, holds held still). No hand rolls (palms up / cupped)
  and no shoulder slides (the shared rig's shoulder box cannot slide an arm outward; the plan lists that rig change);
  the low A was raised from -57 to -32 degrees on the chest so the arm blocks clear the torso without the slide. The
  flare's lead knee is not raised (the R6 leg is straight; a raised knee puts the foot in front of the hip): the lead
  leg hangs near vertical instead. DrgTWall's hit is at frame 6, not 4 (from the glide to palms-forward in 4 frames spun
  the arms 22 degrees a frame).
- Checks (gold/anim/smooth.py): no arm through the body in any clip; worst spin 17 or less everywhere except DrgTRun
  frame 0-1 (24, inside the game's 2-frame fade from the Sprint). Stops: DrgT/DrgTRun at 30, 40, 47 (the top of the arc,
  the fold and the flare: reversals); the landings at the catch (8) and at stride reversals. q_edit floor flags: soles
  0.03-0.2 under the floor for 1-2 frames on slanted toe edges in the landings (a straight R6 leg on its toe edge).
- Films (real speed, behind + side, the plan's computed path): `design/kits/out/wingbeat/DrgT_<case>_film.mp4` for air,
  floor (with DrgTLand), fallland (DrgTLandFall), coast, stop, wall, run, with side sheets beside them.
