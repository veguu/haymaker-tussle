# Combat feel audit 1: what the recorder found (2026-12-05)

Plan: `design/combat-feel-plan.md`. This is the first run of the feel recorder against the game, by Claude, with no
owner play yet. **It is a partial audit.** Read "How it was measured" before any number: the test window was not in
front, and that changes what the numbers mean.

## How it was measured

- A stand-alone place built from the branch (`rojo build`), in its own Studio window, because another session was
  play-testing in the real place. That place has no arena (the map lives only in the real place), so a round ends at
  once with everyone "out: fell". The fights here are against the lobby's practice dummies.
- **The window was not in front, so Studio drew it at 11 to 15 frames a second** while physics ran at 45 to 57 steps a
  second. Studio draws a window that is not in front at a quarter of its top rate. The game steps its movement once
  per DRAWN frame (`MovementController.luau:846`), so every movement number below is the game at about 13 frames a
  second. Punch timing runs on the clock and is not affected.
- In a window that is not drawn, the body's animation is not applied at all (every pose change read 0), so **nothing
  about poses or clips could be measured**: no pose pops, no "key to first visible motion".
- Keys were pressed by script through the game's own input code. The practice area gives free practice (no dash
  cooldown).
- Raw marks: `study/feel/audit-1/raw/` (15 marks, read with `lune run feel_marks <folder> [full]`).

## Findings, most important first

**1. Movement depends on the frame rate, and at a low one the dash turns into a blip.** A running dash should carry
about 18 studs over 0.22 s at about 83 studs a second. At 13 frames a second it went **7.6 studs in 0.06 s at 121 studs
a second**: the speed jumped 26 to 121 in one physics step and 121 back to 27 in another. After a knock the same dash
read 5 to 142 to 24. Cause: movement is stepped per drawn frame, the dash starts at its peak speed
(`Moves.dashSpeedAt`), and the "never overshoot what is left" clamp (`MovementController.luau:1402-1405`) ends it on
the second frame. Sure of the measurement. **Whether you see this depends on your own frame rate**, which every mark
of yours will print. To feel it: put any other window in front of Studio so Studio is not the active window, and dash.

**2. Nothing happens when you press punch; it starts when you let go.** On a four-punch string the press itself showed
nothing. From letting go, the hit showed after 0.17, 0.17 and 0.18 s for hits one to three and 0.25 s for the last
hit. My scripted clicks lasted 0.06 to 0.08 s, so from the PRESS that is about 0.25 s, and 0.31 s for the last hit; a
longer click adds to it one for one. The vault's measured reference for a light hit is 0.20 to 0.22 s from the input
(`08 Animation/05 Systems/Hit Reactions Stagger and Hit-Stop.md`). The server decided each hit 0.12 to 0.14 s after the
throw (0.10 s of windup, then its own hold), and showing its answer took 0.03 to 0.05 s more. Cause:
`ComboInput.luau:204-208`. To feel it: hold M1 down for half a second and watch nothing happen until you release.
The instant contact flash on your own screen did not fire in these runs. I can't tell whether that is the undrawn
window or a fault: to recheck in front.

**3. A dash asked for inside a punch waits for the punch to finish.** Q pressed 0.12 s after a punch was thrown was
queued, and the body moved 0.22 s after the Q press. There is no cancel. The same happens the other way round: a punch
clicked 0.10 s into a dash was held and came out 0.03 s after it was allowed. This is a rule choice, not a bug.

**4. Two kinds of click are thrown away without any sign.** A second Q 0.36 s after a standing dash began did nothing
("already dashing": that dash lasts 0.38 s). A second M1 released 0.15 s before the next punch was allowed did nothing:
the buffer only keeps the last 0.12 s. To feel them: dash from standing and tap Q again a third of a second later;
punch and click again a quarter of a second later.

**5. Landing from a running jump killed the run.** Running at 36 with W held, the speed fell **36 to 5 in one step** at
touchdown and took 0.4 s to climb back to 26. Measured at 13 frames a second, onto a floor 4 studs lower. To feel it:
run, jump, keep holding W.

**6. The last punch's step-in is one frame of speed.** On hit four the body's speed read 0, 20, 2 over three steps.
Over the string the puncher crept 3.3 studs into a dummy that does not slide, ending 1.2 studs from its centre.
Cause: `MovementController.luau:598-631`. Against a fighter who is knocked away this may not show.

**7. Walls stop a knocked body dead.** A slide at 46 studs a second went to 0 in one step at the practice area's wall.
In the air, 48 went to 5 and the body then dropped straight down. No rebound and no slide along the wall.

**8. Stepping out of the practice area puts you back at the lobby spawn**: 135 studs in one step. Presumably meant; the
"placed, not moved" check caught it, which shows the check works.

**Seen once, not measured:** in the lobby the engine's own walk, run and fall clips started and stopped 53 times in
three seconds underneath everything else. Whether that shows on the body needs a look with the window in front.

## The realism checks, for the movers that could be measured

- **Knock slide: moves like a pushed body.** One step from 0 to 68 (the hit), then a steady loss of about 67 studs a
  second each second (60 is configured), dead straight (bend 0.0 %). Its end was cut off by the wall both times.
- **Launch (90 up, 60 along): moves like a pushed body.** 0.87 s in the air with no hanging at all, and the forward
  speed easing from 58 to 49 on the way.
- **Running jump: a true arc in the air** (0.73 s, no hanging, forward speed held), then finding 5 on landing.
- **Dash: moves like a cursor**, at this frame rate (finding 1). To measure again at 60.
- **Not measured:** the air punch, the dive, a stunned fighter being carried through a string, blinks, the Sniper's
  hover, thrown and fired objects, debris, and whether bodies lean and turn. All need a fight in an arena or drawn
  poses.

## What I could not do, and what it needs

1. **Any timing or pose measurement at your real frame rate.** It needs the test Studio window in front (which takes
   the keyboard from you), or Studio's "maximum frame rate" raised to 240 so a window that is not in front still draws
   at 60. That is your Studio setting; I did not touch it.
2. **A real round** (two fighters, an arena, ring-outs, a victim being hit). The arena is only in the real place,
   which another session was using.
3. **The reference videos.** Not measured yet.
4. **The sixty-situation grid.** Nine situations were run; three of those were lost to the round system taking the
   body (the recorder named the lock each time: `HT_RoundHold`).

## Using the recorder yourself

Play in Studio as usual. Tap **X** when something feels bad and **C** when something feels good; "marked 3" shows for a
second. There is nothing to copy and nothing to remember before Stop: Studio keeps the marks in its log files.
Tell Claude "read my marks".
