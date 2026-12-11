# Sound map: the game's sound roles against the sounds the owner has marked good

Written 2026-12-06 by Claude from `design/sound_verdicts.json` (every blind mark so far) and
`src/shared/Config/SoundBank.luau` / `SoundCandidates.luau` (57 roles). Its purpose is to aim each sorting round at a real gap.
Method, from the sound study: the owner hears a sound as one MOMENT (a leap, a landing, a heavy swing). Sounds are
searched the owner's way (plain words, about 45 results deep), recorded, and sorted blind for that one named moment.
"Good for X" below is the owner's own word in a mark, not my reading. A sound marked good for one moment is only a
candidate for another until it is heard blind FOR that role: the same sound has been good in one role and bad in another.

**Read `design/sound_moments.md` before any round** (2026-12-07): how the game plays each role, read from the code. It
found that 22 roles are not played at all, among them `fire_launch` below, the whole menu and round set and the
ring-out. It found that `swing_heavy` plays under EVERY punch, layered with `punch_swing`, and that every special's
hit also plays `m1_hit` on top of the kit's own sound.

## 1. Roles already settled by the owner's ear (leave alone)

- `fire_blast` (Inferno's fireball burst): Explosion3 since 2026-12-06, the owner's pick heard blind beside FireHit,
  FireBurst2 and the old sound ("probably the best"; FireHit good; FireBurst2 "more like a throw than a hit").
- `trick_whoosh` (Trickster's feint): combat_weapon_whoosh4, swapped in the same day (marked good for this role).
- `fire_launch`, `bruiser_quake`: the current sounds were marked good blind for their roles. (`fire_launch` is no longer
  played: its move, Blastoff, was replaced by the Jet Dash, which has no sound yet; see `design/sound_moments.md`.)
- `m1_finish` (the strong M1 hit that launches): victim impact (96359585058783) since 2026-12-07, the owner's "best" heard
  blind beside the old HT M1 Finish ("dont like this sound ngl") and four heavy hits; heavy_hit_sfx4 also good.
- `wind_pop` (Tempest's Gale Step): speed woosh cloth (79833203443837) since 2026-12-07, the owner's "best one, not perfect
  but has more impact/oomf" beside the old Firefly sound ("weird sound") and three leaps ("plain").
- `swing_heavy` (a heavy punch being thrown): heavy woosh (82131389361395) since 2026-12-07, the owner's "best" beside the old
  PSE whoosh ("terrible") and two swings ("too swift for a heavy blow"). BUT the game plays it under every punch, light
  jabs included, together with `punch_swing` (`design/sound_moments.md`, finding 1). Since 2026-12-07 one swing sound
  per punch; since 2026-12-11 the heavy woosh is only for the special heavy punches ("not fitting for an m1 string").
- `punch_swing` (the light swing, and at pitch 0.85 the string's last punch): Whoosh_low2 (71073404989645, GleonoffG)
  since 2026-12-11, the owner's "best" at pitch 1 from rounds swing_light, swing_light2 and swing_pitch. The old
  "Punch Swing Special" was marked bad blind.
- `m1_hit`, `ult_haymaker`: the owner's own picks from the punch rounds (2026-11-17).

## 1b. The heavy punch landing (round hit1, 2026-12-06): five marked good, not yet in a role

Searched "punch", "heavy punch", "punch hit", "body hit", "heavy hit", "strong punch" and others, 61 recorded, 18 sorted blind for
"a heavy punch lands on a body, exaggerated like a game". Good: heavy_uppercut (139628793264662), heavy_hit_sfx4 (77907277746491),
heavy_punch_9 (76385508400544, "needs more power, a bit flat"), big_throw_blastaway (71581957959299), victim_impact
(96359585058783, "i like this"). "Sounds like a normal hit" five times for the ok and bad ones: plain realistic hits miss the
moment. Candidates for `punch_hit`, `punch_crack`, `swing_heavy`'s landing and the heavy hits of the kits, each still to be
heard blind for its role (one pick round, no new search).

## 2. Good for the role, with one named fault (a fix, not a new search)

- `bruiser_tackle`: good, "has a weird extra sound after initial hit": trim the extra sound, then re-mark.
- `fire_launch`: good, "could use more impact". Ladders showed that reshaping a liked sound rarely helps, so leave
  it unless the owner raises it again.

## 3. Roles marked bad, with candidates already liked for that moment (one short blind round each, no new search)

- `wind_pop` (Tempest gale step: he arrives in a gust). SETTLED 2026-12-07 (section 1). Was marked good for "leap / dash start" in round move1:
  speed_woosh_cloth ("good for a dash attack, the initial leap"), dash1 ("dash leap"), dodge_sfx ("leap"),
  woosh_2_t ("upwards leap"). Also cloth burst dash ("nice sfx but sounds like an impact rather than movement").
- `dragon_wing` (one big wing stroke). Bad now. Nothing marked good for a wing yet; nearest by the owner's words:
  dash_wind_burst ("wind from a big slash") and air_dash ("heavy thrown projectile, or someone knocked away").
  A wing is its own moment: a round searched for "wing flap", "wings", "big wing" is the better route.

## 4. Gaps: roles marked bad with nothing liked for that moment (each needs its own search and round)

In order of how often the game plays them and how strongly the owner reacted:
1. `beast_rake` (Beast's Frenzy rakes, played on each rake): bad; every swing offered was "swing, doesn't feel like a hit".
   Round claw1 (2026-12-07, 59 recorded, 18 sorted): 3 good, all candidates still to be picked in the role:
   drifter_claw_hit03 (133943067080826, "i want it to be more sharp"), slash_hit_impact (92188315735827),
   claw_tri3 (71234116852411, "a long heavy slash, could use more power"). The thudding claw hits I expected to win were bad.
   BUT the role plays during Beast's Maul as FOUR rakes 0.13 s apart (CombatConfig Maul), and the owner re-marked all
   18 bad for that: "all are single strikes? no barrages"; the three goods also lost the pick ("none of these fit a
   multi strike"). Barrage round claw2 (49 recorded, 18 sorted): "most of these are not barrages"; one good,
   jedah_flurry (116815008338657, a dense flurry of small strikes, loud for 0.8 s, tail to 1.6 s); ok: silk_triple,
   lace_multi_slash ("a swing not hits"), slash_combo_b ("too slow between the hits"). If it goes in, the code plays
   it ONCE at the first rake instead of on each rake.
2. `wind_twister`: bad, "no impact, sounds like a spinning twist thing rather than a strong tornado". Words: "tornado", "whirlwind".
3. `dragon_roar`: bad, "sounds like ur breathing... we want it exaggerated". Words: "dragon roar", "roar", "monster roar".
4. `ice_wall`: bad, "no impact". The moment is a wall of ice bursting up. Words: "ice", "ice break", "ice wall", "earth wall".
5. `trick_bomb` (was `trick_pops`, the firecrackers). The owner, 2026-12-11: three round bombs, the same, 0.15 s apart
   (design/kits/plans_v2/trickster_bombs_plan_v1.md). One sound per bomb, in 3D at that bomb, each cutting the last
   one's tail. In the game now: a STAND-IN (boom_mid's recording) until the round. Words: "small bomb explosion", "bomb
   explosion", "cartoon bomb explosion", "grenade explosion", "small explosion"; the fuse: "fuse burning", "lit fuse",
   "fuse hiss". Played to the owner three in a row at 0.15 s, not one at a time. Not fire_blast or its family.

## 5. Never judged blind (the owner has not heard these for their role)

- Movement and combat: `dash`, `dash_charge`, `propel`, `launch`, `punch_swing`, `punch_crack`,
  `punch_hit`, `bump`, `ground_break`, `boom_low`, `boom_mid`, `ring_out`, `ice_whoosh`, `ice_shatter`, `ice_freeze`,
  `ult_ready`, `ult_bed`, footsteps (6 surfaces).
  Ready candidates from round move1: "heavy punch swing" for `swing_heavy` / `punch_swing` (heavy_woosh_h,
  woosh_dash_cloth2, whoosh_lo_long04); "dash leap" for `dash` (see section 3). The landing sounds
  (cloth_swoosh_tarv "landing, maybe a roll"; land_81710345021728) have no role yet.
- Ultimates still in `SoundCandidates`: `ult_barrage`, `ult_release` (option A playing until picked).

## 6. The interface: the biggest gap by count

All 17 menu sounds offered were judged: 0 good, 5 ok, 12 bad, "too retro sounding" ten times. The game's own UI
sounds (`ui_*`, `cd_*`, `round_go`, `last_*`, `skill_ready`) were made by script for the mockup, and none of them is
played since the old UI was removed. The owner, 2026-12-07: "its your call but generally yes for all": the countdown
gets a voice AND sounds, hovering gets a sound, the style is my call (soft and physical for menus, punchy for the
fight's calls; `design/sound_moments.md`).

## Suggested order of rounds

1. Heavy punch landing: DONE (round hit1, then the pick: `m1_finish` is now victim impact).
2. `wind_pop` and `swing_heavy`: DONE 2026-12-07 (section 1).
3. `beast_rake`: rounds claw1 (single hits, wrong shape) and claw2 (barrages) done; one barrage good (jedah_flurry).
4. The interface set: answered 2026-12-07; first wire it into the new HUD (another session's work) and settle who
   voices the countdown.
5. `wind_twister`, `dragon_roar`, `dragon_wing`, `ice_wall`: one round each.

## Where the sound study stopped (2026-12-06, 11:45 pm, wifi off at midnight)

- Done today: rounds 2 and 3 (ladders), move1 (whooshes, 11 good), the fireball pick (Explosion3 in the game), hit1 (heavy
  punch landing, 5 good, section 1b). Predictions logged: 25 (0 right, 15 partly).
- Next, no Studio: (a) pick round, the five hit1 goods against the current `punch_hit` / `m1_finish` heard in the role;
  (b) the gale step (`wind_pop`) and heavy swing (`swing_heavy`) round from move1 sounds already liked. Both were offered,
  not yet answered.
- Thunder Fall attempt 4 is on hold; when resumed it is keyed in Blender (Eclipse dropped), see its plan file.
