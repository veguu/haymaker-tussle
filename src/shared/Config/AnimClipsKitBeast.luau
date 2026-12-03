--!strict
-- AnimClipsKitBeast - the Beast's own clips. The M1 string is v2 (design/kits/elemental_redo_blueprint_v2.md,
-- 2026-12-03; the v1 string was rejected as stiff); the specials' keys are v1. Keys: { frame at 60 fps, "<easing to
-- the next key>", pose }; Shared/KitClipBake bakes them exactly as Eclipse Animator plays keys.
--
-- The actor: feral. Low, hunched and leaning in, never upright; the arms rake on diagonals like claws.
-- Basis (research v1): GPO's walk-in strings and the creature-style R6 attacks on gallery sheets 74-75 (limbs flung,
-- held poses). Light hits 20 frames, strike on frame 6; each ends on the next hit's load.
--   BstHit1  a right claw raked down from high right to low left
--   BstHit2  a left claw raked back the other way
--   BstHit3  both claws ripped upward from low
--   BstHit4  the finisher (and the charged punch): a lunge, both claws raked down together
--   BstR     the Frenzy rake (v1 keys); BstT the Pounce (v1 keys)

local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}
local LA = G["Left Arm"]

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

local LOW = -0.32 -- the Beast's crouch
local LOAD2 = P(
	B(34, 30, LOW, -14, 26),
	{ 20, 0, 60, 0.4, 0, -0.3 },
	{ 60, 0, -170, -0.6, -0.4, -0.4 }
)
local LOAD3 = P(
	B(40, -24, LOW - 0.06, -16, 28),
	{ 10, 0, 20, 0.35, 0.2, -0.2 },
	{ -10, 0, -20, -0.35, 0.2, -0.2 }
)
local LOAD4 = P(
	B(20, 0, LOW, -14, 24),
	{ -40, 0, 190, 0.2, -0.2, -0.3 },
	{ 40, 0, -190, -0.2, -0.2, -0.3 }
)

return {
	BstHit1 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", G },
			-- dropping into the crouch, the right claw up high and out to the right
			{ 3, "Quad/Out", P(B(28, -26, LOW, -10, 22), { -60, 0, 170, 0.4, -0.4, -0.4 }, LA) },
			-- raked down across the body to low left
			{
				6,
				"Sine/InOut",
				P(
					B(36, 26, LOW, -14, 26),
					{ 30, 0, 64, 0.35, 0, -0.3 },
					{ 0, 0, -120, -0.6, -0.4, -0.4 }
				),
			},
			{
				11,
				"Quad/InOut",
				P(
					B(37, 32, LOW, -14, 26),
					{ 40, 0, 50, 0.35, 0.05, -0.3 },
					{ 0, 0, -120, -0.6, -0.4, -0.4 }
				),
			},
			{ 20, "Sine/InOut", LOAD2 },
		},
	},
	BstHit2 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD2 },
			{
				3,
				"Quad/Out",
				P(B(32, 34, LOW, -14, 26), LOAD2["Right Arm"], { 70, 0, -176, -0.6, -0.4, -0.4 }),
			},
			{
				6,
				"Sine/InOut",
				P(
					B(38, -26, LOW - 0.04, -16, 28),
					{ 20, 0, 80, 0.35, 0, -0.3 },
					{ -30, 0, -64, -0.35, 0, -0.3 }
				),
			},
			{
				11,
				"Quad/InOut",
				P(
					B(39, -32, LOW - 0.04, -16, 28),
					{ 20, 0, 80, 0.35, 0, -0.3 },
					{ -40, 0, -50, -0.35, 0.05, -0.3 }
				),
			},
			{ 20, "Sine/InOut", LOAD3 },
		},
	},
	BstHit3 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD3 },
			{
				3,
				"Quad/Out",
				P(
					B(44, 0, LOW - 0.12, -16, 28),
					{ 14, 0, 6, 0.35, 0.25, -0.15 },
					{ -14, 0, -6, -0.35, 0.25, -0.15 }
				),
			},
			-- both claws ripped up the middle, the body rising out of the crouch
			{
				6,
				"Sine/InOut",
				P(
					B(14, 0, LOW + 0.1, -14, 26),
					{ -20, 0, 160, 0.25, -0.3, -0.4 },
					{ 20, 0, -160, -0.25, -0.3, -0.4 }
				),
			},
			{
				11,
				"Quad/InOut",
				P(
					B(12, 0, LOW + 0.12, -14, 26),
					{ -24, 0, 168, 0.25, -0.3, -0.4 },
					{ 24, 0, -168, -0.25, -0.3, -0.4 }
				),
			},
			{ 20, "Sine/InOut", LOAD4 },
		},
	},
	BstHit4 = {
		frames = 40,
		strike = 11,
		keys = {
			{ 0, "Sine/Out", LOAD4 },
			{
				6,
				"Quad/In",
				P(
					B(10, 0, LOW + 0.04, -12, 22),
					{ -40, 0, 205, 0.15, -0.2, -0.3 },
					{ 40, 0, -205, -0.15, -0.2, -0.3 }
				),
			},
			-- the lunge: thrown far forward on a long stance, both claws raked down onto the target
			{
				11,
				"Sine/Out",
				P(
					B(48, 0, LOW - 0.2, -30, 34),
					{ 20, 0, 50, 0.25, 0.1, -0.3 },
					{ -20, 0, -50, -0.25, 0.1, -0.3 }
				),
			},
			{
				24,
				"Sine/InOut",
				P(
					B(50, 0, LOW - 0.22, -30, 34),
					{ 24, 0, 44, 0.25, 0.1, -0.3 },
					{ -24, 0, -44, -0.25, 0.1, -0.3 }
				),
			},
			{ 40, "Sine/InOut", G },
		},
	},
	BstR = {
		frames = 24,
		strike = 7,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				4,
				"Quad/In",
				P6(
					{ 26, 0, 10, 0, 0, -0.3 },
					{ -20, 0, -8, 0, 0, 0 },
					{ -14, -20, 150, 0.3, -0.3, -0.4 },
					{ -20, 30, -168, -0.4, -0.3, -0.4 },
					{ 2, -10, 6, 0, 0.3, 0 },
					{ 1.6, -10, -20, 0, 0.3, 0 }
				),
			},
			{
				7,
				"Cubic/Out",
				P6(
					{ 30, 0, -24, 0, -0.2, -0.3 },
					{ -24, 0, 20, 0, 0, 0 },
					{ -14, -20, 150, 0.3, -0.3, -0.4 },
					{ 0, -30, -55, 0.1, -0.1, -0.2 },
					{ 3, 20, 14, 0, 0.3, 0.1 },
					{ 0, 18, -26, 0, 0.3, 0 }
				),
			},
			{
				24,
				"Sine/InOut",
				P6(
					{ 28, 0, -10, 0, -0.15, -0.25 },
					{ -22, 0, 8, 0, 0, 0 },
					{ -14, -20, 150, 0.3, -0.3, -0.4 },
					{ -14, 20, -150, -0.3, -0.3, -0.4 },
					{ 3, 6, 12, 0, 0.25, 0.08 },
					{ 0, 6, -24, 0, 0.25, 0 }
				),
			},
		},
	},
	BstT = {
		frames = 40,
		strike = 6,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				6,
				"Quad/In",
				P6(
					{ 26, 0, 0, 0, 0, -0.45 },
					{ -20, 0, 0, 0, 0, 0 },
					{ -8, 0, -30, 0, 0, 0 },
					{ -8, 0, 30, 0, 0, 0 },
					{ 0, 0, 16, 0, 0.45, 0 },
					{ 0, 0, -16, 0, 0.45, 0 }
				),
			},
			{
				10,
				"Cubic/Out",
				P6(
					{ 14, 0, 0, 0, 0, 0.1 },
					{ -8, 0, 0, 0, 0, 0 },
					{ -10, 0, -50, 0, 0, 0 },
					{ -10, 0, 50, 0, 0, 0 },
					{ 0, 0, -20, 0, 0, 0 },
					{ 0, 0, 10, 0, 0, 0 }
				),
			},
			{
				20,
				"Sine/Out",
				P6(
					{ 18, 0, 0, 0, 0, 0 },
					{ -10, 0, 0, 0, 0, 0 },
					{ -20, 0, 150, 0, 0, 0 },
					{ -20, 0, -150, 0, 0, 0 },
					{ 0, 0, 60, 0, 0.35, -0.35 },
					{ 0, 0, -60, 0, 0.35, -0.35 }
				),
			},
			{
				40,
				"Sine/InOut",
				P6(
					{ 16, 0, 0, 0, 0, 0 },
					{ -10, 0, 0, 0, 0, 0 },
					{ -20, 0, 140, 0, 0, 0 },
					{ -20, 0, -140, 0, 0, 0 },
					{ 0, 0, 40, 0, 0.2, -0.2 },
					{ 0, 0, -40, 0, 0.2, -0.2 }
				),
			},
		},
	},
}
