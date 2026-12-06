# How the camera treats a heavy hit: two One Piece clips, frame by frame

Method: contact sheets made with `sheet.sh` from the two downloaded 480p clips (30 fps). Overviews at 2 fps, then 12 fps around each heavy hit, then every frame (30 fps) around the contact and the release. Times are clip seconds as stamped on the tiles. Where a boundary was read from a 12 fps sheet only it is good to about +/-0.08 s; boundaries read from 30 fps sheets are exact to the frame and are marked (f).

Sheets (all under `C:\Users\spicy\AppData\Local\Temp\claude-yt\<id>\sheets\`):
- Clip 1 (`IX2EfnTc_Eg`): `ov1_0..4` (2 fps), `h1_12_68`, `h1_12_71.5`, `h1_12_75`, `h1_12_78.5` (12 fps), `h1_30_724`, `h1_30_774` (30 fps), `h1_contact_zoom`, `h1_7690` (single frames).
- Clip 2 (`AfZmNBonIeI`): `ov2_0..6` (2 fps), `h2_12_90.5`, `h2_12_94`, `h2_12_97.5`, `h2_12_101`, `h2_12_104.5`, `h2_12_108` (12 fps), `h2_30_971`, `h2_30_995` (30 fps).

Limits: video only, no sound, so nothing here says where sound cues sit. 480p, so fine detail (exact fist-to-face distance on the contact frame) is sometimes unreadable; I say so where it matters. "Camera" means the virtual camera implied by the drawing; in 2D animation a push can be a redrawn, larger subject rather than a camera move, and I cannot always tell the two apart.

---

## Clip 1: Luffy punches Saint Charlos (99 s)

The clip is mostly build-up (Hachi lying shot, Charlos' gun, bystanders, Luffy walking up the aisle, 0-68 s). There is one heavy hit: the punch at about 73.0 s. Nothing else in the clip lands a blow. The clip ends with "To Be Continued" at 87.5 s and an end card from 89.5 s.

### Beat table

| # | Start - end (s) | Length | In frame, size | Camera position | Camera action | Bodies | Effects |
|---|---|---|---|---|---|---|---|
| 1 | 68.00 - 69.47 | 1.47 s, 44 f | Luffy, chest up to face; face grows from ~35 % to ~90 % of frame height | Front, eye level | Steady push in (subject grows every tile; by 69.0 the face fills the frame) | Luffy lifts his head into frame (68.0-68.4), then stares, still | None; dark blue stage light |
| 2 | 69.50 - 69.73 | 0.23 s, 7 f | Extreme close-up of one eye (Luffy's) | Front | Locked | Eyelid opens wide | None |
| 3 | 69.75 - 70.07 | 0.33 s, 10 f | Extreme close-up, Charlos' face (eyes, nose, snot) | Low, tilted (frame rolled) | Locked / tiny drift | Charlos looks down, frightened | Black side of frame |
| 4 | 70.08 - 70.80 | 0.73 s, 22 f | Feet only, at floor level; foot fills ~70 % height | Ground level, low | Locked | Luffy's sandal comes down and plants at 70.25 | None |
| 5 | 70.83 - 71.47 | 0.63 s, 19 f | Luffy waist up, ~85 % of height | Front three-quarter | Locked; small reframe at 71.42 | Fist cocked at hip, then arm draws back (71.42) | None |
| 6 | 71.50 - 72.87 | 1.37 s, 41 f | Face + raised fist close; at 72.42-72.50 the frame moves down the arm; then fist only, growing from ~40 % to ~75 % of the frame (72.50-72.87) | Front, just below | Holds on face 71.50-72.40, then a quick move down to the fist (72.42-72.50, read as a pan/tilt or a cut on movement, cannot tell), then the fist is thrust toward the lens | Gritted teeth; fist shoots forward at camera | None |
| 7 | 72.90 - 72.97 (f) | 0.10 s, **3 f** | Two-shot from the side: Charlos left, cropped (~100 % height), Luffy right, waist up (~75 %), arm out to Charlos' face | Side, eye level | Locked | Luffy's arm reaches Charlos' face. The point where fist meets face is hidden behind Charlos' head at 480p: contact itself cannot be read on these 3 frames | Colour, normal |
| 8 | 73.00 - 73.73 (f) | 0.77 s, 23 f | Same side two-shot as #7, now monochrome line art (black ink on white) | Side | Held composition; lines and smoke smears re-drawn every frame (boiling), small jitter | Fist buried in face, Charlos' face crumpled, Luffy leaning in. No travel | Monochrome impact frame, smoke smear trailing left, the whole picture white |
| 9 | 73.77 - 75.63 | 1.87 s, ~56 f | Extreme close-up: fist sunk into Charlos' cheek, face distorted, fills the frame | Side / slightly front | Near-locked; slight drift and line boil, no clear push | Face stays deformed around the fist; no travel | Monochrome, heavy horizontal speed lines streaming right to left |
| 10 | 75.67 - 76.87 (f) | 1.23 s, ~37 f | Luffy's face from below, gritted teeth, ~90 % height | Low, front | Locked with line boil; tiny drift | Luffy straining, still | Monochrome, diagonal speed lines |
| 11 | 76.90 - 76.97 (f) | 0.10 s, 3 f | Luffy's face, different angle, head turned up | Low | Locked | Still | Monochrome |
| 12 | 77.00 - 77.57 (f) | 0.60 s, 18 f | Both whole body: Charlos' bulk left, Luffy through him; Luffy ~75 % of height | Front-side, slightly low | Locked, slight jitter | Follow-through: Luffy's arm drives through, Charlos bent around the fist | Monochrome, diagonal speed lines lower left |
| 13 | 77.60 - 78.63 (f) | 1.07 s, 32 f | Colour returns. Charlos huge in the foreground (over 100 % of height, cropped) falling backward past the lens; Luffy behind, knees up, ~60 % of height, in follow-through | Low, front of Luffy | Locked on Luffy (he stays put); Charlos smears out of frame 77.87-78.03, his body tumbles back across the foreground 78.10-78.30 | Charlos flies away from Luffy toward and past the camera; Luffy holds his extended-arm pose the whole shot | Motion-blurred smear on Charlos; smoke clouds rise from the bottom 78.33-78.63 |
| 14 | 78.67 - 79.20 | 0.57 s, ~16 f | Wide: Luffy small at the bottom (~20 % height), Charlos tiny, upside down at the top | High-ish, from behind/side of Luffy, steep vertical framing | Locked | Charlos at the top of frame, then hidden by a smoke burst that grows at the top (78.75-79.17). Whether he is rising or landing cannot be told for sure; the smoke suggests he hit the stands | Diagonal speed lines over the whole frame, smoke clouds |
| 15 | 79.25 - ~82.9 | ~3.7 s | Floor-level: Luffy's two legs in the foreground (~100 % height), smoke in the background, small debris falling | Ground level, behind Luffy | Locked | Legs still | Smoke, falling flecks |
| 16 | ~83.0 - ~85.4 | ~2.4 s | Luffy upper body, arm still extended, smoke | Side front | Locked | Luffy breathing, arm lowering | Smoke drifts |
| 17 | ~85.5 - 87.4 | ~1.9 s | Luffy chest up, looking up | Low front | Background changes at ~86.0 (lattice appears): cut or move, not resolved at 2 fps | Still | None |

### Numbers

a. **Wind-up.** The fist is first shown cocked at 70.83 (shot 5); contact at 73.00. Wind-up = **2.17 s (65 f)**, inside a longer 5-s build that starts with the push in on Luffy's stare at 68.00. During the wind-up the camera is in close and cuts fast between pieces of the body: eye (0.23 s), victim's face (0.33 s), the planting foot (0.73 s), waist-up (0.63 s), face + fist (1.37 s). The only moves are the push in of shot 1 and the move down to the fist at 72.42-72.50, after which the fist is driven toward the lens (72.50-72.87). The last frames before contact (72.90-72.97, 3 f) are the first time both fighters are in one frame.

b. **Contact.** First frame where the fist is clearly in the face: **73.000** (frame 2190), the first monochrome frame. The 3 colour frames before it (72.90-72.97) show the arm reaching the face but the contact point is hidden. So the contact is "shown" only as the switch to the monochrome impact frame; there is no white flash frame.

c. **The sink-in.** From 73.00 to 77.60, when colour returns and Charlos first clearly moves away: **4.60 s (138 f)**. The whole sink-in is monochrome line art. The picture is never frozen: lines re-draw (boil) every frame and speed lines stream, but the bodies do not travel. Shots inside it:
   - 73.00-73.73, 0.77 s (23 f): side two-shot, fist in face.
   - 73.77-75.63, 1.87 s (~56 f): extreme close-up of the fist in the face.
   - 75.67-76.87, 1.23 s (~37 f): attacker's face from below.
   - 76.90-76.97, 0.10 s (3 f): attacker's face, another angle.
   - 77.00-77.57, 0.60 s (18 f): both whole body, follow-through.
   Five shots, four cuts; no push or shake that I could see beyond small jitter; no bystander shots inside it (all bystander reactions were placed before, 55-61 s).

d. **The release.** A hard cut (77.57 to 77.60) from the monochrome whole-body shot to a colour low-angle shot. The first knockback shot is not wider than the last contact shot: Luffy is about 60 % of the frame height (was about 75 % in shot 12), and the victim is closer to the lens than ever, cropped by the frame as he falls back past the camera. The camera **stays with the attacker**; the victim leaves the frame (77.87-78.03). The wide view comes one cut later (78.67), where Luffy is about 20 % of the frame height and the victim is a speck at the top.

e. **After.** The wide shot lasts only 0.57 s (78.67-79.20). The aftermath is held on the attacker instead: legs and smoke ~3.7 s (79.25-82.9), upper body ~2.4 s, face ~1.9 s, about **8 s** in all before the end title at 87.5.

---

## Clip 2: Luffy's Red Roc on Kaido (ep. 1015, 144 s)

Build-up 0-88 s (flashbacks, allies, Luffy's eyes). One heavy hit, Red Roc, landing between 97.67 and 100.47. Several things in this hit could each be called "the contact", so both readings are given below.

### Beat table

| # | Start - end (s) | Length | In frame, size | Camera position | Camera action | Bodies | Effects |
|---|---|---|---|---|---|---|---|
| 1 | ~88.0 - ~89.4 | ~1.4 s | Kaido face, then upper body with horns, ~90 % height | Front, low | Locked/drift | Kaido watching | Red light |
| 2 | ~89.5 - 90.62 | ~1.1 s | Luffy face/upper body close, glowing eyes | Front, tilted | Drift | Luffy starts "Gum-Gum..." | Pink rim light, chromatic edges |
| 3 | 90.67 - ~92.1 | ~1.4 s | Luffy whole torso from below, arm stretched back toward camera left, hand large in the foreground | Low, behind/side of the arm | Slow drift/rotation | Arm stretching back, open hand closing toward a fist | Red smoke, pink rim light |
| 4 | ~92.17 - 92.33 | ~0.2 s | Fist only, clenched | Close | Locked | Fist tightens | Glow lines |
| 5 | 92.42 - 92.67 | ~0.3 s | Luffy face close | Front, low | Small push | Flames lighting up beside his head | Fire flecks |
| 6 | 92.75 - ~94.1 | ~1.4 s | Smears: the arm launching; no readable bodies | n/a | Fast diagonal streaking (whip-like) | Arm firing | Speed smears, white streaks, flames |
| 7 | ~94.17 - 95.08 | ~0.9 s | Fire only: a flame ring (94.17), fire streams, a white flash frame (~94.92), red streaks | n/a | Fast travel | n/a | Fire, white flash ~0.08 s |
| 8 | 95.17 - 97.13 (f) | ~2.0 s | Wide: Luffy tiny (~15 % height) inside the giant fire bird | Side, tracking alongside | Travels with Luffy (he stays near centre while the fire streams) | Luffy flying with the bird | Fire bird, sparks; subtitle "...Red..." from ~96.3 |
| 9 | 97.17 - 97.63 (f) | ~0.5 s, 15 f | Fire close-ups, the bird's body streaming past; brighter pulse at 97.40-97.53 | n/a | Fast travel | n/a | Fire, glow pulses |
| 10 | 97.67 - 97.87 (f) | 0.23 s, **7 f** | Wide: Kaido small (~25-30 % height) at left, the fire bird crashing into him from the right | Side, a little high | Locked | Attack reaches Kaido; a burst of white spikes at 97.83 | Fire, spark burst |
| 11 | 97.90 - 98.93 (f) | ~1.03 s, ~31 f | Kaido's face, ~90 % at start, then the eye area fills the frame | Front-side | Steady push in (97.90 to 98.50); held 98.50-98.93 | Kaido's face strained; the eye narrows then opens wide | Pink-red Haki sparks appear (98.07); **colour drains to greyscale** on his face from 98.27-98.40 onward, sparks stay pink |
| 12 | 99.00 - 99.67 (f) | ~0.7 s, ~20 f | Luffy face close, shouting | Front, low, tilted | Slow drift/rotation | Luffy yells "...Roc!" | Embers, red smoke |
| 13 | 99.70 - 99.77 (f) | 0.10 s, **3 f** | Kaido's face front, ~90 % | Front | Locked | Eyes wide | Fire top right |
| 14 | 99.80 - 99.93 (f) | 0.17 s, **5 f** | Impact frames: 1 near-white frame (99.80), 1 negative line-art frame (99.83), 3 black-and-white line-art frames with pink orbs and lightning (99.87-99.93) | Front | n/a | Kaido's face as line art | Impact frame, white flash, colour inversion |
| 15 | 99.97 - 100.33 (f) | 0.40 s, **12 f** | Fist in Kaido's face, close: his head and the bandaged forearm fill the frame | Side-front | Shake: the image jitters frame to frame; small push | Kaido's head forced sideways/down by the fist | Fire, white sparks, glow |
| 16 | 100.37 - 100.43 (f) | 0.10 s, 3 f | Smear, no readable bodies | n/a | Fast downward travel | Kaido driven down | Fire smear |
| 17 | 100.47 - 102.93 (f) | ~2.47 s, ~74 f | Overhead: Kaido seen from above, driven into the ground; ~30 % of the frame | High, near top-down | Locked at first; image shake inside the fire | Kaido hits the ground at 100.53; a shockwave ring spreads 100.53-100.83; fire pillar rises | Shockwave ring, debris, fire column; colour shifts to pink and cyan glows 101.6-102.9 |
| 18 | 103.00 | 0.03 s, **1 f** | Black-and-white impact frame of the crater | Overhead | n/a | n/a | Impact frame |
| 19 | 103.08 - 103.25 | ~0.2 s | Fire debris streaks | n/a | Fast | n/a | Fire chunks |
| 20 | 103.33 - 106.42 | ~3.1 s | Kaido lying in the crater, ~50 % of the frame, a fire spiral rising above him | Front, slightly high | Slow push in (the fire spiral grows, 103.3-106.4) | Kaido flat, still | Fire spiral, embers; a white smoke wipe passes 104.50-104.75 |
| 21 | 106.50 - 107.25 | ~0.8 s | White blast sweeping diagonally over the crater | Same | Wipe | n/a | White flash/blast |
| 22 | 107.33 - 108.33 | ~1.0 s | Big Mom, bystander reaction, waist up | Front | Drift | Shocked face | Fire, white streaks |
| 23 | 108.42 - ~109.3 | ~0.9 s | Fire/smoke, a shape fading | n/a | Drift | n/a | Fire dissolving to smoke |
| 24 | ~109.3 - 111.4+ | ~2.1 s+ | Exterior wide: white explosion cloud over the island against blue sky, shards | Far wide | Slow drift | n/a | Cloud, crystal shards |
| 25 | ~112.0 - 114.5 | ~2.5 s | Luffy small on top of the rock, Kaido below | Wide | Locked | n/a | Blue lightning streaks |
| 26 | ~115.0 - 116.0 | ~1.0 s | Kaido lying, horn and hair, smoke | Wide-medium | Locked | Still | Smoke |

### Numbers

a. **Wind-up.** From "Gum-Gum..." at ~89.5 to the attack reaching Kaido at 97.67: **~8.2 s**. The arm draw (90.67-92.1) and fist clench (92.17-92.33) take ~1.7 s; the launch and flight (92.75-97.63) take ~4.9 s. The camera stays in close on Luffy (face, arm, fist) with slow drifts while he winds up, then switches to fast streaking smears for the launch, then a tracking wide shot of Luffy inside the fire bird (~2 s), then fast fire close-ups.

b. **Contact.** Two candidates:
   - **97.67** (frame 2930): the first frame where the attack meets Kaido, in a wide shot only 7 f long (97.67-97.87), with a spark burst at 97.83. Contact is shown, small, from a distance.
   - **99.97** (frame 2999): the first frame of the fist in Kaido's face in close-up, right after 5 impact frames (99.80-99.93). Here the contact moment itself is hidden behind the flash and the impact frames.
   The sequence reads as: the attack arrives (wide), then a long held "hit" built from close-ups, then the fist shown in the face, then the drive into the ground.

c. **The sink-in.** From 97.67 to Kaido's first clear movement away (the downward smear at 100.37, overhead slam at 100.47): **2.70 s (81 f)**. Measured from the impact frame at 99.80 instead: **0.57 s (17 f)**. The picture is never frozen. Inside it:
   - 97.67-97.87, 0.23 s (7 f): wide, attack hits, spark burst.
   - 97.90-98.93, ~1.03 s (~31 f): Kaido's face, push in to the eye, colour draining to grey with pink sparks. This is the clearest "sink-in" shot: the face holds while the colour drains.
   - 99.00-99.67, ~0.7 s (~20 f): attacker's face shouting the move's name, slow drift.
   - 99.70-99.77, 0.10 s (3 f): Kaido's face, front.
   - 99.80-99.93, 0.17 s (5 f): white frame, negative frame, line-art impact frames.
   - 99.97-100.33, 0.40 s (12 f): fist in his face, image shaking.
   Six shots, five cuts. The camera pushes in once (shot 11) and shakes in shot 15. Cutting goes between the victim's face and the attacker's face (no bystanders inside the sink-in; Big Mom's reaction comes 7 s later, at 107.33).

d. **The release.** Not one continuous shot: a 3-frame smear (100.37-100.43) carries the motion, then a cut to an overhead high wide shot (100.47) in which Kaido is about 30 % of the frame and is driven into the ground, with a shockwave ring. The first release shot is much wider than the contact shot (fist close-up to overhead wide). The camera follows **the victim**, not the attacker: Luffy is not readable in the overhead shot.

e. **After.** Fire column overhead to 102.93 (~2.5 s), a 1-frame impact frame (103.00), Kaido lying in the crater under a fire spiral ~3.1 s (103.33-106.42), white blast ~0.8 s, then bystander reaction (107.33), then a far exterior wide of the explosion cloud (~109.3-111.4+), then Luffy standing on the rock (~112-114.5) and Kaido lying (~115-116). From the slam to the first bystander shot is ~6.9 s held on the victim.

---

## What makes these hits feel heavy (for a cutscene maker)

Measured (from the frames):

1. **The sink-in is long, and longer than the wind-up's final strike.** Clip 1: 4.60 s from contact to the victim moving away (73.00-77.60) after a 2.17 s wind-up. Clip 2: 2.70 s from arrival to the slam (97.67-100.37), or 0.57 s if timed from the impact frame. In neither clip does the victim travel during it.
2. **The picture keeps moving while the bodies hold.** In both sink-ins nothing is frozen: line boil and streaming speed lines (clip 1, 73.00-77.57), a push in and a shake (clip 2, 97.90-98.50 and 99.97-100.33). The bodies stay put; the camera and effects carry the motion.
3. **Inside the sink-in the camera cuts between the victim's face and the attacker's face.** Clip 1: fist in face 1.87 s, then the attacker's face 1.23 s (73.77-76.87). Clip 2: victim's face 1.03 s, the attacker shouting 0.7 s, the victim again 0.1 s (97.90-99.77). Bystander reactions are kept out of the sink-in and placed before (clip 1) or well after (clip 2, 107.33).
4. **The colour changes for the length of the hit.** Clip 1 switches to black-and-white line art for the whole 4.6 s (73.00-77.57) and returns to colour on the release cut. Clip 2 drains the victim's face to grey (98.27-98.93) and inserts 5 line-art/negative frames (99.80-99.93) plus 1 more at 103.00.
5. **Very short "glimpse" shots sit at the key beats.** 3 f two-shot before contact (clip 1, 72.90-72.97); 7 f wide of the arrival (clip 2, 97.67-97.87); 3 f victim's face just before the impact frames (99.70-99.77); a 1 f impact frame at 103.00.
6. **The fist is driven at the lens just before contact.** Clip 1, 72.50-72.87: the fist grows from ~40 % to ~75 % of the frame in 11 frames, then cut.
7. **The release is a hard cut, and the shot size jumps.** Clip 1 cuts from monochrome to colour at 77.60 and the victim is thrown past the camera in the foreground while the attacker holds his pose. Clip 2 uses a 3 f smear (100.37-100.43), then cuts to an overhead wide with a shockwave ring (100.47-100.83).
8. **The aftermath holds longer than the knockback travel.** Clip 1: wide shot only 0.57 s, then ~8 s on the attacker standing in the smoke. Clip 2: ~2.5 s overhead slam, then ~3.1 s on the victim lying in the crater before any cutaway.

Inferred (my reading, not measured):

- Holding the victim's movement back until a single release cut seems to be what turns the hit into a "sink-in": the blow's force is shown as distortion of the face (clip 1, shot 9) and as colour loss (clip 2, shot 11) rather than as travel.
- Clip 1 keeps the camera with the attacker on release (he stands, the victim leaves); clip 2 follows the victim into the ground. The first puts the weight on the puncher's pose, the second on the destruction; both work, so the choice may come down to who the scene is about.
- The wind-up is built from body parts (eye, foot, fist) rather than a wide shot, so the first two-shot (clip 1, 3 f at 72.90) reads as a release of tension. That this is what gives it impact is my inference.
