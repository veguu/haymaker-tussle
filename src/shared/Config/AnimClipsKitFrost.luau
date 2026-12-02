--!strict
-- AnimClipsKitFrost - the Frost's own clips (design/kits/elemental_kits_blueprint_v1.md section 6), KEYED in Eclipse
-- Animator (projects saved in the place under these names); Shared/KitClipBake turns the keys into frames exactly as
-- Eclipse plays them. Each key: { frame at 60 fps, "<easing to the next key>", pose }. Reviewed frozen on the key
-- frames (2026-12-02); feet measured on the floor (the skate's trailing foot is lifted on purpose).
--
-- Calm, economical, the head level throughout: restraint is the character.
--   FrsHit1  lead straight, the body barely turning (strike 6)
--   FrsHit2  rear straight, the hips turning through 30 degrees (strike 6)
--   FrsHit3  lead palm strike to the chest, leaning in (strike 6)
--   FrsHit4  the finisher (and the charged punch): both hands drawn to the hips, then a two-handed palm thrust from a
--            sunk stance, held 13 frames (strike 11)
--   FrsR     the Glacier stomp: the lead knee lifted over 10 frames with the arms up for balance, stamped in 2, the body
--            dropping and the hands driving down to the sides, held (strike 12)
--   FrsT     the Frostbite skate: a push into a low 28-degree glide, the rear leg trailing, the arms swept back

local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}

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
	FrsHit1 = {
		frames = 28,
		strike = 6,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				3,
				"Sine/Out",
				P(
					{ 7, 0, -8, 0, 0.04, 0.09 },
					{ -4, 0, 6, 0, 0, 0 },
					G["Right Arm"],
					{ -8, -2, -150, -0.8, -0.55, -0.6 },
					G["Right Leg"],
					G["Left Leg"]
				),
			},
			{
				6,
				"Cubic/Out",
				P(
					{ 6, 0, -24, 0, -0.1, 0.09 },
					{ -4, 0, 18, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ -2, -4, -97, 0.55, -0.1, -0.15 },
					{ 2, 10, -3, 0, -0.02, 0 },
					{ 1.6, 10, -23, 0, -0.02, 0 }
				),
			},
			{
				16,
				"Sine/InOut",
				P(
					{ 6, 0, -25, 0, -0.11, 0.09 },
					{ -4, 0, 19, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ -2, -5, -96, 0.56, -0.1, -0.15 },
					{ 2, 11, -3, 0, -0.02, 0 },
					{ 1.6, 11, -23, 0, -0.02, 0 }
				),
			},
			{ 28, "Sine/InOut", G },
		},
	},
	FrsHit2 = {
		frames = 28,
		strike = 6,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				3,
				"Sine/Out",
				P(
					{ 7, 0, -18, 0, 0.05, 0.09 },
					{ -4, 0, 12, 0, 0, 0 },
					{ -8, 2, 150, 0.6, -0.6, -0.6 },
					G["Left Arm"],
					{ 2, 6, -3, 0, -0.02, 0 },
					{ 1.6, 6, -23, 0, -0.02, 0 }
				),
			},
			{
				6,
				"Cubic/Out",
				P(
					{ 7, 0, 18, 0, -0.12, 0.09 },
					{ -4, 0, -14, 0, 0, 0 },
					{ -2, 4, 97, -0.5, -0.1, -0.15 },
					{ -7.564, -2.755, -160.1, -0.85, -0.7, -0.7 },
					{ 3, -30, -4, -0.05, 0, -0.03 },
					{ 1, -30, -24, -0.05, 0, -0.03 }
				),
			},
			{
				16,
				"Sine/InOut",
				P(
					{ 7, 0, 20, 0, -0.13, 0.09 },
					{ -4, 0, -16, 0, 0, 0 },
					{ -2, 5, 96, -0.51, -0.1, -0.15 },
					{ -7.564, -2.755, -160.1, -0.85, -0.7, -0.7 },
					{ 3, -32, -4, -0.05, 0, -0.03 },
					{ 1, -32, -24, -0.05, 0, -0.03 }
				),
			},
			{ 28, "Sine/InOut", G },
		},
	},
	FrsHit3 = {
		frames = 28,
		strike = 6,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				3,
				"Sine/Out",
				P(
					{ 9, 0, -4, 0, 0.05, 0.02 },
					{ -4, 0, 0, 0, 0, 0 },
					G["Right Arm"],
					{ -10, 0, -60, -0.3, -0.3, -0.3 },
					{ 2, -6, -3, 0, 0.06, 0 },
					{ 1.6, -6, -23, 0, 0.06, 0 }
				),
			},
			{
				6,
				"Cubic/Out",
				P(
					{ 13, 0, -30, 0, -0.12, -0.12 },
					{ -8, 0, 24, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ 0, -6, -86, 0.6, 0, -0.1 },
					{ 3, 20, 6, 0, 0.12, 0.05 },
					{ 0, 18, -22, 0, 0.12, 0 }
				),
			},
			{
				16,
				"Sine/InOut",
				P(
					{ 13, 0, -31, 0, -0.13, -0.12 },
					{ -8, 0, 25, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ 0, -7, -85, 0.61, 0, -0.1 },
					{ 3, 21, 6, 0, 0.12, 0.05 },
					{ 0, 19, -22, 0, 0.12, 0 }
				),
			},
			{ 28, "Sine/InOut", G },
		},
	},
	FrsHit4 = {
		frames = 42,
		strike = 11,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				6,
				"Sine/Out",
				P(
					{ 4, 0, -8, 0, 0.1, -0.12 },
					{ -2, 0, 6, 0, 0, 0 },
					{ -4, 0, -18, -0.1, 0.1, 0.15 },
					{ -4, 0, 18, 0.1, 0.1, 0.15 },
					{ 2, 4, -2, 0, 0.12, 0 },
					{ 1.6, 4, -22, 0, 0.12, 0 }
				),
			},
			{
				11,
				"Cubic/Out",
				P(
					{ 14, 0, -10, 0, -0.22, -0.3 },
					{ -10, 0, 8, 0, 0, 0 },
					{ 0, 6, 86, -0.4, 0.05, -0.1 },
					{ 0, -6, -86, 0.4, 0.05, -0.1 },
					{ 4, 10, 16, 0, 0.3, 0.12 },
					{ 0, 10, -32, 0, 0.3, 0 }
				),
			},
			{
				24,
				"Quad/InOut",
				P(
					{ 15, 0, -10, 0, -0.24, -0.32 },
					{ -10, 0, 8, 0, 0, 0 },
					{ 0, 6, 84, -0.42, 0.05, -0.1 },
					{ 0, -6, -84, 0.42, 0.05, -0.1 },
					{ 4, 10, 16, 0, 0.32, 0.12 },
					{ 0, 10, -33, 0, 0.32, 0 }
				),
			},
			{ 42, "Sine/InOut", G },
		},
	},
	FrsR = {
		frames = 50,
		strike = 12,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				10,
				"Quad/In",
				P(
					{ -4, 0, -6, 0, 0, 0.1 },
					{ 0, 0, 4, 0, 0, 0 },
					{ -60, 0, 30, 0, 0, 0 },
					{ -60, 0, -30, 0, 0, 0 },
					{ 2, 0, -2, 0, 0, 0 },
					{ 0, 0, -80, 0, 0.45, -0.3 }
				),
			},
			{
				12,
				"Cubic/Out",
				P(
					{ 16, 0, -6, 0, 0, -0.45 },
					{ -10, 0, 4, 0, 0, 0 },
					{ -28, 0, -14, 0.1, 0, 0 },
					{ -28, 0, 14, -0.1, 0, 0 },
					{ 0, 0, 12, 0, 0.42, 0.05 },
					{ 0, 0, -22, 0, 0.42, 0 }
				),
			},
			{
				26,
				"Quad/InOut",
				P(
					{ 17, 0, -6, 0, 0, -0.42 },
					{ -10, 0, 4, 0, 0, 0 },
					{ -26, 0, -12, 0.1, 0, 0 },
					{ -26, 0, 12, -0.1, 0, 0 },
					{ 0, 0, 12, 0, 0.4, 0.05 },
					{ 0, 0, -22, 0, 0.4, 0 }
				),
			},
			{ 50, "Sine/InOut", G },
		},
	},
	FrsT = {
		frames = 40,
		strike = 6,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				6,
				"Cubic/Out",
				P(
					{ 28, 0, -10, 0, 0, -0.35 },
					{ -20, 0, 8, 0, 0, 0 },
					{ -12, 0, -40, 0, 0, 0 },
					{ -12, 0, 40, 0, 0, 0 },
					{ -6, 0, -40, 0, 0.3, 0.1 },
					{ 0, 0, -26, 0, 0.35, 0 }
				),
			},
			{
				24,
				"Sine/InOut",
				P(
					{ 26, 0, -8, 0, 0, -0.33 },
					{ -18, 0, 6, 0, 0, 0 },
					{ -14, 0, -44, 0, 0, 0 },
					{ -14, 0, 44, 0, 0, 0 },
					{ -6, 0, -46, 0, 0.3, 0.1 },
					{ 0, 0, -24, 0, 0.33, 0 }
				),
			},
			{
				40,
				"Sine/InOut",
				P(
					{ 22, 0, -8, 0, 0, -0.3 },
					{ -16, 0, 6, 0, 0, 0 },
					{ -14, 0, -36, 0, 0, 0 },
					{ -14, 0, 36, 0, 0, 0 },
					{ -4, 0, -36, 0, 0.28, 0.08 },
					{ 0, 0, -22, 0, 0.3, 0 }
				),
			},
		},
	},
}
