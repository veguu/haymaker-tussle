# The air punch moves like a thrown body, not a cursor: design plan (2026-12-06)

**Not agreed yet. Nothing is built.** This changes how the body travels during an air punch and nothing else: not its
animation, its effects, its sound, its hit area, when the server counts the hit, or its place in the string.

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
