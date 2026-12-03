# Elemental kits redo, blueprint v2 (2026-12-03)

The owner rejected the v1 remake: the animations "are pretty terrible ... either too stiff or just do not look like
they are doing what they are supposed to", the VFX "off place or just not very good at all especially the bruiser
ones", the ice spikes "just a straight line of spikes", and the combat "doesnt really flow very well, seems like blox
fruits ... i want it to have a similar combat to like grand piece online where everything flows extremely smoothly".
They asked for a full redo with no rounds of their opinion or tests ("dont ask for my opinions or tests, just
compare your work to the combat of other roblox games"), so this blueprint is self-approved under the director
role. Where that conflicts with the standing "plan, then wait for my review" rule, the latest instruction wins.

The research it rests on is `design/kits/combat_research_v1.md` (sheets in `study/refs/combat_games/sheets/`). Every
design below names the reference it comes from; where I had to add something of my own, it says so.

## 1. Combat flow: make the string carry like GPO's

**What is wrong now.** A light chain hit takes 0.31 s (Startup 0.1, Active 0.07, Recovery 0.14), but its hitstun
is only 0.2 s, so the victim is free for about a tenth of a second between hits; each hit also shoves the victim a
few studs (the "dribble") and the attacker steps after them at 18 studs/s, so the pair stop and start. The kit clips
add to it: each is 0.4 to 0.6 s long with a strike in its first fifth and a slow ease back to guard after, so the
next press cuts the clip mid-drift every time.

**What changes.** These are starting values; they are checked in the play test at the end (section 6).

- **Hitstun outlasts the gap and keeps the victim held.** `Punch.ChainHitstun` 0.2 to 0.45 s: longer than the
  0.31 s chain gap plus the 0.12 s input queue, so a string that keeps pressing never lets go, as the GPO dummy's
  climbing "STUNNED" timer shows. A new stun replaces the old one, so hits keep it topped up; it does not grow
  without limit, and the finisher's launch ends the string as before.
- **The attacker closes the gap on every hit.** `Punch.StepSpeed` 18 to 30 studs/s and the step happens on every
  chain hit with someone ahead (it already does); this is GPO's walk-in. The dribble push stays (the owner's bumper
  car rules), so the two travel together like TSB's string instead of standing still.
- **Clips end inside the gap, moving.** Every light-hit clip is cut to about 0.3 s (18 to 20 frames at 60 fps) and
  ends on a pose that is the NEXT hit's start, not the guard (section 2). The finisher (hit 4) keeps a real
  recovery, as GPO's and TSB's last hits do.

## 2. Animation method for every kit clip

**Basis.** R6 game animation of the same kind of move, at the game camera (vault rule since 2026-11-30): GPO's Iron
Fist and Kamishiki strings, TSB's Garou string, the TSB/Arczi/battlegrounds sheets 70 to 89 in
`study/refs/r6_fight_anim/gallery/`, and vault Guides 1 to 9. Real-world martial arts only to understand.

**The rules every clip follows** (each from the research or the vault, not invented):

1. **Big, whole-body poses.** The torso turns 35 to 60 degrees into each hit and leans 15 to 30 degrees toward the
   target; the legs re-pose into a stride (front leg forward, back leg trailing) instead of standing in the guard's
   stance. From behind, the silhouette must change clearly between consecutive hits (GPO and TSB sheets: no two
   frames at 12 fps the same).
2. **Hold, then snap.** Each key pose is held 3 to 6 frames, then the next arrives in 1 or 2 frames (vault Guide 9,
   measured on R6 packs). The strike is the snap; the strike frame is the extreme of the reach.
3. **Continuity.** A string's hit N ends on hit N+1's wind-up, so the eye never sees the body return to guard
   mid-string. Hits alternate sides so the end of one is naturally the coil of the next.
4. **Rung.** M1s stay the weakest moves on the size ladder (memory: basic M1s stay basic): no jumps, no spins
   longer than one turn, 0.3 s. The finisher is one notch bigger. Specials are the big moves.
5. **Each kit its own body.** One sentence of acting per kit (vault: act the character, do not tune the path),
   written before keying, and checked on the onion skin: does the Bruiser read heavier than the Trickster?
6. **Checked as motion, not files.** Every clip is rendered with `animations/hand/onion.py` (ghosts from the game
   camera and the side, and a filmstrip) and compared with the matching reference sheet before moving on.

**Tools.** Keys are authored as data (the module tables `Config/AnimClipsKit<Kit>`), baked by the game's own
`Shared/KitClipBake`, and judged on the onion skins; Eclipse's projects are refreshed from them so the owner can
open and edit any clip there.

## 3. The kits, one by one

Each kit: who the fighter is, then the string, then R and T. The game's reference for each named in brackets.

### Bruiser (the owner singled its VFX out)

A big, slow-footed brawler who hits with the shoulders and hips; every punch drags the body forward a step.
- **String.** Hit 1: a short right hook from the shoulder, torso turning 45 degrees, the left foot stepping in.
  Hit 2: a left body hook dipping 10 degrees, knees bending. Hit 3: a right overhand coming down at the head,
  torso leaning 25 degrees forward. Hit 4 (finisher): a two-handed hammer fist from above the head down onto the
  target, knees dropping, a short ground crack. [GPO Iron Fist's string; TSB Garou's step-in; gallery sheet 73,
  knockout and body shot]
- **Quake (R).** A stomp-and-punch into the floor: the body rises onto its toes, both fists come down to the
  ground, the floor ERUPTS. VFX from HBG's crater and the ground-slam showcase (`jLa_4IxpUxc`): a white ring
  across the floor on the first frame, an orange-white flash, a ring of tilted floor-coloured CHUNKS (solid
  parts, 0.6 to 2.5 studs, bigger toward the rim, each tilted its own way) thrown up and settling, glowing orange
  crack lines spreading outward on the floor, puffy cream dust clouds rolling out low, rock bits flying. The
  chunks stay two seconds, then sink into the floor (they do not shrink: memory "debris splits, not shrinks").
- **Tackle (T).** A shoulder charge: low, shoulder forward, the far arm tucked. VFX: a wind cone off the shoulder
  while it runs, dust kicked up behind each footfall, and on contact a short white shock ring at the shoulder, a
  burst of long thin impact rays and a camera kick. [TSB dash after-images; HBG's ray bursts]

### Frost

A precise, cold technician: short, clean strikes with the palms; the feet slide.
- **String.** Hit 1: a straight left palm. Hit 2: a right palm to the chest with the body turning square. Hit 3: a
  rising left knee. Hit 4: a two-handed palm push that slides the fighter forward, frost bursting from the palms.
- **Glacier (R).** Rebuilt after PSYCHIS's Ice Eruption: a seed of light at the hand, a white starburst flash
  bigger than a character, then a FAN of 12 to 20 crystals of very different sizes (the tallest two characters
  high), all leaning outward from a point a few studs ahead, with a blue ring and glow on the floor and snowflake
  specks rising. Held a second, then each crystal turns flat white and sinks away, leaving a blue mist. Not a line.
- **Frostbite (T).** The dash keeps its mechanic; the arrival bursts into a small crystal cluster (the same pieces
  as Glacier, smaller) instead of a flat puff.

### Inferno

A hot-headed boxer: wide hooks, fists trailing flame.
- **String.** Hit 1: left hook, wide. Hit 2: right hook back the other way, the body whipping round. Hit 3: a
  left uppercut from a crouch. Hit 4: a right straight with the body thrown behind it, a fire burst out of the fist.
  [GPO Iron Fist; the fire-fist showcase `UWFAzh9Wk90`]
- **Fireball (R)** and **Blastoff (T)** keep their mechanics; the burst becomes the fire references' billowing
  cream-to-orange puffs with a dark smoke puff after (`wauPbM7qSWE`, `MGHU2mlclyA`), plus a ring of fire on the
  floor at Blastoff's launch.

### Tempest

A light, fast kicker: the body spins, legs do most of the work.
- **String.** Hit 1: a quick front snap kick. Hit 2: a spinning back-fist (one turn). Hit 3: a low sweep kick.
  Hit 4: a roundhouse with a gust ring. [TSB Garou's string, which is mostly kicks; sheet 85 battlegrounds moves]
- **Twister (R).** The funnel becomes layered spinning cones (mesh rings at different radii and speeds, like
  the Tatsumaki tornado `TvsSmfhKuQI`), dust swirling at the base, specks pulled upward.
- **Gale Step (T)** keeps its blink; arrival gets a white ring and a wind burst (JJS's dash ring, `xXUZn_olv5U`).

### Trickster

A showy, playful fighter: flicks, spins and a flip.
- **String.** Hit 1: a flicked back-hand. Hit 2: a spinning heel kick. Hit 3: a palm to the face with a
  sidestep. Hit 4: a cartwheel kick. [JJS's Gojo string and Yuji's; sheet 85]
- **Feint (R)** and **Flip (T)** keep their mechanics; the pops become star bursts with confetti and a white ring.

### Beast

Feral: low, clawing, forward-leaning, never upright.
- **String.** Hit 1: a right diagonal claw rake, torso low at 30 degrees. Hit 2: a left rake back the other way.
  Hit 3: a two-handed upward claw. Hit 4: a lunging double claw with both arms raking down.
- **Frenzy (R)**: the rakes get claw-mark slashes (three parallel streaks) instead of plain smears.
  **Pounce (T)** keeps its leap.

### Dragon

Heavy and regal: open-hand palm strikes, arms wide like wings.
- **String.** Hit 1: a right palm strike. Hit 2: a left claw swipe. Hit 3: a rising right claw. Hit 4: a
  two-palm blast, fire blooming off the hands.
- **Breath (R)**: a cone of billowing flame puffs with a dark smoke edge; **Wingbeat (T)**: a downward wind ring
  and dust. [the dragon breath and fire references]

## 4. VFX rules for the whole redo

From the research and the vault's craft rules: every hit has a hard line (rays), a soft volume (smoke or mist) and
a ground mark where it touches the floor; impacts peak on their first frame; M1 hits get a ray burst on the victim
(GPO Kamishiki), sized from the victim's torso; ground hits use SOLID chunks and glowing cracks; the biggest moments
get a short screen tint (HBG, JJS). Textures come from VFX Studio's library (Ground, Flare, Star, Form categories)
and the vault library; models (crystals, chunks) are made in Blender.

## 5. Order of work

1. Combat flow numbers (section 1), tested.
2. Bruiser (strings, R, T, VFX), then Frost, Inferno, Tempest, Trickster, Beast, Dragon, one kit at a time, each
   kit's clips judged on onion skins against the references before the next kit starts.
3. Re-uploading the changed clips waits for the owner's word (uploads leave the PC). Until then Studio plays the
   new clips from their keys, and live servers keep the uploaded v1 clips.

## 6. Acceptance checks

- A four-hit string from a standstill against a dummy: all four land, the dummy never leaves "stunned" before the
  finisher, the attacker ends next to it (GPO sheet).
- Every light-hit clip at most 0.33 s long, with its last pose not the guard; onion skins show the torso turning at
  least 35 degrees and the legs re-posed.
- Each kit's filmstrip stacked beside the others: no two kits' strings the same shapes.
- Glacier's crystals form a fan of varied sizes from one origin; Quake leaves solid chunks and glowing cracks.
- Things I cannot check here: how it feels in the owner's hands, and network feel at real ping.
