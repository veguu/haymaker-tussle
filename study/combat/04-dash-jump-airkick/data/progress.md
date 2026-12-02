# Piece 4 progress (stopped 2026-11-26, the owner went to sleep)

Study place saved to Roblox as version 179 (build stamp `move-8`). Rojo for this folder was serving on port 34880 in the
session's terminal tab; start it again (`rojo serve default.project.json` in this folder) and have the owner Connect,
then check the stamp in Edit before any Play. Nothing is committed (owner decides).

## Done
- Mechanics, owner: "its good" (build move-8). Q dash (sharp, turn friction), Space bounce jump with air control,
  air kick (lunge down, landing bonus, server height prediction). Specs 221/0, 25 mutants all caught, Lune + Selene +
  StyLua clean. Studio checks: `studio_checks.md`. Owner's words: `owner_verdicts.md`.
- Art rules made universal (global CLAUDE.md "Art rules"): all anims/art in Blender; VFX from the library.
- Art order agreed: animations first. The air kick follows the OLD game's heel-down KickDown (owner pick); the jump
  clips come FIRST (owner pick) so the kick starts from their air pose and ends into their landing.
- Jump clips (follow the old Leap/Land, improved; owner pick), keyed in Blender by `art/jump_clips.py`
  (block -> owner approved the key poses -> spline): JumpUp (20 f), JumpAir (49 f loop), JumpLand (24 f).
  Owner on video v1: "Fix the foot slide first" -> the front foot now lifts and steps, the support foot is pinned
  (0.00 studs moved; the stepping foot drags its last 0.38 studs as it touches down). Owner on v2: "Yes, put it in
  Studio". Exported to `src/shared/JumpUp.luau`, `JumpAir.luau`, `JumpLand.luau` (in the saved place).
  Previews: `art/out/jump_preview_side_by_side_v2.mp4`; old clips: `art/old_clips/`.

## Next (in order)
1. Wire the jump clips in the client (NOT started): play JumpUp at take-off, JumpAir while airborne (over the Sprint
   legs), JumpLand on touchdown (lighter weight when landing running fast so the run's legs aren't frozen). Use the
   Locomotion route (ClipSequence.build + KeyframeSequenceProvider). Drive has `landed` callback and `jump.airborne`.
   Bump the build stamp, Studio check, then the owner's try.
2. Air kick animation (old KickDown, rebuilt by hand in Blender, from JumpAir's pose into JumpLand), then the dash pose.
3. VFX from the library, one approved layer at a time (dash burst + wind trail + particles; jump take-off and landing
   dust: FxKit.Tex.SwirlPuff is the approved dust; air-kick swing and hit). Ask the owner for dash / jump / landing
   references first (the vault library has none).
4. SFX: dash = sharp air-burst; kick hit = blunt and heavy; one designed sound per event.
5. report.md (brief's sections), and Field Notes lessons.
