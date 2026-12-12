# Landing crouch (the Saitama landing): plan

Agreed by the owner as plan item 5 of `design/push-dash-plan.md`: a hard landing (a fall of 75 studs/s or more) drops
the body into a deep crouch, holds it still for a moment and rises back to stance, in place of the old `Land` clip.
The look of the dust is a separate piece (another helper, in the Fx files).

## References and what each gives

- **Saitama, ErXfj3sbIfU 3:12.7-3:13.5 (owner's reference).** The body arrives at its deepest on the first frame on
  the floor (no in-between drawing), with a wide stance, the knees over the feet, the torso pitched about 30 degrees, the
  head up looking ahead, one arm flung out and the other hanging low by the knee. It eases up about a fifth of its depth
  over 0.17 s, then holds. The shot cuts before he rises. Taken from it: the near-instant drop, the wide stance, the
  two different arms, the head up.
- **R6 references (the owner's rule: R6 references over real poses).** Kaks (RJ7pxvgyctM) and Flame (74wl1NCatnc),
  the game-style R6 jump landings: lowest within about 0.1 s of contact, torso 20-40 degrees forward, legs slid up into
  the hips, soles flat, upright again 0.33-0.4 s after contact. Blitfum (TSB, jURuDnqkyaM) from the game camera: the legs
  vanish under the pitched torso and what reads is the drop, the crown and back, and an arm out at the side. The pro
  R6 landings in `study/masterclass/out/clips.json` (redcube Chewy_Good, OUSMANEJUMP, Shadow) give the working range:
  torso 0.6-1.2 studs down, leg tops slid 0.8-1.15 up into the torso, rise 11-34 frames on an S-curve.
- Taken as principle only, not copied: no pro clip passes the project's knee and floor checks.

## Beat by beat (60 fps, clip starts on the landing frame, 72 frames = 1.2 s)

1. **Contact, frame 0.** The clip starts with its first pose at once (KICK_FADE). The body is already a third of the
   way down (torso 0.35 studs low, pitched 12 degrees): the fall leads straight into the sink. Both arms are still up
   and out from the air.
2. **Sink, frames 0-5.** The torso drops to its deepest, **1.05 studs** below standing, pitched **26 degrees**, the hips
   back 0.25. The drop is fast at first and slows to a stop (ease-out), with no bounce. The leg tops slide up into the
   torso (R6 has no knee) and forward of the soles, so each knee is in front of its foot.
3. **Arms arrive, frames 2-8.** They trail the torso by about three frames. The right arm hangs down, forward and out
   past the right knee, fist about 0.8 studs above the floor, clear of the leg. The left arm is thrown out to the side
   and a little back, about 60 degrees from the body, so the shape reads past the torso's sides from the game camera.
   The head comes up to look ahead (it lags the torso by two frames).
4. **Settle, frames 5-12.** One small ease up to the hold pose: torso 0.92 studs low, pitch 22 degrees. No wobble.
5. **Hold, frames 12-40 (0.47 s).** Held still: the same pose on both ends with flat handles. This is the clip's one
   declared stop.
6. **Rise, frames 40-70 (0.5 s).** An S-curve back to a standing pose near the default Stance (torso pitch 7, standing
   height). The left arm comes down first-ish (its keys start two frames before the torso's), the right arm swings back
   to the side, the head levels. Frames 70-72 hold the standing pose; in game the clip fades out over its last 0.25 s
   into whatever stance plays.

**Feet.** Planted for the whole clip, never moved: right sole at x 0.75 / z +0.25 (slightly back), left at x -0.75 /
z -0.15, toes turned out 6 degrees. Each leg pivots on the front edge of its sole (the heel lifts as the knee goes
forward), so no corner goes under the floor. The legs are slid outward as a whole for the knees-out look; no splay.

**Depth.** Torso centre 1.05 studs down at the deepest, 0.92 in the hold (inside the pros' 0.6-1.2). Head height falls
by about a third, which is what reads from behind.

## How it is made

Keyed in Blender headless by `animations/hand/hard_land_blender.py` on the project's R6 rig (`r6_rig.build_rig`):
torso, head and arms as bone keys at the beat frames above (Bezier, Auto Clamped handles, flat at the hold), the legs by
a leg rig (a planted Toe control per foot that never moves = foot locking, a Knee control keyed at the beats, a Damped
Track aiming the leg at it, the leg bone copying the result). Few key poses, curves between them, no per-frame solver.
The evaluated rig is baked to `animations/hand/out/hard_land.json`, then `animations/hand/blender_moves.py` writes it into
`KitMoves/BlenderMoves.luau` as `HardLand`. The film is rendered from Blender.

Checks: `gold/anim/knees.py` (by name), `gold/anim/smooth.py` (the hold declared as the one stop), `flowcheck.py`
(built for strikes; run for information), plus the bake's own floor and box-overlap readout.

## Trigger in code

- `AnimController.updateFighter`, at the hard-landing branch (fall 75+ studs/s, not in a move, not a teleport): play
  `HardLand` at `KICK_FADE`, full weight, and skip the soft `Land` clip; the soft landing (34-75) still plays `Land`.
  If the clip is missing (not uploaded in a live game), the old `Land` plays as today.
- It is cut by any swing, a dash, leaving the floor, a block, a hit or a stun (`FAST_FADE`), and by running off
  (speed rising past the sprint blend, as `BrakeSettle` does). Otherwise it fades out over its last 0.25 s.
- While it plays the live legs keep their hands off (no walker, no `Legs.bend`), and `Brake` stays off.
- `ClipBuild` takes a Blender clip that has no keyed twin (`own = true`) as is; the rbxm exporter does the same.

## Not decided here (owner calls, from the research)

- Hold or skid: today the body keeps half its run speed (about 25 studs/s) through the landing, so the planted feet
  skid with it, as Saitama's do. Holding the body still for the beat is a movement change left for the owner.
- Knees out: done by sliding the legs outward, not by splaying them.
- Bots get the clip through the same AnimController path (they also count as hard landings by their fall).
