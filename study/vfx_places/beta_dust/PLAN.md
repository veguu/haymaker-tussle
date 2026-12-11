# Training: the particle beta on our own dust (2026-12-11)

Training session. Nothing here goes into the game.

## The question

Does the 2026-12-04 Studio particle beta make our own smoke read better, and which part does it?
Two exercises, each with one change against the original:

- **Exercise 1, alpha erosion.** Does a puff that wears away from its soft edges inward (AlphaErosion) read more like real
  dust settling than the same puff fading evenly (our Transparency curve)?
- **Exercise 2, scrolling detail.** Does a cloud texture sliding inside each puff (Detail, scroll 0.1 / 0.1 as in the
  video) make the puffs churn and merge into one mass, the "realistic, not cartoon puffs" look, or does it just add noise?

It is answered when the three versions have been filmed at real speed from the same game-like camera, side by side, and
each difference is written down in words that would change the next smoke layer: what it does, which range of values
works, how to tell good from bad, what is still unclear. If I can't tell which is better, the owner gets the pair to pick.

## The ingredient

The Bruiser's floor dust (`src/client/Fx/BruiserFx.luau`, `dust()`, the slam's `dust(add, onFloor, 10, 1, 2)`):
`FxKit.Tex.Smoke` (a 4 x 4 flipbook, a puff fraying into wisps), colour (156, 144, 126), LightEmission 0.25,
Rotation 0-360, RotSpeed -40..40, Drag 3, Lifetime 0.5-0.8 s, Speed 8-18, SpreadAngle 85, aimed up.
Size: 2 at birth (envelope 0.6), 4.4 at death (envelope 1). Transparency 0.35 > 0.55 at 0.6 > 1 at the end.
10 particles per burst. Chosen because it is a real smoke layer of the game with an even Transparency fade, which is
exactly what alpha erosion replaces. The drawn dash puff was not chosen: it never fades by design (owner's pick).

## The three stands (8 studs apart, same camera)

- **A, original**: exactly as above.
- **B, erosion**: Transparency held at 0.35 for the whole life; AlphaErosion carries the old fade's shape mapped to 0-1:
  0 at birth, 0.31 at 0.6, 1 at the end. Nothing else changes.
- **C, detail**: A, plus DetailEnabled with the built-in cloud texture, DetailScrollSpeedX and Y 0.1. Nothing else changes.

Each stand bursts every 2.5 s, all three at once. Beta settings are applied by a script at run time and every
NumberSequence ends at time 1 (the Rojo lesson in Field Notes).

## Studio time

- No Studio: this plan, the place built by Lune (`lune/beta_dust_board.luau` > `study/vfx_places/beta_dust/beta_dust.rbxl`).
- Studio (one short visit): open the board through the window helper, check the beta is on (the script prints which
  settings took), run, film about 8 s at real speed from a fixed camera, then stills; close the window.
- If the beta is off in Studio, the owner has to turn it on (File > Beta Features > "Particle Emitter Detail & Warp
  Effects", restart): that is their Studio setting, not mine to change.

## What I can't judge

How it looks on a phone, and whether the cost (about 2x vertex data) matters with a full fight on screen.

## Results (2026-12-11)

Filmed with the particles at TimeScale 0.1 and re-timed ten times faster (the Studio window rendered about 13 fps, too few
frames at real speed). 67-145 new images per particle-second. The films named `_REALSPEED` are real speed.

The plan's three-stands-in-one-shot layout failed: the dust spreads about 4 studs sideways and the stands mixed. The board
now bursts one stand at a time with the camera on it.

**Trap found:** this dust's spread changes a lot between runs (10 particles, random speed and direction). The first
comparison showed the eroded stand twice as wide; a control with erosion off was just as wide. So the pairs below come from
runs whose spread matched, and only the shape over time is compared.

- **Pair 1, erosion** (`PAIR1_erosion_REALSPEED.mp4`, `PAIR1_erosion_sheet.jpg`, one still every 0.08 s): B stays solid
  longer through the middle (its opacity is held at 0.35), then in its last fifth breaks into a grainy, torn remnant and is
  gone; A ghosts out as one even soft blob. B reads more like dust settling. On this blurred texture the breakup is grain more
  than wisps. Part of the difference is the held opacity, not erosion alone.
- **Pair 2, detail** (`PAIR2_detail_REALSPEED.mp4`, `PAIR2_detail_sheet.jpg`): no visible difference. Scroll 0.1 moves the
  cloud 0.08 of its width in a 0.8 s life. Scroll speed must be set against lifetime; next try about 1-2.

**Owner's verdict on pair 1 (2026-12-11):** "Erosion reads better." Then: "erosion looks kinda smoother?" For this dust puff; not a rule for every fade.

**Still unclear:** how either looks on a phone, the
cost with a full fight on screen, and whether a wispier texture erodes better.

Files: `beta_dust.rbxl` (the board; needs the Studio beta), `slowed_x10*.mp4` and `control_x10.mp4` (raw slowed takes),
`seg_*.mp4` (one re-timed burst each).
