--!strict
-- AnimClipsKitFrost - the Frost's own clips. The M1 string is v2 (design/kits/elemental_redo_blueprint_v2.md, 2026-12-03;
-- the v1 string was rejected as stiff); the specials' keys are v1. Keys: { frame at 60 fps, "<easing to the next key>",
-- pose }; Shared/KitClipBake bakes them exactly as Eclipse Animator plays keys.
--
-- The actor: a precise, cold technician. Short clean strikes with the palms, the feet sliding, the head level.
-- Basis (research v1): GPO's strings (the body driving into each hit, never back to guard between hits), TSB Garou's
-- step-in; R6 sheets 70-89 for palm and knee shapes. Light hits 20 frames, strike on frame 6; each ends on the next
-- hit's load; the finisher keeps its recovery.
--   FrsHit1  straight left palm, the body turning in behind it
--   FrsHit2  right palm to the chest, the hips squaring
--   FrsHit3  a rising left knee, both hands pulling down
--   FrsHit4  the finisher (and the charged punch): both palms drawn to the hips, then thrust together from a sunk slide
--   FrsR     the Glacier stomp (v1 keys); FrsT the Frostbite skate (v1 keys)

local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}
local RA, LA = G["Right Arm"], G["Left Arm"]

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
	B(12, -34, -0.06, -10, 24),
	{ -22, 0, 124, 0.55, -0.35, -0.35 },
	{ -8, 0, -96, -0.3, 0, -0.3 }
)
local LOAD3 = P(
	B(4, 10, -0.04, -6, 12),
	{ -10, 0, 150, 0.5, -0.6, -0.5 },
	{ -10, 0, -150, -0.7, -0.55, -0.5 }
)
local LOAD4 = P(
	B(14, 0, -0.18, -12, 18),
	{ 10, 0, 18, 0.3, 0.2, -0.2 },
	{ -10, 0, -18, -0.3, 0.2, -0.2 }
)

return {
	FrsHit1 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", G },
			{ 3, "Quad/Out", P(B(8, 16, -0.03, -4, 14), RA, { 0, 0, -120, -0.7, -0.4, -0.4 }) },
			{ 6, "Sine/InOut", P(B(16, -30, -0.06, -10, 24), RA, { -8, 0, -94, -0.3, 0, -0.32 }) },
			{
				11,
				"Quad/InOut",
				P(B(17, -32, -0.06, -10, 24), RA, { -8, 0, -92, -0.28, 0, -0.32 }),
			},
			{ 20, "Sine/InOut", LOAD2 },
		},
	},
	FrsHit2 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD2 },
			{
				3,
				"Quad/Out",
				P(B(13, -40, -0.08, -12, 26), { -26, 0, 120, 0.6, -0.4, -0.3 }, LOAD2["Left Arm"]),
			},
			{ 6, "Sine/InOut", P(B(20, 28, -0.1, -16, 26), { -8, 0, 94, 0.3, 0, -0.34 }, LA) },
			{ 11, "Quad/InOut", P(B(21, 31, -0.1, -16, 26), { -8, 0, 92, 0.28, 0, -0.34 }, LA) },
			{ 20, "Sine/InOut", LOAD3 },
		},
	},
	FrsHit3 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD3 },
			{
				3,
				"Quad/Out",
				P(
					B(0, 8, 0.02, -8, 6),
					{ -10, 0, 160, 0.5, -0.5, -0.5 },
					{ -10, 0, -160, -0.7, -0.5, -0.5 }
				),
			},
			-- the knee drives up to chest height, both hands pulling the target down onto it
			{
				6,
				"Sine/InOut",
				P(
					B(-6, -6, 0.05, -4, 0),
					{ 10, 0, 70, 0.4, 0.1, -0.3 },
					{ -10, 0, -70, -0.4, 0.1, -0.3 },
					nil,
					{ 1.5, 4.8, -98, 0, 0.35, 0 }
				),
			},
			{
				11,
				"Quad/InOut",
				P(
					B(-5, -6, 0.04, -4, 0),
					{ 10, 0, 66, 0.4, 0.1, -0.3 },
					{ -10, 0, -66, -0.4, 0.1, -0.3 },
					nil,
					{ 1.5, 4.8, -92, 0, 0.3, 0 }
				),
			},
			{ 20, "Sine/InOut", LOAD4 },
		},
	},
	FrsHit4 = {
		frames = 40,
		strike = 11,
		keys = {
			{ 0, "Sine/Out", LOAD4 },
			{
				7,
				"Quad/In",
				P(
					B(10, 0, -0.24, -14, 20),
					{ 14, 0, 6, 0.35, 0.3, -0.15 },
					{ -14, 0, -6, -0.35, 0.3, -0.15 }
				),
			},
			-- both palms thrust out together at chest height, the body sunk low and sliding in on a long stance
			{
				11,
				"Sine/Out",
				P(
					B(30, 0, -0.34, -26, 30),
					{ 6, 0, 92, 0.05, 0, -0.42 },
					{ -6, 0, -92, -0.05, 0, -0.42 }
				),
			},
			{
				24,
				"Sine/InOut",
				P(
					B(31, 0, -0.35, -26, 30),
					{ 6, 0, 90, 0.05, 0, -0.42 },
					{ -6, 0, -90, -0.05, 0, -0.42 }
				),
			},
			{ 40, "Sine/InOut", G },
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
				P6(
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
				P6(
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
				P6(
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
				P6(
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
				P6(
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
				P6(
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
