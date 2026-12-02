# T08 - CiibrCat - How good at Roblox VFX can I get in 3 weeks? (Xa5DiPUBFGU)

- 6:44, 1920x1080 60 fps, English captions (transcript.txt). Studied 2026-11-24.
- How: captions first; 5 s overview sheets (3); a 1.5 s scan of 2:05-4:00 for on-screen cards (2 sheets); 9 mid stills; crops of the summary card, Properties panel and VFX Suite curve editor.
- Labels: **Spoken** (captions, paraphrased), **Observed** (picture), **Inferred** (mine).

## Tools and learning method
- **Spoken:** two paid plugins: VFX Suite (emit/preview tool) and Zenito Visuals (texture library; main draw is "really high quality flipbook textures", hard to find elsewhere). Neither is required; the toolbox has textures.
- **Spoken:** main learning method = open the open-source effects of a strong artist (Zenito) and others, analyse how they are built, then make his own version the same day. One effect per day, ~30 min to a few hours each.
- **Observed (1:25):** Zenito Visuals "Texture Library" window: categories Artists, Beams/Trails, Flipbooks (Stars, Crescents, Fire), Statics; fire entries named Basic Flame Wisp, Blurred DS Fire, Chromatic Fire, Clean Flame Blast, Coloured Fire Glow, DS Fire, Dark Glow Fire, Dark Shadow Fire, Drawn Flickering Fire, Fire Tower; Insert / Replace buttons.
- **Observed (3:02, Day 3, 10 emitters multi-selected under a part "Impact"):** Color 255,255,255 (white texture tinted later by colour sequences, Inferred), LightInfluence 0, Squash 0, Enabled off (fired by Emit), EmissionDirection Top, Shape Box. VFX Suite panel: Emit, Delay 0, Duration 0, Toggle Enable, Trail Preview; its curve editor edits Size / Squash / Transparency / Color with Points 12, Min 0, Max 1, Envelope 1 and easing presets Linear, InSine, OutSine; Copy/Paste of curves between emitters.
- **Spoken (1:51):** Day 1 built a small client showcase system that can either Emit (burst) or Enable each emitter.

## Progress log and what improved (Spoken unless marked)
| When | Effect | Problem he named / what helped |
|---|---|---|
| W1 D1 | first effect | wanted to delay the swell in the middle but did not know how (Inferred: per-emitter delay); a flipbook came out more pixelated than expected |
| W1 D2 | water explosion after studying a Zenito explosion | copied ingredients: instant flares before the explosion, background glow, rainbow glares, two colours on the same particle; ~30 min. Problems: rainbow glares misplaced, ZOffset not understood |
| W1 D2 card (Observed 2:36) | | "Need bigger particle spread angle and more lifetime/size variety"; "Didn't use flares very well"; "Z offset feels extremely random, I don't know how to determine what to set each particle to" |
| W1 D3 | tailwind effect from Hazaze's Frigid Rush, then a sword animation in Moon Animator + VFX | the explosion "looked really bad" until he added more variety, envelope, and an extra black colour scheme; then his favourite |
| W1 D4 | fireball from an open source; fire explosion | fireball did not look good while moving; fire explosion "felt kind of off" |
| W1 D5-7 | subtle wind; light flare; wind particles | flare ok, debris weak; wind took ~5 h to get right |
| End W1 | | realised VFX is more than particle emitters: beams and mesh parts matter as much in combat games, and he did not know where to start with them |
| W2 D1-2 | two slashes; two galaxy charged attacks | "really starting to grasp particle emitters" |
| W2 D3 | five rarity effects (common to mythical) | escalation by tier |
| W2 D4 | lightning storm | particles for cloud and explosion, a script for the bolts; a recreation from another game failed |
| W2 D5-7 | fireball from memory; cleaner fire explosion; a custom move with slashes and fire | remaking from memory worked; the second fire explosion was cleaner than week 1 |
| W3 | dash light; an "after-slash that opens up" (his best of the week, from a friend's verbal idea, sketched on paper at 5:30); blue flamethrower; parry/clash; simple square-particle style from a game; layered fire; a bright red anime star; a move using the star | first time using squares; practising layers; last move felt unsatisfying |

## Lessons (Inferred from his log)
1. Learn by dissecting good open-source effects, then rebuild the same effect type from memory a few days later.
2. The jump from "bad" to "good" on Day 3 came from variety (size/lifetime/spread variation), envelope (shaping), and a dark colour layer, not from more particles.
3. White textures with colour from the emitter, LightInfluence 0, emitters disabled and fired by Emit with per-emitter delays: the standard setup.
4. A shared curve editor with easing presets is how good artists set Size/Transparency/Squash curves (12-point curves, OutSine/InSine), not by hand-typing NumberSequences.
5. Combat effects mix particles with beams and mesh parts.
6. Flipbook textures are the scarce, high-value asset.

## Not read / uncertain
- No numeric curve values are legible beyond those listed. The "1/10" at the bottom of the Day 2 card (seen at 2:35) is unexplained.
- Week 2 and 3 effects were only seen in 5 s sheets, not frame by frame.

## Frames kept (frames/)
t_01-25_zenito_texture_library, t_02-29_day2_water_explosion, t_02-36_day2_summary_card, t_03-02_day3_vfxsuite_props_curve, t_03-02_day3_properties_zoom, t_03-24_day4_fire_explosion, t_04-25_week2_effect, t_05-45_week3_after_slash, t_06-10_week3_red_star.
