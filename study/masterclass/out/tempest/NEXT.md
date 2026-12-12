# Tempest M1 hit 4 (hopping roundhouse): where it stopped, 2026-12-06 night

- Eclipse is dropped (owner's universal rule). Hit 4 is now keyed in Blender: `animations/hand/tempest_round_blender.py`
  (run: `blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/tempest_round_blender.py -- <tag>`).
  Body = the approved retime's own key poses (R4p_eclipse_bake.json); feet = one hand-keyed control per foot (land, hold,
  lift, passing, plant) with a leg rig (Copy Transforms onto the control + Damped Track to a hip point keyed to the clip's
  own leg top); weight = additive NLA layer on the torso (onto the right foot 31-38, onto the left 45, centred 48).
- Latest build: B4c (`study/masterclass/out/tempest/B4c.json`, `animations/hand/tempest_round4_B4c.blend`). My own number
  checks pass: end = stance exactly, overlap 0.02, knee rule 0.32 (the stance's own), feet on the floor (-0.07 worst at 13),
  no skid, kicking foot sets down from 0.27 up. Not yet filmed, not yet reviewed, not shown to the owner.
- Still to look at: the leg top jumps 0.28 against the torso at frame 9 (the lock coming on during the hop).
- Next: film the string with B4c (sheets + real-speed film), run the `piece-reviewer` with review_tmp11's plan
  (rewrite its method lines for Blender), then show the owner. Only after approval: export to the game (clip `TmpHit4`, `plant`),
  upload, the four checks, commit, play test.
- Eclipse-era builds thrown away this round: R4i, R4j, R4k, R4m, R4n, R4p. The Eclipse project R4q was saved unfinished in
  `study/masterclass/M1s in Eclipse.rbxl` and is not used.
