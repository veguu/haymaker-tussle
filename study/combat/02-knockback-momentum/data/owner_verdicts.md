# Owner's verdicts, word for word (piece 2)

1. Controls (dialog, 2026-11-23): picked "Camera-relative (Recommended)".
2. Running, after trying build run-3 (2026-11-23):
   > "ok the heavy seems to be most similar to a car, and the old coast is fine."

   So the Run default becomes preset 3, heavy (accel 28, top 55, turn 540/300), with the old coast (hold 0.4 s,
   fall 2 s, brake 60).
3. Driver (dialog, 2026-11-23, after the measured trade-offs were shown): picked "ControllerManager".
   (Against the recommendation, Humanoid. Default Drive page option becomes 2.)
4. Stage B, after trying build knock-12 (2026-11-23):
   > "moderate knockback, light recoil, gentle stagger, bouncy is not enough i just rapidly bounce back slightly into the wall repeatedly, for the bump i couldnt tell anything"

   So: Knockback moderate (20 + 0.8 x speed, cap 70, friction 0.35), Recoil light (push 8, damp 30%, easeOut 1 s),
   Stagger gentle (10/hit, up to 2.5x, recovers 15/s after 2 s) become the defaults. The wall bounce needs to be much
   stronger and must not chatter; bumps need to be made visible / testable.
5. Wall and bumps, after trying build wall-1 (2026-11-23):
   > "ok i like bumper 1.3 and bounce for now, i might change the bump mechanic in the future though"

   Wall default: bumper 1.3 (scripted, leave at 1.3 x impact, at least 35). Bump default: bounce (the other body takes
   60%, the slider bounces back 40%). The bump mechanic is provisional (owner may change it).
6. Lag round (Player1 at 100 ms vs the chasing bot) and direction, 2026-11-23:
   > "ok i think its fine right now, also i think that doing ping tests probably wont mean much  since my pc is just laggy in general. also please put the run to old, i think heavy is too much. additionally, slide steer should only be possible after a delay, or rather the strength of the slide steer should start minimal and become more free as the knockback fades, because right now when you get punched you can just curve right back to the player who punched you. anyhow, right now i think i want to focus less on testing fine details as we can do all that testing stuff later and tweak as we go on, lets just focus on building the system for now"

   So: startup 0.16 / grace 0.10 stay ("fine right now" at 100 ms; 200 ms not judged). Ping tests stop here (the
   owner's PC is slow, client 12-15 fps). Run default back to OLD (accel 42, top 50, turn 720/540): CHANGES the
   owner's earlier "heavy" pick. Slide steering now fades in as the knockback fades. Fine testing is deferred:
   build the system.
