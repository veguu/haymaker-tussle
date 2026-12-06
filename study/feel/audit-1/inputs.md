# What each key does in each state (2026-12-05)

Part of combat feel audit 1 (`report.md`). Every state below was set up by script in the stand-alone test place, one key
was pressed, and the feel recorder said what the game made of it. 54 situations, each run once. The raw marks are in
`raw-grid/`.

**How far to trust it.** These are the game's own decisions, timed on the clock, so the slow test window (about 12
drawn frames a second) does not change them. Two limits: it was the practice area, which has **no dash cooldown**, so
the 1.2 s wait between dashes never showed; and each situation was run once, with clicks of about 0.07 s. In the
"after the last hit" row the last hit landed for the punch and jump runs and missed for the dash run, which shortens
its wait.

## The grid

"Out" means the move started. Times are from the key going DOWN.

| State when the key was pressed | Punch (M1) | Dash (Q) | Jump (Space) | Block (F) |
|---|---|---|---|---|
| Standing | out on release | out on release | out on release | out on press |
| Running | out on release | out on release | out on press | out on press |
| A punch's windup (0.04 s after it was thrown) | **thrown away** | **thrown away** | out, 0.06 s | out, at once |
| A punch's recovery (0.16 s after) | held, out 0.15 s | held, out 0.17 s | out, 0.06 s | out, at once |
| A punch finished (0.30 s after) | out | out | out | not run |
| After the last hit of a string (0.2 s after) | **thrown away** | held, out 0.12 s | out, 0.08 s | not run |
| Mid dash (0.10 s in) | out, as the launching running punch | held, out 0.15 s | out, 0.06 s | out, at once |
| A dash just ended (0.40 s after) | out | out | out on press | out, at once |
| Rising in your own jump | slam, on press | nothing | nothing | not run |
| Falling in your own jump | slam, on press | nothing | held until the feet land, then out | out, at once |
| Sliding from a knock (0.2 s after the hit) | out | out | out | out |
| Launched into the air (0.35 s after) | air punch | nothing | nothing | not run |
| Stunned by a hit | locked | locked | locked | locked |
| Blocking | counter, on press | nothing | nothing | - |
| Charging a punch (M1 held 0.4 s) | - | dash punch, on release | uppercut, on release | out, at once |

## What it shows

**1. Clicks thrown away with no sign.** A second punch clicked early in a punch is lost, not held. The game keeps a
click only if it is released within 0.12 s of when the next punch is allowed; a click released 0.14 s early (during
the windup) and one released 0.21 s early (after the last hit of a string) both did nothing, and nothing on screen says
so. The next punch is allowed 0.25 s after one is thrown (0.49 s after the last hit of a string), so a click released
in the first 0.13 s of a punch, or the first 0.37 s after the last hit, is dropped: mashing M1 does not give an even
string. A dash pressed in the same early part of a punch is dropped the same way ("recovering 0.20",
against a 0.12 s queue). Causes: `CombatController.luau` (`releaseHold`, `Combat.pressBuffers`) and
`MoveController.luau` (the queue, `Timing.QueueSeconds`). To feel it: punch, and click again as fast as you can.

**2. Jump and block ignore a punch; dash and punch do not.** In the windup, the recovery and after the last hit, Space
and F went through at once, every time, while Q and M1 had to wait or were thrown away. So any punch can be left by
jumping or blocking, and none can be left by dashing. I can't tell from the code whether that is meant. It is a rule
question, and yours.
**Changed the same day** (the owner: "Yes, make them wait"): a punch now holds back a jump and a block as it does a
dash. A jump released in the last 0.12 s of the punch waits and goes the moment it can; earlier than that it is
refused. A block comes up when the punch is over if F is still held, and a tap let go before then does nothing. A
dash's own recovery does not hold them. Switch: `CombatConfig.Input.PunchHoldsJumpBlock`, on the Feel tab. Tried in
play on a practice dummy: a jump released 0.19 s after the throw was queued and went at 0.43 s in one run, and was
refused in another where the punch had 0.12 s left; F tapped during the punch never raised the guard; F held from
0.03 s raised it at 0.44 s (the server's guard at 0.51 s) and dropped it on release; jump and block during a dash
still went at once. The test screen drew about 12 frames a second, so each of those times is late by up to a frame or
two (0.08 s each).

**3. A knocked fighter has every move back while still sliding fast. (Corrected and fixed the same day.)** In the
grid the knock was a bare push sent by the test, and every move came out 0.2 s after it. A real launching hit also
stuns: 0.3 s for a string's last hit, so nothing comes out before that. After it the fighter was free while still
sliding at about 52 studs a second. **Now locked** (the owner: "Yes, lock them"): no dash and no jump until the knock
has faded to 26 studs a second (`CombatConfig.Knock.FreeSpeed`, on the Feel tab as "Knock lock ends below"). Punching
and blocking are not locked. Tried in play with a hit like the last punch (a 70 launch and 0.3 s of stun): dash and
jump were refused at 0.4 and 0.6 s after the hit ("knocked 0.55", "knocked 0.22" left) and came out at 0.9 s; a punch
at 0.4 s and a block at 0.3 s went through. The lock ended about 0.86 s after the hit. What follows is the first
wording:
Two tenths of a second after being hit hard enough to slide
(a 45 studs a second knock), punch, dash, jump and block all came out. On 2026-11-23 you asked that the hit fighter
should not be able to fight back out of a knock, and steering was made to fade in for that reason; dashing or jumping
out is not held back at all. Also yours to decide.

**4. Quiet "nothing"s that are by design.** Q in the air (the air move is Q with Space), Space in the air (no second
jump), Q and Space while blocking. None gives any sign that the key was heard. Whether a small "can't" cue is wanted is
a design question.

**5. Press or release.** Punch, dash and the standing jump act when the key comes UP. The running jump, block, the
slam and the counter act when it goes DOWN. The first group pays for the length of the click (about 0.07 s here, more
for a slower finger).

**6. Things that worked as one would hope.** A punch or dash asked for near the end of a punch is held and comes out
the moment it can. A jump pressed just before landing waits and goes as the feet touch. A punch clicked mid dash
becomes the running launcher. Holding M1 and tapping Q or Space gives the dash punch and the uppercut.

## Not covered

The 1.2 s dash cooldown; the kit keys (R, T, G), which the recorder does not follow yet; the same grid against a
fighter who hits back; anything the server refuses that the client allowed (none seen in these runs).
