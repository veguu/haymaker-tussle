# The wall push-off: final plan for the restart (2026-12-11)

The piece is the look of the wall push-off. A push dash that is still fast meets a wall. If the keys point away from the wall, the body kicks off it along the keys. Today `MovementController` makes that decision at `src/client/Controllers/MovementController.luau` lines 1993-2036. It then calls `FxController:WallPushOff(at, normal, way)`, which starts at `src/client/Controllers/FxController.luau` line 514. The owner's call on the last attempt was "Restart all six". So this is a rebuild from the plan and the one reference. It does not patch the failed code and does not apply notes one at a time.

This plan replaces the design in `pushdash_results/design_wall-push-off.json`. It answers every problem and required change in `pushdash_results/critique_wall-push-off.json`, whose verdict was revise. Each claim about code, files, textures and frames below was checked again in this pass against the real files, the original `.rbxm` (read with the project's Python reader `study/masterclass/tools/rbx.py`) and the reference frames. Where something is my reading rather than what the frames show, it says so.

These working files are in `C:/Users/spicy/AppData/Local/Temp/claude/s/394158105444/scratchpad/agents/restart6/wall-push-off/`:
- `frames/f_001.png` to `f_017.png`: the reference frames at the video's own 23.976 fps, with the time burnt in.
- `kick_strip_tile.png`: all 17 frames side by side.
- `picture_board.png` and `picture_board2.png`: the texture search boards.
- `dump_main.py`: the full emitter dump.
- `measure_ring.py` and `measure_curl.py`: the brightness and extent measurements.

Vault notes used:
- `63 VFX Creation/VFX Reference Library.md` (the ANIME EXAGGERATED FEEL and MOVEMENT AFTERMATH rows)
- `56 Field Notes/Repeat Mistakes Checklist.md`
- `56 Field Notes/Adapting a Pro Effect - Edit the Original, Do Not Rebuild It.md`
- `56 Field Notes/Movement VFX - After-Image Copies, Dust Rings and Probe Timing.md`
- `56 Field Notes/Session Review - Frost slide mist and trail gap (2026-12-06).md`
- `63 VFX Creation/M1 Hit Effects - Study of the Owner's References and Four Opened Pro Files.md` (line 369: "A particle is drawn twice its Size across")
- the VFX Studio catalogue in `63 VFX Creation/VFX Studio Texture Sheets/`

Rules I went against, one line each:
- Real-speed films at 30 fps or more cannot be made on this PC. Studio runs at 18-27 fps and the recorder saves about 9. So size and shape are measured on frozen-time stills, the takes are filmed at whatever rate Studio gives (stated with each film), and the owner's own play test is the real-speed judge.
- The ring gets a faint matte shade that the reference does not show, so it can be seen on the game's pale stone walls (section 4). That is a game necessity, like lifting the ring off the floor, and it is a question for the owner in section 10.

---

## 1. Why the last one failed as a whole, and what this plan does differently

The line in `design/push-dash-plan.md` under "Restart of all six (the owner's call, 2026-12-11)" reads:

> Wall push-off: parts borrowed from the dash and a crater, aimed along the leave direction, so the wall cut the ring into torn arcs, and nothing came from the reference or grew with the push.

That is what the old code did. `FxController:WallPushOff` fired three borrowed things inside its `moveFxOn()` block.

The first was `AirFx.boom(off, way, 1, 1)`, the dash's own sonic-boom band. AirFx builds that band square to the direction it is given, and it was given `way`, the direction the body leaves in. The push-off rule (`Dash.WallPushMinDot` 0.25) only asks that direction to point a quarter or more away from the wall, so it usually runs mostly along the wall. The band therefore stood nearly across the wall face, half of it inside the wall, and the wall cut it into torn white arcs (film `work/push-dash-films/1-push-dash-and-wall-push-off.mp4` at 3.33-3.53 s).

The second was `Crater.throw(off, 4, 22, 0.6)`: four lumps of concrete rubble from the Bruiser's crater, tiny and the colour of the floor.

The third was `AirFx.puff(off, normal, 0.8, 0.8)`: one torn grey puff, smaller than a body width.

Every size and visibility was a fixed number, so a weak push-off and a strong one looked the same. Nothing came from a push-off reference. The band came from a JJS dash video and the rubble from a crater.

Two misreadings fed it, and they are corrected here.
- The library row for the Igris reference says "a pillar push-off with a dark ring". That wording was mine, not the owner's. The ring is pale wind. The dark marks are cracks left by Jinwoo's arrival 0.7 s earlier: they are on the pillar at 3:37.10, before the kick (`cracks_before_after.png`).
- The earlier plan named ox-UqSuAV4w 3:44-3:46 for this piece. Its "grey dust puff at the foot" is mostly a smear frame of Yuta's own body.

The first restart design was never built. It still had faults, and the critique named them. The biggest was that it copied the method of the hard landing's rebuild (`src/client/Fx/LandingFx.luau`), and that rebuild has also failed review. Its line in the plan reads: "a few random throws of one layer of a pro effect and a ring typed into an empty emitter cannot make the reference's single ring of cloud born at the ring's edge; it broke into clumps, cut the floor in straight lines and its ring popped off."

The design also said to "drop the moveFxOn() gate, as HardLanding has none". That is wrong. `FxController:HardLanding` is gated by `moveFxOn()` at line 550 of the committed file, with the comment "the review failed this rebuild too (2026-12-07)".

This plan does twelve things differently. Each answers a named fault.

1. **One reference, measured frame by frame.** It uses IQxr7-rXtUk 3:37.884-3:38.301 and nothing else. Sizes are in body heights from the frames, times are frame counts, and brightness is measured in grey levels. Section 2 keeps what the frames show apart from my reading.

2. **The pro original as the artist built it.**
   - The ring is all six emitters on the WindAndSmokeOS original's attachment "Main" (`src/client/Fx/Pack/DustBlast.rbxm`, path `/Pack/Smoke/Wind/Wind/Main/`). It is not only the three named "wind".
   - Each is a clone of the artist's emitter. Nothing is typed into an empty emitter. The design dropped three of the six layers, and the critique said so.
   - The edits are made one at a time from a single harness, each beside the untouched original, as `Adapting a Pro Effect` asks.

3. **The artist's own colour and light, which match the reference.**
   - The original is grey, not white: Color runs from (95,95,95) to (56,56,56), with LightEmission 1 and LightInfluence 0.
   - That neutral grey added as light is white light, so the ring keeps it and takes no tint. The design's white tint would have multiplied the light by 2.68, and its Brightness 2 by two again: about 5.4 times the artist's.
   - At its brightest, one stroke of the original adds about 15-19 % of full white. I measured the reference ring's rim adding 37-50 grey levels out of 255 over its wall, which is 15-20 %. The start value is the artist's light, and any change is a third-to-half step by eye.

4. **The size is set where pushes really happen, and it is not built small.**
   - The ring is measured at its true size on the wall. A typical push-off (arriving at about 100 studs/s) shows the reference's 1.5 body heights.
   - The size grows through the existing `Core/MoveFxScale` (which has a spec), over a speed window taken from the drag curve.
   - The arithmetic for how big it looks from the game camera includes the wall's depth.

5. **It sits on the wall, at the body's middle height, and nothing cuts it.**
   - It lies in the wall's plane, at the point of the wall nearest the body.
   - It is lifted (at most 2 studs) only when the floor would cut it, and shifted or shrunk when a side wall or ceiling would.
   - That fitting is a pure function in Core with its own spec.

6. **The drawing was searched and compared.** Two picture boards put the reference beside every candidate ring in the library and the VFX Studio catalogue, with the edge-on view squashed to match. The choice and the reasons are in section 4.

7. **The remnant comes from the ring itself.** The thin pale "C" left at 3:38.09-3:38.22 is a fragment of the wind. It is made from the same original's thin crescent stroke (Wind44), not from the StoneSmoke cloud that the Quake, the Charge and the landing already share.

8. **The life matches the reference.** The reference ring is drawn for three frames and gone in about 0.15 s. The ring lives 0.14-0.18 s and is visible for 0.13-0.17 s. The design's 0.22-0.28 s was about double.

9. **The pale-wall problem is decided now, not left for later.** Added light vanishes on pale stone. A faint matte shade made from the original's own soft band is part of the design from the start, and is judged as a step of its own.

10. **It has switches of its own.** `MoveFxConfig.WallPushRingOn`, `WallPushShadeOn` and `WallPushRemnantOn` let this look come back on by itself and go off again with one number. `Dash.MoveFxOn` keeps gating the other five looks.

11. **Size and shape are measured in frozen time, and real speed is the owner's test.** Size and shape are measured on stills frozen at set ages. Real speed is the owner's own play test, plus takes filmed at whatever rate Studio manages, with that rate stated.

12. **The loose ends are handled.**
   - The kick-off body clip is planned and scheduled with the piece.
   - TurnBurst is held off for 0.35 s after a push-off.
   - The camera-too-close case skips the ring.
   - What other players see is a question with a suggested answer.

How this avoids each fault of the failed hard landing, since both are flat rings from a pro original:

- **Random clumps:** nothing is thrown in random counts or random speeds. Each of the six cloned emitters releases its own `EmitCount` (Wind5 2, the rest 1, seven particles) from one point, as the artist's player does.
- **Straight seams:**
  - The ring lies flat in the wall's plane, 0.4 studs off it. It is never a camera-facing sprite crossing a surface.
  - It is lifted or fitted so nothing cuts it.
  - The one camera-facing part, the remnant, sits at mid-body height. Its middle is about 3.5 studs above the floor, far more than half its 1.8-stud Size times cos 15°. It is 0.6 studs off the wall with a ZOffset of 1, so it never cuts into the wall at a grazing view.
- **A ring that popped off:** the landing's typed ring went from transparency 0.05 to 1 in 0.4 s at Brightness 2. This ring keeps the artist's eleven-key fade (0.45 rising to 1.1, crossing 1 at 93 % of life) and the artist's colour fade (95 down to 56). So it thins and dims together.
- **An empty emitter:** every emitter in this piece is a clone of the original's.
- **Unconnected layers:** the shade is the ring's own band drawn matte, under the same strokes. The remnant is the ring's own stroke, at the ring's place, rising as the ring fades.
- **Code faults:**
  - Three rigs rotate. A rig's particles are dead long before it comes round again (section 6).
  - The faint layers drop on low quality.
  - Every texture is preloaded and drawn once.
  - Every emission field is set on purpose, or kept from the artist on purpose.

---

## 2. The one reference: IQxr7-rXtUk (Jinwoo vs Igris), 3:37.884-3:38.301

The owner sent it with the push-dash references on 2026-12-07 (Reference Library row "ANIME EXAGGERATED FEEL"). The row calls Igris 3:29-3:43 "THE BEST DASH" and mentions the pillar push-off.

I read the low-resolution copy the owner's YouTube helper had already saved (`%TEMP%/claude-yt/IQxr7-rXtUk/video_lowres.mp4`: 854x480, 23.976 fps). No new download was made. The camera holds still through the beat. A frame `f_k` is at 3:37.926 + (k - 8) / 23.976 s.

**How it was measured.**
- **Scale.** In f_009 Jinwoo flies stretched head first and spans about 340 px from head to the pushing foot. His head is 40-47 px, about 7.5 heads to the body. So one body height (5 studs in the game) is about 340 px, or 68 px per stud.
- **Light.** I read it from the grey levels of the frames: the dark strip of the pillar face sits at about 22, the wall at about 35 and the pillar body at about 34.
- **Where the kick happens.** It falls between f_007 (3:37.884), the last frame with him on the pillar, and f_008 (3:37.926), the first frame without him. I take it as 3:37.905, so f_008 shows the ring at an age of about 0.02 s.

| Frame | Time | Age | What the frames show |
|---|---|---|---|
| f_001-f_005 | 3:37.634-3:37.801 | before | Crouched on the dark rough strip of the pillar face, head down, compact. The cracks are already there from his arrival (3:37.142-3:37.475). |
| f_006-f_007 | 3:37.843-3:37.884 | before | Body horizontal, feet on the strip, knees bent: the load. |
| f_008 | 3:37.926 | ~0.02 s | He is gone, about a body length off to the left. A soft pale see-through band stands just right of the strip (x 661-698), lit from y 19 to about 330: about 311 px, 0.9 body heights. It is the right rim of a tall narrow oval. The band is 25-35 px wide and brightest in its upper half (peak about 50-60 levels over the strip). |
| f_009 | 3:37.968 | ~0.06 s | A big twisted smoky swirl over the strip: lit from y 0 (it runs off the top) to y 479 (into the rubble), x 555-702. It has strands, a bright diagonal streak, and haze at the bottom. |
| f_010 | 3:38.009 | ~0.10 s | A clear tall oval ring with a dark hollow showing the strip. The hollow's top is at y 55-60, the smoke runs off the top on the right, and the bottom reaches the rubble at about y 470. x 550-703. The rim is brightest on the left and bottom. Width to height is about 0.23. |
| f_011 | 3:38.051 | ~0.15 s | The ring is gone. A soft vertical pale wisp sits at the strip's centre (y 150-230, peak +61), with faint bits at the top and bottom left. |
| f_012-f_014 | 3:38.093-3:38.176 | ~0.19-0.27 s | A thin pale ")" stroke with a hooked bright head at the top (y about 130-160) and a tail to about y 295. It is about 160-165 px tall, 0.47 body heights, with peaks of +61, +54 and +56. |
| f_015 | 3:38.218 | ~0.31 s | The same stroke, faint (+25). |
| f_016 | 3:38.259 | ~0.35 s | Gone. |
| f_017 | 3:38.301 | | Cut to a close-up. |

**Sizes in body heights.**
- In f_010 the ring reaches from at least y 0 to y 470, so it is at least 470 px (1.38 body heights) tall. Its top is off the frame, so by my estimate it is about 1.45-1.5 body heights, or 7.25-7.5 studs. It is centred on the strip, where his feet pushed, at or a little below his foot height when crouched.
- In f_008 the visible rim is 0.9 body heights. That is about 60 % of the full ring. Whether the ring is smaller then, or only partly drawn, the frames cannot tell; "60 % of full size in its first frame" is my reading.
- The band of the ring is 25-35 px thick on a ring of about 480-500 px: 5-7 % of the diameter, up to about a tenth where the smoke twists.
- The remnant stroke is 0.47 body heights (about 2.35 studs) tall. Its centre sits about 40 px (0.6 studs) above the ring's centre.

**Light.** The ring's rim measures about 72 grey levels at its brightest (98th percentile), against 22 on the strip and 35 on the wall: it adds 37-50 levels out of 255. The remnant stroke peaks at about 68-80, about as bright as the rim. Both are soft pale blue-grey in a blue night scene. They are not white and they are not solid.

**What the effect takes from each beat:**
- **f_006-f_007 (the load):** nothing for the effect. The pose is the body clip's job (section 5). In our game the body never stands on the wall: it turns 1.5-5.5 studs before reaching it.
- **f_008 (the first frame):** the ring is there at once, already more than half open, soft and see-through, lying on the wall face where the feet pushed.
- **f_009 (the swirl):** the ring opens to full size in about 0.04 s more, as twisted strands rather than one clean line.
- **f_010 (the ring):** it is a ring with a hollow centre, the wall showing through. It is never a disc. Its rim is brighter on part of its round.
- **f_011 (gone):** the ring is gone by about 0.15 s. It fades as it opens; it does not pop.
- **f_012-f_015 (the remnant):** one thin pale C-stroke hangs where the ring was, just above its centre. It stays about as bright as the rim for about 0.12 s, then fades out by about 0.35 s.

**What is changed for play, and why:**
- **True size, not screen size.** The ring is built at the reference's true size (1.5 body heights at a typical push-off). It is not shrunk to look like the reference on screen. From the game camera it looks smaller because it is 3.5-5.5 studs beyond the body (section 3). That is perspective, not a cut.
- **Lifted off the floor.** In the reference the ring's bottom runs into the floor rubble. In the game a flat ring crossing the floor shows a straight cut line, the fault the checklist names for floors. So the ring is lifted, at most 2 studs, only when the floor would cut it. This is a game necessity.
- **Neutral white.** The reference's blue-grey comes from its night grade. Every shockwave in the game is white, so the ring stays the artist's neutral grey light.
- **Stroke rotation.** The bright side of the rim is wherever the strokes overlap. The artist set each stroke's rotation at random on purpose (-360 to 360, slow spin -15 to 15), so the bright side moves between push-offs. That is kept and stated.
- **The remnant faces the camera.** In the reference it is 0.4-0.56 times as wide as it is tall although the wall is seen almost edge-on, so it cannot be lying flat on the wall (flat, it would be squashed to about 0.23). My reading is that it stands facing the viewer.
- **Its own life, not doubled.** The ring keeps the reference's life (about 0.15 s visible).
- **What is not used.**
  - The arrival (3:37.142-3:37.475: a big jagged spray back along the incoming line, a thin ring round the crouched body, and the cracks) is the slam beat, not the kick.
  - The dark cracks are the arrival's, and wall damage belongs to the wall stick piece.
  - The Yuta dome kick in ox-UqSuAV4w was read and set aside. It is a speck in a wide shot, and its "puff" is a smear of his body, so it gives no size or timing to copy.

---

## 3. The effect, beat by beat

Time 0 is the frame in which `MovementController` decides the push-off. A typical push-off arrives at 100 studs/s. Everything scales with the arrival speed, as described after the beats.

**t = 0, the kick.**
- **Where it is born.** Seven particles are born in one point on the wall, 0.4 studs off the face (`WallPushRingGap`). The point is the spot on the wall nearest the body's middle (the root), at the root's height, which is the body's middle height, about 3 studs above the floor.
- **Lift.** If the ring would reach the floor, the centre rises until its bottom clears the floor by 0.3 studs, by at most 2 studs. At a typical push-off the ring's outer edge reaches about 3.75 studs from the centre (plus the stroke spread), so it rises by about 1-1.8 studs.
- **First drawn frame (0-0.017 s at 60 fps).** The ring is already 60-72 % of its full size: about 4.5-5.4 studs across, 0.9-1.1 body heights. That matches the reference's first frame. The 60 % comes from the first size key being 0.6 of full size; the 72 % is the artist's curve at a tenth of its life.

**0.017-0.05 s, the opening.**
- **Growth.** The artist's size curve takes it to 86 % by 0.032 s and 93 % by 0.048 s: about 7 studs across at a typical push-off. This is the reference's f_009 beat.
- **What it looks like.** Seven drawings at seven sizes and seven angles overlap: the four thin brush strokes (Wind24, Wind44, Wind5 twice), the soft broad band, a faint dotted ring and a faint drawn crescent. With the stroke spread halved from the artist's (step 5 of the harness), the strokes sit within about ±20 % of the ring's radius. They read as one twisted band about a tenth of the diameter thick, brighter where strokes overlap.
- **Light.** It is the artist's light: each stroke adds at most about 15-19 % of white at birth, slightly more where two cross. It is grey-white and see-through. The hollow centre stays the wall's own colour.

**0.05-0.10 s, full and fading.**
- **Size.** The ring holds at 96-100 % of its size, about 7.5 studs across (1.5 body heights).
- **Fade.** The strokes' transparency rises along the artist's curve: 0.48 at 0.2 of life, 0.56 at 0.4 and 0.68 at 0.6. At the same time the artist's colour falls from 95 towards 56 grey, so it dims as well as thins. This is the reference's f_010 beat: a clear ring with a hollow centre.

**0.10-0.17 s, gone.**
- At 0.8 of life (about 0.13 s) the strokes are at transparency 0.85. They pass full transparency at 93 % of life, which is 0.13-0.17 s for a life of 0.14-0.18 s.
- By 0.15 s the ring is nearly gone, as in f_011.

**About 0.12-0.35 s, the remnant (built from the start, shown only once the owner approves it; `WallPushRemnantOn` stays 0 until then).**
- **Place and size.** One thin pale crescent stroke appears 0.5 studs above the ring's centre and 0.6 studs off the wall. It faces the camera, about 2.35 studs (0.47 body heights) tall at a typical push-off.
- **Timing.** It is born with the ring but kept fully transparent until 0.12 s. It reaches its full strength (about the ring rim's light) by 0.15 s as the ring dies, holds there with a slight thinning to 0.27 s, falls to about a fifth of that by 0.31 s, and is gone at 0.35 s. That is the reference's f_011-f_016.
- **Which way it opens.** It opens toward the side of the screen the body left to, as the reference's ")" opens toward where Jinwoo flew.
- **Its twin.** A matte grey twin a little larger sits behind it, so it shows on pale stone.

**The colour throughout.** It is the artist's neutral grey (95 falling to 56) added as light. With LightEmission 1 and LightInfluence 0 that is white light, which keeps the rule that shockwaves are always white. It is the same for every kit: no code path gives it a colour.

The shade under the ring is a matte cool grey (112,116,124). It is 30 % opaque at birth, following the soft band's own fade, so it is gone with the ring. It darkens pale stone by about 25 grey levels under the white strands (stone_grey 194 becomes about 169). On the slate test wall it lifts the colour by only a few levels, which reads as the soft smoky body the reference ring has.

**How it grows from the lightest to the strongest push-off.** The arrival speed is passed in from `MovementController`, where it is `goingSpeed`. It runs through `MoveFxScale.ofSpeedBetween(MoveFxConfig, low, high, arrival)`, a new form of the existing `ofSpeed` that uses this piece's own speed window, with the existing size range (0.6 to 1.25) and visibility range (0.45 to 1).
- The low end is `Movement.RunSpeed` (50) times `Dash.PushFastShare` (1.5): 75 studs/s, the slowest a push-off can happen.
- The high end is a new `MoveFxConfig.WallPushFullSpeed` of 115.

With the drag curve (`Moves.pushDrag`: 40 plus 2.5 per stud/s above the run), a running push from 50 to 130, keys held along the travel, arrives at a wall like this:

| Wall this far after the push | Arrival | Share | Size multiplier | Ring across | Body heights | Visibility |
|---|---|---|---|---|---|---|
| 6 studs | 119 | 1.0 | 1.25 | 9.4 studs | 1.9 | 1.0 |
| 12 studs | 109 | 0.85 | 1.15 | 8.6 | 1.7 | 0.92 |
| 17 studs | 100 | 0.63 | 1.01 | 7.6 | 1.5 | 0.79 |
| 22 studs | 92 | 0.43 | 0.88 | 6.6 | 1.3 | 0.68 |
| 28 studs | 83 | 0.20 | 0.73 | 5.5 | 1.1 | 0.56 |
| about 34 studs | 75 | 0 | 0.60 | 4.5 | 0.9 | 0.45 |

- **Standing push.** A push from a standstill (`StandingPush` 100) can push off walls within about 16.5 studs, arriving at 100 to 75. So it reaches the reference size at best and is smaller otherwise. That is right: it is the weaker push.
- **Where the reference size falls.** The multiplier is 1 at an arrival of about 100 studs/s. That is a wall about 17 studs into a running push, the middle of the window a push-off can happen in. The spec pins this calibration (section 6).
- **Visibility at that point.** It is 0.79 there, so a typical ring shows at about four fifths of the artist's opacity. The brightness step in the harness is judged at that arrival.
- **Uncertainty.** These arrivals come from the drag curve with the keys held along the travel. Steering or braking makes them lower. The real arrivals after the velocity-ray fix of 2026-12-07 have never been logged, so the Studio visit logs them (section 7). The 2026-12-07 log of 60-90 came before that fix.
- **The remnant** scales the same way: 1.4-2.9 studs tall, at the same visibility.

**What the default game camera sees.**
- **The camera.** It is Roblox's follow camera (`StarterPlayer.DevComputerCameraMovementMode` "Follow" in `default.project.json`), 12.5 studs from the head. `animations/hand/shots.py` "game" puts it 12.07 studs behind and 7.74 up, looking at head height: about 15° down, with a 70° field of view. The dash narrows that by 6° and speed widens it a few degrees.
- **Depth.** At the kick the ring is 3.5-5.5 studs beyond the root (the ray's reach, `WallPushReach` 3.5, plus one frame's travel). So it is about 15.6-17.6 studs from the camera, against 12.07 for the body. A 7.5-stud ring therefore looks 1.03-1.16 body heights tall on screen, and the light 4.5-stud ring looks about 0.6-0.7. The heavy 9.4-stud ring looks about 1.3-1.45. Measured at the wall, every one of them is its true size. The acceptance check measures at the wall for that reason.

There are three cases.

1. **The common one: a glancing push-off.** The code comment at line 1995 notes that players turn the keys away before reaching the wall. So the body meets the wall at 45-75° from its face's normal and leaves along the keys.
   - The camera, behind the body, sees the wall at that same slant, so the ring is an upright oval. Its width is cos 45-75° of its height, 0.71 down to 0.26. At the glancing end that is the reference's own view (0.23).
   - The ring sits on the wall right beside the point where the body turns, because it is placed at the wall point nearest the body, not where the ray struck.
   - The body leaves sideways at about 110 studs/s, so by 0.05 s it is about 5.5 studs aside and the ring is fully in view.
   - The follow camera swings to the new heading within about 0.2 s (film 1). The ring is gone by then. The remnant, which comes after, is seen at the side of the frame.
2. **A head-on approach with a sideways leave.** The ring is a full circle on the wall straight ahead, framing the body at the kick. Its rim shows round the body's outline only at a typical or heavy push-off. The body flies out of it sideways.
3. **A straight reversal (the back key held).** The body flies back toward the camera, the camera backs away with it, and the wall recedes. By 0.05 s the wall is about 22 studs away and the ring looks smaller than the body, which hides most of it. Only the rim round the body shows, for one or two frames. This case is accepted: the body's own reversal is the read there. It is a question in section 10.

**What other players see.** Nothing today. The push-off is decided on the pusher's own client and there is no remote. `FxController:WallPushOff` runs only there. Other players see the body turn, and once the kick-off clip exists they see the clip too, because a client's animations on its own character replicate. This build keeps it that way. Section 10 asks the owner whether others should see the ring, with a suggested route that follows the wall stick's precedent (a server-checked event).

---

## 4. Every layer

### How the drawings were searched

The drawing the ring needs, in words: a soft, see-through, twisted band of wind or smoke about a tenth of the ring's diameter thick, with thin brushed strands inside it, brighter on part of its round, with a hollow centre, born more than half open. Seen almost edge-on, it is a tall narrow oval.

The drawing the remnant needs: one thin pale curved stroke shaped like ")", tapering at the tail and with a small bright hook at the head, about twice as tall as it is wide.

I made two boards (`picture_board.png` and `picture_board2.png`). Each puts the reference frames (f_007-f_015, cropped round the strip and contrast-stretched in the second board) beside the candidates.
- **The original's own six layers:** gold atlas numbers 220, 645, 644, 221 and 222, and 173 for the Drawn Crescent.
- **The library's local flipbooks, face-on on a dark ground like the reference:** SmokePuffRing, RingBurstTwotone, RingBurstInk, RingGlowWhite, SmokeSwirlPale, SmokeRingChromatic and CloudArcRim.
- **The same flipbooks squashed to 0.23 wide,** to match the reference's edge-on view.
- **VFX Studio catalogue rings, by number:** 628 CircularSmoke (VfxLibrary.VsSmokeRings), 1057 RingShockwave4x4 (VsRingShock), 734 normal_smoke_shockwave, 315 fog_ring_thing, 328 circle_wind, 1312 smoke_ring_2, 3056 windring, 3491 CoolFogRing, 3431 fog ring, 668, 6 and 773 Wind3 (2) (VsCrescents).
- **Thin-stroke candidates for the remnant:** CrescentOutlineFaint frames 2-10, WispTornGrey, HairCurlsFaint, 773 and 3056.
- **Pale ground.** The best ones were also put on a pale stone ground (194,190,180).

The search covered the catalogue's ring, wind and fog names in `list.txt` across all its sheets, plus a look at sheets 7 and 11 in full. It was not a frame-by-frame look at all 46 sheets. That is stated as a limit, and the plan has a fallback.

What the boards show, as my judgement:
- **Toon drawings, which clash with the soft reference:**
  - SmokePuffRing is round cartoon puffs, which the owner has turned down.
  - RingBurstTwotone and RingBurstInk are lumpy, outlined rings.
  - 1057 is a crisp crescent ring.
  - CloudArcRim is a hard toon arc.
- **Too clean:** RingGlowWhite would also read like the dash's own kick-off band.
- **Not rings:** SmokeSwirlPale is a blob, SmokeRingChromatic has a red-cyan fringe, and 734, 328 and 6 are too sparse to read at 7 studs.
- **Soft but uniform:** 3491 and 3431 are soft fog donuts without the strands.
- **The one real contender:** 628 CircularSmoke, a ring of several twisting white strands.
- **The original's own stack,** read layer by layer, carries both halves of the reference's drawing:
  - "Transparenct Blast 5" (220) is a soft, broad, uneven smoky band: the body.
  - Wind24, Wind44 and Wind5 (644, 221, 222) are thin brushed arcs and crescents: the strands.
  - Drawn Crescent (173) is a drawn crescent for a brighter part of the rim.

So the ring is the original's stack, unchanged in drawing. 628 CircularSmoke is kept as the single drawing swap to test if the frozen stills show the band too smooth. If it were used, it would replace only the soft band layer's Texture and add its 4x4 flipbook layout, with the emitter's behaviour kept.

For the remnant, Wind44 (221) is a thin tapered crescent stroke very like the reference's ")". It is literally a piece of the ring's own wind, so it is the pick. CrescentOutlineFaint (VfxLibrary `CrescentOutlineFaint`, 127810472135500, 5x5, 17 frames; frames 7-10 are a hooked ")") is the fallback.

One overlap must be said plainly. `PackFx.EFFECTS.DustBlast` plays the whole original for the Bruiser's Quake (`PackFx.luau` line 191: `{ file = "DustBlast", scale = 1, ramp = DUST, glow = 0 }`), so these six layers already appear there. In the Quake they are dust-coloured, do not glow, lie flat on the floor at about 50 studs across, and sit under thick dust. The owner's rule (memory "search-all-vfx-studio-textures") is to replace burst or smoke that pieces share. These are wind strokes, in a different colour, light and size, so I would keep them. It is a question for the owner in section 10, with 628 and CrescentOutlineFaint ready if he says no.

### Layer 1: the ring (the original's six Main emitters)

**Source.** A new entry in `src/client/Fx/Pack/PackFx.luau`'s `EFFECTS`:

```lua
WallRing = { file = "DustBlast", scale = 1, keep = { "wind", "blast 5", "drawn crescent" } }
```

`make()` keeps only emitters whose lowercased name holds one of those words. In `DustBlast.rbxm` that is exactly the six emitters under `/Pack/Smoke/Wind/Wind/Main/`. I checked the dump for clashes:
- No other emitter name holds "wind". The critique's own dump agrees.
- The Wind attachment's emitters are "Transparenct Blast 1", "2" and "3", so they do not match "blast 5".
- "Drawn Crescent" exists only under Main.

The entry has no tint, glow, ramp, count or opacity: these are the artist's emitters as they are. A new `PackFx.layers(name)` returns clones of all six, because `PackFx.layer` returns only the first emitter it finds.

Every value below was read from the file with `dump_main.py`.

| Emitter | Texture | EmitCount | Brightness | Transparency at birth to end | Flipbook |
|---|---|---|---|---|---|
| Wind5 | 102374151967894 | 2 | 0.70 | 0.45 to 1.1 | none |
| Wind44 | 79454007816524 | 1 | 0.94 | 0.45 to 1.1 | none |
| Wind24 | 137596045221383 | 1 | 0.94 | 0.45 to 1.1 | none |
| Transparenct Blast 5 (a) | 15824417274 | 1 | 0.94 | 0.55 to 1.1 | none |
| Transparenct Blast 5 (b) | 70685370455207 | 1 | 0.10 | 0.55 to 1.1 | none |
| Drawn Crescent | 14973797453 | 1 | 0.50 | 0.85 to 1.5 | Grid2x2, mode 1 (one shot over life) |

All six share the rest.
- **Colour:** (0.373,0.373,0.373), that is (95,95,95), at birth, falling to (0.22,0.22,0.22), that is (56,56,56), at death.
- **Light:** LightEmission 1, LightInfluence 0.
- **Lifetime:** 1.0-1.5 s.
- **Size keys** (value, envelope): (0, 0, 0), (0.1, 18.106, 10), (0.2, 21.545, 10), (0.3, 23.178, 10), (0.4, 24.051, 10), (0.5, 24.532, 10), (0.6, 24.792, 10), (0.7, 24.922, 10), (0.8, 24.979, 10), (0.9, 24.998, 10), (1, 25, 10).
- **The strokes' transparency keys:** 0.45, 0.458, 0.482, 0.517, 0.563, 0.618, 0.684, 0.76, 0.848, 0.954 and 1.1 at tenths of life.
- **The rest:** Orientation VelocityPerpendicular, EmissionDirection Top, Speed 0.001, SpreadAngle 1.5, Rotation -360..360, RotSpeed -15..15, ZOffset 0, Squash 0, Drag 0, Acceleration 0, VelocityInheritance 0, Shape Box, LockedToPart false, Rate 1, Enabled false, TimeScale 1.

**Kept exactly as the artist set them, and why.**
- **Texture, Color ramp, LightEmission, LightInfluence and each Brightness:** this light is what matches the reference.
- **VelocityPerpendicular with EmissionDirection Top and Speed 0.001:** each particle lies flat, square to the plate's +Y. With the plate's +Y on the wall normal, the ring lies in the wall's plane. A flat particle needs a nonzero speed, and the artist's 0.001 is enough.
- **SpreadAngle 1.5:** at most a 1.5° tilt, so the strokes do not sit in one exact plane.
- **Rotation -360..360 and RotSpeed -15..15:** deliberate, so the strokes never line up and the bright overlap moves. At this life they turn at most about 2.7°, so there is no visible spin.
- **ZOffset 0, Squash 0, Drag 0, Acceleration 0, VelocityInheritance 0 and LockedToPart false:** the ring is born on the wall and stays there. The body's speed must not carry it.
- **The flipbook:** the Drawn Crescent plays its four frames once over its life.

**Set by `WallPushFx`, each one a separate step in the harness.**
- **Rate 0 and Enabled false** (the artist's Rate is 1): the emitter is only ever fired by hand with `:Emit`, so turning it on can never make it stream.
- **Lifetime:** NumberRange(0.14, 0.18) (`WallPushRingSeconds` 0.16, ±0.02) in place of 1.0-1.5. Because the artist's keys are in shares of life, the size and fade keep their shapes, now over about a ninth of the time. Visible to 0.13-0.17 s, against the reference's gone-by-0.15 s.
- **Size:** each key's value and envelope multiplied by k = S / 25.
  - S = `WallPushRingSize` (3.75) times the size multiplier from section 3. At a typical push-off k is 0.15, so the full ring is a Size of 3.75, drawn 7.5 studs across if the texture's ring reaches its edge (a particle is drawn twice its Size across).
  - If the frozen still shows the ring's visible edge short of that, S is corrected in the visit by the measured ratio, then written into `WallPushRingSize`. The same goes for the remnant's size and for `WallPushRemnantTurn`.
- **First size key:** the key at life 0, value 0 in the artist's curve, becomes 0.6 S (`WallPushRingStart` 0.6) with envelope 0.6 times the envelope. The first drawn frame is then never a dot: it is 60-72 % open, as in f_008. This is the critique's 0.6S, made as its own step.
- **Envelope:** the artist's envelope of 10 on 25 lets each stroke be up to ±40 % of the ring's size. At the reference's size that is a loose spray of arcs from 0.9 to 2.1 body heights, not one band. The envelope is multiplied by `WallPushRingSpread` 0.5 (±20 %), a half step toward the reference's coherent band. A second step to 0.25 (±10 %) is taken only if the stills still show loose rings.
- **Transparency:** each key becomes 1 - (1 - T) × show, with show from section 3. Keys above 1 stay above 1. The curve's shape is the artist's.
- **Brightness:** the artist's Brightness times `WallPushRingBright`, which starts at 1, the artist's own. It is raised only if the slate-wall stills at a 100 studs/s arrival read fainter than the reference's frames beside them. Steps are ×1.33, then ×1.5 of that, never more in one step.
- **TimeScale:** 1 / `FxKit.slowness()`. In play that is 1. It lets the harness slow and freeze the ring with the existing study hook `FxKit.studySlow`.
- **Placement:** the plate's CFrame is `CFrame.lookAt(c, c + n) * CFrame.Angles(-math.pi / 2, 0, 0)`, which puts +Y on n as `AirFx.boom` does at line 281. c is the fitted centre from section 6.

On a phone, or with the Settings page's Full effects off (`FxKit.QUALITY` below `WallPushFaintBelow`, 0.75), the two faintest layers are skipped: band (b) adds about 2 % light and the crescent about 3 %. Wind5 then fires 1 instead of 2. That leaves four ring particles.

### Layer 2: the ring's shade

**Source.** One more clone of the original's soft band, Transparenct Blast 5 (a) (texture 15824417274), named "Shade". It is the same drawing as the band, so it sits under the band's shape. No new texture is needed.

**What changes on it, and why.**
- **LightEmission 0 and LightInfluence 0:** it must darken pale stone, and it must not change with the scene's light.
- **Color (112,116,124), constant:** a neutral cool grey, darker than the base of every stone palette in `design/maps/props_kit.py` (stone_grey 194,190,180; ruin 184,176,160; stone_cream 214,202,178; stone_sand 204,180,146; stone_blue 174,178,184).
- **Brightness 1:** neutral.
- **Transparency:** the band's own curve scaled to 30 % opacity at birth, T' = 1 - (1 - T_band) × (0.30 / 0.45) × show (`WallPushShadeOpacity` 0.3).
- **Size:** the band's size times 1.04, so a soft darker edge shows just outside the white band.
- **ZOffset -0.1:** it is drawn first and the white light adds over it. A matte layer drawn after an additive one would grey the white.
- **Rotation and RotSpeed:** its own, as the artist's.
- **Lifetime:** the ring's.
- **The rest:** like the ring.

**What it should do.** On stone_grey's base it takes about 25 grey levels off under the ring (194 becomes about 169); on the lit face (240) about 32. So the ring shows as a grey-white smoky band rather than vanishing. On the slate test wall it lifts the colour by only a few levels and reads as the ring's soft body.

**Status.** It is decided now and is part of the design from the start. It is judged as its own step, with and without it, on both walls (`WallPushShadeOn`). It is not in the reference; that is the stated game necessity. If on the slate wall it greys the white strands, it is lowered by a third, to 20 %, not removed. On pale stone the ring must still read.

### Layer 3: the remnant stroke and its twin

**Source.** One clone of the original's Wind44 (texture 79454007816524), named "Remnant". It sits on a second attachment of the same plate, at local (0, 0.2, 0.5): 0.2 studs further off the wall than the ring and 0.5 studs up the wall. The plate's +Z is up along the wall and its +Y is the normal.

**What changes on it, and why.**
- **Orientation FacingCamera:** the reference's stroke stands facing the viewer (section 2). Speed 0, Drag 0 and Acceleration 0: it hangs in place, as the stroke does.
- **Rotation:** fixed, so the stroke opens toward the side the body left to on screen. It is `WallPushRemnantTurn` (the texture's own lean, measured in the visit; the atlas shows the stroke as a ")" on the image's right) plus 0° when the leave direction goes left across the screen, or 180° when it goes right (`FxKit.sideOf(way)`). RotSpeed 0. Nothing is random.
- **Size:** constant at `WallPushRemnantSize` 1.8 times the size multiplier, ending at 0.92 of that. It is drawn 3.6 studs across; the stroke spans about two thirds of its image, so about 2.35 studs tall. Envelope 0. The visit sets the value by the measured stroke height, 2.2-2.6 studs at a 100 studs/s arrival.
- **Lifetime:** 0.35 s (`WallPushRemnantSeconds`).
- **Transparency keys:** (0, 1), (0.34, 1), (0.43, 1 - 0.55v), (0.77, 1 - 0.5v), (0.89, 1 - 0.22v), (1, 1), with v = show. It is hidden until 0.12 s, at the rim's strength by 0.15 s, holds to 0.27 s, and is faint at 0.31 s.
- **Kept from the artist:** colour ramp, Brightness 0.94 times `WallPushRingBright`, LightEmission 1, LightInfluence 0.
- **ZOffset 1:** with the 0.6-stud gap, the sprite (half-width about 1.8) never cuts into the wall, even seen at a grazing angle.

**The twin.** A second clone of Wind44 with the same rotation, size times 1.08 and ZOffset 0.9, just behind the stroke.
- **LightEmission 0, LightInfluence 0, Color (104,108,116).**
- **Transparency:** the stroke's curve at 0.35 of its opacity.

It gives the thin stroke a soft grey edge on pale stone. On a dark wall it is barely there.

**Count.** The remnant is two particles. It is not dropped on low quality: it is two particles and the stroke is the beat after the ring. It ships switched off (`WallPushRemnantOn` 0) until the owner approves the ring alone, as the layers-one-by-one memory asks.

### Texture request for the owner (only if he turns down the shared strokes)

No texture request is needed if he accepts the picks above. If he says the Quake's strokes must not be shared and 628 CircularSmoke fails in the stills, this is the request.

- **Shape:** a soft, twisted wind-smoke ring for a wall kick-off.
- **Silhouette:** a closed ring whose band is 8-12 % of the image's width, made of three or four thin brushed strands that twist round each other, with a soft haze between them, and a fully clear hollow centre.
- **Format:** white on alpha (not on black), soft-edged strands, no outline.
- **Flipbook:** 4x4, 16 frames, played once.
  - Frames 1-3: the ring forms already 60 % wide, as one hazy band.
  - Frames 4-8: it opens to full width, strands separating and twisting a quarter turn.
  - Frames 9-14: strands thin and break into arcs.
  - Frames 15-16: two thin arcs left, one shaped like ")".
- **Resolution:** 1024 px for the sheet (256 px a frame).
- **Use:** a flat particle on a wall face, 5-10 studs across, living 0.15 s, added as light at about 0.35 brightness.

---

## 5. The body clip: needed, and scheduled with the piece

The effect works without a clip, and it must. But the reference's kick sells itself through the pose: in f_008-f_009 Jinwoo flies head first with the pushing leg stretched straight back at the pillar. CLAUDE.md asks that a new kind of thing be shown first as one complete example: animation, effects and sound together. The critique holds the clip to be owed. So the plan keys it in Blender and shows the ring together with it, while keeping the ring independent of it.

**The poses in the reference** (`body_f009_grid.png`, `kick_strip_tile.png`).
- **The load (f_006-f_007):** the body is horizontal along the pillar, knees deep, feet on the face.
- **The flight (f_008-f_009):** the head leads. The torso is long and level with the flight. The pushing leg is straight and points back at the pillar. The other knee is pulled forward and down, its foot behind it. One arm is swept back along the body, upper arm back and forearm bent.

**What can be done in our game.** The body never reaches the wall: the push-off fires 1.5-5.5 studs before. The turn is instant (one frame). So there is no load to show. The clip starts at the push-off frame with the drive already done, and flows back into the push dash's carry.

**The clips.** WallPushOffR (the right leg pushes) and WallPushOffL (its mirror, keyed with Blender's flipped-pose paste and checked separately). Each lasts 0.3 s, which is frames 0-9 at 30 fps, or Blender frames 0-18 at the rig's 60 fps. Each plays over the dash or run clip at Action priority.
- **Which leg.** The pushing leg is the one on the wall's side after the turn. It is right if (-n) · (the body's new right vector) > 0, else left. For a straight reversal it is the side the approach drifted from, right by default.

**Beats at 30 fps.**
- **Frame 0 (0.000 s), the push.**
  - The movement code has already turned the root to face the new way (`humanoid.AutoRotate` is false; `MovementController` sets the facing, line 667).
  - The torso pitches forward 40° into the new way and rolls 10° away from the wall.
  - The pushing leg swings 55° back behind the hip, straight. R6 legs are rigid, so the straight leg is the true pose. It points back toward the ring.
  - The other leg's top slides forward and up 0.4 studs in the hip (R6's bent knee) and the leg swings 35° forward, with the foot behind the knee (knee in front, foot behind).
  - Both arms sweep 50-60° back from the torso's line and 15° out. R6 arms have no elbow, so the whole arm turns.
  - The head lifts 20° against the torso's pitch, looking along the new way.
- **Frames 1-2 (0.033-0.067 s), the drive.**
  - The pushing hip keeps extending, to 60°, as the body carries.
  - The far arm starts forward one frame before the near one (overlap).
  - The torso holds its lean.
- **Frames 3-5 (0.100-0.167 s), the swing-through.**
  - The pushing leg swings forward under the body (hip from -60° to -10°) as the tucked leg drops back. They cross at frame 4.
  - The torso eases from 40° to 30°.
  - The arms come forward into the carry (one forward, one back, as a sprint).
  - The head levels.
- **Frames 6-9 (0.200-0.300 s), the carry.**
  - The body settles toward the push dash's carry pose (torso 25-30° forward), every part still moving.
  - From frame 7 a 0.1 s fade hands back to the Sprint or dash clip. There is no stop at any pose and no dead tail.

**The R6 rules that bind.**
- One real body in motion, never halves of two poses.
- Limbs never pass through each other.
- The knee is in front and the foot behind.
- A bent knee is shown only by the leg's top sliding in the hip.
- The whole body acts in every beat.

**The Blender method.** It follows `crouch_results/research_pipeline.md` (read in full) and plan v3 in `design/kits/kit_moves_redo_plan.md` section 4.1, which is on combat-study and not yet built.
1. **The pipeline.** The worktree is 93 commits behind combat-study and lacks the pipeline: `animations/hand/blender_moves.py`, `src/shared/Config/KitMoves/BlenderMoves.luau`, `src/shared/Core/QClip.luau` and `study/masterclass/tools/legs_in_game.py`. So the first step is to merge combat-study into claude/cooldowns (no Studio).
2. **The rig.** `animations/hand/r6_rig.py` `build_rig()` builds it, proved headless by `build_rig.py`. The legs come from the leg rig in `study/masterclass/tools/bruiser_up20_setup.py`: Foot and Knee empties per side, with COPY_TRANSFORMS and DAMPED_TRACK.
   - That script clears the scene. So it runs in a fresh file, or only after checking that the live Blender is not holding another session's work. The Bruiser attempt 21 may be pending there.
3. **Posing.** Few poses, set by eye.
   - Against the reference: f_007 and f_009 as camera background images on a side camera matched to the reference's view.
   - Against GameCam, the shots.py "game" view.
   - Constraints do the legs.
4. **Curves.** F-curves have Auto Clamped handles by default.
   - The push key on the pushing hip has a sharp handle out of frame 0, so the extension reads at once and then eases.
   - Each part is keyed on its own frames.
   - The arms go on their own NLA layer for overlap. The bake is taken from the evaluated rig with every strip in place, because of the NLA trap in the research.
5. **Judging.** Motion paths go on the pushing foot, the head and the hips. Onion sheets at about 35 % use `animations/hand/onion.py`. The f-curves are cleaned with Clean Keyframes, not by hand-typing.

No per-frame solver, no formulas and no typed pose stream. The numbers above are targets to aim at while posing by eye, not keys.

**Bake and checks.**
- **Bake.** Bake to the r6 clip JSON, as the jet dash route does (`r6_rig.local_transform` per evaluated frame).
- **Checks.** Each check selects by the field noted.
  - `gold/anim/knees.py <bake> WallPushOffR`, by NAME. Pass: "0 clips stand on their heels".
  - `gold/anim/leg_timing.py`, by NAME, compared with the bank's rows.
  - `gold/anim/smooth.py`, by ID. Pass: at most one stop, no kinks, spin under about 17° a frame, the arm never through the body.
  - `study/masterclass/tools/flowcheck.py`, run from `study/masterclass`. Pass: "-> FLOWS".
  - `bodystats.py`. Pass: no "!", or each one explained.
  - Roughness by the `flowcopy.jerk` one-liner. Pass: inside the pros' 0.03-0.06.
  - `legs_in_game.py`, to see what `LiveLegs` does to the feet in play.
- **Offline films.**
  - `gold/anim/reel.py`, the body from behind and the side at 60 fps.
  - A moving-body film modelled on `animations/hand/jet_dash_film.py` (on combat-study; it arrives with the merge): the game camera 12.1 behind and 4.7 up at 70°, the body carried along a push-off path (arrival at 100 into a wall at 45°, leaving at 117 along the keys).

**Wiring.**
- **Clip support.** `ClipBuild.build` and its mirror in `lune/export_hand_rbxm.luau` use a KitMoves clip only if the same name is in `AnimClipsKitStyles`. So a small change lets non-kit Blender clips through in both places. That is in the code plan, after the merge.
- **Export, upload, record.**
  - Export with `lune run export_hand_rbxm WallPushOffR`, always naming the clip.
  - Upload in the Studio visit (`open_cloud_invoke` needs a studio_id). Use the worktree's `animations/export` path if MCP Permissions accept it. If not, copy the one `.rbxm` into the main checkout's approved `animations/export` folder, touching nothing else there.
  - Record with `animations/record_upload.py WallPushOffR <id>`, after the merge so no ids are lost.
- **Playback.**
  - A new `AnimController:PushOff(model, side)`, after the pattern of `DashLean` and `Slam`, plays the clip with `KICK_FADE` 0.016 in, weight 1, and a 0.1 s fade out from 0.2 s. `FxController:WallPushOff` calls it for the local body.
  - It needs the same exemption from `LiveLegs` that swings have on combat-study (OWN_LEGS, e2e51ce), or the walking feet take the legs.
  - The walkers only act at 1.5-18 studs/s, and a push-off is at 75 or more, but the bend in `Core/Legs.bend` acts every frame.

**Sound.** It stays the dash's whoosh as now: `Sfx.play("dash", root, PITCH_VARY, { pitch = 0.95, volume = 0.9, cut = 0.45 })`. The complete example then has all three parts. A sound of its own is a question in section 10.

**If the clip cannot be shown in the visit.** That happens if the merge, the R6 test body or the upload fails. The ring is then shown with the clip's offline game-camera film beside it, and that is said plainly. The ring does not wait on the clip.

---

## 6. The code plan

All code steps are no Studio. After them run the gate from the worktree root:
- `rojo build default.project.json -o build-check.rbxl`
- `lune run test`: the count must not drop, and it rises by the new tests.
- `selene src`: 0 errors and 0 warnings.
- `stylua --check --num-threads 1 src tests`
- `"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" tools/gen_config.py --check`

Format only the changed files.

**1. `src/client/Fx/Pack/PackFx.luau`**
- Add `EFFECTS.WallRing` as in section 4. Its comment names the reference (IQxr7-rXtUk 3:37.926-3:38.051) and the six emitters it keeps, and says the drawing and light are the artist's on purpose.
- Add `PackFx.layers(name: string): { ParticleEmitter }`. It returns a clone of every ParticleEmitter in `ready(name)`, each keeping its attributes (EmitCount). They come in a stable order: by name, then by texture id, so the two "Transparenct Blast 5" are told apart. It returns an empty list if the file is missing.
- Nothing else in PackFx changes. The startup `warm()` loop already preloads and draws every `EFFECTS` entry once, so the six textures, and with them the shade's and remnant's (the same ids), are loaded and drawn before the first push-off.

**2. New `src/shared/Core/WallRingFit.luau` with `tests/WallRingFit.spec.luau`.** This is the floor and corner fitting as pure numbers, so it is tested.

`WallRingFit.fit(radius, down, up, left, right, cfg)` takes:
- the ring's outer radius;
- the free distance along the wall from the centre in four directions (each capped at radius plus clearance);
- `cfg` with `Clear` 0.3, `MaxLift` 2, `MaxShift` 1.5 and `Least` 0.6.

It returns `(lift, shift, scale)`:
- It lifts the centre by the floor's shortfall, at most `MaxLift`, and only while the space above allows.
- It shifts sideways away from a near side wall by the shortfall, at most `MaxShift`.
- If the ring is still cut, it scales the radius down to the free space, never below `Least`. Below that, the cut is accepted: a tight alcove is rare and named in the checks.
- NaN or negative inputs give (0, 0, 1).

The spec's cases:
- open space all round gives no change;
- the floor 3 studs below a 4.8-stud radius lifts by exactly 1.8;
- the floor 3 studs below a 5.9-stud radius lifts 2 and scales to about 0.8;
- a side wall 2 studs to the left of a 4.5-stud radius shifts right by 1.5 and then scales;
- both sides at 3 studs scale to 3 / 4.8 minus clearance and never below 0.6;
- NaN gives no change.

**3. `src/shared/Core/MoveFxScale.luau`.** Add `MoveFxScale.ofSpeedBetween(cfg, slow, fast, speed)`. It takes the share of speed between slow and fast and passes it to `ofShare`. A zero or negative width falls back to the end, as `ofSpeed` does today, and NaN is taken as the low end through `ofShare`'s guard. `ofSpeed` becomes `ofSpeedBetween(cfg, cfg.SlowSpeed, cfg.FastSpeed, speed)`, so its behaviour is unchanged and its specs still pass.

New cases in `tests/MoveFxScale.spec.luau`:
- the ends, NaN, zero width and never-smaller-when-faster, for `ofSpeedBetween`;
- the push-off calibration, reading `CombatConfig` and `MoveFxConfig` by relative path:
  - at the gate (`Movement.RunSpeed × Dash.PushFastShare`) the size is SmallSize;
  - at `WallPushFullSpeed` it is BigSize;
  - `WallPushFullSpeed` is above the gate and at most `Dash.PushMax`;
  - the arrival where the size multiplier is 1 lies between 95 and 105 studs/s, the middle of the window a push-off can happen in, from the drag curve.

That last case writes down where the reference size falls.

**4. `src/shared/Config/MoveFxConfig.luau`.** Add these look values with a comment naming the reference. They are starting values, and the visit corrects the size, turn and brightness ones by measurement. No feel number changes anywhere.
- `WallPushRingOn = 1`, `WallPushShadeOn = 1`, `WallPushRemnantOn = 0`
- `WallPushFullSpeed = 115`
- `WallPushRingSize = 3.75`, `WallPushRingStart = 0.6`, `WallPushRingSpread = 0.5`, `WallPushRingSeconds = 0.16`, `WallPushRingBright = 1`, `WallPushRingGap = 0.4`
- `WallPushShadeOpacity = 0.3`
- `WallPushRemnantSize = 1.8`, `WallPushRemnantSeconds = 0.35`, `WallPushRemnantTurn = 0`
- `WallPushFaintBelow = 0.75`
- `WallPushFit = { Clear = 0.3, MaxLift = 2, MaxShift = 1.5, Least = 0.6 }`

**5. New `src/client/Fx/WallPushFx.luau`** (`--!strict`). Its header names the one reference, the three layers, the failed attempt it replaces and why, and the landing's faults it avoids.

**Rigs.**
- **The pool.** It holds 3 rigs in a lazily made workspace Folder `HT_WallPushFx`, remade if the folder is removed, as `LandingFx.take()` does.
- **One rig.** One hidden anchored Part `HT_WallRing` (0.2 cube; CanCollide, CanQuery and CanTouch false; CastShadow false; Transparency 1; parked at y -1000) with two attachments:
  - "Ring" holds the six clones from `PackFx.layers("WallRing")` and the Shade clone.
  - "Remnant", at local (0, 0.2, 0.5), holds the Remnant and its Twin.
- **Set once when a rig is built:** Rate 0 and Enabled false on every emitter, and the fixed edits from section 4 (lifetimes, the shade's and remnant's changes).
- **Stored at build:** each ring emitter's original Size and Transparency sequences. Every use computes from these, so edits never compound.

**Why the rotation of rigs is safe.**
- Roblox applies a changed Size, Transparency or Color to particles already alive. So the per-use Size and Transparency are only ever set on a rig whose particles are dead.
- A rig comes round again only after two more push-offs. Each dash allows one push-off (`Dash.WallPushes` 1, reset only by a new push).
- The ring lives at most 0.18 s and the remnant 0.35 s. One body cannot make three push-offs in 0.35 s.
- If others' push-offs are ever shown (section 10), the pool rises to 6.

**`WallPushFx.play(spec, study?)`.** `spec` is `{ at: Vector3, normal: Vector3, from: Vector3, way: Vector3, arrival: number }`. The steps:
1. Return if `WallPushRingOn` is below 0.5, or if the normal is shorter than 0.5.
2. n = normal.Unit.
3. **Find the wall point nearest the body.** foot = from - n × ((from - at) · n). Confirm it is on the same face with one ray from foot + n × 0.5 along -n for 1.2 studs. If it hits a face whose normal · n > 0.9, use that point. Otherwise use `at`, the ray's own hit. On a narrow pillar the nearest point can fall past the pillar's edge.
4. **Its height** is `from.Y`, the body's middle.
5. **The base centre** is c0 = point + n × `WallPushRingGap`.
6. **Size and show.** `mult, show = MoveFxScale.ofSpeedBetween(MoveFxConfig, RunSpeed × PushFastShare, WallPushFullSpeed, arrival)`. S = `WallPushRingSize` × mult. The outer radius for fitting is R = S × (1 + 0.4 × `WallPushRingSpread`), the largest stroke.
7. **Four probes.**
   - **Directions.** Along the wall from c0: down and up along u = (n × Y-axis) × n, normalised (the wall's own up), and left and right along t = n × Y-axis, normalised.
   - **Length.** Each is R + 0.3 long.
   - **What they look past.** They use RaycastParams built like `MovementController`'s `solidParams()` (line 424): Exclude `CollectionService:GetTagged("HT_Combatant")`, RespectCanCollide true, IgnoreWater true. They also skip this folder and the other effect folders that `FxKit.floorUnder` skips. That helper is local to `MovementController`, so it cannot be called from here.
   - **Then fit.** `WallRingFit.fit` gives the lift, shift and scale: c = c0 + u × lift + t × shift, and S and R are multiplied by scale.
8. **Camera too close.** rel = camera position - c. If |rel · n| < 2 studs and the part of rel along the wall is shorter than R + 1, return without the ring or the remnant. This is the lock-on back-dash case, a camera pressed against the wall.
9. **Place the plate** (section 4).
10. **Set each layer.** For each ring emitter: Size from the stored curve times k (and its first key, and its envelope times the spread), Transparency from the stored curve times show, Brightness times `WallPushRingBright`, and TimeScale.
11. **Emit each layer's EmitCount,** with the quality rule from section 4. Shade 1 if `WallPushShadeOn`. Remnant 1 and Twin 1 if `WallPushRemnantOn`, with their Rotation from `FxKit.sideOf(spec.way)` and their Size and Transparency scaled the same way.

`study` is for the harness only and is nil in the game. It can override the step under test (see section 7):
- `untouched` (the artist's size, life and envelope, turned onto the wall);
- `k`;
- `life`;
- `start`;
- `spread`;
- `bright`;
- `shade`;
- `remnant`.

**Two more functions.**
- `WallPushFx.preload()` builds the rigs.
- `WallPushFx.freeze(frozen: boolean)` sets TimeScale 0 on the last-used rig's emitters, or puts back 1 / slowness. It is for the frozen stills, as `FxKit.studySlow` is.

The module is cosmetic only: it reads no rule and changes no state. Its pure parts (the fit and the scale) have specs.

**6. `src/client/Controllers/FxController.luau`**
- Require `WallPushFx`. Add `task.spawn(WallPushFx.preload)` in `KnitInit` beside `LandingFx.preload` (line 1264).
- **`WallPushOff(at, normal, way, arrival: number?)`.**
  - Delete the `moveFxOn()` block with `AirFx.boom`, `Crater.throw` and `AirFx.puff`. Both requires stay in use elsewhere: `Crater` at line 576 and `AirFx` at lines 129, 537 and 1296.
  - Call `WallPushFx.play({ at = at, normal = normal, from = root.Position, way = way, arrival = arrival or flat root speed })` for the local body. Its switches are read inside.
  - The sound and `CameraKick(0.35)` stay as they are.
  - Record `pushedOff[character] = os.clock()` in a new weak-keyed table.
  - Call `AnimController:PushOff(character, side)` once the clip exists.
  - Rewrite the doc comment.
- **`TurnBurst`.** Return early when `os.clock() - (pushedOff[character] or -math.huge) < 0.35`. That is `Dash.TurnBurstSeconds` 0.25 plus a margin. The same kick must never also fire the turn shockwave when the turn burst's own rebuild comes back. `AnimController.watchTurn` (line 717, called at 990 for every fighter) would see a push-off arriving at 90 or more as a turn.
- `moveFxOn()` stays for the other five looks.

**7. `src/client/Controllers/MovementController.luau`.** At line 2033, pass `goingSpeed` as a fourth argument: `fx:WallPushOff(hit.Position, hit.Normal, Vector3.new(dx, 0, dz), goingSpeed)`. The push-off rule itself (`Moves.wallPushOff` and its specs) stays as it is, and so does every Dash number: `WallPushOn` 1, `WallPushKeep` 0.9, `WallPushMinDot` 0.25, `WallPushReach` 3.5 and `WallPushes` 1.

**8. For the clip, after the merge.**
- The non-kit Blender clip support in `ClipBuild` and `lune/export_hand_rbxm.luau`.
- The two clips in `KitMoves/BlenderMoves.luau` through `blender_moves.py`.
- `AnimController:PushOff` with its `LiveLegs` exemption.
- The recorded ids in `AnimAssetIds` through `record_upload.py`.

**What stays off.** `CombatConfig.Dash.MoveFxOn` stays 0, so the kick-off dust, TurnBurst, the hard landing and the wall stick looks stay hidden until their own rebuilds. `FloorStreak` stays 0. There is no rubble, no puff, no cracks and no kit colour.

---

## 7. The steps, and the one Studio visit

| # | Step | Studio? |
|---|---|---|
| 1 | Merge combat-study into claude/cooldowns (the Blender pipeline and QClip), resolve, run the gate. | no Studio |
| 2 | Code items 1-7 of section 6, with the new specs. Run the gate. | no Studio |
| 3 | Write the harness and the capture list (below). Build the test place: `rojo build default.project.json -o wallpush-test.rbxl`. | no Studio |
| 4 | Key the two clips in Blender (section 5), bake, run every animation check, make the offline films, export the `.rbxm`. | no Studio (Blender) |
| 5 | The one visit: everything below. | Studio |
| 6 | Make the sheets and side-by-sides with ffmpeg. Measure the stills. Write the values the visit settled into `MoveFxConfig` (the same values that were filmed). Record the clip ids. Run the gate. Commit and push claude/cooldowns. | no Studio |
| 7 | Run the quick checks of section 8 and send the piece to the owner with its flaws named. Run the piece-reviewer in the background. Wait for his fix or restart call. | no Studio |

**The harness** is written before the visit. It is `work/wallpush/harness.client.luau`, put into the test place's `StarterPlayerScripts` for the visit only and never synced to the game. It builds the test scene when Play starts:
- **The slate wall:** 24 × 12 × 2 studs, colour (92,104,140), as in the 2026-12-07 films.
- **The pale stone wall:** colour (194,190,180), material Slate, the stone_grey base.
- **A narrow pillar:** 2.6 × 6.2 × 2.2, stone_grey (`Rock_Pillar`'s size, `props_kit.py` line 404).
- **An inside corner:** two 12 × 10 walls at 90°.
- **A 5-stud marker on each wall face:** a 0.15-stud bright yellow bar, 5 studs tall, 0.05 studs off the face beside the push point. CanCollide and CanQuery are false, so no ray sees it.
- **A measuring camera** square to each wall at 16 studs, 70°.
- **A game-camera spot** for each wall: 12.07 behind and 7.74 up from a body at the push point, looking at head height.

The harness calls `WallPushFx.play` with a `study` override for each step. It times the stills itself, in Luau:
1. `FxKit.studySlow(20)` is on, so the ring plays 20 times slower.
2. It waits 20 × the age.
3. It calls `WallPushFx.freeze(true)`.
4. It prints "READY <step> <age>". The capture is taken. Then it calls `freeze(false)`.

So an age is hit within about ±2 ms of particle time whatever Studio's frame rate is.

**The R6 body.** A place built with Rojo spawns an R15 tester, and the clip only plays on R6. In Edit mode, run this in the command bar:

```lua
local rig = game.Players:CreateHumanoidModelFromDescription(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R6)
rig.Name = "StarterCharacter"
rig.Parent = game.StarterPlayer
```

The research marks a StarterCharacter as untested here. So the first Play checks that the body has a "Torso" and a "Right Leg". If it fails, the stills use an R6 dummy (the `DummyService` R6 bots) parked at the push point for scale. The real takes are then filmed on R15 and labelled so, and the clip is shown from its offline film.

**The visit**, in this order. Open it with the owner's helper, after `studio.ps1 list`:

```
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\tools\studio.ps1" open -Session pushdash -Place "<worktree>\wallpush-test.rbxl"
```

If the answer is FULL, queue with `wait` in the background and do no-Studio work meanwhile. One pass covers the five pieces of this restart that need Studio, if they are ready by then.

1. **Edit mode.** Make the R6 StarterCharacter and insert the harness. If the clip is ready, upload WallPushOffR and WallPushOffL with `open_cloud_invoke`, read back their ids, and check them with `game:GetObjects`.
2. **The untouched original.** Play the six-layer stack exactly as the artist made it, lying flat on the floor through `PackFx.play("WallRing", spot)`, at real speed. Take one recording plus stills at ages 0.1, 0.3 and 0.6 s. That is the look to keep.
3. **The steps on the slate wall, one change each,** with stills at ages 0.016, 0.033, 0.05, 0.10 and 0.14 s from the measuring camera and from the game-camera spot. Each step is compared with the step before and with f_008-f_011.
   - Step 1: turned onto the wall (orientation only: size 25, life 1.0-1.5, all else untouched).
   - Step 2: plus size (k 0.15).
   - Step 3: plus life (0.14-0.18).
   - Step 4: plus the first key at 0.6S.
   - Step 5: plus spread 0.5, and only if needed 0.25.
   - Step 6: brightness. Unchanged unless it reads fainter than the reference, then ×1.33.
   - The visible outer edge is measured against the 5-stud marker. If it is not 7.5 studs at k 0.15, `WallPushRingSize` is corrected on the spot and step 2 is re-shot.
   - If the band reads too smooth, 628 CircularSmoke is tried as the band's drawing as one extra step.
4. **Pale stone.** Step 6 without the shade, then with it at 0.3, and at 0.2 if it greys the white on slate. The slate wall is shot again with the shade.
5. **Scaling.** Arrivals of 75, 100 and 115 on the slate wall. Stills at age 0.05, with the marker.
6. **The remnant.** First alone, then with the ring, at ages 0.15, 0.20, 0.27, 0.31 and 0.35 s. Its stroke height is measured on the marker and `WallPushRemnantTurn` is set so it opens toward the leave side, for both sides. Then the pale wall with and without its twin.
7. **The narrow pillar and the inside corner,** at arrival 115: stills at age 0.05 from the game-camera spot and from 60° off.
8. **The play takes, at real speed with the recorder.** The R6 body is driven by keys (Shift to push, A or D or S at the wall). Each take logs its arrival speed with a print at the push-off. The frame rate of each file is measured afterwards and written next to it. The takes:
   - (a) The slate wall about 8 studs after a running push, steering off sideways (heavy, arrival about 115).
   - (b) The same about 28 studs after the push (light, about 80).
   - (c) A glancing push-off: the wall at about 70° (the reference's own view).
   - (d) Take (a) on the pale stone wall.
   - (e) The narrow pillar.
   - (f) The inside corner.
   - (g) A push started 6 studs from the wall, so the dash's own kick-off band (`AirFx.boom`, still on) and the push-off ring are in the same shot. They must read as different things.
   - (h) A straight reversal with S.
   - (i) A lock-on back-dash into a wall, to check the camera-near skip.
   - (j) The "nothing" row: take (a) with `WallPushRingOn` 0.
   - (k) If the clip is ready, takes (a) and (c) again as the complete example: clip, ring and sound.
9. **Close.** Save the place, then `studio.ps1 close -Session pushdash`.

---

## 8. The quick checks before the owner sees it

These are run on the stills and takes from the visit, not on code alone. Each has a pass line.

**This piece's own checks.**
1. **On the wall, never cut.** From the measuring camera at age 0.05 it is a full ring. From 60-75° off it is an upright oval. In no still or take is there a straight line where the floor, a corner, a pillar's edge or the wall cuts the ring or the remnant. Pass: none, on every wall including the pillar and the corner. A ring that hangs past a narrow pillar's edges into the air is allowed and named.
2. **Size at the wall.** The visible outer diameter on the 5-stud marker at age 0.05. Pass:
   - 7-8 studs at an arrival of 100 (1.4-1.6 body heights);
   - 4-5 at 75;
   - 8.8-10 at 115.
   - The remnant is 2.2-2.6 studs tall at 100.
3. **Timing at frozen ages.** Pass:
   - At 0.016 s the ring is at least 55 % of its full diameter.
   - At 0.05 s it is at least 90 %.
   - At 0.14 s its strokes are barely visible (no stroke within 10 grey levels of its brightness at 0.05 s).
   - In the takes it is gone in every frame after 0.18 s.
   - The remnant is absent at 0.10 s, present at 0.15-0.27 s, faint at 0.31 s and gone at 0.35 s.
4. **Light, and not a white ball.** Pass:
   - On the slate wall at age 0.05 the brightest pixel inside the ring is under 250 in every channel (no clipped white).
   - The hollow centre stays within 10 grey levels of the "nothing" still of the same wall.
   - The rim's added light is within a third of the reference's (37-50 levels over the wall), judged on the side-by-side sheet.
5. **Shows on pale and on dark.** Pass: with the shade, on the pale stone the ring's band differs from the "nothing" still by at least 12 grey levels round at least three quarters of its circumference. The same holds on the slate wall. The remnant's stroke is visible on both.
6. **Scaling.** Pass: the takes at 75, 100 and 115 are plainly smaller-to-bigger and fainter-to-plainer, in that order.
7. **Nothing else fires.** Pass, in every take: no AirFx band, rubble or puff at the push-off; no TurnBurst; no floor streak.
8. **The camera-near case.** Pass: in take (i) no ring is drawn while the camera is within 2 studs of the wall's plane.
9. **The kick-off band and the push-off ring read apart in take (g).** Pass:
   - one is a solid white band round the body in mid-air, square to the dash;
   - the other is a soft see-through brushed ring on the wall.
10. **Code.**
    - The gate passes: rojo builds; tests pass with a count of at least the old count plus the new; selene 0/0; stylua passes; gen_config `--check` passes.
    - Every emitter in a rig is a clone from `PackFx.layers` or of one of its layers, which is a code read.
    - No kit colour path exists in `WallPushFx`, which is a code read.
11. **The clip, if shown.**
    - **Limbs and floor.** No limb passes through another (`smooth.py`: arm through the body "never"). No foot goes under the floor (`legs_in_game.py`: the lowest sole at or above root-space y -3.0).
    - **Knees.** `knees.py` by NAME prints "0 clips stand on their heels".
    - **Smoothness.** `smooth.py`: at most one stop, no kinks, spin under 17° a frame.
    - **Flow and roughness.** `flowcheck.py` says "-> FLOWS". Roughness is 0.03-0.06.
    - **Range.** `bodystats.py` shows no unexplained "!".
    - **No dead tail.** Every part still moves in the last 0.1 s before the hand-off.

**The Repeat Mistakes Checklist lines that apply** (`56 Field Notes/Repeat Mistakes Checklist.md`, every piece, VFX, and movement), and how each is met:
- **A written plan naming the reference:** this file.
- **The owner's own references:** IQxr7-rXtUk from the ANIME EXAGGERATED FEEL row.
- **Side by side at full frame rate:** the 24 fps reference against the stills and takes (section 9).
- **Judged at real speed from the game camera:** the takes are at Studio's real rate, stated, and the owner's play test is the real judge.
- **Nothing extreme:** the light is the artist's, the size is the reference's at a typical push-off (at most 1.25 times at the top), and the life is the reference's.
- **The right tool:**
  - the effect is from a pro original and the library;
  - the clip is keyed in Blender (the checklist still says Eclipse; CLAUDE.md of 2026-12-06 replaces that with Blender);
  - nothing is script art.
- **A whole design, not a rejected piece with changes:** the old band, rubble and puff are deleted, not edited.
- **One reference plus a pro original:** yes.
- **The whole plugin searched for each layer:** the catalogue's ring, wind and fog names were searched across all its sheets, two sheets were read in full, and the boards were made. The limit is stated.
- **No accidental random direction:**
  - the strokes' random rotation is the artist's and deliberate;
  - the remnant's turn is set by the leave side;
  - nothing else is random.
- **Brightness set by eye, not a white ball:** check 4.
- **Size measured in body heights:** check 2.
- **No bolt-ons:** the shade and the remnant are in the plan before any build.
- **Smoke as a faint wisp:** there is no cloud in this piece; the remnant is a thin stroke.
- **A movement effect scales:** check 6.
- **No flat stickers:** the ring opens and fades and nothing large sits still.
- **Shows on white and on dark:** check 5.
- **Does not cover bodies:** it sits on the wall behind the body, and the camera-near skip covers the close case.
- **The named shape reads from the real camera:** a ring in takes (a)-(c).
- **No straight seam at a floor:** check 1 and the fit.
- **For the clip:** the paths curve, and nothing moves in a straight line at constant speed.

---

## 9. The acceptance check

**The side-by-side.**
- **Sheets.** Put the reference's f_007-f_016 (`frames/`) beside each of takes (a), (c) and (d) and the complete example (k). Each take is shown at its own real timing, duplicated to a common 24 fps.
- **Video.** An ffmpeg hstack video plays both at real speed, with the take's true frame rate printed on it.
- **Stills.** A sheet puts the frozen stills at ages 0.016-0.35 s beside the reference frames of the same age.

What to compare, in order:
1. **Arrival.** In the first frame after the kick the ring is there, already more than half open, on the wall where the body turned. Reference: f_008.
2. **Opening.** By the next frame or two it is full size as a twisted band of strands, not one clean line. Reference: f_009.
3. **The ring.** It is a hollow ring with the wall showing through, brighter on part of its rim, soft and see-through. It is never a solid band or a disc. Reference: f_010.
4. **Gone.** It is gone in about 0.15 s, fading rather than popping. Reference: f_011.
5. **Size.** Measured on the marker at the wall, 1.4-1.6 body heights at a typical push-off. Bigger after a close wall, smaller after a far one.
6. **The remnant** (if switched on for the owner's look). One thin pale C-stroke just above the ring's centre, opening toward where the body went, about as bright as the rim for about 0.12 s, then fading by 0.35 s. Reference: f_012-f_016.
7. **Pale stone.** On the pale stone the ring still reads as a ring, through its shade.
8. **The body,** if the clip is in: the push leg straight back at the wall in the push frame, the other knee forward, arms swept back, then a smooth swing-through into the carry. Reference: f_009's flight pose.

The differences are listed plainly. Then the piece goes to the owner as it is, with each flaw named: how it was seen, what I think caused it, and whether I would fix or restart. The `piece-reviewer` agent runs in the background on this one piece. It gets the frame sheets, the stills, the films, the reference sheet and this plan, and not my opinion of it. It checks the Repeat Mistakes Checklist line by line. Its verdict comes back as a recommendation, and the owner calls fix or restart. Nothing is restarted or thrown away without his word. A tiny one-value fix from the quick checks may be made first and listed.

---

## 10. What is unsure, and questions for the owner

What is unsure:
- **Where the ring sits against the body.** The push-off fires 1.5-5.5 studs before the body reaches the wall, so the ring is beside the body, not under its foot. It is placed at the wall point nearest the body to keep it as close as it can be. Whether it reads as "kicked off here" is unjudged until the takes.
- **The texture's edge.** Whether each texture's ring reaches its image edge is unmeasured. So `WallPushRingSize` 3.75 assumes it does, and the visit corrects it by the marker.
- **Arrival speeds.** The real arrivals after the velocity-ray fix have never been logged. The window (75-115) and the reference point (about 100) come from the drag curve with the keys held along the travel. The visit logs them, and if most real push-offs arrive far from 100, `WallPushFullSpeed` moves by a third-to-half step.
- **Light in daylight.** The reference is a night scene. Whether the artist's light reads as strongly in the game's daylight is the brightness step's question. I cannot predict it from the files.
- **The shade.** It might grey the white strands on the slate wall. It has a lower setting (0.2) ready.
- **The remnant's twin** might read as a dirty smudge on pale stone. It is judged as its own step.
- **The reversal case.** In a straight reversal the ring is mostly hidden behind the body. This is accepted as geometry, not hidden by design.
- **The R6 test body** in a Rojo-built place is untested (StarterCharacter). The fallback is stated.
- **The Blender pipeline** has no accepted keying result yet (InfT J5 got restart; Bruiser attempt 20 was thrown away). So the clip is the riskiest part of the complete example. The ring does not wait on it.
- **What I could not check here:** anything moving in Studio; the real frame rate of the next recording; how the owner's real game place lights a pale wall; whether MCP Permissions accept this worktree's `animations/export` folder.

Questions, each with a suggested answer:
1. **The shade.** The ring is white light, which vanishes on the game's pale stone. Is a faint matte grey copy of the ring's own soft band under it acceptable, though the reference has none? Suggested: yes, at the lowest strength that makes the ring read on the stone (0.3 to start, 0.2 if it greys the white on dark walls).
2. **The shared strokes.** The ring's strokes are the same artist's strokes the Bruiser's Quake plays (dust-coloured, flat on the floor, 50 studs across). Keep them, or replace them by your no-shared-textures rule? Suggested: keep them. They are a different colour, light, size and place. If not, 628 CircularSmoke for the band and CrescentOutlineFaint for the remnant are ready, and the texture request in section 4 is the last resort.
3. **Should other players see the push-off ring?** Today only the pusher does. Suggested: yes, after the ring is approved, through a no-argument request the server checks against its own copy of the body (fast enough and a wall within reach), then shows to everyone else. That follows the wall stick's precedent ("the body's own client at once, everyone else from the server's WallStuck"). The other route, guessing it in `AnimController` from a sharp turn near a wall, needs no remote but can misfire on ordinary turns.
4. **A lasting mark on the wall** (a scuff or crack where the body kicked)? The reference's kick leaves none; its cracks are from the arrival. Suggested: no. Wall damage belongs to the wall stick, and walls would crack on every dash.
5. **Its own sound?** It reuses the dash whoosh at pitch 0.95. Suggested: yes, later, as its own sound plan from the move's frames (a short dry wall-kick thud under the whoosh), after the look and clip are judged.
6. **The clip.** The plan shows the ring together with a 0.3 s Blender kick-off clip as one complete example. If the R6 test body or the upload fails in the visit, may the ring go to you first with the clip's offline film beside it? Suggested: yes, rather than holding the ring back.
7. **Narrow pillars.** On a pillar narrower than the ring, the ring hangs past its edges into the air (wind, not a painted mark). Accept, or shrink the ring to the face? Suggested: accept. Shrinking would make pillar kicks look weaker than wall kicks.
8. **When it fires.** The push-off fires up to 3.5 studs, plus a frame's travel, before the body reaches the wall. Firing it closer would put the ring under the foot, but it changes the feel of the move. Suggested: leave the feel as it is unless the takes show the ring looking detached. Then it is your call as a feel change, not a look change.
9. **The remnant.** It ships switched off until you have seen the ring alone. Suggested: look at the ring first, then switch the remnant on in the same play test with one number (`MoveFxConfig.WallPushRemnantOn = 1`) and judge it alone.
