--!strict
-- AnimClipsKitTrickster - the Trickster's own clips. The M1 string is v2 (design/kits/elemental_redo_blueprint_v2.md,
-- 2026-12-03; the v1 string was rejected as stiff); the specials' keys are v1. Keys: { frame at 60 fps, "<easing to
-- the next key>", pose }; Shared/KitClipBake bakes them exactly as Eclipse Animator plays keys.
--
-- The actor: a showy, playful fighter who never hits the same way twice; flicks, a spin, a cheeky palm, a flip.
-- Basis (research v1): JJS's Gojo and Yuji strings (xXUZn_olv5U), gallery sheet 85. Light hits 20 frames, strike on
-- frame 6; each ends on the next hit's load.
--   TrkHit1  a flicked right back-hand out to the side, almost lazy
--   TrkHit2  a spinning left heel kick behind, the body turned away
--   TrkHit3  a right palm up into the face with a side step
--   TrkHit4  the finisher (and the charged punch): a cartwheel kick, the body tipped over sideways, the right leg high
--   TrkRTell, TrkR the Feint (v1 keys); TrkT the Flip (v1 keys)

local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}
local LA = G["Left Arm"]
local RL, LL = G["Right Leg"], G["Left Leg"]

-- A pose from its six parts (the specials' keys): torso, head, right arm, left arm, right leg, left leg.
local function P6(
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

-- THE STRING's poses (redo v2, the same helpers in every kit module): the body below the arms from its lean (X), turn
-- (Z) and height (pz); the head counter-turns to keep looking at the target; the legs counter the lean (each swings
-- forward by it), the turn, the drop and the hip tilt a turned AND leaned torso gets (sin(lean) x sin(turn) studs,
-- measured), and take a stride: rStep / lStep in degrees, positive = that foot FORWARD. Measured axes
-- (animations/hand/pose_probe.py): Torso +X leans forward, +Z turns to its own left, +Y rolls; Right Arm +Z raises
-- forward, -X out to the side, +X across the body; Left Arm -Z forward, +X out, -X across; Right Leg +Z forward,
-- Left Leg -Z forward (a kick is leg Z).
local function B(lean: number, turn: number, drop: number, rStep: number, lStep: number)
	local tilt = math.sin(math.rad(lean)) * math.sin(math.rad(turn))
	return {
		["Torso"] = { lean, 0, turn, 0, 0, drop },
		["Head"] = { -lean * 0.6, 0, -turn * 0.85, 0, 0, 0 },
		["Right Leg"] = { 2, -turn * 0.8, lean + rStep, 0, -drop + tilt, 0 },
		["Left Leg"] = { 1.5, -turn * 0.8, -lean - lStep, 0, -drop - tilt, 0 },
	}
end

-- A pose: the body from B plus the two arms, and optionally a leg replaced (a kick, a knee).
local function P(
	body: { [string]: { number } },
	ra: { number },
	la: { number },
	rl: { number }?,
	ll: { number }?
)
	local pose = table.clone(body)
	pose["Right Arm"] = ra
	pose["Left Arm"] = la
	if rl then
		pose["Right Leg"] = rl
	end
	if ll then
		pose["Left Leg"] = ll
	end
	return pose
end

local LOAD2 = P(
	B(-2, -50, 0, -8, 16),
	{ -100, 0, 60, 0.4, 0, -0.3 },
	{ -10, 0, -150, -0.7, -0.55, -0.5 }
)
local LOAD3 = P(
	B(4, 40, -0.06, -10, 16),
	{ -10, 0, 140, 0.5, -0.5, -0.45 },
	{ 30, 0, -120, -0.65, -0.4, -0.4 }
)
local LOAD4 = P(
	B(10, 0, -0.2, -10, 20),
	{ -40, 0, 60, 0.4, 0, -0.3 },
	{ 40, 0, -60, -0.4, 0, -0.3 }
)

return {
	TrkHit1 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", G },
			{ 3, "Quad/Out", P(B(4, 20, 0, -6, 14), { 30, 0, 120, 0.5, -0.3, -0.35 }, LA) },
			-- the back of the right hand flicked out to the side at head height, the body barely bothering to turn
			{ 6, "Sine/InOut", P(B(6, -26, -0.02, -6, 16), { -90, 0, 80, 0.4, 0, -0.3 }, LA) },
			{ 11, "Quad/InOut", P(B(4, -34, -0.02, -6, 16), { -96, 0, 70, 0.4, 0, -0.3 }, LA) },
			{ 20, "Sine/InOut", LOAD2 },
		},
	},
	TrkHit2 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD2 },
			{ 3, "Quad/Out", P(B(8, -80, -0.04, -6, 12), LOAD2["Right Arm"], LOAD2["Left Arm"]) },
			-- turned away from the target, the left heel kicks back and up into them, the body leaning forward over it
			{
				6,
				"Sine/InOut",
				P(
					B(30, -100, 0.02, -4, 0),
					{ -40, 0, 30, 0.4, 0, -0.3 },
					{ 40, 0, -30, -0.4, 0, -0.3 },
					nil,
					{ 1.5, 80, 70, 0, 0.1, 0 }
				),
			},
			{
				11,
				"Quad/InOut",
				P(
					B(28, -104, 0.02, -4, 0),
					{ -40, 0, 30, 0.4, 0, -0.3 },
					{ 40, 0, -30, -0.4, 0, -0.3 },
					nil,
					{ 1.5, 80, 60, 0, 0.2, 0 }
				),
			},
			{ 20, "Sine/InOut", LOAD3 },
		},
	},
	TrkHit3 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD3 },
			{
				3,
				"Quad/Out",
				P(B(2, 46, -0.08, -12, 18), { 0, 0, 40, 0.5, -0.1, -0.3 }, LOAD3["Left Arm"]),
			},
			-- the right palm shoved up into the face, a side step to the left, the head cocked
			{ 6, "Sine/InOut", P(B(14, -24, -0.04, 10, 20), { -10, 0, 118, 0.3, -0.1, -0.4 }, LA) },
			{
				11,
				"Quad/InOut",
				P(B(15, -28, -0.04, 10, 20), { -10, 0, 120, 0.3, -0.1, -0.4 }, LA),
			},
			{ 20, "Sine/InOut", LOAD4 },
		},
	},
	TrkHit4 = {
		frames = 40,
		strike = 11,
		keys = {
			{ 0, "Sine/Out", LOAD4 },
			-- tipping over to the left, the left hand reaching for the floor
			{
				7,
				"Quad/In",
				{
					["Torso"] = { 10, 40, 10, 0, 0, -0.3 },
					["Head"] = { -6, -20, -8, 0, 0, 0 },
					["Right Arm"] = { -90, 0, 40, 0.4, 0, -0.3 },
					["Left Arm"] = { 90, 0, -40, -0.4, 0, -0.3 },
					["Right Leg"] = { 40, 0, 10, 0, 0.3, 0 },
					["Left Leg"] = { -20, 0, -10, 0, 0.62, 0 },
				},
			},
			-- the cartwheel: the body on its side, the right leg high over the top into the target
			{
				11,
				"Sine/Out",
				{
					["Torso"] = { 14, 70, 14, 0, 0, -0.5 },
					["Head"] = { -8, -40, -10, 0, 0, 0 },
					["Right Arm"] = { -130, 0, 30, 0.4, 0, -0.3 },
					["Left Arm"] = { 120, 0, -30, -0.4, 0, -0.3 },
					["Right Leg"] = { 80, 0, 30, 0, 0.1, 0 },
					["Left Leg"] = { -10, 0, -14, 0, 0.4, 0 },
				},
			},
			{
				22,
				"Sine/InOut",
				{
					["Torso"] = { 14, 64, 12, 0, 0, -0.48 },
					["Head"] = { -8, -36, -10, 0, 0, 0 },
					["Right Arm"] = { -126, 0, 30, 0.4, 0, -0.3 },
					["Left Arm"] = { 116, 0, -30, -0.4, 0, -0.3 },
					["Right Leg"] = { 70, 0, 30, 0, 0.2, 0 },
					["Left Leg"] = { -10, 0, -14, 0, 0.4, 0 },
				},
			},
			{ 40, "Sine/InOut", G },
		},
	},
	TrkRTell = {
		frames = 48,
		strike = 3,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				8,
				"Sine/Out",
				P6(
					{ -6, 0, -14, 0, 0.06, 0.09 },
					{ 4, 10, 10, 0, 0, 0 },
					{ -50, 0, 25, 0, 0, 0 },
					{ -50, 0, -25, 0, 0, 0 },
					RL,
					LL
				),
			},
			{
				20,
				"Sine/InOut",
				P6(
					{ -6, 0, -14, 0, 0.06, 0.09 },
					{ 4, 12, 10, 0, 0, 0 },
					{ -50, 0, 25, 0, 0, 0 },
					{ -30, 0, -75, 0, 0, 0 },
					RL,
					LL
				),
			},
			{
				30,
				"Sine/InOut",
				P6(
					{ -5, 0, -14, 0, 0.06, 0.09 },
					{ 4, 8, 10, 0, 0, 0 },
					{ -50, 0, 25, 0, 0, 0 },
					{ -40, 0, -45, 0, 0, 0 },
					RL,
					LL
				),
			},
			{
				48,
				"Sine/InOut",
				P6(
					{ -6, 0, -14, 0, 0.06, 0.09 },
					{ 4, 10, 10, 0, 0, 0 },
					{ -50, 0, 25, 0, 0, 0 },
					{ -30, 0, -70, 0, 0, 0 },
					RL,
					LL
				),
			},
		},
	},
	TrkR = {
		frames = 30,
		strike = 5,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				3,
				"Quad/In",
				P6(
					{ 8, 0, 40, 0, 0.05, 0.06 },
					{ -4, 0, -30, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.7, -0.62 },
					{ -6, -60, -95, -0.5, -0.4, -0.4 },
					{ 2, -36, -3, 0, -0.02, 0 },
					{ 1.6, -36, -23, 0, -0.02, 0 }
				),
			},
			{
				5,
				"Cubic/Out",
				P6(
					{ 6, 0, -62, 0, -0.08, 0.06 },
					{ -4, 0, 46, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.7, -0.62 },
					{ -90, 0, -8, 0, 0, 0 },
					{ 2, 50, -3, 0.1, -0.02, 0 },
					{ 1.6, 50, -23, 0.1, -0.02, 0 }
				),
			},
			{
				13,
				"Sine/InOut",
				P6(
					{ 6, 0, -66, 0, -0.08, 0.06 },
					{ -4, 0, 50, 0, 0, 0 },
					{ -7.564, 2.755, 160.1, 0.6, -0.7, -0.62 },
					{ -88, 0, -4, 0, 0, 0 },
					{ 2, 54, -3, 0.1, -0.02, 0 },
					{ 1.6, 54, -23, 0.1, -0.02, 0 }
				),
			},
			{ 30, "Sine/InOut", G },
		},
	},
	TrkT = {
		frames = 36,
		strike = 4,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				4,
				"Quad/In",
				P6(
					{ 16, 0, 0, 0, 0, -0.35 },
					{ -10, 0, 0, 0, 0, 0 },
					{ -10, 0, -30, 0, 0, 0 },
					{ -10, 0, 30, 0, 0, 0 },
					{ 0, 0, 10, 0, 0.35, 0 },
					{ 0, 0, -10, 0, 0.35, 0 }
				),
			},
			{
				8,
				"Linear/In",
				P6(
					{ -90, 0, 0, 0, 0, 0.6 },
					{ 0, 0, 0, 0, 0, 0 },
					{ -30, 0, 60, 0, 0, 0 },
					{ -30, 0, -60, 0, 0, 0 },
					{ 0, 0, 80, 0, 0.4, -0.4 },
					{ 0, 0, -80, 0, 0.4, -0.4 }
				),
			},
			{
				12,
				"Linear/In",
				P6(
					{ -180, 0, 0, 0, 0, 1.0 },
					{ 0, 0, 0, 0, 0, 0 },
					{ -30, 0, 60, 0, 0, 0 },
					{ -30, 0, -60, 0, 0, 0 },
					{ 0, 0, 85, 0, 0.45, -0.45 },
					{ 0, 0, -85, 0, 0.45, -0.45 }
				),
			},
			{
				16,
				"Linear/In",
				P6(
					{ -270, 0, 0, 0, 0, 0.6 },
					{ 0, 0, 0, 0, 0, 0 },
					{ -30, 0, 60, 0, 0, 0 },
					{ -30, 0, -60, 0, 0, 0 },
					{ 0, 0, 80, 0, 0.4, -0.4 },
					{ 0, 0, -80, 0, 0.4, -0.4 }
				),
			},
			{
				20,
				"Sine/Out",
				P6(
					{ 18, 0, 0, 0, 0, -0.4 },
					{ -10, 0, 0, 0, 0, 0 },
					{ -60, 0, 10, 0, 0, 0 },
					{ -60, 0, -10, 0, 0, 0 },
					{ 0, 0, 14, 0, 0.4, 0 },
					{ 0, 0, -14, 0, 0.4, 0 }
				),
			},
			{ 36, "Sine/InOut", G },
		},
	},
}
