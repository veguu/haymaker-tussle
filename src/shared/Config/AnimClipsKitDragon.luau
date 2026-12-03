--!strict
-- AnimClipsKitDragon - the Dragon's own clips. The M1 string is v2 (design/kits/elemental_redo_blueprint_v2.md,
-- 2026-12-03; the v1 string was rejected as stiff); the specials' keys are v1. Keys: { frame at 60 fps, "<easing to
-- the next key>", pose }; Shared/KitClipBake bakes them exactly as Eclipse Animator plays keys.
--
-- The actor: heavy and regal; open-hand palms and claws, the arms spread wide like wings between strikes.
-- Basis (research v1): GPO's walk-in strings; the dragon references (MGHU2mlclyA: claw streaks, a two-handed blast).
-- Light hits 20 frames, strike on frame 6; each ends on the next hit's load.
--   DrgHit1  a right palm strike, the left arm spread wide
--   DrgHit2  a left claw swiped flat across
--   DrgHit3  a right claw ripped upward
--   DrgHit4  the finisher (and the charged punch): both arms spread wide, then both palms driven out together
--   DrgR     the Breath (v1 keys); DrgT the Wingbeat (v1 keys)

local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}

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
	B(10, -36, -0.1, -10, 22),
	{ -10, 0, 96, 0.3, 0, -0.35 },
	{ 80, 0, -110, -0.5, -0.2, -0.35 }
)
local LOAD3 = P(
	B(16, 40, -0.16, -14, 24),
	{ 10, 0, 30, 0.4, 0.1, -0.25 },
	{ -40, 0, -96, -0.3, 0, -0.35 }
)
local LOAD4 = P(
	B(-4, 0, -0.06, -12, 20),
	{ -90, 0, 100, 0.3, -0.1, -0.35 },
	{ 90, 0, -100, -0.3, -0.1, -0.35 }
)

return {
	DrgHit1 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", G },
			{
				3,
				"Quad/Out",
				P(
					B(6, 20, -0.04, -6, 16),
					{ -20, 0, 120, 0.55, -0.35, -0.35 },
					{ 60, 0, -120, -0.6, -0.3, -0.35 }
				),
			},
			-- the right palm out level, the left arm spread wide behind like a wing
			{
				6,
				"Sine/InOut",
				P(
					B(16, -32, -0.1, -10, 22),
					{ -4, 0, 94, 0.3, 0, -0.38 },
					{ 80, 0, -100, -0.5, -0.2, -0.35 }
				),
			},
			{
				11,
				"Quad/InOut",
				P(
					B(17, -36, -0.1, -10, 22),
					{ -4, 0, 92, 0.3, 0, -0.38 },
					{ 84, 0, -104, -0.5, -0.2, -0.35 }
				),
			},
			{ 20, "Sine/InOut", LOAD2 },
		},
	},
	DrgHit2 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD2 },
			{
				3,
				"Quad/Out",
				P(
					B(12, -44, -0.12, -12, 24),
					{ -40, 0, 100, 0.4, -0.1, -0.35 },
					{ 90, 0, -100, -0.4, -0.2, -0.35 }
				),
			},
			-- the left claw swiped flat across the target, the body turning through 80 degrees
			{
				6,
				"Sine/InOut",
				P(
					B(18, 36, -0.16, -14, 24),
					{ 10, 0, 40, 0.4, 0.1, -0.25 },
					{ -40, 0, -94, -0.25, 0, -0.35 }
				),
			},
			{
				11,
				"Quad/InOut",
				P(
					B(18, 42, -0.16, -14, 24),
					{ 10, 0, 34, 0.4, 0.1, -0.25 },
					{ -48, 0, -92, -0.2, 0, -0.35 }
				),
			},
			{ 20, "Sine/InOut", LOAD3 },
		},
	},
	DrgHit3 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD3 },
			{
				3,
				"Quad/Out",
				P(B(22, 30, -0.24, -14, 24), { 10, 0, 0, 0.4, 0.2, -0.2 }, LOAD3["Left Arm"]),
			},
			-- the right claw ripped up from the hip past the face, the body rising
			{
				6,
				"Sine/InOut",
				P(
					B(2, -20, -0.04, -12, 22),
					{ -20, 0, 170, 0.3, -0.3, -0.4 },
					{ -20, 0, -60, -0.4, 0, -0.3 }
				),
			},
			{
				11,
				"Quad/InOut",
				P(
					B(0, -24, -0.02, -12, 22),
					{ -24, 0, 176, 0.3, -0.3, -0.4 },
					{ -20, 0, -60, -0.4, 0, -0.3 }
				),
			},
			{ 20, "Sine/InOut", LOAD4 },
		},
	},
	DrgHit4 = {
		frames = 40,
		strike = 11,
		keys = {
			{ 0, "Sine/Out", LOAD4 },
			-- the wings: both arms spread wide and back, the chest open
			{
				7,
				"Quad/In",
				P(
					B(-10, 0, -0.04, -12, 20),
					{ -100, 0, 80, 0.3, -0.1, -0.3 },
					{ 100, 0, -80, -0.3, -0.1, -0.3 }
				),
			},
			-- both palms driven out together at chest height, the body sunk and leaning into them
			{
				11,
				"Sine/Out",
				P(
					B(26, 0, -0.3, -24, 28),
					{ 8, 0, 92, 0.05, 0, -0.42 },
					{ -8, 0, -92, -0.05, 0, -0.42 }
				),
			},
			{
				24,
				"Sine/InOut",
				P(
					B(27, 0, -0.31, -24, 28),
					{ 8, 0, 90, 0.05, 0, -0.42 },
					{ -8, 0, -90, -0.05, 0, -0.42 }
				),
			},
			{ 40, "Sine/InOut", G },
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
				P6(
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
				P6(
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
				P6(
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
				P6(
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
				P6(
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
				P6(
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
				P6(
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
