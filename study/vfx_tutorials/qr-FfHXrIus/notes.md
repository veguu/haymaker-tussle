# T11 - Hazaze - Every Animation I made for the Boxing Zero demo (qr-FfHXrIus)

- 1:29, 1920x1080 60 fps, no captions, no voice (music only). Studied 2026-11-24.
- How: a 1 s overview pass (2 sheets), two stills, 12 fps cropped sheets of 0:57-1:07 (jabs/uppercuts) and 0:26-0:31 (forward dash), and a full 60 fps sheet of one uppercut (1:05.95-1:06.93). Not every section was read at 10+ fps (see below).
- Labels: **Observed** (picture), **Inferred** (mine).

## Structure (Observed, on-screen labels)
| Time | Clip |
|---|---|
| 0:01-0:06 | eagle ability usage (winged character) |
| 0:07-0:12 | coach idle animation |
| 0:13-0:25 | eagle spawn animation |
| 0:26-0:32 | forward dash + light attacks |
| 0:33-0:34 | forward step |
| 0:35-0:39 | sidestep |
| 0:40-0:43 | block hits |
| 0:44-0:51 | backstep + dodges |
| 0:52-0:56 | front/back dodges |
| 0:57-1:13 | jabs + uppercuts + block loop |
| 1:14-1:25 | idle |
| 1:26-1:28 | in game (first person, a gym) |

Tools (Observed): Roblox Studio with Moon Animator 2; the description says Roblox/Blender. Rig animation lists in the Moon Animator panel: BackStep_R, BackStep_L, BlockLoop, Jab_L, Jab_R, Uppercut_R, Uppercut_L, SideStep, DashForward_L, DashForward_R, Light_1_L, Light_1_R, Light_2_L ... Mirrored L/R versions of every move (Inferred: separate files per side, not mirrored at runtime). Rig is plain R6 (block limbs) with accessories.

## Uppercut, frame by frame at 60 fps (Observed, 1:05.95-1:06.93, side view)
| Phase | Frames (60 fps) | Seconds | What the body does |
|---|---|---|---|
| Guard | until 1:06.017 | - | hands up, slight crouch |
| Wind-up start | 1:06.033-1:06.133, 6 f | 0.10 | body turns, rear arm drops, knees bend |
| Coil / anticipation hold | 1:06.150-1:06.383, ~14 f | 0.23 | deep crouch, torso bent forward low, head down; keeps sinking slightly (not frozen) |
| Strike | 1:06.400-1:06.417, 2 f | 0.03 | snaps from coil to full extension: arm straight up, body vertical, up on the toes |
| Hold at extension | 1:06.417-1:06.650, ~14 f | 0.23 | stays stretched with small drift |
| Recovery | 1:06.667-1:06.93+, 16+ f | 0.27+ | arm comes down, body settles back into a crouched guard |
Total from guard to back near guard: about 1 s. A second uppercut at 1:02.0-1:02.9 (12 fps) shows the same rhythm: dip 1:02.08-1:02.25, extended 1:02.42-1:02.58, recovery 1:02.67-1:02.92.

## Jabs and forward dash (Observed at 12 fps)
- 0:57.0-0:58.67: guard held still (block loop has only subtle motion at this resolution).
- 0:58.75-0:59.92: front-view jab flurry: whole upper body twists and drops into each punch; arms extend toward the camera every ~0.3-0.4 s. Exact extension frames are not readable at 12 fps from the front.
- 1:00.75-1:00.92: a big forward-down dip (the uppercut coil) then 1:01.0-1:01.08 rising with the arm high, 1:01.25-1:01.92 recovery.
- Forward dash 0:26.3-0:28.9: a low running lean (~30 degrees forward), arms tucked, looping with small bounces; then the light attacks are seen from far behind and were not readable.

## Timing lessons (Inferred)
- The power is in the contrast: long coil (~0.33 s total anticipation), a 2-frame snap, then a held pose (~0.23 s) where the hit reads, then a slower recovery (~0.3 s). This matches the owner's jab review ("alive 8-12 frame hold" at 30 fps = 0.27-0.4 s).
- Anticipation and holds keep drifting (never frozen).
- Whole body: legs, torso and head all move with the punch; the uppercut rises onto the toes.
- VFX timing (Inferred, not shown here): the burst belongs on the 2-frame snap/first frame of the hold; T09 shows Hazaze puts an animation event there.

## Not read / uncertain
- No VFX in this video; no voice. Eagle, coach, sidestep, block hits, dodges and idle were seen only at 1 s spacing. Jab extension frames from the front view were not measurable. Preview playback speed assumed real time.

## Frames kept (frames/)
t_00-26_forward_dash_12fps_sheet, t_00-57_jabs_uppercut_12fps_sheet, t_00-59_moon_animator_anim_lists, t_01-02_uppercuts_12fps_sheet, t_01-06_uppercut_60fps_sheet.
