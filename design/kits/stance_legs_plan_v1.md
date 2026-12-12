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

## 5. Step B findings (2026-12-11)

**The pros' idles, measured from their keys** (`study/masterclass/tools/stance_legs.py`, toolbox FistIdle, My New Idle v2,
idle combat, the basic stances): calm and plain. The feet sit side by side, 0.85 to 1.4 studs apart centre to centre,
with almost no stagger (0 to 0.4). The legs are close to straight, 0 to 6 degrees out and 4 to 13 degrees forward at the
top, so a knee always leads its foot. None of them is a fighting A. Renders: `out/stance_legs/` and the scratchpad
`pro_st/grid.jpg`.

**Footage** (`out/stance_legs/footage_report.md`, partial: the helper stopped at the usage limit before Heroes
Battlegrounds, Jujutsu Shenanigans and Type Soul). Gameplay idles seen from behind (TSB, Blitfum) are upright blocks: legs
0 to 3 degrees, 2.0 to 2.4 studs outside to outside. Stances that read as fighting (Nullscript, an R6 pack, `1JEQCHBOfXo`)
share one shape:
- the feet are 3 to 3.5 studs apart outside to outside (4 for the heaviest), each leg 10 to 20 degrees out;
- the stagger is 1 to 1.5 studs (2.5 to 3 side-on);
- the torso is sunk 0.3 to 0.6 so it covers the leg tops: with no knee joint, the sink is the bent knee;
- the two legs are posed differently: one leg further out, one foot ahead;
- the loop sways the weight sideways about 0.2 stud with the feet planted, so the gap between the legs breathes,
  instead of bouncing up and down.
Below about 2.5 studs outside to outside, the game camera shows no gap between the legs.

**What R6 allows** (measured on a rigid 1x2x1 leg standing on its lowest edge). A leg spread out by A degrees puts its
foot 2 sin A out from its socket. The hips barely drop until about 30 degrees: 2.06 at 15, 1.98 at 30, 1.77 at 45, against
2.00 standing. So the wide A alone doesn't make a fighter look low. The sink must come from the leg tops riding up into
the torso. The rig allows up to 0.8, and the pros ride 0.33 to 1.26 in punches. The knee rule also means a stagger must
come from the chest's turn (which moves the sockets fore and aft) and the rear leg's lean, never from a front foot set
ahead of its knee. That is the fault in seven of our eight stances now: front legs 9 to 25 degrees "on the heel".

## 6. The leg design for each kit (step C, for review)

**Shared by all eight**, the parts every kit keeps:
- **Width.** Each foot spreads out in a wide A, 3 to 4 studs outside to outside, so the game camera always shows daylight
  between the legs.
- **Sink.** The body sinks 0.2 to 0.55 by riding the leg tops up into the torso, never by pushing them out of it.
- **Knee rule.** Both knees lead their feet: the front leg at least 2 degrees, so no foot stands on its heel.
- **Toes.** Straight ahead, per the settled rule.
- **Asymmetry.** The rear leg is always further out than the front, so the A is never a mirrored display pose.
- **The loop.** The weight moves sideways and slightly down onto one leg and back, with the feet planted. Each kit does
  this in its own rhythm. The torso, head and arms carry it, as in the Tempest plan.
- **How it plays.** Each kit goes onto `STANCE_OWN_LEGS` when its stance is done, so the game plays exactly what was
  keyed.
- **Checks.** `knees.py` 0, floor and slide 0, every joint end on its parent, and renders from behind, the side and the
  front.
- **Judging.** Judged from the game camera at real speed.
The numbers below are starting values; each is posed by eye in Blender and judged in the renders.

**Boxing, the default stance.** A balanced boxer's base. Feet about 3.2 studs outside to outside. The front leg is
about 12 degrees out and 4 forward. The rear leg is about 15 out and 12 forward, its heel just off the floor (the
rear foot tipped onto its toes). The stagger is about 0.8, from a chest turned about 30 degrees. Sink 0.25. The loop
sways the weight between the feet every 1.2 s or so, about 0.12 sideways, with a small dip on each side. It should read
as ready, neither heavy nor light. Check: from behind you see two legs and the gap between them changing.

**Kickboxing, the Inferno.** Pressure, close to the boxer but further forward. Feet about 3 studs apart. The front leg is
10 out and 6 forward; the rear leg 14 out and 14 forward, heel up. Stagger 0.9, sink 0.2, the chest leaning forward as
now. The loop is quicker (about 0.9 s a sway) with a light lift of the front foot's heel as the weight leaves it: a
kicker keeps the lead leg ready to fire. Check: it looks keener than the boxer, not heavier.

**Karate, the Frost: "long, low and exact".** The longest base. Feet about 3.4 apart side to side with the largest
stagger, about 1.4, from a chest turned about 45. The front leg is nearly upright (8 out, 3 forward) and takes the
weight. The rear leg reaches back long and straight (16 out, about 20 forward). Sink 0.45: the lowest of the light
kits. The loop is the stillest: a slow sink and rise every 2 s or so, about 0.05, with no side sway, so it reads as
exact and controlled. Check: the rear leg's long line reads from the side, and the body never wobbles.

**Taekwondo, the Tempest.** Side-on and springy, weight back. Feet about 3 studs apart, the stagger about 1.2 from the
side-on chest. The front leg is light (8 out, 3 forward); the rear leg carries the weight (13 out, 10 forward). Sink 0.15:
tall, for kicking. The loop keeps K15's agreed motion (the 0.6 s bounce, the dip about 0.12 with spring, the rock), now
carried by these legs: the bounce comes from both leg tops riding up and down together, not from the legs bending. This
one goes first, as the complete example with the arms (the lead arm back on its shoulder, turned at the shoulder).

**Jeet Kune Do, the Trickster.** Strong side forward, low hands, light. Feet about 3 studs apart, stagger about 1.0.
The front leg is 9 out and 5 forward; the rear leg 13 out and 14 forward, heel up (the bai-jong's raised rear heel).
Sink 0.2. The loop is a small, quick, uneven rocking of the weight forward onto the lead leg and back (about 0.8 s),
smaller than the Tempest's bounce. It should look ready to slip in, never hopping.

**Lethwei, the Beast: "crowd them".** The heaviest and widest. Feet about 4 studs apart, the stagger only about 0.6,
squarer to the target. The legs are 20 out (front) and 24 out (rear), 6 and 10 forward. Sink 0.55, the leg tops deep in
the torso, the chest leaning forward as now. The loop is a slow, heavy sideways sway (about 1.6 s), about 0.2 stud, so
the whole body rolls from leg to leg like a brawler stalking. Check: it reads low and heavy from behind, the widest
silhouette of the eight.

**Muay Thai, the Dragon: "tall and heavy".** Tall, square and rhythmic, the weight on the rear leg. Feet about 3.2 studs
apart, stagger about 0.5. The front leg is light and nearly upright (10 out, 3 forward), the rear leg 15 out and 8
forward. Sink 0.1: the tallest stance. The loop is the Muay Thai rhythm: a slow rise and settle onto the rear leg each
1.4 s or so, with the front heel lifting a touch at the rise. Check: tall and calm, ready to check a kick.

**Kyokushin, the Bruiser.** You accepted its foot layout on 2026-12-11: both feet under the hips, 0.53 apart fore and
aft. I keep that layout and only widen it into the A: about 3.6 studs apart, both legs about 18 out, sink 0.4, planted and
square. The loop is almost still: a slow breath down (about 0.04) every 2 s. Its stance currently plays through the
game's leg bend, which it was designed around. It moves onto `STANCE_OWN_LEGS` once re-posed.

**Order.** The Tempest first, legs and arms together, as one complete example for you. Then the rest without stopping,
one at a time, each rendered and reviewed before the next.

## 7. Section 6 is replaced (2026-12-11)

The Tempest K16, built from section 6, came back: "yeah honestly the spread out legs still look weird. i think we
shoudlnt base our anims off real poses but rather just focus on r6 references since our human to r6 rig translation is
not great". Then "Redo from pick". Section 6's designs reasoned from real martial-arts stances, and are dropped. The next
step: R6 stance references only (battlegrounds gameplay and R6 animation showcases, collected in
`out/stance_legs/r6_refs/`), sorted into 3 or 4 leg layouts shown as pictures. The owner picks one, and the Tempest
stance is redone from that pick (not from K16). Steps A (STANCE_OWN_LEGS) and B's R6 measurements still stand.
