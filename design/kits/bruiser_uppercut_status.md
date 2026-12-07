# Bruiser uppercut (BrzUp): where it stopped, 2026-12-06 just before midnight

**State:** attempt 15 is keyed in BLENDER, passes every check, and was sent to the owner as a film. The `piece-reviewer` agent was started on it, and its verdict had not come back when the session stopped. **Run the reviewer again first** (same brief: the film, the sheet, the bake, both reference sheets, plan section 4.1, the Repeat Mistakes Checklist).

## Files
- Poses, built from principles (not copied): `study/masterclass/tools/bruiser_pose.py BrzUp`. Its docstring lists the six principles and the references they were learned from. It refuses any key where a leg leaves its hip, an arm slides too far off the shoulder (over 1.15, or 1.5 on breakdown frames 10 and 12), or an arm sits inside the body.
- Blender keying: `blender -b --factory-startup --python study/masterclass/tools/bruiser_blender.py -- BrzUp`, run from the repo root.
  - Uses the project's R6 rig (`animations/hand/r6_rig.py`).
  - One bezier f-curve per channel, with Auto handles on the through-keys 10, 11 and 12.
  - The feet are solved from the stance spots on every frame: the knee slides forward, as the old foot lock did.
  - Writes `animations/hand/bruiser_BrzUp.blend` and `study/masterclass/out/bruiser/BrzUp_bake.json`.
- Film and sheet: `study/masterclass/out/bruiser/BrzUp_film.mp4` and `BrzUp_sheet.jpg`.

## Checks on attempt 15
- Roughness is 0.051 per unit of top speed. The approved punches are 0.040 to 0.054, the pros' uppercuts 0.073 to 0.088.
- No foot ever sits in front of its knee.
- No arm goes through the body.
- The parts peak within 1 frame of each other.
- The off-hand travels 5.9 studs, inside the pros' middle half.
- The fist's speed into the hit is 0.94, 1.35, 1.19 (the hit is at 88% of the top speed), then 0.94, 0.54, 0.24 after it. The approved uppercut is 1.37, 1.36, then 1.06, 0.54, 0.30.
- Open: the right arm rolls 23 degrees in one frame at frame 8, where `smooth.py` puts the edge for good clips at about 17. Pro uppercuts roll 43 to 55.

## Next
1. The reviewer's verdict. If it says restart, rebuild from the plan and the principles, not from this file.
2. Get it into the game: write the clip through `animations/hand/export_study_clip.py` (or the KitMoves path `to_game.py` uses), then upload. Commit and push without asking; never publish.
3. Then the uppercut's effect and sound, then Slam, Ctr, Dash, R, T the same way, then the other kits.

## Thrown away this session (attempts 10 to 14, before the owner dropped Eclipse)
- 10: the arm went through the body (the fist was posed across the face).
- 11: a dead stop after the hit and another in the hold.
- 12: the body's turn all ended on the hit.
- 13: the follow-through was too short for the hit's speed.
- 14: an L-shaped fist path (a rigid arm swung from hanging to standing points straight forward halfway).

Also fixed in Eclipse's helper: a "carry" leave speed, and the bake collector, which was cutting quotes at piece joins. Neither matters now that Eclipse is dropped.
