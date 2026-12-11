# Stance legs, all kits - diagnosis and plan v1 (2026-12-11, draft for the owner's review)

The owner, 2026-12-11, partway through the Tempest stance fix: "i think we need to focus mostly on the legs. i see its a
huge problem for all the stances, the legs are the biggest issue out of everything". This plan covers all eight stances
(Stance, BrzStance, BstStance, DrgStance, FrsStance, InfStance, TmpStance, TrkStance). The Tempest K15 arm fix is paused
until this is agreed (the K15f lead arm still floats 0.6 studs off its shoulder; that fix is known and small).

## 1. What I found (measured, not guessed)

**The game does not show the legs we key.** Every frame, `src/client/LiveLegs.luau` runs `Core/Legs.bend` on every leg
of every clip that does not keep its own legs. It turns each leg to point straight ahead (any foot turn becomes 0), makes
every leg lean so its foot sits at least 0.35 studs behind its top (about 10 degrees), and keeps the foot where the clip
put it by moving the leg's TOP. It never checks that the top stays in its hip socket. I ran all eight stance poses through
the game's own maths (`study/masterclass/tools/legs_in_game.py`):

- front (left) leg: its top moves 0.71 to 1.24 studs and the leg turns 20 to 37 degrees in seven kits. The Frost and
  Inferno are worst (1.24, 37). In play the front leg sits off the body.
- rear (right) leg: moves 0.09 to 0.38, turns 3 to 14 degrees.
- the Bruiser is the exception (0.28 both legs, 10 to 11 degrees), because its stance was searched against this code on
  2026-12-07 (`study/masterclass/tools/bruiser_stance_v2.py`).

So every Blender film of a stance I have sent shows legs the game never plays. Renders, keyed against played:
`design/kits/out/stance_legs/keyed_vs_game.jpg` (top two rows the side, keyed then played; bottom two behind).

**The keyed legs are weak too, on their own.** Rendered behind, side and front (`design/kits/out/stance_legs/grid.jpg`):

- from the side all eight are the same shape: two straight blocks in a narrow inverted V, the front leg 1 to 5 degrees
  off upright, the rear 9 to 12, the feet about 1.3 studs apart fore and aft. Nothing tells the kits apart below the
  waist.
- from behind (the game camera) the front leg hides behind the rear one, so the fighter stands on one grey pillar.
- from the front, both legs hang straight down and parallel, because of the settled rule "legs never lean out to the
  sides" (owner, 2026-12-03).

**What the references do** (vault `08 Animation/03 Authoring/R6 Fight Animation - How Each Body Part Moves (Reference
Study).md`, table line 75 and the idle row): calm idles keep the legs straight and close (sword and katana packs). A
fighting stance uses a wide A instead: each leg 30 to 45 degrees off upright, the feet 3 to 4 studs apart, the torso sunk
onto them (Nullscript fist fight `dm5WJPQE738`, the owner's 13 punch stills). Ours sit between the two: too split to
read calm, far too narrow and stiff to read as a fighter's base. That middle is what reads as stilts.

## 2. The plan

**Step A - make the game play the stance's own legs (code, no Studio).** Stances get the treatment kicks already have:
the clip keeps both its legs (AnimController's `OWN_LEGS`), and `Legs.bend` leaves them alone. The stance clips then
carry the knee rule themselves (each foot behind its leg's top), checked by `gold/anim/knees.py` before upload. The other
choice, rewriting `bend` so it keeps the top in its socket, touches every clip in the game and needs every move re-filmed;
I recommend the first. A spec in `tests/` covers it, and walking and punch steps are untouched. To check: run every stance
through `legs_in_game.py` and the sole and top movement must read 0.

**Step B - research before posing (no Studio).** Measure every stance-like clip we own: toolbox `FistIdle`
(82837804035494) and the 254-clip bank, the pro held stances (`out/held_stances.json`), and footage of battlegrounds
games idling FROM BEHIND (Heroes Battlegrounds, TSB, Type Soul; library first, then my own search). For each, record feet
apart side to side and fore and aft, each leg's lean seen from the side and from the front, how far the leg tops ride up
into the torso (the pros' R6 way to bend a knee, see "R6 Leg Poses" attempt 21), and what the legs do over the loop. Real
martial-arts footage per kit is only for understanding the weight (boxing, kickboxing, Lethwei, Muay Thai, taekwondo,
Jeet Kune Do, and the Frost's style).

**Step C - one leg design per kit, written before keying.** Each kit's legs say its art at a glance from behind: width,
stagger, sink, which leg carries the weight, and how the legs move in the loop (a bounce from the knees, a shift, a
heel lift), designed so both leg tops stay in their sockets. Pose in Blender by eye, check with `knees.py`, `smooth.py`,
the floor and slide checks, and the new "joint end on its parent" check, then render behind, side and front. I show the
Tempest first, as one complete example with its arms, and do the rest once it's approved.

## 3. Questions for the owner

1. Where do you see it: in play, in my films, or both? (They differ: see section 1.)
2. Width: may stance legs lean out to the sides in a wide A, as the pros' fighting stances do? That would override "legs
   never lean out to the sides" (2026-12-03) for stances only.
3. Should the Tempest wait for this (my suggestion), or should I finish the K15f arm fix first?

## 4. The owner's answers

- 2026-12-11, "Yes, legs first": the Tempest arm fix waits for this.
- 2026-12-11, "Yes, wide A": kit stance legs may spread out to the sides in a wide A, as the pros' fighting stances do.
  This overrides "legs never lean out to the sides" (2026-12-03) for KIT STANCES ONLY; walks, punches and other moves
  keep the old rule until he says otherwise. The width and lean for each kit come from step B's measurements, and go to
  him as part of step C.
- Still open: whether he sees the leg problem in play, in films, or both.
