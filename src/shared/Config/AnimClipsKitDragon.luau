--!strict
-- AnimClipsKitDragon - the Dragon's own clips (design/kits/elemental_kits_blueprint_v1.md section 10), KEYED in Eclipse
-- Animator (projects saved in the place under these names); Shared/KitClipBake turns the keys into frames exactly as
-- Eclipse plays them. Each key: { frame at 60 fps, "<easing to the next key>", pose }. Feet measured within 0.21 studs
-- of the floor on every grounded key (2026-12-02).
--
-- Heavy, proud, slow: forearms and claws.
--   DrgHit1  lead forearm smash across the body (strike 8)
--   DrgHit2  rear claw raised high and brought down (strike 8)
--   DrgHit3  a shoulder check, the lead shoulder driven in (strike 8)
--   DrgHit4  the finisher (and the charged punch): up on the toes, both arms high, a two-handed hammer down (strike 13)
--   DrgR     the Breath: the chest rears back over 20 frames, arms opening, then thrown forward and held, swaying
--   DrgT     the Wingbeat: both arms raised high, then swept down to the sides in 4 frames, the legs hanging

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
	DrgHit1 = {
		frames = 30,
		strike = 8,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				4,
				"Sine/Out",
				P(
					{ 8, 0, 18, 0, 0.05, 0.06 },
					{ -4, 0, -12, 0, 0, 0 },
					RA,
					{ -8, 45, -100, -0.4, -0.3, -0.35 },
					{ 2, -14, -3, 0, 0, 0 },
					{ 1.6, -14, -23, 0, 0, 0 }
				),
			},
			{
				8,
				"Cubic/Out",
				P(
					{ 10, 0, -38, 0, -0.12, 0.04 },
					{ -6, 0, 30, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ 0, -56, -94, 0.1, -0.1, -0.25 },
					{ 3, 30, 4, 0, 0.02, 0.03 },
					{ 0, 30, -24, 0, 0.02, 0 }
				),
			},
			{
				18,
				"Sine/InOut",
				P(
					{ 10, 0, -42, 0, -0.13, 0.04 },
					{ -6, 0, 33, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ 0, -62, -93, 0.1, -0.1, -0.25 },
					{ 3, 33, 4, 0, 0.02, 0.03 },
					{ 0, 33, -24, 0, 0.02, 0 }
				),
			},
			{ 30, "Sine/InOut", G },
		},
	},
	DrgHit2 = {
		frames = 30,
		strike = 8,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				4,
				"Sine/Out",
				P(
					{ 2, 0, -20, 0, 0.08, 0.1 },
					{ -2, 0, 14, 0, 0, 0 },
					{ -14, -10, 176, 0.4, -0.4, -0.5 },
					LA,
					{ 2, 14, -3, 0, 0, 0 },
					{ 1.6, 14, -23, 0, 0, 0 }
				),
			},
			{
				8,
				"Cubic/Out",
				P(
					{ 18, 0, 26, 0, -0.18, -0.06 },
					{ -12, 0, -22, 0, 0, 0 },
					{ 0, -6, 70, -0.3, 0.05, -0.25 },
					{ -7.564, -2.755, -160.1, -0.85, -0.7, -0.7 },
					{ 3, -26, 8, 0, 0.08, 0.05 },
					{ 0, -26, -24, 0, 0.08, 0 }
				),
			},
			{
				18,
				"Sine/InOut",
				P(
					{ 19, 0, 28, 0, -0.19, -0.06 },
					{ -13, 0, -24, 0, 0, 0 },
					{ 0, -8, 66, -0.3, 0.05, -0.25 },
					{ -7.564, -2.755, -160.1, -0.85, -0.7, -0.7 },
					{ 3, -28, 8, 0, 0.08, 0.05 },
					{ 0, -28, -24, 0, 0.08, 0 }
				),
			},
			{ 30, "Sine/InOut", G },
		},
	},
	DrgHit3 = {
		frames = 30,
		strike = 8,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				4,
				"Sine/Out",
				P(
					{ 6, 0, 10, 0, 0.1, 0.02 },
					{ -4, 0, -6, 0, 0, 0 },
					RA,
					{ -7.564, -2.755, -150, -0.8, -0.6, -0.6 },
					{ 2, -8, -3, 0, 0.04, 0 },
					{ 1.6, -8, -23, 0, 0.04, 0 }
				),
			},
			{
				8,
				"Cubic/Out",
				P(
					{ 14, -6, -52, 0, -0.45, -0.08 },
					{ -8, 0, 40, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ 0, -20, -30, 0.1, 0, 0 },
					{ 3, 40, 10, 0, 0.08, 0.1 },
					{ 0, 40, -26, 0, 0.08, 0 }
				),
			},
			{
				18,
				"Sine/InOut",
				P(
					{ 14, -6, -55, 0, -0.47, -0.08 },
					{ -8, 0, 42, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ 0, -22, -32, 0.1, 0, 0 },
					{ 3, 42, 10, 0, 0.08, 0.1 },
					{ 0, 42, -26, 0, 0.08, 0 }
				),
			},
			{ 30, "Sine/InOut", G },
		},
	},
	DrgHit4 = {
		frames = 46,
		strike = 13,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				9,
				"Sine/Out",
				P(
					{ -6, 0, -10, 0, 0.1, 0.2 },
					{ 4, 0, 8, 0, 0, 0 },
					{ -12, 0, 178, 0.35, -0.3, -0.5 },
					{ -12, 0, -178, -0.35, -0.3, -0.5 },
					{ 2, 4, -3, 0, -0.2, 0 },
					{ 1.6, 4, -23, 0, -0.2, 0 }
				),
			},
			{
				13,
				"Cubic/Out",
				P(
					{ 26, 0, -10, 0, -0.25, -0.3 },
					{ -20, 0, 8, 0, 0, 0 },
					{ 0, 6, 64, -0.25, 0, -0.25 },
					{ 0, -6, -64, 0.25, 0, -0.25 },
					{ 4, 8, 18, 0, 0.3, 0.12 },
					{ 0, 8, -32, 0, 0.3, 0 }
				),
			},
			{
				26,
				"Quad/InOut",
				P(
					{ 27, 0, -10, 0, -0.26, -0.3 },
					{ -21, 0, 8, 0, 0, 0 },
					{ 0, 8, 60, -0.25, 0, -0.25 },
					{ 0, -8, -60, 0.25, 0, -0.25 },
					{ 4, 8, 18, 0, 0.3, 0.12 },
					{ 0, 8, -33, 0, 0.3, 0 }
				),
			},
			{ 46, "Sine/InOut", G },
		},
	},
	DrgR = {
		frames = 90,
		strike = 21,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				20,
				"Quad/In",
				P(
					{ -14, 0, -6, 0, 0.12, 0.12 },
					{ -18, 0, 4, 0, 0, 0 },
					{ -60, 0, 40, 0, 0, 0 },
					{ -60, 0, -40, 0, 0, 0 },
					{ 2, 0, -3, 0, -0.12, 0 },
					{ 1.6, 0, -23, 0, -0.12, 0 }
				),
			},
			{
				23,
				"Cubic/Out",
				P(
					{ 16, 0, -6, 0, -0.2, -0.1 },
					{ 10, 0, 4, 0, 0, 0 },
					{ -70, 0, 20, 0, 0, 0 },
					{ -70, 0, -20, 0, 0, 0 },
					{ 3, 0, 10, 0, 0.1, 0.06 },
					{ 0, 0, -30, 0, 0.1, 0 }
				),
			},
			{
				45,
				"Sine/InOut",
				P(
					{ 16, 0, 6, 0, -0.2, -0.1 },
					{ 10, 0, -6, 0, 0, 0 },
					{ -70, 0, 22, 0, 0, 0 },
					{ -70, 0, -18, 0, 0, 0 },
					{ 3, -6, 10, 0, 0.1, 0.06 },
					{ 0, -6, -30, 0, 0.1, 0 }
				),
			},
			{
				70,
				"Sine/InOut",
				P(
					{ 16, 0, -6, 0, -0.2, -0.1 },
					{ 10, 0, 6, 0, 0, 0 },
					{ -70, 0, 18, 0, 0, 0 },
					{ -70, 0, -22, 0, 0, 0 },
					{ 3, 6, 10, 0, 0.1, 0.06 },
					{ 0, 6, -30, 0, 0.1, 0 }
				),
			},
			{ 90, "Sine/InOut", G },
		},
	},
	DrgT = {
		frames = 36,
		strike = 6,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				6,
				"Quad/In",
				P(
					{ -6, 0, 0, 0, 0, 0.1 },
					{ 6, 0, 0, 0, 0, 0 },
					{ -160, 0, 0, 0, 0, 0 },
					{ -160, 0, 0, 0, 0, 0 },
					{ 0, 0, -6, 0, 0, 0 },
					{ 0, 0, 6, 0, 0, 0 }
				),
			},
			{
				10,
				"Cubic/Out",
				P(
					{ 10, 0, 0, 0, 0, 0 },
					{ -6, 0, 0, 0, 0, 0 },
					{ -40, 0, -20, 0, 0, 0 },
					{ -40, 0, 20, 0, 0, 0 },
					{ 0, 0, -10, 0, 0, 0 },
					{ 0, 0, 10, 0, 0, 0 }
				),
			},
			{
				36,
				"Sine/InOut",
				P(
					{ 6, 0, 0, 0, 0, 0 },
					{ -4, 0, 0, 0, 0, 0 },
					{ -70, 0, -10, 0, 0, 0 },
					{ -70, 0, 10, 0, 0, 0 },
					{ 0, 0, -6, 0, 0, 0 },
					{ 0, 0, 6, 0, 0, 0 }
				),
			},
		},
	},
}
