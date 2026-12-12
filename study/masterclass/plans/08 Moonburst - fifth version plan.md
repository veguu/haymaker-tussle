# 8. Moonburst, fifth version: the plan (2026-12-07)

A practice piece, so no owner sign-off is required before the build. It is still planned in full under the owner's newest rule, "focus 90% of our power on planning and the rest can do execution once we have planned to perfection. our plans must be ambitious to the highest degree, no cut corners." Nothing is keyed until this plan leaves nothing to guess. Everything made for the fourth version is thrown away and rebuilt from this plan and its references. That covers the bodies, the camera, the effect timings and the mix. Nothing is patched.

## Why it is rebuilt

The fourth version (`films/8 Moonburst - fourth version.mp4`, commits d35de97 and 14c58da) failed twice: in the independent review, with a restart, and with the owner.

**The owner, on seeing it:** "the camera angles seem to flip around rather than being consistent, like it was facing the back of the player and now its in front? also the animations, especially the windup is weird".

**The review.** These parts read: the charge, the throw, the slice and the burst. These did not:
- The leap reads as a body lying sideways that floats up and drops.
- The crash and the punch do not read at all.

The causes, all mine:
- **The sink-in was filmed from the wrong side.** I moved it to the fighter's off-arm side on a wrong belief about which side is which. In Roblox, a body facing -z has its right at +x.
- **The two bodies are inside each other** for the whole sink-in: the fist 0.4 to 0.5 studs into the chest, the heads overlapping. My body check compares the parts of one body only, so it never saw this.
- **The dive** stalls, then covers 8.3 studs in 3 frames. The take-off rolls onto its side, both feet land together, and the fist comes in from the side at head height.
- **The pale target turns into a flat white mass** under the effects.
- **The sink-in and the ending barely move.**
- **The leap has no sound.**
- **Frames were blended in code.** The bodies were typed pose tables, with frames blended in code, in a headless script.

The full list with frame numbers is the last section of `plans/08 Moonburst - rebuild.md`.

**The wind-up** ("weird"), read from the film:
- From 28 to 100 the fighter stands square to the camera with the free arm stuck straight out to the side, like a scarecrow, for 1.2 s.
- The coil away from the target cannot be seen from the front camera.
- The arm swing from 16 to 24 reads as a twitch.
- The plan's small hip sinks were never in the keys, so the hold is nearly still.

**The camera flips** ("facing the back of the player and now its in front"):
- Shot 1 looked at the fighter's front, shot 2 at his back, and shot 3 came from his side.
- My mirrored shot 5 crossed to the other side.
- Five of the six stills the owner picked (2A, 3A, 4C, 5A, 6A) look from behind or beside the fighter's right shoulder. Only 1B is in front. The flip came from 1B and from my mirror, so consistency was already in the owner's picks.

## Which answer wins

The owner picked 1B before seeing the film, then said the angles flip. The latest word wins. Shot 1 moves behind the fighter's right shoulder, the side of all the other picks, and the owner picks its exact framing again from stills of the real scene. Every other pick keeps its kind of shot and its side.

## What stays

These had no complaint in any version and stay as designs. They are rebuilt where they meet the new bodies, never copied from old keys.

- **The story:** charge a crescent in the throwing hand and hold it; throw it across a 26-stud gap; it slices into the target's chest and stays lodged; the fighter crashes in and punches it through; the fist stays buried about 0.9 s; it bursts into small moons.
- **The look:** a glowing solid mesh core with particles round it, size tweening, thick mesh rings, glowing particles for flying bits, drawn glow (play at graphics quality 2 has no bloom), a night sky.
- **The sounds the owner picked:**
  - the wind-up: Cosmic Orb Charge 3;
  - the throw: carian sword magic slash;
  - the slice: "Energy Clash", their pick C;
  - the punch: victim_impact, "i like this";
  - the burst: GlimpseOfPowerFinisherExplode;
  - the glitter.

  They are re-fitted to the new frames.
- **The 0.9 s sink-in**, the owner's own camera taste for a heavy blow.

## The beats, frame by frame (60 frames a second)

### Stand, 0 to 12

The fighter stands in the game's fighting stance, square to the target 26 studs down the line, and breathes. The chest rises about 0.03 studs over 30 frames, and the head settles a degree. The target stands in its own stance.

The first frame shows both of them, through shot 1's camera, from frame 0. The fourth version's film opened on an empty frame.

### The wind-up, the hold and the throw, 12 to 140

**What was wrong.** From the film, three things together:
- **The free arm.** It was held straight out sideways for 1.2 s.
- **The body.** It barely moved through the hold.
- **The camera.** It sat on the target's side, where a turn about the vertical axis cannot be seen.

The research note (shared notes, `Moonburst v5 research - wind-up and throw.md`) found the same three causes in what the references do differently. The scarecrow arm is plain geometry: when the chest turns 110 degrees away and the free arm keeps pointing toward the target's side, it ends up straight out. A discus thrower makes that shape too, but only for an instant, while everything moves. None of the anime throws hold the free arm out.

**What it is based on.** Each part below names its source.
- **The real throw** (understanding the motion):
  - a discus stand throw in slow motion (`Bzi6aUoITD0`), whose roughly 0.9 s load is a continuous slow creep, never a freeze;
  - disc-golf backhand and sidearm pulls (`Vn9_Pjp8iHY`, `pzIoKb2A6CY`), triggered by the front foot planting.
- **The anime read:**
  - the Destructo Disc (`tDf1MIgWlSU`, 71.9 to 80.4 s): a still, readable hold carried by the shot, a one-drawing release with the free elbow yanked back, a forward-pitched follow-through held;
  - Getsuga Tensho (`c1l0kupv2kM`, 11.0 to 15.6 s): the hold carried by a push-in.
- **The vault's strike data** gives the order of the whip: hips, then the chest a frame later, then the arm two frames later.
- **Mine:** how the crescent is held, its growth timed to the strain pulses, the R6 free arm, and the exact frames.

**The crescent in the hand.** It stands upright in the fist, gripped at its inner middle like a disc held on edge, with its points above and below the fist and its outer curve facing away from the target.
- **Why this way.** The research's open question: a flat sidearm sweep naturally makes a horizontal crescent, and an upright crescent along the forearm would force a high arm. Held on edge in the fist, the crescent stays upright while the arm trails at shoulder height, so the throw is a true sidearm whip and the crescent leaves upright along the tangent. It never twists upright in the air, as the fourth version's did over 11 frames.
- **Size.** It grows from a sliver at the fist (frame 14) to about 4 studs tall at full size in the hand (frame 44), half its flying size. With the fist at shoulder height (about 3.4 studs up in the hold: the rig's root is 3 studs up and the shoulder joint half a stud above it, less the hold's sink), its lower point clears the floor by about 1.3 studs. It is checked on the blocked pose, and the in-hand size comes down before the fist is lowered.

**Gather, 12 to 22.** The opposite move first, so the wind-up travels as a swing rather than a plain turn.
- The chest turns 10 to 15 degrees toward the free (left) side.
- The right hand comes in front of the belly to meet the left, and the body dips about 0.1 stud.
- The crescent is born as a thin sliver of light at the right fist on 14.

[Discus: the start with both hands together in front.]

**Coil, 22 to 44 (22 frames).**
- **The throwing arm.** It sweeps back on a wide arc, long, and ends behind the right shoulder at shoulder height.
- **Chest and hips.** The chest turns to about 105 degrees away from the target, the hips to about 50.
- **The weight.** It goes onto the rear (right) leg: the body shifts 0.3 to 0.5 studs toward the rear foot, and the stance widens a little, because R6 legs cannot bend.
- **The spine.** It tilts about 15 degrees forward and slightly over the rear leg.
- **The free arm.** It swings forward and across the chest, rigid (R6 has no elbow), and ends with the left hand in front of the right hip or the lower ribs, about 35 degrees below horizontal and about 40 degrees across the middle. It is never out to the side.
- **The head.** It turns less than the chest, about 40 to 50 degrees from the target, so the eyes look back over the left shoulder at the target.
- **Timing.** The chest arrives first. The arm arrives 2 to 3 frames later, overshoots 3 to 5 degrees, and settles over 4 to 6 frames, so the crescent drags into the coil.

[Discus, for the arm, weight and tilt; Destructo Disc, for the eyes on the opponent.]

**The hold, 44 to 98 (54 frames, 0.9 s).** A creep, not a freeze.
- **The coil keeps tightening.** The chest goes on turning, from 105 to about 120 degrees, and the hips from 50 to about 58, most of it in the first 30 frames. The body sinks another 0.1 stud. The throwing arm drifts back another 5 to 8 degrees.
- **Two strain pulses, at 60 and 80.** In each, the chest and the throwing arm push back 2 to 3 degrees over 4 frames and fade over 8 to 10, while the free arm presses 2 to 3 degrees tighter across the chest.
- **The crescent is timed to them.** It swells about 6 percent and its glow brightens on each pulse, and the charge sound rises.
- **The head is the still anchor,** drifting a degree or less, eyes on the target.
- **Nothing trembles.** Every other part drifts 0.3 to 1 degree a frame, and no part reverses direction more than about 3 times a second (the pros' range in `wobble.py`). The fourth version's fighter was over it.
- **The camera** pushes in 10 to 15 percent over the hold and carries the build.

[Discus load, for the creep; Destructo Disc and Getsuga, for the push-in.]

**Cock and plant, 98 to 104 (6 frames).** The trigger.
- The left (front) foot lifts 0.2 to 0.3 studs and plants 0.5 to 1 stud further toward the target.
- The body drops a last 0.05 to 0.1 studs, and the chest gives a final 3 to 5 degrees back, so the coil peaks at about 125 degrees.
- The hips have already started forward, so the hips and the chest are 65 to 70 degrees apart.
- The free arm begins to unwrap.

[Discus, about 68 degrees of separation at elite level; the plant as trigger from the discus and the backhand.]

**The whip, 104 to 110 (6 frames).** In this order.
- **Hips first,** from about 55 to about -10 degrees, from 104.
- **The free arm** rips open toward the target over 104 to 106, then is yanked back and down to the left hip by 109. That is the block, which stops the free side so the throwing side whips round it.
- **The chest,** from about 125 degrees to square (0) over 105 to 110, fastest at 107 to 108 (35 to 40 degrees a frame).
- **The throwing arm** holds back until 106, then whips through 107 to 110, long and at shoulder height.
- **The release.** The crescent leaves on 109, when the chest is square and the arm about 30 degrees ahead of the shoulder line, so it flies off along the tangent toward the target. This is the real mechanics; anime cheats it by pointing the arm at the target as it lets go. I'll compare both releases on the key-pose board and keep the one that reads.
- **The feet.** The weight goes 0.4 to 0.6 studs onto the left foot, which braces straight, while the right foot pivots on its toe, heel out.
- **The head** stays put on the target, the axis of the whole turn.

[Discus, for the order, block and release; Destructo Disc, for the yanked free elbow.]

**Follow-through, 110 to 140 (30 frames).** It goes the same way, further and longer than the throw.
- **The first 10 frames.** The chest carries on to -60 to -80 degrees. The throwing arm wraps across the front of the body to point down past the left knee, and the torso pitches 25 to 35 degrees forward over the braced left leg. The right foot swings round 30 to 60 degrees on its toe.
- **The next 20.** The body settles, three quarters of the way in the first 10. The free arm swings out behind as a counterweight, then hangs.
- **The head** turns to follow the crescent down the line.

[Destructo Disc's held follow-through; the low disc-golf finish.]

**Finish hold, 140 into the leap's load.** The low, forward-pitched finish holds with drift while the crescent hits: breath in the chest, the throwing arm swinging back to hang, the eyes on the target. This is the fighter's watching beat, a body action, with the whole body in it.

**How it reads next to the fourth version.** The old source turned 260 degrees in about 21 frames as one move. This turns about 125 degrees in 6 frames, then 60 to 80 degrees of follow-through over 30 frames, which reads faster at the release and heavier after it.

**The hold's length.** 0.9 s, in one uncut shot. That matches the real discus load, and the references support it. The anime holds run 4 to 6 seconds only because they cut between three or more shots.

**Suggestion, mine, for the owner to take or leave:** a cut to a close-up of the fighter's face and the crescent's glow in the middle of the hold. That supports a 1.2 to 1.5 s hold and the Destructo Disc's escalation, wide to face to eyes, but it is one more shot.

**Checked on the key-pose board.** The key poses are rendered from the side and from shot 1's camera, beside the discus frames and the Destructo Disc's hold:
- the free arm is never out to the side;
- the coil faces the camera;
- the release comes from the right place.

### The flight, 109 to 141

The crescent leaves the fist on 109 and flies about 24 studs to the target's chest, keyed as a prop (crescent section):
- it leaves at about 50 studs a second and slows to about 40;
- it rises half a stud and dips into the chest, with a sideways curve of about a stud toward the camera's side and back;
- it stays upright, rolling a few degrees;
- it snaps open past its size as it leaves, then stretches, with faint copies behind it, cutting a glowing line into the floor.

It reaches the chest on 141.

### The slice, 141

The target sees it late, about 125: a start, the chest pulling back, the guard only half up, the arms kept off the face.

On 141 the crescent slices into the chest and stays, half its width inside the body, upright, facing back down the line.

**The chest and arms.** The chest is thrown back about 20 degrees and the arms fly wide.

**Driven back.** The target is driven back 4 studs: half of it in the first 10 frames, the feet dragging into a wide stagger, the heels digging in with sparks.

**Doubling over.** Over the next 20 frames it doubles over the wound, about 30 degrees forward, the hands coming in round the blade without touching the light, shaking in two or three deliberate pulses, not as noise.

**The sound and the flash.** "Energy Clash" on 141. One bright pop of light, small enough that the target's outline stays readable, then the wound simmers: a small glow and sparks bleeding out of the chest.

**The camera.** Shot 3, cut in one frame before contact.

### The doubling-over and the turn, 141 to 165

The camera stays on the target (shot 3) while it is driven back and doubles over the blade, reaching about 30 degrees forward by 165. It shakes in two or three deliberate pulses, the wound's sparks bleeding out.

Off screen, the fighter comes out of his finish. On 150 to 164 he turns about 70 degrees back to face the target, locked on his left foot (the front foot of the throw). The right foot steps round once, so it does not slide. His eyes lead the turn by 3 frames.

### The crashing leap, 165 to 213

**What was wrong.** The fourth version's leap was a high float:
- 10 studs up over 0.8 s;
- the torso rolled about 90 degrees onto its side at the take-off;
- it stalled at the top, then covered 8 studs in 3 frames;
- both feet landed together;
- the fist came in from the side at head height.

The owner's word was "should be like a crashing leap or dash".

**What it is based on.** The research note (shared notes, `Moonburst v5 research - crashing leap and punch.md`) studied six references:
- One Punch Man, Saitama vs Boros (`ErXfj3sbIfU`, 6:32.2 to 6:35.1, the held crouch and the ground bursting under it);
- Solo Leveling, Jinwoo vs Igris (`IQxr7-rXtUk`, 3:37.0 to 3:41.1, the held coil on the pillar and the head-first flight);
- Jujutsu Kaisen, Mahito's Black Flash (`CbRVrLZKn0o`, 0:04.0 to 0:08.0, about 2.5 body heights in 4 frames, the front foot landing alone, the fist held 0.93 s);
- a slow-motion superman punch (`1aHt2jp2NUU`);
- Jose Aldo's superman punch off the cage (`j0qlBwH2hZo`);
- a slow-motion long jump (`GhoHU-HUvlQ`).

The first two are the owner's own references. The others I found.

They agree on:
- **Low.** A leap into a blow travels low and flat, not in a high arc.
- **Load, then release.** The load is long, still and readable, and the release takes 3 to 5 frames.
- **Body shape.** The body stays square with no roll. The push leg trails straight behind through the flight and the contact.
- **Landing.** The front foot lands first, the rear one later.
- **The fist.** It is carried back through the flight and fired at the very end, level, then held.

The redcube download's jump (the owner's favourite) adds that speed builds right into the landing, with no easing into contact. It reaches 72 studs a second just before touching down.

**Mine.** The exact speeds, frames, the 2-stud peak and the gravity are mine, taken from inside the references' ranges.

**Two inputs to measure on the blocked bodies before keying the flight:**
- G, the distance from the fighter's body at the end of the load to the front of the target's chest, about 26 to 29;
- R, the reach of a straight right slid out, about 2.5 studs.

The body then travels G minus R, about 24 studs.

**Low, not high.** The owner's rule against jumping to extremes pulls against going from a 10-stud rise straight down to 2. Here the references set the value, and the fourth version failed because it floated. If 2 studs reads too flat on film, the next try is 3, not higher. If the film still reads slow, the flight is shortened to about 16 frames at a peak of about 90 studs a second, with a streak behind the body, and the arc is not raised.

**The load, 165 to 189 (24 frames: 10 down, 14 held).** Shot 4 opens on it. The fourth version never showed the load.
- **Into it.** The fighter drops into it over 10 frames, fast then settling, and holds it for 14, nearly still: a sink of 0.1 to 0.2 studs, one breath, the eyes fixed.
- **Feet.** The left foot is in front and planted, the right about 2 to 2.5 studs behind. Both legs are slid 0.5 to 0.8 studs up into the torso, the R6 way of crouching. The left leg's top sits forward of the hips with its foot behind it, keeping the knee rule.
- **Torso and head.** The torso is pitched 35 to 45 degrees forward and turned 25 to 30 degrees to the right, so the right shoulder is back. The head is tilted up so the eyes stay level on the target.
- **Arms.** Both are swept back behind the hips, the right one further.
- **The target.** Down the line, it begins to lift its head.

[Saitama's moon-jump crouch at a smaller scale; Jinwoo's held coil.]

**The take-off, 189 to 193 (4 frames).**
- **Arms.** They lead by a frame: the left swings forward to point at the target, slightly down; the right swings up from behind into its chamber.
- **Left leg.** It is driven forward and up, its top to 1.3 to 1.5 studs ahead of the chest and 0.4 to 0.8 studs up, tilted back about 45 degrees so the foot hangs behind it.
- **Right leg, the push leg.** It is the last to leave. It slides out to full length and swings back about 60 degrees, so that on the toe-off frame it makes one line from toe through hip to shoulder.
- **Torso.** It keeps its forward pitch. Its roll stays under 5 degrees, which is the fix for the fourth version's 90-degree roll.
- **The body's speed.** It goes from still to about 75 studs a second forward over the 4 frames, about 2.5 studs of push, and leaves rising at about 19 degrees (the long jump's 18 to 24).
- **The floor.** On the toe-off frame it cracks under the right foot and throws a low dust ring. The crack and the dust stay on screen after the body has gone: the movement-aftermath principle, that the mark outlives the move.
- **The sound.** The push-off boom, on 193.

[Jinwoo's push-off ring; Saitama's ground burst; the long jump's free-knee drive and toe-off; Aldo off the fence; the redcube's 6-frame take-off.]

**The flight, 193 to 213 (20 frames, 0.33 s, about 21.5 studs).**
- **Speed.** It falls smoothly from about 75 to about 56 studs a second, never changing more than about 0.03 studs a frame from one frame to the next. That is the fix for the fourth version's stall and snap: 190 studs a second against the redcube's 57.
- **Height.** The body follows one smooth arc, keyed as poses on the timeline and checked against a parabola, not worked out from one. It peaks about 2 studs above the toe-off on frame 202, then falls about 2.6 studs into a low lunge: the dive, the body coming down into the target.
- **Torso.** Its pitch grows from about 40 degrees to about 50 by the peak, head-first, then eases back to 35 to 40 over the last 5 frames so the right shoulder comes level with the crescent. Roll stays under 5 degrees, and the turn stays 25 to 30 degrees right until the punch fires.
- **The left arm** reaches forward at the target through the rise.
- **The right arm** reaches its chamber by about 201. In R6 that is the arm pointing forward and level, slid back 0.6 to 0.8 studs along its own length so the fist sits at the right side of the chest. A rigid arm cannot make the anime elbow-cock. On 206 to 208 it pulls back another 0.1 to 0.2 studs, the last wind.
- **The right leg** stays stretched out behind, heel up, close to the body's line: Mahito's, Aldo's and the superman's silhouette.
- **The left leg** keeps its knee forward through the rise, then from about 205 reaches down for the floor, the foot coming under the knee, sole flat.
- **The sound.** A rising air rush, loudest just before the landing.

**The punch and the crash, 208 to 213.**
- **The arm.** The straight right fires over the last 5 frames. It slides out along its own length to full extension plus about 0.2 studs past the shoulder, keeping its level forward angle. Sliding, not swinging, is what puts the fist on a straight line.
- **The torso** turns from 25 to 30 degrees right, through square, to 15 to 20 degrees left, so the right shoulder drives forward as in a cross.
- **The left arm** snaps back to the chest in opposition.
- **The right leg** lifts a little higher behind, the counterweight.
- **The fist's line** runs from the right shoulder straight to the back of the crescent in the target's chest, within about 10 degrees of level, a little downward if the doubled-over chest sits lower than the shoulder (measured on the blocked bodies). It never goes above the target's chin and never sweeps in from the side.

**Contact, 213.**
- **The fist** meets the back of the crescent.
- **The left foot** slams down on 213 or 214, one crash with the punch a hair first. Over the next 4 frames it slides 0.2 to 0.3 studs up into the torso to soak up the landing, then skids forward 0.5 to 1 stud over 6 to 8 frames, heel dug in, with dust and sparks at the sole.
- **The weight** is forward over the left leg: the torso pitched 35 to 40 degrees, the hips coming over the front foot as it skids (the knee rule), the head behind the fist, eyes on the target.
- **The right leg** stays up behind at contact and drops so its toe touches about 8 to 12 frames later, dragging in 0.3 to 0.5 studs. The two feet never land together.
- **Clearance.** No part of the fighter except the fist comes within 0.2 studs of the target.
- **The camera** cuts from shot 4 to shot 5 on 210 or 211, as the punch fires.

[The superman punch and Aldo, for the slide-out, the opposition and the rear-leg kick; Jinwoo, for the held contact; the vault's R6 strike timings, for the 5 frames; the Solo Leveling dash short, for the dug-in heel.]

### The sink-in, 213 to 267 (54 frames, 0.9 s)

This is the owner's camera taste for a heavy blow, and Mahito's buried fist holds 0.93 s. The contact is designed in its own section above (the fist on the crescent, the heads apart, every part clear).

**Carry-through, 213 to 223.**
- Both bodies carry on together 0.3 to 0.5 studs, easing out.
- The fist sinks 0.2 to 0.3 studs into the crescent's light, never into the body.
- The target folds over it, its head dropping over the fighter's right shoulder.
- The camera jolts once on 213.

**The press, 223 to 267.** A living hold, something moving on every frame and nothing passing through anything.
- **The fighter.** His torso leans in another 2 to 4 degrees, and the rear foot drives, pushing the hips 0.2 to 0.3 studs forward. His shoulders press in three deliberate pulses that grow towards the burst (about 230, 245 and 258), not as noise on every frame (the wobble check). The free arm clenches tight at his side, and the head tilts in.
- **The target.** Its knees go, it slides back half a stud more, and its arms are flung out wide, then curl in round the light without touching it.
- **The crescent** is squeezed smaller and turns gold. Light and specks are sucked into it, the glow round it darkens, and glowing cracks spread across the target's chest from the wound.
- **The cracks** are my idea, from the principle in the owner's Benimaru reference for another piece: the hit's power shown spreading through the body during the hold.
- **The sound.** The punch's sound rings into the sink-in, then thins to almost nothing over the last 6 frames before the burst.
- **The camera** (shot 5) creeps in 1 to 1.5 studs, its shake growing with the press pulses.

### The burst, 267

A cut on 267. The crescent bursts forward through the target: about a stud behind its back, a gold and green dome, three thick mesh rings, a ray burst, and many small glowing crescents flung out down the line to drift and fall.

**The target** is thrown far back and up, about 30 studs back and 6 up. It lands at about 315, tumbles, and slides to a stop by about 340. The tumble is re-keyed from the game's `AirTumble` and `HeavyHitAnim` clips as study material, with the landing handoff splined so no part turns faster than about 30 degrees a frame. The fourth version's arm turned 88 degrees a frame at that handoff.

**The fighter** is thrown back in an upright slide: about 5 studs in the first 10 frames, then sliding to a stop by about 305, feet dragging with sparks, arms coming up to shield his face from the light. His distance from the burst's centre stays larger than the dome's radius from 271 on.

**The sound.** The burst sound on 267, the loudest moment of the whole piece.

**The camera.** Either the wide behind the fighter (6A), or a 20 to 30 frame shot travelling with the thrown target and then the wide (my suggestion, from the owner's saved taste). The owner chooses from the stills.

### The afterglow, 305 to about 412

The picture ends when the burst's tail ends, about 145 frames after the burst, so the sound no longer runs past the picture.

**The fighter.**
- He rises out of the slide and stands, chest heaving in two visible breaths of about 40 frames each.
- He looks up at the falling moons: the head first, then the chest following.
- The right hand opens and lowers, and one small settling step plants the feet.

**The target** lies where it slid, then pushes up onto one arm by the end, still alive.

**The falling moons** spawn only where they cannot drift near the camera's eye.

**The sound.** The twinkle on about 300, quiet, as the moons fall.

**Checked.** No part is still for more than about 10 frames: the reviewer measured the fourth version's last 40 frames under 0.83 studs a second everywhere.

## The camera: one side, one direction, all the way through

**The line.** The line of action runs from the fighter to the target, down the scene's -z axis. In Roblox a body facing -z has its right at +x. So the fighter's right arm, which throws the crescent and later throws the punch, is on the +x side for the whole move. I confirmed this in the motion data: on frame 208 the fighter's right arm is at x +0.47 and his left at -1.02.

**The side.** The camera stays on the +x side of that line on every frame, and never crosses it. Seen from there:
- the fighter is on the left of the frame and the target on the right;
- the crescent, the leap and the knock-back travel left to right, or straight into the depth;
- all of the owner's other picks (2A, 3A, 4C, 5A, 6A) already sit here.

The family of views is behind the fighter's right shoulder or beside it. It starts from the owner's saved taste for this kind of shot:
- eye just over head height;
- 10 to 28 degrees round from side-on toward behind the attacker for the hits;
- further behind for the travel;
- a 40 to 52 degree lens, level or tilted up to 6 degrees.

These numbers are where the stills start, not limits.

**The shots, beat by beat.** The exact framings come from stills the owner picks (below), so the numbers here are starting values.

1. **The charge and the hold.** Low behind the fighter's right shoulder:
   - The eye is about 2.5 studs up and 5 to 6 studs from his chest, 20 to 30 degrees round from side-on toward behind him.
   - The coiled body and the growing crescent fill the left half of the frame. The target stands small in the distance at the right third, so the gap is felt.
   - The camera pushes in slowly through the hold, about 1 stud in 1.5 s, and the lens narrows a few degrees.
   - This replaces 1B. It is the same kind of shot as the owner's pick (low, close, the coil large) but on the right side. The coil is designed (wind-up section) so that its strain faces this camera, not away from it.
2. **The throw and the flight.** The chase the owner picked (2A), moved off the line:
   - The eye is behind the fighter, 5 to 6 studs to the +x side and about 5.5 studs up, following the crescent at about a third of its speed.
   - The crescent's path then runs diagonally across the frame from the lower left to the target at the right of centre. It is never on the line of sight to the target, which is what hid the target behind its smoke from 118 to 134.
   - The cut into shot 2 comes one or two frames after the release, while the arm is still whipping through, so the throw's speed carries across the cut.
3. **The slice.** Three-quarter from the fighter's side (3A), at about 12 studs (the fourth version's 7 was too close for an 8-stud glowing blade):
   - The target sits on the right third; the crescent enters from the left.
   - It holds through the stagger and the doubling-over, panning a little with the target as it is driven back.
   - The cut into it lands one frame before contact.
4. **The load and the leap.** Low behind the fighter's right shoulder (4C's family):
   - It opens on 165, on the fighter on the ground as he drops into the load, which the fourth version never showed.
   - It holds still for a frame or two as he springs away, so the push and the cracked floor read.
   - It then chases him from behind his right shoulder at 80 to 90 percent of his speed, so he stays large and the target grows ahead at the right of centre.
   - The leap is now low and flat (leap beat), so the old pick's look up at a body high in the sky becomes a low chase. The stills show it that way before the owner picks.
5. **The crash and the sink-in.** Behind the fighter's right shoulder (5A):
   - The punching arm runs across the frame between the two bodies, with the fist and the gold crescent at the right of centre.
   - The eye is just over head height, about 8 studs out, 15 to 25 degrees round from side-on toward behind the fighter, on a 44 to 48 degree lens.
   - Through the 0.9 s sink-in the camera creeps in 1 to 1.5 studs with a hand-held shake that grows towards the burst.
   - The cut into it lands on 210 or 211, as the punch fires, 2 or 3 frames before contact, the way the anime references cut to the close contact.
6. **The release.** A cut on the burst, then the wide (6A): behind the fighter, the burst filling the sky, the target thrown far down the line, the fighter skidding back.

   Suggestion, mine, from the owner's saved taste "the release is a flash and a cut to a shot travelling with the target, then the wide": a 20 to 30 frame shot travelling with the thrown target, from the +x side, between the burst and the wide. The owner picked the wide alone because they were never offered this. The stills offer both, and the owner chooses.

**Stills before any camera move.** The fourth version's stills misled because they showed grey boxes and a small stand-in with no glow. This time:
- The bodies, the crescent and the effects are built first.
- The scene is played in Studio at Speed 0.02 (one scene frame lasts 0.83 s), so a screenshot can be taken on any frame.
- For each shot, two or three framings are shot on its key frame, through the real camera, with the real effects. The key frames are 80 (the hold), 118 (the flight), 143 (the slice), 182 (the load), 200 (the leap), 235 (the sink-in) and 275 (the burst).
- The owner picks. Only then are the camera's moves keyed.

**Checks on every frame, printed before filming:**
- the eye stays on the +x side of the line from the fighter's chest to the target's chest;
- wherever both bodies are in the frame, the fighter's chest is left of the target's;
- each subject's place in the frame;
- the camera's speed, with no jolt and no dead stop inside a shot;
- the eye at least 1.5 studs from every body part;
- through the sink-in, the line from shot 5's eye to the fist and to the crescent's middle passes through no body part on any frame. The target's near arm (its left, on the camera's side) curling in round the light is the likeliest thing to hide them;
- for each shot's key frame, the glow's share of the frame, worked out from the crescent's size and the camera distance and checked on the stills: no single glow fills more than about 40 percent of the frame's height, except the burst.

## The sink-in contact, designed rather than left to the keys

**The problem.** The fourth version put the fist 0.4 to 0.5 studs inside the chest and the heads inside each other for 60 frames. The cause was a doubled-over target leaning its head down at the fighter, while the fighter leaned in behind his arm.

**The contact.** The fist meets the back of the lodged crescent. The crescent's middle sits just in front of the chest's surface, so the fist presses on light, not on the body. The fist face ends no deeper than the chest's front.

**The heads.** The target folds over the blade, its head dropping over the fighter's right shoulder, beside his head and not into it. The fighter's head stays to the left of the punching arm and of the target's head:
- at least 1.3 studs between head centres;
- at least 0.1 studs of clear air between any two parts of the two bodies on every frame.

This is the gut-punch shape in the owner's blue punch reference (attacker bent forward, head down at the chest, legs wide). Benimaru's arm (the owner's Flashover reference) shows the level arm, held, pressed in. Both are other pieces' references, used here as principles only.

**The press.** The fighter's body keeps pressing through the 0.9 s:
- the rear foot drives, and the hips push 0.2 to 0.3 studs forward;
- the shoulders shake with effort;
- the head tilts in;
- the free arm stays tight at the side, then clenches.

**The target.** It slides back half a stud more, its knees going, its arms flung out wide and shaking, then curling in round the light. Something moves on every frame, but nothing passes through anything.

**Checked by a new two-body test:** every part of one body against every part of the other, on every frame. The reviewer's measuring script `moonmeasure.py`, mode `cross`, becomes `tools/twobody.py`.

## Light on the pale target

The target is a grey dummy at 0.8 grey, nearly white. Every glow turns it into a flat cream mass, and the fist and the gold crescent vanish against it.

**The colour.** It becomes a mid grey, about 0.42 with a slight cool tint. It stays a grey dummy, so it still reads as "the other one", but the effects' light can now brighten it without washing it out.

**The glows.** Each glow that sits on or near a body gets a size and brightness budget for the shot that shows it:
- the release flash at the fist as the crescent leaves (108 to 112, peaking on 109);
- the slice's halo (136 to 142);
- the gold squeeze in the sink-in.

**Acceptance on the stills:** on the stills of 143 and 235 the target's outline can be traced by eye, and on 235 the fist and the gold crescent too. Beyond the burst's own designed white frames, no frame is more than about a third white.

## The burst, and the fighter outside it

In the fourth version the fighter stood 3.5 to 11 studs from the burst's centre from 262 to 300, enclosed by its dome and floor ring.

**Direction.** The punch drives the crescent through the target, so the burst is aimed forward:
- its centre sits about a stud behind the target's back;
- the dome and the rings open around the target and down the line;
- the fighter, in front of it, is thrown back out of it.

**The fighter.** He is thrown back in an upright slide (the owner's knockback taste: bumper-car, upright, no ragdoll), fast in the first 10 frames and then sliding to a stop. His distance from the burst's centre stays larger than the dome's radius on every frame from 4 frames after the burst, checked from the dome's size curve.

**The falling moons.** The large still gold crescent that sat near the lens from 318 to the end is a falling moon that drifted next to the camera. The falling moons' spawn spread and speed are capped so none can come within 6 studs of the wide shot's eye, and no flat image stays in one place on screen.

## The crescent, a keyed prop

The crescent's flight was a straight line at constant speed, worked out in code. It becomes a prop keyed on Blender's timeline like the bodies and the camera.

**In the hand:** it follows the hand, through a Child Of constraint.

**The flight:** keyed pose by pose. Starting values:
- it leaves at about 50 studs a second and slows to about 40 by the hit;
- a gentle rise of half a stud, then a dip into the chest;
- a sideways curve of about a stud toward the camera's side and back, so the throw reads as a throw across the frame;
- upright, rolling a few degrees.

**The hit:** it is handed to the target's chest with a second Child Of constraint, keyed on, so it stays lodged and follows the body by construction.

**Sizes:** its size curve stays as the plan before, at about 5 studs while lodged, so its tips clear the floor.

**Export:** its track is baked and exported with the bodies, and `fx_moon.py` reads it instead of working out a path.

## Sound

**The kept sounds.** They are re-placed on the new frames, each with its loudest moment on its event frame:
- Cosmic Orb Charge 3 under the charge and the hold, cut dead at the release;
- the carian slash on the release;
- "Energy Clash" (the owner's pick C) on the slice;
- victim_impact on the punch;
- GlimpseOfPowerFinisherExplode on the burst;
- the twinkle as the moons fall.

**The leap.** It gets its own sound, one complete sound per event:
- a heavy push-off on the take-off: a low boom with air in it, the floor breaking;
- a rising air rush through the flight, loudest just before the landing.

The landing and the punch fall within a few frames of each other, so the punch's sound carries them, unless the leap's design separates them by more than 4 frames; then the landing gets its own short heavy thud.

**Finding them.** The leap's sounds are searched in Roblox's library with plain words across all creators ("dash boom", "launch", "super jump", "air rush", "whoosh rise", "ground break"), 30 or more results deep, with the creators who already gave good sounds first. They are recorded in the first Studio visit and ranked with `verdicts.py taste`. I pick by fit to the frames. Because the owner answered the slice quickly from an A/B/C film, the take-off gets the same small A/B/C film.

**The ending.** The burst's tail no longer runs past the picture's end. The afterglow is long enough for it, and alive (afterglow beat).

**Checks:**
- no digital silence while anything moves;
- the burst stays the loudest;
- the slice stands out at least 6 dB above whatever is still ringing under it.

## Method: keyed on Blender's timeline

Everything is made in Blender, following the project's proven pipeline (vault `08 Animation/06 Pipelines and Tooling/Blender Mastery 1`) and the owner's rule that cutscenes are animated pose by pose with curves, never worked out or typed as a stream of numbers.

1. **Prove the rig.** Run the rig's proofs (`animations/hand/build_rig.py`) before keying.
2. **One scene.** The fighter, the target, the crescent prop and the camera go in one `.blend` on one 60 fps timeline.
3. **Block.**
   - Key poses only, on their key frames, in Constant interpolation. Each pose is designed from the references (the beats below) and set joint by joint with the pose helpers (`ArmPlacer`, world-aimed strikes).
   - Render a key-pose board from the side and from the chosen camera, beside the reference frames.
   - I compare them side by side and list the differences before going on.
4. **Spline.**
   - Bezier with auto-clamped handles, then handles shaped where the spacing chart shows a hitch.
   - Overlap by offsetting the arms' and the head's keys two to four frames behind the chest, one curve per joint (the chest throws the arm).
   - Motion paths of the fist, the head and the torso are drawn and rendered once per beat to check the arcs.
5. **Feet.** The only thing solved on every frame is the legs, with the proven foot solver from `jab_right.py`: pin each sole, keep its heading, tilt the hips to level. No other in-betweens are worked out in code. The fourth version's blends on every frame from 131 to 159 are exactly what this forbids.
6. **Blender's own tools, used fully.**
   - **Tools.** The bodies, the prop and the camera are made in Blender 5.2 with the project's rig (`animations/hand/r6_rig.py`) and the pose helpers from `animations/hand/jab_right.py`, the route the approved jab took. The keys live in a saved `.blend` that can be opened and scrubbed in Blender itself.
   - **NLA layers.** The deliberate strain, press and shake pulses go on their own NLA layer above the base move, so the base stays clean, the pulses can be judged alone, and the wobble check reads both.
   - **Spacing.** It is checked with ghosted renders of the leap every second frame (onion skin) and with the motion paths above.
   - **Feet.** Blender's IK constraints were considered for them. The proven foot solver stays, because it is what made the jab's feet slide-free and level (`Blender Mastery 1`, three attempts recorded).
7. **Export.** Every frame is baked to `out/moon/bodies.json` (fighter, target, crescent, camera, lens), and the scene place is built from it.

## Checks before any film

**The rig and each body:**
- the rig's proofs;
- `bodycheck.py` for each body's own limb pairs;
- the knees (foot never in front of the top of the leg);
- the feet planted, no slide, no hover;
- the leg timing;
- roughness and flow (`smooth.py`, `flowcheck.py`);
- the pros' range (`bodystats.py`);
- wobble: `tools/wobble.py out/moon/bodies.json Fighter Target` counts each part's small back-and-forth reversals a second against the 152 pro clips. The fourth version's fighter was above the pros' worst tenth on three parts: torso 2.0 against 1.9, right arm 6.3 against 5.8, left leg 4.9 against 3.0. Every part must sit inside the pros' range. The likely cause is the fourth version's foot-pinning and shake layered on every frame, so shakes in the fifth are keyed as a few deliberate pulses, not as noise on every frame.

These read keyframe clips, so a converter from `bodies.json` to their format is built first. The reviewer found none existed.

**Between and around the bodies:**
- the new two-body test on every frame;
- the leap's torso speed printed against the reference's;
- the camera checks above;
- the sound checks above.

**The film:**
- the number of repeated frames in the assembled real-speed cut (below 5 percent);
- a still at every cut, to check that the side never changed.

**The review.** Only when all of these pass is the film sent, with the `piece-reviewer` run in the background on it.

## Filming

This PC renders the play test at 9 to 13 frames a second. At quarter speed that gives too few pictures for 60 a second: 112 of the fourth version's 390 frames were repeats, and the take juddered.

**Speed.** The fifth is filmed at Speed 0.15, 6.7 times slower.

**Two takes.** The recorder stops at 30 seconds, so the move is filmed in two takes:
- the first from the start to just past the cut into the leap shot;
- the second from just before that cut to the end.

They are joined exactly on that cut, so no seam shows.

**Lengths.** At 0.15 the first take, 0 to about 167, records about 19 seconds. The second, about 163 to 412, records about 28 seconds, close to the 30-second stop. If the afterglow ends up longer than about frame 420, the second take is split again at the cut into shot 5 (210), making three takes joined on cuts.

**Copy at once.** Each recording is copied out of the shared capture folder as soon as it stops.

## Studio visits

**No Studio:**
- the research;
- this plan;
- the Blender keys and their checks;
- the crescent prop;
- the effect changes;
- the converter and the two-body test;
- building the scene place;
- mixing;
- assembling the film.

**Studio visit 1** (one window through `studio.ps1`, closed after):
- search and record the leap's sound candidates;
- take the stills of every shot at Speed 0.02;
- film the leap alone (165 to 215) once at 0.15, as the picture for the take-off sound's A/B/C film.

**Owner:** picks the framings, and the take-off sound if they want to.

**Studio visit 2:** film the two takes at Speed 0.15, then close the window.

## What must be true (the acceptance check)

- **Story.** At real speed, a stranger can say: "he charged a moon, threw it, it cut into the other one, he crashed in and punched it through, and it blew up into little moons."
- **Camera.** It never changes sides. In every shot the fighter is on the left and the target on the right, and stills at every cut prove it.
- **Wind-up.** It reads as a coiled throw, with the strain facing the camera, the crescent growing and the body alive on every frame. No limb is held straight out.
- **Leap.** It reads as a crash: a loaded, readable push-off, a fast flight with speed that builds and then decays, a lead foot landing first and a straight fist in line with the chest. The take-off has its own sound.
- **Sink-in.** The fist, the arm and the gold crescent are visible on every frame. No part of one body enters the other.
- **White-outs.** None, beyond the burst's designed frames.
- **Burst.** The fighter is outside it from 4 frames after it fires.
- **Ending.** It is alive, and ends with the burst's tail.

## The timeline at a glance (supports the beats above; the prose is the plan)

| Frames | Beat | Shot | Sound |
|---|---|---|---|
| 0 to 12 | stand, breathing | 1 | |
| 12 to 44 | gather and coil, the crescent born on 14 and full in the hand by 44 | 1 | charge from 12 |
| 44 to 98 | the hold, strain pulses on 60 and 80 | 1, pushing in | charge rising |
| 98 to 104 | cock and plant | 1 | |
| 104 to 110 | the whip, release on 109 | 1, cut to 2 on 110 or 111 | the carian slash on 109 |
| 109 to 141 | the flight | 2 | |
| 141 | the slice | cut to 3 on 140 | Energy Clash |
| 141 to 165 | driven back, doubling over; the fighter turns off screen | 3 | |
| 165 to 189 | the load | 4 | |
| 189 to 193 | the take-off, the floor cracks | 4 | push-off boom on 193 |
| 193 to 213 | the flight, the punch firing over 208 to 213 | 4, cut to 5 on 210 or 211 | air rush |
| 213 | contact, the lead foot down | 5 | victim_impact |
| 213 to 267 | the sink-in, press pulses on 230, 245 and 258 | 5, creeping in | the punch ringing, near silence from 261 |
| 267 | the burst | cut to 6 (or the travelling shot, then 6) | GlimpseOfPowerFinisherExplode |
| 267 to 305 | the target thrown, the fighter blown back | 6 | the burst's tail |
| 305 to about 412 | the afterglow | 6 | the twinkle on 300, the tail ending |

About 6.9 seconds in all (the fourth version ran 6.4).

## What it needs from the project

**Tools to build, before keying:**
- **A converter** from `bodies.json` to the clip format that the body checks read (`smooth.py`, `flowcheck.py`, `bodystats.py`, `knees.py`, `leg_timing.py`).
- **The two-body test** (`tools/twobody.py`, from the reviewer's `moonmeasure.py`).
- **A crescent prop** in the Blender scene, exported with the bodies, read by `fx_moon.py`.

**Effect changes, in `fx_moon.py`.** These are new layers for new beats, built from the effect library and VFX Studio's textures per the owner's rule, never drawn by script:
- every timing follows the beats above;
- the wound's simmer;
- the release flash and the slice pop sized to their shots;
- the floor crack and dust ring at the take-off;
- the heel's dust and sparks at the landing skid;
- the glowing cracks on the target's chest through the sink-in;
- the burst aimed forward;
- the falling moons kept away from the camera;
- the target's colour.

**Library searches.** For the crack and the dust ring, I search the library first (the reference library's "MOVEMENT AFTERMATH" row describes the look). For the chest cracks, a crack texture (VFX Studio has crack and ground-crack textures to search). If nothing fits, I write the owner a texture request rather than making one.

**Sounds.** The leap's two sounds, searched and recorded in the first Studio visit.

**Unchanged:** the scenes place, `scenes.py` and the scene player. The stills use the player's existing Speed attribute at 0.02.

## What I am unsure of

**Height and pace of the leap.**
- **Height.** Whether 2 studs of rise reads as a crash or as too flat. The next step, if needed, is 3 studs, never back to 10.
- **Pace.** Whether 0.33 s in the air reads as fast enough. The fallback is a 16-frame flight with a streak.

**Release and pose choices,** settled on the key-pose board before splining:
- the release point: the real tangent release or the anime arm-pointing release;
- the free arm in the hold: wrapped across to the right hip, or the left hand bracing at the right shoulder.

**Whether the 0.9 s sink-in feels right with the effects in.** The owner picked it on stand-ins with a shake and no effects. The camera training session noted that with effects it may want to be longer.

**The doubled-over chest's height at contact.** It decides how far down the fist's line tilts. It is measured on the blocked target before the punch is keyed.

**What I cannot judge:**
- Real-speed feel, except from the assembled film.
- Sound by ear. The CLAP model names sounds but does not judge them.

## Questions and suggestions for the owner

This is a practice piece, so the build can start without answers. The plan above uses my picks where these are open.

1. **A cut to the fighter's face in the middle of the hold?** It allows a longer charge of 1.2 to 1.5 s, the anime way of building a hold. Without it, the hold stays 0.9 s in one shot. My pick: without it, unless you want it.
2. **The release.** A short shot travelling with the thrown target before the wide, as your saved camera taste describes, or the wide alone as you picked? Both are offered as stills.
3. **The slice's camera.** Shot 3 now stands about 12 studs back, so the glowing crescent no longer fills the frame. If you want it closer, say so at the stills.

**Suggestions of my own, already in the plan:**
- the glowing cracks spreading on the target's chest through the sink-in;
- the cracked floor and dust left behind at the take-off;
- the burst aimed forward through the target;
- the darker grey target.
