# The elemental kits, remade: blueprint v1 (2026-12-02)

> **Rejected reference (the owner, 2026-12-02):** Blox Fruits, mentioned below, is not to be used for anything in the kits.

Written for the record before building, per the owner's design rules (long prose, every assumption checked against the
real project). The owner, 2026-12-02: "for now, lets focus on remaking the old classes like frost, fire, trickster,
dragon, beast etc. i still want them all to have unqiue animation kits though", and "i bought something called eclipse
animator ... it has mcp so please use that instead". Directing is delegated for this job (memory: "Director role
delegated", "NO STOPS"), so every recommendation below is taken and built straight through; the decisions are marked
**Decided** so the owner can overrule any one of them.

## 1. What is there now, and what is wrong with it

**The kits.** `Config/Abilities.luau` has one active kit, the Boxer (R Barrage, T Gut Punch), and an archive of eleven:
Base, Tempest, Inferno, Frost, Beast, Dragon, Bruiser, Trickster (the pre-rework kits of 2026-11-15) and the three weapon
classes archived this morning (Samurai, Archer, Greataxe). The old elemental kits ran on the OLD input model: a mobility
skill on Q/T that was always a burst or a leap (`Abilities.KitMoves`, run on the client by `Core/SkillMove`, checked by
`AbilityService`) and an attack skill on R that was always one heavy swing with new numbers (`Abilities.KitSwings`,
`CombatService` "side = skill id", a few with a `Cast` in `SkillCastService`). The vault's own field note on exactly
these kits, `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md`, records the owner's
verdict on them: "all of them seem very similar", "the R moves seem the same for all of them", "the vfx is way too thin
... too bright so its hard to see". Its fixes are this blueprint's first rules: write each skill as verbs first (what
the player does, what happens to the target, what is left on the floor) and give no two skills the same three verbs;
build the mechanics the designs need (projectile, zone that stays, multi-hit, pull, carry, counter-stance) instead of
re-skinning one swing; effects by value (a dark shade, the element's body, a thin white core, one accent), solid models
for solid things.

**The system they must fit.** Since the combat rework every kit is: the shared movement and M1 system (the four-punch
chain, the charged punch as a spectrum, the momentum punch, the dash punch, uppercut, slam, block and counter), a class
profile that scales the M1 numbers (`CombatConfig.Classes`), and two single-press specials, R the special attack and T
the mobility attack, whose numbers are `CombatConfig.Specials` and whose rules are `Server/Services/SpecialService`
(the server decides every hit through `CombatService:Strike`, so the one block / guard-break / counter rule covers them
all). The client half is `Client/Controllers/SpecialController` (moves its own body, plays the swing, starts the
recovery). The Boxer is the model.

**The art.** No elemental kit has animations of its own: they borrowed the boxer's hooks. Their old effects
(`Client/Fx/FrostFx`, `InfernoFx`, `BeastFx`, `DragonFx`, `BruiserFx`, `TricksterFx`) are mostly particles drawn with
textures made before 2026-11-28, which the owner has since ruled out ("no more blender made vfx": VFX only from the
studied library). Their SOLID pieces are different: the ice crystals, ice spikes, ice tiles and rock-claw pieces in
`ReplicatedStorage.HT_KitModels` are Blender meshes the owner iterated on through seventeen ice passes, and models are
not VFX textures, so they stay in use (checked in the place: `IceKit`, `IceTileKit`, `RockClawKit` are there). The
freeze-in-ice visual (`FrostFx.freeze` / `thaw`, driven by the `HT_Frozen` status) is model-based and stays.

**Eclipse Animator.** Checked at the start of this job and again after the owner said it was installed: the Studio
plugin is now loaded in the open place (its `EclipseAnimatorAudio` widget is present), but no Eclipse MCP server is
connected to this Claude session (no tools, no process). Animation building therefore waits on that connection; this
blueprint specifies every clip, and the code is wired so each clip plays the moment it exists (section 4).

## 2. What this rests on

- The owner's words above, and the standing rules in memory: specials are single presses ("T = mobility attack, R =
  special attack"), "a hit cancels ANY hold on every kit", M1s are the weakest attacks and stay basic ("Basic M1s stay
  basic", "Charged M1 is a spectrum"), kit skills must be distinct, strong and huge in VFX ("Kit skills: distinct,
  strong, huge VFX": own mechanic per skill, multi-colour layered VFX with solid models, own sounds), VFX from the
  library only, layered and dazzling (white-hot core, sparks, glow, many layers, saturated colour allowed since
  2026-11-28), swing VFX and hit VFX are separate, punch VFX wide not a thrust, knockback is an upright bumper-car
  slide, R6 aesthetics over anatomy.
- Game examples of the same kind (memory "Game examples are the basis"): Roblox battlegrounds games built on R6 fist
  fighting with an element per character (the genre The Strongest Battlegrounds and Jujutsu Shenanigans belong to, and
  the elemental "fruit" kits of Blox Fruits: Flame, Ice, a dragon form), and the platform-fighter archetypes the old
  kits already mapped onto (the rushdown, the zoner, the grappler, the trap-setter). These are the source of the ROLES;
  every move below is designed for this game's own rules and is my invention unless it says it is the old kit's.
- Vault notes used: `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md` (the rules in
  section 1), `08 Animation/05 Systems/Ability Kits Architecture.md` and `Stance and Charge Moves.md` (data-driven kits,
  one stance per kit), `08 Animation/03 Authoring/Combat Animation Craft.md` (anticipation, contact, follow-through,
  holds), `63 VFX Creation/VFX Reference Library.md` (the fire punch references V16 and V23: flame swirl on the fist,
  a flame arc that follows the fist, a ring of fire at the end of a hook; thick puffs with long thin streaks shot
  through them), `56 Field Notes/Playtesting Through Studio MCP - Sync, Input and Test Artifacts.md` section 14 (the
  review method), and this project's `design/kits/m1_vfx_blueprint_v1.md` sections 4, 11 and 12 (hits on the torso's
  front, sizes that clear the attacker's body, colours that survive the lobby's pale floor).

## 3. The roster, and the decisions

**Decided: seven kits come back, the Base kit does not.** Inferno, Frost, Tempest, Trickster, Beast, Dragon and
Bruiser, at their old prices (600, 600, 300, 750, 800, 1000, 500), after the Boxer, which stays the free starter. The
Base kit was the old starter, a quick burst and an uppercut; the Boxer replaced it in the rework and the shared moves
already include both a dash and an uppercut, so a Base kit would be a kit with nothing of its own. It stays archived.
Restoring under the SAME kit ids means everyone who owned one of these kits owns it again (`Core/AbilityKit.sanitize`
already keeps archived ownership on the profile).

**Decided: every skill gets a NEW skill id.** The old skill ids (Blastoff, Meteor, Frostbite, Glacier, ...) are still
handled by the archived code paths (`AbilityService` KitMoveRequest, `CombatService` KitSwingRequest,
`SkillCastService`), which check only that the wearer's kit names that id. Reusing an id would wake those old paths up
for anyone sending the old remote. New ids keep them unreachable; the display names can still be the old ones where
the old name was good.

**Decided: each kit has its own class profile**, named after the kit, in `CombatConfig.Classes`, so its M1 chain
already plays differently before any clip exists: speed (Windup, Cooldown), force (Launch, Stagger, Hitstun) and shape
(Reach, Width, Arc). Values are in each kit's section. They change the BASIC attacks only; specials carry their own
numbers.

**One verb line per skill** (the field note's checklist: no two share all three):

- Inferno R **Fireball**: throw a fire ball; it explodes where it meets someone or something; everyone in the blast is
  thrown, a scorch is left.
- Inferno T **Blastoff**: an explosion under your own feet; you are thrown up and the way you aim; everyone beside you
  is blown away.
- Frost R **Glacier**: stomp; a wall of ice spikes runs forward along the floor; each fighter it reaches is thrown
  straight up, spikes left standing.
- Frost T **Frostbite**: a fast skate; each fighter you pass is frozen solid in place; the next hit shatters them for
  extra force.
- Tempest R **Cyclone**: loose a whirlwind that crawls forward; it holds whoever it catches inside, hitting them over
  and over, then flings them.
- Tempest T **Gale Step**: vanish and reappear ahead; the vacuum you leave pulls everyone near your arrival in to you.
- Trickster R **Feint**: a taunting open stance; anyone who hits you during it hits an afterimage, and you appear
  behind them and backfist them.
- Trickster T **Flip**: a back-flip away from the nearest fighter; a string of firecrackers is left where you stood and
  pops a moment later.
- Beast R **Frenzy**: lunge; four claw rakes drag whoever you catch along with you; the last one throws them.
- Beast T **Pounce**: leap onto the nearest fighter; the landing crushes everyone under it.
- Dragon R **Breath**: rooted, a long cone of fire pours out ahead for most of a second; everyone in it is pushed back
  steadily, the wide end too.
- Dragon T **Wingbeat**: one wingbeat straight up, from the floor or the air; its downdraft slams everyone below to the
  floor.
- Bruiser R **Quake**: one ground pound; a shockwave ring spreads out from you; everyone it passes is thrown, a guard
  breaks in the middle.
- Bruiser T **Tackle**: a shoulder charge that shrugs off one hit; the first fighter met is carried along on the
  shoulder and dumped at the end.

## 4. Shared machinery

**Server.** Each special is one `run.<Id>` function in `SpecialService`, on the existing cast model (one cast per
fighter, cancelled by a counter on any of its hits, ended by a clean ordinary hit unless `armored`), built from a small
set of new shared helpers so the mechanics are written once: `inRadius` (everyone within a radius and height of a
point), `inFan` (the existing `SkillMove.inFan`), a projectile stepper (the arrow's swept test, generalised: speed,
range, radius, what to do at the end), a moving-zone stepper (a centre that travels and hits each fighter on a beat),
and a landing watcher (the Pounce: the body has been airborne and is now on the floor). New status needs: the freeze
(`StatusService:Freeze`, already built, with its shatter), a carry/hold (re-pushing the held fighter toward a point each
beat through `KnockbackService:Launch`, the way the old Frenzy dragged), and the Trickster's evade (a hook at the very
start of `MoveService:Defend`, the one gate every hit in the game passes: during an open Feint the incoming hit is
turned into a "counter" result with no shove, which every caller already treats as "did not land", and the Trickster's
punish is scheduled).

**Client.** `SpecialController` gets one `play.<Id>` per special (move the own body, play the swing, start recovery),
and the "others' specials" handler plays each kit's named swing for everyone else. Movement uses the existing
`MovementController:Fly` (runs, blinks, carries), `Launch` (one push, then gravity) and `HeavyKickStarted` (planted).

**Effects.** A new `Client/Fx/Kits/` folder: one data module per kit (`KitInferno`, `KitFrost`, ...) holding that kit's
M1 layers (windup, swing, hit: the exact format of `Fx/M1/M1Boxer`) and its specials' layers, and one player
(`KitFx.luau`) that plays a special's moments (tell, release, travel, hit, aftermath) through the M1 runtime
(`M1Fx.play`: carriers welded to a part, `LockedToPart` emitters, emit counts, the shared fade) and the solid pieces
through `KitModels` (erupt, throw, sweep). `M1Play` learns that a fist kit's wearer uses their kit's module for the
boxer clips they throw today and their own clips later, so every kit's punches look like its element from the first
build. Library textures only (`Config/VfxLibrary`); the few library textures not yet listed there (the flame sheets,
the cyan crescent, the splash blobs, the glitch burst) are added with their README asset ids. **Not in the library and
requested from the owner** (section 13): a true ice-shard sheet, a lightning/electric arc sheet, and a feather sheet.

**Animations.** Every kit gets the same clip LIST with its own prefix, and every clip name is wired into
`AnimController` (`KIT_STANCES`, `KIT_STANCE_BODIES`, `KIT_BLOCKS`, `KIT_ROCKS`, `KIT_BREAKS`, `CHAIN_SWINGS`,
`KIT_SWINGS`, `CLIP_ARMS`) and into `M1Fx.Clips`. These tables already fall back to the boxer's clip wherever the named
clip does not exist, so today each kit plays the boxer's swings with its own effects, and each Eclipse clip takes over
the moment it is saved into `Config` and the module is listed. The list per kit (prefix `Inf`, `Frs`, `Tmp`, `Trk`,
`Bst`, `Drg`, `Brz`): `Stance` (+ `StanceBody`), `Hit1`..`Hit4` (the chain), `Charged` (the spectrum's full end),
`Block` (+ the `Run` legless twin the code makes), `R` (the R move; for the Trickster `RTell` and `R` the punish),
`T` (and `TTell` where the move has a tell). Uppercut, slam, counter, dash punch and guard break use the boxer's until
a later pass. Each section below says what each clip must be, from behind and from the side, beat by beat, at 60 fps,
to the jab standard (memory "Animation taste from the jab test": whole body, an alive 8-12 frame hold, level aim, heavy
recovery; "R6: aesthetics over anatomy"; "Animate a person, not a path", scaled to the move's rung).

**Sounds.** One complete sound per event (memory), no layering. The bank already has `ice_shatter`, `ice_whoosh`,
`boom_low`, `boom_mid`, `swing_heavy`, `dash`, `propel`, `launch`, `punch_*`. **Decided:** the specials use those now
(listed per kit), and each kit's missing designed sounds (fire whoosh, fireball explosion, wind howl, claw rake, wing
flap, flame stream, ground quake, firecracker pops) are listed in section 13 for a sourcing pass, because the owner's
rule is that new sounds are found by name and measured first, which needs its own session.

## 5. Inferno (fire: the rushdown that zones a little)

**Who it is.** A hot-headed street brawler whose fists are on fire: the most aggressive kit after the Boxer, rewarded
for staying in your face, with one tool to make you come to it. Palette: a deep oxblood shade (60, 12, 8) as the dark
ink, scarlet (235, 60, 30) and orange (255, 140, 40) as the body, a pale yellow (255, 235, 150) core and white.

**Class "Inferno".** Windup 1, Cooldown 1, Launch 1.15, Stagger 1, Hitstun 1, Reach 1, Width 1.1. The Boxer's speed,
hits a notch harder.

**M1 chain (clips InfHit1-4).** Wide, swinging punches rather than the Boxer's tight jabs: 1 a lead hook that swings
round from the left shoulder at chest height, the shoulders turning about 50 degrees and the rear heel lifting; 2 a rear
hook back the other way, a little lower, the torso dipping 5 degrees toward the punch; 3 a lead body shovel, the knees
bending 15 degrees so the fist comes up under the ribs; 4 the finisher, a rear overhand that loops over the top and
comes down level on the target, the whole body leaning in and the lead knee taking the weight, held 10 frames. Each
punch strikes on frame 6-7 (0.1 s, the Light startup), holds 8 frames, recovers into the stance. From behind the fist
travels in an arc across the screen, never straight at the camera; from the side the arm never passes behind the back.

**Stance (InfStance).** Low and forward, fists at chin height and a little wide, weight on the front foot, bouncing
gently on the balls of the feet (a 0.6 s loop, 1 stud of torso bob at most), the shoulders rolling.

**M1 effects.** Swing: a flame tongue (`FlameTongue`, orange) trailing the fist through the hook, a hot glint at the
strike, two long ember streaks (`CapsuleStreak`, yellow) shot forward through a small flame puff (`FlameSolidWhite`,
tinted orange, LightEmission 0.6) at the end of the hook, the V23 recipe. Hit: on the torso's front, a white flash, a
flame burst (`FlameSolidWhite` scarlet over an oxblood copy), embers (`GlowingEmbers`), a star (`Impact34`) in pale
yellow, a dark smoke curl (`SmokeInkBurst`, oxblood, Brightness 0.2). Finisher one notch up: a ring of fire at the fist
(`RingBurstTwotone` orange, the V16 hook ending) and a bigger burst.

**R Fireball (id `Fireball`).** Press: the body sets (0.22 s startup), the right fist pulled back to the hip, flames
swelling round it; at the release the fist is thrust forward and a fire ball leaves it at 85 studs/s, flat, the way
the body faces. It flies at most 40 studs; it explodes on the first fighter it touches (radius 3 from its path) or the
first solid thing, and the explosion throws everyone within 9 studs (and 6 up or down) outward from the blast at 85
studs/s with 35 upward, hitstun 0.3, stagger 22. The thrower is free 0.28 s after the release (recovery); the ball flies
on its own. Cooldown 7. Server: the projectile stepper with an explosion at the end (a direct hit counts as a blast at
that fighter). Effects: the tell is a flame swirl round the fist (`FlameTongue` x3 spinning, `GlowingEmbers`); the ball
is a carrier part moved by the client along the same path with a flame core (`FlameSolidWhite` orange, re-emitted every
0.05 s), an oxblood smoke trail and embers; the explosion is the game's biggest fire burst: white flash 10 studs, a
fire ball (`FlameSolidWhite` x6 scarlet and orange), a ground ring (`RingBurstTwotone` laid flat, orange), smoke
(`SmokeInkBurst` oxblood), embers flung out, and a scorch (a flat `SmokeInkBurst` dark layer on the floor for 1.2 s).
Sound: `swing_heavy` at the release, `boom_low` at the explosion. Clip InfR: from the stance the right fist draws back
to the hip over 12 frames (the chest turning away 40 degrees, the left hand reaching forward as a guide), a 2-frame
thrust with the whole body following, the right arm locked straight ahead, held 10 frames, recovery 14 frames.

**T Blastoff (id `Blastoff`).** The old move, which the owner accepted on its rework of 2026-11-15, rebuilt in the new
system: a 0.12 s crouch, then an explosion under the feet throws the Inferno up at 78 studs/s and 50 studs/s the way the
keys point (the way it faces with no key), and at that moment everyone within 9 studs (6 up or down) is thrown away from
the blast at 80 studs/s with 45 upward, hitstun 0.3, stagger 18. Cooldown 7. It records no takeoff for the slam (it is
not "your own jump"). Server: an `inRadius` blast at the press point after the startup. Effects: a ground blast
(flat orange ring, white flash, flame burst at the feet, smoke ring `SmokePuffRing` tinted oxblood), a fire trail under
the feet while rising (flame tongues on the legs for 0.4 s). Sound: `boom_mid`. Clip InfT: a 7-frame crouch, the arms
pulled down and back, then the body thrown upward, knees tucked, arms flung up and out, held while airborne.

## 6. Frost (ice: control)

**Who it is.** Calm, deliberate, cold: wins by stopping you, then punishing what it stopped. Palette: deep navy (20, 40,
80) ink, ice blue (110, 190, 255) and cyan (170, 235, 255) body, white core, a pale violet accent (200, 190, 255).

**Class "Frost".** Windup 1.1, Cooldown 1.1, Launch 0.9, Stagger 1.3, Hitstun 1.15, Reach 1, Width 1. Slower, softer
throws, much heavier stagger: the hits that keep you slow.

**M1 chain (FrsHit1-4).** Straight, economical punches with the palm turned: 1 a lead straight, the body barely
turning; 2 a rear straight, the hips turning more; 3 a lead palm strike to the chest, the fingers open and the wrist
cocked back; 4 the finisher, a two-handed palm thrust from the hip, both arms extending together, the front knee bent
deep, held 12 frames like a closing form. Restraint is the character: the head stays level through every punch.

**Stance (FrsStance).** Upright, side-on, the lead hand open and forward at chest height, the rear fist at the ribs, a
slow breath (a 1.2 s loop: the chest rising, the shoulders settling).

**M1 effects.** Swing: a cold glint, a short frost puff (`SmokePuffRing` pale cyan at LightEmission 0) leaving the fist,
sparkles (`SparkleThin` white) drifting off. Hit: a white flash, an ice chip pop (`StarChunkShaded` ice blue with a
navy twin, "a rock or ice chip pop" in the library README), shards (`CartoonyShardsImpact` cyan), a frost ring
(`RingGlowWhite` pale cyan), a few `LibSpark` sparks in white. Finisher: three small ice crystals (`KitModels` "Ice"
pieces) burst out of the torso's front and break, the owner-approved break, at one third the Glacier's size.

**R Glacier (id `IceWall`).** Press: a 0.3 s stomp (rooted), then a wall of ice spikes runs forward along the floor
from the stomping foot at 70 studs/s, 26 studs long and 5 studs wide, rising in rows. Each fighter it reaches (each
once) is thrown straight up at 110 studs/s with 25 studs/s along the run, hitstun 0.4, stagger 25: they come down
roughly where they stood, which is the old Glacier's best feeling ("throws everyone into the sky") turned from an
instant fan into a travelling wall you can see coming and side-step. Solid cover stops the wall. The spikes stand 1.5 s
and then break (the KitModels break, the owner's ice-12 to ice-17 work). Cooldown 8, recovery 0.35. Server: a
travelling-lane stepper (the Slash's, rebuilt) that strikes each fighter once. Effects: per row, two `Ice_SpikeTall`
or `Ice_SpikeThick` pieces erupt (white-hot first frames, then ice), chips (`StarChunkShaded`) and frost mist
(`SmokeSwirlPale`, pale cyan) at each row's base, a navy ground stain under them. Sound: `ice_shatter` low-pitched at
the stomp and once per two rows, `ice_whoosh` along the run. Clip FrsR: the lead knee lifts over 10 frames, arms rising
for balance, then the foot stamps down in 2 frames, the body dropping 0.6 stud, both hands driving down to the sides,
held 12 frames.

**T Frostbite (id `FrostDash`).** A fast skate the way the keys point (aim "keys"): 110 studs/s for 0.36 s (about 40
studs), keeping only 15% of steering. Every fighter within 6 studs of the body while it runs (6 up or down) is frozen
solid for 1.0 s: they cannot move or act, and the next hit on them shatters the ice and throws them 1.5 times as hard.
A frozen fighter is not hit by the skate itself (no knockback): the punish is yours to land. Cooldown 8. Server: a
follower like the Gut Punch's that freezes each fighter it passes once (`StatusService:Freeze`), and the Strike path
applies the shatter bonus. Effects: an ice trail laid along the floor behind the skate (`KitModels` IceTile pieces,
the old trail's models), frost mist off the feet, sparkles; the freeze itself is the existing model ice block. Sound:
`ice_whoosh`, then `ice_shatter` at each freeze. Clip FrsT: a skater's push, the body low and leaning 25 degrees
forward, one leg trailing, the arms swept back, gliding for the whole run.

## 7. Tempest (wind: speed and spacing)

**Who it is.** Light, fast and slippery, a fighter who moves the fight where it wants it. Palette: slate (40, 55, 70)
ink, pale teal (150, 230, 210) and mint white (220, 255, 245) body, white core, a sky-blue accent (120, 200, 255).

**Class "Tempest".** Windup 0.8, Cooldown 0.85, Launch 0.9, Stagger 0.85, Hitstun 0.9, Reach 1.1, Width 1. The fastest
chain in the game, a little longer, a little softer.

**M1 chain (TmpHit1-4).** Snapping, whipping strikes: 1 a backfist with the lead hand, the elbow leading; 2 a rear
straight that turns the whole torso; 3 a spinning back elbow, the body turning 180 degrees in 6 frames and back; 4 a
roundhouse-style rising palm with a full turn, the body leaving the floor by 0.5 stud, the finisher. The arms stay loose,
the follow-through overshoots.

**Stance (TmpStance).** Light on the toes, rocking side to side (0.5 s loop), hands loose and low, the head moving.

**M1 effects.** Swing: wind arcs (`Wind2`, `Wind5` teal) curling off the fist along the swing, a pale wind halo
(`LibWindTorn`), speed lines (`LibLight` streaks). Hit: a white flash, a wind ring (`LibWindC` and `RingGlowWhite`
teal), a puff that bursts (`SmokePuffRing` mint), streaks thrown past (`CapsuleStreak` white), a slate wisp
(`WispTornGrey`).

**R Cyclone (id `Twister`).** Press: 0.25 s startup (the arms swing round and the hands throw forward), then a
whirlwind sets off from 4 studs ahead, crawling the way the body faces at 22 studs/s for 1.2 s (about 26 studs).
Every 0.15 s it hits everyone within 5 studs of its centre (7 up or down): a small hit (hitstun 0.2, stagger 4) that also
pulls them to the centre, so whoever it catches travels with it; each fighter takes at most 6 such hits; at the end it
flings everyone still inside up and outward at 80 studs/s with 55 upward, hitstun 0.3, stagger 15. Solid cover stops
its travel (it spins on the spot). The thrower is free after 0.25 s of recovery. Cooldown 9. Server: the moving-zone
stepper. Effects: a column of stacked wind rings (`LibWindC`, `Wind34`, `LibWindTorn`, teal and mint, spinning fast,
re-emitted every 0.1 s on a carrier the client moves along the same path), dust at its foot (`GroundDustWide`), and a
pale burst at the fling. Sound: `dash` looped by re-playing every 0.3 s along the travel, `launch` at the fling. Clip
TmpR: both arms circle once over the head in 12 frames, the body turning with them, then the hands push forward
together, held 10 frames.

**T Gale Step (id `GaleStep`).** Press: a 0.1 s tell (the body drops slightly), then the Tempest vanishes and reappears
22 studs ahead the way the keys point (shortened at walls), keeping its speed. At the arrival, everyone within 9 studs
(6 up or down) is pulled toward the Tempest at 50 studs/s, hitstun 0.25, stagger 8: it lands next to a gathered crowd,
ready to punch. Cooldown 6. Server: the blink-arrival watcher (the Blink Cut's), then an `inRadius` pull. Effects: a
wind puff and torn wisps where it left, a streak along the path, an imploding ring at the arrival (`LibShockFlip`
reversed in size, teal) with streaks flowing inward. Sound: `dash` at the vanish. Clip TmpT: a 6-frame crouch and lean,
then the arrival pose: one knee down, arms flung wide, the cloak of wind pulling in, held 10 frames.

## 8. Trickster (the mind game)

**Who it is.** A showman who makes you swing at nothing: smirking, loose, theatrical, punishing your commitment.
Palette: deep plum (45, 15, 60) ink, magenta (230, 80, 200) and violet (150, 100, 255) body, white core, a gold accent
(255, 210, 90) for the punish.

**Class "Trickster".** Windup 0.85, Cooldown 0.8, Launch 0.85, Stagger 0.9, Hitstun 1, Reach 1, Width 0.95.

**M1 chain (TrkHit1-4).** Flicks and slaps: 1 a lead finger-jab flick, the wrist snapping; 2 a rear backhand slap; 3 a
spinning backfist; 4 a cheeky double palm pop, both hands striking from the chest, the body leaning back after it with a
little shoulder shrug, held 10 frames.

**Stance (TrkStance).** Hands low and open, the body swaying in a figure of eight (0.8 s loop), the head tilted.

**M1 effects.** Swing: a sparkle (`SparkleBold` magenta) twinkling at the fist, a pair of card-thin streaks (`LibLight`
violet). Hit: a white flash, a sparkle burst (`SparkleBold`, `SparkleThin` gold and magenta), a puff (`SmokePuffRing`
violet), a plum wisp, small stars (`Star149` gold).

**R Feint (id `Feint`).** Press: the Trickster drops into an open, taunting stance for 0.7 s. Any hit that would land
on it in that time (a punch, a kick, a special's hit, anything that passes `MoveService:Defend`) is evaded: the hit does
nothing, the attacker's move is cancelled, and 0.08 s later the Trickster appears 3 studs behind the attacker, facing
them, and backfists them: launch 75 the way it faces, 20 upward, hitstun 0.35, stagger 25. Only the first hit is
evaded; the stance then ends. If nothing hits it, the stance ends and the Trickster has 0.35 s of recovery, open (the
risk). A guard-breaking hit is evaded like any other. Cooldown 8. Server: the Defend hook (section 4) and a punish that
waits for the client's blink. Client: on the server's cue (`SpecialEnded` with reason "evaded" and the attacker),
the Trickster's own client blinks the body behind the attacker. Effects: the stance has a faint violet shimmer on the
body (sparkles drifting up); on the evade, a puff of plum smoke and confetti-like sparkles at the old spot (the
afterimage pops), a streak to the new spot, a gold star burst on the backfist hit. Sound: `dash` at the evade, `punch_*`
via the hit. Clips TrkRTell (arms spread, palms up, a beckoning wave of the lead hand, a 0.7 s hold that loops a sway)
and TrkR (the backfist: a 5-frame spin, the lead arm whipping round at head height, held 8 frames).

**T Flip (id `FlipTrap`).** Press: a back-flip leap away from the nearest fighter within 40 studs (with nobody near,
backward): up at 56 studs/s and 58 studs/s away. Where it took off, a string of firecrackers lands and pops 0.45 s
later: everyone within 8 studs of that spot (5 up or down) takes three quick pops 0.08 s apart (hitstun 0.15, stagger
5 each) and the last throws them away from the spot at 55 studs/s with 25 upward. Cooldown 6. Server: the takeoff spot
is the body's position at the press; the pops are `inRadius` beats. Effects: small magenta and gold sparks at the
feet as it leaves, three crackling bursts (`SparkleBold` gold, `Star149`, `SmokePuffRing` small, plum) at the spot, a
little smoke left behind. Sound: `punch_crack` pitched up for each pop (a firecracker stand-in), `dash` at the flip.
Clip TrkT: a full back somersault over 18 frames (the R6 root turning 360 degrees about the side axis), tucked, landing
crouched.

## 9. Beast (claws: the predator)

**Who it is.** A feral fighter with claws, hunched, jumping on prey. Palette: dark umber (40, 25, 15) ink, rust (190,
80, 40) and bone (235, 215, 180) body, white core, a blood-free crimson-orange accent (255, 90, 50) (memory "SFX: dry
impacts, no gore" taken to the visuals too: no blood).

**Class "Beast".** Windup 0.9, Cooldown 0.9, Launch 1, Stagger 1.1, Hitstun 1, Reach 0.9, Width 1.3, Arc 120. Short and
wide: swipes, not punches.

**M1 chain (BstHit1-4).** Claw swipes, fingers spread: 1 a lead diagonal rake down from the shoulder; 2 a rear rake the
other way; 3 a low uppercut rake from the hip; 4 the finisher, both hands raking down together from above the head,
the body lunging forward low, held 10 frames. The back stays hunched; the head leads.

**Stance (BstStance).** Hunched low, knees deep, arms hanging forward with the fingers curled, the shoulders heaving
(0.7 s breathing loop).

**M1 effects.** Swing: three parallel claw streaks across the swing (`Slash9` or `ShadedSlash33` tinted rust over an
umber twin, three thin copies offset by a third of a stud, the "three claws" read). Hit: a flash, three bone-white
rake lines across the torso (`CrescentSplatInk` umber under `Slash18` bone), chips (`StarChunkShaded` rust), dust.

**R Frenzy (id `Maul`).** The old move, which played well, rebuilt: a 0.12 s crouch, then a lunge at 60 studs/s for
0.55 s with four claw rakes 0.13 s apart, the first at the end of the crouch. Each rake reaches 8 studs in a 75-degree
fan ahead; the first three drag whoever they reach along with the Beast (a push the way it faces at 52 studs/s, under
the lunge's speed so they stay in reach, hitstun 0.2, stagger 6), the fourth reaches all round to 11 studs and throws
them at 105 studs/s with 40 upward, hitstun 0.35, stagger 22. Cooldown 7. Server: the beat helper with a drag. Effects:
each rake a big claw streak set across the body (`ShadedSlash33` rust, `Slash18` bone, umber twin), chips and dust at
each, the last a wide double rake and a ground dust burst. Sound: `swing_heavy` per rake. Clip BstR: four alternating
rakes on the run, the body bobbing, the last one double-handed from above.

**T Pounce (id `BeastLeap`).** A leap onto the nearest fighter within 50 studs (none: the way the keys point), up at 46
studs/s, its flat speed set so it comes down on them (at most 120 studs/s), hanging a little at the top. On landing,
everyone within 8 studs (6 up or down) is crushed: hitstun 0.45, stagger 30, and a short throw outward at 45 studs/s with
50 upward. Cooldown 7. Server: the landing watcher (airborne, then floor under the body) for up to 1.6 s. Effects: a
rust streak trail on the leap, at the landing a rock-claw crater (`KitModels` RockClaw pieces erupting in a ring, the
old Beast pieces), ground dust (`GroundDustWide`), a flat ring, chips. Sound: `boom_low` at the landing. Clip BstT: a
crouch, a leap with the arms thrown back, a mid-air tuck with the claws raised, and a four-limbed landing crouch held 10
frames.

## 10. Dragon (the zoner)

**Who it is.** Heavy, proud, ranged: a fighter with a dragon's lungs and wings, controlling space from a distance.
Palette: near-black green (15, 35, 25) ink, emerald (40, 180, 110) for the wings and scales, orange-gold fire (255, 170,
60) body for the breath, white core.

**Class "Dragon".** Windup 1.15, Cooldown 1.1, Launch 1.1, Stagger 1, Hitstun 1, Reach 1.15, Width 1. Slow, long, solid.

**M1 chain (DrgHit1-4).** Heavy, raking claws and forearms: 1 a lead forearm smash across; 2 a rear claw down; 3 a
shoulder check; 4 a two-handed hammer blow down onto the target, the body rising on the toes first, held 12 frames.

**Stance (DrgStance).** Tall, chest out, arms half spread like folded wings, a slow heavy breath (1.4 s loop), the head
held high.

**M1 effects.** Swing: a scaled ember flare at the fist (`GlowingEmbers` gold), a short fire arc (`StylizedFireSlash`
orange). Hit: a flash, a flame burst (`FlameSolidWhite` gold over a near-black green twin), embers, an emerald ring.

**R Breath (id `DragonBreath`).** Press: 0.35 s startup (the head drawing back, the chest swelling), then fire pours
out for 0.8 s in a cone 24 studs long, 2 studs wide at the mouth and 9 at the end. Every 0.1 s it pushes everyone in it
back the way the Dragon faces at 30 studs/s (the cone turns with the body; the Dragon is rooted but may turn): a steady
shove off the edge, not a launch; each tick hitstun 0.12, stagger 3; at most 8 ticks per fighter. Solid cover stops it.
Recovery 0.3, cooldown 9. Server: the cone beat helper. Effects: from the mouth, a stream of fire puffs
(`FlameSolidWhite`, `FlameTongue` orange and gold, LightEmission 0.7, emitted every 0.05 s, Speed 40 along the cone,
Drag 2, growing from 1 to 6 studs), an inner white-yellow core, smoke along the top (`SmokeInkBurst` near-black green,
Brightness 0.2), embers falling from it. Sound: `propel` replayed every 0.25 s (a roar stand-in). Clip DrgR: the head
and chest rearing back over 20 frames, the arms opening, then thrown forward and held, the body braced, a slight sway
through the breath.

**T Wingbeat (id `Wingbeat`).** One wingbeat straight up, from the floor or the air: up at 92 studs/s with 20 studs/s
the way the keys point (the old Ascend, the best way back to the platform). Its downdraft hits everyone within 11 studs
below the Dragon (horizontally) and up to 30 studs under it: they are slammed toward the floor (a launch of 0 with a
downward push of 60) and stunned for 0.35 s, stagger 15. Cooldown 8. Server: an `inRadius` column below the body after a
0.1 s startup. Effects: emerald wind arcs (`Wind7` emerald) sweeping down on both sides like wings, a ring of air
pushed down to the floor (`LibShockFlip` emerald, flat), dust on the floor. Sound: `dash` pitched low. Clip DrgT: both
arms raised high and then swept down to the sides in 4 frames, the body rising, legs hanging.

## 11. Bruiser (the heavyweight)

**Who it is.** A big, slow, unstoppable wrestler-boxer, all shoulders. Palette: dark iron (30, 30, 35) ink, ochre (220,
150, 60) and stone grey (170, 160, 150) body, white core, a hot orange accent (255, 120, 40).

**Class "Bruiser".** Windup 1.3, Cooldown 1.25, Launch 1.3, Stagger 1.35, Hitstun 1.15, Reach 1, Width 1.2. The
heaviest basics in the game.

**M1 chain (BrzHit1-4).** Big, looping power punches: 1 a lead hammer hook; 2 a rear overhand; 3 a short headbutt-
height forearm shove; 4 the finisher, a full-body rear haymaker, the back foot pivoting, the torso turning 80 degrees,
held 14 frames, the recovery slow and heavy.

**Stance (BrzStance).** Wide and planted, shoulders hunched up, fists low and heavy, a slow shoulder roll (1.2 s loop).

**M1 effects.** Swing: a heavy air smear (`LibWindTorn` stone grey), a dust puff off the shoulder. Hit: a flash, a big
chunk pop (`StarChunkShaded` ochre over iron), a ground-shaking ring (`RingBurstInk` iron under `RingBurstTwotone`
ochre), rock chips (`Rock6`), dust.

**R Quake (id `Quake`).** Press: 0.4 s startup (both fists raised over the head), then a ground pound. A shockwave ring
spreads out from the Bruiser along the floor to 16 studs in 0.4 s; each fighter it passes (each once, only those on or
near the floor, within 4 studs up) is thrown outward at 70 studs/s with 70 upward, hitstun 0.35, stagger 28; anyone
within 4 studs of the centre has their guard broken. Recovery 0.4, cooldown 9, armored from the pound (it follows
through). Server: an expanding ring helper. Effects: at the pound, a white flash, a cracked crater of rock pieces
(`KitModels` RockClaw pieces erupting in a ring), the expanding ring itself (`RingBurstTwotone` ochre flat, growing to
32 studs, with an iron `RingBurstInk` under it and a dust wave `GroundDustWide` riding it), rocks thrown. Sound:
`boom_low`. Clip BrzR: both fists raised together over 18 frames, the body rising onto the toes, then smashed down in 3
frames to a deep squat, held 14 frames.

**T Tackle (id `Tackle`).** A shoulder charge the way the body is travelling (aim "travel"; from a standstill the way it
faces): 0.12 s startup, then 75 studs/s for up to 0.6 s, steering a little. For its first 0.75 s the first hit that lands
on the Bruiser only throws it a fifth as hard (the old armour). The first fighter met (within 5 studs ahead) is carried:
pushed along with the Bruiser each 0.1 s, and when the charge ends they are dumped forward at 85 studs/s with 30 upward,
hitstun 0.35, stagger 22. Cooldown 8. Server: the follower with a carry. Effects: dust kicked off the feet, a heavy air
smear in front of the shoulder, an impact pop when it meets someone. Sound: `dash` and `punch_body` at the contact.
Clip BrzT: head down, the lead shoulder forward, the arms tucked, a heavy run.

## 12. Self-review, and what is not built in this pass

Automatic (every gate): the kit book test (eight active kits, the Boxer the default, every skill id unique and with a
`CombatConfig.Specials` entry and a server `run` and a client `play`), the class profile test (each kit's class
exists), the effects tests (every texture in `VfxLibrary`, each kit module well formed). In Studio, per the review
method: each special pressed on a dummy, frozen at TimeScale 0.001 for its key frames, and the effects seen from the
game camera, one kit at a time.

**Not built in this pass, and why:** the clips (Eclipse is not connected to this session: section 1); new designed
sounds (section 13); the uppercut, slam, counter, dash-punch and guard-break clips per kit (boxer's until the next pass).

## 13. Requests for the owner

1. **Connect Eclipse Animator's MCP to Claude** (its server entry added to Claude's MCP settings, then a new session).
   The plugin is in Studio; the tools are not reaching this session.
2. **Textures the library lacks:** an ice-shard burst sheet (4x4, white on alpha, hard-edged angular shards flying out
   from the centre and tumbling, 16 frames, 1024 px; for Frost hits and the Glacier rows), an electric arc sheet (4x4,
   white jagged branching bolts that flicker and fade, 16 frames; spare, for a future storm kit), and a feather or
   scale burst (for Dragon wings).
3. **Sounds to source** (one complete designed sound each, measured before use): a fire whoosh and a fireball
   explosion (Inferno), a dry ice crackle (Frost freeze), a wind howl and a vacuum pop (Tempest), firecracker pops and
   a magic whoosh (Trickster), a claw rake (Beast), a flame-stream roar and a wing flap (Dragon), a ground quake and a
   shoulder impact (Bruiser).

## 14. Built (2026-12-02), and what is not yet checked

- **Code** (commit 7d35289): the seven kits active with their classes and the fourteen specials (SpecialService runs,
  SpecialController plays, the Feint's evade hook in MoveService:Defend, the Tackle's armour and the shatter bonus in
  CombatService:Strike). Frost's R is id `IceWall` (the archived `Glacier` id is still answered by the old code).
  Released projectiles, walls, whirlwinds and traps let go of their thrower (`detach`): a counter still ends them, an
  ordinary hit on the thrower does not.
- **Effects** (Fx/Kits): an M1 set per kit (played on whoever wears the kit) and every special's moments, from the
  library and VFX Studio textures picked on a picture board, and the approved ice spike models for the Glacier wall.
- **Animations** (commits 38c47ff, 7b1fa34): every kit's chain (the finisher is also the charged punch), R and T, keyed
  in Eclipse Animator, saved there as projects, shipped as keys (`Config/AnimClipsKit<Kit>`) baked by
  `Shared/KitClipBake` exactly as Eclipse plays them. Seen frozen on key frames for every Inferno clip and the most
  distinctive pose of the others; feet measured on every grounded key of every clip.
- **Sounds**: the bank's existing roles. The owner's new rule (2026-12-02): sounds are generated in Adobe Firefly; that
  pass replaces section 13.3's list.
- **Not checked**: nothing of this has run in a play test yet (Studio's Rojo plugin was not connected this session).
  Every special's hits, timing and effects, and the clips at speed, still need the play-test review. Stances, blocks,
  uppercut, slam, counter, dash punch and guard break still use the Boxer's clips. The Quake's smash could drive into
  the floor harder; the Fireball throw's pulled-back arm is a little diagonal.

## 15. First play test (2026-12-02, lobby practice row)

Pressed with the real R and T keys against the lobby's Row Dummies, the server's effect on each dummy measured
(speed, stun, freeze) and the thrower's own travel measured on its client:

- **Worked as built:** Fireball (burst on the first dummy, launch 85), Blastoff (both near dummies thrown, the
  Inferno rose 15 studs), Glacier ice wall (both dummies in the lane thrown up 110, the ice spikes running out from
  the stomp), Frostbite freeze (dummies frozen in the ice block), Cyclone (carried and flung three dummies), Gale Step
  (21-stud blink, the dummy at the arrival pulled), Flip (53-stud leap, the firecrackers threw the dummy at the
  take-off), Wingbeat (rose 21, dummies below stunned), Quake (both dummies in the ring thrown 70/70), and the Inferno
  R clip played in game from the Eclipse keys.
- **Fixed by the test:** the skate, the charge and the Beast's lunge used the old game's dash state, which the
  rework no longer runs (a 110 studs/s skate went 7 studs): they now run through MovementController:Fly (measured 110
  studs/s over 40 studs). The Pounce now launches straight at the nearest fighter. Knockback ADDS to a body's speed, so
  repeated pushes stacked (the charge's carry reached 250 studs/s, the breath shoved 75 studs, the rake drag 149): every
  repeated push now only tops the target up (carry measured 89 after the fix, breath a steady 30 for 19 studs). The
  Fireball's core and flash were toned down (washed out to white); the Cyclone's funnel was made visible on pale floors.
- **Not tested:** the Trickster's Feint evade (nothing in the lobby attacks; scripted mouse input does not throw a
  punch); the kits' M1 chains in game (same reason); every clip and effect judged on video at full speed (Studio's
  viewport stopped rendering mid-test); anything in a real round against real players.
