# Greataxe (Berserker): string, stance and R chop, blueprint v1

Written and decided 2026-12-01 under the owner's delegation ("lets just give the decision making and directing role to
you today"). It replaces the v1 Greataxe clips rejected on 2026-11-30 with the Samurai's. Built straight after this
note; the build report says what was checked.

## Direction it rests on

- **The owner's design prompt** (`design/combat-physics-four-kits-prompt.txt`, GREATAXE / BERSERKER): "Show weight
  with counter-rotation of the shoulders and deliberate foot placement. Open the chain with a compact haft check, short
  diagonal cut, and returning cut. The fourth is a wider driving swing. Charged M1 winds across the body. Uppercut is a
  rising axe-head scoop." R: "Lift the axe into a readable overhead hold, then bring it down in a committed stroke ...
  On a miss, show the effort of freeing the axe."
- **R6 game examples of heavy weapons** (game repo `study/refs/r6_fight_anim/gallery/`): a two-handed R6 greatsword
  M1 chain (`bV3NEMOHI6Y`, sheets 110 and 113): the weapon raised behind the shoulder and HELD a few frames (the tell),
  a one-to-two-frame sweep round the body at waist to chest height, and a long low held end in a wide stance; a battle
  axe idle (`zOtSqSEkyxw`, sheet 111): the axe rested on the shoulder, head behind it.
- **Our rules:** the size ladder (plain hits rung 1, the fourth rung 2, specials rung 4), one look from the game
  camera, the side and the front, no limbs through each other, the game's clock.

## Decisions

- **Two hands on the haft for every attack.** A greataxe is the kit whose point is weight; the references swing heavy
  weapons with both hands. The haft is long, so the hands sit about a stud apart along it and never overlap.
- **The axe becomes an animated piece** (a Motor6D in the hand, like the katana) so the clips can turn it freely. Old
  clips that do not key it hold it exactly as before.
- **The stance rests the axe on the right shoulder**, the head behind and above it where the game camera sees it, the
  right hand at the chest, the left hand loose. It breathes, slow and heavy.
- **Plain hits stay plain but heavy:** a short visible lift, the hit at 0.15 s (the Berserker's 1.5 x 0.1 s), a
  sweep in two frames, a heavier carry than the katana, the feet planted with one deliberate small step on hit 2.
- **The string:**
  1. **Haft check.** Both hands push the haft forward across the chest, a short shove, the head of the axe up on the
     right. It is the shortest move, a jab.
  2. **Short diagonal cut "/".** From the shoulder rest's height on the right down across to low left, the shoulders
     counter-rotating against the hips.
  3. **Returning cut "\".** From low left back up across and out to the right, lifting slightly.
  4. **The driving swing (rung 2, finisher and charged).** The axe wound far across to the left behind the body, a
     step in, then a wide level sweep at waist height round to the right, carried far and held low. Hit at 0.27 s.
     The charged M1 holds this clip's wind-up (frame 11, 10/60 s, the game's hold for AxeCut4) and the uppercut
     borrows it too, as before.
- **R, the chop (rung 4):** the axe lifted into a readable overhead hold above the head (two hands, the head of the
  axe up and back), held, then brought straight down in front into the ground, the body folding over it; on the way
  back, a visible heave to free the axe. Hit at the special's 0.43 s startup. The slam keeps borrowing this clip.

## Acceptance

From the game camera each hit reads as its own shape (a shove, a "/", a "\", a wide sweep, an overhead chop); the
axe head ends clear of the body's outline; the hits land on the game's frames; no arm floats off its shoulder or
pokes through; the stance shows the axe on the shoulder.

## The block, remade 2026-12-02 (AxeBlock in axe_v2.py)

**What was wrong.** Found in the upload check: the v1 block (axe_moves.py) keyed no axe joint, because the axe was a
weld when it was made. Once the axe became an animated Motor6D, the looping stance underneath kept driving it, so in
a live block the arms took the block pose while the axe stayed at the shoulder-rest angle: the head stuck up behind
the right shoulder and nothing braced across the body (measured in Studio: the axe pointed up and BACK in torso space).

**What it is now.** The owner's brief, "F braces the shaft diagonally across the torso", built on the approved
Samurai block's rules: the weapon a bar in front of the chest, the two hands apart so each arm stays on its own side,
sunk a little (hips down 0.32), the chin tucked (head nod 7), calm legs (the stance feet), and a slow 48-frame breath.
It is hit 1's haft check held close to the body: both hands on the haft 1.2 studs apart, the butt low at the left
hip, the head up past the right shoulder at about 6.1 studs high and 3.4 to the right (clear of the fighter's head,
off the line to the opponent from the game camera), the edge toward the enemy.

**Checked.** In Blender from the game camera, side and front: the diagonal reads across the torso from the front,
the arms never cross, the haft passes beside the head, the reach is natural (right 1.52, left 1.34). In a Studio play
test with the Greataxe held on F: the axe's direction in torso space is (0.64, 0.75, -0.17), matching the Blender
pose (0.65, 0.72, 0.12 forward), in front of the chest. Not done: a block-impact "rock" (the brief's second line);
the game has no block-hit clip for any kit yet.

## Contact pass, 2026-12-02

The owner: "make sure all the wep animations actually hit in front of them into the torso of the target, notice that
some of them barely move like the axe". kit_clip.py now prints CONTACT (is the weapon inside the target's torso, held
4.2 studs ahead by the chain, on the strike frame) and SWEEP (how far the tip travels and the weapon turns in the 0.2 s
around it) for every clip. Hit 1 (the haft check) moved the tip 3.2 studs and never reached the target: it is now a
chop off the shoulder, 127 degrees, through the chest, its follow-through carried out to the right where the game
camera sees it. The chop and the slam now go through the chest on the strike frame and reach the floor after; the
slams hold the raise and come down in one frame; hit 3 and the uppercut were brought into the torso. Samurai: the
finisher, uppercut, slam, counter and T were fixed the same way. Every attacking clip of both kits now passes.
