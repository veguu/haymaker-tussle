# THE WALL STICK: final plan for the restart (2026-12-11)

The piece: a knocked body that meets a wall head-on at 55 studs/s or more (CombatConfig.Knock.WallStickSpeed 55, WallStickFacing 0.5) is held in the wall for CombatConfig.Knock.WallStickSeconds, which is 0.4 s today, and then drops. The code entry is FxController:WallStick(character, at, normal). The stuck body's own client shows it at once. Everyone else shows it from the server's WallStuck broadcast. This plan replaces the look completely and adds a body clip, "WallStuck", keyed in Blender. It does not change the hold length, the gap or any other feel number. Those are flagged for the owner in section 10.

How to read it. A body height (bh) is 5 studs, one R6 body. Every number is a starting value. Steps are marked Studio or no Studio in section 7. This plan was written read-only: nothing in the project was changed, nothing was committed, Studio and Blender were not opened.

What it is based on. The reference is ox-UqSuAV4w (the owner's VFX Reference Library, MOVEMENT AFTERMATH row), 3:50.867 to 3:55.833, re-read frame by frame for this plan. The code facts come from the worktree `.claude/worktrees/cooldowns` (branch claude/cooldowns). Vault notes used: `63 VFX Creation/VFX Reference Library.md`, `63 VFX Creation/VFX Studio Texture Sheets/list.txt` and its 46 sheets, `07 Lighting VFX and Audio/Particle Emitters In Depth.md` (line 38 on the Cylinder shape, line 88 on Drag), `56 Field Notes/Repeat Mistakes Checklist.md`, `56 Field Notes/Clip Handoffs - Air to Land to Idle Without Snaps.md`. The pro originals come from `gold/atlas/textures.csv` and the files in `assets/vfx_library/`. The Blender route comes from the clip pipeline research of 2026-12-07 (`scratchpad/agents/crouch_results/research_pipeline.md`). The critic's 23 problems and 21 required changes are answered point by point in section 11.

---

## 1. Why the last one failed as a whole, and what is different now

The owner's verdict, in the push-dash plan's "Restart of all six" (design/push-dash-plan.md, 2026-12-11): "it showed the wall being touched, not broken: no reference studied, floor-coloured grit that fell at once, no mark left in the wall, no pressed-in pose."

What was built is still in FxController.luau lines 568 to 588, behind Dash.MoveFxOn and switched off. It is three calls. `Crater.throw(front, 7, 26, 0.9)` throws the floor crater's chunks. Crater.luau finds its colour by casting down at the floor (its `floorAt`), so the pieces took the floor's colour, not the wall's. They fall with GRAVITY 120 and sink with SINK 0.45, so they were on the floor a fraction of a second after the hit. `AirFx.puff` and `AirFx.bump` add a small air puff and a bump ring. Those are movement looks, not a wall breaking. Nothing was left on the wall: once the grit had fallen, the wall looked exactly as before. The body kept whatever knocked clip it had (HitSkid or AirTumble), frozen by the hold, so it read as a body stopped by a wall. And no reference was studied before it was built.

Under those four faults is one wrong idea. The piece was designed as "debris and dust at a point", like a hit burst. The event is something else: a wall that has been broken, and a body that has been driven into it. In the reference the subject is the crater. It is a dark, round hole with a ragged edge. It is simply there, at full size, on its first frame, and it stays for seconds. The body lies in it, pressed flat. Everything else is secondary.

The redesign that followed (design_wall-stick.json) was failed by the critic before it was built, and none of it is carried over either. It read the attacker breaking out of the wall as the victim's impact. It took a motion smear and a second strike for smoke and a release spill. It reused the thrown-away landing's dust method. Its crater ran into the floor. Its flakes were half the reference's size and fell into the floor before they could hang. It started from empty emitters after looking at four library cells.

What is different now:

1. The crater is the piece. A dark hole with a ragged lip, made by darkening the wall itself, full size on the contact frame, staying after the body drops and then fading. This answers "no mark left in the wall".
2. The pieces come from the wall, not the floor. Their colour is taken from the wall part. They are thin, near-black, flat shards that leave from the crater's upper rim, slow within 0.2 s and hang for about a second, tumbling. They are aimed upward so they stay in the air. This answers "floor-coloured grit that fell at once".
3. The body is pressed in by its own clip, keyed in Blender from the reference's close shot: back flat to the wall, one arm up by the head, the other across the chest, legs hanging, the body lifted about 1 stud up the wall. This answers "no pressed-in pose".
4. There is no dust. The reference has none.
5. Every layer starts from a pro original, and every texture was picked by picture after a search of the whole VFX Studio catalogue.
6. It stays behind its own switch until it has been filmed at real speed and reviewed.

**The landing's attempt 2, written down before anything near it is reused (critic's required change 3).** The push-dash plan (lines 317 to 334) records why the hard landing's attempt 2 was thrown away. It fired 12 to 24 camera-facing smoke sprites at random from floor level. They clumped, came out lopsided, showed straight seams where they crossed the floor, and stood a body height tall. Its ring had Brightness 2 and LightEmission 1, so it popped off the floor. It was typed into an empty emitter. The ring and the dust were not connected to each other. And DustBlast's original uses about 56 smoke particles, flat in all 360 degrees. The critic adds that LandingFx.luau line 77 claims "A cylinder's axis is its X", while the vault's Particle Emitters note (line 38) implies the axis is Y, so the plate may have thrown its dust up and down. None of this is carried here. This piece has no smoke at all. It uses no LandingFx code, no StoneSmoke, no DustBlast and no Cylinder or Sphere shape. Nothing starts at floor level: every flake starts at least 4 studs above the floor and stays above about 2 studs. No direction is left to chance: the flakes leave from chosen rim points along chosen directions. Nothing glows: every layer has LightEmission 0. Every layer is a copy of a pro emitter. And the crater and the flakes are one event: the flakes leave from the crater's own rim on the same frame.

---

## 2. The reference: ox-UqSuAV4w, 3:50.867 to 3:55.833

### How it was read

At the native 30 fps over 3:50.9 to 3:51.8 and 3:53.4 to 3:55.5, the two stretches the critic found misread. At 10 fps or denser over the whole length (checklist line 21). Frames kept for the side-by-side, all in `C:/Users/spicy/AppData/Local/Temp/claude/s/394158105444/scratchpad/agents/restart6/wall-stick/frames/`: `contact_native_230.8.jpg`, `hold_wide_native_231.75.jpg`, `hold_close_native_232.95.jpg`, `release_native_234.15.jpg`, `after_native_235.35.jpg` (contact sheets at native rate) and `full_231.767.png`, `full_232.2.png`, `full_234.7.png`, `full_235.2.png`, `full_235.45.png`, `crop_232.2_grid.png` (single full frames). The critic's own sheets are in `scratchpad/refs4/agents/critic_wallstick/`.

### Beat by beat: what the frames show, then my reading

Each beat gives what is on screen first. My reading is marked "Reading".

- **3:50.867.** Yuta is hit; the frame is a smear. Reading: the blow that sends him, not shown landing.
- **3:51.000 to 3:51.067.** A jagged split opens in the wall beside Yuta. Reading: the first sign of Ryu breaking out of the same wall.
- **3:51.100 to 3:51.233.** A dark motion smear crosses the frame with Ryu's pink fist inside it. Reading: Ryu's motion smear. It is not smoke.
- **3:51.267 to 3:51.733.** Ryu (black coat, white fur collar) stands in front of a dark jagged hole with his fist pointing away from the wall. 12 to 15 black angular flakes fly right and up, the way his punch goes. They slow within about 0.15 to 0.2 s and then hang. Reading: this is Ryu's breakout debris, not Yuta's impact. I borrow it only as an ingredient from the same video: a wall break throws thin black flakes that slow fast and hang.
- **3:51.767.** Cut to a wide shot. Yuta lies in a complete round crater about 2 to 2.5 bh across. Black specks 0.05 to 0.12 bh across hang above the rim. Reading: the impact itself is never shown. The crater is simply there, whole, on its first frame. This frame is the main side-by-side target.
- **3:51.767 to 3:52.7.** The specks hang above the rim for about 0.9 s and barely move. Ryu leaps at 3:52.5 to 3:52.7.
- **3:52.767 to 3:53.467.** Close shot, the camera rolled about 90 degrees. Yuta's back is pressed flat into the crater. His right arm is raised, palm up, beside his head. His left hand grips his staff across his chest. His legs are extended. Thin dark scratch lines cross the crater's surface. Reading: this is the pose for the clip.
- **3:53.333.** Ryu's dive, a blur.
- **3:53.5 to 3:53.567.** The view from inside the crater, looking out: one continuous, ragged, dark lip of pointed edges against the sky. Reading: this is what the rim is made of. It is one edge, not separate blocks.
- **3:53.6 to 3:54.6.** Ryu dives head-first toward the crater with flakes round him.
- **3:54.633 to 3:54.8.** Wide shot. A grey crater about 220 by 230 px with Yuta curled in it (curled body about 95 px). Reading: the crater is about 2 bh across (1.6 to 2.3, depending on how tall Yuta would stand). This is the second side-by-side target.
- **3:54.833.** One frame of Ryu's dive smear across the crater. The frames either side show no smoke. Reading: a motion smear, not smoke.
- **3:54.867 to 3:54.9.** Close on the crater.
- **3:54.933.** The impact smear of Ryu's strike, with blood.
- **3:54.967 to 3:55.533.** The crater is gone from the building. Ryu is on the roof edge. 20 to 30 black flakes arc to the right and drift slowly, tumbling (thin, then wide). Slabs read 0.45 to 1.0 bh but are close to the camera, so they are inflated by perspective. Medium flakes are 0.2 to 0.45 bh. Chips are 0.07 to 0.15 bh and come in chains of two or three. Small blue-white tick marks surround Ryu. Reading: the crater shattered under Ryu's second strike. It is not a release on a timer. I use these frames only for the flakes' shapes, sizes and tumble, never for the event.
- **3:55.567.** Cut to train tracks. **3:55.767:** a crater slab with Yuta in it falls in. **3:55.833:** landing dust, on the tracks, not at the wall.

### What the reference says about time

The crater with the body is on screen from 3:51.767 to 3:54.933: about 3.2 s, including a cutaway of about 1.1 s to Ryu's dive. The body is never seen leaving on its own.

### Colours, measured from the frames (RGB)

- Wall face beside the crater at 3:51.767: (138, 157, 181).
- Crater floor at 3:51.767: (44 to 47, 58 to 59, 88 to 93), about 37 percent of the wall.
- At 3:54.7 the crater is (76, 86, 110) against a dome of (161, 169, 195): about 51 percent.
- The lip: (33, 42, 58), about 27 percent of the wall.
- The flakes: (20 to 22, 25 to 30, 28 to 32), about 17 percent of the wall.
- For context: the facade (154, 175, 191) and the sky (76, 120, 224).

Reading: everything at the wall is the wall's own colour, darkened. The hole is the wall at 37 to 51 percent, the lip at about 27 percent, the flakes at about 17 percent. Nothing is lighter than the wall and nothing glows.

### What is taken, what is scaled, and why

- **The crater, taken whole.** A dark round hole with a ragged lip, full size on its first frame, lasting. Size: the reference is about 2 bh (10 studs). We build 2 bh for the hardest sticks in open air and 1.5 bh (7.5 studs) for the gentlest. On a grounded body the floor caps it at about 7.4 studs (1.5 bh), because a round crater cut flat by the floor fails checklist line 63, and the reference's crater has no floor near it.
- **The darkness, taken as ratios.** Hole 45 percent of the wall, lip 30 percent, flakes 18 percent, all inside the measured ranges.
- **The flakes, borrowed from the breakout and the specks.** Thin black angular shards that slow within 0.2 s and hang about a second, tumbling thin to wide. 8 slabs of 0.2 to 0.52 bh and 4 chains of chips of 0.07 to 0.15 bh at full size, against the reference's 12 to 15 flakes. They travel 0.8 to 1.5 bh before they hang. The breakout's flakes travel roughly 1 to 2 bh before hanging (a reading, not an exact measure).
- **The time, scaled down.** The reference holds 3.2 s of screen time. The body's hold is the owner's feel number (0.4 s) and is not changed here. The crater stays 1.0 s after the body drops and fades over 0.9 s more, so at today's hold the crater is seen for 2.3 s.
- **The pose, taken from the close shot.** The staff becomes an empty hand across the chest.
- **Not taken.** Ryu's dive, the shatter, the blood, the camera roll and cuts, the blue-white ticks (they belong to Ryu), and the scratch lines on the crater. The scratch lines are only visible in the close shot: at the game camera's 12 or more studs they would be thinner than a pixel.

---

## 3. The effect, beat by beat

Time 0 is the frame the stick is detected (the stuck body's own client), or the frame the viewer's copy of the body reaches the wall (everyone else, section 6). The sizes are at "size 1", the hardest stick. Section 3's last part says how they shrink with speed.

**Frame 0 (0.000 s): the wall is already broken.** The crater appears complete, at full size and full darkness, on this one frame. Nothing grows, pops or flashes. It is a flat card lying on the wall's face, 0.06 studs out from it, centred directly behind the body's torso. Its visible outer edge, spikes included, is 10 studs across (2 bh) at size 1. Its inside is the wall seen at 45 percent of its brightness, so a pale wall shows a mid-dark hole, like (62, 71, 81) on the reference's wall. Round it lies the lip, a ragged ring of pointed edges at 30 percent of the wall's colour, like (41, 47, 54) on the reference's wall. The lip's inner edge sits on the hole's edge, so together they read as one hole with a broken rim. On the same frame the body clip starts: the body is shoved back flat against the crater and lifted about 0.7 studs up the wall. The existing thud (`hitSound(root, 90)`) and camera kick (`CameraKick(0.6)`, within 80 studs) stay as they are.

**Frame 0, same frame: the flakes leave.** 8 slabs and 4 chains of chips burst from five points on the crater's upper rim: the top, the two upper diagonals and the two sides. Each point throws along the wall's outward normal, tipped 24 degrees up and 19 degrees outward away from the crater's middle, with a 20-degree spread. Slabs leave at 16 to 26 studs/s, chips at 20 to 32. They are near-black: 18 percent of the wall's colour, like (25, 28, 33).

**0.000 to 0.2 s: the flakes slow.** With Drag 6 a flake's speed halves every 0.17 s (the vault's halving law), so by 0.2 s each is at under half its starting speed. Slabs end 3.8 to 6.3 studs out (0.8 to 1.3 bh). Chips end 4.8 to 7.7 studs out (1 to 1.5 bh). Each rises 1.6 to 2.6 studs on the way. The body clip overshoots in this window: it rides up to 1.1 studs, the head whips back to the wall, and the raised arm keeps going up.

**0.2 to 1.3 s: the flakes hang.** They sink at about 1 stud/s and tumble: each card squashes thin, then widens, three times over its life, while turning slowly (under 30 degrees a second). This is the reference's "slow, then hang". The body settles in the crater: the head drops forward, the arms sag a little, the legs hang still.

**0.4 s (today's WallStickSeconds): the body drops.** The game releases the body. The clip's peel plays: shoulders come off the wall first, the head lifts, the arms come down, and the lift drops to the floor over 0.27 s. The crater stays.

**1.0 to 1.9 s: the flakes fade.** Each fades out over the last 30 percent of its 1.2 to 1.9 s life. None reaches the floor (section 4's flight check).

**1.4 to 2.3 s: the crater fades.** It holds full darkness until the body's hold plus 1.0 s, then fades to nothing over 0.9 s. The hole and the lip fade together.

### Growth with speed (MoveFxScale)

The size and visibility come from `MoveFxScale.ofSpeed(cfg, speed)`, with a band made for the stick: SlowSpeed is CombatConfig.Knock.WallStickSpeed (55), FastSpeed is CombatConfig.Punch.LaunchCeiling (95). SmallSize 0.75, BigSize 1.0, FaintShow 0.8, FullShow 1. So the gentlest stick (55 studs/s) makes a 7.5-stud crater with its hole at 56 percent of the wall instead of 45 percent, and 6 slabs and 3 chip chains. The hardest (95 or more) makes the full 10-stud crater and 8 and 4. This band is the critic's point: the old band (16 to 84, size 0.97 to 1.25) made nearly every stick the biggest. The speed is the knock's speed at the wall, and every viewer uses the same figure (section 6).

Visibility uses FxKit's own rule, written out: each transparency keypoint value v becomes `1 - (1 - v) * show`. At show 1 the hole's 0.45 stays 0.45. At show 0.8 it becomes 1 - 0.55 x 0.8 = 0.56.

### How it looks from each camera

- **The attacker** punched the body into the wall, so their camera usually faces the wall from 15 to 30 studs: the default camera is about 12 studs behind them and 4.7 up, with a 70-degree view. At 25 studs a 7.5 to 10-stud crater fills 21 to 29 percent of the screen's height: plain to see, not a full-screen event. The flakes fly toward this camera, then hang 4 to 8 studs in front of the wall, above and beside the body, never across it, because they leave from the rim outward.
- **Other players** see the same crater foreshortened on the wall from wherever they stand. It is a mark on the wall, so it stays flat on the face from every angle.
- **The stuck player.** Their camera is behind their head, so it sits between the body and the wall, close to the wall. They see little of their own crater. They see the flakes leave past them and the camera kick. Any flake whose flight would pass within 2.5 studs of their camera is not emitted (section 6), so no near-black card can fill their screen.

---

## 4. Every layer

### One light treatment for every layer

Every layer is lit like the wall: LightInfluence exactly 1, LightEmission 0, Brightness 1. The colours are the wall's base colour scaled down, so the scene's light shades them the same way it shades the wall, in sun and in shade. The hole is a black, alpha-blended card: whatever it covers shows through at 45 percent, so it darkens the lit wall itself and is right in any light. This was chosen over "all unlit" because an unlit colour would glow in shade and look dirty in sun.

### The colour rule (designed up front for pale, dark and textured walls)

The wall's colour comes from the wall part found by a short ray into the wall at the crater's centre. It goes through FxController's floorLook (it handles Terrain with GetMaterialColor, painted map colours, plain parts). Then one pure rule decides the layers' colours:

- **A textured wall whose own Color is near white, with no painted colour.** floorLook would return white (paintedColour's comment: "that would make white debris"). Never use white: use ROCK, (120, 112, 104), as the wall's colour.
- **A wall at or above 0.35 brightness** (brightness = 0.299 r + 0.587 g + 0.114 b, from 0 to 1; the reference's wall is about 0.6). Lip = wall x 0.30, flakes = wall x 0.18. Both are dark.
- **A wall below 0.35 brightness** (a dark wall). Dark pieces would vanish, so the broken stone shows lighter: lip = (172, 166, 158), flakes = (150, 145, 138). Fresh broken concrete and rock are lighter than a dirty or painted face, so this is the realistic choice, not a trick. The hole keeps its 45 percent: on a dark wall it is a deeper dark, and the light lip carries the shape.

All of this is checked on the board on pale, dark and textured walls, in sun and in shade, before any film (section 7).

### 4.1 The hole

- **Source, checked to exist.** The pro original is "Dark Ground Crack" from `assets/vfx_library/water_wheel_os.rbxm` (atlas row 621: texture 13784241004, 4x4, 3 studs, 5 s, glow 0.5, Brightness 1), under its holder "Ground". It is the only crack or crater card in the atlas that lives for seconds as a dark, alpha-blended mark. The critic's other candidates are all short or glowing, as their atlas rows show: 241 "Basic crack" (Explosion5) is a 100-stud, 7 s card with LightEmission 1; 382 "Thin Floor Cracks" (Ink) is thin lines at Brightness 30; 537 "glowing dark rock" (OldShape) is a 0.6 s rock at Brightness 25.5; 70 "Impact347" lasts 0.1 s; 159 "Black" (Cosmo) is a 0.15 s glow burst at Brightness 12; 319 is "Stylized Dark Fire Dispersing"; 386 "Water7" is a 0.55 s splash.
- **Texture, picked by picture from the whole catalogue.** VFX Studio 4092, "Images/Abyss_Ground_01", rbxassetid://71146205854637, a single image: a solid black disc with a thin, spiky, ragged rim. Of everything in the catalogue it is closest to the reference's silhouette: a round hole with a broken edge. Searched and rejected by picture: 1106 (VsCrack, a crack web, not a hole), 1757 "GroundCrack" (shattered web), 610 "crater-dissolve" (a glassy web with bright lines), 2697 (a line drawing), 2944 "Crater05" (too faint), 3357 "mp_hole", 922 (the Basic crack sheet, nearly empty), 4202, 3562 and 3573 (black holes with glow or swirl), 2891 (thin black crack linework, the scale of the reference's scratch lines, too fine at 12 studs), 201 "crackFlipbook" (a soft white burst), 4307 and 4308 (thin linework).
- **Kept from the original:** Orientation VelocityPerpendicular, EmissionDirection Top, SpreadAngle 0, Speed 0.001, Drag 0, Shape Box. So the card lies flat in the plane whose normal is its holder's up axis, and doesn't move.
- **Changed, every property written:** Texture = 4092, single image (no flipbook). Rate 0 (it only fires by Emit). Lifetime = WallStickSeconds + 1.0 + 0.9, both ends of the range the same (2.3 s today). Size: constant, = visible diameter / (2 x k), where the drawn card is twice its Size across (FxKit note 4) and k is the share of the image the visible hole fills, measured on the board (about 0.85 from the sheet thumbnail). Transparency keypoints: 0.45 at time 0, 0.45 at (hold + 1.0) / life, 1 at 1, then put through the show rule. Squash 0 everywhere (the original's -3 would stretch it into an oval; this hole is round). Rotation 0 to 360 at random, on purpose: each crater's spikes fall differently, as broken walls do. RotSpeed 0. Color white (the texture's black stays black). LightEmission 0 (the original has 0.5). LightInfluence 1. Brightness 1. ZOffset 0. LockedToPart false. Acceleration zero.
- **Why it stays still** (an override of checklist line 60, "big shapes move", stated here with its reason): a hole in a wall doesn't move, and in the reference it doesn't move for 3 s. The motion comes from the body, the flakes and the camera kick. This is put to the owner in section 10.

### 4.2 The lip

- **Source:** a second copy of the same "Dark Ground Crack" emitter.
- **Texture, picked by picture:** VFX Studio 4368, "Images/Crater", rbxassetid://8172249266, a single image: a white, jagged ring of pointed spikes with an empty middle. Tinted, it becomes the reference's "one continuous ragged lip of pointed edges" (3:53.5). The alternative, kept for the board only, is 4700 "Images/Wavy_Ground_Crack_1" (rbxassetid://96277359307961), a ring of rubble. It has its own drawn highlights, so it would fight the scene's light; it is the fallback if 4368's ring is too thin at game distance.
- **Kept and changed:** everything as the hole, except: Texture 4368. Size so the ring's inner edge meets the hole's dark edge (LipScale about 1.04 of the hole's size, measured on the board). Transparency 0.1 at full show, faded with the hole. Color from the colour rule. Its holder sits 0.03 studs further out than the hole's (0.09 from the wall) so it always draws over the hole. The same random Rotation as the hole, so the two spikes line up into one edge.
- **What it replaces:** the rim chunks are dropped. They were Crater.ring's rectangular floor blocks, another piece's look; the critic counted their real size as about 0.31 to 1.79 studs, not the 0.45 to 1.4 the design claimed. The reference's rim is one ragged edge, and this layer is that edge.

### 4.3 The slabs

- **Source, checked to exist:** the "Debris" holder in `assets/vfx_library/clorinde_skill_remake.rbxm`. Its emitters "Rock 3" (626588936), "rock rubble" (123362035009002) and "dark glowing realistic rock" (81049334968500) are atlas rows 116 to 118: 0.56 to 2 studs, 0.7 s, glow 0, Brightness 1. As found: 6 particles, Orientation FacingCameraWorldUp, EmissionDirection Back, SpreadAngle 55, Shape Box, Speed 50 to 80, Drag 5, Acceleration 0, Lifetime 0.3 to 0.7, constant size, fading at the end. It is the right family: dark, lit pieces of rock thrown hard and stopped by drag. Copy "Rock 3".
- **Texture, picked by picture:** VFX Studio 108, "Images/4x4_Hand_Drawn_Shards (1)", rbxassetid://106607960731042, 4x4, 16 frames: crisp, solid white angular shards with hard edges. Tinted near-black, they are the reference's thin black flakes. Fallback: 3474, "Images/OffsetDebris", rbxassetid://16411214655, a crisp white quad set off-centre in its image. Searched and rejected by picture: 889 (VsDebris, a chunky shaded brick), 1926 "cool shard" (a soft glow halo), the glass shards 1985, 2413, 4502 and 4656 (blue, faceted), the 3D shaded rocks 217, 367, 529, 886 and 4034, the needles 1633, 4313 and 4207, 902 "Shards_01" and 1150 "ProDebris" (hollow glowing outlines), 192 "Shard1" (specks too small to read), 1997 "debris1" (glowing dots on black), and 3377 to 3382 "debris3" to "debris15" (tiny white chunks lost in a large empty image).
- **The flipbook question, settled on the board.** If 108's 16 frames are one shard turning, it is a tumbling loop: play it with FlipbookMode Loop at 8 to 12 frames a second and drop the squash below. If they are 16 different shards, use FlipbookMode Random so each slab is a different shape, and build the tumble with Squash.
- **Kept:** Shape Box (the holder is tiny, so they leave from a point), constant size, the fade at the end, the drag-stopped flight.
- **Changed, every property written:** Texture 108. Rate 0. Orientation FacingCamera (so the Rotation below turns the card in the screen's plane). EmissionDirection Top: the attachment's up axis is set to each rim point's throw direction before its Emit. SpreadAngle (20, 20). Speed 16 to 26. Drag 6. Acceleration (0, -4, 0) in world space. Lifetime 1.4 to 1.9. Size: a constant with a random envelope, so the visible slab is 1.0 to 2.6 studs (0.2 to 0.52 bh) after the texture's margin: Size = visible / (2 x k), with k measured on the board. Squash keyed over life for the tumble: 0 at 0, 0.7 at 0.12, -0.5 at 0.25, 0.7 at 0.4, -0.5 at 0.58, 0.6 at 0.78, 0 at 1. Positive narrows the card, negative widens it, so the slab goes thin, wide, thin three times: a flat shard flipping. Rotation 0 to 360 at random, on purpose (broken pieces leave at every angle). RotSpeed -30 to 30, on purpose and slow. Transparency 0 until 0.7 of life, then 1 at the end, through the show rule. Color from the colour rule. LightEmission 0, LightInfluence 1, Brightness 1, ZOffset 0.
- **The reset between bursts.** Each emit sets the attachment's place and direction only. Every other property is set once when the rig is taken for a stick, never between the rim points, so nothing carries over by accident. SpreadAngle, Squash, Orientation and Brightness are written in full each time a rig is taken.

### 4.4 The chips

- **Source:** a second copy of the same Clorinde "Rock 3" emitter.
- **Texture, picked by picture:** VFX Studio 4283, "Images/debris6alt", rbxassetid://79288171292319, a single image with two or three small dark slivers spread across it. One particle is one chain of chips, which is how the reference's chips come (3:55.1 to 3:55.3) and how its specks hang above the rim (3:51.767).
- **Changed from the slabs:** Texture 4283. Speed 20 to 32 (lighter pieces fly further). Lifetime 1.2 to 1.6. Size so the whole chain spans 1.8 to 3.6 studs, which makes each sliver 0.35 to 0.75 studs (0.07 to 0.15 bh). The same Drag, Acceleration, Squash, Rotation, fade, colour and light.

### 4.5 Where the flakes leave, and the flight check

The crater's rim gets 8 points at 45-degree steps, starting at the top (the wall's up direction), at 0.85 of the crater's visible radius. Flakes leave only from the upper five: the top, the two upper diagonals and the two sides. Each point's direction is `normal + 0.45 x up + 0.35 x outward`, made unit length: about 24 degrees above the normal and 19 degrees away from the crater's middle.

The slabs are dealt to the points in a fixed order: top, upper-left, upper-right, left, right, then again. 8 slabs give the top and the upper diagonals 2 each, the sides 1 each. The 4 chip chains go to the diagonals and the sides. The totals are scaled by size and by FxKit's QUALITY before they are dealt: total = floor(8 x size x QUALITY + 0.5). That rounding is needed because FxKit.fire only scales amounts over 3, and each point's amount is 1 or 2.

The flight check, by the vault's halving law: speed halves every 1/Drag s, so travel is v0 / (Drag x ln 2) and the steady sink is about g / (Drag x ln 2). The vault note says the exact formula is undocumented, so this is measured on the board (section 7). With Drag 6 and g 4: travel 3.8 to 7.7 studs, sink about 1 stud/s. The lowest start is a side point at the torso's height. On a grounded body that is 4 studs above the floor: the root's 3 plus the clip's 1-stud lift. The worst direction is 4 degrees up (24 minus the 20 of spread), so the flake still rises. Over a 1.9 s life it sinks at most about 1.9 studs. So every flake ends at least about 2 studs above the floor, and every flake is in the air at 1 s. The floor seam rule (checklist line 64) needs a card's middle at least half its size times the cosine of the camera's pitch above the floor: the biggest slab is 2.6 studs, so 1.3 x cos 20 degrees is about 1.2. Every flake is well above that.

### 4.6 No texture request is needed

Every layer has a catalogue texture picked by picture. If the board shows 4092 reads as a black blob with no rim at game distance, the lip carries the rim and nothing else is needed. If both 4092 and 4368 fail on the board, the request to the owner would be this. A single image, 1024 px square, alpha on black-filled shapes. A solid black disc filling 70 percent of the width, its edge broken into 20 to 30 sharp, uneven, triangular spikes of 4 to 12 percent of the radius, some reaching inward as cracks. Hard edges, no glow, no gradient inside. Used as a flat card on a wall.

---

## 5. The body clip: WallStuck

### What is wrong now

Nothing plays for the stick. The body keeps its knocked clip (HitSkid, Action3, "knocked backward along the floor: heels dug in", or AirTumble, Action4), frozen in place by the hold in MovementController lines 1006 to 1014. A body standing with heels dug in at a wall reads as stopped, not slammed.

### The pose and the beats

Built from the close shot (3:52.767 to 3:53.467). The game's clips run at 60 fps; the frame numbers below are at 30 fps, so double them in Blender. The body is assumed to have its back to the wall, as it does when a fighter facing the hitter is knocked backward. Section 10 asks the owner about bodies that hit the wall face-first.

- **Frame 0 (0.000 s), contact.** The fade-in is 0.03 s, a snap. The torso is shoved back 0.45 studs toward the wall, lifted 0.7 studs, and its top tipped back 8 degrees. The head whips back 12 degrees and tilts 10 degrees to the right. The right arm flies up beside the head, raised about 120 degrees, palm forward. The left arm swings across the chest: forward 70 degrees and inward 35 degrees. The legs hang straight down, slightly apart (6 degrees each way), the feet a little behind the hips (toward the wall).
- **Frames 2 to 3 (0.067 to 0.1 s), overshoot.** The torso rides on up to 1.1 studs and back to 0.5. The head reaches 25 degrees back: it hits the wall. The right arm carries on to 135 degrees, 2 frames behind the torso. The left arm reaches 75 degrees across. The legs swing forward with the whiplash, but only to straight down, never past it (the knee rule: the foot never in front of the top of the leg).
- **Frames 3 to 9 (0.1 to 0.3 s), settle.** The torso sinks to 1.0 stud up and its tip-back eases to 4 degrees. The head drops forward 12 degrees, chin down, dazed, and tilts 15 degrees. The right arm sags to 115 degrees, palm open. The left arm loosens to 60 degrees forward. The legs swing back to hang at 4 degrees toward the wall, the left 4 degrees more than the right, so they are not mirror images.
- **Frames 9 to 12 (0.3 to 0.4 s), alive hold.** Nothing stops. The torso sags another 0.05 studs. The head drifts 2 degrees. The arms drift 3 to 5 degrees each, out of step with each other.
- **Frames 12 to 20 (0.4 to 0.667 s), peel.** The shoulders peel off the wall first: by frame 16 the torso tips 12 degrees forward and the back press goes from 0.5 to 0.1. The lift drops from 0.95 to 0 by frame 20, easing in (it falls). The head lifts, then tips forward 8 degrees. The right arm comes down to 30 degrees out by frame 20, 2 frames behind the torso. The left arm uncrosses to 15 degrees forward. The legs reach down under the hips.
- **The last pose** is a loose upright body close to the first frame of Stance, so the 0.2 s cross-fade into whatever plays next has no snap (`56 Field Notes/Clip Handoffs - Air to Land to Idle Without Snaps.md`).

The press and the lift move the Torso inside the clip, through the root joint's translation (AnimClips' FloorHit already moves the Torso 2 studs this way). They are cosmetic: the game holds the body's root where it always did. The press of 0.45 to 0.5 studs takes the back from 0.6 studs off the wall face (WallStickGap 1.1 minus half the torso's 1-stud depth) to about 0.1 studs off it: touching, never through.

### Holding for the game's hold length

The hold length is the owner's number, so the clip must fit any hold. The new `AnimController:WallStuck(model, seconds)` plays the clip at Action4 and drives its speed. It plays at speed 1 to 0.1 s (contact and overshoot keep their snap). Then it plays at speed 0.3 / (seconds - 0.1) until it reaches 0.4 s, so the settle and the alive hold stretch to fill the hold. Then it plays at speed 1 for the peel, which starts as the game lets go. It stops the frozen HitSkid or AirTumble when it starts, and it takes precedence over them until it ends. The builder must read AnimController's knocked-clip logic and make sure nothing restarts them during the clip.

### Two traps from the pipeline research

- **LiveLegs.** `src/client/LiveLegs.luau` puts every foot behind its knee each frame (Core/Legs.bend). combat-study's OWN_LEGS exempts swings only. WallStuck needs its own exemption, or the hanging legs are overwritten.
- **ClipBuild.** `ClipBuild.build` and its mirror in `lune/export_hand_rbxm.luau` use a KitMoves clip only if the same name exists in AnimClipsKitStyles, so a new name like WallStuck is silently ignored by the game and the exporter. Both need a change that merges non-kit Blender clips. `tests/QClip.spec.luau` forbids a name in two modules, so check the name is free.

### Making it in Blender

The rule: Blender for all animation (the owner, 2026-12-06), using f-curves and handles, motion paths, onion sheets and NLA, posed by eye. Checklist line 30 ("started from one real clip") is overridden by the owner's later word (memory, 2026-12-06): animate our own from the video reference using R6 principles, with downloaded clips as study only.

- **The rig.** `animations/hand/r6_rig.py` (`build_rig()`), proved by `build_rig.py`. 1 unit = 1 stud, the root at height 3, the floor at z = 0, 60 fps from frame 0. Blender is 5.3 now, so where the research names the 5.2 paths, use `C:/Program Files/Blender Foundation/Blender 5.3/`. These files exist only on combat-study, which is 124 commits ahead of this worktree: merge first.
- **Route.** Live Blender through the MCP (Route B), after checking that no other session is using it. Route B's setup script clears the scene, so never run it in a Blender another session has open. Pose by eye from GameCam and SideCam renders placed beside the frames 3:52.767 to 3:53.467 and 3:51.767. Five poses only: contact, overshoot, settle, hold end, peel end. Every number in this section is a target to aim at while posing, not a key to type.
- **Curves.** Auto Clamped handles by default. On the contact key, give each part a sharp incoming handle (vector), so the slam arrives hard. Each part is keyed on its own frames for overlap: the arms trail the torso by 2 frames, the head by 1.
- **Judging.** Motion paths on the head, both hands and the hips. Onion sheets (Blender 5 has no armature ghosting: `animations/hand/onion.py`, or the film tool's 35 percent overlay).
- **The alive hold.** It goes on its own NLA layer, keyed by hand with two or three small keys, never a formula. Bake with every strip in place: a Life strip at frame 0 once played 52 frames early.
- **Bake.** `r6_rig.local_transform` to `animations/hand/out/wall_stuck.json` in the r6 clip format, entry name "WallStuck". Then the BlenderMoves route (`animations/hand/blender_moves.py`), the gates, `lune run export_hand_rbxm WallStuck`, and the upload in the Studio visit.

---

## 6. Code plan

### Files and functions

1. **`src/shared/Core/WallStickLook.luau` (new, pure) and `tests/WallStickLook.spec.luau` (new).** The rules, in plain numbers like Moves.wallSticks takes them:
   - `fit(centreHeight, floorHeight?, wanted, clear, min)`: the crater's visible diameter after the floor. It is at most 2 x (centreHeight - floorHeight - clear), never under min, or nil to skip.
   - `rimPoints(count)`: the 8 angles, and which five throw.
   - `throwWay(nx, ny, nz, ux, uy, uz, angle)`: a point's direction.
   - `passesNear(px, py, pz, dx, dy, dz, travel, cx, cy, cz, clear)`: whether a flight line comes within `clear` of the camera.
   - `colours(r, g, b, textured, painted)`: the lip's and flakes' colours by the colour rule.
   - `deal(total, order)`: slabs to points.
   - `show(value, shown)`: FxKit's transparency rule.
   - `holdSpeed(seconds)`: the clip's middle speed.
   - `band(knockCfg, punchCfg, lookCfg)`: the composed MoveFxScale config.
   The spec covers each: a grounded body (root 3 up, lift 1, clear 0.3) gives 7.4 studs; a wall at 0.25 brightness gets the light stone; a white textured wall gets ROCK; a camera 1 stud from a flight line is refused; 8 x 0.6 QUALITY deals 5; and so on. This keeps `lune run test` growing, never shrinking.

2. **`src/client/Fx/WallStickFx.luau` (new).** `WallStickFx.show(centre, normal, up, diameter, look, shown, camera)` and `WallStickFx.preload()`.
   - It keeps a pool of rigs in a folder "HT_WallStickFx". Each rig is one hidden part (FxKit.hiddenPart) with a crater attachment holding the hole and lip emitters, and a flake attachment holding the slab and chip emitters, all cloned through PackFx.layer.
   - Each rig carries a "busy until" time: now + the crater's life + 0.1 s. A stick takes the first free rig. If none is free it makes a new one, up to 6. If all 6 are busy it takes the one that frees soonest. So a rig whose particles are still alive is never re-set, whatever the board shows about live particles, except past six sticks in 2.3 s.
   - Each stick writes every emitter property (section 4) on the taken rig. It places the crater attachment, emits 1 hole and 1 lip, then moves the flake attachment point by point, emitting the dealt slabs and chips at each.

3. **`src/client/Fx/Pack/PackFx.luau`.** Four entries: WallHole and WallLip (file "WallCrack", the water wheel's "Dark Ground Crack" with texture swaps to 4092 and 4368, single image, glow 0), and WallSlab and WallChip (file "WallDebris", Clorinde's "Debris" keeping "Rock 3", swaps to 108 and 4283). The pack files are made with `gold/tools/unpack.py` (Blender's Python, `-I`), then `lune run gold/tools/build_pack.luau <unpacked> src/client/Fx/Pack/WallCrack.rbxm "<model path>>Ground"` and the same for "Debris". Find the exact model path with `gold/tools/recipe.luau`. PackFx's own start-up loop warms every entry once at transparency 0.985, so the four textures load before the first stick.

4. **`src/shared/Config/VfxLibrary.luau`.** Add the winners with the next free numbers: 4092 Abyss_Ground_01 (1x1), 4368 Crater (1x1), 108 4x4_Hand_Drawn_Shards (4x4, 16), 4283 debris6alt (1x1), and the fallbacks 4700 and 3474.

5. **`src/shared/Config/MoveFxConfig.luau`.** A nested table `WallStick`. MoveFxScale's spec reads the top-level keys only, so a nested table is safe. Keys:
   - On = false: the piece's own look switch.
   - SmallSize 0.75, BigSize 1.0, FaintShow 0.8, FullShow 1. SlowSpeed and FastSpeed are not copied: they are read from CombatConfig.Knock.WallStickSpeed and CombatConfig.Punch.LaunchCeiling when the band is built.
   - Diameter 10, MinDiameter 5, FloorClear 0.3.
   - Lift 1.0. It must equal the clip's held torso lift; the board checks it.
   - HoleShade 0.45, LipShade 0.1, LipScale 1.04, LipOut 0.03, CardOut 0.06.
   - Linger 1.0, Fade 0.9.
   - RimProbeOut 0.6, RimProbeDepth 1.4, RimMissMax 1, ShrinkStep 0.7.
   - Slabs 8, SlabStuds {1.0, 2.6}, SlabSpeed {16, 26}, SlabLife {1.4, 1.9}; Chips 4, ChipStuds {1.8, 3.6}, ChipSpeed {20, 32}, ChipLife {1.2, 1.6}.
   - Drag 6, Sink 4, UpTilt 0.45, OutTilt 0.35, Spread 20, RimAt 0.85.
   - CameraClear 2.5, DarkWall 0.35, LipDark 0.30, FlakeDark 0.18, LightStone (172, 166, 158), LightFlake (150, 145, 138).
   - MaxRigs 6. The visible fractions (k) for each texture, filled in from the board.

6. **`src/client/Controllers/FxController.luau`.**
   - Move `FxController:WallStick` and `stuckShown` below `floorLook` (line 689). Methods are table fields called later, so the move changes nothing else. This fixes the call of a nil local that the critic found.
   - New signature: `WallStick(character, at, normal, speed)`. Delete the three old calls (Crater.throw, AirFx.puff, AirFx.bump). Keep the thud and the camera kick as they are.
   - The new body, when `MoveFxConfig.WallStick.On`:
     - Take the wall's up as world up flattened onto the wall's face.
     - Centre = at + up x Lift.
     - Find the floor under it with FxKit.floorUnder (reach 12, ignoring combatants) and fit the diameter.
     - Probe the 8 rim points with short rays into the wall (from 0.6 out, 1.4 deep). If 2 or more miss (a pillar, a wall's end, a window), shrink by 0.7 and probe once more. If it still misses, skip the hole and the lip and throw the flakes from the hit point only.
     - Ray into the wall at the centre for the RaycastResult, then floorLook, then the colour rule.
     - Size and show from MoveFxScale.ofSpeed(band, speed).
     - Drop any throw point whose flight passes within 2.5 studs of the camera.
     - Call WallStickFx.show, and AnimController:WallStuck(character, WallStickSeconds), in its own pcall so a failing look never breaks play.
   - **The broadcast handler (lines 1390 to 1403).**
     - Accept a fourth argument, speed (a number, clamped 0 to 200, else WallStickSpeed).
     - Return at once when the character is `Players.LocalPlayer.Character`: that client has already shown its own stick. This is the double-show fix. It does not depend on timing, so no ping can break it.
     - For any other body, wait each frame, for up to 0.35 s, until this viewer's copy of the body's root is within WallStickGap + 0.6 studs of the wall's plane. Then project that root onto the plane for `at`, so the crater sits behind the body this viewer sees. If it never arrives, use the server's `at`.
     - The time guard in WallStick stays, for repeated broadcasts.
   - **Preload.** Add `task.spawn(WallStickFx.preload)` beside `task.spawn(LandingFx.preload)` at line 1264.

7. **`src/client/Controllers/MovementController.luau` line 2061.** Pass the speed: `fx:WallStick(character, hit.Position, hit.Normal, ks)`. `ks` is the knock's speed on the frame it meets the wall, before Momentum.stopped. `hit.Position` already has the root's height, because the ray runs flat from the root.

8. **`src/server/Services/KnockbackService.luau`.** `WallStuck(body, patience, speed?)`.
   - Project `at`: `at = root.Position - normal * (root.Position - hit):Dot(normal)`, the point on the wall's face straight behind the body. The 8-ray search finds the nearest wall, which can be up to 22.5 degrees off square, and would otherwise put the crater up to about 1.8 studs to the side.
   - Fire `(body, at, normal, speed)`.
   - In the request handler, measure the speed: the flat speed of the server's copy of the root when the request arrives. That copy is still on its way to the wall (it was never found at the wall at once, 2026-12-07), so it still carries the impact speed. Clamp it between WallStickSpeed and lastHit's launch speed. If the copy already reads under half WallStickSpeed, fall back to `max(WallStickSpeed, launch - KnockbackAirDecay x (now - lastHit.at))`, with KnockbackAirDecay 20 from GameConfig.
   - Nothing is taken from the client: the request still has no arguments.

9. **`src/server/Services/DummyService.luau` line 1279.** `WallStuck(dummy.model, nil, ks)`: the bot's speed is known exactly.

10. **`src/shared/Net.luau` line 56.** The comment becomes "server to all: this character is stuck in a wall at this point, the wall's face along this normal, arriving this fast".

11. **`src/shared/Config/CombatConfig.luau` line 329.** The comment's "the Igris crater" is a misreading (IQxr7 is Jinwoo on Igris's throne among cartoon puffs). It becomes "ox-UqSuAV4w's crater". No number changes.

12. **AnimController.** `WallStuck(model, seconds)` (section 5), the LiveLegs exemption, and the ClipBuild and export merge for non-kit Blender clips.

### Quality, switch and safety

- QUALITY scales the flake totals (section 4.5). The hole and the lip are one particle each and always show.
- The switch is `MoveFxConfig.WallStick.On`, false until the piece has been filmed at real speed and has passed review. It does not depend on Dash.MoveFxOn, so the other rebuilt looks stay off while this one is judged. With it off, a stick shows only the thud, the kick and the body clip. The clip is a body animation, not a look layer. If the owner wants the clip behind the switch too, it is one line.
- Everything cosmetic runs in a pcall, separate from the hold and the knock rules.

### The gates

`rojo build default.project.json -o build-check.rbxl`; `lune run test` (the count must not drop; this worktree has 77 files in tests/, and the count is read before and after); `selene src` (0 errors, 0 warnings); `stylua --check --num-threads 1 src tests`; and Blender 5.3's python running `tools/gen_config.py --check`.

---

## 7. Steps, marked Studio or no Studio, and the one Studio visit

Before any step: grep `56 Field Notes` for Session Reviews about craters, debris, walls and knocked poses, and read the ones that match.

1. **No Studio.** Merge combat-study into claude/cooldowns (the Blender pipeline, ClipBuild, BlenderMoves, QClip and OWN_LEGS live there). Run the gates. Note the test count.
2. **No Studio.** Unpack the two originals, build WallCrack.rbxm and WallDebris.rbxm, and add the PackFx and VfxLibrary entries.
3. **No Studio.** Write Core/WallStickLook with its spec. Write WallStickFx, the config table and the FxController, MovementController, KnockbackService, DummyService, Net and CombatConfig-comment changes, all with the switch off. Run the gates.
4. **No Studio.** Key WallStuck in Blender (section 5). Bake it. Run the animation checks (section 8). Make the offline reel (`gold/anim/reel.py`, from behind and the side, at 60 fps) and lay it beside the reference frames 3:51.767 and 3:52.767 to 3:53.467. List the differences. Fix tiny ones; report larger ones.
5. **No Studio.** Wire WallStuck in AnimController, the LiveLegs exemption and the ClipBuild and export merge. Run the gates. `lune run export_hand_rbxm WallStuck`.
6. **No Studio.** Prepare the visit:
   - a board script that builds three test walls in the test place only: pale concrete (200, 205, 210) SmoothPlastic, dark (45, 45, 50) Slate, and a white part with a Texture;
   - a shaded bay with a roof, a 4-stud pillar, a wall's end and a window gap, a wall sloped 25 degrees, and a 1-stud grid on the floor and the wall;
   - a script that knocks a bot into a chosen wall at a chosen speed;
   - a capture script for 60 fps films from the attacker's camera, and from an emulated victim's camera: the bot's head plus the default offset, pulled in front of the wall by a ray, as the default camera does;
   - the list of what to check.
7. **Studio, one visit.** List the windows first (`studio.ps1 list`). Open the test place built from this branch through the helper (`studio.ps1 open -Session <name> -Place <path>`); if FULL, queue with `wait` and carry on with no-Studio work. The test place spawns an R15 player, so the stuck body in every film is an R6 bot. Bots are R6, and the clip registers in Studio from its module before it is uploaded. Prove it plays by data: no "not uploaded" warning, Length over 0, the clip in GetPlayingAnimationTracks, TimePosition moving. Turn the look on for the session from the command bar (`MoveFxConfig.WallStick.On = true` on the client). Then, in this order:
   - **B1. Textures at full resolution.** 4092, 4368, 4700, all 16 frames of 108, 3474 and 4283, each on a pale and a dark card, beside the 1-stud grid. Measure each visible fraction k, and confirm a Size S draws 2S studs. Settle 108's flipbook question (section 4.3).
   - **B2. Live particles.** Emit 5 particles at Size 1, then set Size 3 and Transparency 0.5. Record whether the live ones change. The busy-until pool makes it safe either way; record it for the notes.
   - **B3. One flake's flight.** Emit one slab at 26 studs/s, Drag 6, Acceleration (0, -4, 0), filmed side-on against the grid at 60 fps. Measure the stop distance and the sink. The halving law predicts 6.3 studs and about 1 stud/s. If it differs by more than a quarter, retune Drag and Sink to hit 0.8 to 1.5 bh of travel and under 1.5 studs/s of sink, and write the measured law into the vault's Particle Emitters note.
   - **B4. The card's plane.** A VelocityPerpendicular card on an Attachment whose up axis is the wall's normal lies flat on the face: not turned 90 degrees, not floating.
   - **B5. The crater against the floor.** A grounded bot stuck at 60 and at 95 studs/s. The crater's lowest point clears the floor by 0.3 studs. The bot's body, lifted by the clip, sits inside the crater. The crater's centre sits at the torso's middle (this checks Lift against the clip).
   - **B6. Walls.** Pale, dark and textured walls, each in sun and in the shaded bay: the hole, the lip and the flakes all read. The sloped wall: the card lies on the face. The pillar, the wall's end and the window: the crater shrinks or is skipped, and never hangs in the air.
   - **B7. The doubled show and the speed.** Set Studio's incoming replication lag to 0.15 s, then 0.25 s. Knock the R15 player into a wall from the command bar, through KnockbackService. Count the looks shown on the player's client (a debug counter in WallStickFx.show): it must be exactly 1 at each lag. Print the client's ks and the server's speed for the same stick: they should be within 10 percent.
   - **F1 to F3. Films, at real speed, 60 fps, from the game camera.** F1: the attacker's camera, a bot sent into the pale wall by the string's last hit (launch 80). F2: the same from the emulated victim's camera. F3: the attacker's camera on the dark wall at the gentlest stick (about 55 to 60 studs/s).
   - **Upload.** Upload WallStuck.rbxm through open_cloud_invoke (the research's step 5), in the same visit, after the films.
   - Save and close the window through the helper.
8. **No Studio.** Record the upload id (`animations/record_upload.py WallStuck <id>`). Put the films beside the reference (section 9). Commit and push the working branch. Send the films to the owner with the flaws named. Start the piece-reviewer in the background.

---

## 8. Quick checks, each with its pass line

### The look

- **Floor cut (checklist line 63).** In every film frame the crater is a closed round shape. Pass: nothing of it is below the floor line.
- **Floor seam (line 64).** Pass: every flake's middle stays at least 1.3 studs above the floor for its whole life (B3's measured flight confirms it).
- **Size against the reference (line 53).** The crater is 1.5 to 2 bh in open air, 1.5 bh grounded; slabs 0.2 to 0.52 bh; chips 0.07 to 0.15 bh, measured against the 1-stud grid. Pass: none is under the reference's range by more than a fifth.
- **White and dark walls (line 61).** Pass: on pale, dark and textured walls, in sun and shade, the hole, the lip and the flakes can be told apart from the wall in a real-speed film at game distance.
- **Reach against the body (line 62).** Pass: from the attacker's camera, no flake covers the stuck body's head or torso for more than 2 frames, and none starts inside the body's outline. From the victim's camera, no frame is more than a tenth covered by a flake.
- **Nothing random by accident (line 50).** Pass: the only random values are the three stated ones (the crater's rotation, the flakes' rotation and spin), and every throw point and direction is fixed.
- **Glow (line 52).** Pass: no layer is lighter than the wall it sits on, except the light-stone lip on dark walls, which is still lit, not glowing.
- **One reference, pro originals, whole-catalogue search, no bolt-ons (lines 48, 49, 56).** Pass by this plan's sources; the report lists each layer's original and texture.
- **Scales with speed (line 59).** Pass: films at about 55 and about 95 studs/s show a visibly smaller, fainter crater and fewer flakes at 55.
- **The flakes hang.** Pass: in the side-on film most flakes are still in the air at 1.0 s, have travelled 0.8 to 1.5 bh, and visibly slow within the first 0.2 s.
- **Shown once.** Pass: B7's counter reads 1 at 0.15 and 0.25 s of lag.
- **Lasts.** Pass: the crater is fully dark until the hold plus 1.0 s and gone by the hold plus 1.9 s.

### The body clip

- **knees.** `gold/anim/knees.py <bake.json> WallStuck`, by name, never by id (by id it prints a false pass). The hanging legs are above the standing line, so it should print 0. Pass: 0 clips on their heels, plus by eye: no foot in front of the top of its leg in any frame.
- **smooth.** `gold/anim/smooth.py <bake.json> new`. Pass: at most one stop (the hold is an intended one: say so), no kinks, spin under about 17 degrees per frame (keep the head's whip over at least 3 frames at 60 fps), arm through the body never.
- **flowcheck.** Pass: `-> FLOWS`.
- **roughness.** Pros sit at 0.03 to 0.06. Pass: inside it, or the excess explained.
- **bodystats.** Pass: no "!", or each one explained. A body pinned to a wall is outside a punch's range, so expect some, and say why each is right.
- **Limbs through each other (lines 35, 44).** The left arm across the chest is checked by number every frame: the forearm stays at least 0.5 studs in front of the torso's face, and no pair of limbs crosses.
- **Whole body (line 32).** Pass: in every beat every part moves, the hold included.
- **No dead tail (line 38).** Pass: the peel is still moving on its last frame.
- **Handoff (line 40).** Pass: the first frame blends from HitSkid and from AirTumble with no pop, and the last frame cross-fades into Stance with no snap.
- **Game legs.** `study/masterclass/tools/legs_in_game.py <bake.json> WallStuck`. Pass: the legs hang as keyed once LiveLegs' exemption is in.

---

## 9. Acceptance check

Lay F1 beside the reference at real speed, 30 fps against 60 fps, timed so their contacts match:

- our contact plus 0.03 s beside 3:51.767 (the crater's look, size and darkness);
- the middle of our hold beside 3:54.7 (the crater with a body in it);
- our flakes at 0.4 s beside 3:55.1 and 3:51.4 (the flakes' shapes, sizes, tumble and hang).

Make 10 fps sheets of both over the whole length, side by side. Write the differences as a list, each with its frame times. Our crater will be on screen for less time than the reference's 3.2 s; that is expected (section 2) and not a flaw.

It passes when:

- the crater reads at real speed as a hole broken into the wall, not a stain;
- it is there on the first frame, full size;
- the body reads as slammed and pressed in, not stopped;
- the flakes read as pieces of that wall: they slow, hang and tumble;
- nothing reads as dust, glow or a flash;
- the dark wall (F3) still reads as broken;
- every quick check in section 8 has passed.

Then send the films and the side-by-side to the owner straight away, with every flaw named plainly: how it was found, what probably caused it, and whether I'd fix or restart. Run the piece-reviewer in the background on this one piece, with the films, the sheets, the reference frames and this plan, and not my opinion of it. When its verdict lands, tell the owner in a few lines what it found and its verdict, as a recommendation. Don't act on a "restart" verdict: the owner decides fix or restart. Tiny one-change fixes, such as a single size or a single key, may be made before the owner sees it and are listed in the report.

---

## 10. Unsure items, and questions for the owner (each with my suggested answer)

### Questions for the owner

1. **The release.** In the reference the crater shatters because Ryu dives into it with a second strike. Here the release is a timer. Options: (a) no spill: the crater lingers 1 s and fades; (b) a small crumble of 3 or 4 chips falling from the lower lip as the body drops, which is my invention; (c) a shatter only when a follow-up hit lands on a stuck body, which would be a new mechanic. **My suggestion: (a).** It is the only option that is in the reference: the crater is still and whole until something hits it. (c) is a fine idea, but it is a rule change for you to decide.
2. **The hold length** (CombatConfig.Knock.WallStickSeconds 0.4). The reference holds about 3.2 s of screen time, cutaway included. **My suggestion: keep 0.4 for play** and let the crater carry the reference's hold: it stays 1.0 s after the body drops and fades over 0.9 s. If you want the body held longer, try 0.6 in a play test, not more.
3. **The gap** (CombatConfig.Knock.WallStickGap 1.1). **My suggestion: keep it.** The clip presses the body back by 0.45 to 0.5 studs, so it touches the wall without moving the real body.
4. **Bodies that hit the wall face-first.** The clip is made for a back to the wall. A body knocked from behind would press its face in. **My suggestion: turn the held body to face out of the wall for the hold** (only its facing, in MovementController's `stuck.at` and DummyService's `stuckAt`). A back-slam is the reference's pose and reads as slammed. It changes where the body faces for 0.4 s, so it is your call.
5. **The still crater** (checklist line 60, "big shapes move"). **My suggestion: accept it still.** A hole in a wall doesn't move, and in the reference it doesn't move for 3 s. The motion comes from the body and the flakes.
6. **The crater on grounded bodies** is capped at 1.5 bh by the floor, against the reference's 2 bh. **My suggestion: accept it.** The other choice is a crater cut flat by the floor, which fails the floor-cut check.
7. **No dust.** **My suggestion: confirm none.** The reference has none; both "smoke" moments were motion smears.
8. **Correcting the "Igris crater" note.** The CombatConfig comment, and any vault or plan line that took IQxr7 for a wall crater. **My suggestion: yes**, name ox-UqSuAV4w instead.

### Unsure, to be settled on the board or in the films

- Whether a particle Size of S draws 2S studs here, and each texture's visible fraction k (B1).
- Whether 108 is one shard turning or 16 different shards (B1).
- The real drag law (B3). The halving law gives the starting numbers.
- Whether changing an emitter's sequences changes live particles (B2). The pool is safe either way.
- That a VelocityPerpendicular card on an Attachment lies in the attachment's XZ plane (B4).
- Where the stuck player's camera ends up between the head and the wall (F2). The 2.5-stud cull is a guess.
- Whether AnimController counts bots as fighters, so the clip plays on them. Check before the visit by reading AnimController's fighter registration.
- Whether anything in AnimController restarts HitSkid or AirTumble during the hold.
- Whether the server's copy of a player's root still carries its speed when the request arrives (B7). The decay fallback covers it.
- The upload route from this worktree's `animations/export` folder. Only the main folder's is known to be approved in MCP Permissions. If it is refused, copy the one file to the approved folder.
- Whether the live Blender is free when the clip is keyed.

---

## 11. The critic's points, one by one

The 23 problems:

- 0, the evidence: the critic's sheets were used, and my own native-rate frames were added (section 2).
- 1, the contact beat misread: relabelled. The crater simply appears; the contact flakes are Ryu's breakout, borrowed as an ingredient (sections 2 and 3).
- 2, no smoke in the reference: no smoke or dust in the piece (sections 1 and 3).
- 3, the release caused by a second strike: put to the owner, (a) suggested (section 10, question 1).
- 4, the stale premise and the copied failed piece: the switch is kept, and the landing's failure is written down and shown not carried over (sections 1 and 6).
- 5, the dust shape: no dust, and no Cylinder shape anywhere (section 1).
- 6, the floor cuts the crater: the fit to the floor, clearing it by 0.3 (sections 3, 6 and 8).
- 7, the flakes falling into the floor: thrown upward from the upper rim, with the flight checked (section 4.5).
- 8, the drag law: the halving law is used and measured on the board (sections 4.5 and 7, B3).
- 9, the double show: the broadcast is ignored for one's own character, and tested with lag (sections 6 and 7, B7).
- 10, floorLook out of scope and white textured walls: WallStick moves below floorLook, and white textured walls use ROCK (sections 4 and 6).
- 11, sloped walls and wall edges: the real normal, and rim probes with shrink or skip (sections 6 and 7, B6).
- 12, the victim's camera: the flakes leave from the rim, and any flight within 2.5 studs of the camera is dropped (sections 3 and 6).
- 13, dark and textured walls: the colour rule is designed up front (section 4).
- 14, empty emitters and no full search: pro originals, and the whole catalogue searched, with rejections by number (section 4).
- 15, flakes too small: the visible sizes are inside the reference's range after the margin (sections 4.3 and 4.4).
- 16, the borrowed rim chunks: dropped, replaced by the reference's lip; the real range noted (section 4.2).
- 17, the light treatment: one treatment, every layer lit (section 4).
- 18, spin instead of tumble: Squash keyed over life, or a tumbling flipbook if 108 is one (section 4.3).
- 19, different players seeing different sizes: one speed at the wall for every viewer, and a band from 55 to 95 (sections 3 and 6).
- 20, rig reuse: the busy-until pool, up to 6 rigs, plus the board check (sections 6 and 7, B2).
- 21, small figures: the preload is line 1264; the hold is about 3.2 s with a cutaway (sections 2 and 6).
- 22, too thin a study: re-read at native rate and at 10 fps or denser over the whole length (section 2).
- 23, dropping the gate: not dropped; the piece has its own switch, off (section 6).

The 21 required changes:

- 0: section 2.
- 1: dust dropped.
- 2: section 10, question 1.
- 3: section 1.
- 4: section 6.
- 5: section 6, items 6 and 4.
- 6: section 6, item 6, and B7.
- 7: section 4.5 and B3.
- 8: sections 6 and 8, B5 and B6.
- 9: sections 3 and 6.
- 10: section 4 and B6.
- 11: section 4 and section 6, item 4.
- 12: sections 4.3 and 4.4. The spill is dropped from the default build (option (a)).
- 13: section 4.2.
- 14: section 4.
- 15: section 4.3.
- 16: sections 3 and 6.
- 17: sections 3 and 4.3.
- 18: section 6, item 2.
- 19: section 7.
- 20: section 2 and section 6, item 6.
