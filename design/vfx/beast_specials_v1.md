# Beast specials: effects remake plan, v1 (2026-12-06)

Pass 4 of `design/vfx/remake_all_v1.md`, third kit (after the Bruiser and the Frost). A proposal for the owner's
review: nothing here is built until it is agreed. Sounds are out of scope (each effect keeps its sound) and so are
the animations (effects are fitted to the clips as they are; where a clip hurts an effect it is noted, not
touched).

What I read for it: the live code (`src/client/Fx/Kits/KitFx.luau` lines 995-1150, `SpecialController.luau`
`play.Maul` and `play.BeastLeap`, `CombatConfig` Maul and BeastLeap, `KitM1Sets.luau` Beast section,
`AnimClipsKitStyles.luau` BstR/BstT/BstUp/BstSlam/BstCtr/BstDash); the vault's
`63 VFX Creation/VFX Reference Library.md` (twelfth batch, the claws, and its slam references);
`56 Field Notes/Session Review - Beast claws, stance and claw string (2026-12-06).md`;
`56 Field Notes/Session Review - Frost slide mist and trail gap (2026-12-06).md`;
`56 Field Notes/Adapting a Pro Effect - Edit the Original, Do Not Rebuild It.md`; and the memories on claws, realistic
clouds, white shockwaves, one reference per effect and kit hits having their own element.

## Where the Beast stands now

The Beast was rebuilt as a claw fighter on 2026-12-06: the claws model, a Wolverine-style guard, and a four-hit claw
string keyed in Eclipse (BstHit1 to BstHit4). Its M1 hits got a new look the same day, built from the owner's three
claw stills and MilkCup's video: three glowing lens-shaped marks side by side along the cut, each a white core inside
a crimson hue with deep red tails, plus a spiky exit burst, a spray along the cut, dark specks, a grey ghost and
sparks. The owner's words on it were "super glowy like a glow stick ... please please please follow the references"
and, on the third build, "the claws look nice but as vfx as a whole its a bit plain". Neither the string nor its marks
have been judged in play yet.

The two specials were never brought along. They still wear effects from the Lethwei-era kit of 2026-12-02, and the
kit's other clips (BstR, BstT, BstUp, BstSlam, BstCtr, BstDash) are also the older hand-keyed ones, not Eclipse claws
work. So the Beast now looks like two different kits: a glowing claw fighter on M1, and a red-beam brawler on R and T.
This plan fixes that by making both specials speak the claw language of the M1 set, larger and heavier.

## 1. Frenzy (R, `Maul`): the four rakes

**What it is.** A lunge of 60 studs a second for 0.55 s, during which four rakes land 0.13 s apart (the first at
0.12 s), each dragging the target along; the fourth reaches 11 studs and throws them (launch 105, up 40). The body
plays BstR for the first rake, then BstHit2, BstHit1, BstHit2 for rakes two to four (the "Left"/"Right" swings mapped
through `KIT_SWINGS`).

**What is wrong now, and how to tell.** Each rake draws `clawMarks`: three thin red Beam lines 2.6 studs in front of
the Beast at torso height, slanted 38 degrees one way then the other, swiped in over 0.06 s, held 0.05 s and wiped off
over 0.1 s, with a dark red edge under each. They are flat, thin and dim next to the M1 marks; they are drawn in front
of the Beast whether a hand is there or not, so the slant does not follow the swing the body is actually playing; and
they are the 2026-12-02 look the M1 set has since replaced. To see it, film one Frenzy from behind and one from the
side and put a frame of a rake beside a frame of the M1 hit: the M1 mark glows like a glow stick, the Frenzy line is a
thin red pencil line. A Frenzy rake that lands shows the ordinary hit on the target (it goes through
`CombatService:Strike`); I will confirm that on the first film.

**The intended result, beat by beat.** Rakes one to three each draw one claw cut in the M1 style: the same three
lens marks, white core in crimson, with the same direction as the swing that plays (BstHit2's 135 degrees, BstHit1's
315 degrees; BstR's own cut direction is read off the clip's hand path before the build, my starting guess is a
falling cut like BstHit1). Because the Beast is moving at 60 studs a second, each cut is placed in the world where the
hand crosses the target's torso height and left there, not carried on the root: the marks hang in the air behind the
lunge for their short life, so the four cuts read as a row the Beast tore through. That is the change in feel I am
after: the M1 cut is a single mark at the target, Frenzy is a corridor of marks. Each cut is about a third larger than
an M1 mark (starting value 1.3 times), its marks appear in one or two frames like the M1's, and they fade over about
0.2 s. No new layers are invented for the first three: they are the M1 layer list, scaled.

The fourth rake is the throw. My suggestion is the one thing Frenzy adds that the M1 string does not have: the long
ground rake from Marani's claw combo (`oRNGQYBS8Rs`), three parallel gouges torn along the floor in the throw's
direction, about 8 studs long, glowing crimson at first and cooling to dark scars over about a second, with a short
spray of dirt kicked up along them. That is the reference for the last rake and only for it; the first three keep
the M1 references. The throw itself already gets the shared launch smoke trail on the target (`AirFx.trail`), which
stays.

**What must be kept.** The timing (the marks come at the rake beats the server uses), the sound `beast_rake` with its
rising pitch, the crimson of the kit, and the M1 marks' look exactly as they are: Frenzy borrows them, it does not
re-tune them.

**What it needs from the project.** The M1 cut layers (`KitM1Sets` `slash()`) exposed so KitFx can play one cut at a
point with a size and a direction; the hand position at each rake (AnimController already gives the swing arm); for
the ground rake, a gouge texture from the library or VFX Studio (to be searched across the whole plugin, not a
favourite) and the dirt spray from the Bruiser's approved `StoneSmoke` cloud or the `DustBlast` pack.

**What I am unsure of.** Whether three trailing cuts at 60 studs a second read as separate marks or smear into one
streak at 18 fps in Studio (real clients run faster, but my films do not). Whether the old BstR clip's hand path gives a
clean direction for the first cut. Whether Marani's ground rake is a scar on the floor or a slash just above it; I
will study it at 10+ frames a second before building.

**Acceptance check.** Film from behind the player, from the game camera, at real speed. Pass when: every rake's marks
appear where the hand is, in the direction it travels; the marks look like the M1's (put an M1 hit frame and a Frenzy
rake frame side by side) but bigger; the first three cuts are still visible as a row when the fourth lands; the ground
rake lies flat on the floor in the throw's direction and fades out rather than popping; nothing blocks the view of the
target.

## 2. Pounce (T, `BeastLeap`): the take-off and the landing

**What it is.** After 0.1 s the Beast is thrown up (46 times 1.3 studs a second) and across toward the nearest
fighter within 50 studs, landing on them; the landing hits everyone within 8 studs (launch 45, lift 50). The body
plays BstT, an older hand-keyed clip.

**What is wrong now.** The take-off throws `rollDust`, the round cartoon `VsCloudPuffs` that the "clouds realistic,
not cartoon" rule retired. The landing stacks nine things from the shared library: a ring of floor chunks
(`Crater.ring`), thrown chunks, a white `flash(5)`, an ink ring and a two-tone ring 16 to 18 studs wide, a flat
`VsCrack` decal, eight `VsRocks` particles and `VsDust` smoke. None of it is the Beast's: the same rings and crack
belong to other kits' slams, there is no claw in it, and the flash and the two flat rings are the comic-book look the
newer work has left behind. Film one from the side to see it.

**The intended result.** The take-off: a low burst of real dust and torn grass where the back foot pushes off, from
the Bruiser's approved `StoneSmoke` cloud (neutral pale grey, the owner's pick from nine), smaller than the Bruiser's
Quake (about one character height wide, starting value), thrown back away from the jump direction, gone in about
0.6 s. No ring, no flash.

The landing is the main beat. My suggestion, from one reference, TSB's downslam (`55k1FFlAheI`, filed in the
library for its slabs): the floor breaks under the Beast into a few big tilted slabs (the existing `Crater.ring`
already makes floor chunks, kept but tuned to that video's count and size after studying it), with three claw gouges
torn across the broken floor in the direction the Beast landed, the same gouge as Frenzy's ground rake so the two
skills share a mark. Dust rolls out low from under the slabs (the `StoneSmoke` cloud again, a ring round the impact,
the way it works in the Quake), and a few rocks are thrown. The flash, the ink ring, the two-tone ring and the flat
crack decal all go. If a shockwave is kept, it is white (that rule covers every kit). Size: the hit reaches 8 studs,
so the broken floor sits inside about 6 studs and the dust reaches the 8-stud edge, so the effect shows the hit.

**What must be kept.** The timing (take-off at the startup, landing found by the same ground check), the sounds
(`swing_heavy`, `boom_low`), the hit's size, and the gouge shared with Frenzy.

**What I am unsure of.** I have not yet studied the TSB slam video frame by frame; the slab count, how long they stay
and whether the dust comes before or after the slabs come from that study. `55k1FFlAheI` and `ZwobFglymJM` (HBG crater
chunks) are both in the library for slams; the rule is one reference per effect, so I name TSB and keep HBG out unless
you prefer it.

**Acceptance check.** Two real-speed films, side and behind. Pass when: the take-off dust reads as real dust, not
puffs, and stays at the foot; the landing shows broken floor, three claw gouges facing the landing direction and a
low dust ring, with no flash or flat rings; the broken area is about the size of the hit; and a frame of the landing
put beside the TSB reference shows the same ingredients in the same order.

## 3. The uppercut, slam, counter and dash punch

The remake plan says each kit is done whole, with its uppercut, slam, counter and dash punch. Checking the code, those
four moves have no kit effects today: the uppercut's hit (`SkillFx.uppercutHit` and the launch ribbon), the slam's
ground blast and the landing blasts are the same for every kit, and the Bruiser and Frost passes left them alone. The
counter and the dash punch already use the Beast's M1 claw cut, but the default one, straight across at 0 degrees,
whatever the clip does. BstCtr (a two-hand thrust at frame 4) and BstDash (a right-hand swing at frame 3) are old
hand-keyed clips.

My suggestion, the smallest change that makes them the Beast's: give the counter and the dash punch their own cut
direction read from their clips' hand paths (the same layer list, only the angle changes, the way BstHit1 to 4 do),
and give the uppercut a rising claw cut over the shared column, three marks travelling upward. Leave the slam's
shared ground blast as it is. This is a question for you below, because making these four kit-specific means doing it
for all eight kits.

## Order of work, Studio marked

1. No Studio: study the references at 10+ frames a second: Marani's ground rake, the TSB downslam, and the
   hand paths of BstR, BstHit1/2, BstT landing, BstCtr, BstDash and BstUp from the clip data. Write the study down.
2. No Studio: search VFX Studio's textures for a floor gouge (whole plugin), pick the dust from the pack, write the
   code for Frenzy, Pounce and the four cut directions, and pass the four checks.
3. Studio (one visit): film the current Frenzy and Pounce first (the "before"), then the new ones from behind and the
   side, plus the counter, dash punch and uppercut. Close the window.
4. No Studio: frame sheets, side-by-side with each reference, the piece-reviewer on each piece one at a time; throw
   away and rebuild any that fails. Then commit and push `combat-study` and report.

## Questions for the owner

1. Frenzy's marks: reuse the M1 claw marks bigger and leave them hanging behind the lunge as a row (my suggestion),
   or should Frenzy have a different look from the M1s?
2. The last rake: add the long ground rake from Marani's combo, three glowing gouges in the floor (my suggestion), or
   keep the throw to a bigger claw cut only?
3. Pounce's landing: TSB's downslam slabs with claw gouges and low dust (my suggestion), HBG's crater chunks, or
   something else you have in mind?
4. The uppercut, slam, counter and dash punch: Beast-only versions as described (cut directions and a rising
   uppercut cut, which then sets the pattern for all kits), or leave those four shared for now?

## Research and invention

Research: the claw marks (the owner's three stills, MilkCup, already built into the M1 set), Marani's ground rake,
TSB's downslam, the Bruiser's approved smoke. Invention: leaving Frenzy's cuts hanging in the world as a row, the
gouge shared between the two skills, and taking the four basic moves' cut directions from their clips.
