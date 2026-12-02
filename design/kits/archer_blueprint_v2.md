# Archer (Sniper class): every clip remade, blueprint v2 (2026-12-02)

Written under the owner's standing delegation ("just keep going til we all done"), so it is self-approved and
built straight through. It replaces the v1 clips (animations/hand/bow_shots.py, bow_moves.py, bow_guard.py,
bow_stance.py), which were rejected with the rest of the weapon-kit set on 2026-11-30 ("all kinda buns") and only
had an acting pass on 2026-12-01 (archer_string_blueprint_v1.md). Three things the owner said since then shape it:

- **2026-12-01/02, every weapon:** "make sure all the wep animations actually hit in front of them into the torso
  of the target, notice that some of them barely move". For a bow the "hit" is the arrow: it has to leave at the
  target's chest height, on the line straight ahead, on the strike frame, and the shot has to visibly move.
- **2026-12-02:** "archer is still holding the bow wrong" and "make sure to always check". Measured the same day:
  the weld itself matches Blender and an R6 bow hold (the bow upright through the fist line at full draw, the
  string toward the archer, the curved back toward the target); what turned the bow backwards was the RUN.
  Sprint (Movement priority), Brake, BrakeSettle and Land (Action) pose both arms over the kit stance (Idle), so
  every back-swing of the left arm swung the bow to face behind the archer. Fixed in AnimController the same day
  (armless twins SprintBody, BrakeBody, BrakeSettleBody, LandBody under a kit stance; measured in a play test: the
  bow's facing stayed forward through a run). This blueprint does the rest: the guard holds the bow nearly upright
  (v1 leant it 33 degrees forward), and every clip is checked for which way the bow faces on every frame.
- **The Sniper rules (2026-11-30):** arrows are not aimed (level, the way the body faces), short range (about 9
  studs), no slam for the class, the held air shot floats and is the one aimed arrow, T floats.

## What every clip rests on

**The owner's words first**: the ARCHER brief of 2026-11-30 ("the hands separate, the string connects them, the
arrow completes the gesture"; "Left hand owns the bow grip, right hand owns nock and string"; "Let the bow lie
slightly diagonal in locomotion with the upper tip outside the head silhouette"; the four shots, the slam, the
rise, the block and the check, quoted at each clip below; "Wrap quick re-nocks into the preceding recovery so
fingers never appear to fire an empty string").

**Then the R6 game example of the same kind**: gallery sheet 115, `q6D0GlHKyNM` "Bow and Arrow | Moon Animator",
read at full size on 2026-12-02 (four frames: rest, drawing, full draw, release). What it shows and what I take:
at rest the bow arm reaches forward and a little down with the bow upright, the fist at the bow's middle; while
drawing, the bow comes up to a level arm at shoulder height and the arrow lies on that line; at full draw the
body is side-on, the bow arm and the drawing arm make one level line, and the string comes to the face; on the
release the drawing hand flies back past the ear and the bow arm stays out a beat, the bow canting as it drops.
It is a general picture of an R6 bow shot, not a pose to copy: the timing, stance and acting below are ours.

**Then the vault**: the R6 verdict of 2026-11-30 (pose every part in the world for the silhouette, slide an arm
off its shoulder where the look needs it, never give a rig limit as the reason a move is plain), the size ladder
(plain hit rung 1, finisher and charged rung 2, specials rung 4: an M1 is never dramatic), the jab standard (a live
hold of 8 to 12 frames, no dead tail), and the Animation Review Checklist (anticipation of 2 to 6 frames at 30 fps
for a light attack, the off hand has a job, no dead holds over 0.3 s, the weapon outside the body's silhouette at
key poses, the strike arriving at speed and settling after).

## The game facts each clip must fit (checked in the code on 2026-12-02)

- **The bow is welded, not animated** (Config/KitWeapons Bow; Client/WeaponController). It is two models, at rest
  and at full draw, held in the LEFT hand beside the fist (Beside 0.58 toward the body): its stave runs along the
  arm's front face, its arrow line along the arm past the fist, its string toward the shoulder. So the bow goes
  wherever the left arm points and turns with the arm's own roll; a clip aims the bow by aiming the left arm. The
  drawing hand is not tied to the string by anything: the clip has to put it there.
- **The string and the arrow** (Core/BowDraw): from a clip's `Nock` time to its `Drawn` time the held arrow's nock
  slides from 0.636 to 2.057 studs behind the grip along the arm line, on a smoothstep of the time; the drawn model
  shows from half way. The frame after `Drawn` the held arrow goes and a flight arrow leaves from exactly where it
  was, LEVEL, the way the body faces (only the air shot is aimed). `Renock` to `Away` shows the next arrow on the
  string at rest. These times live in KitWeapons Bow.Clips and must be rewritten from the new frames.
- **Timing** (AnimController.PlaySwing plays a clip at min(strike / windup, 1): slowed to fit, never sped up, so
  every release sits at or before its windup; the Sniper's Windup is 1.1):
  - BowShot, BowShot2, BowShot3, the chain's hits 1 to 3: 0.1 x 1.1 = 0.11 s, so the release is frame 7 at latest.
  - BowShotFull, the chain's fourth, also the charged M1 (held at 0.19 s), R's Power Arrow (0.33 s, so it plays
    slower and more deliberate) and the air shot: 0.18 x 1.1 = 0.198 s. Drawn frame 12 (0.183 s), release frame 13
    (0.2 s), so the 0.19 s hold sits between them with the arrow still on the string.
  - BowRain, T: each of its 4 beats plays the clip with a 0.04 s windup, 0.12 s apart (7.2 frames), so the release
    is frame 3 and the clip must be back at full draw by frame 8, where the next beat starts it again.
    (v1 released at frame 10: beats 1 to 3 were cut off before their release.)
  - BowRise, the uppercut: 0.18 x 1.1 = 0.198 s; release frame 10, slowed a little to fit.
  - BowCheck, the counter: 0.06 s; strike frame 4.
  - BowSlam: the slam's 0.3 s; only a fighter in another class wearing the bow can slam (the Sniper never does).
- **Where the target is**: the chain holds it 4.2 studs ahead, root to root; its torso is 2 wide and spans 2 to 4
  studs up. An ordinary arrow flies level from its release point, so the release point's height decides what it
  hits: between 2.2 and 3.9 studs up and within 0.9 to either side of the body's line.

## The tool (built for this): kit_clip.py's bow mode

The Samurai and Greataxe were remade with kit_clip.py, which poses for the silhouette in the world. Its bow mode
does the same for a welded bow: the bow hand is posed in the world (`l_hand`, from `l_from`), the bow's cant is the
left arm's roll (`bow_roll`), and the drawing hand is SOLVED to the string: it goes to the nock point the game will
put the arrow at, on the same smoothstep curve, between the clip's nock and drawn frames (`r_on` blends it from a
free point `r_hand` onto the string and off again). So the hand is on the string by construction, not by measuring
angles as v1 did, and the reach check says when an arm has to slide off its shoulder to get there. The real bow
models (rest, drawn) and the arrow are shown in the review renders exactly where the game will put them. Each build
prints, per frame, where the bow faces and how far its stave leans, and at the release: the arrow's height, its
side offset and its angle from straight ahead (ARROW), and how fast the freed hand snaps away (SNAP).

## The clips

### BowGuard, the stance (a loop, Idle; it becomes BowGuardStance on Guard's joints)

**Now**: the bow arm reaches down and out to the left so the bow leans 33 degrees forward, the drawing hand hangs
at the belt. Read from behind it is a person carrying a bow in front of them like a tray. It is also what every run
showed before the armless twins, so it is what the owner sees most.

**Intended**: half side-on, turned about 25 degrees (left shoulder forward), weight on the back foot, the left
foot a little ahead. The bow arm reaches forward and a little down and out, the fist at about belt-to-chest height
(about 2.7 up, 1.1 forward, 0.8 to the left), and the arm is rolled so the bow stands nearly upright with its upper
tip leaning OUT to the left, outside the head's silhouette from behind (the brief's "slightly diagonal ... upper tip
outside the head silhouette"): about 15 to 20 degrees from vertical, not forward. The string faces the body. The
drawing hand rests low in front of the right hip, fingers ready, the elbow loose. Head level, eyes ahead. A slow
96-frame breath: the chest rises (lean +1.2 degrees), the hips sink 0.05, the bow drifts a few hundredths and the
drawing hand eases a little. Nothing locks.

**Check**: from behind, the bow is a clear upright arc beside the body on the left, its tip past the head's
outline; the stave never more than 25 degrees from vertical, its facing never behind the body.

### BowBlock, F held (a loop, Action; its Run twin has no legs)

**Owner**: "F turns the bow crosswise and tucks the drawing elbow". **Intended**: the bow is a bar across the front
of the chest, as the approved Samurai block is: the left arm reaches straight forward at chest height and rolls a
quarter turn so the stave lies flat across in front of the chest (upper limb to the right), the string toward the
body. The drawing arm tucks: the elbow in at the ribs, the forearm up across the stomach, the fist under the chin
behind the bow. Body squared up more than the stance (turned about 10 degrees), sunk 0.3, chin tucked (nod 7). A
slow 48-frame breath. Each arm stays on its own side; the bow is outside the body's silhouette from behind.

### BowShot, chain hit 1 (rung 1; release frame 7)

**Owner**: "Snap shot: nock low, push the bow hand out as the other hand draws back". **Intended**, from the
stance: frame 3, the drawing hand meets the string low in front of the stomach while the bow comes up (NOCK: the
arrow shows); frames 3 to 6, the bow arm punches out level to shoulder height as the drawing hand pulls back to
the chin (a three-frame draw: a snap shot), the body turning further side-on (about 45 degrees) with the pull;
frame 6, full draw, both arms one line; frame 7, the release: the drawing hand flicks back and up past the right
ear, the shoulders recoil 3 degrees, the bow arm kicks up 5. Then the re-nock folded into the recovery: by frame 15
the drawing hand is back at the string with the next arrow (RENOCK), the bow lowered a touch but still out; a live
hold breathes until frame 38 (AWAY), and the archer settles home to the stance by frame 52. Small, quick, no lean
forward drama: the weakest attack. **Contact**: the arrow leaves at shoulder height, 3.2 to 3.7 up, within 0.6 of
the body's line, within 8 degrees of straight ahead.

### BowShot2, chain hit 2 (rung 1; release frame 7)

**Owner**: "Recover the draw hand off the cheek, re-nock visibly, release from a slightly canted bow". It starts
from shot 1's re-nock, so the arrow is on the string from its first frame. Frames 1 to 6: a draw with the whole
upper body banking about 8 degrees and the bow rolled so its upper tip tips out to the right by about 20 degrees
(a canted bow, read from behind as a tilted arc); frame 7, the release; re-nock by frame 15, back upright; hold;
home. The cant is the whole difference from shot 1 and it must read from behind.

### BowShot3, chain hit 3 (rung 1; release frame 7)

**Owner**: "Step slightly to the other side while keeping the arrow aimed and release a shoulder-height shot".
From shot 2's re-nock: the hips shift 0.3 to the right with a small side step of the right foot (the left foot
follows half as far), the bow arm keeps the arrow on its line through the step, draw and release at shoulder
height on frame 7, re-nock, hold, home.

### BowShotFull, chain hit 4, charged, R and the air shot (rung 2; drawn frame 12, release frame 13)

**Owner**: "Seat both feet, draw visibly farther, open the chest and release a strong fourth shot. The string
returns to neutral and the right hand recoils along the jaw." From shot 3's re-nock: frames 1 to 5 the feet seat
wider and the knees bend (hips down 0.35), frames 4 to 12 the full draw, the body turning fully side-on (as far as
the drawing arm can still reach the string; the reference's full side-on line), the chest opening (a slight lean
back of 4 degrees), the drawing hand anchored at the jaw; frame 12 is held while M1 is held (0.19 s). Frame 13, the
release: the hand recoils straight back along the jaw past the ear (not flung wide), the bow arm kicks up 6
degrees, the body recoils 5 degrees; a live follow-through hold to frame 30, then home by frame 52. The strongest
shot, visibly bigger than the three before it, still not a special.

### BowRain, T (rung 4 move, but a quick beat; release frame 3, back at full draw by frame 8)

The game floats the archer up and plays this clip once per arrow beat, four times, 0.12 s apart; the arrows fall
straight down under the archer on their own. So the clip is one beat that loops cleanly: frame 1 at full draw
aimed steeply down (about 60 degrees below level) with the body bent over the shot, frame 3 the release (the hand
flicks up and back), frame 5 the follow, frame 8 back at full draw for the next beat. After the last beat it
carries on: the bow comes up and the archer straightens for the fall (home by frame 30).

### BowRise, the uppercut (rung 2; release frame 10)

**Owner**: "cants the bow upward from close range and shoots on leg extension ... It is visibly an arrow release
and has no punching gesture." A dip (hips down 0.45, the bow low and the string drawn as the knees bend, frames 1
to 8), then the legs drive up and the bow tips up about 18 degrees, and the arrow leaves on frame 10 as the legs
straighten: from low (about 2.6 up) rising into the target's chest. Follow-through tall, home by frame 46.
**Contact**: the arrow's line reaches the target's torso height band 4.2 ahead.

### BowCheck, the counter (rung 1 to 2; strike frame 4)

**Owner**: "redirects with a short outward bow-hand check, then immediately frees the draw hand". From the block
(bow crosswise): the bow hand snaps forward and out to the left and the bow swings flat so its upper limb sweeps
out through the attacker's chest (the counter sends the hit back at them, CombatConfig Block.CounterShove), frame
4; the drawing hand comes off the tuck at once, open, toward the string. Press to frame 10, hold, back to the stance
by frame 30. **Contact**: the bow's upper limb inside the attacker's torso on frame 4.

### BowSlam (only for a non-Sniper wearing the bow; release frame 9 of a 0.3 s windup)

**Owner**: "roll the left shoulder down and outward so both arms frame a triangle ... release one arrow just ahead
of the archer ... Land on bent legs with the bow clear of the floor. Show an actual nock, draw, release." In the
air the bow arm rolls down and out, drawn steeply down ahead (about 40 degrees below level), released on frame 9,
then the knees take the landing with the bow held level out in front, clear of the floor. Known and left: the game
flies every ordinary arrow level, so this one leaves its string pointing down and then flies level.

## Acceptance (what I check on every clip before it ships)

1. BEAT and ARROW printouts: the arrow's height 2.2 to 3.9 and side offset within 0.9 at the release (the
   chain, the finisher, the rise), within 8 degrees of straight ahead for the level shots; the drawing hand on the
   string (it is solved there) and both reaches inside 0.85 to 1.9 or knowingly cheated.
2. The bow's facing (its arrow line) never points behind the body on any frame; its stave never past 25 degrees
   from upright in the stance and at full draw (the cant of shot 2 and the crosswise block are deliberate).
3. Sheets from the game camera, the side and the front at every beat, with the real bow and arrow: the shot reads
   as a draw and a release from behind; full draw is one level line; the fourth is visibly the strongest; holds
   breathe; nothing passes through anything.
4. KitWeapons Bow.Clips rewritten from the new frames; in a Studio play test the arrow leaves on the release.
