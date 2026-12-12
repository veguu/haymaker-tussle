# Making each Q move feel like its own move, not the Shift dash (2026-12-07, for the owner's review)

Asked for: "ok the thing is now, that all the Q mobility movves just feel the exact same as the shift dash". Nothing
here is built until you agree it. The second half of the same message ("remove all afterimages on the dashes") was
fully specified, so it is done already: commit 87b1c11 takes the body copies out of every dash. The speed lines,
wind streaks and dust stay.

This plan comes before the animation plan for the same four moves (`ringout_mobility_anims_v1.md`). That plan's
beats are timed to today's runs. If the runs change shape as suggested here, I rewrite its timings to fit before any
keying.

## 1. Why they feel the same: measured, not guessed

I read the numbers from `CombatConfig.luau` and the code that moves the body (`SpecialController.runT`,
`MovementController`'s flight).

**The Shift dash.**
- From standing: 50 studs in 0.2 s. That is about 250 studs a second.
- Running: a burst of 70 plus 0.9 times your speed, up to 190, for 0.22 s. Its push is front-loaded (`Taper` 1.5).
- It leaves you running at 1.5 times run speed: "THE BOOST".
- Cooldown 1.8 s.
- Effect: the shared dash gust (`PropelGust`), plus a camera zoom (`DashZoom`).

**The four Q moves, all through the same function.**

| Move | Distance | Speed | Run time | Cooldown |
|---|---|---|---|---|
| Jet Dash | 28 studs | 95 | about 0.3 s | 7 |
| Claw Drag | 25 studs | 80 | about 0.31 s | 7 |
| Wingbeat | 28 studs | 90 | about 0.31 s | 8 |
| Roll | 22 studs | 70 | about 0.31 s | 6 |

Each one:
- ramps up over 0.14 s;
- holds one even speed in a straight line;
- stops at 12 studs a second;
- uses the same shared dash gust as Shift, the very same lines, streaks and dust;
- plays a stand-in clip (the dash punch, or an old clip from before the rework).

**What that adds up to.**
1. **A Q move is a smaller Shift dash.** It goes half as far, at about a third of the speed, and stops you dead
   where Shift boosts you. Then it costs four times the cooldown. On feel alone it is the worse dash, so it reads
   as the same thing done badly.
2. **All four have the same shape.** Ramp, a straight even line, stop. The only differences are a few studs and a
   few studs a second, which nobody can feel in play. Your movement rule says paths "curve under gravity, speed builds
   and decays, nothing floats". These runs are the opposite: dead straight, at one flat speed.
3. **They look the same as Shift.** It is the same effect, and a body in a stand-in pose that does not change during
   the run.
4. **Their attacking parts are hard to notice.** They happen to someone else, in a fraction of a second, with the
   stand-in effect.

So a new clip and new effects alone will not fix it. The body has to travel along a different **path and rhythm**
for each kit, one the Shift dash cannot do. The animation and the effects then sell that path.

## 2. The principle I suggest for all four (my reading, for you to agree or not)

Shift is the plain, instant, front-loaded burst. Every Q move should do at least one thing Shift cannot, and its
travel should have its own rhythm that you can feel with your eyes closed:
- **A different speed shape over time.** Building, pulsing, or one beat and then a glide, instead of Shift's burst
  that fades.
- **A different path.** An arc, ground-hugging strides, or steering during the move, instead of a straight line.
- **A different ending.** Momentum carried on, a skid, or a ready stance, instead of Shift's boost.
- **One special property that Shift lacks:** steering, carrying someone, air control, or evasion.

The moves stay "MAINLY movement" with their attacking parts as agreed, travel forwards rather than up, and keep the
keys aiming them. Every number below is a starting value for play testing, inside the balance ceilings. Following
"don't jump to extremes", each is about a third to half of the way from today, not doubled.

## 3. Each move

### Inferno: Jet Dash. A jet that builds, the opposite of Shift's burst

**What is wrong now.** It is a short burst along a straight line at one speed: Shift, only smaller.

**Intended feel.** A rocket being lit. Shift is fastest at the start and fades. The Jet Dash starts slower than Shift
and **keeps accelerating** for as long as it burns:
- it sets off at about 50 studs a second and builds to about 140 over about 0.45 s;
- that covers about 40 studs, the furthest of the four;
- **A and D steer it while it burns**, turning about 90 degrees a second, so you can curve round someone or back
  toward the arena;
- in the air it ignores gravity while it burns (the flat push the rework plan promised), then gravity takes over;
- it ends by keeping most of its speed: it leaves you at about 1.6 times run speed, easing off like Shift's boost
  but from higher.

That is the one Q where you **arrive faster than you left**.

**The attacking part stays as agreed:** whoever it passes within about 4 studs is shoved aside and singed. Because
it is still building speed when it reaches them, the shove can grow with the speed it has built. That is my
suggestion, and it is question 3.

**Based on.** Your words ("fire bursts from the hands behind the body and drives it"). The acceleration and the
steering are my invention, from how a jet or rocket pushes: thrust builds speed, it does not give it all at once.

**Acceptance check.** In play, do a Shift and a Jet Dash one after the other from standing. With the effects off you
should still be able to tell which was which from the speed alone: Shift jumps and fades, the Jet Dash builds. A
curved Jet Dash round a bot should be possible with D held.

### Beast: Claw Drag. Bounding strides, a pulse you can feel

**What is wrong now.** It is a straight, even run. Nothing in it says claws, or an animal.

**Intended feel.** An animal bounding on its claws. The run is **three surges**, one per claw bite:
- each surge is about 9 studs: a hard push on the bite, then a short ease-off before the next;
- the surges are about 0.13 s apart, for about 27 studs in about 0.4 s;
- you feel the rhythm "bite, bite, bite" in the camera and the speed.

It **hugs the ground**: it follows slopes and stays low. From the air it is one lunge forward and down that lands
into the strides. It ends in a **skid**: the speed bleeds off over about 4 studs with the claws dug in, not a stop.

**The attacking part stays as agreed:** the first fighter it meets is raked and carried to the end, then thrown.
With three surges, the catch is pushed in pulses too, so the carry reads as "being dragged" rather than slid along
with the Beast.

**Based on.** Your words ("the claws bite the floor and keep driving the body forwards ... ending in a skid of a few
studs"). The three-surge rhythm is my invention, from how a big cat or a dog gallops: each stride is a push and a
float, not an even speed.

**Acceptance check.** With the effects off, a Claw Drag should feel lumpy in a good way: three pushes you can count.
It should end in a visible skid. It should never be mistaken for a Shift, which is one smooth push.

### Dragon: Wingbeat. One beat, then a glide

**What is wrong now.** It is a straight, even run, with the "skim low" from the rework plan. On the floor it is a
dash with no wings.

**Intended feel.** One powerful beat, then a **glide**:
- the beat throws the Dragon forward and slightly up, about 4 studs at the top of the arc. That is still the low,
  forwards move the rework agreed, not the old 92 up;
- it then glides on with gravity reduced to about a third for about 0.7 s;
- the forward speed fades smoothly from about 95 down to about 40;
- the path is a long, shallow **arc**, about 32 studs in all;
- A and D steer gently during the glide.

In the air it **resets your fall**: a launched Dragon beats once and glides back toward the arena. That makes it the
best saver of the four, and the only one that lives in the air.

**The attacking part stays as agreed:** the gust of the beat shoves fighters in a short cone behind.

**Based on.** Your words ("one wingbeat drives the Dragon ... from the floor or the air. In the air it is the
Dragon's way back to the arena"). The glide with reduced gravity is my invention, from how a big bird beats once and
then glides. It also follows your movement rule: the path curves and the speed decays.

**Unsure.** "At most about 3 studs of rise" was in the agreed rework plan. 4 at the top of the arc slightly exceeds
it. Question 4.

**Acceptance check.** With the effects off, a Wingbeat should look like a hop that hangs and floats down, not a dash.
Launched off the edge, one Wingbeat should carry you visibly further back than a Shift does in the air.

### Trickster: Roll. Short, sharp and evasive

**What is wrong now.** It is a straight, even run of 22 studs: a slower Shift, in a backflip pose.

**Intended feel.** An evasion, not a distance move:
- **shorter and snappier** than today: about 16 studs in about 0.22 s, front-loaded like a real dive;
- it comes to a **dead stop in the ready stance**, so the Trickster can punch straight out of it. It hands you
  initiative, where Shift hands you speed;
- while rolling, the Trickster is **low**, so high attacks pass over. As a stronger option, the roll could dodge
  hits outright for its middle 0.15 s (question 5).

**The attacking part stays as agreed:** the firecrackers are left at the take-off point, unchanged. Rolling away from
someone who is chasing you leaves the firecrackers in their face, which makes the roll an escape that punishes.

**Based on.** Your words ("a low dive roll ... the firecrackers stay at the take-off point"). The shorter length,
the dead stop and the low or dodging body are my invention, from how dodge rolls work in Roblox fighting games
(Deepwoken's roll is the well-known one). It is not from a reference of yours.

**Acceptance check.** In play, roll out of a bot's punch: with the dodge, the punch misses. Without it, a high punch
should still miss the low body. Straight after the roll, an M1 should come out with no wait.

## 4. Shared changes that help all four

- **Take the Shift dash's own effect off the Q moves now.** Today all four play the shared dash gust, the very same
  lines, streaks and dust as Shift. That alone makes them look like Shift. I suggest that until each kit's own
  effect is made, a Q move shows no dash effect, or only a dust puff at the take-off. Question 1.
- **Their own camera.** Shift zooms the camera (`DashZoom`). The Q moves do nothing to it. Each can get a small
  camera touch that fits its rhythm:
  - the Jet Dash: a slow push-in as it builds;
  - the Claw Drag: a small bump on each bite;
  - the Wingbeat: a lift and a float;
  - the Roll: nothing, it is quick.

  These are code, not art: tunable numbers in `Config`.
- **Speed shapes as pure rules.** Each move's speed over time and path (build, pulses, beat and glide, front-loaded
  dive) is written as pure Luau in `Core/` with a spec, so tests check the studies and timings before Studio. The
  flight code just follows them.

## 5. What it needs from the project, what is mine, what is yours

- **Code, mine to do once you agree.**
  - the speed shapes in `Core/` with specs;
  - the flight following a speed curve, with steering and with reduced gravity for the glide;
  - the dodge window, if you pick it (on the server, because the server decides hits);
  - the camera touches;
  - removing the shared gust from Q.
- **Numbers.** All starting values in `CombatConfig`, on the Feel tab where the others are, for play tuning.
  `tests/Balance.spec.luau` keeps the carries and throws inside the ceilings.
- **The animation plan** (`ringout_mobility_anims_v1.md`) gets its beat timings rewritten to the new shapes. Its
  ideas mostly fit already: the Jet Dash's hands back, the Claw Drag's alternating claw strides, the Wingbeat's beat
  and glide, the Roll's quick tuck.
- **Studio.** None for this plan. One play-test visit to check that the four shapes are real and to measure them
  against Shift.
- **Unsure.**
  - Whether steering during a Jet Dash or Wingbeat makes them too strong as savers. The play test and the balance
    sheet will show.
  - Whether the 7-second cooldowns still feel fair once the moves are better than a Shift dash. They should feel
    worth the wait now, rather than feeling like a worse Shift.

## 6. Questions for you

1. **The shared dash effect on Q moves.** Remove it now, so a Q never looks like a Shift, leaving them bare until
   their own effects come? Or keep it as the stand-in? My suggestion: remove it, and keep only a dust puff at the
   take-off.
2. **The four shapes.** Jet Dash builds and steers. Claw Drag bounds in three surges. Wingbeat beats and glides.
   Roll is short, low and evasive. Do these match what you pictured, or does any kit's feel differ in your head?
3. **The Jet Dash shove.** Should it grow with the speed the dash has built (a late hit shoves harder), or stay one
   fixed shove? My suggestion: grow with speed.
4. **The Wingbeat's rise.** About 4 studs at the top of its arc, a little over the 3 the rework plan agreed? My
   suggestion: yes, the arc is what makes it a glide.
5. **The Roll dodging hits.** Low only (high attacks pass over), or a real dodge window of about 0.15 s in the
   middle? My suggestion: the real dodge. It gives the Trickster's Q a job no other move has, and the 6 s cooldown
   stops it being spammed.
