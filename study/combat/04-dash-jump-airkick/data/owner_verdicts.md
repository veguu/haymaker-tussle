# Piece 4: the owner's words, word for word

## Before building
- Air kick body drive (question from the brief): picked "Lunge down (Recommended)": the kick adds a short down-and-forward
  push along its line.
- Mid-build: "make sure to make all anims and other art in blender"
- Mid-build: "oh and for vfx, use from the library instead of making your own. also, this and the blender rules should be
  universal for all chats, can it be a skill or something?" (put in the global CLAUDE.md, "Art rules")

## First try (build move-6)
- "ok i want the dash to be more forward-directional, so itll be stronger, more brief, but you cannot turn very easily
  because theres a LOT of friction. dont make it so you cant turn at all though. also the jump is too weak right now,
  doesnt go as high or as far as it should"

## Second try (build move-7)
- "ok the jump is too strong right now, should be more like a bounce so it shoundt be so fast. also you should be able to
  control the direction mid air"
- Changes the brief: the brief said the arc carries on with no air control; the owner wants air steering.

## Third try (build move-8)
- "its good" (the mechanics: sharp dash with turn friction, bounce jump with air control, air kick with lunge and bonus)

## Jump animations in game (build anim-1, 2026-11-27)
- "the jump looks sorta strange, looks less like a jump and moreso like a freefall animation. also i cant really see the
  kick difference. the body should spring up, especially the legs. the arms can either go up, over the torso, parallel
  to the shoulders, or just a little higher than normal, uup tou your discretion. however, it should be a vertical
  change rather than rotating/ going out horizontally, and also the arms should change depending on where you are in
  the jump instead of being static. also for the kick, i want it to be like a falling kick that changes your jump
  animation to make it clearly distinct. you can make it a roundhouse kick if you want"
- Changes the earlier pick: the kick is no longer "same as the old one" (the old heel-down KickDown); it is a falling
  kick, clearly distinct from the jump, roundhouse allowed. (The kick had no animation yet when this was said.)
- On the JumpArc key poses: "ok well first, by spring motion i mean the body and legs have to be squished first and THEN
  spring up, otherwise its not really like a spring. normally when people jump up high they have to prepare themselves
  by sorta crouching and then fully elongating their legs and torso. also, i made a mistake. the arms should move
  vertically up, they should raise on the horizontal axis, like a T-pose. whether the arms go slightly above or below
  the T pose is up to you but the movement of arms should be on the side, not the front"
- "also i mean the legs and torso should sink down in like a crouch-like pose, and then spring up, not just suddenly
  going up"
- Changes a mechanic: the jump now crouches on the ground first (Jump.SquatSeconds, 0.1 s) and the impulse fires at
  the end of the crouch, not on the press.
- On the crouch (JumpSquat block): "ok the crouch is kinda weird, the torso is fine but the arms shouldnt be rotated
  alongside the torso, the fists should be facing a little forward instead. next, the arms shouldnt be positioned behind
  the torso but in front." + 4 R6 crouch pictures (filed in the vault VFX Reference Library, "Jump CROUCH") + "the
  legs************** shoudlnt be behind torso"
- On crouch v2: "both legs should be planted on the ground, and should be rotated inwards towards the torso not out.
  still should be positioned vertically forward"
- On crouch v3: "the legs arent rotated inwards, the feet are still flared out not in" (measured: left toe 7 deg out,
  right 2 deg in, relative to the body; v4 twists both to ~12 deg in)
- On crouch v4: "the feet are still poitning outward, i want them poiting towards the torso" (read as the side view:
  shins with the knee end forward and the foot slanting back under the body; the twist of v4 is undone)
- Crouch v5 (knee ends forward, feet slanting back toward the body, no twist): "Yes, smooth them"
- On the jump v3 video: "ok once again, during the landing the feet should be rotated inwards so that the feet are
  actually planted on the ground, doesnt really make sense to land on your heels. also, i think the crouch should have
  a longer windup, at least 0.5s" + a screenshot of the landing from the side (legs reaching forward, landing on the
  heels)
- Changes a mechanic: Jump.SquatSeconds 0.1 -> 0.5 (the body leaves the ground 0.5 s after Space).
- Landing into the crouch (flat feet) and the 0.5 s crouch, key poses: "Yes, smooth them"
- On the jump v4 video: "ok the problem is that the sinking feet seems like a random animation shift, the falling should
  lead into the sink. in the frame right before landing, the legs are positioned pointing outwards, and are below the
  torso. heres a reference for what a roblox anim pack has jump and fall anims . its r15 so its not really the same
  jointwise but in both the jump and the fall, you can see the feet are still pointing behind the torso, and the leg
  joint is placed slsightly in front of the torso" (+ a crop of our landing frame and 2 R15 stills; filed in the vault
  library, "Jump and FALL in the air")
- Jump v5 video (shins through the jump and fall, the fall flowing into the sink): "Yes, put it in Studio"
- On the 0.5 s crouch in game (anim-2): "ok nevermind lets revert the crouch length wayy too long" -> back to 0.1 s

## anim-3 -> anim-4 (2026-11-27)
- "ok nevermind lets revert the crouch length wayy too long" -> Jump.SquatSeconds back to 0.1 (anim-3).
- On anim-3: "the transition between fall and land is not smooth at all, also i think the arms go up a little too much
  in the jump". Causes found: the fall's last pose had the torso facing straight while the landing's first had the
  stance turn (-12 deg, head +6) -> a turn snap; a running landing was played at weight 0.35 straight away (pose jumped
  from the full arc to mostly the run); touchdown -> sink in 4 frames. Fix (anim-4): REACH DOWN is now exactly the
  landing's first pose (turn eases in from FALLING, legs up 0.3 so the pelvis stays up at contact: vault "Locomotion
  Clip Lessons - Jump, Sprint, Idle"), the landing starts at full weight and eases to 0.35 over 0.15 s when running,
  sink at f7 (was f5), fade 0.06. Arms ~16 deg lower at RISING/TOP/FALLING.
- On anim-4: "ok i think the body snaps to the idle anim too fast". Cause: the 0.43 s landing rose fast and then cut
  out at its end straight onto the looping Idle (wherever the Idle was in its loop). Fix (anim-5): SETTLE f14 (weight
  stays down), UP f30, Idle f0 at f44 (0.72 s); the landing fades out over its last 0.25 s into the Idle.
- On anim-5: "ok its good, but we need to do that for the running anim too". Fix (anim-6): a running landing (or
  starting to run during one) keeps full weight 0.12 s through the sink, then eases toward 0.35 over 0.4 s, then the
  end fade takes it to 0: the Sprint takes over gradually instead of within 0.15 s.
- On anim-6: "Feels right". Jump animation APPROVED (crouch 0.1 s, arc, landing into Idle and Sprint).

## Air kick animation (2026-11-27)
- Picks: "Falling roundhouse (Recommended)", "Half twist (Recommended)". Block v1: "Yes, smooth them".
- On the v1 video: "it snaps back to the idle too much. typically the kick would have some extra spin at the landing
  and then ease back forward" + 3 references (iYCk2J-Pn0o, qOBgy-EzkE4, HcJkVg1O0uc; vault VFX Reference Library
  "Spin kick"). v2: over-spin with the leg still out (f24), then KickLand: low twisted landing (115 deg) easing back to
  the front over 0.72 s. On the v2 video: "Put it in Studio" (build kick-1).
- On kick-1 in Studio: "Looks good". Air kick animation APPROVED.

## Dash animation and the Idle fix (2026-11-27)
- Pick: "Low lunge, fists up (Recommended)". Corrections in order: blue (lead) leg planted, feet bent in toward the
  torso; orange leg slanted back more; legs ROTATED back on the hips, not shifted off them; blue leg rotated back too;
  "legs just go back and slide back in place": in-betweens for the push-off and the stop; coil "like a runner bracing
  for a sprint or a swimmer"; lead leg pushed forward as a stop (foot NOT tilted out, NOT tilted forward: placed
  forward on the horizontal axis, legs in front of the torso); torso tilted further forward; "coil is a little too
  much"; "feet arent planted... must look like a skid" (per-frame floor plant, one solver per planted leg); "skid stop
  shorter, dash portion more distinct" (v12: drive held f12-f20 at 60 deg lean, skid f24-f32, idle at f48 = 0.8 s).
- Idle: "the blue leg should have its foot planted... only the heel is because it is tilted forwards". v2 stood both
  legs vertical: "nonono you did the opposite, i want the blue leg aligned with the orange". v3: blue leg copies the
  orange leg's world direction and roll from its own hip; v4: both legs 0.25 forward, no rotation.
- On dash v12 + Idle v4: "Put them in Studio" (build dash-1).
- On dash-1 in Studio: "the landing is good but i cant diffenrtiate the dash from the landing, i see the leg planted
  during the leap". v13 swung the lead leg forward in a real flight: "both legs should be backwards, dont make it swing
  forwrd it looks off. at least make it so the knee is further than the foot otherwise it looks like a slide". v14: both
  legs trail back, feet off the floor f12-f20. Then: "i want the blue leg ahead (horizontal wise, dont need to rotate it
  any angle than backwards), but the knee is further out than the foot". v15: the blue leg moved ~1 stud forward along
  the floor (world horizontal), angle kept. Then: "i want the landing to be more smooth and less snappy to cleanly ease
  into the idle/run anim". v16: recovery f32-f62 (rise, settle at 80%, Idle), 0.4 s end fade, running: eases to 0.35
  after the skid over 0.5 s. "Put it in Studio" (build dash-2).
- On dash-2 in Studio: "shorten the dash end time so the legs are able to quickly return running". v17 (dash-3):
  recovery f32-f50 (RISE f38, SETTLE f44, Idle f50, 0.82 s), 0.3 s end fade; a running dash eases to 0.2 from mid-skid
  (t 0.45) over 0.25 s.
- On dash-3 in Studio: "Looks good". Dash animation APPROVED (and the Idle fix with it).

## Dash VFX (2026-11-27)
- First layer: "Wind streaks (Recommended)" (from the RSB "NEW dash VFX" reference, xMybWUghySg). Texture from the
  library board: "C study Trail (Recommended)". Mid-build: "wait actually, i want it to be more like a sonic boom or
  something tbh, supposed to be quite a strong dash", then "actually nvm, rsb is fine".
- On dashfx-2 in Play: "Looks good". Wind streaks layer APPROVED.
- Second layer: "Foot puff (Recommended)": SwirlPuff at the push-off and at the skid; shown alone (dashfx-3).
- On dashfx-3 (SwirlPuff): "i dont like the puff, can you check our library for smt good". From the library board
  (art/out/dash_dust_board.jpg, 20 dust/smoke textures): "16 Yona Smoke2 4x4" (dashfx-4).
- On dashfx-4: "i dont think the landing should have smoke. if you want though, you can add a small ring dust around
  the legs that quickly dissappear, dont think it needs to be a flipbook though just regular clouds that take the color
  of whatever youre standing on". dashfx-5: push-off keeps the Yona smoke; the skid gets a ring of 10 single-image cloud
  puffs (cyncxx "smoke", 1084987899) coloured and lit like the floor, gone in ~0.35 s.
- On dashfx-5: "its a little too thick, i want it to be an actual ring but just around the legs. shouldnt bee too
  thick and should just be comprised of a bunch of little dust clouds". dashfx-6: 26 small puffs (0.6-1 stud across)
  at 0.9 studs round the legs, all drifting out ~0.6 studs at one speed, no spread: a thin ring.
- On dashfx-6: "its too small, its be wide enough to be around both legs at the start and then slightly expand. also,
  i dont want it to be in a perfect ring shape cuz it looks unnatural. also its a bit hard to see right now". dashfx-7:
  30 puffs starting 1.5 studs out (+-0.35), expanding ~1 stud; angle, distance, height, size and speed varied per puff;
  floor colour lightened 35% toward white, near-opaque at the start.
- On dashfx-7: "i dont want it to move so fast, and also the individual dust should be darker and also smaller".
  dashfx-8: speed 2.2-3.6 with Drag 3 (same ~1 stud spread, gently), life 0.45-0.6 s, puffs ~0.55-1 stud across (38 of
  them), floor colour darkened 30% toward black.
- On dashfx-8: "its too dark now, also the ring itsself is too big, i just want it to be BARELY big enough to cover
  both legs. also i want it to follow your legs so that the dust doesnt get left behind when you run. it should stop
  following your legs after the dash anim finishes though". dashfx-9: ring starts 1.05 studs out (+-0.12), spreads
  ~0.5; floor colour darkened only 10%; puffs LockedToPart on the root; lives 0.32-0.42 s so all end before DashLunge
  ends (skid at 0.38 s + 0.42 < 0.83 s).
- On dashfx-9: "i think its a little misplaced, should be directly under the center of the torso, or between the 2
  legs. also its just a little too small rn and a little too dark". dashfx-10: centred under the root, starts 1.3
  studs out, floor colour 10% toward white.
- On dashfx-10: "a little bigger". dashfx-11: ring starts 1.6 studs out.
- On dashfx-11: "Looks good". Foot dust layer APPROVED (Yona smoke at the push-off, floor-coloured dust ring at the skid).
- On dashfx-12 (streaks + dust together): "Looks good".
- Third layer: "Dash after-images (Recommended)": copies of the body in its own colours, one every 0.06 s through the burst, shown at 0.55 transparency and faded over 0.3 s; judged alone (dashfx-13).
- On dashfx-13: "clothes are not there and also the limbs have a weird lego texture thing". dashfx-14/15: each
  after-image is a copy of the whole character model (Humanoid, Shirt, Pants, BodyColors, face, accessories) so R6
  clothing draws; joints, scripts, effects and the ControllerManager stripped; surfaces smooth; face fades too.
- On dashfx-15: "i think the after images should only show at a certain speed, looks weird when they show up when ur standing still". dashfx-16: a ghost is stamped only while the body moves >= 90 studs/s (standing dash peaks ~70, running ~155).
- On dashfx-16: "Looks good". After-images layer APPROVED.
- On dashfx-17 (all three layers together): "Looks good". Dash VFX APPROVED.

## Jump VFX (2026-11-27)
- Next after the dash: "Jump dust (Recommended)"; look: "Reuse the dash dust (Recommended)" (take-off: the approved dust
  ring; landing: the same ring a bit wider; take-off first). jumpfx-1: take-off ring on the floor where a real jump
  leaves it, not following the body.
- On jumpfx-1: "bigger". jumpfx-2: take-off ring starts 2.2 studs out (the dash ring is 1.6).
- On jumpfx-2: "the smoke should also be bigger and make the ring a lil bigger to accomodate". jumpfx-3: take-off puffs 1.6x the dash ring puffs, ring 2.6 studs out.
- On jumpfx-3: "Looks good". Take-off dust APPROVED.
- jumpfx-4: landing ring alone (take-off off): take-off size puffs, 2.9 studs out, riding on the body like the dash ring.
- On jumpfx-4: "i want the landing dust to not follow your body, also i want both the jumping and landing to only show
  at a certain speed. or maybe is it possible to scale the size of the smoke and ring based on your momentum?".
  jumpfx-5: both on, landing stays on the floor; ring and puffs scale with flat speed: none below 8 studs/s, 45% just
  above, full approved size from 55 (run top).
- On jumpfx-5: "Looks good". Jump dust APPROVED (take-off and landing, speed-scaled, on the floor).

## Air kick VFX (2026-11-28)
- Next: "Air-kick VFX (Recommended)"; look: "I'll send a reference": 4 pictures + 5 videos (vault library "Kick VFX"),
  "dont make it too big tho", "these are just add ons, im sure theres a few kicks in our past references".
- First layer: "Swing arc (Recommended)", texture "I Euphoric proj. trail (Recommended)". kickfx-1: one Trail on the
  right foot (ankle to shin), pale blue-white, Brightness 3, 0.14 s life, on from the chamber to the over-spin.
- On kickfx-1: "ok its hard to see, i think the punch vfx appears when you kick". kickfx-2: the punch swing (PunchWind)
  ignores "start" events of kind "kick", and a kick's landing skips the punch hit (PunchHit); the arc band covers the
  lower ~1 stud of the leg, life 0.2 s, Brightness 6, more solid.
- On kickfx-2: "hmm for some reason its not really an arc, looks like a bouncing ball or something. also i think its
  too bright". kickfx-3: the world Trail recorded the jump and lunge path; now the foot's sweep is recorded relative
  to the body and drawn as one curved beam on the body (PunchSwing.limbRibbon, no world drift), 0.8 studs wide,
  Brightness 2 (was 6).
- On kickfx-3: "too small, no longer a trail. looks more like some leg attachment". kickfx-4: arc life 0.2 -> 0.45 s (keeps far more of the sweep), width 0.8 -> 1.2 studs, Brightness 2 -> 3.
- On kickfx-4: "the trail itself is way too short". Measured: the foot only travels ~7.7 studs round the body in the whole kick. kickfx-5: the arc is drawn from a point 1.2 studs past the foot along the leg: its path 11.6 studs.
- On kickfx-5: "i mean the trail itself is too short that its hard to notice, also the trail is no longer attached to
  the foot. is the trail active from the moment the kick is pressed? and how quickly does it disappear". Answer: it
  started 0.08 s after the press (chamber) and drew to 0.4 s; each bit lasted 0.45 s but was half see-through and
  thinning by 60% of that. kickfx-6: back on the foot, drawn from the press, life 0.6 s, solid and nearly full width
  to 75% of its life, then fades.
- On kickfx-6: "ok honextly i think it was best the way it originally was" -> "kickfx-1, the very first". kickfx-7: KickFx back to kickfx-1 exactly (plain Trail on the foot); the punch-VFX skip for kicks kept. PunchSwing.limbRibbon kept but unused.
- On kickfx-7: "Looks good". Kick swing arc APPROVED (the kickfx-1 trail).
- Next kick layer: "Hit burst (Recommended)"; from the board art/out/kick_hit_board.jpg: flash "S1 Star (Recommended)",
  spark lines "L4 Needle (Recommended)". kickfx-8: on a kick's landing on a target, a star flash (1.3 studs, 0.1 s) and
  10 needles along the kicker -> target line (35 deg spread, 40-70 studs/s, 0.12-0.22 s); the swing arc off while judged.
- On kickfx-8: "cant see it". The server log showed real kick hits, and a forced kick hit (server-sent start + land)
  made the burst: it fired, but sat inside the target's torso, tiny and 0.1 s long. kickfx-9: moved 1.2 studs toward
  the kicker (the target's facing side), drawn in front (ZOffset), star 2 studs / 0.16 s, 14 needles 0.5 / 0.18-0.3 s.
- On kickfx-9: "are the sparks going straight? and they are too fast and too small. also the star looks to static,
  should like burst or somemthing". (Yes: straight, in a 35 deg cone.) kickfx-10: needles 12-22 studs/s, size 1.1,
  60 deg fan, 0.22-0.36 s; the star pops (0.15 -> full in 20% of its life), spins, shrinks; a second star turned 45 deg,
  1.3x, pops 0.03 s later.
- On kickfx-10: "i think the sparks need to be longer". kickfx-11: needle Squash -1.5 -> -3 (stretched much further along the flight).
- On kickfx-11: "i think they are too transparent, hard to see". kickfx-12: needles solid to 85% of their life, LightEmission 1 -> 0.3 (mostly opaque white, not pure glow), Brightness 3, size 1.1 -> 1.6.
- On kickfx-12: "we might have to change the texture"; from the board: "L9 Dash (Recommended)". kickfx-13: sparks use L9 Dash (85386021122744).
- On kickfx-13: "too slow, too thick, and alsso they dont really glow at all. i think you should have them fast but mess around with drag to make it still visible". kickfx-14: sparks 60-100 studs/s, Drag 10 (burst ~6-10 studs, slow, linger to 0.45 s), size 0.9, LightEmission 1, Brightness 6, solid to 70% of life.
- On kickfx-14: "ok theyre too big and travel way too far. plus i think we just need to make it look a lot better its
  pretty plain". kickfx-15: sparks size 0.55, 45-75 studs/s, Drag 15 (~3-5 studs). Picks to add (one at a time): "Hot
  glow core", "Glint dots", "Thin hoops". Then: "you should also check our reference library, imsure there are more
  kicks": V01 E7 / held kick, V02 E1 / E2 and the Jotaro vs Dio kick filed as a library row (hits POP at full size on
  frame 1, contact glow, sparkles drifting up, thin arcs round the kicker). kickfx-16: hot glow core (S4 Core, warm white,
  1.6 studs, 0.12 s), popping at full size on frame 1.
- On kickfx-16: "still too big, i think we should focus more on reviewing refs to copy because it doesnt seem like
  coming up with one ourselves is working right now". c9ez studied at 30 fps (data/kick_refs/c9ez_*); picks: "Light hit
  (Recommended)", "Our white/pale tints". kickfx-17: a copy of c9ez's light hit: core + 14 rays (0-0.07 s), 2 thin hoops
  (+1 frame), 6 flecks (+2 frames), 3 smoke puffs (+3 frames, ~1 s).
- Owner: "also, we are using the texture from our library, right? from the vfx we studied in studio". NO for some:
  the boards' S1 Star, S4 Core, L4 Needle, L9 Dash, and the dash streaks' "C study Trail" (109014223427549) are our own
  piece-3 Blender textures (Config.Vfx), mislabelled "library" on the boards. Kick hit swapped to studied-library
  textures: Twist glow 187823474, Ampro Shards1 13802469635, Yona Sparks 6763809313 (hoops Ampro, smoke Yona already).
- Owner: "i think we should get rid of all our blender made vfx, should focus just on our library. i can provide more
  vfx if you want"; dash streak pick from the studied-library board (art/out/dash_streak_board_library.jpg): "T8
  slash-blue wind (Recommended)"; punch VFX: "Yes, replace them too", then "to be honext, i wanted to replace our punch
  and swing animations already; the current result was good practice but not what i want considering that there will be
  multiple classes with different m1 vfx and i dont want the starter kit to be TOO flashy" (so the punch VFX are not
  re-textured; they get replaced later). dashfx-18: dash streaks use 14050906710.
- Owner: "also i just added a whole bunch of new textures to our library, can you see them?": 48 files in
  assets/vfx_library/textures (3 batches, README with grids and uses; not uploaded to Roblox yet).
- "Yes, upload them": 48 textures uploaded (ids in assets/vfx_library/textures/README.md). They were not 1024 x 1024,
  which Roblox needs for flipbooks: "Yes, resize and re-upload": all stretched to 1024 x 1024 (roblox_1024/) and uploaded
  again; README ids replaced, Custom-grid note added. "Redo the kick hit": kickfx-18 = the c9ez light-hit copy on the new
  textures (fan_burst_white_soft core, lens_glint_white, Ampro spike rays, crescent_outline_faint hoops 5x5,
  capsule_streak_white flecks 4x5, smoke_swirl_pale 5x5).
- On kickfx-18: "remove smoke, make sparks a lot sharper". kickfx-19: smoke removed; sparks = Yona Sparks lozenge 6763809313 (studied library), Squash -2.5, size 0.3 -> 0.05.
- On kickfx-19: "make it bigger, not huge but medium sized". kickfx-20: every size and speed x1.5 (HIT_SCALE).
- On kickfx-20: "sparks still not sharp enough, look like pills. also the whole vfx looks too static, feel like they all need to do something to show true impact thats really good". kickfx-21: sparks = Euphoric Line1 8985611391 (needle tips); motion on every layer: core pops 1.7 -> 1.3 -> 0 spinning, glint 0.6 -> 1.8 -> 0, rays 40-70 studs/s with Drag 10 and Squash -4 -> -1, hoops 0.6 -> 1.9 spinning opposite ways (250-450 deg/s), sparks 25-45 studs/s, Drag 6, falling.
- On kickfx-21: "too many sparks, they are all still too round too and they travel too far. i want them to be acutually thin but they look so thick and round". kickfx-22: rays 14 -> 6, sparks 6 -> 4; narrower (rays 0.3, sparks 0.22 before the 1.5x scale), Squash -3 (thinnest), Brightness 5 -> 2 (less bloom), slower with more drag (rays 25-40 / Drag 14, sparks 16-26 / Drag 12).
- On kickfx-22: "still too hard to see, looks like a mess of random stuff bound by a circle. i think we need to focus
  more on copying the references, the impact doesnt really look good". Pick: "c9ez light hit (Recommended)" to copy
  exactly. c9ez fetched at 1080p / 60 fps and measured (data/kick_refs/c9ez_light_measured.md). kickfx-23: rebuilt as an
  exact replica of the measured layers (core, rays as thin lines through the centre, soot, 2 tilted rings, dark streak out
  the back, jagged star), sizes from the body height, KickFx.slow for slow-motion photos.
- kickfx-24..26: three photographed side-by-side rounds against c9ez (art/out/kick_compare/, side_by_side_v25.jpg):
  rings sized x1.6 (texture margin), glow drawn in front of bodies, rays to a thinner needle, the jagged star from 4
  crossed spikes, rings shorter, the dark streak level at contact height. kickfx-26 built but not yet photographed
  (Studio's view went black again).
- kickfx-27 (rays drawn mostly opaque, spiky star x2, streak longer and thinner): built and stamped, NOT yet photographed or tried. Owner: "wait i have to sleep, think we should save".
