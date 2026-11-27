# Structure of V22 (grey) and V20 (orange), measured at 60 fps (2026-11-24)

Board: `W_structure_V22_V20.jpg`. Times are from the release frame (0.00 s = the first frame with the effect).
Source clips: V22 `k_XR-0L9JFs` 4.0-5.6 s, V20 `AoS3bivvFNQ` 6.3-9.0 s, 1080p60.

## Owner's picks (2026-11-24)
- V22: the hoops (big, thinly spread, a skeleton round a THIN line of smoke inside). Not random: a spiral.
- V20: the sparks and the flash, and the thick multicoloured streaks inside.

## V22 grey, layer by layer
| Layer | Appears | Peak | Gone | Size / shape over life | How it leaves |
|---|---|---|---|---|---|
| Hoop coil | 0.00 s, ALL at once, full length | 0.00-0.25 s | ~0.50 s | ~7 hoops, all the SAME size, the SAME lean (tops tipped back to the fist), EVEN gaps: one coil. Each hoop = a bundle of 3-5 thin brushed strands, about 3x the smoke line's width across. Bottom halves fade out (open underneath). They hardly move. | Dim and break into specks from 0.35 s; no shrink |
| Smoke line | 0.00 s, full length | 0.00-0.15 s | ~0.55 s as smoke (then dark floor marks = HIT) | Thin, about 1/3 of the hoop width, centred inside the coil, one width end to end. Soft cream at first. | Breaks into clumps at 0.2 s, greys and darkens at 0.4 s |
| Big soft ring at the fist | 0.03 s | 0.03-0.10 s | ~0.35 s | Bigger than the hoops (~1.3x), thick soft band with a brighter edge, flat to the punch. Same size all life. | Band thins to a crescent-bright rim and erodes |
| Flash | 0.03 s | 1-2 frames | 0.07 s | Soft warm bloom round the ring | Gone |
| Specks | 0.10 s | | 0.50 s | Tiny white dots on the hoop strands | Fade |

## V20 orange, layer by layer
| Layer | Appears | Peak | Gone | Size / shape over life | How it leaves |
|---|---|---|---|---|---|
| Flash | 0.00 s | 1 frame | ~0.08 s | White bloom down the WHOLE line with a blue-violet fringe | Drops to the core |
| White-hot core at the fist | 0.00 s | 0.00-0.07 s | ~0.17 s | Round bloom | Shrinks into the streaks |
| Needle sparks | 0.03 s | 0.03-0.10 s | ~0.15 s | Thin straight lines radiating from the core, all ways | Gone |
| Warm half-ring | 0.03 s | 0.03-0.05 s | ~0.10 s | Big soft orange arch behind the fist, grows a little | Fades |
| Streaks | 0.00 s, full length | 0.00-0.20 s | ~0.50 s (faint violet ones to 0.8 s) | THICK bundle: white core, violet/blue and gold edge strands, several widths. FULL LENGTH the whole time. | Dim and thin; never shorten |
| Hoop coil | 0.07 s | 0.15-0.30 s | ~0.35 s | Dense coil of thin white-gold hoops (violet tint), one lean, sizes stepping evenly | Fade |
| Spark dashes | 0.10 s | 0.15-0.30 s | ~0.40 s | Short bright dashes flying up and forward in a stream | Fly out and fade |
| Smoke | 0.15 s | 0.25-0.40 s | lingers 1 s+ | Soft cloud at the start of the line | Lingers (settle: belongs to the HIT) |
| Gold debris, floor cracks | 0.30 s | | | | HIT/ground: not the swing |

## Ours (vfx-27) against them
| Layer | vfx-27 | References | Change |
|---|---|---|---|
| Hoops | 13, random size/angle/turn, 0.5-0.65 s with a faint tail | One coil: same size, same lean, even gaps, ~0.45 s (V22) / ~0.35 s (V20) | Build as a coil |
| Streaks | Tail chases the head 0.08-0.3 s, so they shrink to nothing | Full length all life, dim and thin over ~0.45 s | Fix the length, fade by alpha and width |
| Smoke | Sleeve round the streaks, 0.6-0.8 s, ends as a lingering haze | V22: thin line INSIDE the coil, clumps at 0.2 s, gone by ~0.55 s | Thin line in the coil, quicker |
| Ring | 0.36 s band | V22 ~0.35 s, bigger than the hoops | Keep the timing, bigger than the hoops |
| Flash / sparks | Small star + core, slow glints (0.26-0.31 s) | V20: line-long bloom (1 frame), needle sparks (0.15 s), spark dashes (0.4 s) | Add |
