# Training: warp on Flashover's fist fire (2026-12-11)

Training session. Nothing here goes into the game.

## The question

Does the beta's Warp turn our fist fire from a stream of stamped flame pictures into a living flame, as it did to the
round fire ball in the video (zrWMkikckQs, 1:55-3:20)? And does the warp's own motion matter?

Answered when the stands are filmed at real speed from the same camera and each difference is written down in words that
would change the next fire layer. If I can't tell which is better, the owner picks.

## The ingredient

Flashover's fist fire, the first layer of `state.fist` (`src/client/Fx/FlashoverFx.luau`, `flames(2, 60)`, built by
`M1Fx.emitter`): texture VsFlamePuffs (VFX Studio "Constant flame", 4 x 4 flipbook, one shot), size 1 > 2 at 0.3 > 0.6,
life 0.22-0.34 s, colour HOT > ORANGE > RED, Brightness 2.4, LightEmission 0.6, speed 2-4 up, acceleration 14 up,
spread 25, rotation -30..30, Transparency 0 to 0.7 then out by 1, rate 60, not locked. Continuous, so one stand burns
steadily while filmed, which avoids the burst-to-burst spread trap of the dust exercise.

## The stands (one at a time, camera on each)

- **A, as in the game.**
- **B, warp on**: WarpEnabled with the built-in noise and the default strength (BaseWarpStrength 1). One change.
- **C, warp flowing up**: B plus WarpScrollSpeedY 1, so the noise slides with the rising flame. One change against B.

Beta settings are set by a script at run time (Lune does not know them). Particles at TimeScale 0.1, filmed, then
re-timed ten times faster; the frame count is checked against 45 new images per particle-second before anything is cut.
Read first: Field Notes "Test Places Built From Files - Streaming, Camera and Capture Traps".

## What I can't judge

Phone cost (warp is the dearer of the two features), and whether a fire that only looks right with the beta on is any
use before Roblox releases it.

## Results (2026-12-11)

Filmed at TimeScale 0.1, 458 frames in 30 s (about 150 new images per fire-second), re-timed to real speed:
`FIRE_warp_REALSPEED.mp4` (A | B | C, plays 5 times) and `FIRE_warp_sheet.jpg` (one row every 0.1 s). Raw take:
`fire_x10.mp4`. Stands were told apart by the order the console logged them, which matches the restart gaps in the film.

- **Inconclusive: at default strength, warp barely shows on this fire.** All three read as the same near-white ball.
  B's outline is slightly more torn at the edges; C is no different from B that I can see.
- **Why, as far as I can tell:** (1) the fire is blown out. Brightness 2.4 with glow against a bright sky turns most of
  each flame white, so there is no inner shape left for the warp to bend. (2) Each flame lives 0.22-0.34 s, too short for
  the noise to visibly move. (3) The default strength pushes about a tenth of the texture's width, a small nudge on a
  2-stud flame.
- **The video's fire was different:** one slow, large, not-blown-out ball, filmed close. That is where warp shows.

**Next exercise, one change each:** BaseWarpStrength 3-5 on the same fire; then the same fire with Brightness lowered so it
is not white (a separate question). Stopped here instead of stacking changes.

**Seen in passing (not judged):** the fist fire is a white ball in this lighting. The game's own Lighting may differ;
check it in a real Flashover take before calling it a problem.

**Owner's verdict (2026-12-11):** "not sure which is better between B and A, C looks bad tho. not sure how to tell the
others tho". So: A and B can't be told apart at default strength (matches my read); the upward-flowing warp (C) looks
bad on this fire. For this fist fire only; not a rule about warp.

## Exercise 2: dim the fire first (owner's pick, 2026-12-11)

Question: with less brightness, does the fist fire stop being a white ball and show flame shapes inside? One change,
Brightness, in moderate steps (not a jump to the extreme): **A 2.4 (game) | B 1.6 | C 1.0**. No warp on any stand.
Same place, camera, TimeScale and filming as exercise 1 (`beta_fire_dim.rbxl`).

### Results, exercise 2

394 frames in 30 s (about 130 new images per fire-second). `FIRE_dim_REALSPEED.mp4` (A | B | C, plays 6 times),
`FIRE_dim_sheet.jpg` (a row every 0.1 s), raw `dim_x10.mp4`. Console order A, B, C, A matches the restart gaps.

- **Dimming brings the colour back, step by step.** At 2.4 most of the ball is white with yellow at the rim. At 1.6 there
  are yellow patches through the body. At 1.0 the body is yellow with orange edges and the white is down to a small core.
- **It does not bring flame shapes.** All three are the same round ball: sixty "constant flame" puffs a second stacked on
  one point, about 0.3 s each. Dimming changes colour, not silhouette. A flame shape would need the layer itself to change
  (fewer, longer-lived, stretched tongues, or a different texture), which is a design question, not this exercise.
- So for warp: at 1.0 there is now colour variation inside for warp to bend, which the white ball lacked.

Not judged: how any of these look on the real fist in the game's own lighting.

**Owner's verdict, exercise 2 (2026-12-11):** "id say C, honestly they all kinda look like weird blobs". C (Brightness
1.0) is the pick of the three; the blob shape itself is the problem. For Flashover's fist fire only.
