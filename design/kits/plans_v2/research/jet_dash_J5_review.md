# Jet Dash J5: the independent review (2026-12-07), verdict RESTART

The owner's words on J3, which J5 was meant to answer: "animation lacks oomph, reads like a leaning slide". Earlier, about
all the Q mobility moves: they "feel the exact same as the shift dash".

J5 (commit 432d6c9, uploaded as InfT 91887384269691) was reviewed by the `piece-reviewer` agent from the real-speed film,
the frame sheets and the baked motion data. Its findings, most serious first:

1. **The flight is still a held leaning pose that slides (frames 10-31).** For 22 frames the top of the torso and the
   head move under 0.33 studs while the body speeds from 68 to 140 studs/s; between the two pushes (19-24) the top of
   the torso moves 0.09 studs. Against J3 (commit 7944fb3) at frames 20-32: the chest within about 7 degrees (J5 57-64,
   J3 50-60), the hands within about 0.5 studs, the trailing foot within 0.6. From the side, frames 10-32 are J3's
   outline: chest tipped, near arm lying along the torso hiding it, rear leg trailing at about 45 degrees, front leg
   hanging. The only changes are two hand lifts (0.46 studs at 16-19, 0.82 at 23-27) and an 8 degree chest surge at
   24-28; from the game camera the second push reads as the arms flapping up level with the shoulders, not a shove.
   All the new oomph is in frames 3-10 (0.12 s). It does not look like the Sprint (36-40 degrees, fists forward, legs
   cycling), but it looks like J3. **The rebuild must start from a new flight that changes shape with each push.**
2. **The hand-off at `free` (38) is broken in every full-length run.** The game fades the clip out over 0.2 s
   (AnimController FREE_FADE) and the clip keeps PLAYING during the fade, so its frames 38-50 (the wall stop) show:
   the chest 40 -> 15.6 (f43) -> 36.8 (f50), the head up 0.27 studs and down, at 80 studs/s; from 39 the feet sit under
   the hips on the floor and skate at body speed. Seen in the film, side 41-45 and behind 40-45. Tested with the Sprint
   at three different phases: the bob is in all three. **The run-off and the wall stop must be separate endings, so the
   stop never plays during a run.**
3. **A run cut short jumps the pose in one frame.** QClip.onRunEnd sets the clip's time to 38 from whatever flight frame
   it is on: hands, feet and legs jump 2.2-2.96 studs in one frame (a wall at frame 20 moves the left hand 2.81 studs).
   Inside the stop, sharp direction changes on all four limbs at 38 and on both arms and the left leg at 42; the left
   foot swings 3.6 studs in 4 frames (1.49 in one frame, 39-40); the left arm rolls 22 degrees about its length in one
   frame at 40 (good clips stay under about 17).
4. **Feet land in front of the knees.** knees.py: 51% of standing frames on the heel; the right foot 0.45-0.77 studs in
   front of its leg's top at 37-39, 0.11 above the floor (the first stride lands on its heel); the left foot 1.00-1.18
   in front at 41-45, more than the stance's own 0.85. NOTE: knees.py and leg_timing.py pick clips by NAME, smooth.py
   by id; the bake was named "J5", so `knees.py ... new` checked nothing and printed a false "0 clips stand on their
   heels".
5. **Feet slide in the stop and never plant in the run-off.** Wall stop (body still): the right foot hovers 0.08-0.16
   above the floor and slides back 1.24 studs over 38-42; the left lands at 43 and slides 0.24. Run-off: the first
   stride never lands before the fade (the right foot 0.11 above the floor at 37-38, still swinging forward).
6. **Limbs through each other.** The left arm inside the left leg by 0.10-0.23 at 8-12 and 25-30; the left leg's top
   pushed 1.0-1.42 studs up the front of the torso for 6-33 (25-35% of the leg inside the torso; the arm's top meets
   it); the legs through each other by 0.11-0.14 at 34-40; the right arm touching the right leg at 36.
7. **The wrong method.** animations/hand/jet_dash_blender.py builds headless from an empty scene: poses typed as
   numbers (pitch=67, wings(0.6, 0.34)), legs aimed at foot targets by a Python function instead of Blender IK, curve
   handles set by code, the overlap made by shifting keys in code, the "life" layer a formula loop; no IK or foot
   locking, no motion paths, no onion skin, no curve cleanup, all of which the plan's section 1 and the owner's Blender
   rule promise. J5 was made by editing J3's script, not rebuilt from the plan.
8. **The hands are not back before the body moves.** At frame 5 (set-off) the hands are still 0.7-0.9 studs in front of
   the hips; they pass behind only at 6-7.
9. **smooth.py: 4 near-stops (9, 15, 19, 27)** between the throw and the pushes; the left hand turns sharply at 16.
10. **Stance faults, not this clip's.** Frames 0-4 and 46-54 carry InfStance's own faults: the left foot 0.85 studs in
    front of its knee, the right fist 0.19-0.24 into the head, the soles 0.06-0.08 under the floor.

The J5 commit also rewrote the plan's acceptance line in the maker's own words; the owner's words are the standard.

**What the review could not check:** real-time viewing (it read every frame of both film halves and the data); the
game's speed push-in and camera lag (the film's camera is locked to the body); which Sprint phase the game is on at the
hand-off (the Sprint loops in the background); whether Roblox blends exactly like the film's script; real avatar
colours; A/D turning, S backwards and the air version (no film of them); taste (whether swept-back hands read as
pushed by fire before the effects exist).

Bodystats: 2 of 16 values outside the pros' range (hand travel 15.5 against 5-11; the pros are attack clips).
The reviewer's sheets and scripts: C:\Users\spicy\AppData\Local\Temp\claude\s\249024375432\scratchpad\review\

## The owner's verdict on J5 (2026-12-11) - this piece only, taste evidence for others

"dash looks super weird, looks so wobbly and shivery. think you went way too much on the whoe lively thing that it just
looks weird. too much salt ruins a dish"

What it points at in J5: the additive "life" layer (the hands' judder every 3 frames through the whole flight, 1 to 2.5
degrees, the feet drifting) and the two thrust pulses (arms snapping 14-18 degrees, the chest surging, the rear leg
kicking) read as wobble and shiver, not as power. For the re-plan: life and secondary motion are seasoning, used
sparingly and only where a beat needs them; the oomph must come from the main poses and their timing, not from
shaking. No continuous judder; any push must read as one clear change of shape, not a twitch.
