# Flashover: the Inferno's ultimate

**REPLACED (2026-12-02).** This plan was built and the owner rejected its shape: "i want the finisher to be very fast but this one has a multi hit combo. i just want a finishing move thats all", "the punch isnt hitting the torso and the victim is crouching for some reason", "the sfx and the weird crack textures on the enemy and player look weird". What is in the game is ONE punch, 3.15 s with the throw: see the top of `src/shared/Core/UltimateFlashover.luau`. The plan below is kept as the record.

A flashover is the moment in a house fire when a whole room gets so hot that everything in it ignites at once. That is the move: the Inferno puts heat INTO someone with one punch, nothing happens for a moment, then a kick sets it all off.

## Length

The owner: "i want the ultimates to be a little shorter from now on, the current one is a little too long", with the Benimaru clip (`tTUEM9KdxfQ`) as the length to aim for. In that clip the first 3.5 seconds are dialogue. The finisher itself, from the eye close-up to the end of the red screen, runs 3.5 to 9.1 s: **5.6 seconds**. Haymaker Rush runs 6.85 s plus a 1.3 s throw, 8.15 in all.

Flashover is **5.6 seconds from the press to the ring-out**: 4.3 s of cutscene and the same 1.3 s throw. 5.6 s becomes the limit for every new ultimate.

## What it is based on

- **The order of events and the pacing: Benimaru's Crimson Moon** (sent by the owner). A hand goes into a chest that is cracked into glowing plates (3.75 s). A gold ring opens. It lights a second time, hotter and blue (4.5 s). A white screen holds (5.5 s). Then the body is a black shape split by burning cracks, shedding black rocks on white (7.1 s), and a red wash sweeps up from the bottom (8.4 s).
- **The Roblox example of the same kind of move: Heroes Battlegrounds "Azure Flames"** (sent by the owner, `design/cutscene-study/02`). It has a fire finisher on a blocky dummy, low cameras, travel shown by a trail at the start and a ring at the end, and the victim already moving on the frame after each hit.
- **The fighting:** kickboxing, like the rest of the kit. A straight punch to the solar plexus really does have a delay: the person stands there for a second before it drops them. That is the quiet beat. The round kick that ends it is the kit's own M1 finisher, so it looks like the same fighter.
- **My inventions:** the kick as the trigger (Benimaru only uses the hand), the fire under the foot for the dash, and the name.

## Beat by beat

**1. The light (0.00 to 0.40).** The camera is low and close behind the Inferno's right leg, looking past it at the target, who is small in the distance. He is in his normal kickboxing guard, hands at the chin. Fire catches at the rear foot and climbs the shin. The camera creeps in. This tells you which leg to watch. He does not shout, flex or raise his arms.

**2. The step-in (0.40 to 0.72).** Cut to over the target's shoulder, camera still. A small blast kicks off under the Inferno's rear foot and he comes straight at the lens, body low and leaning forward, fists still up, leaving a line of fire on the floor. The travel is always shown, never a teleport. The same blast is his Blastoff, so it belongs to the kit.

**3. Two quick punches (0.72 to 1.30).** One held shot from his right side, low, both fighters in frame and about a body's height apart. A jab snaps the head back at 0.85. A lead hook turns it at 1.10. Both are the size of ordinary M1s: they only exist to open the guard. Each has its normal hit sound.

**4. The plant (1.30 to 2.30).** He drops his level and drives the rear straight into the middle of the torso, landing at 1.50. The target folds over the fist. The accepted ink-burst frames flash for a tenth of a second right after it lands. Then the camera is behind his right shoulder, square to the chest, and holds while it drifts in slowly. Cracks spread out from the fist across the torso and glow orange. One gold ring opens behind them. At 2.05 the cracks light again, white with blue edges, and sparks start to leak. The fist never moves; the target's legs give slightly.

**5. The quiet (2.30 to 2.80).** He pulls the fist out and steps back into his guard, hips wound up. The target stays standing, head down, glow fading to one small point in the chest. Every sound is cut except a low swell that started when the punch landed. The camera is low, wide and nearly still. This is the only calm moment, so it has to be truly calm: no fire, no shake.

**6. The kick (2.80 to 2.95).** The rear shin comes round into that point of light, landing at 2.90. From the side you see the standing foot turn, the hips come through and the torso lean away, with the leg level at chest height. One arc of fire follows the shin. The wind-up was done in the quiet, so this is nothing but the hit.

**7. The flashover (2.95 to 3.75).** The world behind them goes white. The target is a black shape folded round the shin, split by burning cracks, with black chunks breaking off and splitting as they fly. It moves away slowly the whole time and never freezes. The swell's boom lands exactly here. This white-and-black picture is the second impact frame, so nothing is drawn on top of it and both fighters stay readable.

**8. The throw (3.75 to 5.60).** A wall of fire sweeps up the screen from the bottom in about a tenth of a second. Behind it the arena is back, lit red. The camera is low behind the Inferno, in line with the throw, and the target leaves like a comet with a tail of fire and black smoke. The existing ring-out flight takes over at 4.30. The Inferno puts his foot down, gets his hands back up, and the player has control again.

## What it must not look like

A row of separate poses, a superhero stance, or a flamethrower. The screen is never filled with fire while a hit lands. It must not be slower than the plan to "make room": if a beat needs more time, another beat loses it.

## What it needs

- **Animation:** one whole-body clip for the Inferno and one for the target, keyed in Eclipse, starting from the kit's own jab, hook and round kick keys. That is 2 of the 90 free animation slots. They need uploading, which I'll ask about separately.
- **Effects:** all from the library. The cracks are `VsCrack` and `VsCrackWeb`; the fire is the approved Inferno explosion, the fire pillar and the white flame flipbooks, tinted. Nothing new is made.
- **Sound:** the Benimaru-shaped swell and boom already uploaded for Haymaker Rush, started 0.2 s in so the boom meets the kick, plus the kit's fire launch and normal hits. Nothing new.
- **Code:** a second timeline in `Core/Ultimates`. The system already falls back to Haymaker Rush for kits without their own, so nothing else changes.

## Haymaker Rush gets shorter too

The owner called it too long, so it drops from 8.15 s to about 6.3 s without changing any hit: 9 flurry punches instead of 16 (0.9 s), a quicker opening before the flash step (0.25 s) and a shorter sink on the last punch (1.6 s down to 0.9 s). The sink was made longer in November because the last punch "happens too fast", so it is cut by less than half and stays slow.

## Not sure yet

- The solid black body in beat 7 is the riskiest part. Roblox has a black fill for characters, but the cracks must sit on top of it. If that fails, the body stays in its own colours with bright cracks.
- The target can start anywhere from close up to across the arena. The step-in takes the same 0.32 s either way, so a long one will look much faster.

## How to judge it

Play it once at full speed, then ask:

1. Could you say what happened? ("He punched heat into them, then kicked it off.")
2. Did you notice the quiet before the kick?
3. Is the kick clearly the biggest moment?
4. Did it feel as short as the Benimaru clip? A stopwatch from the press to the ring-out should read 5.6 s.

I'll film it and lay it beside the Benimaru and Azure Flames frames before you see it.
