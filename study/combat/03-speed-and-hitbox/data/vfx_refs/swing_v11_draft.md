# Punch swing v11: effect list (DRAFT, 2026-11-24, not built)

Built from vault `63 VFX Creation/Punch Swing References V20 and V22 - Every Layer Measured.md` (effect ids G = V22
grey, O = V20 orange). Swing only: everything the hit owns (floor scorch, gold flakes, floor lightning, afterimage,
lingering smoke) is left for the HIT effect. Times from the release frame. F = fist size, H = hoop diameter
(about 6 F). "Glow" = LightEmission high, additive look; "dull" = LightEmission 0, lit like matter.

Colours (owner picked 2026-11-24: "Pale cyan + violet + gold"): **W** white, **T1** pale cyan, **T2** violet,
**T3** gold, **D** dark. T1-T3 stay pale beside the white (earlier rule: the second colour must not overpower it).

Rules carried in: one coil, never random; everything full size on its first frame; leaves by dimming, thinning,
eroding or breaking up, never by shrinking; glow rationed; dark pieces in every role.

## A. Flash (0.00-0.08 s)
| # | Effect | From | Build | Look | Size | Life | Exit |
|---|---|---|---|---|---|---|---|
| 1 | Line bloom | O1 | 1 wide Beam along the whole path, SoftCore | W, glow, opaque | 3 F thick, full length | 0.00-0.05 | Fades to nothing in 3 frames |
| 2 | Tint lobes | O2 | 2 soft particles on the outer side of the bloom, Core | T2, glow | 2 F | 0.00-0.05 | Fade with 1 |
| 3 | Back-flick wisps | O5 | 3 short tapered Beams flicking back past the fist, Comet | W, glow | 2 F long | 0.00-0.04 | Gone |
| 4 | Fist ring flash | G12 | 1 particle, Core | W warm, glow | 1.5x the ring | 0.03-0.07 | Gone |
| 5 | Screen white-out (optional) | G2 | ColorCorrection brightness pulse, 2 frames | W | Screen | -0.03-0.00 | Cut back |
| 6 | Zoom blur + fringe (optional) | O3, O4 | BlurEffect pulse; no real RGB split in Roblox, skip the fringe | | Screen | 0.00-0.10 | Fades |

## B. Core and sparks at the fist (0.00-0.40 s)
| # | Effect | From | Build | Look | Size | Life | Exit |
|---|---|---|---|---|---|---|---|
| 7 | White-hot core | O6 | 1 particle, Core | W centre, glow | 2.5 F | 0.00-0.17 | Dims and thins into the streaks |
| 8 | Core clump | O6 | 5 particles round the core, SmokeA, bright | W with T2 edge, glow | 1 F each | 0.03-0.17 | Fade |
| 9 | Needle starburst | O7 | 24 needles from the core in set directions (even spread, not random), NEW texture Needle | 16 W, 4 T2, 4 T3; glow | 1-5 F, set lengths | 0.03-0.15 | Born full length, fade in place |
| 10 | Long needles | O8 | 3 near-horizontal long needles | T3, glow | 4-6 F | 0.07-0.15 | Fade |
| 11 | Spark-dash stream | O15 | 10 dashes flying up and forward in ONE direction, NEW texture Dash (diamond, pointed both ends), Orientation VelocityParallel | W with T1 edge, glow | 0.6 F | 0.07-0.40 | Fly out, slow, fade; last ones end as dots |
| 12 | Tint flecks | O16 | 8 small flecks near the core and the top of the coil, Spark | T2, glow | 0.3 F | 0.05-0.25 | Drift |
| 13 | Black chips | O24 | 6 small dark chips thrown out and falling, Acceleration down | D, opaque, dull | 0.2 F | 0.05-0.50 | Fall and fade |
| 14 | Fist glitter | G13 | Cluster of 20 tiny crystal grains, Star at tiny size | W, sparkle | grains 0.1 F, cluster 2 F | 0.15-0.50 | Fizz, fade |

## C. Ring at the fist (0.03-0.35 s)
| # | Effect | From | Build | Look | Size | Life | Exit |
|---|---|---|---|---|---|---|---|
| 15 | Ring band | G9 | Flat Beam ring (RingBand10), thick, brighter inner edge | W, glow on the inner edge only, outer ~70% see-through | 1.3 H across | 0.03-0.35 | Same size; at 0.2 s splits into 3-4 brushed concentric strands (#16) and erodes |
| 16 | Ring strands | G9 | 3 thin flat Beam rings inside the band, Hair2 / Hair3 | W, slight glow | 0.9-1.0 of the band | 0.15-0.35 | Erode (transparency per segment) |
| 17 | Ring disc | G10 | 1 flat particle filling the ring, milky, faint motion streaks, NEW texture DiscStreak | W, ~50% see-through, dull | Fills the ring | 0.03-0.15 | Fades first |
| 18 | Ring halo | G11 | 1 flat particle crescent just outside | Beige-grey, ~80% see-through, dull | 1.1x the ring | 0.03-0.30 | Fades |
| 19 | Warm half-ring | O9 | 1 big soft arch behind the fist, Beam, soft | T3, ~50% see-through, soft glow | 1.5 H | 0.03-0.10 | Grows a little, fades |

## D. Streaks along the punch (0.00-0.80 s): FULL LENGTH all their life
| # | Effect | From | Build | Look | Size | Life | Exit |
|---|---|---|---|---|---|---|---|
| 20 | Core band | O10 | 1 Beam, SoftCore, wider at the far end | W, glow | 1.5 F at the fist to 3 F at the end | 0.00-0.50 | Dims and thins; length never changes |
| 21 | Top-edge bands | O11 | 2 Beams along the top edge, Comet | T2, glow | 0.5 F | 0.00-0.80 (longest) | Same |
| 22 | Under-edge glow | O12 | 1 Beam along the underside, SoftCore | T3, soft glow | 0.8 F | 0.00-0.40 | Same |
| 23 | Crossing lines | O13 | 3 hairline Beams, slightly off the axis, Hair2 | W, glow | Hairline, full length | 0.15-0.45 | Same |
| 24 | Grain stream | O14 | Many tiny dots streaming forward along the floor side, Core at tiny size, VelocityParallel | T3, glow | Dots | 0.03-0.30 | Stream on, fade |

## E. Hoop coil (0.00-0.50 s): the skeleton (owner's V22 pick)
| # | Effect | From | Build | Look | Size | Life | Exit |
|---|---|---|---|---|---|---|---|
| 25 | Main bands | G3 | 7 hoops, ONE coil: same size, same lean (tops tipped back), even gaps. Each a 240-degree arch (legs down, open underneath), tapering to points at both legs. 2 Beams each. NEW texture HoopBrush (grey brushed band with 3-5 dark streaks along it) | Grey-W, dull, ~50% see-through, dark streaks in it | H, all the same | 0.00-0.50 | Appear all on frame 1 along the whole length; dim, thin, break into specks (#27) from 0.35 s; no shrink |
| 26 | Side strands | G4, O17/O18 | 2-3 thinner hairline arcs beside each band, offset a little | W and T1, slight glow | Same H | 0.00-0.45 | Same |
| 27 | Dark strands | O19 | 1 thin dark arc in 3 of the 7 hoops | D, opaque, dull | Same H | 0.10-0.35 | Fade |
| 28 | Hoop specks | G5 | Tiny white points on the hoop edges, dripping off the legs | W, glow | 0.1 F | 0.10-0.55 | Drift down, flicker out |

## F. Smoke (0.00-0.55 s): a thin line INSIDE the coil
| # | Effect | From | Build | Look | Size | Life | Exit |
|---|---|---|---|---|---|---|---|
| 29 | Smoke line | G6 | ~30 particles along the axis, SmokeA / SmokeB, top lit | Cream top, grey underside, 30-50% see-through, dull | H/3 wide, one width end to end | 0.00-0.20 whole | On frame 1 along the whole length |
| 30 | Smoke clumps | G7 | The same particles break apart (spread, more see-through), SmokeStrands | Greyer | 1-2 F puffs | 0.20-0.55 | Darken by 0.4 s, fade |
| 31 | Dark wisp | G8 | 6 thin dark smoke particles low along the line | Dark grey, dull | Thin | 0.20-0.50 | Fade |
| 32 | Ink wisps above | O20 | 4 dark wisps above the coil, NEW texture InkWisp | D, ~50% see-through | 2-3 F | 0.07-0.50 | Drift up, fade |

## G. Extras
| # | Effect | From | Build | Look | Size | Life | Exit |
|---|---|---|---|---|---|---|---|
| 33 | Glass shards | O21 | 2 still blades: one standing up from the coil, one lying diagonally with a forked tip, NEW texture Shard | W, slight glow, sharp | 3-5 F | 0.10-0.35 | Stay still, fade |
| 34 | Rising embers | O23 | 8 tiny points drifting up | W, glow | Dots | 0.20-0.50 | Rise slowly, fade |

**Count:** 34 effects (32 without the two optional screen ones).

**Textures:** 7 new ones to make in Blender (Needle, Dash, DiscStreak, HoopBrush, InkWisp, Shard, plus a band with
dark streaks for #25 if HoopBrush needs two). The rest reuse what's uploaded.

**Lives in short:** flash 0.03-0.08 s, needles 0.15 s, ring and hoops 0.35-0.5 s, streaks 0.5 s (top bands
0.8 s), smoke 0.55 s. Compared with vfx-27: hoops and smoke end sooner, streaks never get shorter.
