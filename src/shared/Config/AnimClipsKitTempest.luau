--!strict
-- AnimClipsKitTempest - the Tempest's own clips. The M1 string is v2 (design/kits/elemental_redo_blueprint_v2.md,
-- 2026-12-03; the v1 string was rejected as stiff); the specials' keys are v1. Keys: { frame at 60 fps, "<easing to
-- the next key>", pose }; Shared/KitClipBake bakes them exactly as Eclipse Animator plays keys.
--
-- The actor: a light, fast kicker; the legs do most of the work and the body swings round them like wind.
-- Basis (research v1): TSB Garou's string (mostly kicks, the body never squared up), gallery sheet 85 (battlegrounds
-- fist and kick moves from behind). Light hits 20 frames, strike on frame 6; each ends on the next hit's load.
--   TmpHit1  a quick right front snap kick, leaning back off it
--   TmpHit2  a turning left back-fist, the body whipping round
--   TmpHit3  a low right sweep kick from a crouch
--   TmpHit4  the finisher (and the charged punch): a high right roundhouse, the hips turned over
--   TmpR     the Twister (v1 keys); TmpT the Gale Step (v1 keys)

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
	B(4, 40, -0.04, -6, 18),
	{ -10, 0, 150, 0.5, -0.6, -0.5 },
	{ 60, 0, -120, -0.7, -0.4, -0.4 }
)
local LOAD3 = P(
	B(14, -40, -0.28, -14, 24),
	{ -10, 0, 140, 0.5, -0.5, -0.45 },
	{ -10, 0, -140, -0.7, -0.5, -0.45 }
)
local LOAD4 = P(
	B(2, -30, 0, -14, 20),
	{ -30, 0, 130, 0.55, -0.4, -0.4 },
	{ 30, 0, -130, -0.65, -0.4, -0.4 }
)

return {
	TmpHit1 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", G },
			-- the knee comes up first (the chamber), then the shin snaps out level
			{ 3, "Quad/Out", P(B(-4, 8, 0.02, 0, 14), RA, LA, { 2, 0, 70, 0, 0.45, 0 }) },
			{
				6,
				"Sine/InOut",
				P(
					B(-14, 10, 0.04, 0, 14),
					{ -10, 0, 120, 0.55, -0.4, -0.4 },
					{ 30, 0, -60, -0.6, 0, -0.3 },
					{ 2, 0, 88, 0, 0.1, 0 }
				),
			},
			{
				11,
				"Quad/InOut",
				P(
					B(-12, 12, 0.03, 0, 14),
					{ -10, 0, 120, 0.55, -0.4, -0.4 },
					{ 30, 0, -60, -0.6, 0, -0.3 },
					{ 2, 0, 74, 0, 0.3, 0 }
				),
			},
			{ 20, "Sine/InOut", LOAD2 },
		},
	},
	TmpHit2 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD2 },
			{
				3,
				"Quad/Out",
				P(B(6, 56, -0.06, -8, 20), LOAD2["Right Arm"], { 40, 0, -140, -0.75, -0.5, -0.45 }),
			},
			-- the back of the left fist whips round to the side of the head, the body turned through 100 degrees
			{ 6, "Sine/InOut", P(B(12, -44, -0.06, -10, 22), RA, { 70, 0, -96, -0.3, 0, -0.3 }) },
			{ 11, "Quad/InOut", P(B(12, -52, -0.06, -10, 22), RA, { 76, 0, -94, -0.25, 0, -0.3 }) },
			{ 20, "Sine/InOut", LOAD3 },
		},
	},
	TmpHit3 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD3 },
			{ 3, "Quad/Out", P(B(18, -46, -0.36, -16, 26), LOAD3["Right Arm"], LOAD3["Left Arm"]) },
			-- crouched over the left leg, the right leg sweeps low and wide across the floor
			{
				6,
				"Sine/InOut",
				P(
					B(20, 30, -0.4, 0, 26),
					{ -50, 0, 60, 0.5, 0, -0.3 },
					{ -10, 0, -140, -0.7, -0.5, -0.45 },
					{ -30, -10, 62, 0, 0.55, 0 }
				),
			},
			{
				11,
				"Quad/InOut",
				P(
					B(20, 40, -0.4, 0, 26),
					{ -50, 0, 60, 0.5, 0, -0.3 },
					{ -10, 0, -140, -0.7, -0.5, -0.45 },
					{ -34, -10, 58, 0, 0.55, 0 }
				),
			},
			{ 20, "Sine/InOut", LOAD4 },
		},
	},
	TmpHit4 = {
		frames = 40,
		strike = 11,
		keys = {
			{ 0, "Sine/Out", LOAD4 },
			{
				6,
				"Quad/In",
				P(
					B(-4, -20, 0.02, -8, 16),
					LOAD4["Right Arm"],
					LOAD4["Left Arm"],
					{ 2, 0, 60, 0, 0.5, 0 }
				),
			},
			-- the roundhouse: the hips turned over, the right leg out level to the side and round, the body leaning away
			{
				11,
				"Sine/Out",
				P(
					B(-6, 60, 0.04, 0, 12),
					{ -70, 0, 40, 0.4, 0, -0.3 },
					{ 40, 0, -110, -0.6, -0.3, -0.35 },
					{ -10, 0, 92, 0, 0.1, 0 }
				),
			},
			{
				20,
				"Sine/InOut",
				P(
					B(-5, 70, 0.03, 0, 12),
					{ -70, 0, 40, 0.4, 0, -0.3 },
					{ 40, 0, -110, -0.6, -0.3, -0.35 },
					{ -10, 0, 80, 0, 0.25, 0 }
				),
			},
			{ 40, "Sine/InOut", G },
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
				P6(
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
				P6(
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
				P6(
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
				P6(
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
				P6(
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
				P6(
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
				P6(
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
