# How the camera treats a heavy hit: One Punch Man S1, two clips, frame by frame

Method: contact sheets made with `sheet.sh` (each tile stamped with its time in seconds). Overview at 4 fps over each whole clip, then 12 fps over the hit, then every frame (29.97 fps for clip 1, 24.03 fps for clip 2) around the contact, the cuts and the release. Times are the stamps on the tiles; a cut "at t" means t is the first frame of the new shot. Frame counts are at the clip's own fps. Video is 360p, so small details (tiny figures, exact shake amplitude) are marked as uncertain where they are.

Sheets (all under `C:\Users\spicy\AppData\Local\Temp\claude-yt\`):
- Clip 1 (`B6bP5aXvLHA\sheets\`): `over_00` (4 fps, whole clip), `d12_a`, `d12_b` (12 fps, 0-6.8 s), `f_0` (every frame 0-0.3), `f_a` (every frame 0.30-1.70), `f_b` (every frame 2.30-3.70), `f_c` (every frame 3.70-5.10).
- Clip 2 (`5Bia4ksr8Cs\sheets\`): `over_a`, `over_b`, `over_c` (4 fps, 0-24 s), `d12_a`, `d12_b`, `d12_c` (12 fps, 4.0-14.5), `f_a` (every frame 7.25-9.0), `f_b` (every frame 9.0-10.75), `f_c` (every frame 12.6-13.6).

---

## Clip 1: B6bP5aXvLHA (6.8 s, 29.97 fps). The Deep Sea King's punch

A note on what the frames show: the clip has one punch. A huge teal fist (the Deep Sea King's, by colour and scale) fills the frame, with a tiny glowing figure at its upper-left knuckles. After a white flash, a close shot shows a round white hole with a jagged dark rim in teal flesh. The release is a wide street shot of the Deep Sea King, standing in a wide stance, with a white water splash bursting off him and a ring of water going out along the ground. The frames do not show for certain who is hit or what the white circle is (it reads as a hole or crater in the monster's body, but 360p does not settle it). I describe it as seen.

### Beat table

| # | Start-end (s) | Length | In frame / size | Camera position | Camera move | Bodies | Effects |
|---|---|---|---|---|---|---|---|
| 1 | 0.000-0.133 | 0.13 s, 4 fr | DSK eye opening, extreme close-up; eye about 15-25% of frame height | Front, on the eye | Locked or very slight drift | Eyelid opens, yellow slit eye appears | Dark, almost black frame |
| 2 | 0.167-0.701 | 0.53 s, 16 fr | Same eye, now about 65% of frame height | Front, slightly right of eye | Between 0.133 and 0.167 the eye jumps to about 2x size: a cut or a one-frame snap zoom, cannot tell which. Then locked, tiny drift | Eye held still, pupil slit | Rain spray streaks start about 0.50 and thicken |
| 3 | 0.734-0.801 | 0.07 s, 3 fr | Pale curved smear across the whole frame | Unclear | The swing passes through the frame (motion smear), no readable framing | The fist arm swinging | Smear arc, rain streaks |
| 4 | 0.834-2.903 | 2.07 s, 62 fr | The teal fist, knuckles to camera, about 60-70% of frame height. From 1.067 a tiny glowing yellow-white figure at the fist's upper-left knuckles, under 5% of height; from about 1.23 a white streak rises above it. A white shape with a red mark at left (0.97-1.5), unidentified, slides out left. A small bald figure at the bottom-left corner from about 1.2 | Front/slightly below, looking into the fist | 0.834-1.0: fist arrives, blurred, resolving. 1.0-1.75: slow drift/pan, the fist slides from frame right to centre-left. 1.75-2.90: almost locked, with small frame-to-frame offsets of a few pixels (a slight shake or redraw jitter; amplitude cannot be measured at 360p) | Fist pressed in place; nothing visibly gives way | Rain streaks all through; glow at the contact point; white streak upward from the contact |
| 5 | 2.936-2.970 | 0.07 s, 2 fr | Full white | n/a | n/a | n/a | White flash, 2 frames |
| 6 | 3.003-4.071 | 1.07 s, 33 fr | Close shot of teal flesh with a round white hole/crater with a jagged dark rim; the hole about 25% of frame height. From about 3.30 a large grey rounded shape with light spots enters the lower-left foreground and stays | Front, close, slightly low | 3.00-3.14 out of focus, racks into focus by about 3.24. Small drift left 3.0-3.3, then locked to 4.07 | Nothing moves except rain and the foreground shape settling | Rain, focus pull |
| 7 | 4.104-6.8 (end) | 2.70 s, 81 fr | Wide street. DSK whole body, about 40-45% of frame height, centre-left | Front, eye level, a little above the street | Locked, apart from what looks like a very slight settle in the first 0.5 s (cannot separate from the effects) | DSK stays in a wide, still stance; nothing moves after 4.6 | 4.10-4.14 white splash bursting off DSK's top-right; 4.17-4.30 white arcs sweep across the frame; 4.34-4.60 a ring of water runs out along the ground to the frame edges and a second white ring forms at his feet (4.44-4.47); the rain clears and the sky and buildings brighten 4.6-5.0. Then still to the end |

### Numbers

a. Wind-up. No body wind-up is shown. The lead-in is the eye: 0.000-0.701 (0.70 s, 21 fr), camera locked on it (after a cut or snap zoom at 0.167). The swing itself is 0.734-1.067: 3 frames of smear plus 7 frames of the fist arriving, 0.33 s, 10 fr. So from the first frame of the swing to contact is 0.33 s; from the first frame of the clip, 1.07 s.

b. Contact. The first frame where the fist is sharp and the tiny figure sits at its knuckles is 1.067 (frame 32). Contact is shown, not hidden: no flash or cut at contact; the fist simply arrives and stops. The flash comes later, at 2.936.

c. Sink-in. From contact 1.067 to the release cut at 4.104: 3.04 s, 91 frames. Inside it:
- 1.067-2.903 (1.84 s, 55 fr): the contact shot keeps running. Picture still moving (rain, glow, the streak above the contact point); the bodies are nearly frozen; camera drifts until about 1.75, then is almost locked with a slight jitter. No push in.
- 2.936-2.970 (2 fr): white flash.
- 3.003-4.071 (1.07 s, 33 fr): a different view, close on the white hole, with a focus pull and a slight drift. Not frozen (rain moves), but the subject is still.
So there is one cut inside the sink-in (via the 2-frame flash), no faces or bystander reaction shots (the eye shot was before contact), and no slow motion that can be seen.

d. Release. A hard cut at 4.104 to a wide shot. The subject goes from a fist about 65% of frame height (contact shot) and a hole about 25% of height (close shot) to a whole body about 40-45% of height with the whole street around it: about 4-6 times wider in field of view. The camera is locked; all the motion is effects: splash 4.10, sweeping arcs 4.17-4.30, ground water ring out to the frame edges 4.34-4.60 (the shockwave takes 0.50 s, 15 fr).

e. After. The wide shot holds from 4.104 to the end of the clip at 6.8: 2.70 s, of which about 2.1 s (4.64-6.8) has nothing moving but light rain and the clearing sky.

---

## Clip 2: 5Bia4ksr8Cs (23.6 s, 24.03 fps). The Serious Punch

What the frames show: Saitama's face, his fist, then Saitama small against a huge glowing energy mass, flying up toward camera, a fast series of close-ups of the punch, an impact frame, white-out, then a huge hole through the energy seen from behind and below with Saitama tiny at the bottom, then the effects reaching a ship's hull, a beam, a pink-purple burst and the Earth from space with a cloud layer cut through. Boros himself is not clearly visible in any frame (at 10.3-12.8 a tiny pale speck sits at the centre of the hole; I cannot tell what it is). The "target" at contact is the energy mass.

### Beat table

| # | Start-end (s) | Length | In frame / size | Camera position | Camera move | Bodies | Effects |
|---|---|---|---|---|---|---|---|
| 1 | 0.00-2.71 | 2.71 s, 65 fr | Saitama's face, head larger than the frame (forehead cut off) | Front, slightly low | Locked (no visible drift at 4 fps) | Talks (subtitle), eyes narrow | Gold glow from right, white edge light |
| 2 | 2.71-4.21 | 1.50 s, 36 fr | His fist, clenched, about 90% of frame height | Front/side | Locked or very slow drift | Fist clenches tighter | Gold glow, dark smoky background |
| 3 | 4.21-~5.70 | about 1.5 s, 36 fr | Very wide: Saitama a speck at left, about 5-8% of height, growing to about 15%; huge white-cyan-yellow energy mass fills the right | From the side, below | Slow push in or Saitama flying up toward camera (cannot separate) | Saitama rises/flies at the energy | Energy glow, purple cracks |
| 4 | ~5.70-6.95 | about 1.25 s, 30 fr | Saitama grows from about 30% of height (full body) to his head and shoulders overfilling the frame | Side, below | Continuous fast approach (he flies past/at camera); no cut visible at 12 fps | Body turns, cape flaps, arm draws back | Dark blue background, the energy now off frame |
| 5 | ~7.00-7.20 | about 0.2 s, 5 fr | Drawn-back fist and forearm, about 40% of height | Side | Locked or slight move | Fist held back | Cyan rim light |
| 6 | ~7.25-7.53 | about 0.3 s, 7 fr | Chest and cape fills the frame, then Saitama from behind, waist up, fist at left | Swings round from front-below to behind | Fast orbit/whip; I cannot tell if it is one move or two quick cuts (big image change at 7.25 and 7.45) | Turning into the punch | Cape whipping |
| 7 | 7.574-7.865 | 0.33 s, 8 fr | Drawn-back fist in the foreground, about 70% of height, shoulder behind | Behind/beside, close to the fist | Slight push in (fist grows a little each frame) | Fist cocked, held | Cyan light growing at right |
| 8 | 7.907-7.948 | 0.08 s, 2 fr | Dark blur, unreadable | n/a | Arm passing the lens (smear) | The swing | Motion smear |
| 9 | 7.990-8.073 | 0.12 s, 3 fr | Saitama from behind and below, back and extended arm, filling the frame | Behind, low | Locked across 3 frames | Arm fully out to the right | 8.073: a white star burst at the fist (contact) |
| 10 | 8.115-8.156 | 0.08 s, 2 fr | Black frame with white speed lines radiating from the right | n/a | n/a | n/a | Impact frame (black and white) |
| 11 | 8.198-8.240 | 0.08 s, 2 fr | Full white | n/a | n/a | n/a | White flash |
| 12 | 8.281-9.072 | 0.79 s, 20 fr | Same view as shot 9: back, shoulder and outstretched arm, overfilling the frame | Behind, low | Strong shake: the arm and body jump position every frame, angle wobbles a few degrees | Arm held straight into the light, cape thrashing | White and cyan light pours from the fist; white flash frames 8.49-8.53; purple and yellow streaks |
| 13 | 9.113-9.612 | 0.50 s, 12 fr | Burns to flat cyan, then flat white (9.32-9.53), then cyan again | n/a | n/a | Body dissolves into the light 9.07-9.16 | White-out |
| 14 | 9.654-10.29 | 0.64 s, 15 fr | Cyan curve wipes across (9.65), then a front view: white radial burst with Saitama's red glove at centre, then Saitama small in the centre with arm up | Front, low, looking up at him | Fast pull out: he shrinks from about 40% of height (9.74) to about 10% (10.28) | Arm thrust up/out | Radial white streaks, dark blue spikes |
| 15 | 10.32-12.82 | 2.50 s, 60 fr | Very wide: a huge oval hole through the white energy filling the frame; Saitama a tiny figure at the bottom edge, about 5% of height; a pale speck at the hole's centre | Below and behind Saitama, looking up through the hole | Nearly locked; slight drift and wobble; small rotation of the ring | Saitama still | Energy curls around the rim; light streaks cross 11.25, 12.08, 12.33; blue lightning at the bottom 12.08-12.82 |
| 16 | 12.858-13.399 | 0.54 s, 13 fr | Close on a dark armoured hull with spikes; star-glint lines | Side | Locked | n/a | Glint lines, one white frame 13.025, a lightning line 13.40 |
| 17 | 13.44-13.48 | 2 fr | Dark, glow at a sphere edge | n/a | n/a | n/a | n/a |
| 18 | 13.52-17.4 | about 3.9 s | Yellow-blue energy beam cutting/bending over dark ground (13.5-14.4), then an L-shaped beam beside grey spheres (14.5-17.4) | Various | Locked or slow | n/a | Beam, lightning |
| 19 | 17.5-19.6 | about 2.1 s | Pink-purple spiral/ring fills frame; burst at 18.75-19.0 | n/a | Slow rotate/push (cannot measure) | n/a | Pink burst |
| 20 | 19.75-23.4 | about 3.7 s, 88 fr | Earth from space, curve of the planet, a long straight cut through the cloud layer | Above | Locked | n/a | Cloud slash |
| 21 | 23.5 | end | Sunset sky with clouds | n/a | n/a | n/a | n/a |

### Numbers

a. Wind-up. The body wind-up (fist drawn back on screen) runs from about 7.00 to the last cocked-fist frame 7.865, then the swing smear 7.907-7.948 and the follow-through frames: first wind-up frame to contact 8.073 is about 1.07 s, 26 fr. Of that, 7.574-7.865 (0.33 s, 8 fr) is the cocked fist held in the foreground with a slight push in. Counting the whole build-up (face, fist clench, flight), it runs from 0.00 to 8.073: 8.07 s, about 194 fr. During the build-up the camera is locked on the face and the fist (shots 1-2, 4.2 s together), then follows him in a long approach (shots 3-4) and then whips round him in short shots of 0.2-0.33 s (shots 5-7).

b. Contact. 8.073: the white star burst at the extended fist, seen from behind. It is shown for that one frame, then hidden: impact frame 8.115-8.156 (2 fr), full white 8.198-8.240 (2 fr).

c. Sink-in. From contact 8.073 to the release at 9.654 (the cyan wipe that opens the outward burst): 1.58 s, 38 frames. Inside it:
- 8.115-8.156, 2 fr: black and white impact frame.
- 8.198-8.240, 2 fr: white.
- 8.281-9.072, 20 fr (0.79 s): back to the contact view (behind, low), arm held out, heavy camera shake every frame, flash frames. The picture is not frozen; the body is held in pose while the light and the camera move.
- 9.113-9.612, 12 fr (0.50 s): burn to cyan and full white-out.
No cuts to faces, bystanders or the target; every cut in the sink-in is to an abstract frame (impact frame, white) and back to the same contact view.
If one counts the release as the first wide aftermath frame (10.32) instead, the sink-in is 2.25 s, 54 fr, and the extra 0.66 s is the pull-out of shot 14.

d. Release. Out of white, a cyan wipe (9.654) then a fast pull-out from the front (9.70-10.29), which carries straight into the very wide hole shot (10.32). The contact view is an extreme close-up (back and arm overfilling the frame); the first release frames have Saitama at about 40% of height, and by 10.32 he is about 5% of height in a frame filled by the hole, so the field of view grows roughly 20 times in about 0.65 s. In the wide shot the camera is almost locked.

e. After. The wide hole shot holds 2.50 s (10.32-12.82). Then a chain of consequence shots spreading outward (hull 0.54 s, beam about 3.9 s, pink burst about 2.1 s), and the last wide, the Earth from space, holds about 3.7 s (19.75-23.4) with nothing moving.

---

## What makes the hit heavy, for a cutscene maker

Measured (what the frames show):
1. The camera is never on the wind-up body for long right before contact. Clip 1 shows no body wind-up at all, only the eye (0.70 s) and a 0.33 s swing; clip 2 cuts the last second into 0.2-0.33 s pieces (7.00-7.87) after 4 s of locked close-ups. Long and still, then short and fast.
2. Both contacts are followed by a long sink-in: 3.04 s (clip 1, 1.07-4.10) and 1.58 s (clip 2, 8.07-9.65). The sink-in is longer than the swing in both: about 9 times in clip 1, about 1.5 times the whole wind-up in clip 2.
3. During the sink-in the bodies hold still while the picture keeps moving: rain and drift in clip 1 (1.07-2.90), a strong every-frame shake and light in clip 2 (8.28-9.07). Neither clip uses a true freeze frame or visible slow motion.
4. Flash frames are short and few: 2 white frames in clip 1 (2.94-2.97); in clip 2 a 2-frame black-and-white impact frame plus 2 white frames right after contact (8.12-8.24), and a longer 0.5 s white-out just before the release (9.11-9.61).
5. The release is a jump in scale. Clip 1: hard cut from a fist filling about 65% of height to a whole body at about 40-45% in a street (4.10). Clip 2: from an extreme close-up to a figure 5% of height in 0.65 s, with a fast pull-out (9.70-10.32).
6. In the release shot the camera stays locked and the effects carry the motion: the ground ring of water out to the frame edges in 0.50 s (clip 1, 4.10-4.60); the hole with curling rim (clip 2, 10.32-12.82).
7. The aftermath holds long and still: 2.7 s (clip 1, nothing moving after 4.64) and 2.5 s for the hole plus 3.7 s on the Earth (clip 2).
8. Contact itself is shown for very little time: clip 2 shows it for 1 frame (8.073) before the impact frame; clip 1 shows the fist arrive and stop with no flash at contact (1.067) and delays the flash by 1.87 s (2.94).

Inferred (my reading, not measured):
- The delay between contact and result is where the weight comes from: the viewer is made to wait while the camera "feels" the pressure (shake or drift on a still pose), and the result, once it comes, lands bigger because the frame has just been tight.
- The wide release shot works because the subject becomes small: the scale of the effect is read against the whole set (street, hole, planet), so for a game cutscene, the release shot should show the arena or the ground ring, not the bodies.
- The cut to a different close view inside the sink-in (clip 1's hole close-up, 3.00-4.07) seems to stand in for "the damage" before the wide shot shows "the reach"; clip 2 instead stays on one view and uses white-outs.
