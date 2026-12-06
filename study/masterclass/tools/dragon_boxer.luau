-- The Dragon's basic string (the owner, 2026-12-06: "A, Boxer's order"). Plain regular hits: the Boxer's four APPROVED punches,
-- from their uploaded animations, untouched in the middle, thrown from the Dragon's own stance (gold/anim/stance_dragon.json),
-- each settling back into it:
--   hit 1  his left jab       124418989579511, frames 3 to 28 onto 3, stance at 44 (starts from the stance)
--   hit 2  his right jab      126572193274244, frames 0 to 30, stance at 46
--   hit 3  his left hook      106250553055691, frames 0 to 30, stance at 46
--   hit 4  his straight right 96365922229306,  frames 0 to 40, stance at 58
-- Arms, torso and head only; the legs are keyed in the stance at the start and the end (Core/Legs steps them in the game).
-- The Muay Thai plan it replaces (push kick, two elbows, a knee) broke "no kicks mid combo" and had no approved elbows.
-- Projects "Dragon v2 hit 1" to "4" in "M1s in Eclipse.rbxl" (hit 2's first try left its keys in hit 1's project, harmless:
-- each hit was baked from its own rig). The same build as study/masterclass/tools/trickster_boxer.luau with this stance:
local STANCE = {
	Head = { 0, 0, 0, 0.96989, -0.24182, 0.02879, 0.24341, 0.96635, -0.08311, -0.00772, 0.08763, 0.99612 },
	["Left Arm"] = { -0.91, -0.28999, -0.28, -0.69632, 0.69632, -0.174, -0.71417, -0.69632, 0.07144, -0.07141, 0.174, 0.98215 },
	["Left Leg"] = { 0.09, 0.11, -0.00999, 0.96387, 0.22217, 0.14694, -0.23311, 0.97049, 0.06177, -0.12889, -0.09378, 0.98721 },
	["Right Arm"] = { 0.7, -0.25999, -0.27, -0.74831, -0.64502, 0.15488, 0.65959, -0.74831, 0.07047, 0.07045, 0.15489, 0.98541 },
	["Right Leg"] = { 0.09, 0.12, -0.02, 0.97581, 0.16277, 0.1459, -0.17761, 0.97949, 0.09517, -0.12743, -0.11877, 0.98471 },
	Torso = { 0, 0, -0.02, 0.96124, 0.27563, -0.00488, -0.27568, 0.96111, -0.01675, 8e-05, 0.01746, 0.99985 },
}
return STANCE
