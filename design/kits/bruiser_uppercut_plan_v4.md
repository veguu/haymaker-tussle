# Bruiser uppercut (BrzUp), plan v4: the restart after attempt 21

Written 2026-12-11 after the owner's restart. The owner said "Build straight through", so no plan review round. This
replaces plan v3 (`kit_moves_redo_plan.md` section 4.1) wherever they differ. What v3 says about game timing, entry,
launch and the effect and sound still holds. Why attempt 21 failed as a whole, the reviewer's findings and the owner's
words are in `bruiser_uppercut_status.md`.

## What the owner asked for this time
- **Stationary.** "the legs are stepping too forward for no reason. remember i dont want m1s to step you forward
  anymore, should just be stationary". The uppercut is thrown out of an M1's startup, so it stands still too.
  - Both soles stay on the stance's spots on every frame.
  - The rear heel may lift (about 0.15 at most), and the rear foot may turn on its ball (about 25 degrees at the drive).
  - The front heel may lift 0.05.
  - Nothing slides. The hips stay within about 0.15 of the stance in x and z.
- **The other arm.** "other arm looks so stiff in place". The left arm was glued by the face. It must act in every
  beat, the way a boxer's off hand works during an uppercut:
  - in the load it rides the chest's turn away and drops a little forward;
  - in the drive it pulls back tight to the chin as the right fist rises, the counter-pull that makes the right side whip;
  - after the hit it floats out a touch with the follow-through;
  - in the recovery it comes back to cover a beat before the right arm settles.
  - It moves 0.3 to 0.6 studs per beat in the head's space. It never covers the right fist from the game camera, and it
    never enters the head or chest.

## The body, beat by beat (60 fps, 45 frames, contact on 11, stance on 0 and 44)
Every number below is a starting value to pose toward by eye. The renders decide, not the numbers.

**The load, frames 0 to 8.**
- The hips move first, on frame 0. They dip about 0.08 and stay over the feet. Any dip the rigid legs can't take shows
  as the leg tops riding up into the torso, which the pros do (0.33 to 1.26). Allow up to 0.3.
- The chest starts on frame 1. It turns away from the target toward about 20 degrees past the stance and leans
  forward about 12 more (about 20 degrees from vertical in all).
- The head starts on frame 2. It stays on the target, so it turns on the neck against the chest, about 20 degrees.
- The right fist starts on frame 2 and drops down and back. By frame 8 it hangs by the right hip: the arm about 30
  degrees back past hanging and about 20 out, the fist near root (1.75, -0.9, +0.35). It clears the right leg by at
  least 0.15. Arm direction is judged in WORLD space from both cameras, never copied from a pro's chest-space arm.
- Turnarounds are staggered: hips on 6, chest on 7, fist on 8. The fist path at the bottom is a rounded U and never
  moves under 0.15 a frame between frames 2 and 11. That means no stop, unlike attempt 21's 0.01.

**The drive, frames 8 to 11.**
- The hips turn toward the target first, on frame 8.
- The chest whips through on frames 9 to 10, from 20 away to about 30 toward the target by 11, leaning back about 6.
- The right fist travels close to the body, past the belly. Its last two frames into contact go mostly UP: more rise
  than sideways travel on each. Speeds are about 0.6, 0.95 and 1.3 a frame, the fastest on 11.
- The rear heel lifts and its foot turns on its ball. The left arm pulls tight to the chin.

**Contact, frame 11.** The hit freezes here for 5 to 7 frames, so this is the frame that reads.
- Block it from the game camera FIRST, against the head's real place on that frame. The fist stands beside the head
  on its right, its whole block at least 0.3 clear of the head's right edge.
- With the hips put, the head's right edge sits near x 0.65, so the fist's centre goes near x 1.45, about y 1.1,
  z -1.8.
- The arm points about 40 to 45 degrees up and never enters the head.
- The chest is about 30 toward the target, and the head has started tipping back.

**Follow-through, frames 11 to 15.** The fist carries on up to overhead by 15, near (1.35, 2.0, -1.2), still clear of
the head. The head tips back about 10 by 13 to 15. The chest turns on about 5 more. The left hand floats out a touch.

**The hold, frames 15 to 22.** Alive, not a freeze. The fist rises about 0.1, then settles about 0.1. The chest keeps
drifting 3 to 5 degrees. The head comes level. The left hand breathes about 0.1. No part stops dead.

**The recovery, frames 22 to 38.** Weight first, arm last: hips on 22, chest on 24, right arm on 26. The fist is at
head height by 28, guard height by 34 and in the guard on 38. The left hand is back in its guard by about 34.

**The settle, frames 38 to 44.** Everything eases into the stance exactly.

## Legs and feet
- The feet are planted and keyed at their stance spots; only the heel lifts and the ball pivot above.
- The legs follow the torso. The hip line is chosen per key, near the stance, so each leg stays in its own fore-aft
  plane: no more than 6 degrees sideways, knee ahead of the foot.
- `study/masterclass/tools/leg_planes.py` gets a "hips stay put" search: dx and dz limited to ±0.15, the dip free, and
  the leg tops allowed 0.3 of ride-up. If a planned chest turn can't keep the legs in their planes, the turn comes down
  part of the way. The legs are never bent sideways to buy a bigger turn.
- The hips' place and turn are keyed on the same frames.

## Rig
Reuse `study/masterclass/tools/bruiser_up21_rig.py`:
- the hips empty, the planted feet with their snap, and the arm controls (fist and shoulder riding with the chest, every
  key an arm's length apart, Track To with the chest's side axis as up);
- head_to for the head;
- for the left arm, key_bone FK, or the same control rig if it needs the slide.

Keep nothing from attempt 21's keys: clear the action and the controls' keys before starting.

## Checks before the owner sees it
- `knees.py`: 0 clips on their heels.
- `smooth.py`: no stops between 2 and 11 and none in the hold, roughness at or under 1.73, no arm through the body.
- `leg_timing.py`.
- `bodystats.py`: lean, twist and head turn nearer the pros' middle half than attempt 21 (lean 20, twist 45, head 28).
- The report's legs: sideways at most 6, soles not moving, leg tops riding up at most 0.3.
- Arm in leg at least 0.15 clear, arm in head 0, the contact fist 0.3 clear of the head's right edge from the game
  camera, measured on frames 11 to 13.
- The left arm moves in every beat, measured in the head's space.
- Frames 0 and 44 equal the stance.

Then film at real speed from the game and side cameras, and supply an onion sheet of frames 6 to 15 and a side-by-side
with the pro twin 133421301201396 to the reviewer.
