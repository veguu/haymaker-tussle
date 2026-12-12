# Jet Dash: reference study for a body propelled by blasts from its own hands (2026-12-07)

**What this is for.** The Inferno's Jet Dash (Q, clip `InfT`, config `Specials.Combust`) has failed twice on the same point.
The owner on J3: "animation lacks oomph, reads like a leaning slide". The independent review of J5
(`jet_dash_J5_review.md`, read first) found the flight still "a held leaning pose that slides (frames 10-31)", with all the
new oomph in the first 0.12 s. Its core demand: **the flight must change shape with each push**, not hold a lean with pulses
on top. This note studies how a body that is pushed by blasts from its own hands (or from thrusters) actually moves, so the
re-plan can be built from that and not from J3's outline. The move it serves: a ground-level dash of about 0.5 s that speeds
up from 50 to 140 studs/s (frames 5-30 of the clip at 60 fps, about 40 studs), then hands the body to a run.

**How it was read.** Every video was read with the owner's helper (`yt.ps1`, low-res copy in `%TEMP%\claude-yt\<id>\`),
then I cut labelled contact sheets of the exact moments with ffmpeg at the source's full frame rate (25 or 30 fps) and
read them as images. Times are the video's own seconds. **Frames are given at 60 fps, counted from the moment's start
(`f0`)**: one source frame at 30 fps is 2 frames here, one at 25 fps is 2.4. Where a limb is hidden by effects or motion
blur I say so rather than guess. The sheets are in my scratch folder
`C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\jetref\` (named per reference below; the
folder can be cleared by a reboot, the videos in `%TEMP%\claude-yt\` can be re-cut with `jetref\sheet.sh`).

**Status of the references.** The three on file (`xMybWUghySg`, `Dbm6SBghSTk`, `HOuCj7gQB-c`) were sent by the owner or
already studied for this move. **Everything else here was found by me**, by search, for this study, and has not been seen
or approved by the owner (rule: references I find myself are not approved). No Blox Fruits. All of them are examples to
learn principles from; none is a pose to copy (owner, 2026-12-06: "learn r6 principles ... make our own just from looking at
a video").

**Vault notes used.** `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md` ("Dash": the early push past the travel
pose reads as momentum); `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md` (the two
Jet Dash lessons: the growing lean read as a slide; a punchy start bolted onto the old flight is still the old flight;
the leg top slid into the torso). `63 VFX Creation/VFX Reference Library.md` ("Find by need": the dash-pose row and the
push-dash row; "References filed elsewhere": nothing on hand-propelled movement). I searched `08 Animation` for
propulsion, thrust and jet notes: there is nothing on a body pushed by its own blasts, so this note fills that gap.

---

## Part A. The references, one by one

The order is the task's order: Roblox first, then anime, then real footage. The strongest for this move are A1 (Heroes
Battlegrounds' Explosion Hero dash, an R6 body doing almost exactly this move), A2 (the same hero's Blast Catapult, which
shows five pushes in a row), A3 (TSB's jet dive, the thrust ignition seen from behind) and C1 (the real jet-suit take-off,
which shows what the legs do when a thrust grows).

### A1. Heroes Battlegrounds, Explosion Hero, "DASH" (found by me)

**Source.** "Heroes Battlegrounds - Explosion Hero Character Showcase" (BG Master) `mpxi0wzg0TQ`, 33.33 to 34.16 s (the
on-screen label reads DASH), 30 fps, a fixed camera behind and to the right of the fighter, a little above shoulder
height, with the dummy ahead and to the left. Sheets `hbg_dash_30.jpg` (every frame) and `hbg_dash_zoom.jpg` (every frame,
close). The hero is Bakugo in an R6 body, so this is the closest thing on file to our exact case: an R6 fighter shot along
the ground by explosions from his hands.

**Beat by beat (f0 = 33.43 s, the last still frame).**
- **f-6 to f0 (33.33-33.43).** The guard is held completely still: arms up in a boxer's guard, feet together. There is no
  visible coil or wind-up at all. The tell is entirely in the first blast frame.
- **f2 (33.46).** A white flash fills the screen behind the fighter and a yellow ring sits on the near (right) hand. The
  body has already begun to tip: the chest is forward of the hips and the near arm is sweeping back past the hip. The
  frame is mostly flash, so the exact arm angle cannot be read.
- **f4 (33.49).** The camera jolts (a black speed streak crosses the frame). The body is thrown nearly flat in one step:
  the torso is tipped about 70 degrees from upright, head low and to the left, the near arm straight back toward the
  camera with the fire stream coming out of the fist, the far arm forward of the head. The legs trail behind and down,
  near leg straight. From standing to nearly flat in about 4 frames at 60 fps (0.07 s).
- **f7 to f13 (33.55-33.65), the first burn.** The flight pose, and it is not still:
  - The torso stays near flat but **rolls** about its length, so the top of the back turns toward the camera at f9 and
    away again by f13. That roll is the most visible motion from behind.
  - The near (firing) arm stays straight back at about shoulder height, angled a little up, the stream pouring from it.
  - The far arm is bent, the fist forward and below the head, like a lead hand aimed at the target.
  - The legs: at f7-f9 both trail straight back and down toward the floor in a narrow V; by f11-f13 the far knee bends
    and the foot comes up behind, so the legs begin to fold.
  - The torso lifts a little out of its flattest pitch as the legs fold.
- **f15 to f17 (33.68-33.71), the second push.** A second flash, this time low by the near hip, and the shape changes:
  - the firing arm drops from shoulder height to hip height and swings in toward the body;
  - the torso turns squarer to the camera;
  - a fire ring forms round the far fist, which is now the hand that will hit.
  - The silhouette goes from long and flat (f7-f13) to compact and squared (f15-f19).
- **f19 to f38 (33.75-34.06).** The effects cover most of the body: a long stream behind, rings round the front fist, the
  body closing on the dummy. The contact flash is at about f38 (34.06). Limb angles here cannot be read honestly.

**How the silhouette changes with each push.** The first push makes a long, flat arrow: one arm straight back, legs straight
back, about 2.5 body heights long from fist to foot. Between pushes the arrow folds: the far leg tucks, the torso rises a
little, the body rolls. The second push makes a compact, squared shape with the firing hand low at the hip and the other
hand forward. **Two pushes, two different shapes, and a folding motion between them.**

**Where the oomph comes from.**
- The contrast between a dead-still guard and a body that is nearly flat four frames later. Nothing eases in.
- The camera jolt on the first push.
- The roll in the burn, so the flight never freezes.
- The second push arriving as a new shape, not a bigger version of the first.

The effects (the flash, the stream) carry a lot of it. With them removed, what is left is the snap to flat, the roll and
the change of shape at the second push.

**What reads from a camera behind the body.** This camera is behind and to the right, close to our game camera.
- What reads: the roll, which shows the back then the side; the firing arm, which points almost straight at the camera
  and so reads as a short, fat shape plus its stream; the legs folding, as the feet rise into view above the hips' line;
  the firing hand dropping to the hip at the second push.
- What hardly reads: the torso's pitch. Going from 60 to 70 degrees is foreshortened to almost nothing from behind.
- **The changes that read from behind are roll, width, and how high the feet are, not pitch.** This is exactly why J5's
  8 degree chest surge was invisible.

**Principle to take.** Snap into the flight in a handful of frames from a still guard. Then make each later push a
different shape: arm height and which hand leads change, and the legs fold between pushes. Keep the body rolling a
little in the burn. Put the visible change into roll, width and foot height, because pitch barely shows from behind.

### A2. Heroes Battlegrounds, Explosion Hero, "BLAST CATAPULT" (found by me)

**Source.** Same video `mpxi0wzg0TQ`, 70.05 to 71.95 s, 30 fps, the same camera. Sheets `hbg_catapult_10.jpg` and
`hbg_catapult_30.jpg` (every frame). The hero has grabbed a dummy and blasts along the ground with one hand while holding
it, so the body is not free. But it is the only reference on file with **five blasts in a row**, so it shows what a
repeated push looks like.

**Beat by beat (f0 = 70.08 s).**
- **Push 1 at f10 (70.25).** The firing (right) arm straight back, a fat stream. Before it, f0-f8: the arm drawn in close to
  the body, elbow bent, the fist by the chest.
- **f12 to f30, the coast.** The stream thins. The body slowly turns about the vertical, so its side then its front shows,
  and the firing arm drifts in again.
- **Push 2 at f36 (70.68).** A ring and burst round the whole body, the arm thrown back again, and the body visibly rotated
  compared with push 1. Then f40-f56 another turn: the body twists so the far shoulder comes round.
- **Push 3 at f60 (71.08).** The same reload-and-fire: the arm bends in during f52-f58, then shoots straight back at f60.
- **Push 4 at f80 (71.41)** and **push 5 at f100 (71.75)**. Each with a body-sized burst, each preceded by the arm drawing
  in and the body turning.

The gaps between pushes are 26, 24, 20 and 20 frames at 60 fps: **the pushes come closer together as the move goes on**.

**How the silhouette changes with each push.**
- At each push: arm out straight behind, the body long.
- Between pushes: the arm drawn in, the body compact and turning.
- Five pushes, and no two frames are the same outline, because the body keeps turning between them.
- The reload, the arm coming in before it fires again, is what makes each push read as a new push rather than a pulse.

**Where the oomph comes from.**
- The reload: you see the hand come in, then go out.
- The turn between blasts.
- The quickening rhythm.

**What reads from behind.** The turn is very readable (the body shows a different side each time). The arm going in and
out reads as the width of the body changing.

**Principle to take.**
- **Reload, then fire.** Between two pushes the firing hand must come back in (forward, toward the body), so that the next
  push is a visible throw backwards again.
- A push repeated without a reload is a pulse on a held pose: J5's two hand lifts.
- Let the rhythm quicken as the speed builds.

### A3. The Strongest Battlegrounds, Destructive Cyborg, jet dive (found by me)

**Source.** "New destructive cyborg jet dive finisher" `gvIq2WXDfV8`, 2.29 to 3.93 s, 30 fps, camera directly behind the
fighter and then following him into the air. This is the closest to our game camera of anything found. Sheets
`tsb_jetdive_b_dense.jpg`, `tsb_jetdive_b_flip.jpg` and `tsb_jetdive_b_burn.jpg`. The thrust comes from thrusters on the
back and elbows, not the palms, but the body's reaction to thrust is what matters here. Also seen and set aside:
`o-URNUf8QHg` (the same move, camera too far away) and `eaTXOOeLaH4` (Ignition Burst, the body too small to read).

**Beat by beat (f0 = 2.53 s).**
- **f0.** Standing, seen from behind.
- **f2 (2.56).** A blast under the feet and black smoke. The body is launched straight up, and the camera has to chase it.
- **f6 to f10 (2.63-2.70).** Seen from behind and below: the arms thrown out wide to the sides like a T, the legs together
  hanging below.
- **f12 to f24 (2.71-2.94), a front somersault.** One full forward turn in about 12 frames (0.2 s):
  - at f14 (2.74) the body is upside down, legs up, head down;
  - by f20 (2.84) it is coming round;
  - at f24 (2.94) it is upright again and tucked.
- **f26 to f54 (2.96-3.43), the coast.** A tucked, hunched ball pitched forward: head down, arms bent in front of the
  chest, knees bent under the body. The back thrusters glow faintly. The body barely moves in the frame.
- **f56 (3.46), the ignition.** In one frame a tall flame bursts from the back and shoulders, pointing up and back, and in
  the same frame the body nods forward: the head drops about 15 to 20 degrees and the legs push back and straighten.
- **f58 to f78 (3.50-3.83), the burn.** The flame flickers and grows. The body holds its new, more pitched tuck with a
  small shudder. Its outline from behind stays a hunched ball with the flame towering out of it.
- **f80 (3.86).** The crash into the floor.

**How the silhouette changes with each push.**
- Launch: a tall shape.
- Arms out: a T.
- The somersault: the outline turns through every shape.
- The coast: a ball.
- The ignition: a ball that nods down and opens at the legs.

The flip is the big change; the ignition itself is a modest nod, and it reads only because the frames before it were
quiet.

**Where the oomph comes from.**
- Contrast. A long, almost still coast (28 frames), then a one-frame ignition: nod, legs kick back, flame.
- The somersault gives energy by rotating the whole body.

**What reads from behind.** The T of the arms and the flip read very well. The ignition nod reads only because the flame
grows at the same moment; the body's nod alone is small from behind.

**Principle to take.**
- **A push reads by contrast with the frame before it.** If every frame of the flight is busy, no push stands out. Leave a
  short, quieter coast before each push (a few frames where the shape settles), then change the shape in one or two
  frames.
- A whole-body rotation is the strongest silhouette change there is. A partial one, a roll or a twist, is a cheap way to
  get some of that effect into a ground dash.

### A4. Heroes Battlegrounds, Explosion Hero, "EXPLOSION COMBO" ending (found by me)

**Source.** `mpxi0wzg0TQ`, 64.30 to 64.90 s, 30 fps. Sheet `hbg_excombo_10.jpg`. The hero flies sideways, hands first,
into a slam, with a fire jet behind him.

**What it shows.**
- At 64.39-64.59 (f6-f18 from 64.30) the body lies on its side, low over the floor, with both legs bent behind, both
  fists ahead, and the jet pouring from behind the hips.
- At 64.70 it rolls over the top into the slam.

It is short and mostly hidden by effects. The useful point: a propelled body does not have to fly belly-down. **Lying on
its side and rolling over** is another shape the flight can pass through.

**Principle to take.** A roll of the whole body during the burn is normal for an explosion-propelled body in a Roblox
battlegrounds game. It is not a flaw.

### A5. On file: the R6 side dash, `xMybWUghySg` (sent by the owner, 2026-11-27)

**Source.** RSB Studios "NEW dash VFX, is it clean?", 5.30 to 6.96 s, 30 fps, a fixed camera from the side.
Sheet `xmyb_side30.jpg` (every frame).

**Beat by beat (f0 = 5.50 s, the foot lifting).**
- **f2 (5.53).** A dust puff at the foot and an after-image. The body drops into the lunge.
- **f4 (5.56).** The full low lunge:
  - the torso leans about 50 degrees;
  - the front knee is out in front;
  - the rear leg runs long behind, the knee almost on the floor;
  - the arms are tucked by the body.
- **f6 to f18.** The lunge is held, sliding, with a slight bob.
- **f20 (5.83), f32 (6.03), f46 (6.26) and f62 (6.53).** A re-surge each time: a new after-image and the body dips a little
  lower, then comes back up. The gaps are 12 to 16 frames.
- **f68 to f90.** It rises onto one leg and turns away.

**How the silhouette changes with each push.** **It barely does.** Each surge is a small dip of the same lunge; the
after-image effect, not the body, makes the rhythm read. With the effect removed this is a held lunge sliding along the
ground, which is the J3/J5 failure in its purest form.

**Principle to take.** Keep this for what it was sent for: the low, legs-in-front dash pose of the owner's notes. **Do not
use it as the model for the flight.** It is the plain dash the owner said all the Q moves already feel like ("the exact
same as the shift dash"). Its surge rhythm, about 12 to 16 frames apart, is a useful number: pushes much closer than that
blur into a shiver.

### A6. On file: Jinwoo's flight, `Dbm6SBghSTk` (sent by the owner, 2026-12-07, for the push dash)

**Source.** "Jinwoo's New Skill Dash", the flight at about 10.4-11.0 s (sheet `sheet_flight.jpg` in its folder).

**What it shows.**
- A near-horizontal, head-first body with the arms swept back close along it.
- Radial speed lines all round.
- It arrives with a leg thrust forward and the heel dug in.

It is the owner's feel reference for "a heavy, controllable push", not a propulsion reference: nothing drives Jinwoo but
his own leap.

**Principle to take.** Two things:
- The streamlined, arms-back shape is what a body looks like when it is *carried* by speed. That is the shape *between*
  pushes, not the push.
- The arrival braces a leg out forward. This is the wall stop's idea, not the run-off's.

### B1. On file: Bakugo, "Bakugo's God-like Speed", `HOuCj7gQB-c` (studied for this move before J3)

**Source.** Recliquez, the My Hero Academia final-season fight, 30 fps. Two moments, sheets `bak_hou_14z.jpg` and
`bak_hou_32z.jpg` (every frame).

**Moment 1, 14.40 to 15.16 s (f0 = 14.40).**
- **f0-f4.** A close-up of his face and the blast trailing off his raised arm.
- **f12-f16 (14.60-14.66).** A tight shot from above and behind. The firing arm sweeps back over his body, the hand coming
  from above the shoulder to behind the hip. The legs are drawn up behind.
- **f16-f28 (14.66-14.86).** The body pitched *past* horizontal: the head lower than the feet, skimming the ground, the legs
  high behind, the arm back.
- **f30-f46 (14.90-15.16).** A far shot: a small, low figure with spiral smoke trails. The pose cannot be read.

**Moment 2, 32.50 to 32.96 s.**
- A silhouette in a sea of fire: the body horizontal, one arm back with the flame, the other arm forward, the legs
  trailing.
- The drawing is held on twos and threes. The shape changes come as cuts between drawings, about every 4 to 6 frames at
  60 fps.

**How the silhouette changes.** The arm sweeps from above the shoulder to behind the hip as it fires, so the push is a
*swing* of the arm through a big arc, not an arm already held back. The body goes beyond flat (head down) at the peak of
the push.

**Principle to take.** The push is the arm **travelling** from forward or up to straight back, not the arm sitting back.
At the top of a push the body can overshoot flat, briefly. (That fits the vault's "Dash" note: the upper body pushed past
its travel pose reads as momentum.)

### B2. Bakugo, "X-Catapult", `fFIp6aCMecc` (found by me)

**Source.** "Bakugou new move X-catapult", 0.94 to 2.42 s, 25 fps, the clearest **side-on** shots of an
explosion-propelled flight on file. Sheets `bak_xcat_a.jpg` and `bak_xcat_z.jpg` (every frame). Frames here are 2.4 per
source frame.

**Beat by beat.**
- **0.94-1.14 s (f0-f5 at 25 fps, about f0-f12 at 60).** The blast at a pipe behind him. By the next drawing the body is
  already a small horizontal dart a body-length or two ahead of the cloud. The push is instant: the blast and the body
  already gone are almost the same frame.
- **1.46-1.62 s (side view, f0 = 1.46).**
  - The body is horizontal, the head up and looking ahead.
  - The near arm is bent forward and down under the chest.
  - The legs are in a **flying stride**: the near leg trails straight back, the far knee is driven forward and down under
    the hips, its foot behind the knee.
  - Between f5 (1.50) and f14 (1.62) the legs scissor: the trailing leg lifts and the front knee drives further. **Knee in
    front, foot behind, while flying.**
- **2.02-2.34 s (close side view, f0 = 2.02).**
  - **f0-f5:** the rear gauntlet up and back above the shoulder, the legs bent.
  - **f10-f19 (2.06-2.10):** the blast fires from the gauntlet behind him, and the body straightens like a released
    spring. The arm comes down to straight back along the body line, and the legs straighten behind.
  - **f19-f31 (2.10-2.34):** the long, flat, straight shape holds, head up, teeth gritted, the front arm folded under the
    chest.

**How the silhouette changes with each push.**
- Before the push: bent and compact (arm cocked high, knees bent).
- At the push: straight and long (arm straight back, legs straight).
- Between pushes: the legs scissor in a flying stride.

**Where the oomph comes from.** The spring: bent to straight in a few frames at the blast. The head stays fixed and
level, so the eye reads the body extending *from* the head backwards.

**What reads from behind.** This video has no behind shot. My reading from the side views:
- from behind, the cocked arm would show as an elbow up above the shoulder line, the straightened arm as a short shape
  low behind;
- the scissoring legs would show as the feet changing height.

**Principle to take.**
- **Compact before the push, long at the push.**
- Between pushes, keep the legs alive with a flying stride (a scissor, knee driven forward, foot behind), not a frozen
  trail.
- The head is the fixed point the body stretches from.

### B3. Bakugo, other clips (found by me, checked and set aside)

- `2iqlLWFvRv0` ("Bakugo vs All For One 4K", final season, 152 s): mostly the same fight as `HOuCj7gQB-c` from another upload,
  plus close-ups and effects. It adds nothing readable about the body.
- `Ir4B6Xp0dA0` ("Bakugo Laughs And Crashes Through Buildings", 8 s): the same foot-skid close-ups as `HOuCj7gQB-c`
  12.3-13.9 s, then far shots.
- The foot close-ups (`HOuCj7gQB-c` 12.33-13.93 s) are worth one line. While the explosions push him, his boots skate and
  scrape along the floor, heel and toe striking alternately, with sparks. The body is carried and the feet only touch.
  That is the anime version of our "the legs are carried, not running".

### C1. Real footage: Gravity Industries jet suit, take-off from a run (found by me)

**Source.** "Tactical Jet Suit Drills" `WNDBrSxg3tE`, 14.78 to 15.55 s, 29.97 fps, a fixed camera from the side. The pilot
has a back thruster and two thrusters on each forearm. Sheets `js_drills_takeoff1.jpg` and `js_drills_takeoff1z.jpg`
(every frame).

**Beat by beat (f0 = 14.78).**
- **f0-f6.** The last two running steps, the torso leaning about 15 degrees, the arms hanging straight down with the
  forearm thrusters pointing at the floor.
- **f8 (14.91).** The last push-off: the rear leg extends fully behind, the foot leaving the ground.
- **f10-f20 (14.95-15.11).** As the thrust takes the weight, **both knees come up in front of the hips and the shins hang
  back**, the feet trailing behind and below the knees. Nobody poses this; the legs simply lag behind a body that is being
  pulled forward and up.
- **f22-f34 (15.15-15.31).** The legs swing like a pendulum under the hips, then settle with the knees bent about 40 degrees,
  the feet together behind.
- **The arms stay stiff all the way through.** They are the nozzles: straight, a little back from vertical, hands by the
  thighs. The body pivots round the arms and the arms do not flap.
- The torso stays near upright (15 to 20 degrees forward). A real pilot cannot fly flat, because the arm jets must point
  roughly down to hold him up.

**How the silhouette changes with the thrust.** The stride's long, straight rear leg folds into a tuck as the thrust grows,
and the legs then swing and settle. **The legs, not the arms, show the change of thrust**: they lag when the push grows and
swing forward when it eases.

**Where the "oomph" comes from in real life.** The lag of the passive parts. The thrust moves the shoulders first (the
arms are fixed to the jets), the hips follow, and the legs follow last and swing.

**What reads from behind** (my reading from the side view): the feet rising behind the hips and dropping again as the
legs swing.

**Principle to take.**
- **The limbs that are not pushing are pendulums.** At each push they lag behind (the feet go back and up), and after it
  they swing forward and settle.
- The folded leg shape is **knee in front, foot behind**: exactly the owner's rule, and here it is physics, not a
  convention.
- The pushing limbs stay firm and aimed; the push is shown by the body moving round them.

### C2. Real footage: jet suit landings and forward flight (found by me)

**Sources.**
- `WNDBrSxg3tE` 0.40-2.33 s, a landing (sheet `js_drills_land.jpg`).
- "UK Royal Marines test flying jet suit between moving ships" `1FPqiXTstAw` 46.5-49.4 s, a landing on a ship's deck with
  forward speed (sheet `js_marines_land.jpg`).
- "Gravity Jet Suit | Live experimentation and trials" `fXc_lpCwT3E` 15.4-19.1 s, forward flight over water (sheet
  `js_trials_side.jpg`).
- `WNDBrSxg3tE` 53.4-57.3 s, a standing launch (sheet `js_drills_takeoff2.jpg`).

**What they show.**
- **Forward flight.** The body stays fairly upright, 10 to 25 degrees forward. The arms are down and angled back to push
  forward, the legs hang with a slight bend and the feet together. Faster flight tips the body further and angles the
  arms further back. Real arm thrusters never allow a flat, Superman body; anime and Roblox exaggerate it.
- **Landing from a hover.** A foot reaches down and forward, touches, and the next step follows at once. The arms swing out
  to the sides for balance as the thrust is cut, then the knees bend and the body settles. About 0.4 s from the first touch
  to standing.
- **Landing with forward speed (the marines).** The pilot touches down and *runs* two or three steps out of the speed,
  torso coming upright, arms out. He does not brace or skid. This is the real version of our run-off.
- **Standing launch.** A crouch, the arms pressed down and out, then up. The knees come up under the body at once.

**Principle to take.**
- **Arriving with speed means stepping out of it, not stopping.** The run-off is steps (first foot down under the
  hips, knee in front of the foot, then the next).
- **A stop is a different action**, a brace with a leg out forward (Jinwoo's arrival). That supports the review: the two
  endings are two different movements.
- Cutting the thrust throws the arms out to the sides for balance.

### C3. Iron Man, first flight test (found by me; a film, so physics as staged by animators)

**Source.** "Iron Man - Yeah, I Can Fly - First Flight Test" `PZlL5gZeGDI`, 75.16-76.50 s (the drift across the workshop) and
79.16-80.83 s (losing control). Sheets `im_first_ov.jpg` and `im_fly.jpg` (6 fps).

**What it shows.**
- In the drift the body is upright, the hands down and a little back, palms facing back. Each small burst makes the body
  lurch, and the hands re-aim.
- Losing control: the arms are flung out and forward, and the body tips and tumbles with them.

**Principle to take.** An arm that points its thrust off the body's line **turns the body** (pitch, roll or yaw). That is a
physical reason to put a roll or turn into the flight whenever the hands are not perfectly symmetric. For example, if the
second push comes from one hand, the body rolls away from that hand.

### Looked for and not found

- **JJS and Type Soul.** I searched for a fire or thruster dash in both. The JJS "fire elemental" moveset (`LNeoNl1WeF4`) is a
  skill builder, and the Type Soul results are skill-tree guides and speed guides. Neither has a hand-propelled ground dash
  to read. Not studied further.
- **A Roblox fire dash seen from exactly our game camera at ground level.** A1 is behind-right and A3 is behind but in the
  air. Nothing found is exactly behind at ground level.
- **Bakugo from behind.** None of the anime has a clean behind shot of the propelled flight.

---

## Part B. What the references agree on (the principles for the re-plan)

These come from the references above. Where a point is my own reading or invention, it says so.

1. **A push is an arm travelling backwards, not an arm held back.**
   - Every strong reference shows the firing hand *come in or up first*, then go straight back on the blast:
     - A2, the arm drawn in to the chest between blasts;
     - B1, the arm sweeping from above the shoulder to behind the hip;
     - B2, the gauntlet cocked high, then straight back.
   - A hand already behind cannot push again until it comes back.
   - So **every push after the first needs a reload**, the hand coming forward or in, during the frames before it.
   - J5's hands stayed back the whole flight and only lifted. That is why its pushes read as flapping.

2. **Compact before the push, long at the push.**
   - B2 shows it most plainly (bent, then straight like a released spring), A1 shows it too (long at push 1, folding
     after), and C1 shows it in the legs (long rear leg folding to a tuck).
   - The flight should **alternate between a compact shape and a long shape**, each push turning compact into long.
   - That alternation is the "change of shape with each push" the review asks for.

3. **The parts that are not pushing lag, then swing.** This is the real physics (C1), and it shows in A1 (legs fold after the
   first push) and B2 (the flying-stride scissor).
   - At a push, the free parts lag behind: the legs straighten back and the feet rise behind, the head is left level for an
     instant.
   - After it, they swing through and settle.
   - The order through the body on each push: the firing arm first, then the shoulders and chest, then the hips, then the
     knees, then the feet last.
   - The folded legs are always knee in front of the hip line, foot behind the knee. Fold them by turning at the hip and
     bending the knee. Never slide the leg's top into the torso, which the review flagged at 1.0-1.42 studs.

4. **Each push should be a different shape, not the same shape bigger.** The references vary the push in four ways, and
   the re-plan can choose among them:
   - which hand fires: A1, first the near hand at shoulder height, then a low push at the hip;
   - how high it fires: shoulder, then hip;
   - a roll or turn of the body between pushes: A1's roll, A2's turn, A4's side-lying roll, A3's somersault at the extreme;
   - the legs: trailing straight, then a flying stride, then a tuck.

   My reading: a one-hand push should roll the body away from that hand (C3's physics). That gives a roll for free and
   makes the next push, from the other hand or both, a different outline.

5. **A push reads by contrast with the frames before it** (A3 above all, A1's dead-still guard).
   - If every frame moves equally, nothing stands out.
   - Each push wants 2 to 4 frames before it where the shape settles (the coast, the reload).
   - Then the change happens in 2 to 4 frames.
   - The first push in A1 goes from guard to nearly flat in about 4 frames at 60 fps.

6. **The rhythm quickens as the speed builds** (A2: gaps of 26, 24, 20, 20 frames; my reading of anime B1: drawings every 4
   to 6 frames at the peak).
   - Pushes closer than about 10-12 frames at 60 fps blur into a shiver (A5's surges are 12-16 apart and still read as
     separate).
   - For our 25-frame flight (frames 5-30) this means **two or three pushes**, closing up. **My invention, for the
     planner:** push 1 on the strike frame (5), push 2 about frame 15-17, push 3 about frame 24-26. That gives gaps of about
     10-12 and 8-9 frames, only if the third is kept small. Or keep two big pushes and make the end of the build the long,
     carried shape. The plan has to choose this with the speed curve (`QShape.pace`) under it: each push on a rise in speed.

7. **From the game camera behind, put the change into roll, width and foot height. Pitch barely shows** (A1, A3).
   - The firing arm pointing back at the camera reads as a short shape plus its future effect. An arm cocked up or out to
     the side reads strongly.
   - Feet rising above the hip line read.
   - A roll (one shoulder up) reads.
   - Every push in the plan should be judged by what its silhouette from directly behind does, and the plan should
     describe the behind silhouette of each beat, not only the side.

8. **Real propelled bodies stay fairly upright; the Roblox and anime ones go flat.**
   - Jet suits fly at 10-25 degrees (C1, C2). A1 and B2 fly nearly flat and B1 overshoots past flat.
   - The owner asked for "anime exaggerated feel" (push-dash references, 2026-12-07), so flat is allowed.
   - But the game's Sprint is already a 36-40 degree lean, and J3/J5 lived between 50 and 67 degrees. **Pitch alone has
     been tried twice.** The references say the change between pushes, not the lean, is what sells it.

9. **The two endings are two different actions** (C2, A6).
   - Arriving with speed is a run: the first foot lands under the hips, knee in front, and the next step follows. The
     marines' pilot steps out of the speed with the torso coming upright and the arms out.
   - A stop against a wall is a brace: a leg thrust forward, heel dug in, the body rocking back (Jinwoo).
   - No reference blends one into the other. This supports the review's demand that the run-off and the wall stop be
     separate clips, the stop crossfaded in by code, never a time-jump inside one clip.

10. **The tell.** A1 uses no wind-up at all: a still guard, then the blast frame. A3 uses a launch, and C1 a run-up. The
    plan's 5-frame startup (0.08 s) has room for a load of about 2-3 frames at most. The references say an instant start is
    acceptable for an explosion-propelled body, **provided the first blast frame is a big change of shape**.
    - The review's point 8 still stands: the hands must already be going back on the first frames, before the body moves.
    - A1 does this in a single frame (the arm sweeping back in the flash frame).

## Part C. What I could not check, and what is unsure

- **None of the new references has been seen by the owner.** They are my finds and are not approved; the owner's own
  references for this move are A5, A6 and B1 (B1 was studied before J3).
- **Effects hide the limbs** in the second half of A1 (from 33.75 s) and in most of A2's pushes. What happens to the legs
  and the far arm there is partly unreadable.
- **A3's thrust comes from the back, not the hands.** It is used only for how a body reacts to thrust and for the behind
  view, not for where the arms go.
- **Anime (B1, B2) is drawn on twos and threes.** Its shape changes are cuts between drawings, not motion I can measure
  frame by frame. I used it for the shapes and the order of changes, not for timing.
- **The 60 fps frame numbers come from 25-30 fps video.** They are accurate to about 2 frames.
- **Real jet suits (C1, C2) are slower and more upright** than our move. They give the physics of lag and swing, not the
  look.
- **I did not measure** joint angles from these videos; the degrees given are read by eye from the sheets. Nothing here is
  meant to be copied as a pose.
- **Unjudged:** whether a roll during the flight will fight the code's A/D steering, which turns the whole body. A small
  roll is the clip's, the turn is the code's. That is for the plan to check.
