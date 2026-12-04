# Remaking every effect in the game: plan v1 (2026-12-03)

Status: a plan for the owner's review. Nothing is built. Written from the effect code and its headers, the kit
list, and the vault notes named at the end. I did not open the game and watch each effect play for this plan, so
"what is wrong now" below is from the code, the dates and your earlier verdicts, not from fresh film.

## What is in the game now

The game has effects from three different periods, and that is the first thing wrong with it: they don't look
like one game.

**The plain white set (13 to 25 November).** Dash, dash charge, jump and landing bursts, the hard-step burst, the
air-punch gust, the bump puff, the launch trail, the clash pulse and repel, the swing ribbon and the fallback punch
spark (`DashFx`, `StepBurstFx`, `AirFx`, `ClashFx`, `SwingTrailFx`, `PunchHitFx`). They were built under the
"basic, plain white and grey, thin rings, no black" rules that you retired on 28 November, and most use textures I
drew myself, which you said were the real problem. The step burst still has a toothed ring and a ticked ring. The
footsteps (1 December) are the exception: library textures, no glow, small.

**The kit sets (2 and 3 December).** Eight M1 sets (`M1Boxer`, `KitM1Sets`) and fourteen specials (`KitFx`), from
library textures. Your verdict on that pass was "off place or just not very good at all especially the bruiser
ones", the ice was "a straight line of spikes", and the M1 sets all share one skeleton of layers dressed in
different colours. Six specials were then patched with an artist's original through `PackFx` (fireball blast, fire
pillar, gale slash, dust blast, violet hit, dragon coil). Those are the strongest things in the game, but each
sits inside an older effect, so one skill mixes two levels of quality. The Boxer's own two specials (Gut Punch,
Barrage) have no effect of their own that I could find, and neither do the kits' uppercuts, slams, counters, dash
punches, a blocked hit or a guard break: they fall back on the plain white set.

**The ultimates.** Haymaker Rush (flash step, barrage hits, release, two drawn impact frames) is black and white
from 19 November. Flashover is from 2 December and was simplified at your request.

**Dead code.** `BeastFx`, `BruiserFx`, `DragonFx`, `InfernoFx`, `TricksterFx`, `SkillFx` and most of `FrostFx`
only answer skills that no kit gives any more. They are not remade. I would delete them at the end, keeping the
freeze block and the ice pieces, which are live.

## What "remade" means here

Every effect is rebuilt by the method that has worked, not retouched. That method, from the notes:

Each effect starts from the closest artist's original among your downloads, copied and edited one change at a
time, or is composed from the VFX Studio catalogue with every layer's drawing searched across all the sheets. No
drawing for a burst, smoke or splash is shared between two effects. Nothing is drawn by me.

Each has three beats: a flash that is the biggest and shortest thing, a shape you could name, and leftovers that
last several times longer. Each bright shape has a dark copy behind it. Colour comes from Brightness on a
saturated colour, not from glow. Every layer gets its own pace of growth. Hits are sized against the victim's
torso, swings against the fist.

For each effect the plan says how its main shape is built (a solid mesh, particles, or beams) and why. That is
chosen per effect. A mesh core is one of the options, not the default.

The swing and the hit stay separate, so a miss looks like a miss. Nothing covers the fighter's body. Each is
checked from behind (the game camera), from the side and from the front, on grass, snow and the pale lobby floor,
fired by a real key press against a dummy that can be hit, and filmed beside the original it came from.

What must be kept: the two runtimes that play layers as data (`M1Fx`) and artists' originals (`PackFx`), because
they are already pooled and cheap in a full round; every effect's timing against its move; and the rule that all
of it is decoration on the client.

## The order, and why

**Pass 1: one complete example.** One piece finished to the end and shown to you before anything else, so the
standard is agreed on a real thing. My pick is the Boxer's M1: the windup tell, the swing, the hit, and the miss,
on the four punches that were just remade in Eclipse. It is the weakest attack in the game, so it sets the floor
every other effect is measured against, and you see it more than anything else. It stays modest: a glint and a
crack of air on the swing, a compact warm spark on the hit, about the size of a head.

**Pass 2: what every fighter does.** Dash, dash charge, jump, landing, hard step, air punch, bump, launch trail,
clash, block and guard break. Small, quick, mostly white with a little of the wearer's kit colour. The approved
dash is the model for how much is enough.

**Pass 3: the seven kits' M1 sets.** Each gets layers only its element has, not a recoloured copy of the Boxer.
Basic kits stay simple; the advanced ones are stylish.

**Pass 4: the specials, kit by kit.** Sixteen skills. Each kit is done whole (both skills, plus its uppercut,
slam, counter and dash punch) so a kit looks like one thing. Order by how weak they are now: Bruiser, Frost,
Beast, Trickster, Tempest, Boxer, Dragon, Inferno.

**Pass 5: the two ultimates**, last, because they borrow from everything before them.

That is about forty-five effects. It is several sessions of work, not one.

## What I would decide myself unless you say otherwise

- Kit colours stay as they are: Tempest green, Inferno fire, Frost ice blue, Trickster violet and pink, Beast
  crimson, Dragon gold, Bruiser dust brown and gold.
- After the first example I pick looks myself from the references and your downloads, film each beside its
  source, and report at the end of each pass.
- Sounds are not part of this. An effect keeps the sound it has.

## Scope, settled by the owner (2026-12-03)

"the remake will involve everything vfx, dont worry about animations though right now."

- **Everything is remade**, including the six pieces approved before: the dash dust puff, the Frost ice eruption,
  the fireball blast, the dragon coil, the footsteps and the two drawn impact frames. The approved versions are
  the bar to beat: each new one is filmed beside the old one, and the old one stays in Git.
- **The ultimates are in.** They are still done last. My reading of "everything vfx": their impact frames and
  screen tints count as effects; their camera moves do not.
- **No animation work.** Every effect is fitted to the clips as they are now: their strike frames, reach and
  poses. Where a clip makes an effect look wrong (a fist that stops short, a hit hidden by the body), I note it
  for later and do not touch the clip.

## Still open

- **The first example.** Unanswered, so I take my own pick: the Boxer's M1. Say if you would rather judge the
  standard on a special.

## What I am unsure of

- How each current effect really looks in play today. Before designing a pass I would film its effects as they
  are, so each design starts from what is on screen.
- Whether your downloads hold a good original for every element. Ice and wind are thin: the water burst failed as
  ice because it still moved like water. Where nothing fits, I will send you a request for what to look for
  instead of making one.
- The place is still not synced with Git because of the unfinished harbour scripts, so play tests of the real
  game may need that settled first.

## Notes this rests on

`63 VFX Creation`: Pro VFX Files Compared; Pro VFX Curves and Construction; Staged Skill Effects; Whole
Performances; Gold Set; How Roblox VFX Is Built; VFX Studio Texture Catalogue; VFX Studio Mesh Catalogue; VFX
Reference Library. `56 Field Notes`: Adapting a Pro Effect; Remaking Kits; Mesh and Beam VFX in Roblox; Art
Verdicts. Vault root: Skill - Designing Game Art From References.
