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

## Where it stopped (2026-12-06, before midnight)

Done, no Studio: this plan; the bodies keyed in Blender (`tools/moon_blender.py` -> `out/moon/moonburst.blend` and `out/moon/bodies.json`, 345 frames, both rigs read back from the rig exactly); `tools/moon_src.py` (study poses and the pose edits: pin, lift, look, upper, limb); `tools/blendclip.py` (reads the bake like `eclipse.clip`, and `bodycheck.py` now takes the .json); `tools/moon_feet.py` (per-frame slides, hip gaps, jolts); `tools/moon_sheet.sh` (side-view sheets).

Body checks on the last bake: Target clean. Fighter: the coil, hold and whip no longer slide (pivot pinned on the lead foot). Still open, not yet fixed:
- frames 131 to 133: the start of the turn into the run jumps (jolt 3.2, left foot slides 0.88 on 132). The ink 66 key at 131 and the first turn key at 133 disagree. Re-key 128 to 147 as one turn from the follow-through, every second frame, all pinned.
- the run (137 to 172): the right or left leg pulls 0.4 to 0.67 off the hip (the run clip turned through the pivot). Check it on a sheet before keeping it.
- single-frame arm-in-head contacts at 27, 100, 107 and 120 (0.17 to 0.18 deep, the ink swing's own).
- roughness is 0.105 (pros 0.03 to 0.06), mostly the turn and the punch.

Not started: the camera keyed in Blender and exported (rows like `stage.camera`'s CamPart, plus the lens); `tools/fx_moon.py` switched to `blendclip` and the new event frames (THROW 104, CATCH 136, PUNCH 210, BURST 224, END 344, D 26); the sound search and recording; the Studio visit; the film; the reviewer.
