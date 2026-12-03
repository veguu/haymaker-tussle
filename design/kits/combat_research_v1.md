# Combat research v1: how GPO, Heroes Battlegrounds, TSB and JJS fight, and where our kits fall short

Written 2026-12-03 after the owner's verdict on the remade elemental kits: "aside from the boxer like all of the
animations are pretty terrible, and the vfx seems to be off place or just not very good at all especially the bruiser
ones ... the ice spikes which is just a straight line of spikes ... the combat doesnt really flow very well, seems like
blox fruits ... i want it to have a similar combat to like grand piece online where everything flows extremely
smoothly", and "ALWAYS find a roblox reference of what you have in mind before you make it". This file is the
research; `elemental_redo_blueprint_v2.md` is the plan built from it.

Everything below was measured or seen on the sheets in `study/refs/combat_games/sheets/` (videos in
`study/refs/combat_games/video/`, not committed), cut by me from these YouTube videos:

| Game | Video | Sheets |
|---|---|---|
| GPO | BLUEZ "MAX DAMAGE IRON FIST" `1OAupliweGM` | `1OAupliweGM_overview_*`, `gpo_ironfist_m1_12fps`, `gpo_ironfist_ability_5fps` |
| GPO | BLUEZ "MAX DAMAGE KAMISHIKI GODHUMAN" `gbhmHcX6EoQ` | `gbhmHcX6EoQ_overview_*`, `gpo_kamishiki_barrage_12fps`, `gpo_kamishiki_flash_12fps` |
| GPO | CallxMeVapor "EVERY Fighting Style Ranked" `rj5jLab1oXM` (transcript) | none |
| Heroes Battlegrounds | vxder "Easy 100% Explosion Hero Combo" `ZwobFglymJM` | `ZwobFglymJM_overview_1`, `hbg_explosion_open_12fps`, `hbg_explosion_slam_6fps` |
| TSB | DIVIDED "5 LEVELS OF GAROU COMBOS" `55k1FFlAheI` | `55k1FFlAheI_overview_*`, `tsb_garou_m1_string_12fps`, `tsb_garou_uppercut_slam_6fps`, `tsb_garou_downslam_crater_12fps` |
| TSB | HyperKing "Every Garou Tech Explained" `Y0VyS7zmvcM` (transcript) | none |
| JJS | GameSteed "Full Gojo Guide" `ahNrtdXLens` | `ahNrtdXLens_overview_*`, `jjs_gojo_m1_12fps` (in fact the Red ability) |
| Ice VFX | PSYCHIS "ICE ERUPTION" `nOloysSOoGY` | `nOloysSOoGY_overview_2fps`, `ice_eruption_12fps` |
| Ice VFX | "Ice Moveset Showcase" `HOeAQEvFDNA`, "VFX SHOWCASE: Ice Moveset" `UtQ4nejZp04` | overviews |
| Ground slam VFX | "Roblox Anime VFX Showcase - Hit Spark, Slash, Power-Up Aura, Ground Slam" `jLa_4IxpUxc` | `jLa_4IxpUxc_overview_2fps` |

Older studies this builds on (vault and repo): the R6 fight animation gallery `study/refs/r6_fight_anim/gallery/`
(sheets 70 to 89: TSB KJ from behind, Arczi's combat system, hit reactions), vault `08 Animation/03 Authoring/Roblox
Animation Guide 1 to 9`, `56 Field Notes/Robotic Animation - Act the Character, Do Not Tune the Path`, `63 VFX
Creation/How Roblox VFX Is Built - From 18 Tutorials`, and `Skill - Designing Game Art From References`.

## 1. What "flows extremely smoothly" is made of (GPO first, then the battlegrounds games)

**The attacker never stops travelling forward through a string.** In the Iron Fist M1 sheet (12 frames a second,
from behind), the fighter is a dozen studs from the dummy at the first press; the first M1 is thrown while they are
still closing, and every later M1 moves them another body-width in, so by the fourth they are pressed against the
dummy, almost overlapping it. Their feet are in a running stride the whole time; there is no frame where they stand
square in a guard between hits. TSB's Garou string does the same: the dash (blue after-image streaks off the
shoulders and legs) is still carrying the body in when the first hit lands, and the camera shows the two fighters
nearly occupying the same space for the whole string. JJS's footage shows the same closeness.

**The victim is pinned, not pushed away.** In GPO the dummy stays on its spot under the whole string, and a
"STUNNED (0.22)" label over its head climbs hit by hit to "STUNNED (1.10)": each hit extends the stun instead of
starting a new short one, so nothing in the string ever lets go. Knockback only happens on the last hit or an
ability. In TSB the victim is carried along by the attacker's motion instead (they travel together).

**Each hit's pose arrives in one or two frames and the body is already moving into the next.** At 12 frames a
second, consecutive GPO and TSB frames almost never show the same pose: punches alternate arms, the torso swings
30 to 60 degrees each way, kicks put a leg up at hip height, and the whole body leans 20 to 40 degrees into the
target. What reads as "smooth" is not slow easing; it is CONTINUITY: the end of one hit is the wind-up of the next,
so the eye never sees the body stop and restart. (Vault Guide 8 measured the reverse problem on our Samurai string:
the reference spends 23% of its time near still in held POSES, ours 4%, but none of ours is spent returning to idle
in the references either.)

**Every hit lands with an impact burst ON the victim that is bigger than the move.** GPO Kamishiki: each barrage
hit spawns 6 to 10 long thin bright rays (pink and white) radiating from the contact point out past the victim's
body (3 to 6 studs long, a fraction of a stud wide), a white flash core the size of the torso, black ink spikes and
small sparks; every hit's rays point a new way. Iron Fist's M1s are plainer: a small yellow spark star per hit.
Damage numbers fly off. The hit spark carries the impact; the animation carries the motion.

**The big moments are screen-wide.** Heroes Battlegrounds' explosion combo turns the whole screen orange for the
two or three biggest hits; JJS's Red fills the screen with a red bloom; GPO's ability opens with a white sun flash
filling half the view. These last 0.1 to 0.5 s and are what makes a move feel strong.

## 2. How the references build big impacts (VFX)

**Ground impacts are made of SOLID chunks, not particles.** HBG's slam leaves a ring of tilted grey floor-coloured
blocks (0.5 to 3 studs, each tilted a different way, bigger toward the rim) around a scorched crater; glowing orange
crack lines run outward through the floor between them; the blocks stay for 2 to 3 seconds, then the scorch fades
and the blocks sink. TSB's downslam throws slabs of the floor itself up around the victim; JJS breaks a WALL into a
crater of cubes that lingers grey after the red light is gone. A white expanding shockwave ring on the floor opens
the moment (first frame), and dark smoke rolls out low.

**Ice is a FAN of big crystals with a flash, not a row of spikes.** PSYCHIS's Ice Eruption, frame by frame: a
small glowing seed (3 frames), then a white starburst flash bigger than a character (frames 4 to 6), and out of the
flash a cluster of 12 to 20 jagged translucent crystals of very different sizes (the tallest about two characters
high), all leaning OUTWARD from one origin like a crown split open on the floor, with a blue glow ring on the floor,
blue light pooling under them, and snowflake specks rising. It holds about a second, then the crystals turn to flat
white silhouettes one after another and shrink away, leaving a blue mist. Our Glacier is a straight line of
identical spikes rising in turn, which is exactly what the owner named as bad.

**Explosive ground slam (the Quake's basis).** The ground-slam showcase (`jLa_4IxpUxc`): an orange-white flash,
long horizontal light rays shooting out along the floor, big puffy cream-coloured cartoon smoke clouds rolling out
low (shaded, solid-looking puffs, not see-through haze), glowing orange cracks spreading across the floor in a
spider pattern, rock chunks thrown up. The same ingredients as HBG's crater.

**Wind, fire and dragon references** are in the sheets listed in the blueprint (downloaded second); the blueprint
names what each is based on.

## 3. Where our kits fall short, measured on our own clips

Onion skins of all 43 kit clips (`animations/hand/onion.py`, sheets in `animations/hand/out/onion/`, one per clip:
game camera, true side, and a filmstrip every 3 frames; `kit_<Kit>_strips.png` stacks a kit's clips).

- **The motion is tiny.** On every kit's M1s the arm moves a short way, the torso turns a little and the legs barely
  change; from the game camera (behind) the ghosts almost cover each other. The references' bodies swing 30 to 60
  degrees and lean into the target; ours stand upright in the guard.
- **The strike is over in two or three frames and the rest is drift.** Strikes sit at 0.07 to 0.2 s in clips of 0.4
  to 0.87 s, and everything after is a slow ease back to the guard. The game's chain gives each light hit about
  0.31 s (Startup 0.1 + Active 0.07 + Recovery 0.14), so every clip is cut off mid-drift by the next press: what
  players see is a little poke, a half return, a cut, another poke. That is the stop-start "Blox Fruits" feel.
- **The kits share one template.** Inferno, Frost, Bruiser and the others' M1 filmstrips are the same shapes with
  small changes; nothing about a Bruiser's M1 reads as heavier than a Trickster's.
- **The victim is released between hits.** ChainHitstun is 0.2 s, shorter than the 0.31 s gap between chain hits,
  so the victim is free for about a tenth of a second between every hit; GPO's stun keeps growing through the
  string instead.
- **The specials' VFX are made of the wrong things.** Glacier is a line of identical spikes (the reference is a fan
  of varied crystals out of a flash); the Bruiser's Quake and Tackle are puffs of dust and a ring (the references
  are solid floor chunks, glowing cracks, puffy shaded smoke and a white ring on the first frame); none of our
  specials changes the screen.

## 4. What the redo must do (summary; detail in the blueprint)

1. Re-key every kit M1 as part of a CONTINUOUS string: each hit's end pose is the next hit's wind-up, each hit
   carries the body forward, and each kit's string has its own body (the Bruiser's shoulders and hips, the
   Trickster's spins and kicks, the Beast's low claws).
2. Clips as long as the game gives them: a light hit's clip ends inside the 0.31 s chain gap, its last frames a
   moving pose, not a return to guard.
3. Combat flow like GPO: the chain steps the attacker in on every hit, hitstun outlasts the chain gap and stacks,
   knockback only on the finisher.
4. VFX built from the references' ingredients: crystal fans for ice, solid chunk craters with glowing cracks for
   the Bruiser, long ray bursts on M1 hits, a screen tint on the biggest moments.
