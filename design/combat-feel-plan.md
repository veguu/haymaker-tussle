# Finding what makes combat feel wrong: design plan (2026-12-05)

**Agreed by the owner on 2026-12-05 ("Yes, build it", with the recommended answers to the six questions).**
Piece 1, the recorder, is built and proven in play. Pieces 2 and 3 were run in part: the first findings and what
stopped the rest are in `study/feel/audit-1/report.md`.

What was built differently from the text below, and why:
- The body is sampled after every physics step, not every drawn frame, and each sample carries the length of the
  drawn frame it fell in. Studio draws a window that is not in front at a quarter of its rate, and the game's
  movement steps on drawn frames, so the two rates have to be told apart.
- Marks do not need "tell me done before Stop". In Studio every finished mark is printed to the Output, which Studio
  keeps in a log file on disk; `lune run feel_pull` collects them and `lune run feel_marks <folder>` reads them.
- The camera's position is not recorded.
- The files: `Config/FeelLog`, `Core/FeelLog` (the memory and the rules of a mark), `Core/FeelRead` (finding the
  faults in a mark), `shared/FeelTap` (the one line other scripts call), `FeelLogService`, `FeelLogController`, and
  a "Feel recorder" section on the panel's Test tab.

This plan makes no animation, effect, sound or model, and it changes no combat rule and no feel number. It builds the
tools that find the faults and rank them. Each fix that follows gets its own short plan, because most of them are
design choices that are yours.

Every statement about the game below was read in the code on `combat-study` at `b6115ac`, and the most important ones
I read a second time myself at the lines given. None of it has been measured in play yet. Where I say "I expect", that
is a prediction from the code, and the audit is what tests it.

## What it is for

You said the combat is janky, not smooth, doesn't seem balanced and isn't immersive, with too many problems to name. I
can't feel a button press, so today the only way a fault reaches me is you describing it, and feel doesn't go into
words. This plan replaces describing with three things: a key you tap when something feels off, a set of measurements I
run alone, and a written standard for "moves like a real thing" that I can check with numbers. Balance is left out on
purpose: it needs the rules you intend, which is a separate conversation.

## What I found while checking

**Nothing records a fight.** There is no log of inputs, states or movement anywhere in the game. The closest things are
the server's debug prints (`CombatService.luau:198`), the Feel tab's printed line, and a one-second position history the
server keeps for lag (`SpeedAuditService.luau:27`). A trace I wrote by hand on 2026-11-29 found three movement faults in
one run that 642 tests had passed (vault, `56 Field Notes/Playtesting Through Studio MCP`, section 19), so the method
works. It was never made part of the game.

**A fighter has no single list of states.** What you can do at any moment is decided by about a dozen separate flags
set by different services, plus hidden modes inside the movement script (dashing, diving, gliding, sliding, being
dragged). Which move may follow which is written as scattered checks. So a refused input has no one place that says why
it was refused. That is a likely home for "janky", and it is why the recorder has to listen in several places.

**Punches and dashes start when you let go of the key, not when you press it** (`ComboInput.luau:204-212`). The length
of your own click is added to every punch and every dash. Holding is how charging works, so this is a design matter,
but the recorder will show how many hundredths of a second it costs you.

**Your older movement rule is not followed everywhere.** In combat study 2 you set the rule that players are never
moved by writing their position or speed every frame, only by one push that physics then carries. Today the Q dash, the
air punch, the dive and every launch rewrite the speed each frame, and a fighter stunned inside a punch string has
their position placed each frame toward a spot (`MovementController.luau:1090`). Part of your realism remark may be this.

**Movement is stepped once per drawn frame, not once per physics step** (`MovementController.luau:846`). The code's own
comments record three bugs caused by long frames, at 8 to 15 frames a second. Your PC runs Studio slowly, so some of what you
feel may be the frame rate and not the game. The recorder stores the length of every frame so I can tell them apart.

## Piece 1: the feel recorder and the "felt bad" key

While you play, the game keeps the last six seconds of the fight in memory and throws away anything older. When you tap
**X**, it keeps the four seconds before the tap and the one second after, numbers the mark, and shows a small "marked 3"
for a second so you know it took. I chose four seconds before because people tap half a second to a second late, and the
cause is often a second earlier still: the punch that didn't come out, not the hit you then took. X is free today; so
are Z, C, B, N, M and H. I suggest **C** as a second key for "that felt good", because a handful of good moments tells
me what to protect and gives the bad ones something to be compared with.

What it writes down, every drawn frame: the time on the clock the server shares, how long the frame took, where your
body is, its speed and direction, which way it faces, whether it is on the floor, which movement mode it is in, where
the camera is, and the same position and speed for the fighter you are locked onto or nearest to, as your screen shows
them. What it writes down as it happens: every key and mouse press and release; what the game turned that into, or that
it refused it and which check refused it; an input that was held in the buffer, and whether it then fired or ran out;
every punch and flinch clip starting and stopping, with its blend time; every freeze on a hit and how long it lasted;
every message sent to the server and every answer, so the round trip is known; and every change of a state flag on you
and on your opponent. The server keeps its own six seconds per fighter: the request arriving, accepted or refused and
why, when the windup began, when contact was found, when it was decided, what landed, the stun and the launch. On a
mark the two are joined on one clock.

To give reasons for refusals, the checks that today answer only yes or no will also name the reason, for the log only.
No rule changes. When the recorder is off, each hook is one true-or-false test, and every hook is wrapped so a fault in
the recorder can never stop a punch. Only people who can open the admin panel can use it, and the server checks that on
every request. Its controls go in a new section of the existing **Test** tab (recorder on or off, the number of marks,
a button to clear them). I would not add a fifth tab: the tab strip is built for four (`AdminController.luau:274`).

Getting the marks to me: in Studio I read them straight out of the running game with the Studio tools before you press
Stop, and save them to `study/feel/sessions/`. So the routine is: play ten minutes against bots, tap X when something is
off, then tell me "done" before stopping. Each mark also prints one short line to the Output as a backup.

What I do with them: a reader script turns each mark into a plain timeline, for example "pressed M1, released 0.09 s
later, refused: 0.05 s of recovery left and outside the 0.12 s buffer, pressed again 0.21 s later, punch came out". Then
it groups the marks by what they share: an input that was swallowed, a hit that showed late, a speed that jumped in one
frame, a body that snapped to a place, a pose that popped between two clips, a frame that took too long, or nothing
found. You get that list, biggest group first, and for each group either a ten-second recipe to feel it again or a
blind A/B on the Feel tab. You answer by picking, never by describing. For a "nothing found" mark I show you its
timeline and ask one multiple-choice question.

**Acceptance check.** You play a round, tap X five times and C twice. "marked 1" to "marked 7" appear, the game runs no
slower with the recorder on, and afterwards I can tell you, for each of the seven, what you pressed in the four seconds
before it and what the game did with each press. If I can't do that for a mark, the recorder is not done.

## Piece 2: the transition audit (mine, without you)

Jank mostly lives between moves. I drive the real controls with the Studio input tools, recorder on, through about
sixty situations, three runs each: one starting state (standing, walking, top speed, inside the recovery of punch 1, 2
and 3, the moment recovery ends, after the finisher, mid dash, just after a dash, rising and falling in a jump, the
landing frame, sliding from a knock, launched, stunned in a string, blocking, charging) and one input (a tapped punch,
a held punch, Q, Space, F, R, T, or a full turn-round).

For each I measure seven things. First, how long from the key to the first frame anything visibly changes, flagged
above two frames at 60 a second (about 0.035 s), and how long until the move is plainly under way, flagged above 0.10 s;
for release-fired moves I give both the time from the press and from the release. Second, whether the input came out,
was queued and came out late (flagged above 0.25 s), or was swallowed, and whether that is an intended rule. Third, the
jump in pose where one clip hands over to the next, flagged when a limb turns more than one and a half times as far in
that one frame as it does in any frame inside either clip. Fourth, any change in speed of more than 15 studs a second
in one frame that is not a collision. Fifth, any frame where the body moved more than half a stud further than its
speed explains, which means something placed it. Sixth, the dead time between a move's last useful frame and the first
frame a new input is accepted. Seventh, on the attacker's screen, the gap between the fist arriving and the victim
reacting. All seven thresholds are starting values to be adjusted once I see the spread.

For targets I measure the combat references already on disk at their full frame rate (`study/refs/combat_games/video/`:
GPO Iron Fist, TSB Garou, JJS Yuji): frames from first motion to contact, the freeze, how far and how long the victim
travels and along what curve, and recovery. A video can't show the delay from a key press, so that one uses the
two-frame standard from the vault (`47 Game Feel and Juice/Input Responsiveness Buffering and Coyote Time.md`). This
replaces the two recordings I asked you for: I only come back for one if a number I need is in none of these.

**Acceptance check.** A report in `study/feel/audit-1/` with every situation, its seven numbers and the frame rate they
were taken at, and a ranked list of faults in plain words, each with the file and line that causes it and a recipe you
can follow in ten seconds to feel it. You tick each as "yes, that bothers me", "no" or "can't tell".

## Piece 3: the physical-motion check (your realism rule)

Your words: "everything must move in a spiral not just linear ... gravity would never allow things to float or fall in
just a straight line ... all movement needs to be based in realism". My reading: realistic in the **shape** of the
motion, still exaggerated in its **size**, as anime does. I would turn that into five checks I can run on recorded
movement. One: nothing changes speed in zero time unless it hit something; starts build and stops fade. Two: whatever
is in the air is under gravity the whole time, so it slows as it rises and speeds up as it falls, with no hovering and
no flat flight. Three: a path bends whenever a second force acts on it (gravity, steering, a glancing hit) and is
straight only on flat ground after one push. Four: bodies and objects turn as they travel: thrown things spin, a
knocked body leans and its limbs trail, and turning takes time. Five: everything on screen falls by the same gravity
unless we chose otherwise.

What I expect it to find, from the code. The **knock slide** is one push followed by a steady loss of 60 studs a second
each second (`Momentum.luau:255`), which is how real sliding friction behaves, so the path is right; the body, though,
stays bolt upright with only a 30-degree tilt spring, and I think that is what reads as fake. **Launches and jumps** are
true gravity arcs. The **air punch** flies in a dead straight line at constant speed with gravity off for 0.18 s, then
drops to 15 % of its speed in one frame (`MovementController.luau:1226-1231`): it fails checks one and two. The **Q
dash** is a straight line that can't be steered and starts at its top speed. The **stunned victim** in a string is
placed, not pushed. **Blinks** cross 22 studs in 0.08 s and snap. The **Sniper's air shot** hangs in the air.
**Fireballs and other shots** fly straight at constant speed with no drop and no spin (`KitFx.luau:430-454`). **Debris**
is the best of the lot: thrown pieces follow a real arc and spin, though crater rocks rise and sink on a timer. And
three gravities are in use at once: bodies fall by the place's own gravity, crater and floor debris by 120, and kit
model chunks by 30 (`Crater.luau:23`, `KitModels.luau:55`). I have not yet read the place's gravity value.

Each mover gets one of three verdicts: moves like a pushed body, moves like a cursor, or unreal on purpose (a teleport,
a freeze). The fixes are not designed here. When they come I move a third to half of the way first, as you have told me
before.

**Acceptance check.** One page listing every way the game moves a body or an object, with its path drawn from above and
from the side out of recorded positions, its speed over time, and its verdict against the five checks. You should be
able to look at the air punch's side view and see the flat line.

## Order and size

Piece 1 first, since the other two use it: one rules module with its tests, one client script, one server script, about
a dozen one-line hooks, a section on the Test tab and two remotes. I give Codex the rules module and its tests, and a
review of the finished change. Then pieces 2 and 3 in one run of Studio sessions, by me, with no helpers. Then your
ten-minute session. You get one report at the end with the three lists joined and ranked.

After that the fixes go one move at a time, starting with a single punch on a still dummy, then the string, then being
hit, then movement, then one skill.

## How I check my own work

The repo's gate (build, rule tests, lint, format) for the recorder, with tests for the rolling memory, the joining of
the two clocks and the admin check. `tools/sync_guard.py` before any Studio session. A run is thrown away if Studio lost
focus or drew no frames, both of which have fooled me before. For the recorder itself: I press a known sequence with the
input tools and confirm the timeline shows the same keys at the same times.

What I can't check: whether a fault I measure is one you feel. That is what your ticks are for.

## What this is based on

The 2026-11-29 hand-made trace and its lessons, and the vault's game-feel notes for the thresholds: research. The
tap-to-mark key, the "felt good" key, the grouping of marks, the seven measurements and the five realism checks: my own
invention, not taken from a reference.

## Not sure of

How much data the Studio tools return in one read; I will split it if needed. Whether Studio on your PC is fast enough
for timings to mean much: every number carries its frame rate, and if it is under about 40 I will say the timings are
rough. Whether the study's wall bounce that leaves 1.3 times faster than it arrived is still in the game; I haven't
looked.

## Questions for you

1. **X for "felt bad" and C for "felt good"?** I recommend both.
2. **Is "realistic shape, exaggerated size" the right reading?** If yes, hit freezes and blinks stay as they are, being
   deliberate. I recommend yes.
3. **The knock slide stays upright, as you picked, and realism comes from the body reacting** (lean, skid, trailing
   arms, a turn from an off-centre hit) rather than from lifting or tumbling the fighter? I recommend yes.
4. **Shots made of energy (fireball, beam) may fly straight; shots made of matter (arrow, cube, rock) must arc and
   spin?** I recommend yes.
5. **Does the realism rule cover animation and effect particles too?** I assume yes. This plan measures only bodies and
   objects; animation and effects get the same five checks when I next work on them.
6. **Fixes one move at a time with you trying each, instead of one test at the end?** I recommend yes for feel, and
   keeping the single end test for balance.
