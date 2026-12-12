# Heroes Battlegrounds, Human Architect: combat timing measured frame by frame

Source: `study/refs/combat_games/video/z4n436s3MvQ.mp4` (1280x720, 60 fps, 50 s, 3000 frames).
Measured 2026-12-05 with ffmpeg only (contact sheets with the frame number burned in, plus a per-frame
pixel-difference curve of the fighters' region to find the first frame of motion and any freeze).

## How it was measured

A 2 fps overview of the whole video shows the showcase is cut into labelled segments: SPAWN ANIMATION,
M1S (12.5 to 18.9 s), DOWNSLAM, UPPERCUT, DASH (30 to 35 s, a skill called "Dash" that ends in a hit,
not a plain movement dash), AERIAL SLAM, RENOVATION, DIRTY WORK. There is only **one M1 string** in the
video (four hits on a "Weakest Dummy"), so only one string is measured.

The M1 stretch was cut from **12.400 s**, so sheet frame `n` = video time `12.400 + n/60` s = absolute
video frame `744 + n`. Every frame from n = 0 to 395 was put on sheets (cropped to the fighters), and the
knockback was re-cut uncropped and in full-resolution crops.

Real frame resolution: the stretch really has 60 distinct frames a second. ffmpeg's duplicate detector
found 4 repeated frames in 396 (n = 158, 178, 193, 238: the difference from the frame before is 0.1,
the same as a frozen picture), so the game ran at about 60 fps with a dropped frame now and then. All
timings below are in video frames of 1/60 s.

What hid things: the camera sits right behind the attacker, so the punching arm is often behind his own
body; the victim turns white on each hit and the VFX (purple sparks, black ground spikes on hit 4) cover
the contact; on hit 4 the camera zooms in and then pulls back out until about n = 252, so screen
distances before that frame are not comparable; the black spikes hide the victim's landing.

Marks: **sure** = seen directly; **±1** = within one frame; **unsure** = estimate, reason given.

## The M1 string (one string, four hits)

Contact = first frame the victim turns white (the white flash comes on the same frame as the dummy's
health number dropping 4 points: 94 -> 90 -> 86 -> 82 -> 78). "Start" = first frame the attacker's body
moves (motion curve rises above the idle level, confirmed on the sheets).

| Hit | Start (n / s) | Contact (n / s) | Startup | Contact to next contact | Body settles back to stance | Still frames before next start |
|---|---|---|---|---|---|---|
| 1 | 50 / 13.233 (±1) | 66 / 13.500 (sure) | 16 f = 0.27 s (±1) | 52 f = 0.867 s (sure) | about 96 (unsure, ±3) | about 8 f (96-103), not fully still (unsure) |
| 2 | 104 / 14.133 (±1) | 118 / 14.367 (sure) | 14 f = 0.23 s (±1) | 52 f = 0.867 s (sure) | about 139 (unsure, ±3) | about 15 f (139-154) of near-idle (unsure) |
| 3 | 155 / 14.983 (±1) | 170 / 15.233 (±1, the health tag was cut off by the camera tilt, the white body is sure) | 15 f = 0.25 s (±1) | 53 f = 0.883 s (±1) | about 198 (unsure, ±3) | about 8 f (198-205) (unsure) |
| 4 (finisher) | 206 / 15.833 (±1) | 223 / 16.117 (sure) | 17 f = 0.28 s (±1) | end of string | about 252 (±2) | - |

What each hit looks like (for context, not timing): hit 1 a rising hooking swing with a purple-charged
fist; hit 2 a stepping swing with a lifted leg; hit 3 a low spinning sweep with a yellow ring; hit 4 the
attacker flashes solid yellow from n = 208 to about 220 (a finisher cue that lasts most of the startup),
then strikes and a cluster of black spikes erupts from the ground under the victim.

**Startup is very even: 14 to 17 frames, about 0.25 s, every hit. Contact to contact is 52 to 53 frames
(0.87 s), regular to the frame.** That regularity suggests the next swing is gated by the game (a
per-swing time of about 0.87 s) rather than by when the player clicked, but this cannot be proved from
video.

**Hit freeze: none visible (unsure).** The motion curve stays high on the contact frames and right after
(hit 1: 13.3, 8.4, 17.2 on n = 66-68; hit 2: 16.2, 14.1, 16.5 on 118-120), so neither body holds still
for several frames. On hit 1 the attacker's pose is about the same on 66 and 67, so a 1 to 2 frame hold
under the VFX cannot be ruled out. The victim stays white for about 12 to 14 frames per hit (hit 1:
66 to about 79; hit 4: 223 to about 236), which is the hit's "flash", not a freeze.

**Standing still between punches: yes, a little.** Each swing's animation is about 40 to 45 frames long
from start, then the attacker is near his idle stance for about 8 to 15 frames before the next swing
starts. The difference curve in those gaps is 1 to 4 (idle before the string was 0.1 to 0.4), so he is
settling, not frozen. Unsure by ±3 frames on where "settled" begins.

**Movement through the string:** the attacker stays in contact with the victim the whole string; any
forward step per punch is small, under about half a body width (unsure, the camera follows him). Hit 4
has a long forward stride (legs wide from n = 210 to 222) but he is already touching the victim. The
victim is **not pushed back** by hits 1 to 3: it stays on its spot, rocks slightly and turns white.

## Knockback (hit 4)

- Contact n = 223 (16.117 s). Victim still upright and white on 224 to 228.
- **First frame the victim moves away: about n = 230 (±2).** It tips and lifts on 230 to 232.
- **It leaves the ground and tumbles**: upside down (legs up) at n = 240 to 244, flies behind the spikes,
  comes down and **lies flat (ragdoll-like)**. Height: clearly off the ground, roughly one body height at
  the peak (unsure: the victim is moving away from the camera and the camera is still zooming, so the
  height cannot be measured well).
- **Stops: lands about n = 262 to 264 and is lying still by 268 (±2).** The name tag over its head stops
  moving on screen at n = 264 to 268 and stays on the same pixel (x about 420 to 430, y about 348) until
  the victim gets up, so there is **no slide after landing**. Air time about 32 to 34 frames (0.55 s).
- **Victim stands again: lying at n = 352, upright at n = 358** (snaps upright; first upright frame 353
  to 358, unsure by 3). Time on the ground after landing about 90 frames (1.5 s).
- **Distance: about 40 studs, about 8 body heights (unsure, plausible range 30 to 45 studs).** Method:
  at n = 358 the camera is still, the attacker is 210 px tall and the standing dummy 53 px tall, so the
  dummy is about 4 times farther from the camera; the horizon from those two sizes and feet positions
  comes out at y about 318 px, which agrees with the far wall, so the geometry is consistent. Turning
  that into studs needs the camera's field of view: with Roblox's default 70 degrees the attacker is
  about 12 studs from the camera and the dummy about 48 studs from the camera and about 21 studs to the
  side, which puts it about 42 studs from the attacker, minus the 2 to 3 studs it started in front of
  him. If HBG uses a wider field of view the distance is smaller (80 degrees gives about 35 studs).
- **Fast-then-slow or even: can't tell.** The victim flies mostly straight away from the camera and the
  camera is still pulling back until about n = 252, so screen positions every 6 frames mix the victim's
  travel with the camera's. What can be said: the name tag drifts left at a steady 3 to 4 px a frame
  from n = 236 to 264 with no visible slowing, then stops dead on landing.
- **Attacker after the last hit:** back in his idle stance at about n = 250 to 252 (about 28 frames,
  0.47 s, after contact) and does not move again before the segment ends, so the first frame he could
  move freely is not visible.

## Dash ("DASH" segment, a dash-strike skill)

Cut from 30.200 s (frame n = 30.200 + n/60 s), every 2nd frame on one sheet plus the motion curve.
The attacker stands still to n = 28, a white ring flashes at n = 30 to 32, he launches with a long
yellow and purple trail, the camera swings round to follow him, he arrives beside the dummy at about
n = 48 to 50 and the hit lands at n = 66 (big white flash, health tag drops from 42.0).

- Fast travel: about n = 31 to 49, so about 18 frames (0.3 s) (unsure ±3: judged from when the dummy
  stops growing on screen).
- Distance: the dummy starts about as far from the camera as the knocked-down dummy above (about
  4 times the attacker's distance), so roughly 30 to 40 studs, 6 to 8 body heights (unsure, same field
  of view assumption, and the camera turns during the dash).
- Per 3 frames: can't tell; the camera rotates and follows during the travel.
- This is a special move with its own startup (about 30 frames from the ring to the arrival) and a
  hit, not a plain movement dash. No plain dash appears in the video.

## Numbers on screen

- Dummy health tag: 94.0 at the start of the string (n = 14), 90.0 from n = 66, 86.0 from n = 118,
  82.0 by n = 173 (tag off screen at 170), 78.0 by n = 224. So **each of the four M1s does 4 damage,
  the finisher included.**
- DASH segment: the dummy shows 42.0 before the hit (n = 36 onward); the value after the hit is not
  readable.
- No cooldown numbers or combo counters are shown.

## What could not be measured

- A second or third M1 string (the video has only one).
- Hit freeze of 1 to 2 frames under the VFX (none of several frames is visible).
- Whether the 0.87 s rhythm is a game limit or the player's clicking.
- The knockback's speed curve and exact height (camera zoom and travel away from the camera).
- The first frame the attacker could act after the finisher.
- A plain movement dash (only the "Dash" skill is shown).

## Sheets (in `sheets/`)

Frame numbers on these sheets are `n`, counted from 12.400 s (time = 12.400 + n/60 s).

- `hbg_m1_hit1_13.40.jpg`: n = 60 to 89 (starts at 13.400 s), hit 1 contact at 66, white flash, follow-through.
- `hbg_m1_hit2_13.90.jpg`: n = 90 to 119 (starts at 13.900 s), recovery of hit 1, idle gap, hit 2 start at 104 and contact at 118.
- `hbg_m1_hit4_15.90.jpg`: n = 210 to 239 (starts at 15.900 s), yellow finisher flash, contact at 223, spikes, launch.
- `hbg_knockback_16.27.jpg`: n = 232 to 292 every 4th frame (starts at 16.267 s), full-resolution crop of the flight, landing and lying still.
