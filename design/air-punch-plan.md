# The air punch moves like a thrown body, not a cursor: design plan (2026-12-06)

**Agreed by the owner on 2026-12-06 ("Yes, build it": the arc, a miss carries you past, weaker upward reach, no
reference video) and built the same day.** The rules are `Core/AirPunch` with `tests/AirPunch.spec.luau`, the numbers
`Config/CombatConfig.AirPunch`, the body's side `MovementController` (its `lunge`). The old glide is still there behind
the Feel tab's "Air punch flies an arc" (0 old glide, 1 arc), and was checked to come back when switched.

**Where the build differs from the plan below, and why.** Each came out of the play test, not out of taste.

- **The ceiling is 95, not 80.** At 80 a throw from rest fell 2 studs short of the 16 stud level reach this plan also
  promised to keep; it needs 93.
- **The fade is a share of the speed each second (5, plus 12 studs/s every second), not a steady 120.** At the ceiling
  a steady 120 carried a miss 37 studs, outside this plan's own "8 to 20". Now a miss carries about 7 studs after a
  gentle push and 17 at the ceiling; 15.9 measured in play.
- **In a launch the 70 % is given up over the push's build, not at the click**, so the softening is a bend and not a
  jump. The launch still ends at 70 %.
- **In a launch the push never fights the rise.** Worked out "to arrive", a level aim took a body rising at 113 studs
  a second to falling at 29 in two frames: the punch cancelled the launch, against the 2026-12-03 decision. Now a body
  a launch is still carrying up keeps 70 % of its rise; the push only bends its path sideways (or lifts it).
- **A slow screen pushes harder instead of reaching less far.** The push is worked out one frame after the click. At
  12 frames a second that left so little time that a throw reached half way. How far it reaches is now decided as if
  it had its whole windup, and it may push up to 1.5 times the ceiling to get there in the time left.
- **Near the floor no push is spent on lift.** A body falling fast just above the floor, aiming at a fighter standing
  on it, was spending most of its push holding itself up, which the floor does anyway.

**Checked in play (a stand-alone place, practice dummies, a window drawing 12 to 15 frames a second).** At the moment
of the strike the body was 0.9, 1.0 and 0.5 studs from where it was thrown at a level aim, one 6 studs above and one 6
below; 0.2 studs when dropped onto a dummy, which the server counted as a hit and which cut the forward speed from 64
to about 20; 0.4 studs when thrown sideways at 50 by a launch. Fall speed grew by 193 to 205 studs a second each
second, 0.00 to 0.06 s hanging, 0.00 s level. In a launch the rise carried on (119, then 90, 67, 49), the launch's
sideways travel came back as the push faded (92 before, 46 after), and a second punch in the same launch added no
push. **Not checked in play:** the same at 60 frames a second (it needs the window in front); there the tests stand in:
a 12 stud throw changes the velocity by about 12 studs a second a step. At 13 frames a second the build is two frames
long, so each still changes it by 30 to 50, where the old glide changed it by 64 to 94 in one.

**Two things the play test turned up that are yours to judge.** A body already falling fast reaches less far at a
level aim (falling at 42 it covered 9.6 of 11.7 studs): the push has to fight the fall first. And out of a launch the
arc brings you back about 12 studs further over the first second than the glide did, by my arithmetic, because the
push now fades instead of stopping dead.

What follows is the plan as it was agreed. It changes how the body travels during an air punch and nothing else: not
its animation, its effects, its sound, its hit area, when the server counts the hit, or its place in the string.

## What the air punch is today, read in the code

A punch thrown while the feet are off the floor, other than in your own jump (there M1 is the slam), is the air punch.
In practice it is what a fighter does after being launched, or after running off an edge. It aims at the locked-on
fighter if one is within 19 studs, else the fighter under the cursor, else the spot the cursor is on, and never
further than 16 studs (`MovementController.luau`, `airPunchGoal`). Then for 0.18 s the movement script writes the
body's whole velocity every frame as "straight at the aim, at one speed" (up to 89 studs a second), with gravity
switched off and whatever the body was doing before thrown away. When the 0.18 s is up it writes the velocity again:
15 % of the glide's speed, or, out of a launch, 70 % of the launch (your decision of 2026-12-03 that an air punch
softens a launch and does not cancel it, and only the first one in each launch).

It has had two lives. On 2026-11-05 it was a small push (17 to 24 studs a second) for getting back to the arena. On
2026-11-15 it replaced the dive kick and became a glide that reaches a target 16 studs away. So reaching what you aim
at is the point of it, and has to survive.

## What is wrong, measured

With the feel recorder (`study/feel/audit-1/report.md`): a body being carried along at 19 studs a second went to 82 in
one physics step, flew 8.9 studs in 0.12 s in a line that bent 0.1 %, with its fall all but stopped, then went from 76
to 12 in one step. Nothing was hit at either jump. Against your rule ("gravity would never allow things to float or
fall in just a straight line ... all movement needs to be based in realism") it fails three ways at once: speed that
changes in no time with nothing to cause it, a path with no curve, and no gravity. It also breaks the rule you set in
combat study 2, that a body is moved by one push and physics carries it, never by writing its speed each frame.

## The intended result

**One push, then a real arc.** At the click the body gets a single push, and from then on only physics moves it:
gravity pulls the whole time, so the path is a curve. The push is not aimed "at the target" but worked out, as you
would throw a ball, so that the arc it starts ends with the fist 2.5 studs short of the aim at the moment the punch
strikes (0.22 s after the click, the windup the server already gives an air punch). A target level with you is
reached on a shallow arc that rises a little and comes down onto it. A target below you is dropped onto. A target
above you takes more of the push to reach, and one too far above is not reached at all.

**The push is added to what the body is already doing.** Its own travel is kept, not thrown away: the push is only the
difference between how it is moving and how it needs to move to arrive. A body already going toward the target needs
a small push; one flying away needs a large one. The push has a ceiling, 80 studs a second of change, a little under
the 89 the glide could reach. If the arc would need more, the punch gets the full 80 along the same line and falls
short, the way a throw that isn't hard enough does.

**It builds, it doesn't snap.** The push comes in over about 0.08 s, so on a normal screen no single step changes the
speed by much more than the recorder's 15 studs a second line. That short build is the body's effort, and it is the
one place this plan exaggerates: nobody can push off thin air. Your accepted reading was "realistic shape, exaggerated
size", and this is the size.

**Nothing is written at the strike.** If the punch connects, the body's forward speed drops to 30 % at that moment:
it hit something, which is the one honest reason for a speed to change at once. If it misses, the body keeps flying
on its arc, losing the lunge's speed at 120 studs a second each second, so a missed air punch carries you about 8 to
20 studs past where you aimed. A miss is now a commitment and not a free reposition.

**In a launch, your decision of 2026-12-03 stands.** The first air punch of a launch cuts the launch to 70 % at the
click and adds the push to what is left, so the path bends from "being thrown away" toward the aim: this is the
"softening", now visible as a curve. Any later air punch in the same launch strikes with no push at all, as today.

**It takes its own time at any frame rate.** One push and physics is the same on a fast screen and a slow one. The
arithmetic goes in the rules folder as its own function with tests at 15, 30 and 60 frames a second, like the dash.

## What it changes in play

Reach on the level stays 16 studs. Reach upward gets shorter, because gravity now takes its share: today the glide
climbs 16 studs toward a cursor spot as easily as it travels 16 along, which makes it a free climb back toward the
arena. On 2026-11-05 you decided a low hit off the edge should stay a reliable kill; the arc brings the air punch
back in line with that. A fighter knocked off who aims an air punch up at the rim will reach less far than before.

## What it needs from the project

The aim function, the reach, the windup and the 70 % rule are all there and are reused. The glide's own code in
`MovementController` (starting it, stepping it, ending it) is replaced, not patched. The gust effect and the punch's
clip are started by other scripts and are not touched; I will check at build that neither reads the glide's
direction.

## Acceptance check

With the recorder, an air punch at a target 12 studs away and level: no step changes the speed by more than about 16
studs a second except a hit; time in the air shows 0.00 s hanging and 0.00 s level; the side view of the path is a
curve whose fall speed grows by about 196 studs a second each second; and at 0.22 s the body is within 3 studs of
where the glide used to put it. The same from 6 studs below the target and from 6 above. The same again with the
window drawing at 15 frames a second. And in a launch: the path bends, the launch is 70 % of what it was, and a
second click adds no push.

What I can't check: whether it still feels reliable to land. That is yours, with the old glide a switch away on the
Feel tab while you compare.

## What this is based on

The measurements and the code are the game's own. The arc is projectile motion: the physics of a thrown ball. That a
mid-air lunge exists at all, with a short build and a fade, is how air dashes work in fighting games in general, from
my own knowledge and not from a clip I measured: none of the three reference videos shows an air attack. The 80, the
0.08 s, the 30 % and the 120 are my starting numbers.

## Questions for you

1. **A real arc worked out to arrive at the target, as above?** I recommend yes.
2. **Or the cautious version:** keep the straight glide's path and timing, only ease its speed in and out and let
   gravity act at half strength so the line sags a little. Less change, less real. Say if you would rather start
   there.
3. **A missed air punch carries you past your aim.** I recommend yes: it makes a miss cost something.
4. **Weaker upward reach**, in line with your edge-kill decision? I recommend yes.
5. **Is there an air attack in a game you like that I should measure first?** If you name a video I will read it
   frame by frame before building.
