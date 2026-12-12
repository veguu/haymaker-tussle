# The dash on the floor: the final plan

Kick-off dust, floor line and wake, turn burst. Haymaker Tussle, the push dash.

Written 2026-12-11 for the owner's review and for the builder. Nothing is built yet. This plan covers three of the six looks the owner restarted with "Restart all six". The wall push-off, the wall stick and the hard landing have plans of their own.

How to read it. Sections 1 to 10 run in the order the workflow asked for. Every number is a starting value unless it says it was measured. Where I read something into a reference, the text says "my reading". Where a number was measured, it says from what.

Files and places named in this plan:

- The repo: C:\Users\spicy\OneDrive\Documents\Haymaker Tussle\.claude\worktrees\cooldowns (branch claude/cooldowns, commit 05a1c95). Source paths below (src/..., tests/..., design/...) are inside it. Line numbers are from this commit. The branch is 130 commits behind combat-study, so the line numbers will move after the merge in step 0 of section 7.
- The agreed push-dash plan: C:\Users\spicy\OneDrive\Documents\Haymaker Tussle\.claude\worktrees\cooldowns\design\push-dash-plan.md
- The rebuild draft this plan replaces: C:\Users\spicy\AppData\Local\Temp\claude\s\394158105444\scratchpad\agents\pushdash_results\design_dash-floor.json
- Reference sheets: C:\Users\spicy\AppData\Local\Temp\claude\s\394158105444\scratchpad\refs4\agents\floor\ (file names carry the time in seconds: ig_2121 is 212.1 s, so 3:32.1; mI8k_0602 is 60.2 s, so 1:00.2). Videos: C:\Users\spicy\AppData\Local\Temp\claude-yt\<id>\video_lowres.mp4
- The turn simulation made for this plan: C:\Users\spicy\AppData\Local\Temp\claude\s\394158105444\scratchpad\agents\restart6\dash-floor\turn_sim.py and dist_sim.py
- Our failed films: C:\Users\spicy\OneDrive\Documents\Haymaker Tussle\.claude\worktrees\cooldowns\work\push-dash-films\

## The piece in short

Three things happen on the floor during a push dash. Each is rebuilt from ONE reference the owner sent.

1. The kick-off dust. On the frame the push goes in, pale grey dust is kicked back from the heel, low along the floor, in a narrow wedge. It stops 3 to 4 studs back and hangs for a moment while it fades. Reference: the footfall dust in mI8kcuIM4zA 0:59.6-1:00.8.
2. The floor line and its wake. One thin, bright, white line lies flat on the floor under the middle of the body for the push's fast part. It bends with every steer and dies from its old end. A faint grey wake shows along the same path after the line has gone. Reference: Jinwoo's pass in IQxr7-rXtUk 3:32.08-3:34.18.
3. The turn burst. When a push turns hard, thin white rays shoot out along the floor from the feet, and dust is thrown flat round the feet into a ragged ring that hangs at the bend. No ring band, no shockwave. Reference: the close shot out of the hairpin in IQxr7-rXtUk 3:35.40-3:35.65.

The biggest changes from the rebuild draft:

- The turn burst, as triggered today, can never fire from steering. A simulation of the game's own movement rules shows it (section 1). Owner question 1 asks to lower one trigger number.
- The runner in the Solo Leveling reference is Jinwoo, the cyan-outlined figure. Igris is the red figure who stands still. The draft had them the other way round. The line is Jinwoo's cyan, with a white core.
- The dust is not the stone smoke (Cloud1) any more. The landing's review said in writing not to use that layer again. The dust is the rest of the same pro original, DustBlast, edited.
- Every dust cloud sits high enough for its size that it cannot cut the floor in a straight line.
- The wake is a second flat trail with a smoke texture, not seventeen camera-facing clouds.
- The rays are spread evenly round the circle on purpose, and a wall bounce is told apart from a turn on every screen.

## 1. Why the last one failed as a whole, and what is different now

### The three restart lines

The agreed push-dash plan records why each look failed as a whole (section "Restart of all six", 2026-12-11):

- Floor streak: "plain trails with no texture, hung on the legs and turned to face the camera, built without a reference, so they drew two solid white planks that bent with the stride."
- Kick-off dust: "a stock slam layer reused for a different event from a misread reference, so it threw grey flakes upward instead of kicking dust back along the floor where it hangs."
- Turn burst: "it copied the dash's white ring to every bend, which no reference shows."

### What lay underneath

The first cause is that nothing was studied for how it is caused. The kick-off and the turn were drawn from mI8kcuIM4zA 1:00.1-1:02.4. Frame by frame, the white hoop there is the ring of a blue blast fired at the runner from behind. Its ring is coaxial with the beam at 1:00.267 and 1:00.633. The white cloud behind him at 1:01.25-1:01.6 is those blasts exploding near him. Neither is his own movement effect. The floor streak had no reference at all.

The second cause is that stock parts stood in for the reference's ingredients. At a push, FxController:PropelGust (src/client/Controllers/FxController.luau line 113) asked StepBurstFx for its heavy layer. That layer is made for slams: "UpLines" (PfStreak, thrown straight up at 25 to 55 studs/s) and "RisingWisps" (WispTornGrey, rising at 10 to 18). The streak was AirFx.ribbon on each leg (lines 114 to 122): a Trail with no texture, turned to face the camera, so each one drew a solid board that bent with the stride. The turn played AirFx.boom (the dash's own band ring) and StepBurstFx's light ring at every bend.

The third cause is new, found in this planning round. The turn burst was never filmed (push-dash-plan line 340), and with today's numbers it cannot fire from steering at all. AnimController's watchTurn (src/client/Controllers/AnimController.luau lines 711 to 743) fires when the heading turns 30 degrees within 0.25 s at 90 studs/s or faster. But a push carries the body at a turn rate of 125 degrees a second at 100 studs/s and above (CombatConfig.Movement.TurnRateHighSpeed). That is on purpose: the agreed plan says "a heavy body doesn't turn on the spot". I ran the push and watchTurn's rule through a copy of the movement maths at 60 and 18 frames a second (turn_sim.py). A running push with A or D held hard from its first frame turns at most 26.9 degrees before it falls under 90 studs/s at 0.25 s. A standing push turns 7.9 degrees before it falls under 90 at 0.1 s. Neither reaches 30. So the only things that could set it off are a wall bounce or a knock, which are exactly the wrong moments.

The fourth cause is in the dust itself, and the hard landing already showed it twice. The landing's review (push-dash-plan lines 321 to 330) found that a dozen or two large camera-facing smoke sprites thrown from random points at floor level make separate clumps with bare floor between them, a lopsided spread, ruler-straight seams where the sprites cut into the floor, and clouds a body height tall. It said the next plan must set the structure on purpose, overlap enough to merge, keep every puff clear of the floor, let fades show, use one reference, and start from the DustBlast original as a whole, "not from the Cloud1 layer, which KitFx already records rising into curls and reading tan under any tint". The rebuild draft for this piece still used Cloud1 (as PackFx's "StoneSmoke") for all three dusts, set big clouds only 0.4 to 0.8 studs off the floor, threw the turn dust from an upright cylinder whose flat caps would also throw dust up and down, and left the ray directions random.

### What is different now

- Each look has one reference, studied frame by frame, with the blast removed and the runner named correctly.
- The line is ONE textured Trail lying flat on the floor under the middle of the body. It never faces the camera and never hangs on a leg. Its width follows the body's speed, and its age tapers it.
- The kick-off is DustBlast's own smoke, minus Cloud1, kicked back low along the floor in a narrow fan from the heel. Each cloud sits high enough for its size.
- The turn has no band and no shockwave. Dust is thrown flat round the feet (DustBlast's own flat spread, scaled down), with 3 to 5 thin rays at evenly spaced angles. A wall bounce is detected on every screen and plays nothing.
- The turn's trigger can fire, if the owner agrees to one number (question 1).
- Each look has its own switch in MoveFxConfig. None depends on CombatConfig.Dash.MoveFxOn or on each other.
- One Studio visit, on an R6 body (the play test used an R15 test body). It measures what we do not know first, then films each look alone and all together, at real speed, from the game camera, an onlooker camera and a high camera that matches the references.

## 2. The references, beat by beat

Both videos were sent by the owner on 2026-12-07. They are in the VFX Reference Library under "ANIME EXAGGERATED FEEL" (IQxr7-rXtUk) and "MOVEMENT AFTERMATH" (mI8kcuIM4zA). The grid on every sheet is 50 px on an 854 x 480 frame. Our body is R6, 5 studs tall: one body height (bh) is 5 studs.

### 2.1 Kick-off dust: mI8kcuIM4zA (Jujutsu Kaisen S3E12 part 2), 0:59.6-1:00.8

What the frames show (mI8k_0602_grid.jpg, 30 fps, 1:00.200 to 1:00.367; the run-up on mI8k_0594_10fps.jpg and mI8k_0595_15fps_crop.jpg):

- A man in a black coat with a fur collar runs along a dark stone ramp. His rear foot is planted at the bottom left of his body.
- 1:00.200, the first frame of the sheet: a pale grey wedge already lies on the ramp's surface behind the planted foot, pointing away from him along the surface. So it was born between 1:00.167 and 1:00.200.
- 1:00.233 and 1:00.267: the wedge is clearest. It is about 145 px long along the surface. It is narrow where it leaves the foot (10 to 15 px) and about 50 to 60 px deep at its torn, jagged far end. He is about 285 px from the top of his hair to the planted foot in this crouched stride.
- 1:00.300: the wedge has broken into separate torn flakes. They stay on the surface where the wedge was.
- 1:00.333 and 1:00.367: a few paler flakes remain. The earlier study saw it gone about 0.25 s after it appeared.
- A new footfall comes about every 0.27 s (the earlier 10 and 15 fps sheets).
- Not part of the dust: the white hoop and blue beam from 1:00.267 on (a blast fired at him); the beige streak lines along the ramp (the ramp's own markings smeared by the camera's pan); thin white wind lines and flecks near the ramp's edge.

Measured: the wedge is about half his crouched height long. A standing body is a little taller than a crouched one, so it is 0.45 to 0.5 bh. The earlier study measured 0.55 to 0.65 bh. I take 0.5 to 0.6 bh: 2.5 to 3 studs. Its far end is about 0.2 bh deep (1 stud). Nothing in it rises above shin height.

My reading: a planted foot drives and throws loose surface dust back along the surface. It goes low, in a wedge that opens with distance. It is drawn flat and opaque, in anime style. It is a footfall, not a dash.

What is taken: the direction (back along the floor, against the push); the shape (narrow at the foot, opening to a torn far end); the height (low, nothing above the shin while it reads); the beat (born on the drive frame, clearest for about 0.1 s, then breaking up where it lies).

What is scaled or changed, and why:

- Length. The lightest push gets the reference's own length: 3 studs back from the heel. The heaviest gets a third more: 4 studs. A dash shove is stronger than a footfall, and a third is a step, not an extreme.
- Style. Realistic smoke, not flat anime shapes. The owner, 2026-12-06, on the cartoon puffs: abandon the cartoon style for something more realistic, clouds that combine.
- The hang. The reference is gone by 0.25 s. Ours fades out by about 0.7 s (light) to 0.9 s (heavy). This is my reading of the reviewer's "nothing hanging" and of the push-dash plan's aim of dust that hangs. It is one value at each end (owner question 7).
- Once per push, not once per stride.

### 2.2 Floor line and wake: IQxr7-rXtUk (Solo Leveling, Jinwoo vs Igris), 3:32.08-3:34.18

The runner is Jinwoo, the cyan-outlined figure. Igris is the red figure who stands. The owner's library row calls this section "Igris 3:29-3:43, THE BEST DASH" after the video, not after the runner.

What the frames show:

- ig_2121_grid.jpg, 3:32.080 to 3:32.330, a wide shot from a high camera that pans a little between frames.
  - 3:32.080: Jinwoo runs low. A bright cyan line with a whiter core runs from his feet back along the floor and out of the frame.
  - 3:32.163: he passes right beside Igris. The line is one long smooth arc across about 600 px of floor, along his curved path. Nearest the camera it is 25 to 30 px thick. It narrows to 10 to 15 px where it meets his feet, which are further from the camera. Igris is about 95 px tall.
  - 3:32.247: Jinwoo has left the frame on the right. The line crosses the whole frame. It is 20 to 25 px thick at its newer, right end and thins to a point at its older, left end.
  - 3:32.330: the line has broken into separate long dashes with gaps, oldest part first. That is about 0.25 s after its first part was laid.
- ig_21275_grid.jpg, 3:32.750 to 3:33.125: the line is gone. Along the same path lies a faint, soft, see-through pale grey-blue band, 20 to 25 px wide (about a quarter of Igris's height). At 3:33.000 it breaks into soft wisps. At 3:33.125 only a few wisps are left, and Jinwoo re-enters at the bottom right with a new line.
- ig_2138_grid.jpg, 3:33.800 to 3:34.175, a second pass on a curve. At 3:33.800 the line starts at his feet as he enters. At 3:33.925 it is a long arc, widest at the runner (25 to 30 px) and thinning to a hairline at its old end. Its core is white, its edges cyan and a little ragged. At 3:34.050 it is still bright. At 3:34.175 its old half is broken into thin dashes and a faint pale smear: the wake starting.
- The earlier 12 and 24 fps sheets of the hook (3:33.83-3:34.0) and the hairpin (3:35.17-3:35.25): the line bends with the path and kinks at the hairpin. Nothing else appears at the bend in the wide shot.

Measured: the camera is high, so I checked the foreshortening both ways. In the 3:32 shot the line runs across the view. Its width is then foreshortened about as much as Igris's height, so the ratio holds: 20 to 30 px against 95 px, 0.2 to 0.3 bh. In the 3:33.9 shot the line runs into the view. Its width is then not foreshortened, but Igris's height is (by about 0.7 for a camera about 45 degrees down, my estimate), so the true ratio is 0.19 to 0.22 bh. I take 0.24 bh: 1.2 studs at the line's widest, give or take 30 %. Each stretch is bright for 0.2 to 0.25 s, breaks up at 0.25 to 0.35 s and is gone by about 0.5 s. The wake shows from about 0.55 s to about 1.05 s after the pass. At least 5 to 8 bh of line are visible at once.

My reading: the line is the runner's own energy drawn on the floor. It marks exactly where his feet passed, in his aura colour. The wake is dust the pass raised, seen once the glow has died.

What is taken: one thin bright line lying on the floor along the exact path. It is widest just behind the runner and a hairline at its old end. It is bright for about 0.2 s and gone by about 0.45 s. It bends with every turn. Then a faint, soft grey wake shows along the same path from about 0.45 s to about 1.15 s and breaks into wisps.

What is changed, and why:

- Colour. White, not cyan. The owner's ruling of 2026-12-06 (quoted in src/client/Fx/DashFx and DashDetailFx): "shockwaves should always be the same color, white. what seperates each dash should not be recoloring the shockwaves but by different colored additional effects like sparks, dust, anything detail". The line is not a shockwave, so this is owner question 2.
- Width also follows speed. The reference runs at a steady speed; our push dies away. So our line is widest where the push was fastest and tapers into the feet as the push ends. In the first 0.2 s, while the push is near its top, its shape matches the reference's.
- The break into dashes is not copied. A Trail fades as one strip. Breaking it into dashes needs a texture whose gaps would slide along the line. Ours fades from its old end instead. If the owner wants the dashes, that is a separate second attempt.

### 2.3 Turn burst: IQxr7-rXtUk 3:35.400-3:35.650

What the frames show (ig_2154_grid.jpg, 12 fps, a close top-down shot just after the hairpin; the camera itself zooms and turns):

- 3:35.400: everything is smeared by camera motion. There is a bright pale flash at the top, thin cyan-white rays out from the middle, and pale grey dust shapes round the body.
- 3:35.483: Jinwoo is seen from above, crouched and leaning, arms out, about 150 to 170 px from head to foot. A ragged ring of pale grey dust surrounds him, about 340 px across: irregular blobs with darker gaps, lying round his feet. One long bright ray goes right, from his hand past the frame edge (at least 350 px) and widening outward. One thin ray goes down-left, and there is one short one.
- 3:35.567: the ring is smaller in frame, because the camera moves in. One long thin cyan ray goes up-left, one short one right.
- 3:35.650: the camera is close on his face. A big pale crescent swoosh is painted in camera space, with one thin ray on the right.

Measured: the ring is about 2.3 of his apparent length across. Seen from above while he leans, he looks shorter than his standing height, so the true ratio is smaller. My estimate is 1.5 to 2 bh. There are 2 or 3 rays at a time. Each is at least 2 of his apparent lengths, bright for about 0.15 s and dim by about 0.19 s.

My reading: the wide shot of the same hairpin (3:35.17-3:35.25) shows nothing at the bend. So the burst is how the close shot shows the push out of the turn. Keep it, and keep it modest.

What is taken: dust thrown flat out round the feet into a ragged ring that hangs; 3 to 5 thin bright rays from the feet along the floor; the rays gone in about 0.15 s and the dust in about 1 s.

What is changed: the ring is 1.5 bh across for the lightest turn and 2.1 bh for the heaviest, not 2.3. The rays sit at ankle height, along the floor. From above, the reference cannot show their height, and ankle height keeps them from reading as an M1 hit, whose rays fly at the torso. The rays are white (owner question 2). Not taken: the dark radial lines and the crescent swoosh (camera work) and the flash at 3:35.400.

### 2.4 Looked at and not used

- mI8kcuIM4zA 1:00.1-1:02.4: the blast fired at the runner (section 1).
- IQxr7-rXtUk 3:29-3:30, Jinwoo's start: loaded feet, then a camera smear. No floor dust, so not used for the kick-off.
- Dbm6SBghSTk 0:06.2-0:07.08: a macro shot of a shoe with the floor erupting into dark slabs for 0.17 s. No body to measure against, and breaking the floor on every dash (cooldown 1.8 s) would be an extreme. It stays a candidate if the owner ever wants the floor to break.
- kJpq9lsldUk 0:39.4-0:40.6: dark cubes hanging after a body has gone. A magic-rock look, not dust.
- Our own films: work/push-dash-films/sheet-1-push-dash-and-wall-push-off.jpg (the boom ring at the kick-off, then the two white planks, 3.25 to 3.5 s) and close/heavy_quad.jpg (the landing's stone smoke: head-high clouds and straight cuts where they meet the floor). These show what to avoid.

## 3. The effect, beat by beat

### What all three share

The body is R6: 5 studs tall, legs 1 stud wide, the root's middle 3 studs above the soles. The push numbers are the agreed ones (CombatConfig.Dash): from a run at 50 the push rises to 130 studs/s over 0.05 s; from rest it rises to 100. Then the drag takes it back to a run.

The push's fast part is defined in CombatConfig as the time until the speed falls to Dash.PushFastShare times Movement.RunSpeed: 1.5 x 50 = 75 studs/s. Its comment says it is "for the dash punch, the endlag and the effects". So the line draws for exactly the fast part, and this plan calls 75 "the fast floor". Simulated at 240 steps a second (dist_sim.py): a running push stays in its fast part for 0.39 s and covers about 38 studs (7.5 bh). A standing push stays 0.24 s and covers about 19 studs (4 bh). A running push is above 100 studs/s for its first 0.2 s.

The default game camera sits about 12.5 studs behind the body and about 13 degrees down (measured from the horizon on sheet-1). Onlookers are other players' own third-person cameras, usually 15 to 40 studs away and a few studs up.

How each look grows (Core/MoveFxScale, the owner's rule that movement effects scale with speed and power):

- The kick-off grows with the push's power: the speed it added. That is between(added, 20, 100): 1 for a standing push (adds 100), 0.75 for a push from a run (adds 80), 0.13 for a push from 100 (adds 30).
- The line's width follows the body's speed at each moment: between(speed, 75, 130).
- The turn grows with the body's speed at the turn: between(speed, TurnBurstSpeed, 110).

So each channel tells one thing. The dust says how hard the foot drove. The line says how fast the body goes.

### 3.1 The kick-off dust

- 0 s, the frame the push goes in. Soft, pale grey smoke leaves the floor just behind the heel: 0.8 studs behind the root's middle, from a point 0.7 studs up (the height the floor-seam rule gives; the board in section 7 sets the final value). It goes back, against the push, in a narrow fan 20 degrees wide (10 each side) and from level to 12 degrees up. Nothing goes down into the floor and nothing goes up.
- 0 to 0.1 s. The fan opens into a wedge, narrow at the heel. By 0.1 s it reaches about 2 studs back.
- 0.1 to 0.25 s. It reaches its length: 3 studs back from the heel for the lightest push and 4 for the heaviest. At its far end it is 1.5 studs wide (light) to 2 studs (heavy) and 1 to 1.4 studs tall. The clouds overlap into one merged patch, denser in the middle and see-through at the edges. This is the moment to compare with the reference's 1:00.233 to 1:00.267.
- 0.25 s to the end. It stops moving out. The clouds keep growing a little and lift about 0.3 studs as they grow, so their bottoms stay clear of the floor. They thin, break into soft wisps and fade. All of it is gone by about 0.7 s (light) to 0.9 s (heavy).
- Colour: pale neutral grey (205, 203, 199), the owner's corrected stone-dust grey. Never white, and nothing glows.
- Transparency: the original artist's curve, 0.6 at birth rising to 1. Where clouds overlap, the middle reads about 0.8 opaque while it reads (my estimate).

What the dasher sees: the dust between them and their body, low in the lower third of the screen, for about 0.1 s. Then it slides under the bottom edge as the camera follows. It never covers the body. The camera's sight line to the shins passes about 3 studs above the floor 4 studs behind the body, and the dust stays under 1.5 studs.

What onlookers see: the whole wedge kicked back from the heel, hanging behind the start for most of a second.

### 3.2 The line

- 0 s. The line starts at the floor under the middle of the body on the push's own frame, not a frame later. (At Studio's frame rates a body can be 5 studs on by its first frame; the Frost slide lost 16.5 studs of trail that way.) Its width comes from speed: nothing below 75 studs/s, 0.8 studs at 100, 1.2 studs at 130. The formula is 1.2 x the square root of the speed's share between 75 and 130. So it starts as a point.
- 0.02 to 0.05 s. As the push goes in, it widens to full width within about 2 studs.
- 0.05 to 0.2 s. Top speed. A bright white line, 1.2 studs wide, lies on the floor between the feet and runs back along the path. By age, each stretch is 0.7 of its width at the heels, full width about 0.07 s behind (5 to 9 studs back) and 0.3 of its width at its old end. Each stretch is brightest when laid (transparency 0.15) and stays bright for about 0.2 s (0.3).
- 0.2 s to the end of the fast part (0.39 s running, 0.24 s standing). The push dies, the newest stretches come out narrower, and the line tapers into the feet. It stops when the body falls under 75 studs/s. A running push leaves about 38 studs of line (7.5 bh), a standing push about 19 (4 bh).
- Each stretch fades out between 0.2 and 0.45 s after it was laid. The whole line is gone about 0.45 s after the fast part ends.
- It bends with every steer, kinks at a wall bounce and follows slopes. It never stands up and never faces the camera.

What the dasher sees: the line running out from under their own feet to the bottom of the screen for the whole fast part.

What onlookers see: the whole line drawn along the path, then dying from its old end.

### 3.3 The wake

- It is laid with the line, along the same path, but each stretch is invisible for its first 0.4 s.
- From about 0.45 s after the body passed a spot until about 1.15 s, a faint, soft, pale grey band lies along the path. It is 1.0 to 1.4 studs wide, wider where the body was faster. At its strongest it is about a quarter opaque. It widens a little and breaks into wisps as it fades.

The dasher never sees it: they are 40 studs on by then. Onlookers see where the dash went for about a second.

### 3.4 The turn burst

When it plays: on the frame a push turns sharply. That is 30 degrees within 0.25 s at TurnBurstSpeed or faster, within 1 s of a push starting. It does not play when a wall lies just ahead along the old heading: that is a bounce, not a turn.

With the owner's yes to question 1 (TurnBurstSpeed 75), a hard A or D held from the start of a running push sets it off at about 0.27 s, at about 89 studs/s and 31 degrees. A standing push sets it off at about 0.18 s, at about 81 studs/s. Gentle steering does not. Without the change, it never plays.

Where: on the floor under the body at that frame. It stays there while the body runs on, and the line runs through it with its bend.

- 0 s. Three (light) to five (heavy) thin white rays shoot out from the feet along the floor, at ankle height (0.45 studs). They are spread evenly round the circle, and each burst is turned a different way. Each is about 8 studs long as it leaves (1.6 bh), 10 at the heaviest. At the same moment soft pale grey dust is thrown flat out from the feet in every direction.
- 0 to 0.14 s. The rays fly 3 to 4 studs out, shrink to a quarter of their length and are gone by 0.14 s. They reach past the dust ring.
- 0 to 0.3 s. The dust spreads flat into a ragged ring: 7.5 studs across (1.5 bh) for the lightest turn and 10.5 (2.1 bh) for the heaviest. It stays low: clouds 1 to 1.4 studs tall.
- 0.3 s to the end. It stops, hangs, merges, lifts a little as it grows and fades. It is gone by about 0.85 s (light) to 1.05 s (heavy).
- No band, no shockwave, no ring mesh.

Because the trigger fires as soon as 30 degrees is crossed, the turn is almost always near the light end. A running push's turn comes out at about 0.4 of the way, a standing push's at about 0.2.

What the dasher sees: the rays and the start of the ring round their own feet. Then the spot slides to the side and under the camera within about 0.2 s.

What onlookers see: the full ring at the bend for about a second, with the line bending through it.

### 3.5 The whole push together

A running push with a hard steer from the start, the trigger at 75:

| Time | What shows |
|---|---|
| 0 s | Kept from today: the white dash shockwave (AirFx.boom), StepBurstFx's light ring and crescents, DashFx's after-images and wind lines, DashDetailFx (no kit has a set yet), the sounds. New: the kick-off dust; the line starts. |
| 0.05 s | Top speed, 130. The line is full width. |
| 0.1 s | The camera passes over the kick-off spot. |
| 0.2 s | Speed 100. |
| 0.27 s | The turn burst, at about 89 studs/s. |
| 0.39 s | Speed 75: the fast part ends and the line stops. |
| 0.45 to 1.55 s | The wake shows behind, stretch by stretch. |
| about 0.85 s | The line is gone. |
| about 0.9 s | The kick-off dust is gone. |
| about 1.1 s | The turn dust is gone. |

## 4. Every layer

### Facts checked in the files, used by several layers

- A particle is drawn twice its Size across (src/client/Fx/FxKit.luau, measured in Play earlier). How much of that square a soft smoke texture fills is not known for these textures. The board measures it.
- Floor-seam rule (vault checklist, 2026-12-07): a camera-facing puff whose middle sits at height h keeps its bottom edge above the floor only while h is at least half its visible height times the cosine of the camera's pitch. For our 13-degree camera, h must be at least 0.49 of the visible height. Puffs must rise with their size, not sink.
- The DustBlast original's smoke, under its attachment named "Smoke" (dump: C:\Users\spicy\AppData\Local\Temp\claude\s\394158105444\scratchpad\dustblast_dump.txt). Every layer comes in copies with different colours or lighting. All throw at 50 to 120 studs/s, in a flat 360-degree fan (EmissionDirection Left with SpreadAngle 10 or 50 by 360), with Drag 8, a life of 1 to 1.5 s, transparency starting at 0.6 and rising, Squash about +0.2, LightEmission 0.2 to 0.55 and Rotation -360 to 360. The camera-facing copies fall at 10 studs/s per second; the flat ones do not. The layers:
  - "Style Smoke 25", texture 98047670375459, a 4x4 flipbook, 4 copies (2 camera-facing, 2 facing their motion), 3 particles each, Size 5 (envelope 2).
  - "Stylized Smoke33 fading", texture 11827618350, 4x4, 4 copies, 3 each, Size 5.
  - "2x2 Smoke Grey", texture 13975873083, 2x2, 2 copies, 5 each, Size 7, spread 50.
  - "Grey Smoke 13", texture 112656826514756, 4x4, 2 copies, 3 each, Size 7.
  - "Realistic Smoke with circle specs", texture 81580024241252, a still, 2 copies, 5 each, Size 11, spread 50.
  - "Cloud1", texture 94705242050106, a still, 2 copies, 5 each, Size 7, spread 50. This is PackFx's "StoneSmoke". It is DROPPED (KitFx lines 607 to 609 and the landing's review).
  - The five layers kept give 50 particles at the artist's own counts.
- Not used from DustBlast: the same-named layers under "SmokeSide" (upright sheets 4.11 studs up), "Grains" (Multiple Specs 17) and "Wind" (the flat blast rings, which open to 25 to 35 studs: a shockwave ring, which no reference here shows).
- PackFx's keep and drop match emitter names only (src/client/Fx/Pack/PackFx.luau lines 316 to 336). Two of the kept names also exist under "SmokeSide". So the builder filters by the parent attachment's name too.
- PackFx's dressing scales Size, Speed and Acceleration with Model:ScaleTo (WhiteFog's note: grown 2.25 times, it flew 10 studs, so speed scales), and multiplies ZOffset itself.
- Nobody plays PackFx "DustBlast" as a whole today. Only "StoneSmoke" is used (the Bruiser's Quake and Tackle drive-off in KitFx, and the landing, which is switched off). So this piece's dust is not shared with another piece.

### Layer 1: the kick-off dust

Source. A new PackFx entry, "DashFloorDust": file "DustBlast", the five kept layers under "Smoke" (all copies), glow 0. The colour is set by PushFloorFx from the config. The builder may pick a subset after board B1 (section 7) if one layer clearly stands tall or reads tan.

Rig. Six rigs, used in turn. Each is an invisible anchored part (a 0.2-stud cube; CanCollide, CanQuery and CanTouch false; CastShadow false; Transparency 1; parked at y -1000) with one Attachment. The attachment holds the dressed emitters, moved over from a copy made at scale 0.2. Each emitter's base Size, Speed and Lifetime are stored when the rig is made, so every play scales from the base and never compounds. A rig is busy until its longest life has passed. If all six are busy, the kick-off is skipped (cosmetic).

Placement, per play. at = floor + (0, KickDustLift 0.7, 0) - way x KickDustBack 0.8. The rig's CFrame is CFrame.lookAt(at, at + way) turned 6 degrees about its right axis, so that the fan, which goes BACK, points from level to 12 degrees up. Which sign of the 6 lifts the backward fan is checked with one particle on the board.

Properties, on every kept emitter, per play:

- EmissionDirection: Back, against the push.
- SpreadAngle: 10 degrees horizontally and 6 vertically. Which of SpreadAngle's X and Y is horizontal for a Back emitter is measured on the board (M3). The fan is 20 degrees wide and 12 tall.
- Size: the artist's keypoints times (KickDustScale / 0.2), the scale running from 0.2 (light) to 0.25 (heavy). That gives Size about 1 to 1.25 for the Size-5 layers. The Size-11 layer gets a further 0.6. The aim: at full growth no visible cloud is wider than 2 studs or taller than 1.4. If a layer cannot meet it at this scale, it gets its own size factor or is left out. That is decided on the board.
- Squash: -0.3 instead of the artist's +0.2, so the clouds are a little wider than tall. The real width and height are measured on the board (M2).
- Speed: the artist's 50 to 120, times the scale, times KickDustSpeedLight/Heavy (start 1): 10 to 24 studs/s light, 12.5 to 30 heavy. Target: the farthest cloud stops 3 studs (light) and 4 studs (heavy) behind the heel. If Drag halves the speed every 1/Drag s, a cloud thrown at 24 with Drag 8 stops 4.3 studs out. If it is e to the power -Drag x t, 3.0. The board measures it (M1), then the builder sets the two speed factors.
- Drag: the artist's 8.
- Acceleration: (0, KickDustRise 1, 0) on every copy. This replaces the artist's fall of 10, which would sink clouds into the floor. They rise about 0.3 studs over their life, as they grow.
- Lifetime: the artist's 1 to 1.5 s times KickDustLifeLight 0.45 (0.45 to 0.68 s) or KickDustLifeHeavy 0.6 (0.6 to 0.9 s).
- Transparency: the artist's curve, 0.6 rising to 1. If the board shows it too faint at this size, KickDustOpacity (start 1) multiplies how visible it is: 4/3 is what WhiteFog used.
- Colour: MoveFxConfig.DashDustRGB, (205, 203, 199), on every copy.
- LightEmission 0 (glow 0). LightInfluence as the artist set it, per copy (0.35 to 1).
- Rotation and RotSpeed: the artist's (any start angle, spin of 10 degrees a second either way). This randomness is on purpose: smoke has no up.
- Orientation: the artist's. The camera-facing copies stay camera-facing. The two "Style Smoke 25" copies that face their motion become upright sheets facing back along the path, the way the artist's own sheets face outward.
- Flipbooks: the artist's, OneShot. With the shorter life they play faster.
- ZOffset: the artist's, times the scale (PackFx does this).
- Count: each emitter emits max(0, round(EmitCount x share x FxKit.QUALITY)), the share running from KickDustCountLight 0.25 to KickDustCountHeavy 0.35. That is about 12 to 18 particles on a PC. Never fewer than 8 in all, so the wedge still merges on a phone.
- Rate 0, Enabled false.

Why: the artist's smoke, not empty emitters, and not the layer that curls up and reads tan. A narrow fan of many small overlapping clouds is what makes a wedge that merges (the landing's lesson: 12 to 24 large random throws make clumps). Low and rising with its size, so no straight cut on the floor. Grey and unlit, so it reads as dust, not light.

### Layer 2: the line

Source. A library Trail texture, picked on board B2 (section 7). The candidate to beat is TrailFullWind2 (VfxLibrary, id 14050906710, "BeamFull wind 2"): the owner's pick "T8 slash-blue wind" for the old dash study's wind streaks, 2026-11-27, which is taste evidence from one piece, not a rule. Tornado.luau already lays it in a Trail with TextureMode Stretch. Beside it on the board, from the VFX Studio catalogue's list (vault: 63 VFX Creation/VFX Studio Texture Sheets/list.txt): number 4028 "Trail" (6203493685, which is VfxLibrary's TrailSideways2), 3467 "GlowTrail" (16288356764), 3468 "glowing-line" (16303600564), 2849 "wind-trail" (12823611043) and 1642 "Trail" (10528782340). Those names are poor, so the builder also looks through the catalogue's sheets for line textures before the visit.

What the texture must show: a streak along the image's width, bright along its middle, with soft or torn edges, fading out at both ends, on a transparent ground. A black ground also works, but only as added light.

Carrier. One invisible anchored part per pushing body, "HT_StreakCarrier" (a 0.2-stud cube, the same hidden settings as the rigs). It holds four Attachments: two for the line and two for the wake. Carriers come from a free list: three made in preload, growing to twelve. A carrier goes back to the list only when its wake has faded (WakeSeconds + 0.1 s after its trails stop), so a tail is never cleared early.

Per frame (one Heartbeat runs every streak):

- Raycast 4.5 studs down from the root. The RaycastParams are made once per streak with FxKit.floorUnder's filter: every HT_Combatant body, the effect folders and HT_PushFloorFx.
- Set carrier.CFrame = CFrame.fromMatrix(hit.Position + hit.Normal x StreakLift 0.15, right, hit.Normal), where right = flatDir:Cross(hit.Normal).Unit and flatDir is the root's flat velocity, made unit. Under 1 stud/s, keep the last direction.
- Put the line's attachments at (-w/2, 0, 0) and (w/2, 0, 0), with w = StreakWidth 1.2 x sqrt(MoveFxScale.between(speed, fast floor, StreakFullSpeed 130)).

The Trail:

- Attachment0 and Attachment1: the line's pair.
- FaceCamera: false. It must stay false: true is what stood the old ribbons up like boards.
- TextureMode: Stretch, so the texture's own fading ends taper both ends of the line.
- Lifetime: StreakSeconds 0.45 x FxKit.slowness().
- MinLength 0.05; MaxLength 0.
- Color: white.
- LightEmission: StreakLight 0.6. LightInfluence 0. Brightness: StreakBrightness 2.5. Both are set by eye on the board, on the grey test floor and the arena floor.
- Transparency: (0, 0.15), (0.45, 0.3), (0.75, 0.65), (1, 1).
- WidthScale: (0, 0.7), (0.15, 1), (1, 0.3).
- Enabled: false until the streak starts.

Starting: place the carrier at the floor under the root on the push's own frame, call Trail:Clear(), then set Enabled = true in the same frame. Then no first segment can join an old spot.

Stopping: set Enabled = false when the speed has reached the fast floor and falls back below it; or when 0.25 s (StreakWaitSeconds) pass without it ever reaching it; or after StreakMaxSeconds 0.9; or when no floor is found within 4.5 studs; or when the root leaves the workspace. A new push by the same body ends the old streak first (its tail fades) and takes a fresh carrier.

Why: flat on the floor, like the reference. One line under the middle of the body, never on a leg, so the stride cannot bend it. A texture, so its edges are torn and its ends fade. White, like the rest of the dash's shared look. Width from speed (the movement-effects rule) and from age (the reference).

### Layer 3: the wake

Source. A smoke-trail texture from the catalogue, picked on board B3: number 1990 "Tx_SmokeTrail_06" (115544666170781), 3464 "Tx_SmokeTrail_02" (16114023603), 3387 "Smoke_Trail_04_centerfade" (15488087736), 3388 "SmokeTrail11" (15488087891) and 4020 "smoke_trail" (6045867277), plus any better one the builder finds on the sheets. What it must show: soft, torn, see-through smoke along the image's width that breaks into wisps, on a transparent ground, with no glow.

On the same carrier, its own attachment pair at (-v/2, -0.05, 0) and (v/2, -0.05, 0), so it lies 0.1 studs above the floor, just under the line. v = WakeWidth 1.4 x (0.7 + 0.3 x the line's speed share at that moment), so 1.0 to 1.4 studs.

The Trail:

- FaceCamera false.
- TextureMode: Static, so the smoke pattern stays where it was laid on the floor while the body runs on. Board B3 checks it against Wrap (M5).
- TextureLength: WakeTextureLength 6 studs.
- Lifetime: WakeSeconds 1.15 x FxKit.slowness().
- Color: DashDustRGB. LightEmission 0. LightInfluence 1, so it is lit and shaded like the floor. Brightness 1.
- Transparency: (0, 1), (0.35, 1), (0.42, 0.72), (0.7, 0.8), (1, 1). It is hidden for its first 0.4 s, at most 28 % visible, then fades out.
- WidthScale: (0, 1), (0.6, 1.1), (1, 0.6).
- It starts and stops with the line.

Why: a flat trail cannot cut the floor in a straight line, cannot clump and needs no host parts. It appears only after the line has died, which is the reference's beat. It is faint, which is the owner's taste for a ground mist beside a trail ("Faint wisp", the Frost slide, one piece, taste evidence). If it reads as a second plank from the onlooker camera, the fallback is a cloud wake (one small cloud every 2 studs, each released at its own point along the path from several host parts in turn, the Frost slide's method, with the seam rule). That would be a second attempt, not part of this build.

### Layer 4: the turn dust ring

Source. The same DashFloorDust emitters as layer 1. That is on purpose: the dash's floor dust is one material. Here they keep the artist's own flat spread: EmissionDirection Left with the 360-degree fan. The one change is that the vertical spread is cut to 10 on every copy; at 50, half of those layers' dust would go into the floor.

Rig. Four rigs, made like layer 1's. Each play places one upright at floor + (0, TurnDustLift 0.7, 0) and turns it by a random yaw. The 360-degree fan is already random; the yaw keeps two bursts from lining up.

Properties, per play:

- Size: the artist's times (TurnDustScale / 0.2), from 0.2 (light) to 0.27 (heavy). The same 2 by 1.4 stud cap per cloud as layer 1. The Size-11 layer takes the same extra factor.
- Speed: scaled the same way, times TurnDustSpeedLight/Heavy (start 1). Set from the board's drag measurement so that the ring is 7.5 studs across (light) and 10.5 (heavy), clouds included.
- Drag 8. Acceleration (0, 1, 0). Squash -0.3.
- Lifetime: the artist's times TurnDustLifeLight 0.55 (0.55 to 0.83 s) or TurnDustLifeHeavy 0.7 (0.7 to 1.05 s).
- Transparency: the artist's. Colour: DashDustRGB. LightEmission 0.
- Count: each emitter emits round(EmitCount x share x FxKit.QUALITY), the share running from TurnDustCountLight 0.5 to TurnDustCountHeavy 0.8. That is 25 to 40 particles on a PC, never fewer than 15.

Evenness: the board looks from above at ten bursts. No gap may be wider than about 60 degrees in any of them. If gaps show, the count goes up, not the size. The landing's lesson is that a ring must be even all the way round, and its pro original makes it so by numbers.

Why: the artist's own flat ring of smoke, scaled down. It is the reference's ragged ring round the feet, made the way a pro makes it, and low and clear of the floor.

### Layer 5: the turn rays

Source. A library line texture, picked on board B4. The candidate to beat is PfStreak (VfxLibrary, id 7994629137, "one thin streak"). It is already the line texture of the dash's own shockwave (AirFx, Tex.Streak), so it keeps the rays in the dash's family. Beside it: CapsuleStreak (133347955337048, 4x5 flipbook, the M1 hits' impact rays in KitM1Sets), and from the catalogue 3468 "glowing-line" (16303600564) and 3211 "flare-line" (14128173698). What it must show: one thin, sharp line with a bright core and tapered ends. On the kick hit the owner said sparks must be thin and sharp, never "pills" (one piece, taste evidence).

Rig. Four rigs. Each is a hidden part with six Attachments at yaw 0, 60, 120, 180, 240 and 300 degrees, each with a small fixed offset (+7, -11, +4, -6, +12 and -3 degrees), so the spread is even but not mechanical. Each attachment's LookVector points outward and level. Each holds one emitter, EmissionDirection Front. Per burst the part is placed once, at floor + (0, TurnRayLift 0.45, 0), and turned by a random yaw. Then 3, 4 or 5 slots fire, by share: three fire slots 1, 3 and 5; four fire slots 1, 2, 4 and 5; five fire all but one, chosen at random. Each fires Emit(1). No part moves twice in a frame (the Frost slide's lesson).

The emitter:

- Orientation: VelocityParallel, so a ray lies along its flight and still faces the camera.
- SpreadAngle (2, 2).
- Speed 50 to 75. Drag 20.
- Lifetime 0.1 to 0.14 s. TimeScale 1 / FxKit.slowness().
- Size: (0, r), (1, 0.25 r), with r from TurnRaySizeLight 0.8 to TurnRaySizeHeavy 1.0. From the M1 rays (size 0.4 with squash 3 reads about two torsos long), this gives 8 to 10 studs as it leaves. That is extrapolated, and the board measures it.
- Squash: (0, 3), (1, 2.5) for CapsuleStreak. KitM1Sets records that positive squash stretches it along its flight (measured 2026-12-03). AirFx uses negative squash to make PfStreak "tall", so the two notes disagree. The sign is measured per texture on the board (M4).
- Color white. LightEmission 1. LightInfluence 0. Brightness: TurnRayBrightness 4, set by eye (thin streaks hold 4 to 5 here without turning into a white ball).
- ZOffset 0.5. Transparency (0, 0), (0.6, 0.15), (1, 1). Rotation 0, RotSpeed 0.
- Flipbook as the texture needs it: for CapsuleStreak, Custom 4 x 5, OneShot, as M1Fx's flipbook helper does.
- Rate 0, Enabled false.

Why: the reference's thin bright rays from the feet. Evenly spread on purpose. Low along the floor so they never read as a punch hit. Short-lived, like the reference's 0.15 s.

### If a board fails

Nothing is made by script. If no library or catalogue texture passes for the line, the builder sends the owner this request:

A white-on-transparent streak for a trail lying flat on the floor. About 1024 x 128 px, one still image (no flipbook). Brightest along the middle third of its height, with soft, slightly torn top and bottom edges. Fading out over the last fifth at both the left and right ends. No black ground. It will be stretched along a Trail 1 to 1.2 studs wide and 15 to 40 studs long, and should read as a thin bright line on a grey or wooden floor in daylight.

If no wake texture passes: a pale grey smoke band on transparent, about 1024 x 256 px, one still image, see-through (no part more than 60 % opaque), with torn wispy edges and two or three gaps where it breaks apart. It is tiled every 6 studs along a flat trail 1.4 studs wide.

## 5. Body clip

None is needed for this piece. The three looks are anchored to the floor under the body and read with today's clips.

The agreed push-dash plan already owes three Blender pieces: the crouch load, the lean while carried and the foot-plant brake (push-dash-plan lines 152 to 153 and step 2 at line 192). They are made one at a time through the pipeline written up in C:\Users\spicy\AppData\Local\Temp\claude\s\394158105444\scratchpad\agents\crouch_results\research_pipeline.md, which also needs combat-study merged first. When the load clip exists, the kick-off point should move from "0.8 studs behind the root" to the planted back foot's floor point. That is one line in FxController:PushFloor.

A turn-plant pose (the outside foot planted for a frame or two as the body swings round) would make the turn burst read as caused by a foot. It is not in the agreed plan, and the owner plans the moves, so it is only a suggestion (owner question 8).

## 6. Code plan

All of it is client-side and cosmetic: no remote, no server change, and no movement number changes. The only CombatConfig edits are deleting a dead look switch, rewriting comments and, if the owner says yes to question 1, one trigger number.

### 6.0 Before any code

- Merge combat-study into claude/cooldowns (130 commits behind today) and find the line numbers again.
- In the main checkout (C:\Users\spicy\OneDrive\Documents\Haymaker Tussle), check git status for other sessions' uncommitted edits to FxController, AnimController, MoveController, PackFx and DashFx. On 2026-12-06 another session was in PackFx and AnimController. Do not build over someone else's half-done edit; ask.

### 6.1 src/shared/Core/MoveFxScale.luau

Add MoveFxScale.between(value: number, least: number, most: number): number. It returns where value sits between least (0) and most (1), clamped to 0 to 1. NaN gives 0. An empty or reversed span (most <= least) is a step: 1 if value >= most, else 0.

Add cases to tests/MoveFxScale.spec.luau in its style: the middle (between(15, 10, 20) is 0.5), below (0), above (1), NaN (0), an empty span, a reversed span, and that it never decreases as value rises. The test count goes up.

### 6.2 src/shared/Config/MoveFxConfig.luau (looks only)

Add a block headed "THE PUSH DASH ON THE FLOOR (Fx/PushFloorFx, rebuilt 2026-12-11 from mI8kcuIM4zA 0:59.6, IQxr7-rXtUk 3:32.08 and 3:35.40)", with one comment line per key. Colours are three numbers, not a Color3: tests/MoveFxScale.spec.luau requires this file under Lune, where Color3 does not exist.

| Key | Start | What it is |
|---|---|---|
| KickDustOn | 1 | the kick-off dust's switch |
| KickDustHidesPuff | 1 | a push skips DashFx's old SwirlPuff while the new dust plays (owner question 3) |
| KickDustLeastAdd, KickDustFullAdd | 20, 100 | studs/s added by the push for the lightest and heaviest dust |
| KickDustScaleLight, KickDustScaleHeavy | 0.2, 0.25 | size and throw against the artist's DustBlast |
| KickDustSpeedLight, KickDustSpeedHeavy | 1, 1 | set from the board so the far end lands 3 and 4 studs back |
| KickDustLifeLight, KickDustLifeHeavy | 0.45, 0.6 | share of the artist's 1 to 1.5 s life |
| KickDustCountLight, KickDustCountHeavy | 0.25, 0.35 | share of the artist's particle counts |
| KickDustLift, KickDustBack | 0.7, 0.8 | studs above the floor, and behind the root's middle |
| KickDustFan, KickDustTilt | 10, 6 | degrees to each side, and degrees the fan is lifted |
| KickDustRise | 1 | studs/s per second upward, so clouds rise with their size |
| KickDustOpacity | 1 | times how visible the artist's curve is |
| DashDustRGB | {205, 203, 199} | the dash's floor dust colour |
| StreakOn | 1 | the line's switch |
| StreakFullSpeed | 130 | full width at this speed (it starts at the fast floor, PushFastShare x RunSpeed) |
| StreakWidth, StreakSeconds | 1.2, 0.45 | studs at full speed; life of each stretch |
| StreakWaitSeconds, StreakMaxSeconds | 0.25, 0.9 | how long it waits for the fast floor; the most it draws |
| StreakLift, StreakLight, StreakBrightness | 0.15, 0.6, 2.5 | studs off the floor; glow; brightness |
| WakeOn | 1 | the wake's switch |
| WakeWidth, WakeSeconds, WakeTextureLength | 1.4, 1.15, 6 | studs; life; studs per tile |
| TurnBurstOn | 1 | the turn burst's switch |
| TurnFullSpeed | 110 | the heaviest turn at this speed |
| TurnAfterPushSeconds | 1 | only within this long after a push starts |
| TurnWallReach | 5 | a wall this close along the old heading means a bounce |
| TurnDustScaleLight, TurnDustScaleHeavy | 0.2, 0.27 | ring 7.5 to 10.5 studs across |
| TurnDustSpeedLight, TurnDustSpeedHeavy | 1, 1 | set from the board |
| TurnDustCountLight, TurnDustCountHeavy | 0.5, 0.8 | share of the artist's counts |
| TurnDustLifeLight, TurnDustLifeHeavy | 0.55, 0.7 | share of the artist's life |
| TurnDustLift | 0.7 | studs above the floor |
| TurnRaysLight, TurnRaysHeavy | 3, 5 | rays per burst |
| TurnRaySizeLight, TurnRaySizeHeavy | 0.8, 1.0 | ray Size as it leaves |
| TurnRayBrightness, TurnRayLift | 4, 0.45 | brightness; studs above the floor |

The textures picked on the boards go into src/shared/Config/VfxLibrary.luau as new keys, with their catalogue number and name, if they are not there already.

### 6.3 src/client/Fx/Pack/PackFx.luau

- Add the "DashFloorDust" entry: file "DustBlast", scale 1, keep the five smoke names, drop "cloud1", glow 0. Its comment names this plan and says why Cloud1 is left out.
- Add PackFx.copy(name: string): Model?. It returns an unparented clone of the dressed model, the same way play() starts. PushFloorFx uses it to build its rigs.
- Filtering to the "Smoke" attachment: either add an optional `under: string` field to the entry type (keep only emitters whose parent is named that) or do it in PushFloorFx. The builder picks; the result must be the five layers under "Smoke" and nothing from "SmokeSide".

### 6.4 New: src/client/Fx/PushFloorFx.luau

Starts with --!strict and a header in LandingFx's style. The header names each look's one reference, the textures, what was thrown away and why, and this plan.

It requires VfxLibrary, MoveFxConfig, MoveFxScale, CombatConfig (read only), FxKit, PackFx, RunService and CollectionService.

All its parts live in a workspace Folder "HT_PushFloorFx", remade if removed (LandingFx's take()). Every part is anchored, with CanCollide, CanQuery and CanTouch false, CastShadow false and Transparency 1, parked at y -1000 (LandingFx's hidden()).

Its interface:

- PushFloorFx.kickOff(floor: Vector3, way: Vector3, share: number): layer 1.
- PushFloorFx.streak(character: Model): layers 2 and 3. Keeps active[character] in a weak-keyed table: root, carrier, the two trails, the four attachments, params, startedAt, reached (has it passed the fast floor) and lastDir.
- PushFloorFx.turn(floor: Vector3, share: number): layers 4 and 5.
- PushFloorFx.preload(): makes every rig and three carriers with their textures set, so the textures load before the first push.

Rules inside:

- Pools: 6 kick-off rigs, 4 turn rigs (dust and rays together), carriers 3 growing to 12. A busy pool skips the effect; it never errors.
- One RunService.Heartbeat connection runs every streak. It connects when the first streak starts and disconnects when none is left (DashFx's pattern).
- PackFx.layer or copy may return nil: a missing layer is skipped, never an error.
- Counts use FxKit.QUALITY (0.6 on touch, half again with Full effects off).
- Trail lifetimes are multiplied by FxKit.slowness(), and each emitter's TimeScale is 1 / FxKit.slowness(), as Tornado does, so slowed study captures stay in step. Films for the owner are at real speed.
- A failed raycast or a missing root ends that streak quietly.

### 6.5 src/client/Controllers/FxController.luau

(a) Require PushFloorFx next to LandingFx (line 43). Add task.spawn(PushFloorFx.preload) next to task.spawn(LandingFx.preload) (line 1264).

(b) PropelGust (line 98):
- Line 113 becomes StepBurstFx.play(root.Position, dashSize, false, dashShow): a push no longer asks for the heavy layer.
- Delete the FloorStreak and AirFx.ribbon block (lines 114 to 122).
- Rewrite the comment at lines 109 and 110. "its dust is the heavy kind" is no longer true.
- Add an optional fifth parameter, hidePuff: boolean?, passed on to DashFx.play.
- The boom, DashFx, DashDetailFx and the sounds stay as they are.

(c) Add two weak-keyed tables, pushedAt and nothing else, and a new method FxController:PushFloor(character: Model, way: Vector3, added: number?):
- Find the root. Flatten way; if it is under 0.01, use the root's flat LookVector.
- Set pushedAt[character] = os.clock().
- If KickDustOn >= 0.5 and FxKit.floorUnder(root.Position, 7, {character}) finds a floor: PushFloorFx.kickOff(floor, way, MoveFxScale.between(added or CombatConfig.Dash.Push, KickDustLeastAdd, KickDustFullAdd)).
- If StreakOn >= 0.5: PushFloorFx.streak(character). The wake goes with the streak when WakeOn >= 0.5.

(d) Replace TurnBurst(character, way) (line 531) with TurnBurst(character: Model, degrees: number, oldWay: Vector3):
- Return unless TurnBurstOn >= 0.5 and os.clock() - (pushedAt[character] or -math.huge) <= TurnAfterPushSeconds.
- floor = FxKit.floorUnder(root.Position, 4.5, {character}); return if nil.
- The wall test: raycast from the root along the flat oldWay for TurnWallReach (5 studs), with the floor filter. If it hits a surface whose normal is within 45 degrees of level (abs(normal.Y) < 0.7), it was a bounce: return. This runs on every client, so onlookers see no turn burst at a bounce either.
- share = MoveFxScale.between(flat speed, CombatConfig.Dash.TurnBurstSpeed, TurnFullSpeed). degrees is kept for the debug trace only: the trigger always fires at about 30, so it cannot grade the size.
- PushFloorFx.turn(floor, share).
- AirFx.boom and StepBurstFx are no longer called here, and moveFxOn() no longer gates it.

(e) Rewrite moveFxOn's comment (line 93): it now gates only the wall push-off, the wall stick and the hard landing.

### 6.6 src/client/Fx/DashFx.luau

DashFx.play(character, seconds, power, noDust: boolean?) (line 511). When noDust is true, it skips its one SwirlPuff (lines 538 and 539). Nothing else in DashFx changes.

### 6.7 src/client/Controllers/MoveController.luau

(a) The push path. In dashStarted (line 244) pass hidePuff = (push ~= nil and KickDustOn and KickDustHidesPuff are on) to PropelGust. Right after send("move", "dash", dir) at line 348, add task.spawn(function() fx:PushFloor(character, dir, to - from) end). It goes after the send and in its own thread, so a cosmetic error can never stop the dash reaching the server.

(b) Other fighters, in the MoveStarted handler (line 988). For move == "dash" with Dash.PushOn on: pass the same hidePuff to PropelGust, then task.spawn(function() fx:PushFloor(character, if typeof(point) == "Vector3" then point else Vector3.zero, if size > 0 then cfg.Dash.StandingPush else cfg.Dash.Push) end). This works because MoveService (src/server/Services/MoveService.luau line 516) sends Dash.StandingFxPower (0.5) for a standing dash and 0 for a running one, and its fourth value is the flat aim.

### 6.8 src/client/Controllers/AnimController.luau, watchTurn (lines 717 to 743)

Before memo is overwritten, keep oldWay = Vector3.new(memo.x, 0, memo.z) and degrees = math.deg(math.acos(math.clamp(cos, -1, 1))). Then overwrite memo and call FxController:TurnBurst(model, degrees, oldWay). The trigger logic itself is unchanged.

### 6.9 src/shared/Config/CombatConfig.luau (the Dash block, lines 223 to 291)

- Delete Dash.FloorStreak (line 264) and its comment (lines 262 and 263). It was a look switch, replaced by MoveFxConfig.StreakOn, and nothing else reads it.
- Rewrite the MoveFxOn comment (lines 265 to 268) to list what it still gates.
- Only with the owner's yes to question 1: TurnBurstSpeed 90 becomes 75, and its comment says why (the push's fast floor; the simulation).

### 6.10 What stays as it is

- StepBurstFx's heavy layer: FlashoverFx (lines 230 and 499) and UltimateFx (lines 315, 330 and 415) use it.
- AirFx.ribbon: FxController lines 907 and 1024 and UltimateFx line 344 use it.
- AirFx.boom at the kick-off, DashFx's after-images and wind lines, and DashDetailFx.
- The wall push-off, wall stick and hard landing looks, behind MoveFxOn, rebuilt by their own plans. LandingFx.

### 6.11 Switches and fallbacks

KickDustOn, StreakOn, WakeOn and TurnBurstOn each work alone. None depends on Dash.MoveFxOn. With all four at 0, a push plays what it plays today, without the failed pieces. KickDustHidesPuff only matters while KickDustOn is on.

### 6.12 The checks before commit

From the repo root:

- rojo build default.project.json -o build-check.rbxl
- lune run test: the count after the merge plus the new cases, 0 failed.
- selene src: 0 errors and 0 warnings.
- stylua --check --num-threads 1 src tests
- "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" tools/gen_config.py --check. AGENTS.md names Blender 5.2, which is no longer installed on this PC.

Until it has been filmed, it "passes the checks, not play-tested".

## 7. Steps, Studio or not, and the one visit's shots

### The steps

0. No Studio. Check the usage limits (mcp__ccd_session_mgmt__get_usage); at 85 % start nothing new. Merge combat-study into the branch. Check other sessions' edits (6.0).
1. No Studio. Read this plan, the vault notes it names (the list at the end) and the landing's lessons in push-dash-plan lines 317 to 330.
2. No Studio. Look through the VFX Studio catalogue sheets (vault: 63 VFX Creation/VFX Studio Texture Sheets/, sheets 1 to 46, numbers to ids in list.txt) for the line, the wake and the rays. Write each layer's 3 to 6 candidates with number, id and grid into the board list. Check each flipbook's whole sheet, not one frame.
3. No Studio. Write the code (section 6). Pass the five checks. Commit and push the working branch.
4. No Studio. Prepare the test place with Lune, from a rojo build of the worktree (the kind of place the push-dash films used, with the grey test floor):
   - add, beside the grey floor, one fighting-surface tile copied from the arena in the game place, a pale slab (white plaster) and a wall 20 studs long for the bounce;
   - make the test body R6 (an R6 StarterCharacter), because the play test used R15 and the kick-off point assumes R6 legs;
   - write the board script (one module or command-bar text) that builds boards B1 to B4, runs the one-particle measurements M1 to M5 and binds the three cameras;
   - write the take list below into the same folder.
   Then compare the build stamps, run tools/sync_guard.py, and stop any other Rojo server before serving this worktree.
5. Studio, the one visit. Open the test place only through the helper: powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\tools\studio.ps1" open -Session dash-floor -Place <the test place>. On FULL, queue with wait in the background and do no-Studio work meanwhile. Then, in order: the measurements, the boards, the picks and values, the solo takes, the combined takes, the owner-question takes, the two-player test. Save, then studio.ps1 close -Session dash-floor.
6. No Studio. Cut frame sheets of every take at its full capture rate, and side-by-sides with the reference frames (section 9). Run the quick checks (section 8). A tiny fix (one value that cannot alter the rest) may be made and listed; anything bigger is reported, not fixed.
7. No Studio. Send the owner the three looks with their films, the boards as pictures and every flaw named. Start the piece-reviewer in the background, once per look (three runs). Commit and push the working branch.

### What the one Studio visit measures first

- M1, the drag model. One smoke particle at speed 24, Drag 8, no acceleration, a 2 s life, from a point on a 1-stud grid, filmed from above. Where it stops: 4.3 studs means speed halves every 1/Drag s; 3.0 means e to the power -Drag x t. Then set the speed factors.
- M2, visible size and squash. One particle of each kept smoke layer at Size 2 (a 4-stud square), squash 0 and -0.3, no speed, a 2 s life, from the side beside a 1-stud grid. Measure the visible width and height at 0.2 and 0.6 of its life. Then set KickDustLift and TurnDustLift by the seam rule (at least 0.49 of the tallest visible height, plus 0.1) and each layer's size factor.
- M3, SpreadAngle's axes for a Back emitter. 20 particles with (20, 0), then (0, 20), seen from above and from the side.
- M4, the squash sign for each ray texture. One particle each, VelocityParallel, moving sideways at 10, at squash +3 and -3, photographed from 12 studs.
- M5, Trail texture modes. The chosen wake texture on a carrier moving at 100 studs/s, in Static and in Wrap: does the pattern stay where it was laid?

### The boards

- B1, the dust. The kick-off rig fired from the default camera's position and from the side: all five DashFloorDust layers together, each layer alone, and StoneSmoke (the Quake's) for comparison. Then the turn ring from above, ten bursts. Pick by section 8's pass lines.
- B2, the line. Each candidate laid flat by a scripted carrier slowing from 130 to 75 along a curve, on the grey floor and on the arena tile, filmed from the following game camera and from the high camera. Also LightEmission 0.3 against 0.8 for the leader.
- B3, the wake. Each candidate, Static against Wrap, from the side camera.
- B4, the rays. Each candidate, one burst each, from 12 studs.

The builder picks one per layer by the pass lines and sends the boards to the owner as pictures with the first films. Picks can be swapped later by changing one value.

### The takes, all at real speed, all on the R6 body

The three cameras:
- the game camera, behind the dasher, as a player sees it;
- an onlooker camera, fixed 25 studs off the path and 6 studs up;
- a high camera about 45 degrees down from 35 studs away, to match the references' wide shots.

The takes:
- T1: a standing push, straight. Game camera and onlooker camera.
- T2: a running push, straight. All three cameras.
- T3: a running push with A or D held hard from the start (the turn burst). All three cameras. If the owner has not answered question 1, the turn is filmed by calling FxController:TurnBurst at the bend from the command bar, and that is said in the report.
- T4: each look alone, with the other three switches off: the kick-off (T1), the line (T2), the wake (T2, onlooker camera), the turn (T3). This lets the owner judge each layer alone, which the layers-one-by-one rule asks for.
- T5: everything together with the rest of the push (boom, StepBurst ring, after-images, sounds), T2 and T3, game camera. Is the body ever hidden?
- T6: a push into the wall with the keys turned away (a bounce). No turn burst on this screen. Then the same in the two-player test: none on the other screen either.
- T7: the two-player local test (Studio's test server with 2 players). The other fighter's push shows the same dust, line, wake and turn on this client.
- T8: T2 on the arena tile and on the pale slab (questions 2 and 4).
- T9, for the owner's questions: the old SwirlPuff on and off at a push (question 3); StepBurstFx's light ring on and off at a push (question 5); the line white and in one kit's colour (question 2).
- T10: the trigger check, once question 1 is answered. Ten running pushes with a hard steer and ten with gentle steering: count the bursts. Hard steers should fire, gentle ones should not.

Studio captures at about 15 frames a second here (the earlier film, 1-push-dash-and-wall-push-off.mp4, is 1584 x 560 at 14.9 fps). The line's bright 0.2 s is three frames and a ray's life is two. The owner's own play test is the first look at a true frame rate; the report says so.

## 8. Quick checks, with pass lines

Run on the films before the owner sees anything. Each line passes or fails; a failure is reported with what it looked like.

The kick-off:
- Dust leaves from just behind the heel and travels BACK against the push. It never goes forward, up or into the floor.
- By 0.25 s it reaches 3 studs (light) or 4 (heavy) behind the heel, give or take a stud, and is 1.5 to 2 studs wide at its far end.
- Every cloud stays under 1.5 studs tall. Nothing reaches the waist.
- No straight horizontal edge where a cloud meets the floor, in any frame, from the game camera or the onlooker camera.
- One merged patch, not separate round puffs or clumps with floor between them.
- Gone by about 0.7 s (light) to 0.9 s (heavy). Its fade shows across its last half; it does not pop off.
- Grey, not white and not tan, on the grey floor and the arena tile.

The line:
- ONE line, flat on the floor, under the middle of the body. Never two, never an upright board, never wobbling with the stride.
- About 1.2 studs wide at 130 and 0.8 at 100. It starts as a point at the kick-off spot and tapers into the feet as the push dies.
- Each stretch bright for about 0.2 s and gone by about 0.45 s. It curves with every steer.
- It reads as a bright line on the grey floor and the arena tile, not a blown-out white band.
- It starts exactly at the kick-off spot, with no gap, on the game camera's first frames.

The wake:
- Nothing of it shows in the first 0.4 s after the body passed.
- A faint grey band from about 0.45 s, breaking into wisps, gone by about 1.15 s.
- It does not read as a second plank from the onlooker camera. If it does, that is reported with the fallback.

The turn:
- 3 to 5 thin rays along the floor at ankle height, evenly spread, gone in about 0.15 s. Never at torso height.
- A ragged, even ring of dust 7.5 to 10.5 studs across, low, staying at the bend while the body runs on. Gone by about 1 s.
- No band ring and no shockwave.
- Nothing at a wall bounce, on either screen.

The whole piece:
- Nothing plays for a knockback slide, a plain run or a jump.
- With everything at the kick-off together, the body is never hidden from the game camera.
- Only one Heartbeat connection exists while streaks draw, and none afterwards. The workspace folder holds no more than the pools.
- On a touch device setting (QUALITY 0.6) the wedge still merges and the ring has no gap wider than about 60 degrees.

From the vault's Repeat Mistakes Checklist (56 Field Notes/Repeat Mistakes Checklist.md), checked line by line:
- A written plan that names each part's reference: this plan.
- Side by side with the reference at full frame rate, the differences listed: section 9.
- Judged at real speed from the game camera: T1 to T5.
- Nothing pushed to an extreme in size, speed, height or distance: compare the measured sizes with section 2.
- Built from ONE reference each, by copying a pro original and editing it, not empty emitters: the dust is DustBlast edited; the trails and rays are library textures in our own Trails and emitters, as the trails have no pro original. That is said plainly in the report.
- Every texture from the library or VFX Studio, after a search of the whole plugin for that layer: step 2, the boards.
- No direction or rotation left random by accident: the fan and the rays are set on purpose; the smoke's spin and the bursts' yaw are random on purpose, and the report says so.
- Brightness set by eye; not a white ball; no wash-out on the floor: B2 and T8.
- Each layer the size the reference shows, measured in character heights: section 2's numbers against the films.
- Nothing bolted on: five layers, each from its reference.
- A movement effect scales with speed or power: light and heavy takes side by side.
- No flat stickers: every big shape moves (the dust spreads and rises, the line is drawn and dies).
- Every texture shows on the background it is used on, checked on pale and dark: T8.
- A shape the piece is named for reads as that shape from the real camera: the line reads as a line, the ring as a ring (high camera).
- Smoke near a floor shows no straight line where it crosses the floor: the seam check above.

## 9. Acceptance check

Side by side, at real speed:

- The kick-off. The game-camera and onlooker frames of T1 at 0.07 to 0.1 s, beside mI8kcuIM4zA 1:00.233 and 1:00.267. Pass: the same wedge shape, narrow at the heel and opening to a torn far end, kicked back along the floor, the same length in body heights (0.6 light, 0.8 heavy against the reference's 0.5 to 0.6), low. Then the frames at 0.3 s beside 1:00.300: breaking up where it lies.
- The line. The high-camera frames of T2 at 0.1 s and 0.3 s, beside IQxr7-rXtUk 3:32.163 and 3:33.925. Pass: the same kind of thin, double-tapered line lying on the floor along the path, about 0.24 bh wide at its widest, 4 to 7.5 bh long. Then T2 at 0.5 s beside 3:32.330: the old end gone first.
- The wake. Onlooker frames of T2 at 0.6 s and 0.9 s, beside 3:32.875 and 3:33.000. Pass: a faint soft band of about the same width in body heights, breaking into wisps.
- The turn. The high-camera frame of T3 at 0.08 s after the trigger, beside 3:35.483. Pass: a ragged ring round the feet, 1.5 to 2.1 bh across, with thin rays reaching past it.

Then the films go to the owner straight away, with every flaw named: what it is, how it shows, what I think caused it, and whether I would fix it or restart it. I do not restart anything myself.

The piece-reviewer runs in the background once per look (the kick-off; the line and wake; the turn). It gets the frames from the real-speed films, the reference frames named above and this plan, not the builder's opinion. It checks the Repeat Mistakes Checklist line by line and returns pass, tiny fix or restart. Its verdict goes to the owner as a recommendation. The owner decides fix or restart.

## 10. Unsure, and the owner's questions

### Questions for the owner, each with my suggestion

1. The turn burst cannot fire today. A push turns at most 27 degrees while it is still above 90 studs/s, and the trigger needs 30 (section 1, turn_sim.py). Shall TurnBurstSpeed go from 90 to 75, the push's own fast floor? Then a hard A or D from the start of a push sets it off about 0.27 s in, and gentle steering does not. My suggestion: yes. The other way, 20 degrees at 90, fires only for running pushes and never for standing ones.
2. Colour of the line and the rays. In the reference they are the runner's own cyan, with a white core. Your rule of 2026-12-06 keeps the dash's shared pieces white, with kit colours in DashDetailFx's details. My suggestion: white now, and look again when the kits have their dash details. A take in one kit's colour is in T9 so you can see both.
3. The old dash puff. DashFx still plays the drawn SwirlPuff you approved on 2026-11-22 ("Looks right") at every dash start. The triage of 2026-12-06 promised to ask you once before retiring it. With the new kick-off dust there would be two dusts at one spot, and the puff is a cartoon drawing, which you moved away from on 2026-12-06. My suggestion: retire it at a push (KickDustHidesPuff 1). T9 shows both.
4. The dust's colour. One pale grey for every floor, or a colour per floor? In the old dash study you approved floor-coloured dust for the skid ring ("take the color of whatever youre standing on", 2026-11-27, that one piece). The arena floors are painted textures, so their colour cannot simply be read from the part. My suggestion: one grey for this build, and per-floor colours only if T8 shows grey reading wrong on the arena.
5. StepBurstFx's light ring and crescents still play at a push, beside the boom, which is already the push's ring. That makes two rings at the kick-off. It is outside this piece. My suggestion: drop StepBurstFx's ring at a push. T9 shows both.
6. The wake is a flat smoke trail in this build. My suggestion: keep it, with clouds as the fallback only if it reads as a plank from the side.
7. The kick-off dust hangs to about 0.7 to 0.9 s, where the reference's footfall is gone by 0.25 s. My suggestion: keep the short hang. A shove is bigger than a footfall, and the reviewer asked for dust that hangs.
8. A turn-plant pose in Blender (the outside foot planted for a frame or two) would make the turn burst read as caused by a foot. It is not in the agreed plan. My suggestion: only if you want it; the burst reads without it.

### What I am unsure of

- The drag model (M1). Every stopping distance depends on it. The speed factors absorb it.
- How much of its square each smoke texture fills, and what squash -0.3 really does (M2). The seam heights depend on them.
- Which SpreadAngle axis is horizontal for a Back emitter (M3).
- Which squash sign stretches each ray texture along its flight. Our two notes disagree (M4).
- Whether Static keeps a trail's texture fixed on the floor (M5).
- The ring size. The reference's 2.3 is an apparent length seen from above; 1.5 to 2.1 bh is my correction.
- The line width is plus or minus 30 % (the high camera).
- A flat Trail whose direction reverses sharply (a wall bounce) may pinch or twist for a frame. T6 shows it.
- Other fighters: their kick-off dust lands where the body is when the event arrives, which may be a few studs past the real start. Their line waits up to 0.25 s for the replicated speed to pass 75, so a laggy body may lose its first studs.
- Studio's capture is about 15 frames a second, so the fastest beats get two or three frames.
- A white line on the pale slab will be weak. That is reported for question 2, not failed.
- With the trigger as it is, the turn is almost always near its light end. The heavy end needs speeds a turn never reaches.
- PackFx's name matching: the filter to the "Smoke" attachment must be checked by listing the rig's emitters once.
- The merge with combat-study (130 commits) may move or change the code named here. The builder re-reads each function before editing it.
- The reviewer said the after-images cover the screen at the kick-off. That is outside this piece. If T5 shows the body hidden, it is reported, not fixed here.

### Lessons to record (this task was read-only, so they are not written yet)

These belong in 56 Field Notes, labelled with this piece:

- Before taking an effect in a reference as the mover's own, trace its cause frame by frame. In mI8kcuIM4zA 1:00.1-1:01.6 the hoop and the cloud were blasts fired at the runner.
- Name the mover before measuring. In IQxr7-rXtUk 3:32 the runner is the cyan Jinwoo, not the red Igris.
- Before designing a look for a trigger, run the trigger against the movement numbers. The turn burst could never fire.

### Where I went against a default rule, and why

- "VFX layers one by one, each approved alone in play before the next": I film every layer alone and all together in the same single Studio visit, instead of a visit and a verdict per layer. The Studio rules ask for one visit, and you asked for an agreed plan to be built through and reported once. You still see each layer alone (T4).
- "Search the whole plugin for each layer": one search covers the dash's floor dust for both the kick-off and the turn ring, on purpose, so that the dash has one dust.

### Notes used

Vault (C:\Users\spicy\Downloads\LIH.FOLK.VAULT.V2.FULL\LihFolk Vault V2\LihFolk Vault V2):
- 56 Field Notes/Repeat Mistakes Checklist.md
- 56 Field Notes/Session Review - Frost slide mist and trail gap (2026-12-06).md (start from the key; one point per release; no host moved twice in a frame; compare a tint with every ground; Studio's low capture rate)
- 56 Field Notes/Movement VFX - After-Image Copies, Dust Rings and Probe Timing.md
- 63 VFX Creation/VFX Reference Library.md (the rows "ANIME EXAGGERATED FEEL" and "MOVEMENT AFTERMATH")
- 63 VFX Creation/VFX Studio Texture Catalogue - All 4805 Pictures.md and its list.txt

Project: design/push-dash-plan.md (the agreed plan, the play test, the landing's lessons, the restart lines); design/triage-2026-12-06.md (the SwirlPuff question); the code named in section 6; the DustBlast dump.
