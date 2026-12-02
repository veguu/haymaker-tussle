# The kits' M1 VFX: blueprint v1 (2026-12-02)

The owner, 2026-12-02: "keep going with the kits m1 vfx, make sure to plan all of them out before hand. we need VERY
VERY VERY high detail so dont cut any corners ... be like a surgeon ... plan out everything before beginning to start
and address any forseeable failures and mistakes that will be gone over through constant self-review. use my previous
advice in order to check your own work. and ill look at them once everything is done". Under the standing no-stops
rule this plan is written for the record, my own recommendations are the decisions, and building follows in the same
session. The owner judges the finished set, together with every other effect in the game.

This covers the M1 family of all four active kits (Boxer, Samurai, Greataxe, Archer): the plain chain hits 1 to 3,
the finisher (hit 4), the charged M1 (a spectrum by charge, never a separate move), the dash punch and the air M1.
It does not cover R and T specials, the guard break, blocks, kicks or the old archived kits.

## 1. What is there now, and what is wrong with it

Every kit's M1 today shows the same two effects, whatever the weapon:

- **The swing** (`FxController:Swing`, every M1, hit or miss): `Fx/SwingTrailFx`, a ribbon drawn behind the fist or,
  for the katana and the axe, behind the weapon's part. It is built on `FxKit.Tex`, **our own Blender-made textures**,
  which the owner retired on 2026-11-28 ("get rid of all our blender made vfx, should focus just on our library").
- **The hit** (`FxController:HitBurst`, on contact): `Fx/PunchHitFx`, the plain white punch spark from the 2026-11-14
  "basic and plain" phase, also on `FxKit` textures. Every kit, the sword, the axe and the arrow included, lands with
  the same small white fist spark.

How to see it: in Studio, equip the Samurai and hit the practice dummy. The katana's cut leaves the same thin white
ribbon a fist would, and the contact shows the boxing spark. Equip the Archer: the arrow flies with nothing behind it
and lands with the same boxing spark. None of the four kits looks like itself, and nothing in either effect comes from
the library.

What must be preserved: the swing plays on every M1 and the hit only on contact (owner rule, 2026-11-24, "i want the
hit vfx to be separate from the swing vfx"); the server's rules, reach and timing are untouched (looks only); the
effects play on every client for every fighter, bots included; the sounds stay as they are.

## 2. What this rests on

**The owner's rules**, every one of which is a check in section 9:

- VFX only from the studied library; no Blender-made or script-made VFX textures; if nothing fits, write the owner a
  detailed texture request instead (CLAUDE.md "Art rules"; memory `blender-for-all-art`; library README).
- Style follows the kit: a basic kit gets simple effects, an advanced kit is stylish everywhere, M1s included
  (2026-11-28). The starter must not be too flashy (memory `starter-kit-m1-not-flashy`).
- Swing and hit are separate effects; a miss must look clearly different from a hit, with no explosion on the swing
  (study PunchSwing, 2026-11-25).
- Many layered effects, 2-4 textures per role, some layers glowing and others dull, a dark layer in every effect,
  white-hot core, sparks, glow (memories `vfx-punch-layered-particles-not-rings`, `vfx-dazzle-white-plus-pale-tint`).
- Sharp and controlled: true points, every direction set by the hit or the swing, random ranges only where chosen for
  a look (`vfx-sharp-and-controlled`, clarified 2026-11-25).
- Sizes: a punch is sized from the palm and its hit from the victim's torso, "it's fine if it bursts bigger but ... the
  sizes [must be] relative" (study, 2026-11-25); a shockwave meant to envelope must be bigger than what it wraps
  (`vfx-shockwave-wide-not-thrust`); "looks more like a magical spell" is the failure when a punch effect is too big.
- All particles of one effect disappear together; no stragglers (study, 2026-11-25).
- The hit rides the victim's torso so it follows the knockback; the swing rides the attacker so it is not left behind
  when running (study, 2026-11-25/26).
- Visible from any angle: flat shapes that go edge-on need camera-facing companions (study, "can only be seen at like a
  3/4 angle").
- Mono layers get different tints so whites do not merge into one glow (PaleTints, 2026-11-25); colour is free
  (2026-11-28).
- Particle looks are judged from real emitters in Studio, never from stand-ins (`particle-looks-preview-in-studio`).

**The vault**, read for this plan: `63 VFX Creation/How Roblox VFX Is Built - From 18 Tutorials.md` (method, life
ladder, brightness table, punch starting values), `Pro Slash Ability Dissected - Slash Blue Place, Every Piece
Measured.md` (one slash = about ten crescent textures stacked on one attachment; slashes hold full opacity and fade
only at the end; specks many and tiny), `Pro VFX Place Dissected - Fancyslash, Katana Windup Barrage Slash.md` (the
katana slash: five slash textures at 10-11 studs for 0.2 s; a black copy of a bright texture at Brightness 0; huge
negative LightEmission for a dark flash; hit-stop by tweening emitter TimeScale), `Pro VFX Models Dissected` (shape at
0 s, aftermath 0.05 s later; Brightness far past 10 on tiny specks), `Burst VFX Rules`, `Tutorial Study/VFX Tutorial
T15 - Twist VFX - Slash VFX.md` (the most complete slash method: base crescent, dark under-crescent, bright highlight
pair, noisy streaks, specks and stars on the arc, impact flash in three copies), `Reference Study/VFX Ref V07 -
DoubleCats - Sword Combat VFX.md` (a three-hit sword combo: each cut a flat hard-edged shape, pure white for two frames,
then a dark fill with a white-hot cutting edge, then a hairline; the finisher adds a camera-facing star flare and a
long band), `Skill - Designing Game Art From References.md`.

**Game examples** (the basis, by the owner's rule): the free effects in the library are themselves the game examples:
the fancyslash katana slash (open-source), the slash blue slash and explosion, the redcube slashes, ShapeAndValue's
complementary-colour hit. V07 is a Roblox sword-combo showcase. For the arrow there is no dissected arrow effect: the
plan borrows the projectile method of T02 (Water Barrage: looping trail emitters on the projectile, a burst on impact)
and the hit method of the punch, which is my invention for this kit and is flagged as such.

**Research done for this plan** (2026-12-02):
- The whole library was catalogued and looked at: the 7 effect packs in `assets/vfx_library/*.rbxm` (261 unique
  textures, loaded into Studio from its content folder because Lune 0.8.9 and Rojo 7.4.1 cannot parse them), the 48
  owner-sent textures and the 17 tutorial textures, 325 in all, numbered in that order. The numbers below (`#n`) are
  that catalogue's; `tools/vfx_library_wall.md` says how to rebuild the picture wall.
- Each weapon M1's real blade path was measured from the clip scripts (`animations/hand/m1_paths.py`, output
  `animations/hand/out/m1_paths.json`): every cut sweeps about 140 to 180 degrees through its strike in four or five
  frames (60 fps), the tip 5 to 6 studs from the body, the hilt 1.5 to 2 studs in front of the chest. Planes, from
  flat: Samurai cuts 14-19 degrees; Greataxe cut 1 a near-vertical chop (64), cut 2 a diagonal cleave (43), cut 3 a
  low rising return (23), cut 4 a flat driving arc (8). Arrows leave at the nock, about 3.2 studs up and 0.4 ahead,
  level.
- Measured in Studio: a particle draws about twice its `Size` across (a Size 1 ring drew 1.13 studs of ring inside a
  2-stud quad next to a 2-stud reference square). Every size below is a `Size`, so it draws twice as wide.

**My invention** (flagged so the owner can judge it): the four palettes, the per-kit concepts, the cut-line hit for
the sword and arrow, the ember-and-ink weight of the axe, the exact layer lists and numbers.

## 3. The four kits at a glance

| Kit | Class | Weight | Palette (dark to hot) | Concept |
|---|---|---|---|---|
| Boxer | Brawler, the starter | modest: 4 swing + 7 hit layers (finisher 6 + 10) | deep brown, amber, pale gold, cream, white | clean pressure: a fist that cracks the air, a tight warm spark on contact |
| Samurai | Slayer | stylish: 10 swing + 10 hit (finisher 13 + 13) | deep indigo, steel blue, cyan, ice, white | the cut is the effect: a razor crescent along the real arc, a straight cut line through the target |
| Greataxe | Berserker | stylish, heavy: 10 swing + 11 hit (finisher 13 + 14) | char black, blood red, orange, ember yellow, white-hot | a wedge of force: thick flame-edged crescents over black ink, embers, a crunching ink-ring hit with debris |
| Archer | Sniper | stylish, precise: 6 release + trail + 9 hit (charged 9 + 12) | deep green-black, emerald, lime, mint, white | the shot: a snap ring at the bow, a green streak behind the arrow, a pierce through the target |

The table supports the prose below; it does not replace it.

## 4. Shared machinery

### 4.1 Where things play

- **Swing**: at the strike marker of the clip actually playing (`AnimController:AtStrike`), so the crescent arrives on
  the frame the blade passes the target line, full size on its first frame (no grow-in: "an impact peaks on its first
  frame"). A small windup tell plays at the swing's start. The swing's carrier is welded to the attacker's
  HumanoidRootPart (body space) and its emitters are `LockedToPart`, so a running cut is not left behind (study lesson
  "trail gets left behind the punch"). Weapon slashes are laid in the clip's own cut plane (section 4.3); the Boxer's
  swing sits on the punching fist until the fist pulls back, then lets go (study lesson "welded until the moment of
  impact").
- **Hit**: when the server confirms the hit and this client's swing reaches its strike (the existing `AtStrike` path in
  CombatController), on the victim's Torso, `LockedToPart`, turned along the hit direction at contact, so it follows
  the knockback ("the entire vfx should be welded to the victim's torso"). Sized by the victim's torso height (R6: 2).
- **Who**: every client plays it for every fighter (the existing `started` and `confirmed` remotes already call
  `Swing` and `HitBurst` everywhere). A body with no kit (bots, the dummy) uses the Boxer's set.

### 4.2 How an effect is described

Each kit's effects are pure data: a list of layers, each with its job, its texture (a library id), flipbook grid and
mode, Size curve, lifetime, count, Brightness, LightEmission, ZOffset, orientation, speed and drag, rotation and spin,
its colour role in the kit's palette, and an optional delay. One runtime (`Client/Fx/M1/M1Fx.luau`) builds each set
once into a template Part (attachments and emitters, every emitter `Enabled = false`, `Rate 0`, `FlipbookMode
OneShot`), clones it per play, places it, emits each emitter its count after its delay, and destroys the clone when the
longest layer is over. No per-frame code drives a particle (method rule: "motion lives in the emitter"); code only
places the carrier, sets the rotations that depend on the camera and emits.

Lunes tests check the data (section 9.1). The texture ids sit in one module, `Shared/Config/VfxLibrary.luau`, each with
its catalogue number, source pack, name and grid, and the tests refuse any texture that is not in it.

### 4.3 The cut planes (weapon kits)

`Shared/Config/M1Arcs.luau` is generated from the measured blade paths by `animations/hand/m1_arcs.py`, never typed
by hand: for each weapon M1 clip, the plane of the cut (its normal in the body's space), the rotation centre (the
hilt's mean position over the five frames round the strike), the radius (the tip's distance from that centre at the
strike), the sweep direction (+1 or -1 about the normal) and the tip's height at the strike. Run variants share their
clip's arc (the arms are the same). If a clip is ever remade, re-running the script moves its crescent with it.

A crescent particle lies flat in the cut plane by `Orientation = VelocityPerpendicular` on an attachment whose up axis
is the plane normal, with `Speed 0.001` (0 makes it vanish), and its start angle and spin set so the crescent's open
side trails the blade. **Foreseeable failure**: the perpendicular quad's in-plane rotation is not obvious and flips when
the normal flips sign (T15's "rotating a model of perpendicular particles by 180 degrees flips some emitters"). Every
arc is therefore checked in Studio from the game camera, the side and the front, frozen at 0.1 TimeScale, before the
next layer is added, and the sign is fixed in data, never guessed.

### 4.4 The spectrum, the finisher and the rest of the family

- **Hits 1-3**: the plain set.
- **The finisher (hit 4)**, the dash punch and the momentum punch: one notch up, never a different effect: the same
  layers at 1.25x size and up to 1.5x count, plus the extra layers listed per kit.
- **The charged M1**: the owner's spectrum rule ("a more powerful version of the regular slice"): the plain or
  finisher set (whichever the clip is) scaled by the charge share c (0 to 1): sizes x(1 + 0.3c), counts x(1 + 0.6c),
  brightness of the hot layers x(1 + 0.4c), and the finisher's extra layers fade in from c 0.5. A tap is exactly the
  plain hit.
- **The air M1**: the plain set (the clips are the same).

### 4.5 Hit-stop

The body freezes for the hit-stop (`AnimController:HitLanded`, 0.05-0.09 s). The hit's particles freeze with it: every
hit emitter's `TimeScale` is held at 0.15 for that time, then returned to 1 (the fancyslash technique). The swing's
particles are not frozen (the swing goes on through a miss).

## 5. The Boxer (the starter: modest and well made)

**The actor and the feel.** A fist fighter's jab is a short, clean snap; the effect should say "fast and solid", not
"magic". It is the baseline the three weapon kits are measured against, so it stays small, warm and plain, built well:
nothing on the swing but a glint and a crack of air, a compact warm spark on contact. Colours: cream and pale gold
leading, amber as the glowing colour, a deep brown for the dark layer (on the lobby's pale floor a white-only spark
vanishes).

**Swing (every jab, hook, straight; on the punching fist, released as the fist pulls back).**

1. *Fist glint* (windup start to strike): one `sparkle_bold` (#296, 4x4 flipbook) on the fist, cream, Size 0.35 growing
   to 0.45 and gone at the strike, life about the windup (0.1-0.18 s), Brightness 6, LightEmission 1, a slow spin
   (90 degrees over its life) so it twinkles instead of floating ("it should also spin/rotate to look more like a
   twinkle", study). ZOffset 1.
2. *Air-crack streaks* (strike): three `LibLight` lozenges (#312) leaving the fist along the punch line
   (`VelocityParallel`, Speed 8-12, Drag 12), Squash -1.5 so they read long and thin, Size 0.35 -> 0, life 0.12, pale
   gold, Brightness 5, LightEmission 1. Spread 6 degrees so they part slightly.
3. *Pressure ring* (strike): one `LibWindC` (#309) ring square to the punch line just ahead of the fist
   (`VelocityPerpendicular`, Speed 0.001), Size 0.35 -> 1.0 ease-out, transparency 0.25 -> 1 over the last 60%, life
   0.18, cream, Brightness 3, LightEmission 1. Its rotation about the punch line is set from the swing (the ring's gap
   faces the way the fist came from).
4. *Wind halo* (strike, 0.02 s later): one `LibWindTorn` (#311) ring the same way, Size 0.5 -> 1.25, transparency 0.55
   -> 1, life 0.22, white, Brightness 1.5, LightEmission 0.5: the faint outer air that makes the pressure ring read
   as a shockwave, a size larger than it ("an envelope must be bigger than what it wraps").

*Finisher / dash / charged extras* (the straight and the haymaker): 5. two more air-crack streaks and a longer Squash
(-2); 6. a small `smoke_puff_ring_white` (#300, 6x3 flipbook) burst just ahead of the fist, Size 0.8, life 0.3, cream
at LightEmission 0 and Brightness 1, which reads as displaced air without being an explosion; the ring and halo x1.4.

*What the swing must not have*: no burst, flash or star at the fist on a miss (the miss rule).

**Hit (on the victim's torso, sized by its height T = 2 at R6).**

1. *Contact flash*: one `Flare134New` (#18), white, Size 1.2 (draws ~2.4 studs, a torso and a bit), life 0.04 (one or
   two frames), Brightness 4, LightEmission 1, ZOffset 1.5. Solid inside so it hides what is under it for one frame.
2. *Star*: one `Impact34` (#46), a four-point star with fine rays, camera-facing, Rotation 45 degrees fixed (an X, the
   classic punch cross), Size 1.0 -> 0 (snap out, collapse), life 0.1, cream, Brightness 6, ZOffset 1.4.
3. *Chunk pop*: one `star_chunk_shaded` (#282, 4x4, 15 frames), camera-facing, Size 0.8, life 0.22, pale gold at
   LightEmission 0.4 Brightness 2: the jagged body of the hit, readable on any floor.
4. *Dark twin*: the same texture, deep brown, Brightness 0, LightEmission 0, Size 0.85, ZOffset -0.2, life 0.22, so the
   chunk has a dark edge against a pale floor (the black-copy trick).
5. *Ring*: one `ring_burst_twotone` (#266, 4x4, 14 frames) square to the hit direction, Size 0.6 -> 1.5 ease-out, life
   0.25, cream, LightEmission 0.3, Brightness 2.
6. *Sparks*: seven `LibSpark` (#317) thrown out in a 60-degree cone along the hit, Speed 12-20, Drag 14 (they stop
   about one torso out: "confined to the torso"), Squash -1, Size 0.22 -> 0, life 0.15-0.25, gold, Brightness 8,
   camera-facing so they read from any angle.
7. *Dust*: one `smoke_puff_ring_white` (#300) at the contact, Size 0.7, life 0.35, cream, Brightness 1, LightEmission 0,
   transparency 0.2 -> 1 over the last 60%, drifting 1 stud/s along the hit.

*Finisher / dash / charged extras*: 8. one `LibShockFlip` (#319, 4x4 ring sweep) square to the hit, Size 1.0 -> 2.4, life
0.3, white, LightEmission 1, Brightness 2; 9. one small `smoke_ink_burst` (#261, 5x5) behind the contact, deep brown,
Brightness 0.2, LightEmission 0, Size 1.0, life 0.4 (weight); 10. three more sparks; everything x1.25.

## 6. The Samurai (Slayer: stylish, cold steel)

**The actor and the feel.** A swordsman's plain cut is fast, flat and exact; the owner's M1 rule keeps the motion small,
so the effect carries the class's style: a thin, razor-edged crescent exactly where the blade went, white-hot on the
cutting edge, cold cyan in the body, a deep indigo shadow under it so it holds on pale floors, specks shed along the
arc, and on contact a straight bright cut line through the target. Colours: white, ice (220,244,255), cyan
(90,210,255), steel blue (40,110,220), deep indigo (14,16,48). The library's pre-coloured cyan crescent (#302) is the
centrepiece and is played at Color white so its own colours show.

**Swing (each cut, laid in that cut's measured plane, centred on its rotation centre, radius R from M1Arcs: about 5
studs for every Samurai cut, so a crescent Size of about R/2 to R/1.6 spans the blade's real sweep).**

1. *Body*: `slash_crescent_cyan` (#302, 3x4, 12 frames), Color white, Size R x0.55, life 0.22, LightEmission 1,
   Brightness 1.5, ZOffset 0. The cut's main shape, first on screen, full size on its first frame.
2. *Hot edge*: `Slash18` (#28, 4x4), white, Size R x0.56, life 0.15, LightEmission 1, Brightness 6, ZOffset 0.05.
3. *Highlight sweep*: `Slash31` (#26, 4x4), ice, Size R x0.52, life 0.2, Brightness 3, LightEmission 1, spinning 250
   degrees a second the way the blade went (sign from the arc), ZOffset 0.08.
4. *Dark under-crescent*: `Shaded Slash 43` (#29, 4x4), deep indigo, Brightness 0.3, LightEmission 0, Size R x0.6,
   ZOffset -0.1, life 0.25. The dark twin that gives the cut a shape on a pale floor.
5. *Outline rim*: `crescent_outline_faint` (#263, 5x5, 17 frames), cyan, Size R x0.62, life 0.3, LightEmission 1,
   Brightness 2, transparency 0 -> 1 over the last 40%.
6. *Air sheet*: `Smokey Slash 1` (#32, 4x4), ice, transparency 0.5 -> 1, Brightness 1, LightEmission 0.5, Size R x0.66,
   life 0.3: the air the blade moved, a size outside the cut.
7. *Wind arc*: `Wind7` (#37), white, transparency 0.6 -> 1, Size R x0.72, life 0.3, LightEmission 1, Brightness 1:
   the outermost faint arc.
8. *Specks on the arc*: `Spec7` (#1, 8x8), cyan and white (two emitters, 6 and 4), emitted from five points along the
   arc, Speed 3-6 outward with Drag 6, Size 0 -> 0.18 -> 0, life 0.3-0.45, Brightness 10, LightEmission 1.
9. *Tip glint*: one `Star149` (#69) at the blade tip's position at the strike, camera-facing, Size 0.7 -> 0, life 0.08,
   white, Brightness 10, ZOffset 1. Camera-facing, so the cut reads even when the crescent is edge-on.
10. *Windup tell*: at the swing's start, a `LibLensLine` (#315) glint run along the blade (an attachment on the katana
    part), Size 0.5, Squash 0.6, life 0.12, ice, Brightness 6; and one `sparkle_thin` (#295) at the tip, Size 0.25.

*Finisher (cut 4, rising to the right), dash, charged extras*: 11. a second stack, `Glowing Slash` (#77, 4x4) white at
Brightness 5 over `Medium Glowing Dark Slash` (#100, 4x4) indigo at Brightness 0.4, both Size R x0.68, rotated 12
degrees back along the cut so the arc reads double; 12. shard flecks, `Strange Overlay Shards` (#48, 4x4) x5 flung along
the sweep (Speed 10-16, Drag 8), steel blue, life 0.3; 13. a second wind arc (`Wind5`, #31) at R x0.8. Everything x1.25.

**Hit (on the victim's torso; the cut direction is the blade's direction of travel at the strike, from the arc).**

1. *Cut line*: `LibLensLine` (#315), white, camera-facing, its Rotation set on each viewer's screen to the cut
   direction as that viewer sees it (computed at play time from the camera), Size 1.5T, Squash 0.75 (thin), life 0.12,
   Brightness 12, LightEmission 1, ZOffset 2.
2. *Cyan line*: the same, cyan, Size 1.6T, Squash 0.55, Brightness 4, life 0.18, ZOffset 1.9.
3. *Dark slit*: the same, deep indigo, Brightness 0, LightEmission 0, Size 1.55T, Squash 0.5, life 0.2, ZOffset 1.8 (a
   dark seam beside the bright one: the "opening" read of V07).
4. *Flash*: `Flare141New` (#169), white, Size 0.9T, life 0.04, LightEmission 1, Brightness 5.
5. *Burst*: `OdinOs_8` (#148), a spiky white burst, cyan tint, Size 0.6T, life 0.1, Brightness 4, LightEmission 1.
6. *Spark spray along the cut*: `Spec38` (#16), 12, half each way along the cut direction (two emitters), Speed 20-35,
   Drag 12, Squash -1.5, Size 0.25 -> 0, life 0.15-0.3, cyan and white, Brightness 10.
7. *Shards*: `Strange Overlay Shards` (#48), 4, steel blue, LightEmission 0, Brightness 1.5, Speed 8-12, Drag 8, life 0.3.
8. *Ring*: `ring_glow_white` (#287) square to the hit, Size 0.25T -> 0.8T, life 0.2, ice, LightEmission 1, Brightness 2.
9. *Mist*: `smoke_swirl_pale` (#262, 5x5), pale cyan, Size 0.5T, life 0.4, Brightness 0.8, LightEmission 0.3,
   transparency 0.3 -> 1.
10. *Dark under-burst*: `OdinOs_8` again, deep indigo, Brightness 0, Size 0.65T, ZOffset -0.2, life 0.12.

*Finisher / charged extras*: 11. a second cut line at 70 degrees to the first (an X for the finisher), white and cyan;
12. `Shaded Slash 50` (#63, 4x4) opening round the torso square to the hit, Size 0.9T, life 0.25; 13. `LibShockFlip`
ring (#319), Size 0.5T -> 1.4T. Everything x1.25.

## 7. The Greataxe (Berserker: stylish and heavy)

**The actor and the feel.** A big, slow weapon swung by someone angry: the effect is thick, hot and dirty, a wedge of
force with fire on its edge and black ink under it, embers thrown off the axe head, and a hit that crunches (a dark
inverted flash, an inked shock ring, chips flung). Its windups are the longest (x1.5), so the windup tell is a
flame licking the axe head. Colours: white-hot (255,250,235), ember yellow (255,200,90), orange (255,120,30), blood red
(190,20,20), char (20,8,6).

**Swing (laid in the cut's measured plane; R about 5-5.5 studs).**

1. *Flame body*: `Thick Flame Slash` (#209, 4x4), orange, Size R x0.56, life 0.28, LightEmission 0.6, Brightness 3.
2. *Ink under-swipe*: `crescent_splat_ink` (#284, 4x4, 16 frames), char, LightEmission 0, Brightness 0, Size R x0.62,
   ZOffset -0.1, life 0.3: the heavy black under-shape that makes the cut look weighty on any floor.
3. *White-hot edge*: `Glowing Slash` (#77), ember yellow-white, Size R x0.57, life 0.16, Brightness 6, LightEmission 1.
4. *Fire streaks*: `Stylized Fire Slash` (#76, 4x4), blood red, Size R x0.6, life 0.25, Brightness 4, LightEmission 0.5.
5. *Gradient crescent*: `crescent_arc_gradient` (#276, 4x3, 12 frames), blood red, LightEmission 0, Brightness 2, Size R
   x0.66, life 0.3.
6. *Embers*: `glowing embers 4x4` (#154), 10 from five points on the arc, Speed 4-8, Acceleration (0, 6, 0) so they
   rise like embers, Drag 3, Size 0.25, life 0.35-0.5, orange, Brightness 12.
7. *Heat wisps*: `wisp_torn_grey` (#280, 4x4, 10 frames), dark red-grey, Brightness 0.4, LightEmission 0, Size R x0.5,
   life 0.4, transparency 0.4 -> 1.
8. *Wind arcs*: `Wind2` (#39, a dark crescent wind) at R x0.75 and `Wind34` (#98, a jagged inner crescent) at R x0.7,
   transparency 0.5 -> 1, life 0.3, LightEmission 0.5, Brightness 1.
9. *Windup flame*: `flame_tongue` (#265, 4x4, 11 frames) licking at the axe head from the swing's start to the strike
   (a looping emitter on an attachment at the head, Rate 30, Size 0.6, life 0.2, orange, Brightness 4), switched off at
   the strike (its live particles finish).
10. *Ground dust* (only when the tip passes within 1.2 studs of the floor at or just after the strike: the chop, cut 1):
    `ground_dust_wide` (#271, 5x5) flat on the floor under the tip, Size 1.5, life 0.5, char-brown at Brightness 0.3;
    and three `Rock6` (#167, 2x2 variants, a random static frame each) flung up, gravity -40, life 0.5, holding their
    size and fading at the end (memory "debris splits, not shrinks": nothing shrinks to nothing).

*Finisher (cut 4, the flat driving arc), dash, charged extras*: 11. `LibShockFlip` (#319) ring square to the cut plane's
normal at the hilt, Size 1.5 -> 4, life 0.3, ember, LightEmission 1; 12. `Medium Glowing Dark Slash` (#100) char under
everything at R x0.7; 13. twice the embers. Everything x1.25.

**Hit.**

1. *White flash*: `Impact40` (#89), a solid six-point star, white-hot, Size 0.8T, life 0.05, Brightness 5,
   LightEmission 1.
2. *Dark flash*: `Impact40` again, char, LightEmission -1, Brightness 2, Size 0.9T, life 0.06, delayed 0.03 s (the
   inverted beat after the white: the fancyslash darkness, sized down).
3. *Crunch*: `Cartoony Shards Impact` (#228, 4x4), orange, Size 0.7T, life 0.25, LightEmission 0.3, Brightness 2.
4. *Ink ring*: `ring_burst_ink` (#267, 4x4, 14 frames) square to the hit, Size 0.5T -> 1.2T, life 0.3, Color white (its
   own black and white), LightEmission 0.
5. *Red ring*: `ring_burst_twotone` (#266), blood red, LightEmission 0.3, Brightness 2, Size 0.55T -> 1.3T, life 0.3.
6. *Chunk star*: `star_chunk_shaded` (#282), ember yellow, Size 0.6T, life 0.22, LightEmission 0.5, Brightness 2.
7. *Heavy sparks*: `capsule_streak_white` (#291, 4x5, 20 frames), 10, a 70-degree cone along the hit, Speed 25-45, Drag
   10, Acceleration (0, -30, 0), Size 0.25, life 0.2-0.35, orange, Brightness 10.
8. *Chips*: `Rock6` (#167), 5, dark brown, Speed 15-25, Drag 4, gravity -40, Size 0.2-0.3, life 0.45, static random
   frame, hold size and fade at the end.
9. *Ink smoke*: `smoke_ink_burst` (#261, 5x5, 22 frames), char-red, Size 0.65T, life 0.45, LightEmission 0, Brightness
   0.2, ZOffset -0.3.
10. *Embers*: `small ember specs` (#158), 12, Speed 6-12, Drag 5, Acceleration (0, 5, 0), Size 0.12, life 0.3-0.45,
    orange, Brightness 15.
11. *Dark twin of the crunch*: `Cartoony Shards Impact`, char, Brightness 0, LightEmission 0, Size 0.75T, ZOffset -0.2.

*Finisher / charged extras*: 12. `Impact46` (#157), a spiky white burst, Size 1.0T, life 0.1; 13. `ground_dust_wide`
(#271) at the victim's feet; 14. a second ink ring at 1.6T. Everything x1.25.

## 8. The Archer (Sniper: stylish, precise)

**The actor and the feel.** A marksman's quick shot: the effect is a clean snap at the bow, a green streak that shows the
arrow's flight (short, 9 studs, so it must be bright and quick), and a pierce on contact that goes through the target
in the arrow's direction. Colours: white, mint (220,255,235), lime (150,255,120), emerald (20,180,90), deep green-black
(6,30,18).

**Release (at the release frame; at the nock, aimed along the shot).**

1. *Release glint*: `lens_glint_white` (#297) at the bow grip, camera-facing, Size 0.6, life 0.06, mint, Brightness 8,
   LightEmission 1.
2. *String snap ring*: `LibRing` (#316) square to the shot at the nock, Size 0.15 -> 0.5, life 0.14, mint, LightEmission
   1, Brightness 3.
3. *Air ring*: `LibWindTorn` (#311) square to the shot one stud ahead of the bow, Size 0.3 -> 0.8, transparency 0.4 -> 1,
   life 0.2, white, LightEmission 0.5, Brightness 1.5.
4. *Muzzle streaks*: `Spec38` (#16), 5, in a 15-degree cone along the shot, Speed 25, Drag 15, Squash -1.5, Size 0.2 ->
   0, life 0.15, emerald, Brightness 8.
5. *Dark puff*: `wisp_tiny_dark` (#289, 8x8), deep green-black, Size 0.4, life 0.25, Brightness 0.2, LightEmission 0:
   the dark beat behind the bright snap.
6. *Windup tell* (the draw): one `sparkle_thin` (#295) at the nock as the hand reaches the string, Size 0.25, life 0.15,
   lime.

**The arrow's flight** (on each flight arrow part, WeaponController `loose`; switched off when it sticks or ends):

7. *Core trail*: a Trail between two attachments across the shaft (0.12 studs apart), texture `Full wind 2` (#68),
   white, Lifetime 0.08, LightEmission 1, Brightness 3, WidthScale 1 -> 0.
8. *Body trail*: a second Trail 0.35 studs wide, texture `Sideways Trail 2` (#144), lime to emerald, Lifetime 0.14,
   LightEmission 1, Brightness 2, transparency 0.2 -> 1.
9. *Head glint*: `sparkle_thin` (#295) at the arrowhead, Rate 40, life 0.05, lime, Brightness 10.

*Charged extras* (BowShotFull at any charge, by the spectrum): a held glow at the nock while drawing (`LibGlow`, #321,
emerald, Size 0.4 -> 0.6 x the charge, Brightness 3); `Speed lines` (#141, 4x4) along the shot at the release, Size
1.2, life 0.15; the trails x1.4 wide and the head glint brighter.

**Hit (on the victim's torso; the pierce direction is the arrow's flight direction).**

1. *Pierce flash*: `Star113` (#124), four-point, Size 0.6T, life 0.06, white, Brightness 10, LightEmission 1.
2. *Pierce line*: `LibLensLine` (#315) along the arrow direction on screen (computed per viewer), white, Size 1.0T,
   Squash 0.7, life 0.1, Brightness 10.
3. *Green line*: the same, lime, Size 1.1T, Squash 0.5, life 0.15, Brightness 4.
4. *Petal burst*: `splash_petals_white` (#306, 5x5, 24 frames), emerald, Size 0.5T, life 0.25, LightEmission 0.3,
   Brightness 2, camera-facing.
5. *Dark twin*: the same, deep green-black, Brightness 0, LightEmission 0, Size 0.55T, ZOffset -0.2.
6. *Ring*: `LibRing` (#316) square to the arrow direction, Size 0.2T -> 0.7T, life 0.2, mint, LightEmission 1, Brightness 2.
7. *Through-sparks*: `Spec38` (#16), 8, in a 25-degree cone along the arrow direction (out of the far side), Speed 20-35,
   Drag 12, Squash -1.5, life 0.2, lime and white, Brightness 10.
8. *Specks*: `OffCentered Spec 17` (#41), 5, drifting, life 0.4, emerald, Brightness 8.
9. *Mist*: `smoke_swirl_pale` (#262), mint, Size 0.4T, life 0.35, Brightness 0.6, LightEmission 0.3.

*Charged extras*: 10. `Impact46` (#157) spiky burst, lime, Size 0.8T, life 0.1; 11. `LibShockFlip` (#319) ring, Size 0.4T
-> 1.2T; 12. twice the through-sparks. Everything x1.25.

## 9. Self-review: how every piece is checked, and the failures I expect

### 9.1 Automatic (Lune tests, every gate)

- Every texture of every M1 layer is in `VfxLibrary` (library only; no Blender or script textures).
- Every layer's flipbook layout matches its texture's grid in `VfxLibrary`, and every flipbook is OneShot (Studio can
  reset it to Loop: T12).
- No perpendicular-oriented layer has Speed 0 (it would vanish).
- Each kit's swing and hit each has at least one dark layer (LightEmission 0, Brightness at most 0.4), at least one hot
  layer (Brightness at least 5), and at least the layer counts in section 3.
- All lifetimes within the effect's end (swing 0.5 s, hit 0.5 s; "all disappear together"); flashes at most 0.06 s.
- ZOffset at most 2 on swing layers (study lesson: ZOffset 7 pushed particles past a close camera; 3 was the cap).
- The finisher is at least the plain set in size and layer count; the charged scaling is monotone in the charge.
- Every weapon M1 clip in `AnimController` CHAIN_SWINGS (and the charged and dash clips) has an arc in `M1Arcs`, with a
  unit normal and a radius between 3 and 7 studs.

### 9.2 In Studio, layer by layer (the owner's method, run by me)

A Studio-only preview (an attribute on the local player, ignored outside Studio) plays a chosen kit, hit and charge on
my character against the practice dummy: the clip, the swing at its strike, the hit on the dummy. For each layer, in
the build order of section 6 of the vault method (main shape first, then flash, specks, dark, rebalance, extras):

1. Frozen at TimeScale 0.1, screenshots from the game camera (behind and above the attacker), the side and the front.
2. At full speed: screenshots at strike +0.02, +0.06, +0.12, +0.2 and +0.3 s.
3. On the lobby's pale floor and on a darker arena floor.
4. At gameplay distance first, then close.
5. In greyscale in my head: does the core, the body and the dark read as three values?

### 9.3 The checklist each kit must pass before the next starts (from the owner's earlier verdicts)

- [ ] Reads as the weapon (a cut, a chop, a shot, a punch), not a spell ("looks more like a magical spell").
- [ ] A miss shows no explosion; a hit is clearly more.
- [ ] Visible from behind, side and front (camera-facing companions to every flat shape).
- [ ] Nothing drawn through the body from behind; nothing pushed past a close camera.
- [ ] Not left behind when running; the hit follows the knockback.
- [ ] Everything ends together; no stragglers.
- [ ] Sharp points stay sharp; every arc faces the way its blade went (no random facing).
- [ ] Sizes from the palm, blade or torso; envelopes bigger than what they wrap.
- [ ] Some layers glow, others stay dull; a dark layer reads on the pale floor.
- [ ] Neighbouring white layers carry different tints; nothing merges into one glow.
- [ ] Sparks travel slow enough to be seen move ("they kinda just spawn"), and stop within about a torso.
- [ ] The starter (Boxer) is clearly less flashy than the three weapon kits.

### 9.4 Foreseeable failures and what I do about each

- **A crescent faces the wrong way or lies in the wrong plane**: the arcs come from measured paths, and every arc is
  photographed frozen from three sides before the next layer goes on.
- **A texture shows blank or wrong in play** (two showed blank on the wall: #305 sparklines and #310 LibSlashWind):
  those two are not used; every chosen texture is seen in play before it is kept; all M1 textures are preloaded when the
  game starts so the first hit does not pop in.
- **Flipbook plays all frames as one blurred quad**: Roblox needs a 1024 x 1024 image for flipbooks; the owner-sent
  textures were uploaded at 1024, the pack textures already work as flipbooks in their packs. Any that does not animate
  in play is dropped.
- **Effects pile up and lag** (four hits a second, eight fighters): templates are built once and cloned; a swing is
  about 30-50 particles and a hit 40-60; clones are destroyed by Debris as soon as their longest layer ends. Measured in
  Studio with the profiler's particle count after the build.
- **The swing plays on a refused or cancelled swing**: the strike effect waits for `AtStrike`, which a cancelled swing
  never reaches (`CancelSwing`).
- **The hit plays at the wrong spot for the archer**: the hit anchors on the victim's torso, never on the bow's
  strike tip.
- **Remote fighters' swings lag a frame**: acceptable; it is the same for the animation.
- **Hit-stop freezes particles forever if the body is removed mid-freeze**: the TimeScale restore runs on a timer, not
  on the body.

## 10. Build order and acceptance

1. The library module, the arcs script and module, the runtime and its tests (gate green before any look).
2. The Boxer (swing, then hit), reviewed layer by layer.
3. The Samurai (swing, then hit).
4. The Greataxe (swing, then hit).
5. The Archer (release and flight, then hit).
6. The finisher, dash, charged and air variants of all four, reviewed per kit.
7. Wiring into FxController in place of SwingTrailFx and PunchHitFx for the four kits (the old modules stay for
   anything else that still uses them), the preview removed or kept Studio-only, the gate, a build stamp, a full play
   check of every kit, commit and push.

**Acceptance.** In Studio, for each kit against the dummy, from the game camera: hits 1-3 show the kit's own swing
every time and its own hit only on contact; hit 4 is visibly a notch bigger; a fully charged M1 is clearly more than a
tap; the Archer's arrow leaves a green streak and pierces; the Boxer's effects are clearly the plainest of the four.
Every item of 9.3 holds. The owner then judges the set.

## 11. Built, and what the review changed (2026-12-02, rework-57)

Built as planned (Fx/M1, Config/VfxLibrary, Config/M1Arcs, tests/M1Fx.spec.luau). The Studio review changed four
things the plan got wrong, each found on a real frame:

- **The hit was hidden** inside the victim's torso and behind a guard held in front of the chest. It now sits on the
  torso's front, 0.35 torso heights toward the attacker.
- **The Boxer's colours vanished** on the lobby's cream floor (cream and pale gold, additive). Its shape layers are
  amber and brown now, the glow layers cream and white, and a camera-facing strike glint gives the swing its hot point.
- **A cut in its true plane is edge-on** from the game camera (a chest-high, nearly flat sweep seen from just above
  is a thin line). Each viewer now tilts the crescent plane 0.6 of the way toward its own camera, on the side of the
  real normal (so the sweep keeps its direction), and the crescent's centre moves 0.35 of the blade's reach forward,
  so it lies round the target line instead of round the attacker (from behind it first read as a halo).
- **Every crescent texture faces its own way.** Each one's bulge was measured flat from above, frozen at 0.1 s, and
  turned (`turn`) so it points at the strike direction. The arc layers were enlarged to about three quarters of the
  blade's reach.

Seen in play from the game camera, at real speed (contact sheets in study/vfx_m1): the Samurai's four cuts (a
white-to-cyan arc sweeping about 0.2 s, the finisher a visibly bigger stack with an indigo under-crescent), the
Greataxe's cuts (orange flame arcs over dark red ink), the Boxer's hit (an amber and white star burst in front of the
guard). Checked in code and by counting carriers, not judged by eye: the Archer's release and arrow streak run on
every shot (the release was too small to read from behind in a sunlit frame and was enlarged x1.6 afterwards, not
re-seen); the hit-stop freeze; the charged spectrum and the air shot; other players' swings (deferred after the clip
starts). Not yet judged: the four hits from the front and side one by one, the Greataxe chop's floor dust, the
Samurai cut line through the target at full speed, the Archer at full speed, all on a dark arena floor.

Still open for the owner's verdict: the crescent textures' arcs are wider than the blade's 180-degree sweep, so from
directly behind a cut still curls round the body more than a pure "in front" slash would.

## 12. Second review pass and the class decision (2026-12-02, rework-58)

- From the game camera the attacker's own body hides a torso-sized hit at the contact point. Hits grew: weapon kits x1.6,
  the Boxer x1.25 (size test: at most 3.4 torso heights across for the weapon kits, 2.2 for the Boxer).
- The Archer's pierce lines run along the arrow, so from behind they shrink to nothing: its camera-facing parts (pierce
  star, petals and their dark twin, ring) grew a further x1.4; the arrow streak is wider (0.6) and emerald at
  LightEmission 0.4 so it reads on pale floors; the release rings sit 1.6 and 2.4 studs along the shot, clear of the body.
- Seen in play: the Archer's arrow streak and pierce from the side; the Boxer's jabs (a gold spark and glint, a dark puff)
  from the side, its finisher (white flash, gold ring burst) from the game camera. A Boxer jab's hit is mostly hidden by
  the attacker from directly behind.
- **The owner, 2026-12-02: the weapon classes (sword, bow, axe) are dropped** ("classes r kinda stupid, especially with
  our game be primarily focused on punching"); the elemental kits (Frost, Dragon ...) come back, newly designed by the
  owner. The weapon kits' M1 sets stay in the code until those designs replace them; the runtime, the library module,
  the placement rules and the review tools carry over. Not reviewed further: the Greataxe's floor dust, the Samurai cut
  line at full speed, a dark arena floor.
