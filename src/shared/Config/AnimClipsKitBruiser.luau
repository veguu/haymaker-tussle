--!strict
-- AnimClipsKitBruiser - the Bruiser's own clips (design/kits/elemental_kits_blueprint_v1.md section 11), KEYED in Eclipse
-- Animator (projects saved in the place under these names); Shared/KitClipBake turns the keys into frames exactly as
-- Eclipse plays them. Each key: { frame at 60 fps, "<easing to the next key>", pose }. Feet measured within 0.23 studs
-- of the floor on every grounded key (2026-12-02); the charge's stride lifts a foot on purpose.
--
-- Big, slow, all shoulders: the heaviest basics in the game, with long holds and heavy recoveries.
--   BrzHit1  lead hammer hook, a big load and the torso turned through 62 degrees (strike 8)
--   BrzHit2  rear overhand over the top (strike 8)
--   BrzHit3  a short forearm shove across the chest, the body driven in (strike 7)
--   BrzHit4  the finisher (and the charged punch): a full-body rear haymaker swung round, held 14 frames (strike 12)
--   BrzR     the Quake: both fists raised together over 18 frames, rising, then smashed down to a deep squat (strike 24)
--   BrzT     the Charge: head down, the lead shoulder forward, the arms tucked, a heavy running stride

local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}
local RA, LA = G["Right Arm"], G["Left Arm"]

-- A pose: torso, head, right arm, left arm, right leg, left leg.
local function P(
	t: { number },
	h: { number },
	ra: { number },
	la: { number },
	rl: { number },
	ll: { number }
)
	return {
		["Torso"] = t,
		["Head"] = h,
		["Right Arm"] = ra,
		["Left Arm"] = la,
		["Right Leg"] = rl,
		["Left Leg"] = ll,
	}
end

return {
	BrzHit1 = {
		frames = 34,
		strike = 8,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				4,
				"Sine/Out",
				P(
					{ 10, 4, 22, 0.05, 0.1, 0.02 },
					{ -4, 0, -18, 0, 0, 0 },
					RA,
					{ -10, 56, -108, -0.45, -0.3, -0.4 },
					{ 2, -20, -4, -0.05, 0, 0 },
					{ 1.5, -20, -22, -0.05, 0, 0 }
				),
			},
			{
				8,
				"Cubic/Out",
				P(
					{ 14, -8, -62, -0.1, -0.2, -0.04 },
					{ -6, 0, 48, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.5, -0.85, -0.72 },
					{ 0, 10, -88, -0.35, 0, -0.2 },
					{ -18, 50, 22, 0.25, 0.15, -0.15 },
					{ 14, 52, -30, 0.28, 0, -0.16 }
				),
			},
			{
				20,
				"Sine/InOut",
				P(
					{ 14, -8, -70, -0.11, -0.22, -0.04 },
					{ -6, 0, 54, 0, 0, 0 },
					{ -7.564, 2.755, 158, 0.48, -0.87, -0.74 },
					{ 0, 0, -86, -0.35, 0, -0.2 },
					{ -21, 54, 25, 0.27, 0.15, -0.16 },
					{ 16, 56, -32, 0.3, 0, -0.17 }
				),
			},
			{ 34, "Sine/InOut", G },
		},
	},
	BrzHit2 = {
		frames = 34,
		strike = 8,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				4,
				"Sine/Out",
				P(
					{ 2, -2, -30, 0, 0.12, 0.06 },
					{ -2, 0, 24, 0, 0, 0 },
					{ -18, -22, 178, 0.45, -0.3, -0.45 },
					LA,
					{ 2, 22, -6, 0, -0.02, 0 },
					{ 1.5, 22, -22, 0, -0.02, 0 }
				),
			},
			{
				8,
				"Cubic/Out",
				P(
					{ 18, 6, 46, 0.08, -0.3, -0.12 },
					{ -12, 0, -38, 0, 0, 0 },
					{ 0, -6, 78, 0.38, 0.1, -0.3 },
					{ -10, -6, -176, -0.85, -0.75, -0.6 },
					{ 6, -42, 12, 0, 0.26, 0.08 },
					{ -6, -40, -24, 0, 0.04, 0 }
				),
			},
			{
				20,
				"Quad/InOut",
				P(
					{ 19, 6, 50, 0.09, -0.32, -0.12 },
					{ -12, 0, -41, 0, 0, 0 },
					{ 0, -8, 74, 0.38, 0.12, -0.3 },
					{ -10, -6, -174, -0.85, -0.75, -0.6 },
					{ 6, -46, 12, 0, 0.26, 0.08 },
					{ -6, -44, -25, 0, 0.04, 0 }
				),
			},
			{ 34, "Sine/InOut", G },
		},
	},
	BrzHit3 = {
		frames = 30,
		strike = 7,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				3,
				"Sine/Out",
				P(
					{ 4, 0, 14, 0, 0.12, 0.05 },
					{ -2, 0, -10, 0, 0, 0 },
					RA,
					{ -10, 0, -150, -0.7, -0.5, -0.5 },
					{ 2, -10, -3, 0, 0, 0 },
					{ 1.6, -10, -23, 0, 0, 0 }
				),
			},
			{
				7,
				"Cubic/Out",
				P(
					{ 16, 0, -26, 0, -0.45, -0.1 },
					{ -6, 0, 20, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ 0, -70, -92, 0.3, -0.2, -0.3 },
					{ 3, 24, 10, 0, 0.08, 0.1 },
					{ 0, 22, -26, 0, 0.08, 0 }
				),
			},
			{
				17,
				"Sine/InOut",
				P(
					{ 16, 0, -28, 0, -0.47, -0.1 },
					{ -6, 0, 22, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ 0, -72, -92, 0.3, -0.2, -0.3 },
					{ 3, 26, 10, 0, 0.08, 0.1 },
					{ 0, 24, -26, 0, 0.08, 0 }
				),
			},
			{ 30, "Sine/InOut", G },
		},
	},
	BrzHit4 = {
		frames = 52,
		strike = 12,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				8,
				"Sine/Out",
				P(
					{ 6, 0, -42, 0, 0.15, 0.04 },
					{ -4, 0, 34, 0, 0, 0 },
					{ -40, 0, -30, 0.2, 0.1, 0.1 },
					{ -7.564, -2.755, -150, -0.8, -0.6, -0.6 },
					{ 2, 36, -6, 0, -0.02, 0 },
					{ 1.5, 36, -22, 0, -0.02, 0 }
				),
			},
			{
				12,
				"Cubic/Out",
				P(
					{ 16, 4, 80, 0.12, -0.3, -0.1 },
					{ -10, 0, -64, 0, 0, 0 },
					{ 0, -40, 96, 0.2, 0, -0.3 },
					{ -10, -6, -174, -0.85, -0.75, -0.6 },
					{ 6, -66, 10, 0, 0.22, 0.08 },
					{ -6, -64, -24, 0, 0.04, 0 }
				),
			},
			{
				26,
				"Quad/InOut",
				P(
					{ 17, 4, 86, 0.13, -0.32, -0.1 },
					{ -10, 0, -68, 0, 0, 0 },
					{ 0, -48, 94, 0.2, 0, -0.3 },
					{ -10, -6, -172, -0.85, -0.75, -0.6 },
					{ 6, -70, 10, 0, 0.22, 0.08 },
					{ -6, -68, -25, 0, 0.04, 0 }
				),
			},
			{ 52, "Sine/InOut", G },
		},
	},
	BrzR = {
		frames = 60,
		strike = 24,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				18,
				"Quad/In",
				P(
					{ -8, 0, -6, 0, 0.05, 0.15 },
					{ 6, 0, 4, 0, 0, 0 },
					{ -12, 0, 176, 0.3, -0.2, -0.5 },
					{ -12, 0, -176, -0.3, -0.2, -0.5 },
					{ 2, 0, -3, 0, -0.15, 0 },
					{ 1.6, 0, -23, 0, -0.15, 0 }
				),
			},
			{
				21,
				"Quad/In",
				P(
					{ 10, 0, -6, 0, -0.05, 0.05 },
					{ -4, 0, 4, 0, 0, 0 },
					{ -8, 0, 120, 0.2, -0.1, -0.4 },
					{ -8, 0, -120, -0.2, -0.1, -0.4 },
					{ 2, 0, -3, 0, -0.05, 0 },
					{ 1.6, 0, -23, 0, -0.05, 0 }
				),
			},
			{
				24,
				"Cubic/Out",
				P(
					{ 30, 0, -6, 0, -0.3, -0.6 },
					{ -20, 0, 4, 0, 0, 0 },
					{ 0, 0, 40, 0.1, 0.1, -0.1 },
					{ 0, 0, -40, -0.1, 0.1, -0.1 },
					{ 4, 0, 26, 0, 0.6, 0.2 },
					{ 0, 0, -36, 0, 0.6, 0 }
				),
			},
			{
				38,
				"Quad/InOut",
				P(
					{ 31, 0, -6, 0, -0.32, -0.58 },
					{ -21, 0, 4, 0, 0, 0 },
					{ 0, 0, 38, 0.1, 0.1, -0.1 },
					{ 0, 0, -38, -0.1, 0.1, -0.1 },
					{ 4, 0, 26, 0, 0.58, 0.2 },
					{ 0, 0, -36, 0, 0.58, 0 }
				),
			},
			{ 60, "Sine/InOut", G },
		},
	},
	BrzT = {
		frames = 40,
		strike = 7,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				7,
				"Cubic/Out",
				P(
					{ 30, 0, -35, 0, 0, -0.25 },
					{ -26, 0, 26, 0, 0, 0 },
					{ -10, 0, 40, 0.1, 0, 0.1 },
					{ 0, -40, -70, 0.2, -0.2, -0.2 },
					{ 2, 30, -24, 0, 0.25, 0 },
					{ 0, 30, -4, 0, 0.25, 0 }
				),
			},
			{
				20,
				"Sine/InOut",
				P(
					{ 30, 0, -35, 0, 0, -0.25 },
					{ -26, 0, 26, 0, 0, 0 },
					{ -10, 0, 40, 0.1, 0, 0.1 },
					{ 0, -40, -70, 0.2, -0.2, -0.2 },
					{ 2, 30, 10, 0, 0.25, 0 },
					{ 0, 30, -36, 0, 0.25, 0 }
				),
			},
			{
				40,
				"Sine/InOut",
				P(
					{ 30, 0, -35, 0, 0, -0.25 },
					{ -26, 0, 26, 0, 0, 0 },
					{ -10, 0, 40, 0.1, 0, 0.1 },
					{ 0, -40, -70, 0.2, -0.2, -0.2 },
					{ 2, 30, -24, 0, 0.25, 0 },
					{ 0, 30, -4, 0, 0.25, 0 }
				),
			},
		},
	},
}
