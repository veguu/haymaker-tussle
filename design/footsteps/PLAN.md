# Footsteps by surface: VFX and SFX (plan, 2026-12-01)

Owner's request: "make vfx for each map material (so grass, grass vfx near feet, if sand then sand vfx near feet)" and "make sfx depending on map material". The owner handed me the director role for 2026-12-01, so this plan was self-approved and built straight through; this file records what I decided and why.

## What is there now (checked in the place, not assumed)

The three arenas each stand on one floor material, measured by summing the top area of every colliding part over 64 square studs in `ServerStorage.HT_Maps`: the Meadow is all `Grass`, the Quarry all `Slate`, the Frozen Harbour all `Snow`. None use MaterialVariants, and there is no Terrain. The lobby floor reports `Limestone` (read from `Humanoid.FloorMaterial` in a play test). No map has sand yet, so sand is built and ready for a future map but cannot be seen in play today.

Nothing in the code reacts to the floor. The only footstep sound is Roblox's own `RbxCharacterSounds` script (it was running in the play test: a `Running` loop under the root part whose speed follows walk speed, so it drifts against our Sprint stride and is the same on every floor). Left in, it would double every step we add, so it is switched off by shipping an empty LocalScript of that name in StarterPlayerScripts (the documented way; vault note below). That also removes the stock jump and landing sounds, which this system replaces with surface-aware ones.

## How a step is found

Our locomotion is a set of looping AnimationTracks blended by AnimController (Sprint, block-runs and so on), with no animation markers, and adding markers would mean re-exporting every run clip. So the step is read from the body itself: every frame, for each fighter within 80 studs of the camera, the bottom of each R6 leg is measured against the root. A step is the moment a foot stops going down and starts coming up (its lowest point), provided that point is near the lowest either foot has been lately, the body is on the floor, it is moving at least 6 studs a second across the floor, and that foot has not stepped in the last 0.16 s. This lands the puff and the sound on the frame the foot is planted, for any run clip, any kit, dummies and other players alike, with no remotes. A short ray from just above that foot finds the floor point and its material.

Landing from a fall faster than 20 studs a second throws a bigger version (1.6 times the size, a louder take) at both feet; leaving the floor in a jump throws a small scuff (0.7 times). Steps are capped at 10 in any quarter second across all fighters, so a crowd can't pile up sounds or particles.

## The look per surface (all textures from our library, `assets/vfx_library/textures`)

Footsteps are the quietest effect in the game: they must read near the feet in the corner of your eye, never compete with a punch. Every layer is small (a puff about one and a half to two studs across on a five-stud fighter), short (gone in about half a second), unlit-glow off (LightEmission 0) and half-lit by the map (LightInfluence 0.5) so it sits in each map's light instead of glowing.

Grass (Meadow): a fan of leaf-like shards (`splash_petals_white`, tinted a mid grass green) opens from the planted foot and swirls out over its 24 frames, with three small dark-green clippings (`droplets_outline`, one random cell each, held) flicked up and back against the run direction and falling under gravity, and a very faint pale dust band under them. It should read as grass kicked by the toe, not smoke.

Snow (Harbour): one small toon puff (`smoke_puff_ring_white`, white with a cold blue tint) that swells and opens into a ring of small puffs that shrink to dots, the "drawn puff that bursts" taste already approved, plus four white clumps tossed up and back that fall. Snow is the most visible of the three because snow really does spray.

Stone (Quarry slate): a low wide band of dust curls (`ground_dust_wide`, tinted a warm grey that matches the slate) that drifts and breaks up, and three dark grey chips that pop up and fall fast. Dry, gritty, small.

Sand (no map yet): the same dust band tinted sand tan, a small tan puff, and four tan grains: sand kicks more than stone.

Wood and the plain floors (the lobby's limestone, plastic, anything else): only a faint pale dust band, half transparent, so the lobby isn't silent visually but nothing distracts.

Each surface is one hidden anchored part with its emitters; each step moves the part to the foot and emits once. The particles live in world space, so moving the part for the next step leaves the last puff where it was. The part is tilted so "up" leans back against the run direction, which sends the clippings and clumps backwards off the toe.

## The sound per surface

The local Sonniss 2026 bundle has no footstep recordings, so these are free Creator Store takes used by id, like the rest of `SoundBank` (no upload). I skipped every upload that is a rip from another game (Half-Life 2, CS:GO, GMod) and picked whole sets from one source where I could, so takes match each other. Each role has several takes played round-robin, never the same one twice running, with a little pitch jitter. Volumes were evened out by measuring each take's peak `PlaybackLoudness` in a play client against a target of about 30 (a punch peaks about 700, a body bump about 6): footsteps sit just above the bump, clearly under everything in combat.

Grass: "footstep grass 1-4" (Robloxmastermanyay). Snow: "Snow Footstep 1-5" (prodaikawa, foley made with clothes). Stone: "Dirt_step_03", "Dirt_step_08", "Dirt_step_run_06" and "debris_step_08" (gritty dirt and pebbles, closest to a quarry floor). Sand: "Sand Footstep" plus the softer dirt takes pitched up. Wood: "footstep wood 1, 3, 4" (Robloxmastermanyay, same set as the grass). Plain: "FootstepConcrete".

These are first picks the owner has not heard. My judgement here is only measured loudness and length plus the names; the owner decides the feel in a play test and can swap any take in `SoundBank` without touching code.

## Acceptance check

Run on each of the three maps and the lobby, with the camera behind you: a puff and a step sound appear at each foot as it plants, alternating left and right in time with the Sprint stride, nothing while standing, sliding in knockback or braking, a bigger burst on a hard landing. On grass you should see green shards and clippings, on the Harbour white snow puffs, in the Quarry grey dust and chips. No doubled stock footstep loop. Watch a dummy or bot running too: they step the same way.

## Unsure / left for the owner

Whether the sounds feel right (only the owner can judge), whether the snow puff is too big next to the grass, and whether steps should also show during the dash (they do now; DashFx keeps its own dust on top).

Vault notes used: `07 Lighting VFX and Audio/Custom Character Sounds - Replacing Default Footstep and Jump Sounds.md` (replace RbxCharacterSounds, client-side for every character, distance cull, voice cap, no repeat, pitch jitter). I departed from its "use animation markers" advice because our run clips have none and the leg-height turning point works on every clip we already have.

## What changed while building (2026-12-01)

- The empty `RbxCharacterSounds` override did not hold: in play the engine put the stock script back. Instead FootstepController holds the stock `Running`, `Jumping` and `Landing` sounds at Volume 0 on every character (the other stock sounds stay).
- A planted foot rocks, giving two low points per stance, so steps came out L R R L. A foot must now lift 0.8 studs above the recent low before it can step again, and feet alternate (the same foot twice only after 0.45 s, for a missed step). Measured after the fix: clean L R L R about 0.3 s apart at full run.
- `ground_dust_wide` has an opaque near-white body that drew a flat pale slab on the floor once tinted, so every dust layer now uses `smoke_swirl_pale` (soft round puff that frays).
- The grass kick in floor green vanished on the Meadow, so the blades are a lighter yellow-green (176, 218, 104). The snow puff is a little bigger (0.85 to 1.15).
- The take-off threshold dropped from 12 to 6 studs/s; the take-off scuff was not confirmed in a test (the lobby jump behaves differently), the landing burst was.
