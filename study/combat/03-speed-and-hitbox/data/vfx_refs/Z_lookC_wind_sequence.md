# Look C (V13, `FBGAHC4k6l4`) wind cone as a SEQUENCE, read at 60 fps (2026-11-24)

Owner: "im pretty sure this cone needs to be animated. i want you to review the reference not just as an image but
as a sequence". Clip 1.9-3.8 s at 1080p60; sheets every frame (2.26-2.92 s) and every 2nd frame (2.92-3.23 s).
Times are video seconds. The second punch (contact ~2.60 s) is the clearest; the first (2.37 s) is the same in short.

| Phase | Time (2nd punch) | Length | What the wind does |
|---|---|---|---|
| 1. Build-in | 2.516-2.583 | ~70 ms before contact | Thin white lines sweep in from behind and converge on the fist; they thicken into a soft, see-through cone of streaks that arrives at the fist as the punch lands |
| 2. Contact (hit-stop) | 2.599-2.683 | ~85 ms | The cone hangs behind, soft and greyish-see-through, while the flash and sparks play; it barely moves (the hit-stop) |
| 3. Bloom | 2.699-2.749 | ~50 ms | The cone turns fully WHITE and opaque and BILLOWS out: its biggest and brightest, filling the frame behind the puncher; only small holes |
| 4. Break-up | 2.766-2.849 | ~85 ms | The holes GROW into huge round, misshapen ovals and loops; the white breaks into bands; the sharp top edge still curves to the target; the whole thing keeps sweeping forward a little |
| 5. Dissipate | 2.866-3.033 | ~170 ms | White goes see-through grey, gaps merge, the bands shrink to a few thin curved lines on the outer edge, which slide forward toward the target and fade; gone by ~3.07 |

Whole life ~0.55 s (build-in to gone). The first punch (2.366 s) skips the build-in: the cone appears full on the
frame after the hit-stop, slides forward (2.38-2.45), the gaps grow, and it thins to a few lines by 2.50.

What this means for the build:
- The texture must CHANGE over time: holes start small (bloom), grow into big ovals (break-up), then leave thin bands
  (dissipate). One still texture cannot do it.
- The mesh also moves: a slight push forward and a slight swell over the life; brightness peaks early (bloom) and
  drops to see-through grey before it goes.

## Re-read 2026-11-24 (owner: "the individual strand part is actually just a really short part of the startup")

Board: `Z9_lookC_full_sequence_30fps.jpg` (2nd punch, every other frame, ms from the first strands).

| ms | What the wind is |
|---|---|
| 0-66 | A few long separate strands from the fist sweeping back past the body. The ONLY strand part (~10% of the life) |
| 99-231 | A soft see-through cone of many merged streaks, fist to far behind |
| 264-297 | Bloom: white, near-opaque, with big dark oval gaps between broad bands |
| 330-462 | Gaps grow into big ovals; white bands with a sharp curved top edge; slowly thinning |
| 495-561 | See-through grey, fading |
| ~594 | Gone |

So for most of the punch it reads as ONE cone with gaps, not as strands.