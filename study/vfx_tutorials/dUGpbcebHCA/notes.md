# T05 - Plebarae - VFX Academy: Improvement Workshop (dUGpbcebHCA)

- 3:57, 1920x1080 30 fps, no YouTube captions. Studied 2026-11-24.
- How: 2 s overview sheets (4), 9 mid stills, 10 fps sheets of each example (7 sheets, 30 frames each, cropped to the Studio window), one 2x2 zoom. The voice-over was read with an offline Windows dictation pass (System.Speech) over a voice-filtered copy of the audio: confidence 0.2-0.7, many words wrong, so every "Spoken" line below is a paraphrase of fragments that also match on-screen text or the picture. Treat them as rough.
- Labels: **Spoken** (rough machine transcription), **Observed** (picture or on-screen text), **Inferred** (mine).

## Structure
| Time | Part |
|---|---|
| 0:00-0:21 | Intro over Persona 5 gameplay clips (the "taste" bar he sets: bold, high-contrast, readable anime effects) |
| 0:21-1:17 | Bad Example 1: cyan lightning charge + dash blast on the blue default sky/baseplate |
| 1:19-2:28 | Bad Example 2: red/orange fire explosion with a comic "BOOM!" texture; "Saving This Effect" fix at 1:52-2:09 |
| 2:30-3:35 | Bad Example 3: cyan sky-orb lightning strike with rock debris; greyscale value check 2:56-3:14 |
| 3:36-3:57 | Outro over game clips |

## Bad Example 1 (0:21-1:17) - cyan lightning charge
**Observed (10 fps, 0:26.8-0:29.7):** looping aura at the character: a cyan sphere/orb, lightning arcs that flick in a new random direction every 0.1-0.2 s, a flat floor ring/shockwave that re-spawns, a ring of spiky floor shards, scattered square sparkle dots. Everything is the same cyan-white on a cyan-blue sky and blue baseplate. The aura repeats roughly every 0.3-0.5 s with no build.
**Observed (0:59.6-1:02.5):** the release: a 0.1 s white streak, then a lightning beam to the left for ~0.4 s (1:00.8-1:01.2), then nothing but debris blocks tumbling. The camera sees a tiny character; the charge glow at the hand is a few pixels.
**On-screen text (Observed):** 0:34-0:35 (fading) "*Too Bright / Can't Focus on Explosion vs Projectile Bolt"; 0:36-0:38 "*Complicated Visual / *Poor Readability"; 0:54-0:56 "*Weak Brightness Control / *Bad Texture Choice"; 0:58 "NO VISUAL INTENTION :("; 1:04-1:06 "*Shoots Off Randomly"; 1:16 "*Lot of Beginner Mistakes".
**Spoken (rough):** a complicated visual presentation that is extremely hard to read; a bunch of realistic, different textures (named shockwaves); brightness control and texture choice; "lacks visual intention"; the charge has no proper build into the release so the charge "is not effective"; not a bad start but many beginner mistakes.
**Observed counter-example at 0:50.5:** a polished cyan lightning stance (dark character in front, white-hot bolt shafts, a floor burst of sharp white spikes that he points at with a red arrow, a few large separate sparks). At 0:52 an After Effects lightning stock shot. Inferred: shown as what lightning with intention looks like: one direction, a clear floor read, dark silhouette against bright effect.

## Bad Example 2 (1:19-2:28) - fire "BOOM!" explosion
**Before, Observed (10 fps 1:21.2-1:24.1):** a chain of explosions walking across the floor. Each pop: the comic "BOOM!" red text texture is the largest, most readable element; small orange fire licks, red crack decals on the floor, small dark rock chunks, orange sparks. Pops at about 1:21.6, 1:22.5, 1:23.0, 1:23.7 (one every 0.5-0.7 s). Little light on the floor; the scene stays grey.
**Spoken (rough):** "on paper" it is supposedly powerful; it has zero lighting interaction with the scene; something about the size and strength of the flash; "not all textures are good" (also an on-screen card at 2:20: "Not All Textures Are Good Textures.").
**After, "Saving This Effect:" Observed (1:53.5 freeze, 2:02.8-2:04.3 playback):**
| Change | Before | After |
|---|---|---|
| Dominant element | comic BOOM text | a huge white-hot to yellow starburst flash with long sharp rays, larger than the character's whole body |
| BOOM text | huge, in front | small, sits inside the flash |
| Light on the scene | floor stays grey | floor and sky round the blast turn warm yellow-white (Inferred: a light or a large floor glow) |
| Smoke | small dark rock bits | dark/black smoke puffs and chunks right after the flash (2:02.9-2:03.3) |
| Timing | every pop the same size | flash on the first 1-2 frames, then BOOM + fire + dark smoke; a second smaller flash on the later pop (2:03.7) |
**Spoken (rough, Ex2/Ex3):** make sure your flashes are relative to the actual impacts (size of flash matches the size of the hit).
After the fix, 2:22-2:26 shows the original again with "Practice. Makes. Perfect."

## Bad Example 3 (2:30-3:35) - sky-orb lightning strike
**Observed (2:33.6-2:36.5 and 3:17.6-3:20.5):** a big white sun-like orb high above, a dark distortion ring, a lightning bolt drops from the orb to the character (3:18.1), a bright cyan-white ground burst with flat cracked lightning decals across the floor, dark rock debris flying, repeated bolts for ~2 s. Brighter, more structured than Ex1.
**Greyscale check (2:56-3:14), Observed:** the effect shown fully desaturated: the bolt core, ground burst and orb are pure blown-out white with no inner values; only the dark rocks read.
**Spoken (rough):** he gives this one some props (an improvement over the earlier examples); his previous VFX Academy lesson stressed the importance of brightness control; it is so bright it pulls attention from the actual explosion; it could be improved with a better light and texture; flashes relative to the impact; the impacts vanish before you get a chance to process them.

## Rules this video teaches (Inferred from the three critiques)
1. One visual intention per effect: decide what the eye should read (charge, then hit) and make every layer serve it. Random-direction lightning and many unrelated textures = noise.
2. Readability against the background: cyan effects on a cyan sky/blue floor disappear; a dark element (smoke, debris, character silhouette) gives contrast.
3. Brightness control: check the effect in greyscale; if everything is pure white the hit has no shape. Keep white only for the core/flash.
4. The flash sells the hit and must be scaled to the hit; it should light the scene (floor/sky), not just sit on top.
5. Texture choice: stylised, sharp, consistent textures; avoid realistic photo textures and gimmick textures (comic BOOM) as the main read.
6. Charge must lead into the release; impacts must hold long enough to be read (not vanish in 0.1-0.4 s).

## Not read / uncertain
- The exact spoken wording (machine transcription only). No property panels or values are shown anywhere in the video.
- Whether Plebarae rebuilt Ex1 and Ex3 or only critiqued them (only Ex2 has a "Saving This Effect" rework on screen).
- Whether the floor lighting in the Ex2 fix is a PointLight, a floor glow particle, or both.

## Frames kept (frames/)
t_00-28.4_ex1_before_aura, t_00-35_ex1_complicated_poor_readability, t_00-50.5_ex1_good_reference_floor_burst, t_00-55_ex1_weak_brightness_bad_texture, t_01-00.9_ex1_blast_shoots_off, t_01-23.8_ex2_before_boom, t_01-55_ex2_after_flash_lights_floor, t_02-02.8_ex2_after_playback_flash, t_02-20_not_all_textures_are_good, t_03-04_ex3_greyscale_value_check, t_03-19.6_ex3_bolt_impact.
