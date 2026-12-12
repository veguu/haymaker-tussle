# 8. Moonburst, third version (rebuild, 2026-12-06)

A practice piece: no owner review of this plan is needed, but it is written in full so the build, the reviewer and the owner judge the same thing.

## Why it is rebuilt

The owner on the second version (`films/8 Moonburst.mp4`): "same problems; player too close, move happens to fast. also theres not much sfx, like no windup sfx and i would assume there should be like celestial sounds to fit the moon theme rather than just a plain impact", then "i think the sound selection is just poor".

"Same problems" points at Cube Spike and Thunder Fall, where the owner said the same two things. In both, "too close" meant the gap between the fighter and the target ("the player is tooo close to the target so that it feels less impactful", Thunder Fall; "theyd get caught up in the explosion", Cube Spike), and "too fast" meant there was no time for a beat to be seen or a sound to play. Measured on the old film: the target stands 17 studs away; the crescent is born at frame 49, thrown at 54, caught at 74 and punched at 107, so the whole story from release to burst is 53 frames, under a second. The wind-up has no hold at all: the crescent is drawn and gone in about a tenth of a second at full size. The fighter ends the move standing in the middle of the burst. The sound is three pieces (a sweep, a block hit, a burst), none of them moon-like, and nothing before the throw.

What stays (approved direction, the owner's earlier notes on this effect): a glowing solid mesh core with particles round it, size tweening on the crescent, thick mesh rings for shockwaves, particles for flying bits, everything that flies glows, drawn glow because play at graphics quality 2 has no bloom, night so the light reads. The story of the second version stays too, since it had no complaint of its own: throw a glowing crescent, the target holds it back, the fighter runs in and punches it through, and it bursts.

## Research and references used

- The owner's download `SlashboomOSjax.rbxl` (vault `63 VFX Creation/VFX Reference Library.md`: "Flying green slash that explodes into a star"): the crescent, its green and gold, the burst. Kept from the first two versions.
- The owner's `InkSwingOSByMarcid.rbxl` spin, which they called one of the best: measured frame by frame for this plan. It coils for 27 frames (the chest turns 111 degrees away, the throwing hand wraps across the front, the free hand goes high behind), barely pauses (27 to 30), then whips 260 degrees in about 21 frames, the fastest part 180 degrees in 12 frames (36 to 48), and drifts on into a low follow-through with the chest tilted 30 degrees and the back nearly to the target. Its whip is the body of the throw here; its coil is not slowed, a hold is added after it.
- The vault's pacing lesson (memory `pacing-before-sound-impact-needs-time`, and `56 Field Notes/Session Review - Cube Spike re-timed ...`): the startup and charge stay quick; the added time goes into the HOLD between the power being ready and the release, with the body straining to hold it, and a little on the hit itself. The release stays fast. Bodies move at real speed; added time is filled with things to see, not slow motion.
- Distance: the same complaint was fixed on Thunder Fall by going from 9.6 to 15 studs (about one and a half times) and on Cube Spike by doubling (20 to 40), which the owner then called an extreme (memory `dont-jump-to-extremes`). Here: 17 to 26 studs, one and a half times, the Thunder Fall step.
- Body sources, as study material for poses (memory `learn-r6-principles-not-copy-clips`; the poses are re-timed, re-placed and keyed onto our beats in Blender with my own holds and strain): the ink swing (coil, whip, follow-through), the game's own `Stance`, `Sprint`, `Brake` and `HitSkid` clips (`src/shared/Config/AnimClips.luau`), the toolbox `Blocking` clip (103985516704489) for the catch, and `HeavyHitAnim` and the game's `AirTumble` for the target being thrown.
- Celestial sound: the vault's sound references, `TSB Cosmic Garou trailer, sound effects only` (`O_x9k2vtnWc`, "how much sound a cutscene has") for how dense a cosmic move's sound is, and the Mystbloom note (soft, magical, climbing in pitch) as the nearest thing the owner has liked for a magical theme. Those are references for character, not sounds to copy.

Which parts are mine (invention, not from a reference): the strain hold, the target's push-back and its length, the fighter being blown back out of the burst, the fold before the burst, the whole sound plan.

## The new timing, beat by beat (60 frames a second, 340 frames, 5.7 s; old: 182 frames, 3.0 s)

**Stand, 0 to 12.** The fighter stands in the game's fighting stance facing the target 26 studs away, breathing. The target, grey, in its own stance.

**Coil and moonrise, 12 to 42 (half a second, as quick as the ink swing's coil).** The chest turns away from the target until it faces back over the left shoulder, the right (throwing) arm wraps across the front of the body, the left arm goes up and behind. The weight drops onto the back leg and the knees bend. A thin green crescent draws itself along the throwing arm, starting as a sliver at the hand on frame 16 and growing behind the arm to full size by 42. Small gold specks drift in toward it.

**The hold, 42 to 96 (0.9 s, new).** The power is ready and the body is holding it back. Never still: the hips sink a little further in two small pulses (about 0.15 and then 0.1 studs), the back heel grinds round, the throwing arm trembles (a few degrees, quicker towards the end), the chest twists a few degrees further away, coiling tighter, the head turns to look over the shoulder at the target. The crescent at full size hums: it swells and shrinks a few percent, its glow gets brighter through the hold, and the gold specks spiral into it faster and faster. The camera is low in front so the coiled body and the crescent fill the left of the frame with the target small in the distance. This is where the wind-up sound lives.

**The throw, 96 to 108.** Everything unwinds at once, the ink swing's whip: the hips first, the chest whipping round about 250 degrees, the arm last and widest. The crescent leaves the hand at 104 as it passes the front. The body drifts on into the low follow-through with its back to the target, looking over its shoulder (108 to 130).

**The flight, 104 to 136 (0.53 s).** The crescent flies 22.5 studs standing upright, turning a little, snapping open past its size as it leaves and then stretching, with faint copies behind it, cutting a glowing line into the floor and lifting green dust. About 42 studs a second, a bit slower than before (51), so it can be seen crossing the gap.

**The catch and the hold-back, 136 to 200 (just over a second, longer than before: 33 frames).** The target sees it coming at about 110, steps the right foot back into a brace by 128 and takes the crescent on both forearms at 136. It is pushed back about 3 studs, fast at first and slowing (half of it in the first 12 frames), heels digging in, then holds. The crescent squashes on the guard, shakes and grinds, sparks spraying past the arms, dust off the heels, its glow pulsing. The arms shake; the target sinks lower.

**The run, 138 to 196.** The fighter comes out of the follow-through, turns and sets off at 140, sprinting about 23 studs in four long strides (about 30 studs a second), the right fist starting to glow gold from 176. The last stride plants hard at 192 and the fist cocks back (192 to 202): a short second hold of about ten frames, the fist burning gold, the body loaded behind it.

**The punch, 206.** A straight right drives into the back of the crescent. The body follows through behind it.

**The fold, 206 to 220 (new, a held impact of a quarter second).** The crescent is squeezed smaller and brighter around the fist, the green turns gold, light and specks are sucked into one point, the glow all round darkens. The sound drops to almost nothing.

**Moonburst, 220.** Two frames of white, then a gold and green dome, three thick mesh rings, many small glowing crescents flung out and drifting down, a ray burst. The target is thrown far back and up (about 30 studs, landing at about 272, then tumbling to a stop by 300). The fighter is blown back too, in an upright skid of about 6 studs over 24 frames (the game's knockback is an upright slide), so after the burst they are well clear of it, not standing inside it.

**Afterglow, 244 to 340.** The fighter rises out of the skid and stands, chest heaving, watching the small crescents and the gold glitter fall through the night (whole body: the head looks up, the chest follows, the arms hang and then the right hand opens). The burst's sound rings out whole.

## The distance and the camera

The target starts at 26 studs (old 17). The camera is keyed in Blender, pose by pose on its own timeline with curves, and exported as a baked track (every frame's position, aim, lens), then played by the scene as `MoonCam`:

1. 0 to 100: low in front of the fighter and to the side, the coiled body and crescent large, the target small in the distance so the gap is felt; a slow push in through the hold.
2. 100 to 140: the throw comes past the lens, then the camera swings to run beside the crescent's path and settles beside the target for the catch.
3. 140 to 206: wide from the side, both bodies in frame, so the run across the whole gap reads; it closes in a little as the fighter arrives.
4. 206 to 220: in on the fold, both bodies at the edges.
5. 220 to 340: pulls back wide behind the fighter's shoulder: the fighter small and dark skidding back at one side, the burst filling the sky, then the falling crescents.

Before recording, print every key's off-aim angle for each subject and the camera's speed per frame (the Cube Spike check).

## Effects

Rebuilt only where the retime or the distance needs it, in `tools/fx_moon.py`: every timing constant follows the new beats; the crescent's growth, hum and specks get the hold; the flight path follows the new distance; the floor cut and the heel sparks move to the new places; a gold fist glow for the run's last stride and the cocked fist; the fold is now 14 frames instead of 2; the burst keeps its layers but its rings and crescents are timed to play out over a longer afterglow (the small crescents fall slowly for two seconds). The fighter's skid gets the existing step sparks along its feet.

## The sound, beat by beat

One complete sound per event, each its own kind, quiet between them. The theme is the moon and the stars: airy, glassy, shimmering, bell-like, with body underneath so nothing is a thin ping. The burst is the loudest.

1. **Wind-up, 12 to 104 (about 1.5 s).** A celestial charge: a rising airy shimmer with a soft body, glassy or bell-like twinkles on top, building through the hold, cut at the release. Searched as "celestial", "moon", "star charge", "magic charge", "cosmic charge".
2. **Throw, 104.** A bright magical sweep with a short ringing tail (not a plain whoosh): "magic slash", "crescent", "moon slash".
3. **Catch and grind, 136 to 200.** An energy clash on the guard that holds and crackles while the crescent is pushed back: "energy clash", "magic block", "energy hold".
4. **Punch, 206.** One heavy anime punch, short, the fist family's character.
5. **Fold, 206 to 220.** Almost silent: the tail of the punch dies, a soft reverse suck into the burst if a sound has one built in.
6. **Moonburst, 220 to about 330.** The biggest: a celestial explosion with body and a long shimmering tail of chimes, played whole: "celestial explosion", "star explosion", "cosmic explosion", "galaxy".
7. **Falling glitter, 250 to 330.** Only if the burst's own tail does not carry it: a soft twinkle.

Source: Roblox community audio searched with plain words across all creators, 30 or more results deep, the creators who already gave good sounds first (GleonoffG, BWMixezz, FooledPulse), recorded in one Studio play test, ranked with `verdicts.py taste`, then picked by fit to the frames (its loudest moment on the event's frame, it ends when its picture ends). Real-life foley is left out (the owner wants the exaggerated anime feel).

## What must be true (the acceptance check)

- At real speed, a stranger can say: "they charged a moon, threw it across, the other one held it back, they ran in and punched it, and it burst into stars."
- The hold before the throw is seen as effort: the body never stops, and the crescent visibly grows brighter.
- The fighter and target are clearly far apart: the whole gap is in one shot during the run.
- The fighter is not standing in the burst; they are blown back out of it.
- There is sound under the wind-up, and every sound reads as moon or stars except the punch.
- Body checks before the film: `act.check` (heels, sliding feet, loose legs, limbs through each other), `bodycheck.py`-style limb pairs, roughness within the pros' range, `knees.py`.

## Studio plan

No Studio: the plan, the Blender keys and export, the effects, building the place file, the sound mixing. Studio (one visit, `studio.ps1`, the scenes place `Favourites.rbxl`): search and record the sound candidates in a play test, then record the scene once at Speed 1, then close the window.

## The third version and what the owner said (2026-12-07)

The third version was built as planned above and filmed (`films/8 Moonburst - third version.mp4`, commit e068d12): a Blender-keyed camera in five shots, the run, a 14-frame fold, new moon sounds from a SearchAudio pool. The owner's verdict, in their words: "i dont like the camera angles, and the speedwalk to the target is NOT it. should be like a crashing leap or dash or smth"; then "the initial hit where the crescent hits the target sounds non existent, it does like a low boom but i want it to have a more impact, maybe slashlike since its thin"; then "the crescent should impale the target, not just sit in front of it", "or like slice into the target".

Why each failed, as a whole. The camera: I keyed five shots from my own plan without showing stills first, and broke the owner's saved camera picks (10 to 28 degrees round from the side toward behind the attacker, a 40 to 52 degree lens, a heavy blow that sinks in about 0.9 s and is released by a cut): two of my shots were straight side views at up to 68 degrees and the punch had a 14-frame fold. The run: a sprint across 23 studs is the plainest way to close a gap and has no weight; nothing in it reads as power. The catch sound: the clip I picked (`SeveredUniverseShinra`) swells in over 0.6 s, so on the frame the crescent lands there is almost nothing. The catch itself: a thin glowing blade stopped on a guard reads as a shield block, not a cut.

## The fourth version (2026-12-07)

**What stays.** The stand, the coil, the 0.9 s strained hold and the throw (frames 0 to 131), the crescent's flight (104 to 136), the burst and the target's throw, the fighter blown back out of the burst, the afterglow. The effects' approved direction stays (glowing mesh core with particles, thick mesh rings, particles for flying bits, drawn glow).

**The slice, 136.** The crescent does not stop on a guard: it slices into the target's chest and stays lodged there, half its width inside the body, upright, facing back down the line. The target sees it too late (124: a start, the chest pulling back, the guard only half up, the arms kept off the face) and on 136 the chest is thrown back about 20 degrees and the arms flung wide. It is driven back 4 studs (was 3), half of it in the first 10 frames, the feet dragging into a wide stagger, and over the next 20 frames it doubles over the wound, about 30 degrees forward, the hands coming in round the blade, shaking. At about 184 its head comes up to the fighter dropping out of the sky, and it half straightens (about 10 degrees forward by 204): it is trying to pull itself up when the fighter lands. The sound is one sharp slash-like hit on 136 (attack under 45 ms), the owner picks it from three.

**The crashing leap, 131 to 208** (replaces the run). The fighter comes out of the throw's follow-through and keeps turning on the lead foot to face the target (131 to 147, foot-locked as before), sinking straight into the leap's load. The leap is the owner's favourite redcube download's own jump, measured (`tools/moon_leap_study.py`): it loads for about a quarter second, leaves the floor in six frames at about 55 studs a second, rises about 8 studs, hangs about a fifth of a second and drops in twelve frames. Moonburst keeps that shape and stretches the distance: the load 147 to 159 (the redcube's 20, 24 and 34: from its lowest point straight to the push-off, the arms swinging forward and up as it rises; its 28 and 31 carry the right arm through the thigh and the head and are left out); off the floor on 160; up 7.5 studs by 188 while covering about 17 studs; then THE CRASH: out of the hang the body tips forward and dives (chest pitched 30 to 38 degrees forward), the right fist cocked by the ear (the game's punch clip, its load), the back leg trailing and the lead leg reaching for the floor late, below the target's head; the straight right fires as the lead foot slams down on 208 in a wide low lunge, and the fist lands on the back of the crescent in the target's chest (measured: fist and chest front within 0.3 studs from 208 to 260). Air time 0.8 s for 22 studs.

**The sink-in, 208 to 262 (0.9 s, the owner's pick for a heavy blow, replaces the 14-frame fold).** The fist stays buried; the fighter sinks deeper into the lunge on 211 and presses in behind the arm, shaking with it; the target is doubled further over the blade (about 38 degrees), shoved half a stud more, arms flung out by the punch, shaking harder. The crescent is squeezed, turns gold, light and specks are sucked into it, the glow round it darkens. The picture stays alive on every frame (shake, effects). Released by a cut on 262: the burst.

**Moonburst, 262; afterglow to 382.** As the third version, 38 frames later. The move is now 382 frames, 6.4 s.

**The camera.** Chosen from stills before any move is keyed: three framings for each of six shots (the hold, the flight, the slice, the leap, the crash and sink-in, the wide after the burst), rendered from the real keyed bodies with a stand-in crescent (`tools/moon_stills.py`, `out/moon/stills_1-3.jpg`, `stills_4-6.jpg`), sent to the owner to pick. The moves are keyed from the picked stills; the release of the sink-in is a cut.

**The picks (owner, 2026-12-07): "1b 2a 3a 4c 5a 6a" and the slice sound "C".** Keyed in `tools/moon_blender.py` (CAMKEYS) from those stills: 1 low in front of the fighter, looking up at the coil, pushing in slowly from a 50 to a 46 degree lens through the hold (0 to 106); 2 chasing the crescent from behind the fighter, the eye moving down the line at an even 0.35 studs a frame (107 to 134); a cut one frame before the slice to 3, three-quarter from the fighter's side, panning a little with the target as it is driven back (135 to 159); 4 low behind the fighter, tilting up with the leap and down into the dive (160 to 204); 5 close from the side on the fist and the chest, creeping in from 46 to 43 degrees through the sink-in (205 to 261); a cut on the burst to 6, wide behind the fighter, the aim following the target out down the line (262 to the end). Each shot's first and last keys take no slope from the shot across the cut, so nothing speeds up into a cut. Shakes on 135, 208 and 262. The slice sound is C, "Energy Clash" (110036535974563, a 44 ms attack), on 136, 5 dB under the burst; the punch on 208 rings into the sink-in and is hushed over the last 6 frames before the burst on 262; the glitter moves to 300.

**The lodged crescent.** It follows the target's chest frame by frame, and is squeezed from 8 studs tall in flight to about 5 as it bites in, so its tips stay above the floor from frame 141 on (the flight cuts the floor on purpose). Through the sink-in the fist sits on the crescent's middle, within 0.6 studs.

**Checks so far (no Studio).** `bodycheck.py`: the target is clean; the fighter has only the throw's own small contacts kept from the third version (an arm 0.17 to 0.18 into the head on 27, 28, 100, 107, 120; the legs 0.13 on 135). Fixed on the way: the redcube's air poses carry an arm through the head (turned out), its deepest load frames carry an arm through the thigh (left out), my first crash had the lead leg pass through the target's head and the punching arm through its clutching arm (the leg now reaches late, the target half straightens before the crash and its arms are flung out). `moon_feet.py`: the jolts are highest in the dive (1.7 to 1.9 at 198 to 202) and at the start of the load (2.0 at 147), where the motion changes direction on purpose; to be judged at speed.

**Signs measured for these rigs (they are easy to get backwards):** chest pitch negative leans forward; arm x positive raises the arm forward and up; arm y spreads the arms (right negative, left positive); leg x positive swings the foot forward; head x positive looks up.

## The fourth version failed review (2026-12-07): what the plan missed

The fourth version was filmed (`films/8 Moonburst - fourth version.mp4`, commit 14c58da) and sent to the owner, then failed the independent review with a restart. The charge, the throw, the slice and the burst read; the leap reads as a body lying sideways that floats up and drops, and the crash and the punch do not read at all. Why it failed as a whole: it is the third version's script with the owner's three notes laid into it as typed numbers in a headless run, checked only with tools that look at one body at a time, and never judged through the real camera against the picked stills. Nothing of it is patched: the fifth version is planned again from the references, and nothing is keyed until the plan below leaves nothing to guess.

What the plan did not settle, and the fifth plan must:

1. Which side is which. In Roblox a character facing -z has its right at +x. I mirrored shot 5 to -x on a wrong guess, so the punch was filmed from the off-arm side (on 208 the right arm is at x +0.47) and the picked 5A framing was broken. The plan must name each shot's side from the data (the contact limb's position), not from words.
2. The two bodies against each other. The body check pairs parts within one rig only. From 202 to 261 the punching arm is 0.4 to 0.5 studs inside the target's torso, the heads overlap 0.2 to 0.3, legs pass through arms and head in 202 to 204. The plan must design the contact (fist on the chest, heads apart, the target's arms clear of the punch) and a check of every part of one body against every part of the other on every frame.
3. The dive. It stalls at 193 to 197 and then covers 8.3 studs in 3 frames (about 190 studs a second against the redcube jump's 57 peak and 28 drop), overshoots to 1 stud from the chest and drifts back, both feet land together, and the fist comes in from the side at head height and sweeps down. The plan must give the dive's path under gravity and its speed from the reference, the lead leg landing first, a straight right on the line to the chest, and a side-by-side sheet with the redcube at 10 fps.
4. The take-off. The torso rolls about 90 degrees onto its side (153 to 162) because the turn was worked out from a chest pointing at the floor. The reference's frame 34 is a forward fold. Measure it properly.
5. What is on screen. The fighter's turn and load (131 to 159) are never seen; shot 4 opens with him already in the air. In shot 2 the crescent's smoke sits exactly on the line to the target from 118 to 134. The plan's shots must keep the load on screen and offset the chase.
6. Light on pale bodies. 205 to 261 is a flat cream-white mass; the release (104 to 107) and the hit (136 to 142) white out too. The stills must carry the real effects at their real size and brightness, and the plan must say how the fist and the gold crescent stay readable against the pale target.
7. Life. The sink-in (212 to 261) and the afterglow (340 to 382) are near-still; the hold's hip sinks are not in the keys. Arm snaps at 196 to 197, the target's arm and torso at 307 to 309, the fighter's head at 132. The lead foot is in front of the knee through 207 to 261, the skid, and 29 to 134.
8. Effects. A large gold crescent sits nearly still at the lower right from about 318 to the end (a flat sticker). The fighter stands inside the burst's dome and floor ring from 262 to 300. The crescent's flight is a straight line at constant speed.
9. Sound. The leap, the owner's main ask, has no sound: digital silence from 192 to 205, the landing only the punch. The burst's tail runs past the picture's end.
10. Method. The bodies and the camera were typed pose tables and coordinates in a headless script. The fifth version is keyed on Blender's timeline, pose by pose with curves, as CLAUDE.md asks, and is a new build from the plan, not the old file with notes.
11. Filming. 112 of the 390 real-speed frames are repeats, so the take judders; find whether the game drops frames under the effects or the recorder does, before judging smoothness from a take.
