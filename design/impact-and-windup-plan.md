# Speed you feel, hits that land, and windups you can read: design plan

Design plan, 2026-12-07, for your review. Nothing is built. It answers three things you said:

- "neither the movement speed nor the knockback really feel impactful ... i dont wnat ppl to just run fast i want them
  to actually feel the burst of speed. and i dont want ppl to jsut slide away or get pushed back when they are hit,
  there needs to be an impact"
- "all things, especially like the dash and punches and jump, nead a readable windup so that 1. you can see it coming
  and 2. you can use that windup to mash other keys for a combo move"
- "i think the dash is a little too strong"

Every number below is a starting value, written into the sentence it belongs to, and each one goes on the Feel tab so
you can move it in play. Where a part is based on research I say so; where it is my own invention I say that too.
Which saved notes I read: the knockback slide note (`memory/knockback-bumper-car-slide`), the realistic-movement note,
the quality-pass decisions, `design/flow-plan.md` and your answers in it, `design/run-and-keys-plan.md`, and in the
vault `09 Gameplay Systems/Chase Cameras and Speed Effects for Vehicles.md`, `09 Gameplay Systems/Combat Mastery 3 -
Haymaker Speed Running, Speed Camera and a Hitbox That Lands at Speed.md` and `56 Field Notes/Punch Timeline Under Lag -
Buffer, Trades and Bumper Knockback.md`.

The three are written as one plan because they are one problem seen three ways. An impact, in a game, is a *change*
that the eye and the ear can catch: a body that was still and is suddenly fast, a body that was fast and suddenly
stops. Right now most of our changes are smoothed away. The dash's camera kick is cancelled by a second camera rule,
the knock fades at one even rate from the first frame to the last, and the dash and the jump have no build-up, so the
release has nothing to contrast with. The windups you asked for are the missing "before" that makes the "after" read
as a burst.

---

## Part 1: the burst of speed

### What is wrong now, and how to tell

The dash itself is fast: a running dash goes at 70 plus 0.9 times your speed (115 studs/s from a normal run of 50) for
0.22 s, front-loaded so most of the push comes at the start, then leaves you at 1.5 times the running speed (75), easing
back to 50 in about a second. A standing dash covers 50 studs in 0.2 s. Those are big numbers, and still it doesn't
*feel* like a burst. I found three reasons in the code.

**The camera cancels itself.** When a dash starts, `FxController:DashZoom` widens the view by up to 8 degrees, a
"kick". At the same moment, `MoveController` sets its own view offset to *minus* 6 degrees for as long as the dash
flies (`Camera.DashFov`), a narrowing left over from the charged dash that was removed on 2026-12-06 (narrowing read
as "focusing" while you held a charge). Both run together and add up to almost nothing: the view barely moves when
you dash, and what does move is slightly inward, which reads as slowing down. You can see it in any dash: watch the
edges of the screen. They hardly move.

**Nothing comes before it.** The dash starts on the frame you press Shift, at full speed. The flow pass made that so on
purpose ("whether the thing you want to do next comes out the instant you ask for it"), and it is right for
responsiveness. But the eye judges speed by contrast, and a move with no "before" has nothing to contrast with. In
animation this is anticipation, the first of the classic principles: a small move the opposite way before the big one.

**The body doesn't show the push.** The dash moves the root; the body plays a lean. There is no push-off from the back
foot, no dust at the feet on the push, and the exit is a smooth glide down to the running speed.

### The intended result, beat by beat

This describes a running dash; the standing dash is the same with the push coming from both feet.

**Beat 1, the load (0 to 0.08 s from the press).** The body dips about a third of a stud and leans back slightly, the
weight goes onto the back foot, the arms draw in. The root barely moves: your speed drops by about a fifth, as if you
planted to push. The camera does nothing yet. This is the windup of Part 3, and it is where a second key can turn the
dash into a combined move (Part 3).

**Beat 2, the release (0.08 s).** On one frame the root is at full burst speed. The camera's view kicks wider by about
10 degrees in 0.08 s, so the world seems to rush past (the vault's speed-camera note: "kick FOV by a fixed amount on
activation with a fast attack (0.1 s) and slow release (0.6 s)"). The camera is pulled back about 1.5 studs and lets
the body get a little ahead of it, then catches up over 0.3 s. That small lag is what tells your eye the body moved
faster than the camera could follow. A puff from the back foot and a short ground streak come from the VFX library (the
approved `SwirlPuff` dust exists already; the streak I'd look for in VFX Studio's library, or write you a request). One
sound: a short, dry push-off whoosh, one complete sound, not a stack.

**Beat 3, the flight (0.08 to about 0.3 s).** Speed lines on the screen edges for the flight only, so they mean
"burst" and never appear while running (the vault's note: "hide below the threshold so they mean something"). The
body holds a forward-driving pose, made in Blender.

**Beat 4, the exit.** The view eases back over about 0.6 s. The boost coasts down to the running speed as it does now.

**What must stay.** The press still does something visible on its own frame (the load), so nothing feels eaten, which
is what the flow pass fixed. The dash cancels (a landed punch, the dash-end cut for a skill) keep working. Only one
system owns the field of view (the vault: "one FOV owner sums layers"): I would take the old narrowing out, not add a
third layer.

### The dash is a little too strong: it goes too far

> **Replaced 2026-12-07 by `design/push-dash-plan.md`.** The owner: "the dash shouldnt be a speed boost, but rather a
> PUSH in the direction you are going". The numbers below were the cut for the old boost dash; they are kept only as
> the worked-out record of why it went too far.

Your answer (2026-12-07): "the dash goes too far, particularly the running one with 100". So this is about distance,
not speed or how often.

**Where the distance comes from today, worked out from the code** (`Core/Moves.burstSpeed`, `dashExit`,
`dashSpeedAt`; Movement.OverspeedDeceleration 25):

- *Dashing at 100 studs/s.* The burst's average speed is 70 + 0.9 × 100 = 160 studs/s, so the dash itself covers
  160 × 0.22 = **35 studs**, peaking at 250 studs/s on its first frame (taper 1.5). But that is only the start. A dash
  leaves you at the fastest of three speeds: the speed you had, 30 % of the dash's, and 1.5 × the run. At 100 the
  speed you had wins, so **you come out still at 100**, and from there you only lose 25 studs/s every second. It takes
  2 s to coast back to the run of 50, and in those 2 s you travel another **150 studs**. In all, about **185 studs in
  2.2 s**: roughly 75 studs further than if you had just run at 50 for the same time. That coast is the part that
  feels too far, and it only happens when you start fast, which is why the running dash at 100 is the bad one.
- *Dashing from a normal run (50).* Average 115 studs/s, so 25 studs in 0.22 s, then you leave at 75 (the boost) and
  coast back to 50 in 1 s, about 62 studs. About **88 studs in 1.2 s** in all.
- *The standing dash* is 50 studs in 0.2 s, and stops there.

(If "with 100" meant you set the running speed to 100 on the Feel tab rather than reaching 100 in play, the numbers
are the same: the dash is worked out from the speed you are moving at.)

**What I'd change, a third of the way and not all of it** (latest proposal; replaces the one in my first draft):

- **The exit stops keeping a speed above the boost.** Today the dash keeps whatever speed you had, however high. I'd
  cap what it leaves you at to **1.7 × the run (85 studs/s)**: a dash never makes you faster than the boost allows,
  but it doesn't brake you either below that. This is the main cut, and it is aimed at exactly the case you named.
- **The burst grows less with speed:** base 70 to **60**, per-speed 0.9 to **0.7**, top 190 to **150**.
- **The boost** 1.5 × the run to **1.35** (you leave a normal-run dash at about 68 instead of 75).
- **The standing dash** 50 studs to **42**.
- The cooldown stays 1.8 s.

What that gives:

- At 100: the dash covers 130 × 0.22 = 29 studs, you leave at 85 and coast back to 50 in 1.4 s, about 95 studs. About
  **124 studs instead of 185**: a third shorter.
- From a normal run: 21 studs, then about 41 studs of coast. About **62 instead of 88**: three tenths shorter.
- Standing: **42 instead of 50**.

All five numbers go on the Feel tab, so you can move any of them in play. The exit cap is a new number
(`Dash.ExitMax`, in units of the run speed) and needs a small code change in `Moves.dashExit` with a spec; the other
four are existing settings. The windup in Beat 1 also weakens it a little by itself: it costs 0.08 s, and in that time
you are readable and slower.

### What the references show (measured 2026-12-07)

I measured three videos before writing this section. Where the footage could not answer a question, I say so.

- **The Strongest Battlegrounds, dash** (M1-combo video, 30 frames a second): there is **no visible windup**. On the
  first frame of the dash a ring appears at the feet, and the body reaches its target about 0.3 s later. So the
  dash windup you asked for is our own choice, not something the reference does. I'd still build it, because you
  asked for it to be readable, but keep it short (0.08 s) so it stays a dodge.
- **Heroes Battlegrounds, string finisher:** a short flash before contact, then the victim is **held about 0.2 s**
  at contact, flashed white, then thrown far, and lying on the floor about 0.85 s after the hit. This supports Part 2:
  a held beat at contact on the launching hit only, then a fast departure.
- **Garou / Strongest Battlegrounds finishers:** they show the same shape (a hold at contact, then a fast throw), but
  every clip in the finisher video is filmed from behind the attacker, so the victim's travel per frame **could not be
  measured**. My two-thirds-in-the-first-third share for the knock (Part 2) is therefore still my estimate, not a
  measurement. I'll check it against our own game in Studio, where I can read the position each frame.

---

## Part 2: a hit that lands

### What is wrong now, and how to tell

A launching hit today: the fist connects, both bodies freeze for 0.05 to 0.09 s, the victim shakes by 0.28 studs, the
burst plays, then the victim slides off at the launch speed, which fades at one even rate, 60 studs/s every second,
until they stop. A string's last hit at about 70 studs/s slides for about 1.2 s. An ordinary M1 gives no camera kick at
all (`Punch.HitShake = 0`).

So what you described is exactly what the numbers do. The freeze is short, and right after it the victim's speed
curve is flat at the top: they leave at their top speed and lose it evenly, so the slide looks like being *pushed*,
not *struck*. There is no moment where the blow shows on the body, and the body glides on its pad with nothing at the
feet. It also clashes with your realism rule ("speed builds and decays, never linear"): an even fade is a straight
line on a speed graph.

### The intended result, beat by beat

The bumper-car slide stays: upright, no ragdoll, A/D steering, the distance set by the puncher's speed. What changes
is *how* the body covers that distance and what the body and the camera do on the way.

**Beat 1, the contact (the freeze).** A hit that launches (the string's last hit, the running punch, the dash punch,
the uppercut, kit launchers) freezes both fighters a little longer than now: 0.1 s at the weakest launch, 0.14 s at the
strongest, instead of 0.05 to 0.09. Ordinary string hits 1 to 3 keep their short freeze: M1s stay plain. During the
freeze the victim's body is already bent around the blow, the first pose of the recoil below, so the freeze shows the
hit landing, not two statues. The attacker's camera punches in by about 1 degree toward the target and back. The
victim's camera kicks the way they are being sent.

**Beat 2, the blow (the first 0.15 to 0.2 s after the freeze).** The victim leaves faster than now and loses speed
fast. Most of the distance is covered here, with the feet barely touching: the body is *thrown*. The recoil plays:
head snaps back, chest caves around the hit, arms fling forward, feet lift onto their toes. The trail and the burst
belong here.

**Beat 3, the skid (the rest).** The feet catch. The body leans back against the travel, the feet drag, and dust
comes off them in a line (from the VFX library, sized by speed with the existing `Core/MoveFxScale`). The speed falls
off more gently, as ground friction. It ends in a stagger step, the back foot catching the weight, then control
returns as now.

**The speed curve, in words.** Instead of one even fade, two phases: a hard deceleration while the body is thrown
(like air drag, stronger the faster it goes), then a softer, steady one while the feet skid (like friction). **The
total distance of every launch stays as it is now**, so ring-outs, the balance sheet and its tests don't move. Only the
timing inside the slide changes: about two thirds of the distance in the first third of the time. This keeps your
ring-out balance and makes the start sharp.

**Research and invention.** Hit-stop length growing with hit strength and a camera kick on heavy hits are common
fighting-game practice. The vault's camera note says the same for crashes ("a short shake impulse scaled by the speed
lost"), and the game already scales its freeze by strength, only in a narrow range. The two-phase speed curve is my
own design from the physics: a body flying is slowed by drag, which grows with speed; a body skidding is slowed by
friction, which doesn't. It follows your realism rule. I haven't measured a reference's knockback speed curve yet. I
would, before building: frame-step the TSB Garou combos (`55k1FFlAheI`, 0:04.5 to 0:07, "dash into M1s, carrying the
victim", already in the reference library) and the TSB showcase (`uiv7Ix9QabE`) and plot how far the victim travels
per frame after a launching hit. That tells us whether the two-thirds share is right.

**What it needs.**
- A pure rule in `Core/` (the two-phase slide with the same total distance, with a spec checking the distance for
  every launch on the balance sheet).
- `KnockbackService` and `MovementController` using it.
- The freeze range in config.
- The camera kick in `FxController`, through the one field-of-view owner.
- Two clips made in Blender (the recoil and the skid, with the stagger step at its end), exported the usual way.
- The skid dust from the library, and one impact sound per launch strength from the existing sound work.

---

## Part 3: windups you can read, and use

### What is true now

Punches already have windups: a jab 0.12 s, the string's last hit 0.22 s, the running punch 0.1 s, the uppercut 0.18
s. And during a punch's windup, a second key already upgrades it: Space makes it the uppercut, Shift the dash punch
(`design/flow-plan.md`, which you agreed). The dash has no windup at all: it starts at full speed on the press. The jump
has none either.

### This changes something you agreed on 2026-12-06, so here is what I'd keep

The flow pass made the dash and the jump "start at once" because a delay felt like an eaten input. Your new words win
(the latest answer wins), and they don't have to fight: **the press still shows something on its own frame**, the
windup pose. Only the travel waits. A windup you can *see* starting is not an eaten input; a press where nothing
happens is. So each windup starts the very frame you press, is the same length every time (consistency was the
other half of the flow pass), and is short.

- **Dash: 0.08 s** (the load in Part 1). Long enough to read at close range, short enough to stay a dodge.
- **Jump: 0.1 s**, a crouch, both feet pushing. A running jump gets the same crouch, shorter (0.06 s), because running
  speed already carries you.
- **Punches**: their windups stay as they are in length, but they get clearer to *read*: the fist draws back
  visibly before it goes, made in Blender, scaled to the move (an M1 is never dramatic, per your note). If a jab's 0.12
  s is too short to see in play, I'd raise it slightly rather than exaggerate the pose.

Each windup shows on the body only: no flash, no glow, nothing added on top.

### Using a windup for a combined move

Today the combined moves are: punch windup + Space = uppercut, punch windup + Shift = dash punch, M1 during your own
dash = dash punch. With a windup on the dash and the jump, two new windows open. **You plan the moves**, so I'm only
listing what the windows *could* hold, as a starting point for you to pick from or replace:

- During the **dash's** windup: M1 could turn it into the dash punch from the start (today you need to be in the dash
  already); Space could turn it into a dash-jump, a long low leap.
- During the **jump's** crouch: M1 could become a rising punch, or Shift a jump that goes forward instead of up.

Each pairing needs your say before it's built; I would keep whichever you pick to one rule: "the first key's windup is
the window; the second key upgrades it", the same rule the punches use.

### What a windup needs

The server must know a move has a windup, so a dash pressed by someone stunned or knocked during it is cancelled, the
same way a punch's windup can be interrupted today. The windups go in `CombatConfig` with the other startups, so
`Core/ComboInput`'s upgrade window reads them like it reads a punch's. The bots get the same windups (they are already
given an extra 0.15 s on punches so players can react). The poses are made in Blender: one clip each for the dash load,
the jump crouch and the clearer punch draw-backs.

---

## Steps, and where Studio is needed

1. **No Studio.** Measure the reference: the victim's travel per frame after a launch in the two TSB clips, and a
   dash's start in the same clips (does it have a visible windup, and how long?). That decides the two-thirds share and
   whether 0.08 s is in the genre's range.
2. **No Studio.** The two-phase slide rule in `Core/` with its spec (same distance for every launch), the windup
   timings in config, the camera kick and the removal of the old dash narrowing, the dash numbers.
3. **No Studio.** The clips in Blender: dash load, jump crouch, punch draw-backs, recoil, skid with stagger step.
   Checked with the body and leg checks before you see them.
4. **Studio, one visit.** Pick the dust and streak from the VFX library, check the camera and the slide in play, and
   film at real speed from the game camera.
5. **No Studio.** Run the balance sheet and the tests.

## What I'm unsure of

- Whether 0.08 s on the dash makes it worse as a dodge. The bots' punch windup is 0.31 s in all, so a dash should still
  get out in time, but only play shows it.
- Whether a longer freeze on launchers feels heavy or sluggish at your ping. The attacker sees it at contact (the
  client shows its own contact first), so it should feel crisp.
- The camera kicks: some players dislike shake. I'd keep them small and add an option to turn them off.
- The knock's speed curve: the references could not be measured side-on (see "What the references show"), so the
  two-thirds share is still my estimate. I'll read our own knock frame by frame in Studio before building Part 2.

## Questions for you

1. ~~The dash being too strong: too far, too fast, or too often?~~ Answered: too far, especially the running dash at
   100. The cut is in "The dash is a little too strong": cap the exit at 1.7 x the run, a smaller burst, standing dash
   42. Is a third shorter at 100 the right size of cut?
2. The new combo windows: which pairings do you want, if any? (M1 in the dash windup, Space in the dash windup, M1 in
   the jump crouch, Shift in the jump crouch, or your own.)
3. The longer freeze only on launching hits, with string hits 1 to 3 staying plain: agreed?
4. Camera kicks on launching hits: yes, and should there be a setting to turn them off?

## How you'd judge it

- **Dash:** dash from a run with the camera behind you. You see the body dip on the press, then the edges of the screen
  rush outward and the body pull a little ahead of the camera before it catches up. A friend watching you sees the dip
  and has a moment to react.
- **Hit:** land the string's last hit on a dummy. The freeze is a beat you notice, the victim's body is bent around the
  fist in it, then they leave fast, skid with dust, and stagger to a stop **at the same spot as today** (check with
  the balance sheet).
- **Windups:** press Space at rest. The crouch starts on the frame you press, and the jump goes 0.1 s later, every time
  the same.
- **Your words to check against:** "actually feel the burst of speed", and not "just slide away".
