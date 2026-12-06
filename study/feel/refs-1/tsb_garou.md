# TSB Garou: combat timing from `55k1FFlAheI.mp4`

Source: `study/refs/combat_games/video/55k1FFlAheI.mp4` (The Strongest Battlegrounds, Garou, "5 levels of
Garou combos", 1280x720, 60 fps, 6019 frames). Measured 2026-12-05 with ffmpeg only.

## How it was measured

- A 2 fps overview of 0:00-1:40, then every frame at 60 fps for 3.5-7.5 s (dash and the level-1 string)
  and 24.8-25.9 s (a launch / knockback in the level-2 combo), cropped to the fighters. A 10 fps pass of
  22-28 s located the level-2 moves.
- **Real frame rate: 60 distinct frames a second (sure).** ffmpeg `mpdecimate` kept 180 of 180 frames in
  4.5-7.5 s and 66 of 66 in 24.8-25.9 s; neighbouring frames on the sheets all differ. One video frame =
  1/60 s = 16.7 ms.
- Frame numbers below are counted from the start of each cut: **frame n of the string = 3.5 s + n/60**;
  **frame n of the knockback = 24.8 s + n/60**. The sheets carry the same numbers.
- Per-frame audio peaks (one 1/60 s window per video frame) were read as a second clue. The video has
  music under the game sound, so onsets are clues, not proof.
- **What hid things.** The whole video uses the over-the-shoulder camera, directly behind Garou and looking
  along the line of attack. The victim stands behind Garou's body, so the punching arm, the contact point
  and the victim's flinch are covered in most frames. All movement toward or away from the victim is along
  the depth axis, so distances can only be estimated from how big the victim looks. The camera also swings
  (frames 127, 206-213 of the string). There is no side view of any M1 string anywhere in the video
  (checked on the 2 fps overview of all 100 s). The victim's health bar shows no drop you can see at this
  size, so it cannot mark the hits either.

## Dash into the string (0:04.5-0:05.0)

| Event | Frame | Time | Certainty |
|---|---|---|---|
| Garou winds up and leans before the dash (arms, then the body tips forward) | 38-61 | 4.13-4.52 s | within 2 frames |
| White dash ring at the feet, first frame of fast travel | 62 | 4.53 s | sure |
| Blue dash trail ends, Garou is at the victim | 90 | 5.00 s | within 1 frame |
| Victim's health bar first appears (first hit landed) | 91 | 5.02 s | sure |

- **Dash: about 28 frames (0.47 s)** of fast travel, sure to within 1-2 frames.
- **Distance: unsure, roughly 25-40 studs (5-8 body heights).** Worked out from the victim's apparent
  height against Garou's (about 20 px vs 125 px at frame 60, 40 px at frame 72, 50 px at frame 78, sheet
  pixels), assuming Roblox's default 70-degree field of view and a still victim. The game's real FOV is not
  known, and a 20 px figure is good to about 15 %, so treat this as an order of magnitude.
- **Speed profile: unsure, looks fast-then-slowing.** The victim's apparent height doubled between frames
  60 and 72, then grew only about a quarter between 72 and 78; that fits a dash that starts fast and eases
  off, but perspective at these sizes is too coarse to give a figure for every 3 frames.
- The victim stood still on the blue pad during the dash (sure).

## Level-1 string (0:05.0-0:07.5): punch by punch

**Can't tell the individual punches.** Garou's body hides his own arms and the victim for almost every
frame, so the start, contact and end of each M1 cannot be read. What can be seen:

| Clue | Frames (time) | Certainty |
|---|---|---|
| First hit: health bar appears; white streak flashes around the victim 91-93; victim's stick snaps 94-98 | 91 (5.02 s) | sure that a hit lands here; whether it is the dash's own hit or M1 #1 is unsure |
| Garou changes pose (new strike starting?) | 118, 127, 145, 150, 167, 174, 184 | within 1 frame for each change; which are M1s is unsure |
| Victim visibly reacts (head turns, stick jerks) | 94, 129-130, 133-134, 153-156, 182-184 | within 1-2 frames |
| Loud audio onsets | 111, 120, 129, 135, 144, 155-157, 174, 180-183, 192, 213, 221, 234 | sure as sound peaks; not sure which are hits, swings or music |
| Camera swings round, the combo goes on into a launch move (blue effects 7.0-8.5 s) | 206-213 | sure |

- Pose changes line up with audio onsets at 118/120, 127/129, 145/144, 174/174 and 184/183, so those are
  probably strikes. Their spacing (9, 18, 29, 10 frames) is uneven and does not show four evenly spaced
  M1s; the string may hold an M1, a skill or a cancel in between. **No startup, contact-to-contact gap or
  hit freeze figure is given: any number would be a guess.**
- Hit freeze: can't tell. Nothing obviously freezes on contact at 91; the victim's stick keeps moving
  from 94 to 98.
- Movement through the string: Garou and the victim stay together on the pad from frame 91 to about 200
  (sure), so the victim is not pushed out of reach by the ordinary hits. How far each hit carries both
  of them can't be told from this camera.

## Knockback in the level-2 combo (0:24.8-0:25.9)

The victim is already off the ground above and in front of Garou at frame 0 (from the move before).

| Event | Frame | Time | Certainty |
|---|---|---|---|
| Victim tips over to lying flat and starts moving away | 19-22 | 25.12-25.17 s | within 2 frames |
| Victim stops moving across the screen | about 44 | 25.53 s | within 3 frames |
| Victim stays lying flat, not moving, to the end of the cut | 44-65 | to 25.88 s | sure |
| Garou turns with blue fists (acts again) | 50-52 | 25.63-25.67 s | within 1 frame |

- **Travel time: about 22-25 frames (0.37-0.42 s), unsure to 3 frames.**
- **Body: lying flat (ragdoll-style), not upright (sure).**
- **Distance and height: can't tell.** The victim moves up the screen, which from this camera can be either
  away from Garou or up into the air, and its apparent size changes by only about 10 %. Its shadow can't be
  picked out to separate height from distance.
- Whether it is an uppercut, the 4th M1 or a skill: unsure; the 10 fps pass shows an uppercut and a
  downslam (white ring at the floor about 27.0-27.1 s) in this stretch, but which frame is which move
  needs a clearer view.
- First frame the victim stands again: not in this cut.

## Numbers on screen

None that state a timing. The HUD shows a "RAMPAGE" bar and the hotbar; the cooldown digits are too small
to read at 720p.

## Sheets (in `sheets/`)

| File | Starts at | Frames shown |
|---|---|---|
| `tsb_dash_4.50.jpg` | 4.500 s | string frames 60-89 (dash ring at 62) |
| `tsb_string_4.83.jpg` | 4.833 s | string frames 80-119 (arrival, first hit at 91) |
| `tsb_string_5.50.jpg` | 5.500 s | string frames 120-159 |
| `tsb_uppercut_24.80.jpg` | 24.800 s | knockback frames 0-65 |

Frame n on a sheet = the cut's start (3.5 s for the string sheets, 24.8 s for the knockback) + n/60 s.
