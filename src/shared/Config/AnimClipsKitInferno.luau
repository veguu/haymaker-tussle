--!strict
-- AnimClipsKitInferno - the Inferno's own clips (design/kits/elemental_kits_blueprint_v1.md section 5), KEYED in Eclipse
-- Animator on an R6 rig: the projects are saved in the place (ServerStorage."Eclipse Animator Saves", one per clip, by
-- these names) and these are their keys, which Shared/KitClipBake turns into frames exactly as Eclipse plays them.
-- Each key: { frame at 60 fps, "<easing to the next key>", { joint = { rx, ry, rz, px, py, pz } } } (the Transform).
-- Reviewed from behind, the side and above, frozen on the key frames (2026-12-02), feet checked on the floor.
--
--   InfHit1   lead hook: a short load away, the shoulders turned through 55 degrees, a wide flat swing (strike 7)
--   InfHit2   rear hook back the other way, at body height (strike 7)
--   InfHit3   lead shovel to the body, sunk 0.3 studs with the feet kept on the floor (strike 7)
--   InfHit4   the finisher: the rear arm loops over the top and drives down onto the target, a 13-frame hold (strike 11)
--             (also the charged punch: a charged M1 is the same hit, stronger, never its own move)
--   InfR      the Fireball: drawn to the hip with the lead hand reaching, a 2-frame thrust, held (strike 13)
--   InfT      the Blastoff: a crouch, then thrown up with the arms flung out in a V and the knees tucked

-- The Boxer's guard: every Inferno punch starts and ends in it, so the chain flows out of the current stance.
local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}

return {
	InfHit1 = {
		frames = 30,
		strike = 7,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				3,
				"Sine/Out",
				{
					["Torso"] = { 9, 3, 16, 0.05, 0.08, 0.04 },
					["Head"] = { -4, 0, -14, 0, 0, 0 },
					["Right Arm"] = { -7.564, 2.755, 160.1, 0.6, -0.775, -0.62 },
					["Left Arm"] = { -8, 52, -112, -0.45, -0.3, -0.4 },
					["Right Leg"] = { 2, -16, -4, -0.05, -0.02, 0 },
					["Left Leg"] = { 1.5, -16, -22, -0.05, -0.02, 0 },
				},
			},
			{
				7,
				"Cubic/Out",
				{
					["Torso"] = { 10, -8, -55, -0.1, -0.18, 0.02 },
					["Head"] = { -4, 0, 42, 0, 0, 0 },
					["Right Arm"] = { -7.564, 2.755, 160.1, 0.5, -0.85, -0.72 },
					["Left Arm"] = { 0, 12, -104, -0.35, -0.05, -0.2 },
					["Right Leg"] = { -18, 46, 22, 0.25, 0.12, -0.15 },
					["Left Leg"] = { 14, 48, -30, 0.28, -0.06, -0.16 },
				},
			},
			{
				17,
				"Sine/InOut",
				{
					["Torso"] = { 10, -8, -63, -0.11, -0.2, 0.02 },
					["Head"] = { -4, 0, 48, 0, 0, 0 },
					["Right Arm"] = { -7.564, 2.755, 158, 0.48, -0.87, -0.74 },
					["Left Arm"] = { 0, 2, -101, -0.35, 0, -0.2 },
					["Right Leg"] = { -21, 50, 25, 0.27, 0.13, -0.16 },
					["Left Leg"] = { 16, 52, -32, 0.3, -0.07, -0.17 },
				},
			},
			{ 30, "Sine/InOut", G },
		},
	},

	InfHit2 = {
		frames = 30,
		strike = 7,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				3,
				"Sine/Out",
				{
					["Torso"] = { 9, -3, -26, -0.05, 0.08, 0.04 },
					["Head"] = { -4, 0, 20, 0, 0, 0 },
					["Right Arm"] = { -8, -50, 114, 0.45, -0.3, -0.4 },
					["Left Arm"] = { -7.564, -2.755, -160.1, -0.85, -0.635, -0.68 },
					["Right Leg"] = { 2, 14, -4, 0.05, -0.02, 0 },
					["Left Leg"] = { 1.5, 14, -22, 0.05, -0.02, 0 },
				},
			},
			{
				7,
				"Cubic/Out",
				{
					["Torso"] = { 14, 8, 48, 0.1, -0.18, 0 },
					["Head"] = { -6, 0, -40, 0, 0, 0 },
					["Right Arm"] = { 0, -12, 90, 0.35, -0.05, -0.25 },
					["Left Arm"] = { -7.564, -2.755, -160.1, -0.8, -0.85, -0.7 },
					["Right Leg"] = { 4, -40, -2, -0.05, 0.02, -0.05 },
					["Left Leg"] = { -2, -40, -26, -0.05, 0.02, -0.05 },
				},
			},
			{
				17,
				"Sine/InOut",
				{
					["Torso"] = { 14, 8, 56, 0.11, -0.2, 0 },
					["Head"] = { -6, 0, -46, 0, 0, 0 },
					["Right Arm"] = { 0, -2, 88, 0.35, 0, -0.25 },
					["Left Arm"] = { -7.564, -2.755, -158, -0.8, -0.87, -0.72 },
					["Right Leg"] = { 4, -46, -2, -0.06, 0.02, -0.06 },
					["Left Leg"] = { -2.5, -46, -27, -0.06, 0.02, -0.06 },
				},
			},
			{ 30, "Sine/InOut", G },
		},
	},

	InfHit3 = {
		frames = 30,
		strike = 7,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				3,
				"Sine/Out",
				{
					["Torso"] = { 13, 0, 18, 0, 0.05, -0.12 },
					["Head"] = { -8, 0, -14, 0, 0, 0 },
					["Right Arm"] = { -7.564, 2.755, 160.1, 0.6, -0.775, -0.62 },
					["Left Arm"] = { -12, 22, -38, -0.3, -0.2, -0.3 },
					["Right Leg"] = { 2, -14, -4, 0, 0.12, 0 },
					["Left Leg"] = { 1.5, -14, -24, 0, 0.12, 0 },
				},
			},
			{
				7,
				"Cubic/Out",
				{
					["Torso"] = { 20, -4, -34, 0, -0.1, -0.28 },
					["Head"] = { -12, 0, 28, 0, 0, 0 },
					["Right Arm"] = { -7.564, 2.755, 160.1, 0.6, -0.8, -0.65 },
					["Left Arm"] = { 0, -10, -76, -0.1, -0.2, -0.3 },
					["Right Leg"] = { 3, 30, 12, 0.05, 0.2, 0.1 },
					["Left Leg"] = { -1, 28, -20, 0.05, 0.26, 0 },
				},
			},
			{
				17,
				"Sine/InOut",
				{
					["Torso"] = { 18, -4, -40, 0, -0.1, -0.24 },
					["Head"] = { -11, 0, 32, 0, 0, 0 },
					["Right Arm"] = { -7.564, 2.755, 158, 0.6, -0.8, -0.66 },
					["Left Arm"] = { 0, -14, -84, -0.1, -0.2, -0.3 },
					["Right Leg"] = { 3, 35, 10, 0.05, 0.18, 0.1 },
					["Left Leg"] = { -1, 33, -21, 0.05, 0.22, 0 },
				},
			},
			{ 30, "Sine/InOut", G },
		},
	},

	InfHit4 = {
		frames = 42,
		strike = 11,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				5,
				"Sine/Out",
				{
					["Torso"] = { 2, -2, -28, 0, 0.12, 0.06 },
					["Head"] = { -2, 0, 22, 0, 0, 0 },
					["Right Arm"] = { -18, -22, 178, 0.45, -0.3, -0.45 },
					["Left Arm"] = { -7.564, -2.755, -150, -0.8, -0.6, -0.6 },
					["Right Leg"] = { 2, 22, -6, 0, -0.02, 0 },
					["Left Leg"] = { 1.5, 22, -22, 0, -0.02, 0 },
				},
			},
			{
				9,
				"Quad/In",
				{
					["Torso"] = { 10, 4, 18, 0.05, -0.05, -0.04 },
					["Head"] = { -6, 0, -14, 0, 0, 0 },
					["Right Arm"] = { -6, -12, 142, 0.4, -0.2, -0.35 },
					["Left Arm"] = { -7.564, -2.755, -156, -0.85, -0.65, -0.65 },
					["Right Leg"] = { 3, -10, -2, 0, 0.05, 0 },
					["Left Leg"] = { 0, -10, -24, 0, 0.05, 0 },
				},
			},
			{
				11,
				"Cubic/Out",
				{
					["Torso"] = { 16, 6, 42, 0.08, -0.28, -0.1 },
					["Head"] = { -10, 0, -36, 0, 0, 0 },
					["Right Arm"] = { 0, -6, 80, 0.38, 0.1, -0.3 },
					["Left Arm"] = { -10, -6, -176, -0.85, -0.75, -0.6 },
					["Right Leg"] = { 6, -40, 10, 0, 0.22, 0.08 },
					["Left Leg"] = { -6, -38, -24, 0, 0.02, 0 },
				},
			},
			{
				24,
				"Quad/InOut",
				{
					["Torso"] = { 18, 6, 46, 0.09, -0.3, -0.11 },
					["Head"] = { -11, 0, -39, 0, 0, 0 },
					["Right Arm"] = { 0, -8, 76, 0.38, 0.12, -0.3 },
					["Left Arm"] = { -10, -6, -174, -0.85, -0.75, -0.6 },
					["Right Leg"] = { 6, -44, 10, 0, 0.22, 0.08 },
					["Left Leg"] = { -6, -42, -25, 0, 0.02, 0 },
				},
			},
			{ 42, "Sine/InOut", G },
		},
	},

	InfR = {
		frames = 50,
		strike = 13,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				11,
				"Quad/In",
				{
					["Torso"] = { 6, 2, -42, 0, 0.12, -0.05 },
					["Head"] = { -4, 0, 38, 0, 0, 0 },
					["Right Arm"] = { -6, 4, -28, 0.15, 0.15, 0.2 },
					["Left Arm"] = { 0, 12, -96, -0.3, 0, -0.2 },
					["Right Leg"] = { 2, 34, 6, 0, 0.06, 0.05 },
					["Left Leg"] = { 1.5, 32, -24, 0, 0.06, 0 },
				},
			},
			{
				13,
				"Cubic/Out",
				{
					["Torso"] = { 12, -2, 34, 0, -0.22, -0.06 },
					["Head"] = { -6, 0, -28, 0, 0, 0 },
					["Right Arm"] = { 0, -4, 92, 0.42, -0.1, -0.32 },
					["Left Arm"] = { -10, -6, -150, -0.8, -0.6, -0.6 },
					["Right Leg"] = { 4, -32, 6, 0, 0.1, 0.05 },
					["Left Leg"] = { -2, -30, -26, 0, 0.08, 0 },
				},
			},
			{
				24,
				"Quad/InOut",
				{
					["Torso"] = { 12, -2, 38, 0, -0.24, -0.06 },
					["Head"] = { -6, 0, -31, 0, 0, 0 },
					["Right Arm"] = { 0, -4, 90, 0.43, -0.1, -0.33 },
					["Left Arm"] = { -10, -6, -148, -0.8, -0.6, -0.6 },
					["Right Leg"] = { 4, -35, 6, 0, 0.1, 0.05 },
					["Left Leg"] = { -2, -33, -27, 0, 0.08, 0 },
				},
			},
			{ 50, "Sine/InOut", G },
		},
	},

	InfT = {
		frames = 40,
		strike = 11,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				7,
				"Quad/In",
				{
					["Torso"] = { 22, 0, 0, 0, 0, -0.45 },
					["Head"] = { -14, 0, 0, 0, 0, 0 },
					["Right Arm"] = { -10, 0, -30, 0.1, 0.1, 0.1 },
					["Left Arm"] = { -10, 0, 30, -0.1, 0.1, 0.1 },
					["Right Leg"] = { 0, 0, 24, 0, 0.42, 0 },
					["Left Leg"] = { 0, 0, -24, 0, 0.42, 0 },
				},
			},
			{
				11,
				"Cubic/Out",
				{
					["Torso"] = { -12, 0, 0, 0, 0, 0.1 },
					["Head"] = { 10, 0, 0, 0, 0, 0 },
					["Right Arm"] = { -145, 0, 0, 0, 0, 0 },
					["Left Arm"] = { -145, 0, 0, 0, 0, 0 },
					["Right Leg"] = { 0, 0, -16, 0, 0, 0 },
					["Left Leg"] = { 0, 0, 16, 0, 0, 0 },
				},
			},
			{
				20,
				"Sine/Out",
				{
					["Torso"] = { 14, 0, 0, 0, 0, 0 },
					["Head"] = { -6, 0, 0, 0, 0, 0 },
					["Right Arm"] = { -110, 0, 0, 0, 0, 0 },
					["Left Arm"] = { -110, 0, 0, 0, 0, 0 },
					["Right Leg"] = { 0, 0, 62, 0, 0.35, -0.35 },
					["Left Leg"] = { 0, 0, -62, 0, 0.35, -0.35 },
				},
			},
			{
				40,
				"Sine/InOut",
				{
					["Torso"] = { 10, 0, 0, 0, 0, 0 },
					["Head"] = { -4, 0, 0, 0, 0, 0 },
					["Right Arm"] = { -95, 0, 0, 0, 0, 0 },
					["Left Arm"] = { -95, 0, 0, 0, 0, 0 },
					["Right Leg"] = { 0, 0, 40, 0, 0.2, -0.2 },
					["Left Leg"] = { 0, 0, -40, 0, 0.2, -0.2 },
				},
			},
		},
	},
}
