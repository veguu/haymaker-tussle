--!strict
-- AnimClipsKitTempest - the Tempest's own clips (design/kits/elemental_kits_blueprint_v1.md section 7), KEYED in Eclipse
-- Animator (projects saved in the place under these names); Shared/KitClipBake turns the keys into frames exactly as
-- Eclipse plays them. Each key: { frame at 60 fps, "<easing to the next key>", pose }. Reviewed frozen on the key
-- frames (2026-12-02); feet measured on the floor (TmpHit4's small hop leaves it on purpose).
--
-- Snapping, whipping strikes, the arms loose and overshooting: the fastest chain in the game.
--   TmpHit1  lead backfist, the elbow leading out from across the chest (strike 5)
--   TmpHit2  rear straight, the whole torso turning behind it (strike 5)
--   TmpHit3  spinning backfist: the torso whips 95 degrees round with the right arm out at shoulder height (strike 6)
--   TmpHit4  the finisher (and the charged punch): a rising palm with a turn, the body leaving the floor (strike 9)
--   TmpR     the Cyclone: both arms circle once over the head, then push forward together, held (strike 15)
--   TmpT     the Gale Step: a drop and lean, then the arrival: arms flung wide, sunk low, the lead leg forward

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
	TmpHit1 = {
		frames = 24,
		strike = 5,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				2,
				"Quad/In",
				P(
					{ 7, 0, 6, 0, 0.04, 0.09 },
					{ -4, 0, -6, 0, 0, 0 },
					G["Right Arm"],
					{ -6, -55, -105, -0.5, -0.4, -0.4 },
					{ 2, -8, -3, 0, -0.02, 0 },
					{ 1.6, -8, -23, 0, -0.02, 0 }
				),
			},
			{
				5,
				"Cubic/Out",
				P(
					{ 6, 0, -26, 0, -0.08, 0.09 },
					{ -4, 0, 20, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ -4, 26, -98, 0.2, -0.05, -0.15 },
					{ 2, 14, -3, 0, -0.02, 0 },
					{ 1.6, 14, -23, 0, -0.02, 0 }
				),
			},
			{
				12,
				"Sine/InOut",
				P(
					{ 6, 0, -28, 0, -0.08, 0.09 },
					{ -4, 0, 22, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.8, -0.66 },
					{ -4, 34, -96, 0.2, -0.05, -0.15 },
					{ 2, 15, -3, 0, -0.02, 0 },
					{ 1.6, 15, -23, 0, -0.02, 0 }
				),
			},
			{ 24, "Sine/InOut", G },
		},
	},
	TmpHit2 = {
		frames = 24,
		strike = 5,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				2,
				"Quad/In",
				P(
					{ 7, 0, -22, 0, 0.05, 0.09 },
					{ -4, 0, 16, 0, 0, 0 },
					{ -8, 2, 150, 0.6, -0.6, -0.6 },
					G["Left Arm"],
					{ 2, 8, -3, 0, -0.02, 0 },
					{ 1.6, 8, -23, 0, -0.02, 0 }
				),
			},
			{
				5,
				"Cubic/Out",
				P(
					{ 8, 0, 30, 0, -0.14, 0.09 },
					{ -4, 0, -26, 0, 0, 0 },
					{ -2, 2, 98, -0.45, -0.1, -0.15 },
					{ -7.564, -2.755, -160.1, -0.85, -0.7, -0.7 },
					{ 3, -38, -4, -0.06, 0, -0.03 },
					{ 1, -38, -24, -0.06, 0, -0.03 }
				),
			},
			{
				12,
				"Sine/InOut",
				P(
					{ 8, 0, 34, 0, -0.15, 0.09 },
					{ -4, 0, -29, 0, 0, 0 },
					{ -2, 3, 96, -0.47, -0.1, -0.15 },
					{ -7.564, -2.755, -160.1, -0.85, -0.7, -0.7 },
					{ 3, -41, -4, -0.06, 0, -0.03 },
					{ 1, -41, -24, -0.06, 0, -0.03 }
				),
			},
			{ 24, "Sine/InOut", G },
		},
	},
	TmpHit3 = {
		frames = 26,
		strike = 6,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				3,
				"Quad/In",
				P(
					{ 8, 0, 28, 0, 0.05, 0.06 },
					{ -4, 0, -20, 0, 0, 0 },
					{ -80, 0, 10, 0, 0, 0 },
					{ -7.564, -2.755, -160.1, -0.85, -0.6, -0.65 },
					{ 2, -26, -3, 0, -0.02, 0 },
					{ 1.6, -26, -23, 0, -0.02, 0 }
				),
			},
			{
				6,
				"Cubic/Out",
				P(
					{ 8, 0, -95, 0, -0.06, 0.06 },
					{ -4, 0, 70, 0, 0, 0 },
					{ -88, 0, 14, 0.1, 0, 0 },
					{ -7.564, -2.755, -160.1, -0.85, -0.6, -0.65 },
					{ 2, 70, -3, 0.1, -0.02, 0 },
					{ 1.6, 70, -23, 0.1, -0.02, 0 }
				),
			},
			{
				13,
				"Sine/InOut",
				P(
					{ 8, 0, -100, 0, -0.06, 0.06 },
					{ -4, 0, 74, 0, 0, 0 },
					{ -86, 0, 10, 0.1, 0, 0 },
					{ -7.564, -2.755, -160.1, -0.85, -0.6, -0.65 },
					{ 2, 74, -3, 0.1, -0.02, 0 },
					{ 1.6, 74, -23, 0.1, -0.02, 0 }
				),
			},
			{ 26, "Sine/InOut", G },
		},
	},
	TmpHit4 = {
		frames = 36,
		strike = 9,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				5,
				"Sine/Out",
				P(
					{ 14, 0, -30, 0, 0.05, -0.2 },
					{ -8, 0, 24, 0, 0, 0 },
					{ -6, 0, -20, 0.1, 0.1, 0.2 },
					{ -7.564, -2.755, -160.1, -0.85, -0.6, -0.65 },
					{ 2, 26, -3, 0, 0.2, 0 },
					{ 1.6, 26, -23, 0, 0.2, 0 }
				),
			},
			{
				9,
				"Cubic/Out",
				P(
					{ -6, 0, 40, 0, -0.1, 0.5 },
					{ 4, 0, -32, 0, 0, 0 },
					{ -4, -10, 150, -0.3, -0.2, -0.3 },
					{ -7.564, -2.755, -160.1, -0.85, -0.7, -0.7 },
					{ 4, -36, -10, 0, 0, 0 },
					{ 0, -36, -20, 0, 0, 0 }
				),
			},
			{
				20,
				"Quad/InOut",
				P(
					{ -4, 0, 44, 0, -0.1, 0.35 },
					{ 4, 0, -35, 0, 0, 0 },
					{ -4, -12, 146, -0.3, -0.2, -0.3 },
					{ -7.564, -2.755, -160.1, -0.85, -0.7, -0.7 },
					{ 4, -40, -8, 0, 0, 0 },
					{ 0, -40, -22, 0, 0, 0 }
				),
			},
			{ 36, "Sine/InOut", G },
		},
	},
	TmpR = {
		frames = 44,
		strike = 15,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				6,
				"Sine/InOut",
				P(
					{ 2, 0, 20, 0, 0, 0.09 },
					{ 0, 0, -14, 0, 0, 0 },
					{ -70, 0, 120, 0, 0, 0 },
					{ -30, 0, -170, 0, 0, 0 },
					{ 2, -14, -3, 0, 0, 0 },
					{ 1.6, -14, -23, 0, 0, 0 }
				),
			},
			{
				12,
				"Quad/In",
				P(
					{ 2, 0, -18, 0, 0, 0.09 },
					{ 0, 0, 12, 0, 0, 0 },
					{ -30, 0, 170, 0, 0, 0 },
					{ -70, 0, -120, 0, 0, 0 },
					{ 2, 14, -3, 0, 0, 0 },
					{ 1.6, 14, -23, 0, 0, 0 }
				),
			},
			{
				15,
				"Cubic/Out",
				P(
					{ 12, 0, 0, 0, -0.2, 0.02 },
					{ -6, 0, 0, 0, 0, 0 },
					{ -10, 0, 96, -0.35, -0.1, -0.2 },
					{ -10, 0, -96, 0.35, -0.1, -0.2 },
					{ 3, 0, 8, 0, 0.06, 0.05 },
					{ 0, 0, -26, 0, 0.06, 0 }
				),
			},
			{
				26,
				"Quad/InOut",
				P(
					{ 13, 0, 0, 0, -0.22, 0.02 },
					{ -6, 0, 0, 0, 0, 0 },
					{ -10, 0, 94, -0.36, -0.1, -0.2 },
					{ -10, 0, -94, 0.36, -0.1, -0.2 },
					{ 3, 0, 8, 0, 0.06, 0.05 },
					{ 0, 0, -26, 0, 0.06, 0 }
				),
			},
			{ 44, "Sine/InOut", G },
		},
	},
	TmpT = {
		frames = 40,
		strike = 6,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				6,
				"Quad/In",
				P(
					{ 24, 0, -6, 0, 0, -0.35 },
					{ -16, 0, 4, 0, 0, 0 },
					{ -14, 0, -36, 0, 0, 0 },
					{ -14, 0, 36, 0, 0, 0 },
					{ 0, 0, -10, 0, 0.35, 0 },
					{ 0, 0, -18, 0, 0.35, 0 }
				),
			},
			{
				10,
				"Cubic/Out",
				P(
					{ 6, 0, -10, 0, 0, -0.5 },
					{ -4, 0, 6, 0, 0, 0 },
					{ -96, 0, 10, 0, 0, 0 },
					{ -96, 0, -10, 0, 0, 0 },
					{ -10, 0, -38, 0, 0.45, 0.15 },
					{ 0, 0, -34, 0, 0.5, 0 }
				),
			},
			{
				26,
				"Sine/InOut",
				P(
					{ 7, 0, -10, 0, 0, -0.46 },
					{ -4, 0, 6, 0, 0, 0 },
					{ -90, 0, 14, 0, 0, 0 },
					{ -90, 0, -14, 0, 0, 0 },
					{ -10, 0, -36, 0, 0.42, 0.15 },
					{ 0, 0, -32, 0, 0.46, 0 }
				),
			},
			{ 40, "Sine/InOut", G },
		},
	},
}
