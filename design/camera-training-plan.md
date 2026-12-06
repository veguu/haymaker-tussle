# Cutscene cameras: what your past feedback says, and the plan to stop repeating it

Written 2026-12-05. A proposal for your review. Nothing in it is built yet.

## What I looked at

I pulled every message you typed about cameras and cutscenes out of the 68 saved session transcripts for this
project and the vault (2026-11-04 to today). 99 messages matched the search words. Most of those were about
animation, effects or sound that happened to use words like "smooth" or "angle". 18 were feedback on a cutscene
camera or a gameplay camera, and they hold about 27 separate complaints, because one message often names three
things.

Three limits on these numbers. Answers you gave by clicking an option in a question dialog are not typed
messages, so the 2026-11-21 dash session (where you picked from pictures) barely appears. The sorting into types
is mine. And sessions older than the saved transcripts are not counted.

## The tally

**How big the subject is on screen: 7 complaints.** This is the largest group. "the camera angles are too far
behind so you cant really see the punches" and "make it closer up" (11-17). "dont make it zoom in on the first
hit" (11-17). "the camera should be more zoomed in during the barrage part, its kinda far away" (11-19). "the
same but zoomed in to match the current position" (11-20). "the zoom out is too much, should only be slight"
(11-24, the running camera). "it doesnt need to be completely zoomed in" (12-05, the cube). In six of the seven I
was too far away or moved too much; in one I was too close.

**What the shot is a shot of: 5 complaints.** These are the ones where you had a picture in mind that I never
asked for. "there needs to be an animation of the rush itself, with an accompanying camera angle that shows you
speeding up to them from behind" (11-17). "from right after the uppercut to only show the player ... then
showing both ... then a zoom in onto the fist and the targets torso" (11-18). "the camera followed the cube as it
falls back to the player, and then the camera would show it getting caught by the HAND, and then zooms out"
(12-05), and then the same thing again an hour later starting with "as i said before".

**Which side the camera looks from: 5 complaints.** "you shouldnt rotate too much and just keep the side view"
(11-17). "the camera angles are still kinda weird" (11-17). "i want the perspective to be behind the player after
the teleport" (11-20), followed by "the camera is in front of the player instead of behind" (11-20), which was a
plain mistake of mine, not a matter of taste.

**How the camera moves: 4 complaints.** "i dont like how it just rotates around, should be more thematic"
(11-16). "instead of the angles snapping i think there should be a smooth tween" (11-17). The rule you gave
later that the camera must feel smooth and intentional, with no buzzing jitter and no needless cuts. And the
rotation in the 11-17 message above.

**Where the fighters stand: 3 complaints.** Not the camera itself, but it shows up as a camera problem. "the
player is too close to the target, they are clipping inside of them during the windup" (11-20). "the target needs
to be a bit farther back, but the angle is good" (11-20). "the player is far too close to the target, like it
looks like theyd get caught up in the explosion" (12-05).

**Pacing: 2 complaints.** "it all happens too fast to the point that you cant recognize whats going on, there
should be some pauses before the camera shifts" (11-17). "why does the cube look so slow when u zoom out and it
falls?" (12-05): the same fall reads slower once the camera is wide, because it crosses less of the screen.

**The camera not matching the drawn impact frame: 2 complaints** (both 11-19).

**"Still off", with nothing named: 2 messages** (11-17, 11-18). These are the most expensive kind: you could
see it was wrong but had no quick way to say how, and I had no way to find it myself.

## What this changes in my earlier answer

I told you a smoothness checker should come first. The tally does not support that. Smoothness of the camera is
4 complaints of 27. Sixteen of the 27 are about size, subject and side, and every one of those can be decided
from a still picture before any camera move exists. So the first thing to fix is when you see the camera, not how
I measure it.

The second finding is the more important one. The project already has a camera route that worked. On 2026-11-21
the dash camera for Haymaker Rush was made in Blender on a scene built from the game's own numbers, shown to you
as a storyboard of stills with options to pick from, measured with `animations/camera/camera_checks.py` after
every pass, and previewed as a real-speed video. You said "Yes, put it in" to the video and "Looks right" in
Studio, with no round of camera changes. That route is written up in the vault at
`08 Animation/06 Pipelines and Tooling/Blender Mastery 2 - Haymaker Cutscene Camera Pipeline, Taste and Self-Checks.md`.

The Cube Spike ending this week did not use it. Its camera is a list of keyframes typed as numbers in
`study/masterclass/tools/fx_spike.py` and played through `stage.camera`, with no storyboard, no options and no
measured checks. It took four rounds of your feedback, and one of them repeated the round before. So the lesson
is not that I lack camera knowledge. It is that the route that works covers one 0.61 second window of one
cutscene, is not required anywhere, and I fell back to typing numbers when the work was in a different folder.
The vault note itself lists this as an open gap: a travelling camera, several cuts in one track and whole
cutscenes were never proven on that route.

## Changed on 2026-12-05 after your answer: cutscenes are keyed in Eclipse, not Blender and never in a script

You answered question 1 with "yes all cutscenes must be animator not scripted" and said you believe Eclipse is
more useful than Blender for anything animated. I asked Eclipse's bridge for its commands (81 in all) and read
the ones for cameras and cutscenes. It has what a cutscene camera needs, and in one place:

- A camera is a rig on the same timeline as the fighters (`camera.add_rig`), so its position, aim and lens are
  keyed with the same bezier easing as a body, and the bodies, props and camera are judged together.
- A camera preview window with composition overlays and a grid (`camera.preview`), several cameras in one
  project with one chosen as active, and a path laid through world points (`motion.camera_path`).
- Event cues on the timeline that carry sounds and markers (`cutscene.add_events`), subtitles, and screen
  effects tied to a camera: vignette, letterbox, screen cover, impact frames, camera shake (`effects.create`).
- A video sync window (`integration.video_*`), which may let a reference clip play beside the timeline.
- `export.cutscene`, which builds a cutscene module into `ReplicatedStorage.EclipseCutscenes`.

Compared with the Blender route this removes the largest cost: in Blender I had to rebuild the scene from the
game's numbers and prove it matched before every camera. In Eclipse the camera is keyed in Studio on the real
rigs, in the real renderer, so a still from the preview is what the game will show.

What I have NOT done is key a single camera in Eclipse. I only read its command list. Four things are unknown
until a test piece is made: whether a cut between two cameras is one camera jumping or a switch of the active
camera; whether the keyed camera can be read back frame by frame for the checker (I expect `camera.rigs` and
`animation.sample` to do it); how the exported cutscene is placed relative to two fighters standing anywhere on
the map, which the game needs and which Eclipse's own export may not do; and what the video sync actually shows.
If the export does not fit the game, the fallback is the one already proven: read the keyed camera out as rows
and play them through the game's own baked-track player.

So wherever the parts below say "Blender", read "Eclipse": the stills come from Eclipse's camera preview captured
in Studio, the motion is keyed on Eclipse's timeline, and the checker reads the camera out of Eclipse. The first
job, before the ladders, is one practice shot keyed in Eclipse in a Studio file of its own to answer the four
unknowns. Blender stays for models, and for a camera only if Eclipse turns out unable to do something.

## The practice shot, done 2026-12-05

One shot was keyed in Eclipse in a file of its own, `study/masterclass/Camera practice in Eclipse.rbxl` (a copy of
the Cube Spike file; the original is untouched): the cube's fall and catch, frames 216 to 405, with a plain block
standing in for the cube. The film is `study/masterclass/Camera practice - cube catch in Eclipse.mp4`, real speed,
three loops. It is practice and is not in the game. Both sit in a folder Git ignores, so they are on this PC only.

The four unknowns, answered. A cut is a single key whose easing is "Constant": the view holds and jumps on the
next key's frame, on one camera. The keyed camera reads back for every frame without touching the playhead, so
the checker can be fed straight from Eclipse. Eclipse's own cutscene export failed every time with an error
inside the plugin, so a keyed camera will reach the game by being read out as rows and played by the game's
existing baked-track player; that read-out is what made the film, so it is proven. The video sync window was not
looked at.

What the read-back caught before I made a single still, each of which would otherwise have been a round of your
feedback: the cube out of the top of the picture for 70 frames of its fall; a jolt in the aim at a middle key; a
dead stop of the camera on the catch frame; and the fighter cut off at the bottom edge half way down. The stills
then caught one thing numbers could not: in the close view the cube covered his face.

The shot as it stands: eight keys. The camera rides down with the cube from above, with him small on the ground
under it, the cube held between 15 and 36 percent from the top of the frame and the floor inside the bottom edge
the whole way; it arrives wide on his whole body as he jumps and grabs; it settles for a third of a second, goes
in to the cube, the arm and his face, creeps, and eases out to his whole body.

What I could not check: I cannot watch the film at speed, so the motion was judged from the camera's speed on
every frame and from stills. What I know is still weak in it: the floor is tight against the bottom edge around
frame 304; the swing into the close view is quick (2 degrees a frame at its fastest); the stand-in block sits on
the end of his arm like a box on a fist; and in the last frame the block covers his chest.

Helpers kept for the next shot: `study/masterclass/tools/eclipse_camera.luau` (keys a camera from a short list of
eye, aim and lens with speeds carried through each key; reads it back; projects a point to the screen; reports
smoothness). What was learned about Eclipse's camera is in the vault note
`56 Field Notes/Keying R6 Clips Through Eclipse Animator's MCP Bridge.md`.

## The five still ladders, made 2026-12-05 (answers pending)

Scene: the approved Boxer right straight at its contact frame (0.317 s into the clip) as the attacker in red, and
a blue target placed on the fist in a recoil pose keyed in Eclipse. File `study/masterclass/Camera ladders in
Eclipse.rbxl` (a copy of the M1 file). Sheets: `study/masterclass/Camera ladder 1 - size.jpg` to `5 - tilt.jpg`,
rebuilt by `study/masterclass/tools/camladder_sheets.sh`. Every still is the 16:9 middle of the Studio view.

The middle step of each ladder is the same base view: 15 degrees round from pure side toward behind the attacker,
4 degrees above level, a 40 degree lens, the pair filling 55 percent of the frame's height, no tilt. Each ladder
changes one thing:

- Size, share of the frame's height the pair fills: 28, 36, 45, 55, 66, 80, 95 percent.
- Height, degrees above level (aimed at the pair's middle): -10, -3, 4, 13, 24, 38, 55.
- Around, degrees from pure side (negative = round toward the attacker's front, positive = behind him):
  -45, -25, -8, 10, 28, 48, 70.
- Lens, degrees, with the distance changed so the size stays the same: 16, 22, 30, 40, 52, 66, 84.
- Tilt, degrees of roll: -20, -12, -6, 0, 6, 12, 20.

My guesses before the owner answers, from their past rulings (to score myself afterwards, not shown to them):
size best 5, accepted 4 to 6; height best 2, accepted 1 to 3; around best 4, accepted 3 to 5; lens best 4,
accepted 3 to 5; tilt best 5 or 3, level accepted.

### The owner's answers, 2026-12-05: "size 7, height 4, around 4-5, lens 4-5, tilt 3-4"

For a two-fighter hit, as numbers: the pair fills about 95 percent of the frame's height (the closest step, so
the true best may be closer still); the camera is 13 degrees above level, which at this distance is just over
head height looking slightly down; it stands 10 to 28 degrees round from pure side toward behind the attacker;
the lens is 40 to 52 degrees; the picture is level or tilted up to 6 degrees with the horizon rising toward the
target's side.

My guesses scored: around and lens right, tilt half right (I guessed the opposite direction first), size and
height wrong. I expected a wider and lower camera than they want. Both wrong guesses came from treating a ruling
about one shot as a rule: "both bodies in their entirety and the floor beneath" was said about the flurry on
2026-11-17, and "low and close" was picked for the dash. For a single hit they want it close and from slightly
above. The latest answer wins for this kind of shot; the older remarks stay as rulings about those two shots.

Corrected by the owner the same day: "the view depends on the moment in the cutscene. if its a heavy hit, like a
final blow, it should be closer up (would zoom out after to show the knockback impact), and for just light regular
hits like a combo it would be farther to show both players body". So size 7 is the size of a heavy or final blow,
not of every hit, and the 2026-11-17 flurry ruling (both bodies whole, the floor beneath) was right for light
hits all along. The taste record is therefore a table of kinds of beat against the dials, not one range per dial,
and the shot list must name each shot's kind of beat. Kinds of beat seen in the cutscenes so far: a light combo
hit or flurry; a heavy or final blow; the knockback after it; a wind-up or charge; travel (dash, leap, rush); one
fighter alone; following a thrown or falling thing.

Their picks on ladder 6, sent back with the sheet: "light hit 2, heavy hit 6. or something around that, theres no
real strict bounds for camera work". Read from ladder 6, the only sheet attached: a light hit shows both fighters
from about the knees up, heads just inside the top; a heavy hit is a close view of the fist and the chest it
lands on. And the more important half: there are no strict bounds. That changes Part 2 below. The checker must
not pass or fail a shot on size, height, angle, lens or tilt. Those are starting points for the first stills and
it only reports them. It fails a shot on what is plainly broken: the subject out of the frame, the camera on the
wrong side, a jolt, a dead stop, a body through another body. It also means fewer ladders are worth making: the
stills stage of each cutscene, where the owner picks from pictures of the real shot, does the fine choosing.

Not yet known: each ladder was judged with the other four at the base view, so the combination of all five picks
has not been seen together, and size ended on its last step. A sixth ladder at the picked combination, running
from the picked size to much closer, answers both.

## The three motion ladders, made 2026-12-05 (answers pending)

Same scene as the stills, now moving: the Boxer right straight, a six-frame freeze on contact, and the target
sliding back 16 studs upright and slowing to a stop (its recoil and slide keyed in Eclipse and baked). Every
version is one whole beat: the light-hit view through the wind-up, a push-in that arrives on the heavy-hit
close view at contact, the freeze, then a pull-out to a wide view that holds both fighters when the target stops.
All 21 cameras were keyed in Eclipse and read out; the films are real speed at 60 frames a second, cut from
recordings slowed five times. Films: `study/masterclass/Camera motion ladder 1 - pull-out speed.mp4`,
`2 - push-in speed.mp4`, `3 - ease shape.mp4`, rebuilt by `tools/camladder_films.sh`.

- Ladder 1, how long the pull-out takes (it starts fast and settles): 6, 10, 15, 22, 30, 42, 56 frames, which is
  0.10 to 0.93 seconds. Push-in fixed at 8 frames.
- Ladder 2, how long the push-in takes (it speeds up into the contact): 2, 4, 6, 9, 12, 15, 19 frames, which is
  0.03 to 0.32 seconds; 19 is the whole wind-up. Pull-out fixed at 22 frames.
- Ladder 3, the shape of a 30-frame pull-out. Versions 1 to 4 start gently: 1 is an even speed with no easing,
  2 to 4 ease in and out more and more sharply (Sine, Cubic, Quint). Versions 5 to 7 start at full speed and
  settle: softly, harder, hardest (Quad, Quart, Exponential out).

My guesses before the owner answers: pull-out best 3, accepted 2 to 4; push-in best 3, accepted 2 to 4; ease
shape best 6, accepted 5 to 7, none of 1 to 4.

What I could not check: the films at speed. I checked that each version starts and ends on the right views, that
the speeds read back from Eclipse match what each version is meant to be, and one frame in six of three versions
per film. Studio rendered about 9 frames a second while recording, so the films hold about 45 different pictures
a second, not a full 60.

## The owner's reply to the motion ladders, and the anime study it asked for (2026-12-06)

The owner did not pick from the three films. They said: "with heavy hits, usually there will be some delay where
the hit sinks in to show its impact. please do ur research with like popular anime clips, like from one piece,
jjk, jojo, one punch man (season 1 only). i think that nuance is incredibly important and that can only be gaiend
by actually studying how camera work goes". My ladders froze the hit for six frames, a tenth of a second, and
then pulled the camera out.

Nine heavy hits from eight clips were measured frame by frame. The study is in the vault,
`63 VFX Creation/Anime Heavy Hits - How the Camera Lets a Hit Sink In, Measured From 9 Hits.md`, and the four raw
reports with every beat table are in `design/cutscene-study/21-anime-heavy-hits/`. In short: the victim never
travels on contact; the fist stays buried for 0.9 to 7.3 seconds, 3.0 in the middle, on a tight view where
something keeps moving on every frame; one to seven-frame glimpses and colour changes mark the contact; and the
release is a hard cut to a view 3 to 20 times wider, usually locked, in which the result does the moving. A
smooth pull-out from the close view, which is what my first ladder varied, appears once in nine.

So two of the three motion ladders tested the wrong thing and their answers are not needed: the pull-out speed
and the ease shape of a pull-out. The push-in ladder still stands. What should replace them, if the owner agrees:
one ladder for how long the sink-in lasts in a game-length cutscene (a tenth of a second up to about 1.8), and
one that puts three kinds of release side by side: the smooth pull-out, a cut to a locked wide that the target
flies across, and a cut to a shot that follows the target's flight before the wide.

One thing to keep apart from this: on 2026-11-18 the owner rejected a knockback that was "delayed". That was
three quarters of a second of a near-still wide view with nothing happening. A sink-in is tight, alive, and ends
in a release at full speed.

## Motion ladders 4 and 5, made 2026-12-06 from the anime study (answers pending)

The owner said yes to the two replacement ladders, and during the work removed a rule I had been carrying:
"ultimates dont need to be 3 seconds pls remove that rule. it was just direction for a specific one". So the
sink-in ladder runs longer than first planned.

Same scene and bodies as before. Every version: the light-hit view through the wind-up, a push-in arriving on
the close view at contact, then the SINK-IN: the fist stays on the target, the target does not travel, the camera
creeps in about six percent, and the picture shakes hard on contact and dies away. Then the release. The shake
and the flash are added by the playback script the way the game adds them; the cameras are keyed in Eclipse.
Films: `study/masterclass/Camera motion ladder 4 - how long the hit sinks in.mp4` and
`5 - three ways to release the hit.mp4`, rebuilt by `tools/camladder_films2.sh`.

- Ladder 4, the length of the sink-in: 6, 15, 24, 36, 54, 84, 132 frames, which is 0.10, 0.25, 0.40, 0.60, 0.90,
  1.4 and 2.2 seconds. The release is the same in all seven: a two-frame white flash and a cut to a locked wide
  view about six times wider, which the target slides across.
- Ladder 5, the release, with the sink-in fixed at 0.6 seconds. Version 1 is a smooth pull-out to the wide in 22
  frames with no flash. Version 2 is the flash and a cut to the locked wide. Version 3 is the flash and a cut to
  a shot that travels beside the target for 14 frames, then a cut to the wide for the stop.

My guesses before the owner answers: sink-in best 4 (0.6 s), accepted 3 to 5; release best 3, then 2, with 1
rejected.

What these films cannot show, and it matters: in every anime sink-in something moves on every frame (redrawn
lines, lightning, rain). These stand-ins have no effects, so the sink-in here is a close view with a shake and a
slow creep and nothing else. A long sink-in will look emptier in these films than it would in a finished
cutscene. I checked the cut frames and the release against sampled frames; I could not watch them at speed.

### The owner's answer, 2026-12-06: "sink 5, release 3"

A sink-in of about 0.9 seconds, and a release by a flash and a cut to the shot that travels beside the target,
then the wide. My guesses: the release right; the sink-in one step short (I guessed 0.6, with 0.9 inside the
range I expected them to accept). Across the whole calibration my first guesses have leaned the same way each
time: too wide, too low, too quick. The owner's taste for a heavy blow is closer, slightly from above, and held
longer than I assume.

## Where the calibration stands

For a heavy blow between two fighters the starting values are now: the light-hit view (both from about the
knees up) through the wind-up; a push-in to a close view of the fist and chest by contact; a sink-in of about
0.9 seconds with the picture alive; a flash and a cut to a travelling shot beside the target; a cut to the wide
for the stop. The camera sits just over head height, 10 to 28 degrees round from side toward behind the attacker,
on a 40 to 52 degree lens, level or tilted up to 6 degrees. A light combo hit keeps the light-hit view and
releases at once. All of it is where the first stills start, not a set of limits.

Not answered: how fast the push-in arrives (motion ladder 2). Not laddered at all: wind-ups, travel, one fighter
alone, following a thrown thing; those are chosen from stills of the real shot. Not built: the checker (part 2).
The real test is still the one at the end of this plan: the next cutscene made this way, and how many rounds of
camera feedback it takes.

## The plan

### Part 1: one route for every cutscene camera, with your picture-based approval before any motion

Every cutscene camera, in the game or in the study folder, goes through the same four stages, and I do not start
a stage before the one before it is agreed.

The first stage is a shot list in words, written as part of the design plan you already ask for. For each beat it
says what the shot is a shot of (the fist, the cube, both fighters whole, the attacker alone), where the camera
stands in plain words (behind the attacker, pure side, low three-quarter), how much of the frame the subject
fills, whether the camera is still, drifting, following or cutting, and why it changes when it changes. This is
the stage that would have caught all five "what is the shot of" complaints, because those were pictures in your
head that I did not ask about. Where you have a picture in mind you tell me here, in one line per shot, or you
fly the Studio or Blender view to the angle and say "this", and I read the numbers from it.

The second stage is the storyboard. I build the scene in Blender from the cutscene's real positions, as the dash
route does, and render stills of each shot's key moments with Blender's viewport render. For any shot where I am
choosing between real alternatives I show three or four of them side by side, with the reference's frame for the
same beat above. You pick. Size, side and subject are all settled here, on stills, in a few minutes.

The third stage is the motion: the moves between the agreed stills, checked by the tool in part 2 before you see
anything, and then one real-speed video, looped three times, beside the reference.

The fourth stage is the game or the study film, where the only question left should be whether it feels right.

What this needs that does not exist yet: the Blender scene builder (`animations/camera/build_scene.py`) is
written for Haymaker Rush only, reading `lune/camera_scene.luau`. It needs a second way in, so a study piece such
as Cube Spike can hand it the two bodies' positions per frame and its props (the cube). I have not yet checked
how much of a study piece's motion can be exported per frame; that is the first thing I would verify, and it may
turn out that study cutscenes need their bodies sampled in Studio instead.

### Part 2: the checker, widened from one shot to any shot, with checks that come from your complaints

`camera_checks.py` already measures, for the dash window only: whether both fighters are whole in frame on a
wide screen and a tablet, that the attacker stays on screen-left, how big the attacker is on screen, the pan
speed, the camera's speed and its change between frames, whether the camera has settled before contact, and how
close the lens comes to a body. The times, the names of the fighters and the final view are written into the
file, so it cannot be pointed at another cutscene.

I would rework it to take any camera as plain rows (time, eye, look, lens, roll, and where the cuts are) plus
the positions of whatever is on stage, so the same tool reads a Blender camera, a baked game track, the game's
shot keys and a study piece's `stage.camera` rows. Then add one check per type of complaint in the tally:

- Size: the subject's height as a share of the frame, on every frame, held against the range agreed for that
  shot at the storyboard. Today the tool prints size and the note says "report, don't chase". With an agreed
  range it becomes a pass or fail.
- Side: the camera's angle around the attacker's facing, printed as a word (behind, three-quarter behind, side,
  three-quarter front, front) and compared with the word in the shot list. This catches "in front instead of
  behind" before you do.
- Subject: the thing the shot list names must be in frame, and for a followed object such as the cube, how far
  it wanders from its place on screen.
- Pointless motion: how many degrees the camera swings around the action inside one shot. Anything over a small
  amount, as a starting value 15 degrees, has to be explained by the shot list or it is removed. This is the
  "it just rotates around" complaint turned into a number.
- Pace: the time between one change of view and the next, flagged when it is shorter than the shortest hold in
  the measured references for that kind of beat, and the subject's speed across the screen before and after
  every cut or zoom, flagged when it drops sharply, which is the cube that looked slow.
- Spacing: the gap between the two bodies on every frame, and any frame where one body is inside the other.
- Smoothness: speed, change of speed and change of that again, per shot, for the camera's position, its aim,
  the lens and the roll, with cuts excluded. The dash version covers position and aim only.

The tool prints one line per failed check with the time it happens at, and renders the still for that time, so
I look at the exact frame instead of guessing. It cannot judge whether a shot is beautiful. It removes the
mistakes that have a number, which by the tally is roughly half of what you have had to tell me.

### Part 3: a ladder session to turn your taste into ranges

The same idea as the sound ladders. Each ladder takes one moment and changes one thing across seven versions,
and you say which ones are acceptable and which is best. Your answers go into the camera note as ranges, and my
first storyboard for the next cutscene starts inside them.

Five ladders are stills, which you can judge in seconds each: how much of the frame the two fighters fill on a
hit; how high the camera is, from floor level looking up to above the heads looking down; where it stands around
the action, from pure side to over the attacker's shoulder; the lens, from long to wide with the size held the
same, which changes how deep the picture feels; and the tilt, from level to about 20 degrees.

Five are short real-speed clips, because they are about motion: how sharply a move between two views eases in
and out; how fast the camera drifts while holding; how long a view holds before the next change; how hard the
camera pushes in on a hit; and how tightly it follows a moving thing, from locked on to trailing loosely.

I would make them in Blender on two moments you already know: the flurry of Haymaker Rush for the two-fighter
ladders and the cube's fall and catch for the following ones. You answer in one pasted line per ladder, the way
you do for sounds. I expect about half an hour of your time for all ten, and it can be split into the five
stills first.

A caution I would write into the result: these are ranges for those two kinds of moment, not laws for every
shot. A close-up of a fist and a wide shot of a throw want different sizes, and your own rule is that a remark
about one piece is evidence of taste, not a law.

### Part 4: one camera rulebook

Your camera rulings are spread over one long memory, four vault notes, the shot comments in `Ultimates.luau` and
several handoffs, and some were replaced by later ones (no snap cuts, then freeze and snap on big hits). I would
gather them into the existing Blender Mastery 2 note rather than start a new one: its taste section becomes the
single list, each line dated and marked as a standing rule, a ruling about one shot, or replaced. Its checklist
gains the four stages above. The session-review rule you set today then keeps it current.

## Order

Part 1 costs nothing to start: it is a rule about what I show you and when, and it applies from the next
cutscene. Part 4 is an afternoon of reading and no building. Part 3 needs the Blender scene for two moments,
which is also the first real test of the widened scene builder. Part 2 is the largest piece of code and can be
handed to Codex in pieces once the row format is fixed, with me reviewing it.

So: rulebook and the four-stage rule first, then the still ladders, then the checker, then the motion ladders.

## What I am unsure of

Whether a study piece's bodies and props can be exported per frame into Blender without sampling them in Studio.
Whether the "shortest hold" numbers in the ten reference studies are complete enough to use as pass marks; the
studies have beat tables but I have not re-read them for this. And whether ten ladders is the right set: the
tally says size and side matter most to you, so those two are sure, and the others are my judgement of what a
camera has left to vary.

## Questions for you

1. The Cube Spike camera was typed as numbers in a script, which also goes against your rule that cutscenes are
   made in Blender. Should every cutscene camera, study pieces included, be designed in Blender from now on? I
   recommend yes.
2. For the ladders, are the Haymaker Rush flurry and the Cube Spike fall and catch the right two moments, or is
   there a cutscene you care about more?
3. Do you want all ten ladders, or the five stills first and the motion ones only if the stills prove useful? I
   recommend the stills first.
4. Stage one asks you for one line per shot when you have a picture in mind. Is that acceptable, or would you
   rather I always propose the shot list and you only correct it?

## How to judge whether this worked

The next cutscene made after this is built should reach you with a shot list you agreed, stills you picked from,
and a checker report with no failures. Count the rounds of camera feedback after the first video. The dash took
none; Cube Spike took four. If the next one takes more than one, the session review should say which type of
complaint got through, and that type becomes a new check or a new ladder.
