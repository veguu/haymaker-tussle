# 2b. Cross Burn: the bodies rebuilt from R6 references (2026-12-12)

The owner, on the splined preview of the plan-02 rebuild: "yeah the anim looks super weird, the original was way better.
gotta remember those research and referencing rules", then "Rebuild from R6 refs".

## Why the plan-02 bodies failed

Every pose was typed as world coordinates and aim points and accepted when the rig's checks passed (feet on the floor, no
overlaps, the knee rule). The body reference, the Rashomon draw, is real R6 footage (GPO, "[GPO] 2SS SHOWCASE",
8YagvNMND9I), but it was read once, turned into numbers, and never put beside a pose again. Passing checks proves a pose is
possible, not that it reads. Lesson recorded in `56 Field Notes/Robotic Animation - Act the Character, Do Not Tune the Path.md`.

## What stays

The story and beat timing of plan 02 (its section 5), the camera (keyed, stills approved by silence), the props (wound,
floor X, loose parts with their hand-off on 384), the look channels, the markers, and the tools (q_edit, qbake,
cross_break, cross_props, cross_preview). Only the two bodies' keys are redone.

## The method, for every beat

1. **A reference for each beat, R6 first.** Each beat's key poses come from one R6 source, looked at, never described:
   - the fighter's crouch, held draw, release and pass: the Rashomon clip itself (`%TEMP%/claude-yt/8YagvNMND9I/hq_295.9.mp4`,
     60 fps; crouch 0-36, arms crossing low as the body rises 42-44, square with the arms spreading 46, full spread 48,
     the dash 52, standing behind 76);
   - the dash and the skid stop: the toolbox clips `Dash` (98797418926363) and `DashM1` (115849418704295), real keys in
     `study/toolbox_anims/anims.json.gz` (the dash pose: body forward about 45 degrees, back leg trailing);
   - the fighter standing with his back to it all, the fists, the blood-shake: the Rashomon clip's standing frames (76 on),
     and the game's own stance `gold/anim/stance.json` for the rest pose;
   - the target's guard and flinch: `FistIdle` (82837804035494) and `Block Flinch3` (90750824395995) real keys;
   - the target's turn: an R6 walk-turn from the bank (to find: search catalog.md for turn/walk clips) or TSB footage;
   - the target's end: TSB Atomic Samurai, "Split Second Counter" (6uGGuoH9T8A, 17:24-17:31), already the plan's reference.
   Where a real R6 clip has the pose, load its keys onto the rig and edit (the vault's toolbox note: "load the real keys,
   then edit"); where only footage has it, match by eye.
2. **The camera matches the reference's angle** for the posing views, so the pose sheet is the rig and the reference frame
   side by side at the same angle, at the same moment. No pose moves on until it reads like its reference frame.
3. **Real-speed film right after blocking**, beside the reference clip at real speed, before any splining.
4. Quick checks only for big faults (limbs through each other, feet under the floor, knee rule), per the owner's
   2026-12-11 rule on checking.

## Steps (all no Studio)

1. Cut the reference frames per beat into sheets (Rashomon 0-76 at 60 fps; the toolbox clips rendered on the R6 rig).
2. Add a q_edit way to load a toolbox clip's keys onto a q_rig range (or a small loader script), then retime to the beats.
3. Block the fighter beat by beat beside the sheets; film at real speed beside the Rashomon clip; send to the owner.
4. Then the target the same way; film; send.
5. Spline only after the owner has seen the blocked film.

## Unsure

- Whether the toolbox keys can be put on q_rig directly (its controls are IK-like: Body, Foot/Knee pins). Unchecked: read
  q_rig and the clip format before step 2.
- Which bank clip has a good R6 turn-on-the-spot for the target. Unchecked.

## Owner notes on the splined film (2026-12-12) and the next round

The owner: "remove the final arm movement, theres no sword for this its just hands", "the thing plays wayyy too slow, like
the windup and the delayed impact are so slow", "the pose reads like a sword slash not a hand slash", "the leap still looks
not like someone running thru slashing through someone. just looks like theyre jumping forward".

What each means and the fix proposed:
1. **The blood-shake flick goes.** It is a sword gesture (chiburi). Keys 478-490 removed; the fighter stands still to the end.
2. **Pace.** The crouch hold is 56-169 (1.9 s) and the stillness before the burst 212-336 (2.1 s). Both came from plan 02's
   pacing study. Proposed: hold about 0.6 s and stillness about 0.8 s, so the whole move goes from 9.5 s to about 5 s. Every
   timed thing moves with one frame map (bodies, camera keys, props, look channels, markers, break frame), so nothing is
   re-keyed by hand.
3. **A hand slash, not a sword slash.** The Juni crouch (both hands at one hip) and the arms flung wide are a sword draw.
   A hand strike needs its own R6 reference: a battlegrounds-style pass-through chop or knife-hand, found in footage first
   (TSB, Heroes Battlegrounds, Type Soul), then matched with the clips in the bank.
4. **Running through, not leaping.** The Dash clip's stride lifts the body: it jumps. The reference needs to show a low,
   grounded run or blink-step through the target with the strike landing as they pass. Same search as 3.
Studio: none for any of this.
