# How the camera handles a heavy hit: two JoJo clips, frame by frame

Sources (video only, 480p, already downloaded):
- Clip 1: `IB0EXAeJWms` (Stardust Crusaders, Jotaro vs DIO, 117 s, 29.97 fps)
- Clip 2: `u958uAPB1wM` (Diamond is Unbreakable, Jotaro vs Kira, 66 s, 30 fps)

Sheets are in `C:\Users\spicy\AppData\Local\Temp\claude-yt\<id>\sheets\`. Overviews were made at 2 fps (`ov_*`),
the hits at 12 fps (`m12_*`, plus `m10_flurry_38.4`, `m4_fall_58.5` in clip 2) and every frame (`f30_*`).

Precision: times read from 30 fps sheets are exact to one frame (about 0.033 s). Times read only from 12 fps
sheets are good to about +-0.08 s, and are marked "about". Times from 2 fps sheets are good to +-0.5 s and are
marked "approx". Frame counts are at the clip's own rate. Heights are rough fractions of frame height judged by eye.

What cannot be told from frames: sound, whether a re-frame is a cut or a very fast camera move when only one
frame differs, and in some shots whether the drawn image moves because the camera moves or because the
background is a slid painting. Where this matters it is said.

---

## Clip 1: Stardust Crusaders, Jotaro breaks DIO's skull (29.97 fps)

Overview of the clip (2 fps): 0-68 s is the lead-up (DIO checks if Jotaro is dead, Jotaro on the ground with
knives in him, his heart held still). 68-72 s the heart restarts. 72-80 s DIO swings a road sign down.
80-89 s Star Platinum catches him: two-shots of the two faces. Two heavy single blows follow:

- **Hit A, about 91.2 s**: Star Platinum's fist into DIO's head while DIO cries "The World!". It puts him down.
- **Hit B, 100.5-107.8 s**: the skull break and the blow that sends DIO flying into the street. This is the
  heaviest hit in the clip and the one the title refers to.

### Hit A beat table (contact 91.225 s)

| # | Start - end (s) | Length | In frame (fill of frame height) | Camera position | Camera action | Bodies | Effects |
|---|---|---|---|---|---|---|---|
| 1 | approx 86.9 - 87.29 | about 0.35 s, ~11 f | Star Platinum's green arm, huge, blurred | close, side | a whip of the arm past the lens (smear, nothing readable) | arm swings | smear, speed lines |
| 2 | about 87.33 - 89.38 | 2.05 s, ~61 f | Two-shot: SP's cocked fist huge in left foreground, SP face centre, DIO's profile right. Heads fill ~100 % | in front and slightly to the side, at head height | locked; image barely changes (limited animation, small shimmer) | SP holds the fist back by DIO's head; both shout ("Stop time!") | streaks of light across the frame, fire behind |
| 3 | about 89.42 - 89.58 | 0.17 s, ~5 f | same picture, DIO's side bleaching to white | same | locked | none | white-out spreading over DIO |
| 4 | about 89.67 - 90.25 | 0.58 s, ~18 f | DIO's face, ~90 %, in **inverted colours** (purple/white negative) | in front | push in with growing radial zoom blur | DIO shouts "The World!" | colour inversion, zoom blur |
| 5 | about 90.33 - 90.99 | 0.67 s, ~20 f | DIO's face ~80 %, tilted; SP's green arm entering from the right foreground | in front, close | small drift | the fist closes in from the right | fire, light streaks |
| 6 | 91.024 - 91.191 | 0.20 s, 6 f | DIO's eye: ~40 % for 4 frames, then a **snap closer** at 91.158 (eye ~60 %) for 2 frames | in front, very close | two-step snap push (no inbetweens) | DIO's eye widens | none |
| 7 | **91.225 - 92.125** | 0.93 s, 28 f | DIO's head fills the frame, tilted ~30 deg; SP's fist and forearm drive in from upper right | in front, at the head | **shake**: the frame jumps a little most frames; white smear frames at 91.89-92.0 | head pushed and crushed; it stays in frame | blood spray, flying flecks, light streaks, fire |
| 8 | 92.159 - approx 96.4 | about 4.25 s | Back of DIO's head on the ground; hair fills the frame, blood on the ground | low, behind his head, at ground level | almost still to about 94.4, then (approx 94.5 - 96.4) a tilt/focus shift that reveals Jotaro standing small in the background | DIO lies still | blurred foreground, blood |
| 9 | approx 96.5 - 100.42 | about 3.9 s | Jotaro chest up | in front | locked | Jotaro speaks | none |

Numbers:

- **a. Wind-up**: the fist is shown cocked from about 87.33 s; contact at 91.225 s: **about 3.9 s (117 frames)**.
  The camera spends it as: 2.05 s locked two-shot of the cocked fist, a 0.17 s white-out, 0.58 s negative-colour
  push on the victim's face, 0.67 s close on the face as the fist enters, then 0.2 s on the eye with a two-step
  snap push. In other words the shots get **tighter and shorter** toward contact (2.05 s, 0.58, 0.67, 0.2).
- **b. Contact**: 91.225 s (frame 2734). Contact is **shown**, but entered by a hard cut: there is no frame of
  the fist travelling the last distance. The first frame of shot 7 already has the fist in the head and blood in
  the air.
- **c. Sink-in**: 91.225 to the cut at 92.159 = **0.93 s (28 frames)**, one shot, no cuts inside. The picture
  is not frozen: debris and blood keep moving, the camera shakes, and two white smear frames come near the end
  (about 91.89-92.0). DIO's head does not leave the frame; it is driven and twisted but never seen moving away.
- **d. Release**: a hard cut, not to a flight but to the **aftermath**: the back of his head on the ground
  (92.159). The shot is as tight as the contact shot (hair fills the frame). The camera stays on the victim, low.
- **e. After**: the ground shot holds about 4.25 s, the first ~2.2 s almost still, then a slow reveal of Jotaro
  in the background.

### Hit B beat table (skull break, first contact about 100.46 s, launch 107.774 s)

| # | Start - end (s) | Length | In frame (fill) | Camera position | Camera action | Bodies | Effects |
|---|---|---|---|---|---|---|---|
| 1 | approx 96.5 - 100.42 | about 3.9 s | Jotaro chest up ("I'm still going to blow your head off") | in front | locked | talks | none |
| 2 | about 100.46 - 101.92 | about 1.5 s, ~44 f | **X-ray** of DIO's skull, ~90 %, in teal; SP's knuckles (blue) on top of it | side, close | locked; diagonal speed lines in the left border | the knuckles press in, cracks spread, chips fly from the top of the skull | x-ray colour, cracks, sparkle debris |
| 3 | about 102.0 - 104.37 | about 2.4 s, ~71 f | Two-shot: DIO's head (left, ~50 %, thrown back, mouth open), SP's head and shoulder (right) | in front, slightly low | **slow drift**: DIO's head creeps left/down across the shot | DIO: "Wh-what? It can't be..."; SP pushes | light streaks, fire |
| 4 | about 104.42 - 104.67 | about 0.3 s | same two-shot, closer, different angle | in front | a jump re-frame (cut or snap move, cannot tell) | DIO pushed further | same |
| 5 | about 104.75 - 105.372 | about 0.6 s, ~19 f | closer two-shot: DIO's face left ~70 %, SP's face right | in front | small drift; DIO's head moves left by about 1/10 of the frame | DIO's head is being shoved | streaks |
| 6 | 105.405 - 105.505 | 0.13 s, 4 f | SP's eye ECU, with a blood streak | in front | locked | none | blood streak |
| 7 | 105.539 - 106.373 | 0.83 s, 25 f | DIO's face, ~60 %, **crushed sideways** under the fist; SP waist-up right | in front | first 4 frames are smeared double images (105.539-105.639), then a slight widening at 105.672 and a drift | DIO's face deforms; SP follows through | multiple-exposure smear, light streaks |
| 8 | 106.406 | 0.03 s, **1 f** | SP's fist knuckles, extreme close | in front | - | - | - |
| 9 | 106.44 - 107.741 | 1.30 s, 39 f | DIO's head **bursting** (blood mist from it), SP with fist pulled back; both waist-up, DIO ~70 % | side | locked; dark jagged vignette ring around the picture | DIO's body hangs in place while the blood mist grows | blood mist, embers, flame vignette |
| 10 | **107.774 - 109.009** | 1.24 s, 37 f | DIO's **whole body**, ~70 % of the height, diagonal, wrapped in a yellow flame trail | beside him, travelling with him | **tracking**: he stays in the same place in the frame, the background is streaming speed lines | flying away, limbs trailing | flame trail, speed lines |
| 11 | 109.042 - about 113.2 | about 4.2 s | **Wide street**, empty for 5 frames (109.042-109.176); DIO enters top right as a comet streak at 109.209 (~10 % height), hits the ground at 109.343 | far, at street level | locked for the landing; from about 110.75 the shot moves until Jotaro's back is in the lower right against the building (tilt/truck or dissolve, cannot tell) | DIO lands far away; dust fills the whole frame by about 110.25 | sparks 109.38-109.41, dust cloud, debris |
| 12 | about 113.25 - 116.9 | about 3.7 s | Jotaro full body | in front, wide | locked | stands ("Finally, I was able to bash his head in.") | none |

Numbers:

- **a. Wind-up**: no separate wind-up is drawn for this blow. The last thing before first contact is a 3.9 s
  locked chest-up of Jotaro speaking his line. From then on every shot is contact.
- **b. Contact**: first shown at about 100.46 s (frame ~3011) **inside an x-ray**: the contact is not shown on the
  skin but as knuckles cracking the skull. The final, crushing push is shown directly at 105.539 s, entered by a
  4-frame eye insert and drawn as smeared double images.
- **c. Sink-in**: from first contact (about 100.46) to the launch cut (107.774) = **about 7.3 s (about 219 frames)**.
  From the crush (105.539) to the launch = 2.24 s (67 frames). What fills it:
  x-ray 1.5 s; slow drifting two-shots 3.4 s in three pieces (2.4 s, 0.3 s, 0.6 s); SP eye insert 0.13 s (4 f);
  crush shot 0.83 s (25 f); fist insert 1 frame; head-burst hold 1.30 s (39 f). The picture is never truly frozen
  but it is close to still in shots 3 and 9 (limited animation, only the push or the blood mist changes).
  The victim stays pinned in place the whole time: he is pushed, deformed and bleeds, but does not travel until
  107.774.
- **d. Release**: a **hard cut** to a tracking shot of the flight. The victim goes from about 50-70 % of the height
  (head only) in the contact shots to his whole body at about 70 % (the camera pulls back by roughly a head-to-body
  ratio and travels with him). Then a second hard cut to a locked **wide** where he is only ~10 % of the height and
  crashes into the street: the camera does not follow him there, it waits for him.
- **e. After**: from the crash (109.343) the dust and the over-shoulder of Jotaro hold about 3.9 s, then the
  closing full-body shot of Jotaro holds about 3.7 s to the end of the clip: **about 7.6 s of aftermath**.

---

## Clip 2: Diamond is Unbreakable, Jotaro beats Kira (30 fps)

Overview (2 fps): 0-8 s Kira's attack and Jotaro stopping time ("Star Platinum! The World!"), 8-23 s frozen
shots and Jotaro speaking, 24-31 s Star Platinum's first punch inside stopped time, 31-38 s Jotaro sees his
friends (faded overlays), 38-45 s the flurry, 45-49 s Star Platinum walks off and Jotaro says
"Time has begun to move again", 49-54 s every blow lands at once and Kira flies, 54-59 s bystanders,
59-62 s a body falls flat (seen from above), 62.5-66 s the aftermath (ambulance, fire truck, crowd).

- **Hit A, 28.33 s**: the first single punch inside stopped time (fist against Kira's gloved hand). It has a clear
  wind-up but no knockback because time is stopped, so it is measured briefly.
- **Hit B, 45.133 s**: the last blow of the flurry, whose force is only released at 49.27 s when time resumes,
  and which throws Kira at 52.27 s. This is the heavy hit of the clip.

### Hit A (measured at 12 fps, +-0.08 s)

| # | Start - end (s) | Length | In frame | Camera position | Camera action | Effects |
|---|---|---|---|---|---|---|
| 1 | about 24.33 - 25.17 | 0.85 s | SP waist-up | in front | locked | dark sky |
| 2 | about 25.25 - 25.92 | 0.67 s | SP grows from waist-up to face filling the frame | in front | **push in** | none |
| 3 | about 26.0 - 26.17 | 0.25 s | SP's eye, ECU | in front | locked | none |
| 4 | about 26.25 - 26.42 | 0.25 s | SP's chest and scarf, ECU | in front | a slide down | none |
| 5 | about 26.5 - 26.58 | 0.17 s | SP's head and shoulder, low angle | low | locked | radial lines start |
| 6 | about 26.67 - 27.92 | 1.3 s | SP whole upper body at the right, ~60 %, fist pulled far back | in front, slightly low | **pulls out** over the first ~0.5 s, then locked | white radial speed-line burst behind |
| 7 | about 28.0 - 28.25 | 0.33 s | fist foreshortened toward the lens, then the green arm filling the frame | in front | locked | smear |
| 8 | about 28.33 - 28.58 | 0.33 s | fist against Kira's hand, ~100 % | side | locked, shards burst | ice-like shards |
| 9 | about 28.67 - 28.75 | 0.17 s | blurred smear of arm | - | whip | blur |
| 10 | about 28.83 - 30.9 | 2.1 s | wide frozen tableau: Kira, SP mid-punch (~1/3 height), Jotaro, others | side, wide | locked; nothing moves | everyone outlined in white (stopped time) |

Wind-up from the push-in (25.25) to contact (28.33): about 3.1 s; from the pulled-back fist (26.67): about 1.7 s.
Contact is shown (a hard cut in to it). There is no sink-in in the usual sense: the release is a whip to a
**locked wide frozen tableau** held about 2.1 s.

### Hit B beat table (final blow 45.133 s, release 49.267 s, launch 52.267 s)

| # | Start - end (s) | Length | In frame (fill) | Camera position | Camera action | Bodies | Effects |
|---|---|---|---|---|---|---|---|
| 1 | about 38.4 - 39.05 | 0.65 s | Jotaro's head and shoulders, profile | side | locked | turns to look | horizontal light bars sweep across (time stopping) |
| 2 | about 39.1 - 40.1 | 1.0 s | SP's face (39.2-39.4), then SP's arm whipping past (39.5-40.1) | side, close | whip / smear | SP lunges | horizontal colour streaks |
| 3 | about 40.2 - 42.2 | 2.0 s | SP frontal, waist-up, ~100 % | in front, at the victim's place | **shake**, constant | the flurry: many fists | radial lines, ring smears, sparks |
| 4 | **about 42.3 - 47.17** | 4.87 s | **Over Kira's shoulder from behind**: Kira's dark back fills ~60 % on the left; SP in the middle distance, ~50 % | behind the victim | **locked** (Kira's silhouette never moves) | flurry 42.3-45.1; final blow 45.133; from 45.27 SP stands, from about 46.0 turns and walks off, back turned by 46.17 | shockwave rings, light streaks; **white burst 45.133-45.233 (4 f)**; everything else frozen |
| 5 | 47.25 - 49.233 | 2.0 s, 60 f | Jotaro's face, ~100 % (hat brim to chin) | in front | locked | "Time has begun to move again." | yellow aura edge |
| 6 | 49.267 - 49.87 | 0.6 s, 18 f | Kira's arm and torso close up, ~100 % | in front | locked, then a snap closer at about 49.77 | frozen | **grey (no colour) 49.27-49.53; colour floods in 49.57-49.73** |
| 7 | 49.90 - 50.50 | 0.6 s, 18 f | same, covered by dark red blood spikes | in front | locked | the body erupts | blood bursts in pulses: big 49.97-50.07, medium 50.10-50.30, small 50.33-50.40, big again 50.43-50.50 |
| 8 | 50.533 - 50.633 | 0.13 s, 4 f | Kira and Killer Queen standing, ~100 % (knees up) | in front, slightly low | locked | standing | spark at Killer Queen's hand (50.60) |
| 9 | 50.667 - 50.933 | 0.30 s, 9 f | white-gold explosion over Killer Queen | in front | **shake** | hit all over | burst, shockwave rings, "Crush" sound-effect lettering |
| 10 | 50.967 - 52.233 | 1.27 s, 38 f | Killer Queen covered in fist dents, Kira behind; ~100 % | in front | locked, near-still hold | dented, bleeding | big painted katakana sound effects framing the picture |
| 11 | **52.267 - 53.70** | 1.43 s, 43 f | **Wide, low**: Kira small (~35 %) at the bottom centre; by 53.17 he fills the frame width | low, in front | **tilts up and pushes in, following him** | 52.33-52.43 a white shockwave ring at his chest; lifts off about 52.67; turns over in the air, drawn on 2s and 3s | blood streamers, shockwave ring |
| 12 | 53.75 - 54.79 | 1.03 s, 31 f | Kira's face upside down, ~100 % | close, travelling with him | locked on him; streaks in the background | eyes wide, mouth open | blood, motion streaks |
| 13 | 54.83 - about 57.4 | about 2.6 s | Josuke and Okuyasu, waist-up | in front | locked | "He did it!" | none |
| 14 | about 57.5 - 58.9 | about 1.4 s | four faces | in front | locked | react | speed-line panels |
| 15 | about 59.0 - 62.2 | about 3.2 s | a body in a white suit, seen straight from above, falling flat onto its back | straight above | locked or slow descent (cannot tell) | lands spread-eagled about 60.75 | blood, dark textured ground |
| 16 | about 62.25 - 66 | about 3.7 s | dissolve to the aftermath: body in the foreground, ambulance, fire truck (62.5-63.4), then a wider crowd shot (63.5-66) | ground level, wide | locked | crowd stands | none |

Note on shot 15: Kira wears a dark suit in shots 11-12; the body in shot 15 is in white. Whose body it is cannot
be told from these frames.

Numbers:

- **a. Wind-up**: this blow has no wind-up of its own; it closes a flurry. From SP's lunge (about 39.1) to the
  final blow (45.133) is **about 6.0 s**; the flurry proper (40.2-45.1) is about 4.9 s. The camera first shakes in
  front of SP (2.0 s), then sits **locked behind the victim** for the rest (about 2.8 s of flurry).
- **b. Contact**: 45.133 s (frame 1354). It is **hidden by a white burst** of 4 frames (45.133-45.233); the
  following frames show SP already standing upright.
- **c. Sink-in**: from the final blow (45.133) to the cut into the flight (52.267) = **7.13 s (214 frames)**; to
  the moment Kira visibly lifts off (about 52.67) about 7.5 s. Inside it:
  - 2.03 s of the same locked over-the-shoulder shot after the blow, in which the victim is frozen and the
    attacker turns his back and walks off;
  - one cut, 2.0 s on Jotaro's face for the line;
  - one cut, 1.23 s on the victim's body: grey and frozen for ~0.27 s, colour returns over ~0.17 s, then the
    blood eruption in four pulses (a snap re-frame at about 49.77);
  - one cut, 0.13 s (4 f) of the victim and his Stand standing whole;
  - one cut, 0.30 s explosion with camera shake;
  - one cut, 1.27 s near-still tableau of the dented Stand with big sound-effect lettering.
  So: **6 shots**. The picture is frozen for the first ~4.1 s as far as the victim is concerned (time stop), but
  the shots keep something moving (the attacker walking, colour coming back, blood pulsing).
- **d. Release**: a **hard cut** (52.267) from a tight tableau (~100 %) to a **wide, low shot** where the victim is
  ~35 % of the height: roughly a 3x pull-back. The camera then **follows the victim**, tilting up and pushing in
  until he fills the width at 53.17, then cuts to his upside-down face (1.03 s). The attacker is not shown again
  in the release.
- **e. After**: bystander reactions about 4.0 s, the fall seen from above about 3.2 s, the wide aftermath about
  3.7 s: **about 11 s** from the end of the flight to the end of the clip.

---

## Side-by-side summary

| | Clip 1 Hit A | Clip 1 Hit B | Clip 2 Hit B |
|---|---|---|---|
| Wind-up | about 3.9 s, shots shortening 2.05 / 0.58 / 0.67 / 0.20 s, tighter each time | none drawn; a 3.9 s locked line before | flurry about 4.9-6.0 s |
| Contact | shown, hard cut straight into it | first shown as an x-ray, then a 4-frame eye insert, then the crush on smeared frames | hidden by a 4-frame white burst |
| Sink-in | 0.93 s, 1 shot, shaking | about 7.3 s (2.24 s from the crush), 8 shots incl. 1-frame and 4-frame inserts | 7.13 s, 6 shots incl. a 4-frame insert |
| Release | hard cut to the victim already down, equally tight | hard cut to tracking flight (whole body ~70 %), then a locked wide where he is ~10 % | hard cut to a low wide (~35 %), camera tilts and pushes to follow |
| Aftermath | about 4.25 s | about 7.6 s | about 11 s |

---

## Observations a cutscene maker could copy

Measured (what the frames show):

1. **The two biggest hits both hold the victim in place for about 7 s between contact and flight** (clip 1
   100.46 -> 107.774; clip 2 45.133 -> 52.267). The small hit (clip 1 Hit A) holds only 0.93 s and never shows a
   flight. Length of the hold scales with how final the blow is.
2. **The hold is built from cuts, not from one frozen frame.** Clip 1 Hit B uses 8 shots, clip 2 Hit B 6 shots.
   Each one shows a different part of the damage: the inside (x-ray skull, 100.46-101.92), the faces
   (102.0-105.37), the attacker's eye (105.405, 4 f), the crush (105.539, 25 f), the fist (106.406, 1 f), the
   result (106.44-107.74, 1.30 s).
3. **Very short inserts mark the instant of force**: a 4-frame eye of the attacker right before the crush
   (105.405-105.505), a 1-frame fist after it (106.406), a 4-frame shot of the victim whole just before the
   explosion (50.533-50.633), a 4-frame white burst at contact (45.133-45.233), a 2-frame snap push on the eye
   just before contact (91.158-91.191).
4. **Contact is entered by a hard cut with no travel frames**: the first frame of the contact shot already has the
   fist buried (91.225, 105.539, 28.33).
5. **The camera shakes only at the blow itself or during a flurry** (91.225-92.125, 40.2-42.2, 50.667-50.933).
   The long holds around it are locked or drift slowly (102.0-104.37 drift; 42.3-47.17 locked; 106.44-107.74 locked).
6. **The release widens the shot sharply**: from a head filling 50-100 % of the frame to a whole body at about
   70 % (107.774) or 35 % (52.267). In clip 1 a second cut goes to a locked wide where the victim is ~10 % and
   flies into the frame (109.209) and lands 4 frames later (109.343).
7. **Flight shots are short, 1.2-1.4 s** (107.774-109.009, 52.267-53.70), and the camera travels with the victim:
   in clip 1 he stays fixed in frame against streaming speed lines; in clip 2 the camera tilts up and pushes in.
8. **Colour is used as a timing signal**: negative colours on the victim's face before Hit A (89.67-90.25),
   x-ray teal for the skull (100.46-101.92), grey stopped time flooding back to colour 0.3 s before the damage
   erupts (49.27-49.73).
9. **The aftermath is long, 4-11 s, and ends on wide or still shots**: the dust and the attacker from behind
   (109.343-113.2), the attacker full body (113.25-116.9), bystanders and a wide crowd (54.83-66).

Inferred (my reading, not measured):

- The feel of weight seems to come from the delay between contact and movement: the body is shown taking the
  force (pinned, deforming, bleeding) for several seconds, so when it finally moves the speed reads as huge
  by contrast. A game cutscene could copy this as "contact -> 4-6 short shots of the damage, victim pinned ->
  hard cut wide -> fast flight 1.2-1.4 s -> long still aftermath".
- Shooting the long hold from behind the victim (42.3-47.17) and letting the attacker turn away while the victim
  is still frozen tells the viewer the hit is already decided; that seems to add weight without any motion.
- The locked wide that waits for the victim to arrive (109.042, empty for 5 frames) seems to sell distance:
  the body crosses a whole street in 4 frames.
- Both clips are inside a time-stop story, which justifies the frozen victim. A cutscene without that excuse
  would probably need a shorter hold, or the hold filled with inserts and slow pushes as in clip 1 Hit B, where
  the victim is not frozen but pinned under the fist.
