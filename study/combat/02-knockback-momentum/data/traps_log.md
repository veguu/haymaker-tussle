# Traps hit (running log for report.md)

1. Holding S at full speed whipped the runner round in 0.16 s with all its speed (instant U-turn). Cause: the model carries
   speed through a turn, and the opposite key was treated as a turn. Fix: input more than BrakeTurnAngle (135 deg) off
   the travel brakes in a straight line. Caught by spec "brake time from top speed" (0.162 s vs 0.833).
2. Bot run test lost 70-95% of its speed holding a 90-degree turn. Cause: input exactly square to the heading flickered
   into "brake" (> 90 deg) on rounding. Fix: brake only past 90 deg + 1e-3; the test holds 80 deg. Spec added.
3. Spec "same speeds at 10/30/60/144 fps" failed: 0.7 s and 1.3 s aren't whole frames at 144 fps (rounding in the spec,
   not the model). Use durations that divide every frame rate (0.5, 1.5).
4. Only the outermost floor ring showed: bigger discs sat higher and covered smaller ones. Bigger rings must sit lower.
   Thin discs also cast shadow wedges: CastShadow off.
5. Ring-out logged ~30 times per fall: the "busy" flag was cleared in the same deferred call that reloaded the
   character, so every frame until the reload counted again. Keep the flag for a replaced character.
6. Stopping piece 1's Rojo serve (to reuse port 34880) needed the owner's OK; Studio's Rojo plugin then had to be
   reconnected by hand.
7. ControllerManager GroundOffset is to the root's BOTTOM: 3 held the R6 root at y 3.97 (Humanoid: 3.00). Every knock
   dropped the body ~1 stud onto the pad, which bounced (elasticity 0.5) and lost a third of its slide speed per
   landing: 43.5 -> 28.9 -> 20.8 -> 13.9. Fix: GroundOffset 2, pad elasticity 0.
8. GroundController AccelerationTime 0.05 made the speed after a slide flicker 5.5 / 8.3 frame to frame. 0.1.
9. Background Studio sometimes skips server physics for ~0.1 s: positions freeze while AssemblyLinearVelocity holds its
   last value. A "speed < 1 from positions" rest check fired in the middle of a 10 st/s coast. Use the real hand-back
   (KnockBody.sliding) for control, and the model's own speed + 0.2 s of slowness for rest.
10. The first knock table (build knock-1) was thrown away: traps 7 and 9 made peaks and distances random.
11. ~8% of bot knocks (4 of 48, then 2-3 of 12 in the bump test) never moved the body. Not sleep (50 of 50 standing
    knocks moved with no keep-awake nudge). Cause: the bot's network ownership had gone back to AUTOMATIC (the
    nearest client owned it) although it was spawned with SetNetworkOwner(nil): it happens exactly once per body,
    when the slide pad is first welded onto it (logged "pad true" both times). The client's copy then overruled the
    server's knock. Fix: re-assert SetNetworkOwner(nil) whenever GetNetworkOwnershipAuto() is true (every frame), or
    weld the pad at spawn before setting the owner. After the fix the bump test was clean.
    (The keep-awake nudge stays in Drive as a harmless guard, but it was not the cause.)
12. The bump test's dummy was reset while still coasting from its last bump; its hand-back then dragged it off its
    spot and the next slider missed it. Wait for the dummy to rest before resetting it.
