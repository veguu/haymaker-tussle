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

**1. The dash arrives early, and earlier on a slow screen. (Corrected 2026-12-05: the first version of this finding
was wrong.)** I first wrote that a dash meant to cover 18 studs went 7.6. That was my mistake: the practice area's
wall had shortened those dashes to 9.3 and 13.5 studs before they began (the recorder's own `fly` line says so, and I
had not read it). The dash covers the distance it is given. What is true, from the code and a simulation of it
(`lune`, the flight loop's own arithmetic): each movement step reads the speed curve at the START of the step and holds
that speed for the whole step, which is too fast, so the dash runs ahead of its curve and ends early. A 0.22 s running
dash takes 0.18 s at 60 frames a second, 0.17 at 30 and 0.15 at 13; a 0.30 s standing dash takes 0.25, 0.23 and
0.23. So the "Dash time" on the Feel tab has never been the time the dash takes, and the dash is a little different at
every frame rate. A rule that keeps it on its curve is built (`Moves.dashPace`) and switched OFF
(`CombatConfig.Dash.OnTheClock`), because switched on the dash lasts about a sixth longer than the one you have been
playing: pick it on the Feel tab ("Dash on the clock").
In play, in the slow window (11 drawn frames a second), two standing dashes each way, all asked for 22 studs in
0.30 s: the old rule took 0.23 and 0.28 s with a first step at 150 studs a second; the new one took 0.28 and 0.35 s
with a first step at 130. One drawn frame there is 0.09 s, a third of the dash, so those times only show the
direction. The proof of the timing is the tests (`tests/Moves.spec.luau`, at 13 to 144 frames a second and with uneven
frames); the play run proves the switch reaches the game.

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

**5. (Withdrawn 2026-12-06: this was the map, not the game.) Landing from a running jump killed the run.** Run again
on flat floor (the practice area, level before and after): 0.62 to 0.71 s in the air, no hanging, the forward speed
held at 36 through the landing with no jump in speed at all. The first run had jumped off the practice platform's
edge and caught it. What follows is the first wording.
**Landing from a running jump killed the run.** Running at 36 with W held, the speed fell **36 to 5 in one step** at
touchdown and took 0.4 s to climb back to 26. Measured at 13 frames a second, onto a floor 4 studs lower. **Not
sure of the cause:** the body sat at 1.5 studs above that floor for 0.3 s after touching, so it may have caught the
edge of the practice platform, which would be the map and not the landing code. To check on flat ground. To feel it:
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
- **Dash: its speed is written every step** (finding 1), so it starts and ends with a jump in speed by design. At 13
  frames a second a short dash is one or two steps long, which no rule can make smooth.
- **Air punch in a launch: moves like a cursor** (measured 2026-12-06, 15 drawn frames a second). Carried up by a
  launch at 19 studs a second across the floor, the punch took the body to 82 in one step, flew it 8.9 studs in
  0.12 s at an even 80 or so in a dead straight line (bend 0.1 %) with its fall almost stopped, then dropped it to 12
  in one step. Two speed jumps with nothing hit, and no arc. This is the one mover that plainly fails the realism
  checks. **Rebuilt 2026-12-06** as one push and a real arc (`design/air-punch-plan.md`, which has the play
  measurements): gravity stays on, the launch's own travel carries on underneath, and the speed fades after the
  strike instead of dropping.
- **Slam dive: a steep, steered fall** (same day). From the top of a running jump it dropped 11 studs in 0.25 s
  while its forward speed faded from 31 to nothing, bending 9 % off a straight line; the only speed jump was the
  floor. It stops the run, by design.
- **Q then Space (the aimed launch):** one push from 0 to 92 in a step, then a short low arc and a landing at 66.
- **Not measured:** a stunned fighter being carried through a string, blinks, thrown and fired objects, debris, and
  whether bodies lean and turn. All need a fight in an arena or drawn poses.

## What I could not do, and what it needs

1. **Any timing or pose measurement at your real frame rate.** It needs the test Studio window in front (which takes
   the keyboard from you), or Studio's "maximum frame rate" raised to 240 so a window that is not in front still draws
   at 60. That is your Studio setting; I did not touch it.
2. **A real round** (two fighters, an arena, ring-outs, a victim being hit). The arena is only in the real place,
   which another session was using.
3. **The reference videos.** Not measured at first. **Done later the same day** for GPO, Heroes Battlegrounds and
   (in part) TSB: `../refs-1/targets.md`.
4. **The sixty-situation grid.** Nine situations were run at first; three of those were lost to the round system
   taking the body (the recorder named the lock each time: `HT_RoundHold`). **Done later the same day for the keys:**
   54 situations, in `inputs.md`. The timing and pose half of the grid is still owed.

## Using the recorder yourself

Play in Studio as usual. Tap **X** when something feels bad and **C** when something feels good; "marked 3" shows for a
second. There is nothing to copy and nothing to remember before Stop: Studio keeps the marks in its log files.
Tell Claude "read my marks".
