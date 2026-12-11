# Cross Burn rebuild: blocking notes (working notes, 2026-12-11)

What the first poses taught, so they are not relearned after a break. These are notes on this rig and this piece, not rules.

## How to pose on q_rig (animations/hand/q_edit.py, the Moonburst session's tool)

- Use the intent edits, not raw turns: `place Body X Y Z world` (the hip line's spot), `orient Body H P R` (heading right of -z,
  pitch forward, roll), `aim 'Right Arm' X Y Z body` (the hand points at a spot, body space from the hip centre: x right,
  y up, z back), `aim Head X Y Z world` (eyes on a spot), then `seat L; seat R; ground L; ground R; seat L; seat R; key all`.
- Raw `turn ... body` on arms after a body turn gave poses that were hard to predict (the right arm went up into the head
  three times). `value X rot 0` then turns works, but the aims are faster.
- In a dry run (`--dry`) the readout re-evaluates the keys, so an edit without `key` is not seen.
- `delete` in q_edit now works (fixed by that session); `tools/unkey.py` is the fallback.

## The R6 crouch on this rig

- The legs are rigid 2-stud blocks. A crouch is the legs sliding up into the torso (`seat`, up to 0.8), so the hips
  cannot go much under about 1.45 studs (standing is 2.0). At 1.3 seat needed 0.9 to 1.0 and failed.
- So the plan's extra sinks in the hold (0.05, 0.15, 0.1, 0.05) cannot all be hip drops. They are made by leaning and
  winding further (the chest top lowers), with the hips at most 0.05 to 0.1 lower.
- A rear step of 0.8 tilted the rear leg 12 degrees and dipped the toe corner 0.17 under the floor; the step is now 0.4
  (lift 22, land 34). `ground` raises a planted pin so a slanted leg stands on its sole's edge (a coiled foot on its toe).

## The pose at 56 (the crouch), as keyed

- Hips at (-0.05, 1.45, 0.55) world, heading 35 right, pitch 35 forward.
- Right arm slid in 0.6 and forward 0.5, hand aimed at (-0.5, 0.45, -1.2) body (over the left hip, in front).
- Left hand aimed at (-1.0, 0.2, -0.75) body (at the left hip, behind the right in depth).
- Head aimed at the target's head (0, 4, -9.5) world.
- Checks at 56: no flags (sockets, soles, overlaps).

## The held draw, as keyed (v014, no flags)

- 80 copy of 56; rear foot lift 82, up 0.08 and back 0.1 at 85, back another 0.1 and landed 88.
- 100 surge 1 (EXTREME): hips (-0.05, 1.55, 0.62), heading 37, pitch 40; hands re-aimed a touch deeper.
- 125 copy of 100. 145 surge 2 (EXTREME): hips (-0.05, 1.54, 0.65), heading 39, pitch 42. 160 copy of 145.
- 170 last coil: hips (-0.05, 1.53, 0.66), heading 40, pitch 43, hands deepest (right -0.6 0.33 -1.1, left -1.1 0.08 -0.65).
- Chest top heights 3.09, 3.08, 3.03, 2.99: the sink is the lean.

## Where it stopped (2026-12-11, usage at 62 percent of the 5-hour window)

Next: the release and dash, 170 to 176 (plan beat 5): lift both feet at 170, the stand-in Travel path is already keyed;
pitch about 60 forward by 174; the right arm sweeps to full spread at 174 (25 above level, back); the left lags 172 to
176 and trails at least 60 back with reach under 2.4 to the target side; the reference is clip frames 42 to 48 of
`%TEMP%\claude-yt\8YagvNMND9I\hq_295.9.mp4` (arms cross low as the body rises, then open level wide). Then the skid
184 to 212 (feet ahead, hips 0.7 low, lean back 20 to 10), the rise 212 to 280, fists 322 to 328, the burst settle
338, the chiburi 470 to 490. Then the target, then CONSTANT pose sheet, spline, life layer.

## Camera (blocked, v004, stills sent)

- Opening from the fighter's right (+x 16, then 15 at 160, lens 30 to 28); aim follows the dash to (2, 3, -8.5) by 174.
- Jump on 180 (the card's black-to-white flip): camera (4.587, 2.6, -27.014) Roblox, aim (4.225, 2.7, -15.02), lens 45;
  creep 0.4 by 322, back by 342, push 1 stud and lens 42 by 570.
- Stand-in dash: Travel heading -20.8 (path direction (0.355, -0.935)); 2.6 studs by 172, 10.2 by 174 (the pass, 3.6 to
  the side of the target), 14.0 by 176, 15.3 by 180, 15.9 by 184, 17.6 by 196, 18.4 by 212.
