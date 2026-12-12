# The dash as a push: design plan

Design plan, 2026-12-07, for your review. Nothing is built. It answers what you said after the distance cut:

> "yes, but also i think were going at it the wrong way. the dash shouldnt be a speed boost, but rather a PUSH in the
> direction you are going as if you were suddenly propelled. the propulsion must be heavy and also controllable."

References you sent: the Solo Leveling "Dash" skill short (`Dbm6SBghSTk`) and Sung Jinwoo vs the Ant King
(`IrHTT2IEKpE`). This plan **replaces the dash parts of `design/impact-and-windup-plan.md`** (its "dash is a little too
strong" cut and the boost numbers in Part 1). Your "yes" to "a third shorter at 100" is kept as the size target: the
push below is tuned so a dash at 100 travels about a third less than today. Your latest words win where they clash with
older ones: in `design/run-and-keys-plan.md` you said "pressing shift will sorta boost your speed temporarily". That
boost is what this plan removes, so I am reading your new words as replacing it.

Saved notes I followed: the dash pose row in the vault's `63 VFX Creation/VFX Reference Library.md` (your five dash
videos of 2026-11-27 and your words "the body should be compressed before the leap, like a runner bracing for a sprint
or a swimmer", "legs placed forward in front of the torso"); `memory/movement-realistic-curved-not-linear` (speed
builds and decays, nothing floats); `memory/knockback-bumper-car-slide` (the A/D steering you already liked on the
knock); `memory/dont-jump-to-extremes`.

---

## What is wrong now, and how to tell

Today's dash is not a push. It is a **path the game drives you along**. On the press the code works out a straight line
(your travel, or the way you face from rest), a length (the burst speed times 0.22 s), and a speed curve along it; then
for 0.22 s it sets the body's velocity every frame to whatever the curve says. Your keys do nothing during it: you
cannot bend it, you cannot brake it, it cannot be pushed off course. When the line ends, the game hands you a running
speed of at least 75 (the boost) and lets that coast down.

You can tell it is a path in three ways, all of which you have felt:

1. **It has no weight.** A real push puts force into a body and the body *carries* it. Here nothing is carried: the
   body is on rails, and the moment the rails end it switches to a different rule (the boost). There is no single
   moment where the force goes in and then the body lives with it.
2. **It isn't controllable.** For a fifth of a second you are a passenger. Then you are running again.
3. **It goes too far at speed**, because the boost keeps whatever speed you had (worked out in the other plan: about
   185 studs in 2.2 s from 100).

## What the references show

I read both videos frame by frame (the short at 15 frames a second; the fight scanned at 3 a second, then the
push-offs at 12). They are anime, so their timing is stretched for drama; what I take from them is the *order of
events and where the weight shows*, not the seconds.

**The short (Dbm6SBghSTk), the "Dash" skill:**

- **The load.** He drops into a sprinter's crouch: knees deep, body folded forward, one hand near the floor, the back
  foot planted hard behind him (2.4–4.8 s, held for drama). Nothing moves yet. Then thin white wind streaks lift off
  his back, the first sign of the release (4.0 s).
- **The push.** The camera goes to the foot: it drives down and back, and **the floor breaks under it**: cracks, slabs
  lifting, chips flying back (6.6–7.1 s). The force is shown going *into the ground*, not as a glow on the body.
- **The flight.** The next wide shot already has him tiny and far away (7.1–7.3 s): most of the distance is covered in
  the first instant. In the launch close-up (10.4–11.0 s) his body is almost horizontal, head first, arms swept back,
  radial speed lines round him.
- **The stop.** He arrives with one leg thrust out in front and the heel dug in, skidding, with sparks and grit
  thrown up off the heel (11.6–11.9 s). He does not ease to a stop: he *brakes*, and the brake is a visible effort.

**The Ant King fight (IrHTT2IEKpE):**

- At about 4:54–5:05 Jinwoo dashes in low with his daggers: body tilted far forward, close to the floor, and the
  ground behind him bursts into rock and dust as he leaves.
- At 1:41–1:45 it is the Ant King being flung, not Jinwoo dashing, but it shows the same weight from the other side:
  he hits the floor, bounces, and **skids with his claws dug in**, rocks kicked up, a long dust wake. A heavy body
  keeps going and has to be dragged to a stop. (This also belongs with the "hit that lands" part of the other plan.)
- I could not find a side-on shot where Jinwoo's position can be read frame by frame, so the speed curve below is my
  own physics, checked against your "a third shorter" answer, not measured from these clips.

**What I take from them:** a push is *load → one shove → carried speed → a braking stop*. The force is shown at the
feet and the floor. The speed is highest at once and the rest of the move is the body carrying it and fighting to
shed it.

---

## The intended result, beat by beat

### Beat 1: the load (0.08 s, the windup from the other plan)

On the press, the body drops into a short sprinter's crouch: hips down about half a stud, torso tipped forward,
the back foot planted. The speed you had keeps going through it (you don't stop to crouch; a running body crouches
into its stride). This is the readable "something is coming" you asked for, and the window the other plan opens for
combo presses. 0.08 s is the starting value; the reference holds it far longer, but that is anime drama, and a dash
must stay a dodge.

### Beat 2: the shove (one instant)

At the end of the load the game **adds speed to the body** along the way you are going. Not "sets you to a speed",
not "moves you along a line": it adds a push to the velocity you already have, the way a kick off a wall would. The
push goes in over 0.05 s (three frames), so the start reads as a drive off the foot rather than a teleport.

- From a run at 50: the push takes you to **130 studs/s**.
- From faster: the push still adds up to 80, but the result is capped at **130**. So a dash at 100 reaches 130, not
  180. This is what cuts the long dash at speed.
- From rest: the push is **100 studs/s** in the way you face (a little bigger than the running push, because there is
  no running speed under it).

At the shove, the floor takes the force: a dust burst kicked backwards off the planted foot (the approved
`SwirlPuff` dust, from the library), and the camera's FOV kick from the other plan. No glow on the body.

### Beat 3: the carry (about 0.8 s)

From here the body is **yours, not the game's**. It is moving fast, and two things act on it:

- **Drag that is heavier the faster you go.** Every second it loses 40 studs/s, plus 2.5 × whatever it is above the
  running speed. At 130 that is 240 studs/s lost per second; near 50 it is only about 40. So the top speed falls off
  quickly and then the body glides the last part back to a run. That curve is what makes it feel like a heavy body
  carrying a shove, rather than a rocket that burns and stops.
- **Your keys.** The body turns toward the key you hold, at the turn rate the running already uses at that speed
  (125 °/s at 100 and above, faster as it slows). So you can bend a dash into an arc, but at full speed the arc is
  wide: a heavy body doesn't turn on the spot. Holding against your travel brakes it at the normal brake rate
  (110 studs/s per second, on top of the drag), so you can cut a dash short if you see you'll overshoot or fly off
  the edge. Letting go of every key does not stop it; it carries on with the drag alone.

The body leans into the push: torso tipped forward, low, legs reaching, as in your dash-pose references. How far it
leans follows the speed, so the lean comes up on the shove and settles as it slows.

### Beat 4: the brake (the last 0.15 s or so)

When the speed falls back near a run, the body **plants a foot forward and skids**: leg thrust ahead, heel dug in,
torso pulled back up, a short grit trail off the heel. Then you are running at 50 (or standing, from a standing dash)
with **no boost left over**. If you pushed against your travel, the brake pose comes in early and the skid is longer.

### What this gives, worked out (starting values, all on the Feel tab)

I ran the numbers above through a small simulation (1/240 s steps). These are the distances to compare with today:

- **From a run at 50:** you are back at running speed after about 0.8 s, having gone about **22 studs further** than
  you would just running (today: about 28 further, with the boost).
- **At 100:** about **134 studs in 2.2 s** (today about 185): about 27 % less, close to the third you agreed to.
- **From rest:** about **30 studs**, over about 0.85 s (today 50 in 0.2 s). This one shrinks the most, because a
  standing dash today is a 0.2 s blink and a push from rest naturally travels less. If it feels too short, the
  standing push (100) is the one number to raise.

The settings: `Dash.Push` 80, `Dash.PushMax` 130, `Dash.StandingPush` 100, `Dash.PushOnset` 0.05,
`Dash.Drag` 40, `Dash.DragPerSpeed` 2.5. The burst, taper, BoostExit and ExitSpeedShare settings go away.
The cooldown stays 1.8 s.

---

## What it needs from the project

- **No Studio** for the rules. The push and the drag are a pure rule in `src/shared/Core/` with a spec (how much a
  shove adds, the cap, the drag per step, the distance it covers, the brake), and the server checks the dash against
  the same rule as it does today.
- The client's movement code: the dash stops being a `Fly` (a path) and becomes a velocity it adds, then leaves to the
  normal movement step with the drag and the turning switched on. The knock already works like this (a speed that
  decays and A/D that steer it), so most of the machinery exists; I'd reuse it rather than write a second one. I
  have not yet checked how cleanly the knock's code can be shared, so that is the first thing I'd read.
- Things that ride on today's dash and must keep working: the dash attacks that catch a body on the path (they look
  along the dash line; with a curved dash they must look along where the body actually went), the kit skills that
  cut the end of a dash (`CutDash`), the wall stop, the edge of the ring, and the dash-to-skill cancel windows.
- **Animation, in Blender:** three new pieces of body motion: the crouch load, the lean while carried (one pose,
  blended by speed), and the foot-plant brake. They are made in Blender, following the dash-pose references, and
  each one is checked on its own before the next.
- **Effects, from the library only:** dust kicked back at the shove (the approved `SwirlPuff`), and a grit trail at
  the braking heel. The speed lines from the other plan stay. No new effect is made from scratch.
- **Studio** for the play test: dash from a run, from 100 and from rest; bend one into an arc; brake one short;
  measure each distance against the numbers above.

## What I'm unsure of

- **Whether 130 feels fast enough.** Today's burst peaks at 175–250 for a few frames. A push that tops at 130 and
  then carries may *feel* slower even though it is heavier. If it does, raise the cap a little, not the push.
- **Steering might make it too safe.** A dash you can bend is easier to save from the edge. The turn rate at speed is
  the limit; if dashes become a free escape, lower it for the dash only.
- **The standing dash shrinking from 50 to 30 studs.** That is a big change to a move people may rely on as a dodge.
- **The reference shows a much longer crouch** than 0.08 s. I kept the short one so the dash stays a dodge.

## Questions for you

1. **Which way does the push go?** I've written "the way you are going" (your travel, or the way you face from rest),
   as you said. Should holding a different key at the press push you that way instead (a sideways or backward push),
   or only ever along your travel?
2. **Jumping out of a push:** if you press Space while carried, should the jump keep the push's speed (a long flying
   jump), or should a jump end the push at running speed?
3. **The standing dash** at about 30 studs: keep it shorter like that, or raise it nearer today's 50?

## How you'd judge it

- **Weight:** dash from a run with the camera behind. You see the crouch, then the body is shoved forward hard, dust
  kicks back off the foot, and it then *carries* and slows, instead of stopping on a line. At the end the foot plants
  and skids. Your words to check against: "as if you were suddenly propelled", "heavy".
- **Control:** dash and hold A or D: the dash bends into a wide arc, not a sharp turn. Dash and hold S: it stops
  short with a long skid. Let go of everything: it carries on and slows by itself. Your word: "controllable".
- **Distance:** from 100, about 134 studs in 2.2 s (a third less than today); from a run, about 22 studs beyond running.
  These are measured in Studio with the position read each frame, not judged by eye.
- **No boost:** after any dash you are back at running speed, never above it.

## Steps, and where Studio is needed

1. No Studio: the rule in `Core/` with its spec; the client and server switched to it; the five checks.
2. No Studio: the three body pieces in Blender (load, lean, brake), one at a time, each checked against the dash-pose
   references before the next.
3. Studio, one visit: measure the distances, try the steering and braking, film it at real speed from the game camera,
   and check the dash attacks, the skill cuts and the ring edge still work. Then close the window.

---

## 2026-12-07, second round: built, and the wider anime feel

Your words after this plan: "ok also dont be afraid to change anything beyond the scope of my orders, change anything
required to get this typa anime exaggerated feel", with three more references: Saitama vs Boros (`ErXfj3sbIfU`),
Jinwoo vs Igris (`IQxr7-rXtUk`) and Jinwoo vs Baran (`l9Zd8gBZC-s`).

### What is built (passes the checks, not play-tested)

The push dash above, with the starting values above, behind a switch so you can compare: Feel tab, "Running dash",
`Push dash (1 push, 0 old burst)`. It is on (1). Its five numbers are sliders on the same tab. The rule is
`Core/Moves.pushSpeed / pushDrag / pushSeconds / pushDistance` and `Core/Momentum.push / endPush`, with specs. A hit or
a stop ends a push; a kit skill that cuts a dash's end leaves you at running speed.

I answered my own three questions, since you said not to hold back:

1. **Direction:** along your travel (from rest, the way you face), as you said. Turning comes after, by steering.
2. **Jumping out of a push keeps its speed:** the jump carries on at the pushed speed, as a long flying leap. That is
   the anime choice; if it makes jumps too long, the jump should cap at the run instead.
3. **The standing push** is 100 studs/s, and it too ends at running speed, so with W held after it you simply keep
   running. The push itself covers about 40 studs in 0.57 s before you are back at running speed (today's standing
   dash: 50 in 0.2 s); let go of every key and the ordinary coast adds about 30 more before you stop.

Not yet changed for the push: the bots still dash along a line at the push's top speed (their timing follows the push),
and the dash punch still upgrades into its old flight. The windup (the crouch) and the three Blender body pieces are
not built yet. Each goes in once you have seen the push in play.

### What the three new references show

I scanned each fight at one frame every 3 s, then read the moments of travel and impact at 4 to 6 frames a second.

**Jinwoo vs Igris, 3:29–3:43: the best dash reference of all five.** A close shot of his feet, knees bent and loaded
(3:29). Then a smear and he is gone, a low, wide crouch outlined in cyan (3:30). In the wide shots he is a point of
light with a **long cyan streak behind him across the floor, and the streak curves**: he arcs round Igris and the
direction changes are sharp turns at the ends of the arcs (3:31–3:34). At a turn or an arrival, **radial speed lines
burst out** round him (3:35.5). He pushes off a pillar with a dark ring burst (3:38) and comes at the camera arms
swept back, then the punch: a black-and-white impact frame, and Igris skids back through flying debris (3:39–3:42).

**Jinwoo vs Igris, 4:52–5:02: a heavy hit's end.** Jinwoo is slammed into the wall and **stays in it** for about 3 s,
in a crater, with dust billowing out round him before he drops.

**Saitama vs Boros, 2:22–2:30: scale and contrast.** The windup is a held close-up, almost still, for about a second
and a half. The blow itself is then shown in a **wide shot where the bodies are specks**: a burst of energy at the
contact far bigger than a body, and the victim crosses the screen in two or three frames with a trail behind him.
3:06–3:14: impact frames (black, then white lines), then Saitama landing in a deep crouch, cape thrown up, dust
lifting off the floor round his feet.

**Jinwoo vs Baran:** mostly magic (lightning, flame, shadow soldiers). It shows the same staging (slow buildup, a
sudden huge release), but no travel I could measure, so I take nothing else from it.

**The principle across all five:** anime makes motion read by **contrast**. Long, still, readable loads; then a
release so fast it is barely drawn (a smear, a streak, a speck crossing the frame); then a **long, heavy aftermath**
(the skid, the crater hold, the dust that hangs). Effects sit at the *ends* of the motion (the push-off, the turn, the
arrival, the impact), not along the middle, which is just a streak.

### What else I would change for that feel (for your review: none of this is built)

Each of these follows from the references above. They are proposals: you plan the moves, so anything that adds a
mechanic (the wall push-off) is yours to say yes or no to.

1. **The dash's streak and its end bursts.** A floor-level streak trail behind a pushed body for as long as it is fast,
   bending with it when you steer (the Igris arcs), instead of puffs along the way. A radial speed-line burst when a
   push starts and when you turn sharply in one. From the effects library, the streak as a trail and the burst as a
   flipbook; if the library has no streak that fits, I write you a request for one rather than making it.
2. **The push-off shows in the floor.** The dust kicked back at the shove, bigger at a bigger push (the short's
   breaking floor, scaled down to a Roblox dash).
3. **A wall push-off (a new mechanic, your call).** A push dash that meets a wall within a short window can be pushed
   off it in the way you are steering, with a dark ring at the wall (the Igris pillar kick). This would give the
   "controllable" side real depth in a ring-out game: you could save yourself off a pillar. I'd only build it if you
   want it.
4. **Hits: a long, heavy aftermath.** The launching hit's freeze from the other plan (0.1 to 0.14 s), then the victim
   leaves fast (most of the distance in the first third, the Boros wide shot) and skids with dust and debris. A body
   knocked into a wall **sticks in it** for a moment (about 0.4 s in a game, not anime's 3 s) with a crater decal and
   dust billowing, then drops: the Igris crater. That would also make wall hits a reward worth aiming for.
5. **Landing.** A hard landing (from a pushed jump or a launch) drops into a deep crouch for a beat with dust lifting
   round the feet, the Saitama landing, instead of running on at once.
6. **Camera.** On the shove, the FOV kick from the other plan. On a launching hit, a pull-back of the camera for the
   victim's first few frames of flight, so you see them cross the screen (the Boros wide shot), then back.

How you'd judge it all is the same check as above, at real speed from the game camera: does the release look
*sudden* against a readable load, and does the end of every motion (the skid, the crater, the landing) take its time?

## The six, built (2026-12-07)

All six are in code and pass the checks. They are not play-tested yet; this section is updated after the Studio visit.

1. **Floor streak and bursts.** A push dash now hands its top speed (against Dash.PushMax) to FxController:PropelGust. That sizes the kick-off and draws a white ribbon under each foot for the fast part of the push. A turn of 30 degrees or more within 0.25 s, at 90 studs/s or faster, sets off a small white shockwave and floor scuff (AnimController watches every body, so everyone sees everyone's turns).
2. **Kick-off dust.** The push's StepBurstFx is the heavy kind and is sized by the push, not by the old charge.
3. **Wall push-off.** A push still at 1.5x running speed or more that meets a wall, with the keys pointing at least a quarter away from it, is pushed off along the keys at 90% of its speed. It gets a white shockwave off the wall, thrown grit and a small camera kick. There is one push-off per dash (Dash.WallPushes).
4. **Wall stick.** A knock of 55 studs/s or more that meets a wall head-on (facing at least 0.5) holds the body there for 0.4 s, then it drops. The body's own client holds it and asks the server (WallStuckRequest, no arguments). The server checks for a recent knock and a real wall, then tells everyone (WallStuck). Dummies stick on the server. The effect is rubble thrown from the wall, dust, a bump, a heavy thud and a camera kick within 80 studs.
5. **Hard landing.** A fall of 75 studs/s or faster keeps half the running speed on landing and throws heavy floor dust sized by the fall. The body pose is still the old Land clip, so a deep landing crouch made in Blender is still owed.
6. **Pull-back.** A hit launching at 70 or more, which you threw or took, widens the view: 6 degrees at 70, 12 at 105, at most 18. It goes out in the first fifth of 0.45 s and eases home. It is off with the shake setting.

### Play test, 2026-12-07 (Studio, R15 test body, films in work/push-dash-films/)

- **Push dash**: standing push 100, running push 117 to 119 from about 40, decaying to the run in about 0.3 s. The kick-off's white shockwave and heavy dust show.
- **Floor streak: thrown away.** The stock ribbon filmed as two solid white planks lying on the floor, bending into an L at a push-off. It is off (Dash.FloorStreak = 0) until it is rebuilt from a reference.
- **Wall push-off: works after a fix.** It reached a wall at about 60 to 90 and left at 107 along the new keys. First fault: the ray followed the heading, which the keys had already turned off the wall. It now follows the real velocity.
- **Wall stick: works after two fixes.** A bot and the player are both held 0.4 s against the wall's face (it was 4 studs short). The player's request reached the server while the server's copy was still 17 studs out, so the server now waits up to 0.5 s for the wall. Everyone gets the broadcast. Its look is NOT judged: the film's camera missed it.
- **Hard landing: works after a fix.** It ran only after a jump. Now any fall that lands (here 111 to 123 studs/s) halves the speed, rebuilt over about 0.5 s, with a heavy burst. The body pose is not judged: the R6 landing clip does not play on the R15 test body.
- **Pull-back: the camera move is checked, the trigger is not.** Hit 80 gives +7.6 degrees, hit 140 gives +17.7. Each goes out in 0.1 s and is back at 70 in about 0.45 s. No real hit landed in the test place, so the HitConfirmed trigger is unplayed.
- **Pull-back, Studio visit 2026-12-11 (commit 66bdc80, launch 110): stayed wide about 1.7 s; fixed.** The log went 70 to 86.3 about 0.4 s after the hit and back about 1.7 s later. The pull-back itself starts at the hit (CombatController calls it in the hit's `show`, at the strike) and peaks at about 0.09 s; the 86.3 at 0.4 s was MoveController's speed widening (up to 16 degrees, eased at 6 per second) climbing with the victim's knock speed on top of it, and it stayed until the slide slowed. A launching hit's camera move is the pull-back alone, out and home in 0.45 s, so the speed widening now holds at nothing while a hit's knock is still on the body (Hud.knockWait > 0, the knock lock, which only a hit sets). Not yet played after the fix.
- **Blue chunks: not an effect.** A log of every part added during a push-off showed only the dash after-images (cream) and Crater's concrete rubble (grey). The pale blue shape was a default R15 body standing in the distance of the test place.
- **Wall stick filmed (4-wall-stick.mp4):** the bot flies back, stops at the wall face and is held. The look is weak: a few specks of grey grit at contact, no burst, and the body stands upright, so it reads as stopped rather than slammed.
- **Reviewer verdict, RESTART for the kick-off, push-off and landing effects.** The push-off shockwave stands edge-on to the wall and shows as torn arcs; its grit is tiny and floor-coloured and does not scale with speed. The kick-off and landing reuse StepBurstFx's heavy layer: grey hard-edged flakes, nothing kicked backward, nothing hanging. None was built from its reference (Igris pillar ig_209 row 5, jw_push, the Saitama landing). Older DashFx after-images also cover the screen at the kick-off. These effects, the wall stick's look and the floor streak are rebuilt from references, not patched.

### The rebuild study (2026-12-07, four more references from the owner)

The owner sent four more references during the build: `kJpq9lsldUk` (Fate HF3 Saber Alter vs Rider), `ox-UqSuAV4w` and `mI8kcuIM4zA` (Jujutsu Kaisen S3E12, Yuta vs Ryu vs Uro vs Kurourushi, parts 1 and 2) and `JQchHJ8o3Ps` (Yuta vs Ryu, the final fight). They are filed in the vault's `63 VFX Creation/VFX Reference Library.md`. Each effect that failed review is rebuilt from the moment named here, not from the failed file.

The hard landing comes from two moments. The first is the ground slam in mI8k at 2:10.7 to 2:13: a grey burst, then a white splash of sharp radial spikes, then (in the wide shot) a flat white ring lying on the ground with a ring of grey-white cloud round it, then a wall of billowing cloud that rolls outward and stays. The second is the train-track landing in ox-Uq at 3:55.7 to 3:57: a low, wide, flat cloud that spreads sideways and hangs. What both share, and what the failed burst lacked, is that the dust lies LOW and WIDE along the floor and hangs for a second or more; the failed one was a fast spray of small grey flakes going up.

The wall stick comes from ox-Uq 3:52 to 3:55.5: the body is held pressed into a jagged dark crater with cracks running out of it, and black shard flakes fall from the wall after it. ox-Uq 3:30 adds that debris knocked out of a wall hangs in the air for about a second and a half. The failed stick had a few specks of grit and an upright body, so it read as stopped. The rebuild needs a dark crater mark on the wall behind the body, cracks, falling flakes and a body pose pressed into the wall (that pose is a Blender clip, not an effect).

The wall push-off comes from ox-Uq 3:44 to 3:46: Yuta runs along a curved dome wall and kicks off it with a grey dust puff at the foot and a dark scuff left on the wall. The failed push-off fired a whole dash shockwave edge-on to the wall.

The kick-off and the turn come from mI8k 0:59.6 to 1:02.4: every footfall on the ramp throws grey dust as streaks smeared BACK along the surface, a big white crescent hoop goes round him as he speeds up, and a white cloud bursts behind his kick-off on flat ground. kJpq 0:39.4 to 0:40.6 adds that the rocks a dash kicks up hang in the air after the body has gone.

Until the rebuilds exist these looks are off (`CombatConfig.Dash.MoveFxOn = 0`); the moves keep their sounds and camera kicks.

### Hard landing, attempt 2 (2026-12-07): thrown away

Attempt 2 was built as `src/client/Fx/LandingFx.luau` and filmed in play. It had two layers. The first was the library's thin ring (PfThinRing), lying flat on the floor and opening over 0.4 s. The second was the stone smoke (the DustBlast original's "Cloud1"), thrown outward along the floor from a short upright cylinder and slowed by drag so it would hang for about two seconds. A 57-stud drop called it with a fall of 140 and a 16-stud drop with 80.

The reviewer said RESTART, and I agree. Why it failed as a whole: 12 to 24 large camera-facing smoke sprites thrown from random points at floor level can never make one merged, low, wide band. They give separate clumps with bare floor between them, a lopsided spread that changes every landing (right in the heavy take, left in the light one), and ruler-straight seams where the sprites cut into the floor. They also stand about a body height tall. The ring stayed at full brightness until it was half gone (Brightness 2 with full light emission), so it vanished in its last frames instead of fading. It was typed into an empty emitter, not copied from a pro original. And the ring and the dust were two unconnected events: in the reference the cloud is born at the ring's edge, all the way round. The look is off again behind `Dash.MoveFxOn`; the camera kick stays.

What the plan missed, so the next plan must say it:

- **The structure.** In mI8kcuIM4zA 2:10.7 to 2:13 the cloud is born at the white ring's edge, evenly all the way round, then grows into one continuous wall that stays. Where the dust goes has to be set on purpose (even round the point), not left to a few random throws.
- **Enough overlap to merge.** The pro original that already does this, DustBlast, throws about 56 smoke particles in a flat 360-degree spread (16 layers of 3 to 5 each), plus a ring of upright sheets that move outward (its "SmokeSide" layers, facing their motion), plus flat blast rings that open to 25 to 35 studs on the floor ("Transparenct Blast", "Wind" layers). Attempt 2 threw 12 to 24.
- **Clear of the floor.** A camera-facing puff whose middle sits at height h, seen from a camera pitched down by an angle a, keeps its bottom edge above the floor only while h is at least half its size times cos(a). The puffs must rise with their size, not sink.
- **A fade that shows.** The ring's brightness and transparency curve must let it fade over most of its life.
- **One reference.** mI8k's slam alone has the ring and the ring of cloud. ox-UqSuAV4w is dropped from this effect.
- **Its source.** Start from the pro original (DustBlast as a whole, edited), not from empty emitters and not from the Cloud1 layer, which KitFx already records rising into curls and reading tan under any tint.

The code reviewers also found faults in the landing DETECTION, fixed in place (they are code, not art): a slam dive and the Pounce and Flip landings also counted as hard landings, because the old `onFloorHit` guard is dead (nothing has written `floorHitAt` since the dive kick was removed); and a body the server put back on the floor after falling off "landed hard" where it reappeared, because the fall peak survived the move. Now AnimController forgets the fall of a body that moves further in one frame than its speed explains; counts the fall only since the body last stopped going down; and skips the hard landing while any swing plays or after a move that shows its own landing (`AnimController:OwnLanding`, called by the slam and by the Pounce and Flip). The floor under a landing comes from `FxKit.floorUnder`, which looks past every fighter and effect.

Attempts thrown away so far: two (attempt 1, the flat dash band and the Quake smoke; attempt 2, the thin ring and the thrown Cloud1).

The body's landing pose is still the old Land clip. A deep landing crouch made in Blender is being planned (the Saitama landing, ErXfj3sbIfU 3:12.7).

## Restart of all six (the owner's call, 2026-12-11)

Under the owner's rule of 2026-12-07 ("dont automatically restart work anymore before i can see it ... ill judge it myself and tell u whether fix or restart"), the six failed looks were shown as they are (films 1 and 3 earlier, films 4, 5 and 6 on 2026-12-11; the turn burst was never filmed), each with what went wrong and my suggestion. The owner answered: "Restart all six". Each is rebuilt from its plan and its one reference, not from the failed code and not by applying notes one by one. Why each failed as a whole:

- **Floor streak:** plain trails with no texture, hung on the legs and turned to face the camera, built without a reference, so they drew two solid white planks that bent with the stride.
- **Kick-off dust:** a stock slam layer reused for a different event from a misread reference, so it threw grey flakes upward instead of kicking dust back along the floor where it hangs.
- **Turn burst:** it copied the dash's white ring to every bend, which no reference shows.
- **Wall push-off:** parts borrowed from the dash and a crater, aimed along the leave direction, so the wall cut the ring into torn arcs, and nothing came from the reference or grew with the push.
- **Wall stick:** it showed the wall being touched, not broken: no reference studied, floor-coloured grit that fell at once, no mark left in the wall, no pressed-in pose.
- **Hard landing (attempt 2):** a few random throws of one layer of a pro effect and a ring typed into an empty emitter cannot make the reference's single ring of cloud born at the ring's edge; it broke into clumps, cut the floor in straight lines and its ring popped off.

Attempts thrown away so far: the hard landing twice (attempt 1 on my own before the new rule, attempt 2 on the owner's call), every other look once (on the owner's call). The new plans are written before any rebuild starts.
