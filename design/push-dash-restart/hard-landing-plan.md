# THE HARD LANDING: plan for the restart (2026-12-11)

The piece: a body that comes down hard from a big fall or launch shows a dust beat on the floor where it lands. The owner restarted it with the other five movement looks ("Restart all six", design/push-dash-plan.md, "Restart of all six"). This is attempt 3. It is rebuilt from its plan and its ONE reference, not from LandingFx.luau, which is deleted.

How to read it. A body height (bh) is 5 studs. Every number is a starting value and lives in `MoveFxConfig.HardLand`. Nothing here needs Studio to write; section 6 lists what the Studio visit must measure.

What it is based on:
- The reference study of mI8kcuIM4zA 2:10.5-2:15.5, measured frame by frame (workflow wf_65b0fffb-576, `research:landing-reference`).
- The source study of the DustBlast original, PackFx and Roblox rendering (`research:landing-source`), whose main finding is that DustBlast's smoke does NOT spread flat in 360 degrees (its Left-face fan sweeps a vertical plane), so no layer makes a ring of cloud by its own emission: the ring has to be PLACED.
- The vault lesson `56 Field Notes/Movement VFX - After-Image Copies, Dust Rings and Probe Timing.md`, section "Floor dust that broke into clumps": random throws clump, a camera-facing sprite low on the floor is cut by it in a straight line, and an added-light ring that stays white pops off at the end.

## 1. Why attempt 2 failed, and what is different

Attempt 2 threw 12 to 24 camera-facing Cloud1 sprites from random points on a short cylinder at floor level, with a downward pull, plus a ring typed into an empty emitter at Brightness 2. The dust broke into 3 to 5 lopsided clumps cut by straight seams, stood a body tall, and the ring stayed white until its last frames. Ring and dust were two unconnected events.

What is different now, point by point:
1. **Placed, not thrown.** The cloud is a ring of puffs on even spokes (360/N degrees apart, one random turn for the whole ring per landing, a little radius jitter), so it is never lopsided and never has a gap. N is chosen from the overlap rule (centres at most one Size apart round the ring), and the ratio of radius to puff size is the same at every scale, so N never changes with the fall.
2. **Born at the ring's edge.** Each puff leaves from the white ring's open edge as the ring reaches it, and eases out to about 1.35 ring radii, the reference's cloud band.
3. **Clear of the floor.** Each puff's middle starts at a height of at least its largest Size, so its drawn bottom edge never reaches the floor from the game camera (pitched about 14 degrees down). Nothing is pulled down; the puffs rise a little as they billow.
4. **A ring that fades all its life.** Brightness 1 and birth transparency 0.5, rising steadily to 1: about +0.5 over the floor at birth (the reference's contrast), visibly dimmer by half its life, under the bloom threshold. The cloud rising at its edge covers its exit, as in the reference.
5. **Pro originals only.** Every layer is a copy of a DustBlast emitter (PackFx entries `LandRing`, `LandSplash`, `LandCloud`), edited. No texture or emitter is made from nothing. Cloud1 is not used.

## 2. What triggers it

Unchanged code, already fixed in place on 2026-12-07: AnimController sees a body go from airborne to grounded with its fastest fall since it last stopped going down at `CombatConfig.Movement.HardLandFallSpeed` (75 studs/s) or more, not on a floor-hit move, not while a swing plays, not after a move that shows its own landing (`OwnLanding`: the slam, Pounce, Flip), and not after a server move. It calls `FxController:HardLanding(character, fall)`. That finds the floor under the body (`FxKit.floorUnder`, past fighters and effects) and calls `HardLandFx.play(floor, share)` in its own thread. `share` is where the fall sits between 75 (0, the lightest) and `HardLand.FullFall` 150 (1, the heaviest). The camera kick for the landing body stays as it was.

The look has its own switch, `MoveFxConfig.HardLand.On`, ON. `CombatConfig.Dash.MoveFxOn` gated only this look, so it is removed.

## 3. The layers

Size and visibility come from `MoveFxScale.ofShare(HardLand, share)`: size 0.7 to 1, visibility 0.75 to 1. Every distance below is at size 1 and is multiplied by that size, so a light landing is the same shape, smaller and a little fainter.

**Ring** (DustBlast "Main", the brighter "Transparenct Blast 5", texture 15824417274, a soft dappled white ring). Lies flat on the floor, 0.15 studs up, in the artist's flat setup (VelocityPerpendicular, Top, near-zero speed). Born at 45 % of its open size (the reference's first drawing is 0.46 of R1), opening on the artist's fast ease-out curve to Size 5 (about 10 studs across: one body height of radius). No envelope: one ring, sized by the fall. White, light emission as the artist's, Brightness 1, transparency 0.5 rising steadily to 1 over 0.35 s. One particle.

**Splash** (DustBlast "Wind", "Transparenct Blast 1", a soft smoke-blast disc). The reference's flat pale splash that lies under and just past the ring before the cloud bunches. Flat, 0.08 studs up, drawn under the ring. Matte (light emission 0, light influence 0) neutral grey-white 200,199,198, Brightness 1. Opens with the ring to 1.25 times its size; transparency 0.45 at birth, held to 30 % of its 0.9 s life, then gone. One particle, two (the second turned) on a heavy landing at full quality.

**Cloud ring** (DustBlast "Smoke": "Realistic Smoke with circle specs", "Grey Smoke 13", "2x2 Smoke Grey", one copy of each texture, alternating round the ring so neighbours differ). 22 puffs on even spokes. Each leaves 0.08 s after the ring (when the ring reaches its edge) from 0.9 ring radii out, at a height of 1.2 Size (its largest), and is thrown outward along its spoke with drag 4 so it stops at about 1.35 ring radii, 90 % of the way within about 0.6 s. Puff Size 1.7 (drawn about 3.4 across), growing from 0.75 to 1.2 of that over its life, so the band stands about 4 studs (0.8 bh) at its tallest, the reference's 0.6 to 0.8 R. Rises 0.4 studs/s per second as it billows. Random turn, slow spin (plus or minus 12 degrees/s). Camera-facing, matte grey-white 188,186,187 (the reference's 0.72 value), light influence 0 so it is the same grey on every map. Transparency 0.3 at birth, held to 55 % of a 2.4 to 3 s life, then fading to gone: it hangs and never pops. Neighbours overlap by about half a puff, so the band reads as one merged mass, not puffs.

**Second cloud ring** (heavy landings only: share 0.5 or more, and FxKit.QUALITY 0.75 or more). The same 22 puffs offset half a step round the ring and 0.6 Size further out, so the band has depth and its outer edge is lobed. On phones it is dropped; the first ring is never cut below 22, because fewer would open gaps.

## 4. Timing

- 0.00 s: ring and splash appear together, the ring at 45 % open.
- 0.00-0.10 s: the ring opens to nearly full; the splash with it.
- 0.08 s: the cloud ring is born at the ring's edge, all the way round at once.
- 0.10-0.35 s: the ring fades out under the rising cloud; the cloud rolls out.
- about 0.7 s: the cloud has nearly stopped; the splash has gone by 0.9 s.
- 0.7-1.5 s: the cloud hangs at full strength, billowing up a little.
- 1.5-3 s: the cloud fades out evenly. Nothing pops.

## 5. What it must not do

- No random throws, no fan emission, no Cylinder or Sphere shape: every puff's direction is set.
- No camera-facing puff below its own Size in height, no downward pull, no negative ZOffset near the floor.
- No added-light ring that stays white: the ring dims from its first frame.
- No colour and no kit tint: white ring, grey-white cloud, the same for every kit.
- No cartoon puffs (Style Smoke 25 and Stylized Smoke33 are left out), no Cloud1.
- None of the reference's cinema: no grey burst over the screen, no white-out, no 80-stud ring, no wall 10 bh tall. At full size those would hide every fighter near the landing. The game keeps the structure and the ratios (band about a quarter of the radius, cloud band 1.0 to 1.35 R, cloud height about 0.7 R), not the size.
- No live edits to an emitter whose particles are still alive: each landing takes a free rig from a pool of 4 (each rig busy until its last puff is gone); with none free, the look is skipped, never stolen.
- Nothing that can break gameplay: it runs in its own thread, a missing layer or floor skips it, a landing more than 150 studs from the camera is skipped.

## 6. What still needs Studio (one visit, with the other rebuilt looks)

- Film a light (fall about 80) and a heavy (about 150) landing on the test floor, the green stand-in and the lobby paving, at the default camera and a level one.
- Check the ring texture at light emission 1 on pale paving (does it read; is its ground black?).
- Check the cloud's drawn width against an R6 body (Size 1.7 should draw about 3.4 studs), the band's height (about 4 studs at most) and that no puff is cut by the floor.
- Check that 22 puffs merge into one band from the front, the sides and above, and that a light landing's band still closes.
- Check the stop distance from drag (the drag law) and the spread on the Top face (aimed by turning each spoke's attachment).
- Pick the splash texture (Blast 1 against Blast 3) beside the reference frame f3954.

## Fix after the Studio visit (2026-12-11, commit 66bdc80)

The films (`work/push-dash-films/studio/4+5-hard-landing-*`) showed the cloud as about 8 separate clumps a ring, not one band. Two causes, both measured on the film. First, a soft smoke texture fills only about 0.6 of its drawn square: the dark cores drew about 2 studs across, against the 3.4 to 4.1 studs the particle square is drawn at, so puffs 1.9 studs apart round the band only touched. Second, the three textures alternate round the spokes and one of them draws as a pale, thin, outlined wisp, so every third spoke was a gap: 22 spokes over 3 textures is the 7 to 8 clumps seen. The fix, in place: 28 spokes, each throwing two puffs fanned 9 degrees each way round the band, at Size 2.1 (was 1.7), so about three visible puffs lie over every point of the band and the wisps no longer leave holes; each puff starts thinner (transparency 0.5, was 0.3) so the band stays see-through grey, and the lives are narrowed to 2.6 to 3 s so it fades as one. The band's top stays at about 4 studs (the start height still follows the largest size). Not yet filmed after the fix.
