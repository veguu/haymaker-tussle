# Trickster Roll: wiring the four clips (for the session that integrates them)

Built 2026-12-11 from `design/kits/plans_v2/roll_plan.md` (v5), on the owner's word "the plans r good just make htem",
taking the plan's own recommendation on every open question, under the owner's newer rules of the same day (bodies from
R6 references only; the best result the simplest way). Nothing here is exported, uploaded, committed or wired.

## The clips

| Clip | Master | Bake (id "new") | Frames | Markers for `animations/hand/blender_moves.py` |
|---|---|---|---|---|
| `TrkT` | `animations/hand/q/trk/TrkT.blend` | `animations/hand/out/TrkT.json` | 0-38 | `dict(bake="animations/hand/out/TrkT.json", strike=3, free=20)` |
| `TrkTStop` | `TrkTStop.blend` | `animations/hand/out/TrkTStop.json` | 0-54 | `dict(bake="animations/hand/out/TrkTStop.json", strike=3, free=20)` |
| `TrkTBack` | `TrkTBack.blend` | `animations/hand/out/TrkTBack.json` | 0-50 | `dict(bake="animations/hand/out/TrkTBack.json", strike=3, free=20)` |
| `TrkTBackRun` | `TrkTBackRun.blend` | `animations/hand/out/TrkTBackRun.json` | 0-38 | `dict(bake="animations/hand/out/TrkTBackRun.json", strike=3, free=20)` |

`TrkT`/`TrkTStop` are identical on frames 0-16, and so are `TrkTBack`/`TrkTBackRun` (same recipe keys), so the branch at
frame 16 can cross-fade with `SWING_FADE` unseen. The plan's other timeline facts, for specs and effects: set-off (go) 3,
the bombs leave the hand 1.8 (`Bombs.Release` 0.03 s), dodge window 5.1-14.1, the run arrives 14, branch 16, busy ends
25.2, the root stops 29, the bombs go off 30 / 39 / 48. A clip here replaces the hand-keyed one of the same name
(`AnimClipsKitStyles.TrkT`, 36 frames, strike 4, is replaced by the Blender one).

Rebuild: `animations/hand/q/trk/build_all.sh [Clip...]` (setup, recipe, Euler cleanup, bake, checks). Films:
`blender -b --factory-startup --python animations/hand/q/trk/trk_film.py -- <Clip> <out folder>`.

## The code the plan needs (its section 9.1; none of it built here; each needs a spec and the four checks)

1. **Direction read at the press; facing turned inside the startup, pivoting on the planted foot.**
   `SpecialController.runT` / `play.FlipTrap`: read the aim once on frame 0; the backward clip when the roll goes more
   than 120 degrees from the facing (question 1's recommendation: no key, S, S+A, S+D), the forward clip otherwise. The
   forward clip turns the facing over frames 0-3 about the planted left sole (a short arc, up to about 1.3 studs) so the
   foot does not skate. Pure rule in `Core/` with a spec (W: no turn; D: 90 degrees, sole spot kept to 0.01 on frames
   1-3; a start beyond the arc is clamped). Why: today's direction is read at the set-off, and the facing would yaw
   after the body leaves.
2. **The flight faces away from its path for the backward clips** (`MovementController` flight): an option to face
   `-along`, like the air punch's `lunge.face`. Why: the backward roll keeps his eyes on the enemy.
3. **The facing after the run** (`MovementController`): keep the backward roll facing the enemy until the clip hands
   off or ends (question 6, option b). Why: without it he spins mid-retreat.
4. **HitSkid off while a Q clip plays** (`AnimController`). Why: HitSkid overrides the legs mid-roll.
5. **The direction reaches other screens**: the client sends a forward/back flag as the special's aim; the server
   passes it on; other clients pick `TrkTBack`. Must land before `TrkTBack` is uploaded.
6. **The run's end reaches the backward clips** (`SpecialController.runT` lines ~522-526): keep side `"KitT"` for both
   directions and let AnimController swap the clip name from the flag (the plan's recommendation), so `QRunEnded`
   cancels `TrkTBack` on "stunned"/"knocked". Spec: the backward clip is cancelled on both.
7. **The branch at frame 16** (`Core/QClip.branch(clip, at, speedAlong)` + AnimController's per-frame update): speed
   along the travel 10 or more keeps `TrkT` (or switches `TrkTBack` to `TrkTBackRun`); under 10 switches `TrkT` to
   `TrkTStop` (or keeps `TrkTBack`); the companion starts at the same time position with `SWING_FADE`. Spec: 11.5 keeps,
   8.7 switches, 0 switches, the companion starts at the branch time.
8. **No time jump on "blocked"** (`Core/QClip.onRunEnd`): these four return "keep" for every end reason except stunned
   and knocked. Spec in `tests/QClip.spec.luau`.
9. **AnimController wiring**: the four clips in `KIT_SWINGS`, `SWING_ARMS` / `CLIP_ARMS` and the `SWING_CLIPS`
   fallback; `FREE_AFTER` for all four (today only `prefix .. "T"`); all four in `OWN_LEGS` (the legs are keyed; see the
   knee results in the report: `knees.py` flags heel frames during the roll itself); run-off at the game's 18 studs/s
   (question 5: no per-clip number; the keyed run-out reaches the Sprint's pose by frame 25).
10. **Entries**: placeholders for `TrkTStop`, `TrkTBack`, `TrkTBackRun` in `AnimClipsKitStyles` through its generator
    `design/kits/pose_kit_styles.luau` (`ClipBuild.build` and `lune/export_hand_rbxm.luau` only take names that exist
    there); the four `MOVES` entries above; the uploaded ids in `AnimAssetIds` and `animations/uploaded.json`.
11. **Beats-against-the-shape spec** (`tests/QClip.spec.luau`, beside the InfT cases): strike within a frame of the
    startup (3); `free` within `QClip.travelEnd - 1` to `travelEnd + 8` (19-27; 20 passes); each clip at least
    `free + 12` frames long (all four are 38 or more).
12. **The bombs drawn from the hand** (the bombs session's `KitFx.flipTrap`): best, read the animated Right Arm's hand
    end at `Release`; fallback, set the constants from the bake's frame-2 hand. Not the Roll's to change; ask that session.
13. **The Sprint taken over in step** (AnimController run-off hand-off and run rate; `Core/QClip.sprintHandoff` with a
    spec). The run-out keys the game's own Sprint poses at frames 25 / 31 / 38 (Sprint times 4 / 12 / 20 of its 32-frame
    loop), so the table for `TrkT` is simple: clip frame 25 -> Sprint time 4/60 s, 31 -> 12/60, 38 -> 20/60 (linear
    between). Without the change the Sprint starts in a random phase under the 0.2 s fade.
14. **The early hand-off for a key pressed after the branch** (`Core/QClip.lateKey` + AnimController): while
    `TrkTStop` or `TrkTBack` plays from its frame 17, a speed of 10 or more rising on two frames in a row fades the stop
    out over 0.1 s into the game's locomotion. Spec: presses on 17, 21, 26, 40; a release; the coast; a wall bounce.

Plus (not code): the plan's one Studio visit (filming in game, the dodge window and the bombs' hand checked on two
screens) was skipped; see the report for what stays unmeasured.
