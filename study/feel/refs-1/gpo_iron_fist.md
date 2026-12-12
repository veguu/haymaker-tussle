# GPO Iron Fist: M1 string timing, measured frame by frame

Source: `study/refs/combat_games/video/1OAupliweGM.mp4` (Grand Piece Online, Iron Fist, 1280x720, 60 fps, 5052 frames).
Measured 2026-12-05 with ffmpeg only. Frame numbers are VIDEO frames from the start of the file (frame n is at n/60 s).

## How it was measured

A 2 fps overview of the whole video showed one clean M1 string on a training dummy, from about 20.0 s to 23.5 s
(the on-screen hit counter goes 2, 3, 4, 5). Everything else is abilities (34-40 s, 44-47 s, 52-58 s, 67-81 s), walking,
or the attacker standing near a downed dummy (61-67 s). I found no second M1 string and no clear dash (a check of 47.5-51.5 s
and 58-67 s showed only walking and ability wind-ups), so only one string is measured.

Every frame from 1179 to 1414 (19.65 s to 23.57 s) was cut at native 60 fps, cropped to the two fighters at native pixel size
(260x300 crop, no scaling), labelled and tiled. **Real frame rate:** a per-frame difference measure on the fighters' area has no
zero-every-other-frame pattern while things move, and neighbouring frames on the sheets differ, so the recording is a true 60
distinct frames a second; timings below are good to 1/60 s where the event is visible.

**What hid things:** the camera sits right behind the attacker (white cape), so the attacker's own body hides its arms during
hits 2 to 4; the start of those punches can only be read from the cape whipping round, not from the arm. Contact is read from
the victim side, which is clear: a new red "59" damage number and the red hit-highlight on the dummy (it fades to pink between
hits, then turns full red again). The dummy is a training dummy that never flinches, so "victim reaction" means only the
highlight and the knockback. Knockback distance is an estimate from perspective (see below), not a measurement.

On-screen number: the dummy shows **"STUNNED (x.xx)"**, a counter that counts UP in real time from the first hit (0.03 at 1220,
0.26 at 1234, 1.01 at 1279) and does not reset on hits 2-4; when stun ends it turns into **"WAS STUNNED (1.55)"** (first frame
1313). It resets to 0.01 on the knockback hit (1331) and turns to "WAS STUNNED" again at 1392.

## String 1 (20.0-23.5 s): five M1s, the fifth after a pause

| Punch | Visible start | Contact (new "59" + red flash) | Startup | Contact to next contact | Notes |
|---|---|---|---|---|---|
| 1 | 1211-1212 (20.18 s), body turns, cape swings off | **1219** (20.317 s), faint "59" and pink flash; full red 1220 | 7-8 f (0.12-0.13 s), within 1 f | 19 f (0.317 s), sure | Attacker walked up 1185-1210 and swung straight out of the walk |
| 2 | about 1235 (cape whips), unsure | **1238** (20.633 s), within 1 f | can't tell (arm hidden; cape gives 3 f, too short to trust) | 20 f (0.333 s), within 1 f | |
| 3 | about 1253 (cape whips), unsure | **1258** (20.967 s), within 1 f | can't tell (about 5 f from cape) | 19 f (0.317 s), within 1 f | |
| 4 | about 1269 (cape whips), unsure | **1277** (21.283 s), within 1 f; full red flash 1278 | can't tell (about 8 f from cape) | 54 f (0.90 s) to hit 5, sure | Then the attacker turns back to idle (1300-1305) and stands still |
| 5 (knockback) | **1323** (22.05 s), arm starts after 14 still frames, sure | **1331** (22.183 s), sure | **8 f (0.133 s)**, within 1 f | – | Launches the dummy |

- **Rhythm of hits 1-4: one contact every 19-20 frames (0.32-0.33 s), sure.** That is about 3 hits a second.
- **Standing still between punches 1-4: none.** The attacker is in motion every frame from 1185 to 1307 (the difference measure
  never drops near zero), so each punch flows straight out of the last one.
- **Pause before hit 5:** the attacker is fully still for 14 frames (1308-1321, sure) and starts hit 5 at 1323. Whether this pause
  is built into the game (a forced gap before the finisher) or the player simply clicked later, the video cannot tell.
- **Hit freeze: none visible**, within 1 frame. At hits 1, 2, 4 and 5 the attacker keeps moving on the frames right after contact
  (the cape and arm change every frame); sparks and numbers move on every frame too. A 1-frame hold could hide in motion blur.
- **Stun of the ordinary hits:** stun ended at 1312, 35 frames (0.58 s, within 1 f) after hit 4. The label read 1.55 s in all,
  counted from hit 1 (1219 + 93 f = 1312, which matches). So each ordinary hit seems to keep the victim stunned about 0.58 s
  after it (unsure: one sample).
- **Stun of the knockback hit:** 1331 to 1392 = 61 frames (about 1.0 s), within 1 f. The exact final number is too small to read.

## Knockback (hit 5)

- **First frame the dummy moves away: 1338**, 7 frames (0.117 s) after contact (within 1 f). From 1331 to 1337 the dummy stays
  in place while the attacker keeps moving, so this is a delay before the launch on the victim side, not a freeze of both.
- **Path:** it tips backward and rises; it is clearly off the ground from about 1343 (its shadow separates). Highest about
  1355-1358, roughly half a body height (about 2-3 studs) above its shadow (unsure, from the gap between feet and shadow).
- **Pose:** not upright. It leans back in the air (feet forward), lands lying down at about **1369-1371** (within 2 f), slides
  a little and **stops about 1373-1375** (unsure: the camera tilts up at the same time).
- **Stays down:** lies still until 1399; "WAS STUNNED" appears 1392; **starts getting up 1400**, standing by about 1405-1406
  (within 1-2 f). Time on the ground: about 30 frames (0.5 s); from contact to standing: about 74 frames (1.23 s).
- **Distance: about 30-35 studs (6-7 body heights), UNSURE.** Measured by apparent size: the dummy is about 128 px wide (arms
  included, about 4 studs) at contact and about 40 px wide standing up afterwards, so it ended about 3.2 times as far from the
  camera. With Roblox's default 70-degree field of view that puts it about 16 studs from the camera at contact and about 51
  after. If GPO uses another field of view this scales with it. The attacker did not move, and the camera only tilted.
- **Speed over time (unsure, from apparent width, which the tumbling also changes):** about 0.5 studs in the first 6 frames
  after contact (still the launch delay), about 2 studs by 1343, about 7 by 1349, then most of the rest by about 1361-1367, and
  little after landing. So it starts slow (the 7-frame delay), is fastest in the air (about 1338-1360), and stops in a short
  slide after landing. I could not get a reliable per-6-frame curve because the body width changes as it tumbles.
- **Attacker after the last hit:** back in a still idle pose by about 1358 (27 f, 0.45 s after contact, unsure), and next moves
  at 1409 (walking toward the dummy). When control actually returned can't be told: the player did not press anything sooner.

## Movement through the string

- The attacker closes in by walking (1185-1210) and the dummy grows a little on screen during hits 1-2, so the attacker
  creeps forward slightly with the first punches; the amount per punch can't be measured from behind (unsure, under about
  half a body width).
- **The dummy is not pushed back by the ordinary hits 1-4:** its place on screen does not change from 1219 to 1330 (sure for
  "no visible push", within a few pixels). Only hit 5 moves it.

## Dash

None found in this video, so nothing measured.

## Sheets (in `sheets/`)

| File | Starts at | Frames | What it shows |
|---|---|---|---|
| `gpo_m1_hit1_20.08.jpg` | 20.083 s | 1205-1234, every frame, native crop | Walk-in, hit 1 start (1211-1212) and contact (1219), stun label counting up |
| `gpo_m1_hits2-3_20.58.jpg` | 20.583 s | 1235-1264, every frame | Hit 2 (1238) and hit 3 (1258): highlight fades to pink then goes red |
| `gpo_m1_hit5_launch_22.08.jpg` | 22.083 s | 1325-1354, every frame | Hit 5 contact 1331 (label resets to 0.01), launch from 1338 |
| `gpo_knockback_every6_22.18.jpg` | 22.183 s | 1331 to 1445, every 6th frame, wider crop | Whole knockback flight, landing, lying, getting up (1403-1409) |

Each tile has its video frame number in yellow.
