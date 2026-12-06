# The Beast's basic string as claw slashes (plan, waiting for the owner)

The owner, 2026-12-05, after the Beast's hook, hook, hook, straight string: "the punches seem to shallow. maybe restart, i think for beast itd be better if the hits were like claws, ass if u were wovlerine or something. so like slashes with claws".

## What is wrong now and how to tell

The hooks are the Boxer's approved punches: each fist arrives at the target's chest and stops there, then comes back the way it went. That is right for a punch. For a beast it reads as shallow, because nothing passes through the target: the hand touches and returns. You can see it in the side view of `study/masterclass/Beast M1 string.mp4`. At each hit the fist holds about 3.3 studs out for close to 19 frames, then retracts. A claw has to cut: the hand comes from one side of the target and leaves on the other, and the strike frame is the middle of the swing, not its end.

This also replaces the Lethwei plan in `gold/anim/beast.py` (two hooks, a grab into a knee, an overhand). The owner's latest answer wins over the 2026-12-02 rule that every kit is a real martial art. That rule was a reaction to me inventing claw rakes unasked. This time the owner asked for claws. The game rules already suit them: in `CombatConfig.luau` the Beast is "short and wide: swipes, not punches" (Reach 0.9, Width 1.3, Arc 120). `src/client/Fx/BeastFx.luau` already has claw effects built from the owner's claw references (MilkCup-VFX "Claw Slash VFX", IuAK5xNAGjY).

## What it is based on

- **Research (game example):** Marvel Rivals' Wolverine, "Savage Claw". His basic attack is four quick slashes about 0.27 s apart, and the fourth has a longer pause after it (0.84 s). It has very short reach, so he fights close. I studied the gameplay video 2NYfQWb3mnY at 10 frames a second:
  - Each slash is a long diagonal arc that crosses his whole body. The hands alternate and the arcs alternate up and down: a rising cut from low on one side to high on the other, then a falling cut the other way.
  - He stays low and leans in, with his head forward over the target.
  - The arm finishes far past the target, behind and to the side, then comes back.
  - Each cut leaves three thin parallel white arcs in the air.
- **Real-world basis, for the realism rule:** knife and kerambit fighting (Filipino Kali's angles of attack). The forehand cut goes high outside down across, and the backhand comes back the other way. The cutting hand never stops at the target. This keeps it a believable way to fight, not random swipes.
- **Invention:** the both-hands finisher, and adapting all of this to an R6 body.
- **R6 game clips:** none in the banks are claws. The closest are sword slash strings:
  - "Slash1" to "Slash5", one animator's string.
  - The "Combat System" swing sets.

  Their chests turn 150 to 300 degrees, far more than you liked for M1s.

## The string, hit by hit (starting values)

The Beast keeps its own crouched stance, its timing (a press every 17 frames, the strike on frame 10, the finisher on frame 14) and its stepping legs from Core/Legs. Every slash is one move of the whole body: the chest and hips turn into the cut, about 40 to 60 degrees, not more. The body leans 15 to 20 degrees forward and stays low. The other hand stays up by the face as a guard.

1. **Left hand, falling cut.**
   - **Wind-up, frames 0 to 6:** the hand cocks up and out to the left, level with the ear, claws pointing up and back.
   - **Cut, frames 6 to 13:** it cuts down and across, through the target's chest on frame 10.
   - **Follow-through:** it ends low by the right hip, about 1.5 studs past the centre line.
   - **Recovery:** it rises back to guard over the remaining frames.
2. **Right hand, rising cut.** It starts where hit 1 leaves the body. The hand drops low behind the right hip, then rips up and across through the chest on frame 10, and finishes high above the left shoulder. This is the mirror of hit 1's direction, like Wolverine's up and down pairs.
3. **Left hand, falling cut again,** a little flatter than hit 1 (more across than down), so the string doesn't repeat itself exactly.
4. **Finisher: both hands, an X.**
   - **Wind-up:** both hands go up and back beside the head.
   - **Cut:** the Beast takes a small step in, and both claws come down and across each other through the chest on frame 14, forming an X.
   - **Follow-through:** the arms finish crossed low in front.
   - **Recovery:** they come back to guard over about 40 frames, turning the chest home 30 degrees or less every 3 frames.

## Building it

Every animation is keyed in Eclipse.

- **Recommended:** first film the real R6 slash strings from the banks, unchanged and numbered, so you can pick the body motion. If one fits, keep it whole and only mirror alternate hits, fit the stance, and calm the rotation. Two past rounds showed that new arms on a borrowed body fail, and a whole real clip works.
- **If none fits:** key the four slashes fresh in Eclipse, the whole body together, from the Wolverine study.

## Questions for the owner

1. Should the claws be visible as a model? I suggest yes: three short blades per hand, modelled in Blender, grey with a texture, welded to the hands only when the Beast is equipped. The alternative is claws that show only as slash trails.
2. Are the alternating hands right (left down, right up, left down, both-hand X)?
3. For the finisher, the both-hands X, or one big rising rake?
4. Should the slash trails and hit effects (three parallel claw marks, from the existing BeastFx) come after the animation is approved? I suggest after.
5. Do you have a Roblox claw reference? If not, I'll work from Wolverine.

## Acceptance check

Watch the side view at real speed:
- Each hand must pass through the target's chest and finish well past it, never stop at it.
- The cuts alternate direction.
- The body stays low and leans in.
- The chest never turns more than about 60 degrees per hit.
- The finisher's recovery is not snappy (30 degrees or less every 3 frames).

From behind, the camera should read four distinct slashes, each a clear diagonal or X, at thumbnail size.
