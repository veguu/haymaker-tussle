# Dragon: forward Wingbeat (`DrgT`): reference study for the rebuild plan (2026-12-07)

This is the reference study for the new Wingbeat body clip. The owner agreed option (a) for this move: "the arms are
the wings", meaning one big beat with the arms and then a glide. It is one clip, and the Wingbeat keeps its falling
ending (`design/kits/ringout_mobility_anims_v1.md`, section 8). This file holds what the references show and the
principles drawn from them. It makes no design decision. The plan is written from it and from its companion,
`design/kits/plans_v2/research/wingbeat_facts.md`. That file holds every fact read from the code: the config, the
flight path, how the flight ends, the fades, and the Sprint, Shift dash and Jet Dash measured pose by pose. This study
does not repeat those facts. It only uses them where a reference has to be laid against the move.

**How frames are counted.**
- Everything is in **60 fps frames**.
- In the clip, frame 0 is the press. The Wingbeat's startup is 0.1 s, so the strike (the set-off) is **frame 6**.
- Video frames were converted to 60 fps:
  - a 30 fps video frame = 2 clip frames;
  - a 28 fps frame (GPO) = 2.14 clip frames.
- Slow-motion bird footage has an unknown slow-down factor. For those clips only the *ratios* between phases are
  used, never their lengths, except where an estimate is marked as one.

**How sure each part is.** Each section says which kind of evidence it holds:
- **measured:** clip data run through R6 forward kinematics, or frames counted;
- **read from pictures:** angles judged by eye from frame sheets. The vault warns these come out 40-55 degrees wrong
  (`08 Animation/03 Authoring/Pro Motion Measured - The Stroke, Follow-Through and Real Easing.md`), so they are given
  as rough shapes;
- **my reading / my suggestion:** my own invention or inference, not research.

**The rules this study follows:**
- **References are examples to learn from, never poses to copy.** Every reference ends with the principle it
  teaches, not a pose to take.
- **References come first from the owner's library, then the project's bank, then my own search.** I never ask the
  owner for one.
- **Roblox games are the main references.** GPO is used only for flow, and Blox Fruits never. Real footage is for
  physics only.

---

## 0. The findings in brief

1. **Every take-off reference compresses forward before the beat; none arches back.**
   - The eagle crouches with its body pitched about 45 degrees forward and its head low.
   - The bank's Meteor Crash Start pitches the chest 53 degrees forward and sinks 0.85 studs while the arms go overhead.
   - The redcube rocket jump coils to 80-96 degrees.
   - The HBG Winged Assassin dips before it rises.
   - The owner's own words on a dash: "the body should be compressed before the leap, like a runner bracing for a
     sprint or a swimmer".
2. **The wings are loaded UP in the coil and beat DOWN at the push.**
   - The eagle and Meteor Crash Start raise the wings or arms to a tall V over the back while the body crouches.
   - The power is the downstroke that follows.
   - The eagle's feet leave the ground about **a quarter of the way into the downstroke**, so the stroke and the leg
     push overlap rather than following one another.
3. **The stroke is fast down, held, then slow up.**
   - Marco (One Piece 1022): a 4-frame snap down with a smear frame, about 8 frames held low in an "A", about 16
     frames rising into a shallow-V glide.
   - GPO's Tori: about 11 frames down, about 15 up.
   - The vault's flap model: the downstroke takes 42% of the beat.
   - The game and anime timing (snap down, slow recovery) is the reverse of a real swan's take-off: a long downward
     press and a quick upward flick. The game timing reads better at real speed.
4. **The beat turns into travel by tipping the body and sweeping the wings back, all at once and fast.**
   - GPO's fly-off: from the wings-up V to a near-flat dart in about 6 frames.
   - Marco's "Crane Talons" travel holds the arm-wings in a swept-back arrowhead.
5. **The glide opens the wings wide again and keeps them outside the body's outline.**
   - Deepwoken's Starkindred glide: the R6 arms out in a T, about 70-80 degrees from the body.
   - Marco: a shallow V.
   - Both birds: a slight upward V (dihedral).
   - Arms held straight back hide behind the body from the game's behind camera. The toolbox FlameFlight clip is
     exactly that, and it is frozen as well.
6. **From behind, side-to-side and up-down motion reads; forward-and-back motion hides.**
   - A bird's stroke, out to the sides and up and down, reads from behind.
   - A swimmer's butterfly pull, under the body and past the hips, is almost invisible from behind.
   - The behind-camera flight system (`i-1Dhyp9yLM`) reads entirely by the arms leaving the body's outline.
7. **The glide pose and the owner's fall pose are nearly the same pose.** The owner's jump and fall reference: arms
   out to the sides near shoulder height, feet behind the torso, knee slightly in front, one foot higher. So a
   spread-arm glide can flow into the falling ending without a new shape.
8. **The body pitches with the path.**
   - The vault's flyers pitch into dives, and the eagle flattens through its stroke.
   - The Wingbeat's path climbs at +14 degrees at frame 6, is level at the top (frame 27) and dives at -42 degrees by
     frame 48 (from the facts file).
9. **The oomph in every good reference sits at the push, not at the end of the travel.**
   - Coil, then snap: redcube unrolls 92 degrees of torso in 6 frames after a 15-frame coil; Marco's 4-frame snap;
     GPO's 6-frame fly-off.
   - This matches the vault's dash timing (the upper body pushed past the travel pose early, then settled) and the
     Jet Dash lesson (the strongest pose belongs at the push).
10. **The 6-frame startup forces a short coil.**
    - The eagle's coil is about 1.2-1.35 times its downstroke; ours can be about 4 frames.
    - The vault's answer when the game's timing forces a short strike: "keep what costs nothing: the tail, the arms
      that keep moving, the curved path". This is a measured pro principle (Pro Motion Measured, item 4).

---

## 1. The move the references must fit (from `wingbeat_facts.md`, sections 2-3; computed from `Core/QShape`)

**The path.** The press starts the clip. The set-off is frame 6, at 90 studs/s forward and 22.8 studs/s upward. The
pace decays as `25 + 65 * (1 - t/0.7)^2` and the arc is drawn under a third of gravity.

| Clip frame | Forward (studs/s) | Path angle | Height above set-off (studs) | What happens |
|---|---|---|---|---|
| 6 | 90.0 | +14.2 | 0.00 | strike, set-off; the fastest change of pace is in frames 6-9 |
| 12 | 72.8 | +12.6 | 1.95 | |
| 18 | 58.2 | +9.6 | 3.26 | |
| 20-34 | 54 → 32 | | within 0.5 of the top | the "hang" |
| 24 | 46.2 | +4.1 | 3.91 | |
| 27 | 41.2 | 0 | 4.00 | top of the arc |
| 36 | 30.3 | -17.6 | 3.29 | |
| 42 | 26.3 | -31.4 | 2.00 | |
| 46-47 | 25 | about -39 | about 0.5-0.8 | a floor take-off lands and the flight ends here |
| 48 | 25 | -42.1 | 0.07 | |
| 47-51 | 25 | | | a take-off in the air: the flight ends here, then a plain-gravity fall |

**What this means for the clip.**
- **The code never pitches the body** (facts section 2). Every tilt the viewer sees must come from the clip.
- **The root carries the 4-stud rise.** The clip's own torso should only bob. The rise keyed into the bank's jump
  clips (redcube 6 studs, sky thing 5.5) is the path's job here, not the clip's.
- **The flat speed at every flight end is 25.** That is at least 18, so the game fades the clip out over 12 frames
  from its `free` marker. Whatever is keyed after `free` (a landing, a recovery, the falling ending) shows only while
  fading (facts sections 3 and 8). This study notes where the references put those shapes; how they are shown is the
  plan's problem.
- **The camera.** The player sees their own Wingbeat from the game's third-person camera, behind and a little above.
  Others see it from any side. Section 8 covers what each view reads.

---

## 2. The owner's own references first

### 2.1 What the library holds for this move

I searched `63 VFX Creation/VFX Reference Library.md`:
- its "Find by need" table (lines 20-66);
- its "References filed elsewhere" list (lines 68-77);
- the batches by video id and by game or character name: wing, flap, glide, bird, eagle, feather, take-off, Winged
  Assassin.

**There is no entry for a wing-beat or flap-launch move.** Four entries bear on it:

- **`uD8VGwMVEv8`, Heroes Battlegrounds, Winged Assassin** (line 132).
  - The owner filed it for a VFX moment: the "needle-thin four-point glint on the raised blade before hit 3", at
    24-29 s.
  - The same video contains the character's wing take-off and hover (its passive) and its dash.
  - Section 2.2 studies those moments. They are the owner's own reference, but for a different moment than the one it
    was filed for.
- **"Jump CROUCH (R6, before the spring)"** (line 42): four R6 stills the owner pasted on 2026-11-27.
- **"Jump and FALL in the air (R15 anim pack)"** (line 43): two stills from a Roblox animation pack.
- **"Dash pose: low lunge, legs in front, torso far forward"** (line 51): five videos, with the owner's words on
  compression.

The owner's favourite download, the **redcube** rocket jump, is in the project's bank. It is studied in section 3.1
with the bank.

### 2.2 `uD8VGwMVEv8`: Heroes Battlegrounds, Winged Assassin (the owner's reference; measured by counting 30 fps frames)

The video is "Heroes Battlegrounds - Winged Assassin Character Showcase" (BG Master), filmed at 30 fps in real time.
Its on-screen labels:
- RUNNING 12-17 s;
- DASH 33-37 s;
- PASSIVE 55-63 s;
- the PLUME passive 111-114 s.

The character is an R6 body with a large wing accessory on its back.

**The passive take-off, from 55.7 s.** Sheets: `wa_passive_545_10fps.jpg`, `wa_takeoff_557_30fps.jpg`.

| Video frames (30 fps) | Clip frames (60 fps) | Body | Wings | Arms |
|---|---|---|---|---|
| 0-5 | 0-11 | stands upright | spread wide, at rest | at the sides |
| 6-11 | 12-23 | dips into a crouch; the whole body sinks | drop low and wide, tips nearly to the floor | out about 30 degrees from the body |
| 12-13 | 24-27 | the turn from the dip into the jump | start up | |
| 14-17 | 28-35 | leaves the floor; legs tuck under | rising | out about 45 degrees |
| 18-19 | 36-39 | rising | at the top | |
| 20-21 | 40-43 | at the apex | the first downstroke | |
| 22-23 | 44-47 | hovering | level | |

**Then the hover.** It is a slow cycle of about 0.75-0.8 s (45-48 clip frames). The downstroke takes about 0.3 s (about
18 frames, about 40% of the beat). That matches the vault's 42% flap model.

**The DASH (32.6 s; sheets `wa_dash_325_10fps.jpg`, `wa_dashtakeoff_326_30fps.jpg`).**
- It is a carry-grab: the character rises with the target.
- The wings are held swept up and back through the rise. They do not flap.

**Where the oomph comes from.**
- The dip: the whole body sinks with the wings brought low, an anticipation in the opposite direction.
- The wings' huge range of motion: from tips near the floor to the top, the full height of the character or more.
- The R6 body itself barely moves. The wing accessory carries the motion.

**What reads from behind at real speed.**
- The wings open the silhouette to about three times the body's width.
- Their up-and-down travel happens in the frontal plane, so it reads fully from behind.
- The dip reads as the whole outline dropping.

**The principle.**
- An anticipation in the opposite direction (dip and wings down) before the big upward and outward move, and a
  range of motion as large as the body allows.
- For option (a) the arms must do what this accessory does, and an R6 arm is only 2 studs long. To read at the same
  strength, the arms need their full range: from overhead to well below level, and fully out to the sides.
- **The order differs from our move.**
  - This is a vertical take-off: the legs launch the body while the wings rise, and the first downstroke comes at the
    apex to hold the hover.
  - The forward Wingbeat's fastest moment is the set-off (frame 6), so its downstroke has to sit at the push, as the
    eagle's does (section 6.1).
  - The HBG order is therefore a timing lesson about anticipation, not about where the beat goes.
- **Taste evidence, not a rule.** In a fast dash this game holds the wings still and swept back, and does not flap.

### 2.3 The owner's words in the library that bear on the body (each is about its own piece)

**The jump crouch (line 42), about a plain jump.**
- The owner: "squished first and THEN spring up ... sorta crouching and then fully elongating their legs and torso".
- The owner on the arms: they "shouldnt be rotated alongside the torso, the fists should be facing a little forward
  instead"; and "the legs shoudlnt be behind torso".
- What carries over to the Wingbeat: squish first, then extend fully. That is the coil-then-extend shape every
  take-off reference shows.
- What does not carry over: the arms hanging forward. That was about a plain jump. In option (a) the arms are the
  wings and must rise in the coil.
- This is taste evidence from one piece (the plain jump crouch), not a rule.

**The jump and fall in the air (line 43), about the jump and fall anims.**
- "In both the jump and the fall, you can see the feet are still pointing behind the torso, and the leg joint is
  placed slsightly in front of the torso."
- The stills also show the arms out to the sides near shoulder height, forearms and hands turned up, and one foot a
  little higher than the other.
- This matches the project memory "knee in front, foot behind" (the foot never in front of the top of the leg).
- **It is the best evidence for the falling ending's pose, and it is almost the same pose as a spread-arm glide**
  (section 7, principle P7).

**The dash pose (line 51), about the dash.**
- "the body should be compressed before the leap, like a runner bracing for a sprint or a swimmer".
- "the legs should be placed forward in front of the torso, not under it. also i think the torso should be tilted
  more forwards".
- The compression supports a forward coil, not a backward arch.
- The "legs forward" advice was about a ground dash lunge and does not apply to an airborne take-off. Every flying
  reference trails the legs.

---

## 3. The project's clip bank, measured

**The method** (measured):
- `measure_bank.py` (scratch, section 14) loads `study/masterclass/out/clips.json` and
  `study/toolbox_anims/anims.json.gz`.
- It runs each clip through R6 forward kinematics (`r6_clips.py`) and prints, per frame at 60 fps:
  - the torso's travel up and forward, and its lean;
  - each arm's sweep in the torso's side plane (0 = hanging, +90 = straight forward, 180 = overhead, -90 = straight
    back) and how far it points out to the side;
  - the legs' sweep and the head's pitch.
- The chosen clips were then run through `study/masterclass/tools/bodystats.py` against the 48 pro clips (section
  3.6).
- `mine.py` was not run. It writes `out/mine.json` inside the repo, and there is no new Wingbeat clip yet. It and
  `bodystats.py` are the checks to run on the bake.

**What I searched for.** Every clip whose name holds jump, leap, fly, flight, wing, glide, launch, dash, rocket,
meteor, sky, soar or air. What I ruled out:
- the "fly son 2 (better)" clips are flips;
- "gravthrust" moves only the head;
- the rest were punches or idles.

### 3.1 The redcube rocket jump (`redcube.rbxl`, "KeyframeSequence", 3.77 s; the owner's favourite download)

| Frames | Torso | Arms | Legs, head |
|---|---|---|---|
| 0-18 | standing, settling | | |
| 18-27 | **coil:** sinks 0.87 studs, pitch 45 → 62 degrees forward | forward (sweep about 99) | knees bend |
| 30-33 | deepest coil, pitch 80-96 degrees | forward | |
| 33-39 | **unrolls from 96 to 4 degrees in 6 frames** (about 15 degrees a frame); up 0.85 at f36, 2.74 at f39 | still forward | legs extend; the head tips up 56 degrees at f39 |
| 39-60 | rising | rise to overhead (sweep 150 by f60) | the legs differ by up to 106 degrees (one leads) |
| 60 | top, 6.2 studs | overhead | |
| 69 | leans back -25 | | |
| 78-84 | **lands**; compresses to a 48-degree lean | | |

**Where the oomph comes from.** The 6-frame unroll of the torso straight after a 15-frame coil: the largest, fastest
single change in the clip, and it sits exactly at the take-off.

**From behind.** The torso snapping from folded to upright reads as the outline growing tall at once.

**The principle.**
- A long load and a very short release, with the release at the moment of leaving the ground.
- **The arms lead the travel** (forward, then overhead), as in a human jump. That is the opposite of a wing, which
  pushes the air the other way.
- For option (a), take the redcube's *coil-to-release timing*, not its arm path.

### 3.2 Meteor Crash Start (`barrages.rbxm`, 0.83 s)

**Frames 0-16:**
- the arms swing from forward (sweep 93) to straight overhead (sweep 179);
- at the same time the torso pitches 53 degrees forward and sinks 0.85 studs.

**Where the oomph comes from.** The arms and the torso load in opposite directions at once: the arms go up and back
while the chest goes down and forward. The body is stretched between the two.

**The principle.**
- This is the eagle's coil shape (section 6.1) done on an R6 body: wings up over the back, chest down and forward.
- It is proof from the bank that an R6 can hold that loaded shape without looking broken.

### 3.3 "sky thing" (`VFX Water.rbxl`, 2.3 s)

| Frames | Body | Arms | Legs |
|---|---|---|---|
| 0-24 | crouch, lean 34, sinks 0.88 | | |
| 24-48 | launch, rising 5.5 studs | the right arm windmills up and over; the left reaches up and forward | split about 100-150 degrees in the air |
| 108 | lands | | |

**The principle.**
- A crouch of about 24 frames before a launch is the common length in pro clips when the game does not force a short
  startup.
- The asymmetric arms are a dramatic flourish that suits a skill, not a wing. **Not a model for the beat.**

### 3.4 FlameFlight (toolbox 125408157759842, 2 s, only 3 keys): an anti-reference

**The pose, held nearly still for 2 seconds:**
- the arms straight back (sweep -86), only 4-9 degrees out from the body;
- the legs back 29 degrees;
- the torso at 9 degrees.

**From behind.**
- The arms disappear behind the torso, so the outline is a plain column.
- It breaks the "alive hold" taste (memory "Animation taste from the jab test").
- `bodystats` marks it outside the pros' range on almost every line: it is 100% still.

**The principle.** A flight pose with the arms along the body reads as nothing from behind, and a held pose with no
drift reads as a statue. This is exactly what plan v1's "arms behind the hips, straight" risks (section 11).

### 3.5 aerial backdash (0.65 s)

It leans back to -40 with the arms back at -48, and no travel is keyed. It is a backward evade and not useful here,
except as one more example of arms swept back hiding from the front.

### 3.6 bodystats.py: the chosen clips next to the 48 pro clips (measured)

The pros' columns give their middle half (25%, 50%, 75%). "!" marks a clip outside the pros' 10-90% range.

| Line | pros 25% | 50% | 75% | redcube | Meteor start | sky thing | FlameFlight |
|---|---|---|---|---|---|---|---|
| torso lean, most (deg) | 34.9 | 41.1 | 51.9 | 56.7 | 54.9 | 56.0 | 9.4 |
| torso sinks (studs) | 0.14 | 0.30 | 0.71 | 0.76 | 0.83 | 0.81 | 0.10 |
| legs differ in angle, most | 26 | 41 | 50 | 106 ! | 50 | 131 ! | 16 ! |
| head turns on the neck | 47 | 66 | 90 | 98 | 109 ! | 79 | 0 ! |
| shoulder slides, most | 1.14 | 1.38 | 1.89 | 1.43 | 1.48 | 1.09 | 0.04 ! |
| lead hand travel (studs/s) | 6.4 | 8.0 | 10.6 | 10.5 | 8.1 | 12.0 | 0.13 ! |
| still share | 0.02 | 0.13 | 0.37 | 0.01 | 0.00 | 0.00 | 1.00 ! |
| fastest move (studs/s) | 6.6 | 14.7 | 36.4 | 42.9 | 7.0 | 40.6 | 0.11 ! |

**What it says for the Wingbeat bake.**
- Each of the three good take-offs peaks its lean at **55-57 degrees**, just above the pros' middle half. A lean
  thrown to about 50-55 at the push sits where the owner's favourite sits.
- Each sinks **0.76-0.83 studs** in its coil. The Wingbeat's 4-frame coil cannot reach that depth: a 0.3-0.5 stud sink
  is my estimate of what 4 frames allow.
- Hands travel 6-11 studs/s on average, and the shoulders slide 1.1-1.9 studs. R6 arms that only turn, with no
  shoulder slide, sit below the pros.
- The still share stays under 0.37. A long dead hold in the glide would fail this line.
- Run the same table on the bake. Its lines must sit inside the pros' range or be explained.

---

## 4. Roblox games

### 4.1 `P9ktNEsr7b8`: GPO, Tori (phoenix) hybrid form ("[GPO] Tori full showcase", Lazaretto; 28 fps; for flow only)

**Why it is used, and for what.**
- In the hybrid form the character's arms ARE the flame wings: option (a) itself, in a Roblox game.
- By the owner's rules GPO is used for combat *flow* only. Here that means timing and the order of shapes, not the
  look.

**The beat, at 62.2 s** (sheets `gpo_hybrid_610_10fps.jpg`, `gpo_beat_622_28fps.jpg`; counted frames):

| Video frames (28 fps) | Clip frames (60 fps) | Wings (the arms) |
|---|---|---|
| 3-5 | 6-11 | rise to the top, about 0.1 s up |
| 5-8 | 11-17 | held up |
| 8 → 13-14 | 17 → 28-30 | **downstroke, about 0.18 s (11 frames)**; they end wrapped low and forward round the body |
| 15-17 | 32-36 | back out to the sides |
| 18-23 | 39-49 | **upstroke, about 0.25 s (15 frames)** |

The whole cycle is about 0.6-0.75 s.

**The fly-off, at 63.4 s** (sheet `gpo_flyoff_634_28fps.jpg`).
- The start is the wings-up V.
- In about 3 video frames (about 0.107 s, so **about 6 clip frames**), the body tips nearly horizontal and the wings
  sweep back into a dart. The body shoots forward at the same moment.

**Where the oomph comes from.** In the fly-off, three things change in the same 6 frames: the body's pitch, the wings'
sweep and the speed. Nothing waits for anything else.

**From behind.**
- The wings-up V is a tall Y-shaped outline, and the dart is a narrow arrow.
- The change from tall and wide to flat and narrow reads even at small size.

**The principle.**
- **This is the closest match found to the forward Wingbeat:** a beat that turns directly into forward travel, with
  the shape change, the pitch change and the speed starting together.
- Its downstroke-to-upstroke ratio (about 11 : 15 frames) confirms "fast down, slower up".
- Its downstroke ends with the wings wrapped forward round the body. That is the real bird's "cupped" bottom of the
  stroke (section 6.2), and it reads from behind because the wing tips come forward past the body's sides.

### 4.2 `wlt0pNtJ8IA`: Deepwoken, Starkindred wings ("NEW Starkindred Wings!! | Deepwoken", StarPhil; 30 fps; camera in front)

Sheets: `dw_star_1fps.jpg`, `dw_star_490_15fps.jpg`.

| Time | Clip frames from the leap | Body | Arms and wings |
|---|---|---|---|
| about 50.8 s | -8 | crouch | wings spread flat |
| 50.93 s | 0 | **explosive leap**, out of frame in about 0.15-0.2 s | |
| after | +10 onward | glide | **R6 arms out to the sides in a T**, about 70-80 degrees from the body and a little below the shoulders; the wings sit behind the arms |
| 51.8 s | about +52 | a second flap: a white ring burst | |

The leap takes the body out of frame in 9-12 clip frames.

**Where the oomph comes from.** A crouch with the wings already spread, then a leap so fast that the body is gone in
about 10 frames.

**From the front.** The arms in a T make the outline a cross. Judging by the symmetry, a cross reads the same from
behind.

**The principle.**
- **A Roblox precedent for option (a):** the R6 arms held out as the wings' leading edge in the glide, wide and a
  little below level.
- The glide pose is wide and nearly still, kept alive by the effects (the second flap). With bare arms (no wing
  accessory yet), the arms need some drift of their own.

### 4.3 `i-1Dhyp9yLM`: a behind-camera flight system ("This Is The SMOOTHEST Flight System In Roblox", Dabidar)

Sheets: `flight_i-1Dhyp9yLM_1fps.jpg`, `flight_i1D_010_15fps.jpg`. The camera sits behind the flyer, like ours.

**The take-off, at about 2.33-2.53 s (about 12 clip frames):**
- the body tips forward;
- the arms go out to the sides, angled back and down;
- the legs trail.

**From behind**, the flyer reads entirely by the arms standing out to each side of the torso's outline. The body's
lean is hard to judge from behind: a forward tip shortens the torso a little and shows more of the back.

**The principle.**
- From the game's own camera, the arms' position outside the outline IS the silhouette.
- Pitch only reads through the shortening of the torso and the legs rising behind it.
- So the Wingbeat's arms must never fold in behind the body, and the legs must trail visibly.

### 4.4 Looked for and not used

- **`kYjqU10XZig`, Deepwoken Phoenix Wings:** too cluttered with effects to read the body.
- **`ee6m4QLmH9g`, Viltrumite Flight System:** the character is about 15 pixels tall.
- **`0-oc1hZXCc8`, a second Winged Assassin showcase:** downloaded as a backup and not needed.
- **TSB:** no wing or flap moves that I know of or found.
- **JJS and Type Soul:** my searches turned up no wing-beat or flap-launch move. The searches were short and not
  exhaustive.
- **Blox Fruits:** never used, by the owner's rule.

---

## 5. Anime: `G2lcjX-r0zM`, Marco in hybrid form ("Marco vs King & Queen | One Piece 1022", Cutty Flam; 30 fps, animated on 2s)

Marco's hybrid form is a human body whose arms are the wings: option (a) drawn by professional animators. Sheets:
`marco_sheet_000-075.jpg`, `marco_065_15fps.jpg`, `marco_beat_081_30fps.jpg`, `marco_988_15fps.jpg`.

**The beat, at 7.9-9.2 s.** Clip frame 0 is 8.30 s, when the wings are level.

| Time (s) | Clip frames | Arm-wings | Body |
|---|---|---|---|
| 8.30-8.37 | 0-4 | level, wide | upright, hanging in the air |
| 8.37-8.43 | 4-8 | **snap downstroke in 4 frames**, with a smear frame in the middle | the body lifts |
| 8.43-about 8.55 | 8-15 | **held low in an "A"**: arms down and out from the body, about 7-8 frames | |
| about 8.57-8.83 | 16-32 | **upstroke, about 16 frames**, slow and smooth | |
| 8.83-9.05 and on | 32-44+ | a shallow-V glide, held 0.2 s or more (12+ frames) | |

**"Crane Talons", at about 100-103 s.** During fast travel the arm-wings are held in a swept-back V or arrowhead, and
the legs go forward to strike.

**Where the oomph comes from.** The speed contrast:
- a 4-frame snap that the eye barely follows (hence the smear);
- then a hold that lets the low pose register;
- then a slow rise four times longer than the snap.

The hold sells the force: the arms stay where the stroke threw them.

**From behind**, judging by the frontal views: the snap is a fast collapse of the outline from wide to an "A", and the
rise is a slow re-opening. Both happen out to the sides, so both read.

**The principle.**
- Snap, hold, slow rise, glide, in a ratio of about **1 : 2 : 4 : 3+**.
- In fast travel the wings fold back to an arrowhead, and they open wide only when the speed drops.
- This is the timing shape for "one big beat, then a glide".

---

## 6. Real footage (for physics only)

### 6.1 `FA7tylomWQg`: bald eagle launching off a rock, side view ("Bald Eagle Takeoff in Slow Motion", Joe Wilson)

The slow-down factor is unknown, so only ratios are used. Sheets: `eagleJW_1fps.jpg`, `eagleJW_000_15fps.jpg`,
`eagleJW_130_30fps.jpg`, `eagleJW_230_6fps.jpg`.

| Video time (s) | Phase | Wings | Body | Legs |
|---|---|---|---|---|
| 0-1.45 | **coil** | rise to a tall V over the back | crouches, pitched about 45 degrees forward, head low and forward | bent, gripping the rock |
| 1.45 | top of the coil | at the top | | |
| 1.45-2.63 | **downstroke** | sweep down and forward | **flattens from about 45 to about 10-20 degrees above horizontal through the stroke** | extend; **the feet leave at about 1.72 s, about 23% into the downstroke**; then trail below and behind |
| after 2.63 | climb | cycles of about 2.17 video s, with the downstroke about 53% | | trailing |

At the bottom of each climbing stroke the wings are curled down and forward. On the upstroke the wrists lead upward
and the tips trail, making an "M".

**Ratios.**
- The coil lasts about 1.2-1.35 times the downstroke, depending on where the coil is counted from.
- The feet leave about a quarter of the way into the stroke.
- **An estimate, not measured:** if a bald eagle flaps at about 2.5 Hz in real time, the factor is about 5.4. The real
  coil would then be about 16 clip frames and the real downstroke about 13.

**Where the oomph comes from.** The wing downstroke and the leg push overlap: the stroke has already started when the
legs throw the body off. The body also flattens during the stroke, turning the push into forward travel.

**From behind** (by geometry, since the film is a side view):
- The tall V of the coil and the sweep down to the sides happen in the frontal plane and read fully.
- The forward curl at the bottom reads only as the wingtips coming forward past the body's sides.

**The principle.**
- Load the wings up while the body compresses forward.
- Start the downstroke before the feet leave.
- Let the body's pitch flatten through the stroke.
- Trail the legs after the push.

### 6.2 `7mjTcRQUfqg`: mute swan taking off, front view ("Slomo Mute Swan take off.", Life In The Wild Photography; 29.97 fps, slow motion)

Sheets: `swan_sheet_1fps.jpg` (aliased, so not used for timing), `swan_26_4fps.jpg`, `swan_267_30fps.jpg`.

**The cycle (counted in video frames):** one wing cycle is about 33 video frames.
- **The downstroke takes about 23 (about 70%)**, a long, heavy press.
- **The upstroke takes about 10 (about 30%)**, a quick flick with the wrists leading and the tips trailing.

**The shapes.**
- The bottom of the stroke cups down and forward, the wings wrapping in front of the breast.
- The top is a tall V.

**Where the oomph comes from.** The weight of a long press against the air.

**The principle.**
- **In a real heavy bird the downstroke is the long part.**
- The game and anime references (Marco, GPO, the vault's flap model) do the opposite: they make the power stroke the
  fast snap and the recovery the slow part, because a snap reads at real speed and a press does not.
- The Wingbeat should follow the game timing. From the swan it can keep two things:
  - the cupped, forward-wrapping bottom of the stroke, which GPO shows too;
  - the idea that the stroke's force continues after the snap: the 10-frame pro tail and Marco's hold.

### 6.3 `o1cwH4EDlsY`: butterfly swimming ("Sarah Sjöström - Sprint Butterfly Technique (Underwater & Slow Motion)")

This is plan v1's "swimmer" model. Sheets: `fly_sheet_2fps.jpg`, `fly_quarter_220_5fps.jpg`. At 360p the joint angles
are too coarse to measure, so only the order of the phases and their shares are used.

**The phases:**
1. catch, forward;
2. pull, under the body;
3. **push past the hips**, the strongest and last part;
4. recovery, over the water.

The pull and push take about half the cycle.

**From behind, by geometry:**
- the pull and push run forward-to-back under the body: the sagittal plane. From a camera behind the swimmer they are
  nearly invisible, because the arms move straight toward the camera, hidden by the torso;
- only the recovery, out to the sides and over, would read.

**The principle.**
- The swimmer's power phase is real, but it hides from our camera.
- Keep only its ending as a *finish*: the arms finishing low and behind, outside the hips, not on the body's centre
  line.
- Do not let the main stroke run front-to-back.

### 6.4 `thEkFMaB5CA`: "Episode 7: Bald Eagles - Epic Slow Mo"

Sheet: `epic_halffps.jpg`. Same lessons as 6.1, with nothing new beyond the rock launch.

---

## 7. What the references agree on: the principles, each with its support

Each principle names the references it rests on and says whether it is research or my reading.

**P1. Coil forward and down, with the arms loading up.** *Research.*
- Support: the eagle, Meteor Crash Start, redcube, the HBG dip, and the owner's "compressed before the leap".
- No take-off reference arches the chest back.

**P2. The downstroke starts before the feet leave.** *Research (the eagle), my mapping.*
- The eagle's feet leave about 25% into the stroke.
- Mapped onto the Wingbeat: the arms begin down at about frame 4, and the feet leave at frame 6.

**P3. Fast down, held low, slow up, then the glide spread.** *Research.*
- Support: Marco (1 : 2 : 4 : 3+), GPO (about 11 down : 15 up), and the vault's 42% downstroke.
- The real swan does the opposite, and the game timing wins at real speed.

**P4. The stroke has a tail.** *Research (vault, measured on pro clips).*
- About 4 frames into the peak, about 2.5 out, and the last 20% over about 10 frames.
- The arms are still at a third of their top speed 6 frames after the peak.
- "Parts take turns": the arms keep 80-90% of their best speed while the torso peaks.
- Source: `08 Animation/03 Authoring/Pro Motion Measured - The Stroke, Follow-Through and Real Easing.md`, lines
  10-11, 31, 80, 90.

**P5. The beat turns into travel by pitching and sweeping back together, in about 6 frames.** *Research.*
- Support: GPO's fly-off, and the eagle flattening through its stroke.
- Also the vault's dash timing: the upper body pushed about 45% further early, then a settle that overshoots 18% past
  upright (`08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`, "Dash", line 123).

**P6. Arms stay outside the body's outline, always.** *Research plus geometry.*
- Support: the flight system from behind, Deepwoken's T, Marco's A and V, and the HBG wings.
- FlameFlight is the counter-example.

**P7. The glide spread flows into the fall pose.** *Research (the owner's stills) plus my reading.*
- The owner's fall: arms out near shoulder height, feet behind, knee slightly in front, one foot higher.
- A T or shallow-V glide with trailing legs is the same family of pose, so the falling ending needs no new shape,
  only a lowering and a loosening.

**P8. The body pitches with the path.** *Research.*
- Support: the vault's flyers pitch into dives (`08 Animation/04 Procedural/Flight Flocks and Path Animation.md`,
  lines 162-190), and the eagle's attitude follows its climb.
- On the Wingbeat: the climb at +14, level at frame 27, the dive to -42 by frame 48.

**P9. The body bobs out of phase with the arms.** *Research (vault).*
- The body lifts on the downstroke and dips a little on the upstroke.
- Sources: `08 Animation/03 Authoring/Animating Creatures and Monsters.md` lines 89-93, and Flight Flocks ("body bob
  ... rising on the downstroke").

**P10. A glide is never a dead hold.** *Research (vault) plus bodystats.*
- The vault's glides "hold a slight dihedral with tiny tremble".
- The pros' still share is at most 0.37.
- The vault's dead-hold line: every joint under about 4 degrees a second for more than 0.3 s (`wingbeat_facts.md`,
  section 10).

**P11. The oomph sits at the push.** *Research.*
- Support: redcube's 6-frame unroll, Marco's 4-frame snap, GPO's 6-frame fly-off, and the Jet Dash lesson in
  `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md` (the strongest pose belongs at
  the push, not at the end of the speed build).

**P12. R6 limits.** *Geometry plus my reading.*
- An R6 arm is a 1 x 2 x 1 block with no elbow and a square cross-section, so **rolling it on its long axis does not
  change its outline.** The real wing's "feathering" (flat on the power stroke, edge-on on the recovery) cannot read on
  a bare R6 arm.
- It will read once feathers are attached to the arm, which the owner asked the pose to allow ("posed so feathers can
  be added later"). So the roll is worth keying now for the future feathers, and it must not be counted on to sell
  the stroke today.
- The memory "R6: aesthetics over anatomy" allows the arms to slide a little at the shoulder to widen the stroke.
  The pros' shoulders slide 1.1-1.9 studs (section 3.6).

---

## 8. The behind camera: what reads and what hides

The player's own view is from behind and slightly above, at real speed.

**What reads:**
- the arms rising out to the sides into a tall V;
- the sweep down through level;
- the low A and the re-opening to a T;
- the legs trailing and rising behind as the body pitches;
- the whole outline dropping in a coil.

**What hides:**
- the chest pitching forward and back: it only shortens the torso slightly;
- any arm motion straight forward or straight back (the swimmer's pull, arms held straight behind the hips);
- the head's nod;
- the arm's roll.

**From the side and the front (other players):**
- the pitch, the forward curl at the bottom of the stroke and the trailing legs all read well;
- the frontal-plane stroke reads as arms going up and down in front of or behind the body.

**The lesson for the plan.** The stroke should run mainly in the frontal plane: up and out, down and out. It should get
only as much forward-back component (the curl, the sweep back) as the side view needs. That gives both cameras
something.

---

## 9. Mapping the principles onto the Wingbeat's frames (my suggestion for the plan, not research)

These beats are my suggestion. Their numbers are starting values for the plan writer to accept, change or reject. Each
beat says which principles and references it comes from.

| Beat | Frames | Path at that time | Silhouette from behind |
|---|---|---|---|
| A, the coil | 0-4 | on the floor | tall Y, outline dropping |
| B, the beat and push | 4-12 | set-off at 6; climbing at +14, 90 → 73 studs/s | widest T at f6-7, collapsing to a wide A |
| C, the tail and the dart | 12-18 | climbing at +13 → +10, 73 → 58 | a low wide A, legs trailing |
| D, the rise into the spread | 18-30 | climbing → level at 27; 58 → 37 | the A re-opening to a T or shallow V |
| E, the hang turning into the fall | 30-40/46 | -5 → -27 degrees; 37 → 27 | a wide cross tipping forward |
| F, the arrival | 40-46/47 | -27 → -39; lands at 46-47 (floor) | the arms lowering, legs coming under |

**Beat A, the coil (frames 0-4).**
- **Fade-in.** Frames 0-2 are also the clip's 2-frame fade-in from whatever was playing.
- **Torso.** The chest pitches *forward* 15-25 degrees and the body sinks 0.3-0.5 studs (P1). The pro coils sink
  0.76-0.83 studs, but they had 15-24 frames.
- **Arms.** From the Dragon's high guard (hands at about 4.3 high, the arms already about 45 degrees above level and
  pointing forward), both arms rise and turn out to a tall V: about 50-65 degrees above level, out to the sides and a
  little behind the side plane (P1, eagle, Meteor Crash Start).
- **Shape.** No other move in the game opens both arms up and out before it goes (facts section 7), so this shape alone
  tells the Wingbeat apart from the first frames.
- **Legs.** The knees bend and the feet stay planted.
- **Head.** It stays level, eyes on the travel, so the neck tips up against the forward chest.
- **The short coil.** Four frames is far short of the eagle's ratio. That is forced by the 6-frame startup, and P4 and
  the vault's line 90 say what to keep instead.

**Beat B, the beat and the push (frames 4-12; the set-off is 6).**
- **Arms.** The snap (P3): from the V at frame 4, down through level at about frames 6-7, to about 45 degrees below
  level and swept a little back by frames 10-11, 80% of the stroke done (P4).
  - At frame 6-7 the outline is at its widest: a full T, about 5 studs fist to fist (facts section 6, R6 geometry).
  - The bottom of the stroke curls slightly forward as it passes the hips (swan and GPO cupping), then sweeps back.
- **Legs.** Both legs extend from frame 4 or 5, and the feet leave at frame 6, about a quarter into the stroke (P2,
  eagle). The legs finish straight by frames 8-9, trailing behind the hips, with the knee slightly in front and the foot
  behind (owner's fall stills; memory "knee in front, foot behind").
- **Torso.** It unrolls out of the coil and is thrown forward past its travel pose to about 50-55 by frames 8-10 (P5,
  P11). That is the redcube and Meteor territory (55-57 in section 3.6) and below the Jet Dash's 67.
- **Bob.** The torso lifts slightly relative to the path on the downstroke (P9).
- **Where the oomph is:** here, as the snap, the leg push and the throw of the chest on the same frames as the fastest
  change of pace (frames 6-9).

**Beat C, the tail and the dart (frames 12-18).**
- **Arms.** The stroke's last 20% spreads over this tail (P4). The arms drift on to about 50-60 degrees below level,
  still well outside the body's sides: the low wide "A", like Marco's hold and the GPO dart.
- **Torso.** It settles back from the throw toward about 45 (P5's settle).
- **Legs.** Together and trailing, with a slight scissor: one foot higher (owner's fall stills).
- **Length.** This is the shortest held shape: about 6 frames, like Marco's 7-8. The Jet Dash failed for holding its
  tipped shape for 22 frames.

**Beat D, the rise into the spread (frames 18-30; the top of the arc is 27).**
- **Arms.** The slow upstroke (P3, about 4 times the snap; Marco about 16 frames, GPO 15). The arms rise out to the
  sides from the low A to a T, or a shallow V at about 10-20 degrees above level, arriving at about frames 28-30, at
  the top of the arc.
- **Roll.** The arms roll edge-on on the way up, for the future feathers (P12).
- **Bob.** The body dips slightly against the path while the arms rise (P9).
- **Torso.** It eases from about 45 toward 20-30 as the path levels: the body "hangs" at the top of the arc (P8).
- **Head.** Looks forward and slightly down.

**Beat E, the hang turning into the fall (frames 30 to 40-46).**
- **Arms.** The spread is held alive: a slow drift and a small tremble, never a dead hold (P10). The arms lower slowly
  toward shoulder height.
- **Torso.** It pitches with the path into the descent (P8), from about 25 toward 40 as the path reaches -27 degrees
  at frame 40.
- **Legs.** They trail behind with the knee slightly in front and one foot higher.
- **The falling ending.** This beat's end is the owner's fall pose (P7), so it can serve as the falling ending without a
  new shape.
  - In the air, the flight ends at frames 47-51, and the plain-gravity fall then continues in this pose.
  - How the clip holds it there (no `fall` marker exists yet) is the plan's job (facts section 3).

**Beat F, the arrival (frames 40 to 46-47, a floor take-off only).**
- **Flare.** My reading, not studied in this session: birds flare before landing, pitching the body up and bringing
  the wings forward to brake. For the R6 that would mean:
  - the torso righting up to about 10-15;
  - the legs coming under the hips, never in front of the leg tops;
  - the arms lowering and coming slightly forward for balance.
- **The landing.** The vault's compression is 2-4 frames down and 4-8 frames recovery (Timing note, line 126).
- **What shows.** The flight ends at 46-47 at a flat speed of 25, and the clip fades over 12 frames from `free`. So
  only the start of any landing shows (facts section 8).
- **Before committing to a flare,** study real landing footage, which this study did not.

**The lean over the whole move, in one line:**
- about +1 (stance);
- 15-25 (coil);
- 50-55 thrown (frames 8-10);
- about 45 (frame 18);
- 20-30 at the top (frames 27-30);
- 40 diving (frame 40);
- 10-15 flaring (frame 46).

It crosses the Sprint's 36-40 band twice but never stays in it, and the arms are wide throughout, where the Sprint's
are forward and together (section 10).

---

## 10. Against the Sprint and the Shift dash (silhouette and timing)

The facts are from `wingbeat_facts.md` sections 6-7:
- **The Sprint:**
  - lean 36-40;
  - both fists forward and close together (span 0.95-1.29 studs, arms 29-35 degrees above level);
  - legs cycling;
  - a 0.533 s loop (0.30-0.51 s in play).
- **The Shift dash** has no clip of its own. It IS the Sprint at a faster stride (up to 1.8): a burst of about 0.2 s
  that never leaves the floor and never changes shape.

**How the Wingbeat, read through these references, differs.**

**Silhouette, beat by beat:**
- The coil is a tall Y with the arms overhead and out to the sides. No other move raises both arms up and out.
- The beat passes through a full T, about 5 studs across: four to five times the Sprint's span.
- The dart is a low wide A with the legs together and trailing, not cycling.
- The spread at the top re-opens to a T or shallow V while the body hangs 4 studs up.
- The fall is a wide cross tipping forward.
- From behind, the Sprint is a narrow bobbing column; the Wingbeat's arms leave the outline twice (the beat and the
  spread).

**Timing.**
- The Sprint and the Shift dash are cyclic: no pose is stronger than another.
- The Wingbeat has one extreme at the push (frames 6-10, the snap, the leg push and the thrown chest together). Its
  second shape, the spread, arrives slowly at the top of the arc (frames 27-30).
- Between them is a decay of 0.6 s, from 90 to 25 studs/s: one burst, then a slowly moving hang.

**Vertical.** The Wingbeat climbs 4 studs, hangs within half a stud of the top for 14 frames and dives at up to 42
degrees. The Sprint and the Shift dash never leave the floor.

**Legs.** Together and trailing with a slight scissor, never cycling.

**Against the Jet Dash (the sister move that failed).**
- The Jet Dash held a tipped body with its arms swept back near level for 22 frames.
- In the Wingbeat's dart (beat C) the arms sit lower and wider: an A outside the hips, not along the body.
- The dart lasts about 6 frames, not 22, and the shape changes again straight after.
- The lean peaks at 50-55, not 67.

---

## 11. Where plan v1 (`design/kits/ringout_mobility_anims_v1.md`, section 4) clashes with the references

1. **The set-off "chest arches back about 10 degrees."**
   - Every take-off reference compresses forward: the eagle 45, Meteor Crash Start 53, redcube 80-96, and the HBG dip.
   - The owner said "compressed before the leap".
   - A back arch is a jump-up anticipation, and the Wingbeat goes forward. The references support a forward coil.
2. **"Arms rise to about 30 degrees above level" by frame 6, then the downstroke on frames 6-12.**
   - The references load the wings to a tall V (eagle, HBG at the top, Meteor Crash overhead). The Dragon's guard
     already holds the arms about 45 degrees up, so 30 is a step *down*.
   - The eagle starts the stroke before the feet leave. Starting the downstroke at frame 6 puts the stroke after the
     set-off, and the burst of pace (frames 6-9) would happen before the arms have pushed anything.
3. **"Arms finish behind the hips, straight, palms back"** (the swimmer).
   - The butterfly's push past the hips is a forward-back motion that hides from the behind camera.
   - The FlameFlight clip shows how arms behind the body read: as nothing.
   - The references end the stroke low and *outside* the hips (Marco's A, the GPO wrap, the flight system's arms back
     and down at the sides).
4. **The rise (frames 12-20): "chest at 35, arms trailing behind and slightly out, legs together and trailing".**
   - The facts file already flags that this sits inside the Sprint's lean band and next to the Jet Dash's flight.
   - The references hold the low shape for only 6-8 frames (Marco, GPO) and then change it.
5. **The float (frames 20-34): "arms drift out and up about 15 degrees".**
   - The references re-open the wings fully: Deepwoken's T at 70-80 degrees from the body, Marco's shallow V, the
     birds' dihedral.
   - A 15-degree drift is too small to read as the second shape.
   - Plan v1's "two-thirds of a T" as the stroke's width could stand. In the references the glide is near a full T.
6. **The falling ending: "arms come in to the guard, legs tuck".**
   - The owner's own fall stills show arms out near shoulder height, feet behind and the knee in front.
   - The glide spread already is that pose (P7). Pulling the arms in to the guard throws away the shape the falling
     ending needs.
   - Also, by the facts file, whatever sits after `free` shows only while fading.
7. **Two feet or one leg at take-off.**
   - The birds, HBG and Deepwoken all launch off both legs together.
   - The redcube jump leads with one leg (legs differ by 106 degrees), as a human jump does.
   - The references support two feet at the push, then a slight scissor in the air (one foot higher, per the owner's
     fall stills).
8. **The startup is fixed at 6 frames (code).**
   - The real coil is about 1.2-1.35 times the downstroke, and pro coils run 15-24 frames. The clip cannot show a full
     coil.
   - The plan should say plainly that the coil is short by force and that the tail and the overlap carry the weight
     instead (P2, P4).

---

## 12. Questions for the plan (design choices, not requests for references)

1. **How far to throw the chest at the push.**
   - Options: about 50-55 (the redcube and Meteor territory), or flatter, toward the eagle's and GPO's near-horizontal
     dart (70-80)?
   - My suggestion: 50-55. A flatter body comes close to the Jet Dash, and an R6 lying flat reads as a Superman pose.
2. **The spread at the top.**
   - Options: a full T (Deepwoken), or a shallow V 10-20 degrees above level (Marco, the birds' dihedral)?
   - My suggestion: the shallow V. It reads as wings, and it has room to lower to the owner's shoulder-height fall pose.
3. **No second flap.**
   - The agreed design is one big beat. Deepwoken's glide has a second flap, and the vault's flap model ends bursts
     mid-downstroke with the wings level.
   - I do not suggest a second flap, only the glide's drift and tremble.
4. **A landing flare.** It is not researched with footage here. If the plan wants one, study bird landings first.

---

## 13. What I could not check

- **Slow-down factors.** The real slow-down factors of the eagle and swan films are unknown. Their real-time lengths
  are estimates (section 6.1); only the ratios are solid.
- **Angles from pictures.** Every angle read from video frames (arms "about 30 degrees out", the eagle's "about 45
  degrees") is judged by eye. The vault warns these are often 40-55 degrees off. The phase timings (frame counts) are
  solid; the angles are rough shapes.
- **The butterfly.** The video's joint angles were too coarse at 360p, so only the phase order is used.
- **Other games.** I found no Type Soul or JJS wing-beat footage, and TSB has no wing move. The searches were short, so
  absence is not proven.
- **Landings.** No bird landing footage was studied (the flare in beat F is my reading).
- **The checks on the bake.** `mine.py` was not run, and no Wingbeat clip exists for it or `bodystats.py` to check.
  `bodystats.py` was run on the bank clips only (section 3.6).
- **Behind-camera reads.** These come from geometry and from one behind-camera Roblox video (`i-1Dhyp9yLM`), not from
  our own game camera. The final check is a real-speed film from the game camera (memory "Films at real speed").
- **Frame counts that are one person's count.** The HBG and GPO counts come from one take each, read on sheets at 30
  and 28 fps. They may be off by one video frame (2 clip frames).

---

## 14. Sources, sheets and how to make them again

**Scratch folder:** `C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\plans_v2\wingbeat\`

**Videos.** Downloaded with `%USERPROFILE%\.claude\tools\yt.ps1 -Url <url>` into
`%TEMP%\claude-yt\<id>\video_lowres.mp4`.

**Sheets.** Made with the ffmpeg that yt-dlp installed:
`%LOCALAPPDATA%\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-127043-g5a54fcf75e-win64-gpl\bin\ffmpeg.exe`.
The pattern:

```
ffmpeg -hide_banner -loglevel error -y -ss <start s> -t <length s> -i <video_lowres.mp4> \
       -vf "fps=<rate>,crop=<w>:<h>:<x>:<y>,scale=<cell width>:-2,tile=<cols>x<rows>" -frames:v 1 <sheet.jpg>
```

For example, the HBG take-off:
`-ss 55.7 -t 0.8 -vf "fps=30,crop=480:300:187:60,scale=320:-2,tile=6x4"`.

| Sheet | Video id | Start, length (s) | Rate | What it shows |
|---|---|---|---|---|
| `wa_sheet_006-054.jpg`, `wa_sheet_054-102.jpg`, `wa_sheet_102-150.jpg` | uD8VGwMVEv8 | 6+48, 54+48, 102+48 | 1 fps | the whole showcase, to find moments |
| `wa_dash_325_10fps.jpg` | uD8VGwMVEv8 | 32.5, 4.8 | 10 | the DASH |
| `wa_dashtakeoff_326_30fps.jpg` | uD8VGwMVEv8 | 32.6, 0.8 | 30 | the dash rise, frame by frame |
| `wa_passive_545_10fps.jpg`, `wa_passive_593_10fps.jpg` | uD8VGwMVEv8 | 54.5, 4.8 / 59.3, 4.8 | 10 | the passive take-off and hover |
| `wa_takeoff_557_30fps.jpg` | uD8VGwMVEv8 | 55.7, 0.8 | 30 | **the take-off, frame by frame (section 2.2)** |
| `gpo_sheet_000-060.jpg`, `gpo_sheet_060-120.jpg` | P9ktNEsr7b8 | 0+60, 60+60 | 1 | the whole showcase |
| `gpo_hybrid_610_10fps.jpg` | P9ktNEsr7b8 | 61.0, 4.8 | 10 | the hybrid form |
| `gpo_beat_622_28fps.jpg` | P9ktNEsr7b8 | 62.2, 0.86 | 28 | **one beat, frame by frame** |
| `gpo_flyoff_634_28fps.jpg` | P9ktNEsr7b8 | 63.4, 0.86 | 28 | **the fly-off, frame by frame** |
| `marco_sheet_000-075.jpg`, `marco_sheet_075-150.jpg` | G2lcjX-r0zM | 0+75, 75+75 | 1 | the whole clip |
| `marco_065_15fps.jpg` | G2lcjX-r0zM | 6.5, 3.2 | 15 | the hybrid beat |
| `marco_beat_081_30fps.jpg` | G2lcjX-r0zM | 8.1, 1.0 | 30 | **the snap, the hold and the rise** |
| `marco_526_15fps.jpg`, `marco_988_15fps.jpg` | G2lcjX-r0zM | 52.6, 3.2 / 98.8, 3.2 | 15 | flight; Crane Talons |
| `eagleJW_1fps.jpg` | FA7tylomWQg | whole | 1 | overview |
| `eagleJW_000_15fps.jpg` | FA7tylomWQg | 0, 2.4 | 15 | **the coil and the downstroke** |
| `eagleJW_130_30fps.jpg` | FA7tylomWQg | 1.3, 1.2 | 30 | the feet leaving |
| `eagleJW_230_6fps.jpg` | FA7tylomWQg | 2.3, 4.0 | 6 | the climbing cycles |
| `epic_halffps.jpg` | thEkFMaB5CA | whole | 0.5 | overview, nothing new |
| `swan_sheet_1fps.jpg` | 7mjTcRQUfqg | whole | 1 | overview (aliased) |
| `swan_26_4fps.jpg` | 7mjTcRQUfqg | 26, 12 | 4 | cycles |
| `swan_267_30fps.jpg` | 7mjTcRQUfqg | 26.7, 1.2 | 30 | **one cycle, frame by frame** |
| `fly_sheet_2fps.jpg` | o1cwH4EDlsY | whole | 2 | butterfly overview |
| `fly_quarter_220_5fps.jpg` | o1cwH4EDlsY | 22.0, 8.0 | 5 | butterfly phases |
| `dw_star_1fps.jpg` | wlt0pNtJ8IA | whole | 1 | overview |
| `dw_star_490_15fps.jpg` | wlt0pNtJ8IA | 49.0, 3.2 | 15 | **the leap and the T glide** |
| `dw_phoenix_1fps.jpg` | kYjqU10XZig | whole | 1 | too cluttered |
| `flight_i-1Dhyp9yLM_1fps.jpg` | i-1Dhyp9yLM | whole | 1 | overview |
| `flight_i1D_010_15fps.jpg` | i-1Dhyp9yLM | 1.0, 2.4 | 15 | **the take-off from behind** |
| `flight_ee6m4QLmH9g_1fps.jpg` | ee6m4QLmH9g | whole | 1 | too small |

**The bank measurements**, both scripts in the scratch folder, run with Blender 5.2's Python using `-I`:
- `measure_bank.py <repo root> <name filter> [step]`: per-frame torso travel, lean, arm and leg sweep.
- `pick_clips.py <repo root> <out json>`: copies redcube, Meteor Crash Start, sky thing and FlameFlight into
  `bank_pick.json`.
- Then, from `study/masterclass`: `python tools/bodystats.py <bank_pick.json>` gives the table in section 3.6.

**Vault notes used** (paths inside the vault):
- `63 VFX Creation/VFX Reference Library.md`: "Find by need" lines 20-66; "References filed elsewhere" lines 68-77;
  lines 42, 43, 51 and 132.
- `08 Animation/03 Authoring/Pro Motion Measured - The Stroke, Follow-Through and Real Easing.md`: lines 10-11, 31,
  80, 90.
- `08 Animation/03 Authoring/Timing Spacing and Frame Charts.md`: "Dash" line 123; jump and landing line 126.
- `08 Animation/04 Procedural/Flight Flocks and Path Animation.md`: "Wings: flap bursts and glides", lines 162-190.
- `08 Animation/03 Authoring/Animating Creatures and Monsters.md`: "Flyers", lines 89-93.
- `08 Animation/03 Authoring/Toolbox Animations Study - 254 Clips From the Owner's Inventory.md`: the bank's contents.
- `56 Field Notes/Ability Kits That Feel the Same - One Machine, Different Numbers.md`: the Jet Dash lessons, lines
  60-75.
- `56 Field Notes/Robotic Animation - Act the Character, Do Not Tune the Path.md`: line 75, the redcube rocket jump
  reused for Thunder Fall.

**Project memories followed:**
- references are examples to learn from;
- find references myself;
- learn R6 principles, do not copy clips;
- knee in front, foot behind;
- whole body moves as one;
- movement realistic, curved, never linear;
- R6 aesthetics over anatomy;
- films at real speed;
- animate a person, not a path;
- the chest throws the arm;
- study motion by its data.

**Repository files read (none edited):**
- `design/kits/ringout_mobility_anims_v1.md` (sections 4 and 8);
- `design/kits/plans_v2/research/wingbeat_facts.md`;
- `src/shared/Config/CombatConfig.luau` (Wingbeat);
- `src/shared/Core/QShape.luau`;
- `src/shared/Config/AnimClips.luau`;
- `src/shared/Config/AnimClipsKitStyles.luau`;
- `src/client/Controllers/AnimController.luau`;
- `study/masterclass/tools/bodystats.py`.
