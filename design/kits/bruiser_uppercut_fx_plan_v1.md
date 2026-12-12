# Bruiser uppercut (BrzUp): effect and sound plan, v1 (for the owner's review)

Status: plan only, nothing built. Written 2026-12-11 after the animation was uploaded (id 109497321498033, hold still).
The Bruiser is the kit that becomes the complete example of a remade move: animation, effect and sound together.

## What plays today, and why it has to change

Today every kit's uppercut lands with the same shared effects, written before the remake. When the hit lands
(Controllers/CombatController, the uppercut branch), the game plays four things. `SkillFx.uppercutHit` is a column:
a white ray, a star and a glow ball on the victim, nine needle streaks thrown straight up and a dome. `HitBurst` is
the kit's ordinary M1 hit (for the Bruiser, the stone set in Fx/Kits/KitM1Sets: a gold star chunk, puffs, rocks,
dust and an ink ring). `AirFx.ribbon` is a white trail left behind the victim for 1.2 s. And a camera kick of 0.4.
The sounds are the string's launching hit `m1_finish` plus the `launch` whoosh, two sounds at once, and the swing
is the heavy woosh (Core/SwingSound, settled on 2026-12-07).

None of that was designed for this move. The column is the same white shape on every kit. The M1 burst says "an M1
landed", not "a launcher". Two sounds stacked at the contact break the one-sound-per-event rule. And nothing marks
the wind-up, so the new 0.3 s scoop (the game stretches frames 0 to 11 of the clip over GameConfig.Uppercut.Windup)
reads as dead time.

## The reference

ONE reference, as the effects rule asks: the same SSB uppercut the animation was built from, YouTube `jURuDnqkyaM`
at 611.8 s, the 30-frame sheet at `study/refs/kit_moves/bruiser/uppercut_jURuDnqkyaM_611.8s.jpg`. I also cut the
library's TSB Garou uppercut (`55k1FFlAheI`, 0:04.3 to 0:07.3, 20 fps sheet in the session scratchpad). The camera
is too far away and the moment is a combo with water slabs, so its layers can't be read. It is not used.

What the SSB sheet shows, frame by frame (its frames are about 1/20 s apart):

- Frames 0 to 2, the wind-up: nothing but the body.
- Frames 3 to 5, the scoop: a dark smoke smear, near-black with a purple edge, trails the fist from the hip down to
  the floor and up. It is the only effect in the wind-up, and it is dark, not glowing.
- Frames 4 to 8, the contact and lift: the victim flashes a flat pink-red for about four frames as they rise. The
  dark smear is still hanging where the fist went.
- Frames 6 to 12, the launch: tall thin vertical lines, black and white mixed, much taller than the bodies, shoot up
  past the victim. They are the strongest thing on screen and say "up" without any shape.
- Frame 12: a big white flare at the attacker's feet, with a low ring of white dust. It is a single frame of light,
  then pale smoke for about five frames.
- Frames 13 to 22: the victim is out of shot, with a few white wisps. The thin red line is the game's own target
  marker, not an effect.
- Frames 23 to 29, the fall: more vertical lines as the victim comes down, then on landing a big pale dust cloud
  with grey floor slabs kicked up.

The principle to learn from it (not copy): a launcher is drawn with VERTICAL lines, not with a bigger burst. The
wind-up gets one dark, heavy smear. The contact gets a short flash on the victim. The light goes on the floor
under the attacker, as if the push came from the ground. Most of the screen time is lines going up.

My question 1 is whether this reference is allowed. It is not in the VFX Reference Library. I found it for the
animation, and your rule for effects is your references or newer TSB and Heroes Battlegrounds.

## The design, beat by beat

All particles, built the way the kit's M1 set and Quake already are (Fx/KitFxCommon, FxKit pools, textures only from
Config/VfxLibrary and VFX Studio's library). The colours are the Bruiser palette: gold body (255,176,40), bright
(255,224,112), deep (196,104,14), the M1 set's stone (52,48,52) and soft dust (150,140,130). Shockwaves stay white,
as for every kit. Times below are in the game's time, with the 0.3 s wind-up.

**1. The scoop smear (wind-up, about 0.10 s to 0.30 s).** One dark smear follows the fist on its way down behind
the hip and up. It is the reference's dark smoke, in stone and dust instead of purple: near-black stone (52,48,52)
at the core, fading to the soft dust colour at the edge, with no glow (Brightness 1, LightEmission 0). It is a
short ribbon or a chain of about 8 soft smoke puffs left at the fist each frame, each living 0.25 s, about 0.9 studs
across, shrinking slightly and drifting upward 1 stud as they fade. At the bottom of the scoop, where the fist is
nearest the floor, 3 or 4 dust puffs kick off the floor by the rear foot (VsDust, 1.2 studs, 0.35 s). It must read
as weight being gathered, and it must not be bright. The kit's strike glint (SparkleBold, 0.6 studs, 0.07 s) blinks
on the fist two frames before contact, as on the M1s. How to judge: from the game camera at real speed, the arm's
path is visible as a dark curve for a moment, and nothing in it glows.

**2. The contact (the strike frame).** This replaces both the shared column and the M1 burst for the Bruiser. A
white flash on the victim's torso for 2 frames (MxGlow, 1.6 studs). The kit's gold star chunk (StarChunkShaded) at
about 1.4 times the M1's size (about 2.4 studs) for 0.12 s, with its dark twin behind it. Five or six dark stone
chips (VsRocks) thrown UP in a narrow cone, 25 degrees around straight up, not along the punch, travelling 3 to 4
studs and falling back, gone by 0.4 s. The victim's own pink-red flash in the reference is a body tint, which the
game cannot do today (the M1 plan said the same). It is left out, unless you want it as a separate piece of code
work.

**3. The launch lines (from the strike, about 0.35 s).** The main layer, from frames 6 to 12 of the reference. Ten
to fourteen thin vertical needles (Tex.Needle, squashed long), black stone and white mixed about half and half,
rising past the victim from about knee height to well above the head, 6 to 9 studs tall each, fast (80 to 135
studs a second, as the current column's streaks move). They are staggered over the first 0.15 s, so they keep
coming for a beat, and spread in a ring about 1.5 studs round the victim's path so they read from the game camera
behind the attacker. They follow the victim's rise for the first 0.2 s (attached to a part that moves up with
them), then are left behind. White lines carry LightEmission 0.3, dark lines none. They replace the current
column's nine white needles, which were the right idea in only one colour and too few.

**4. The floor flare (the strike frame plus one).** The reference's white flare at the attacker's feet, made the
Bruiser's: one frame of white-gold light on the floor under the attacker's front foot (a flat glow, 3 studs, 0.06
s), then a low white dust ring (the white shockwave rule) 5 studs wide spreading over 0.3 s, and the kit's crack
(VsCrack, hot gold, 1.8 studs) on the floor under the punch for 0.5 s. It must sit flat on the floor
(FxKit.floorUnder) and must not cover the attacker's legs.

**5. The flight trail.** Keep today's white ribbon behind the victim (AirFx.ribbon, 1.2 s, width 2.4). It already
does what the reference's wisps do, and it is shared by every kit's uppercut.

**6. The landing (the victim hitting the floor).** The reference ends on a big dust cloud with floor slabs. The
game has its own landing effects for thrown bodies, shared by every throw. My question 3 is whether this move's
landing gets its own bigger dust and slabs, or stays with the shared landing. I would leave it shared: the slabs
belong to the Bruiser's Quake and Slam, and repeating them here would blunt those.

**Camera.** Keep today's 0.4 kick at the strike and the extra hit stop the uppercut already has.

## Sound

One whole, dry, soft sound per event, mostly below 2 kHz (the standing sound rules), and the move read beat by
beat before any search (`design/sound_moments.md` gets a Bruiser uppercut entry).

- **The swing:** keep the heavy woosh (settled 2026-12-07, Core/SwingSound). It already starts with the scoop.
- **The contact:** ONE sound in place of today's `m1_finish` plus `launch`. It is a deep, dull body blow with a
  short gritty stone crunch on its tail and a rising rush of air, all in one recording about 0.6 to 0.9 s long:
  "a heavy fist into a body that throws it upward". No metal, no ring, no wet or gore sound. It would be wired as a
  new role, `bruiser_up_hit`, played at the strike, hit only. A miss plays nothing extra.
- **Sources,** in the order that has worked here: sounds built from Sonniss files (31 % kept), then downloads
  (24 %). Roblox and ElevenLabs only if those fail. The CLAP ear names candidates, it does not judge.
- **Your pick:** one seven-step ladder from lightest to heaviest, played in game time on the move's own film, and you
  answer with a `ladder` or `picks` line, as before.

## What I'd build, and in what order

- **No Studio:**
  - the code: a Bruiser branch in the uppercut's hit path, so other kits keep the shared column until their turn
    (my question 2);
  - the wind-up smear hooked to the clip's swing;
  - the sound role;
  - the sound search and the ladder.
- **Studio, one visit,** in a place built from the code with a floor and an R6 dummy:
  - pick the textures on a numbered board from the library (needle, rocks, dust, crack, star chunk);
  - film the move at real speed from the game camera, with and without each layer;
  - send you the film.
- **Order of judging:** you see each layer added one by one in play, as the VFX layers rule asks: first the launch
  lines, then the contact, then the floor flare, then the smear. Then the sound on the finished picture.

## Acceptance check (what to look at)

From the game camera, at real speed:

- the scoop leaves a dark curve that does not glow;
- at the hit, the eye goes UP: thin black and white lines rise past the victim for about a third of a second;
- the light is on the floor under the attacker, not a ball on the victim;
- nothing covers the attacker's arm at contact;
- one sound plays at the hit, and it sounds heavy and dry;
- with the colour removed, it still reads as stone and dust, not as another kit's recolour.

## Unsure

- How the needles read on the arena's pale floor and against a pale sky. Black lines may carry more than the white
  ones.
- Whether a dark smear on the wind-up looks like smoke or like dirt on R6 blocks. If it looks like dirt, the fall-back
  is the same smear in soft dust colour only.
- Whether 0.35 s of lines is long enough when the victim leaves the shot quickly. Lift is 100.

## Questions for you

1. May I use the SSB uppercut (`jURuDnqkyaM`) as this effect's reference, though it is not in your library?
2. Should this be the Bruiser's own uppercut look, with the other kits keeping the shared column until their turn?
3. Should the victim's landing keep the shared landing effect, as I suggest, or get its own dust and slabs?
4. In the wind-up, dark stone smoke, as the reference has, or soft dust only?
