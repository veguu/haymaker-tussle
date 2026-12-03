--!strict
-- AnimClipsKitTrickster - the Trickster's two specials (its stance, block and M1 string are in AnimClipsKitStyles).
-- Keys: { frame at 60 fps, "<easing to the next key>", pose }; Shared/KitClipBake bakes them exactly as Eclipse
-- Animator plays keys.
--   TrkRTell, TrkR the Feint ; TrkT the Flip

local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}
local LA = G["Left Arm"]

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

return {
	-- The Feint's tell: an open, mocking stance, the arms spread low, leaning back, the head cocked (JJS's taunts).
	TrkRTell = {
		frames = 48,
		strike = 3,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				3,
				"Quad/Out",
				P(
					B(-8, 18, 0, -4, 14),
					{ -60, 0, 20, 0.4, 0, -0.3 },
					{ 60, 0, -20, -0.4, 0, -0.3 }
				),
			},
			{
				20,
				"Sine/InOut",
				P(
					B(-10, 22, 0.02, -4, 14),
					{ -66, 0, 24, 0.4, 0, -0.3 },
					{ 66, 0, -24, -0.4, 0, -0.3 }
				),
			},
			{
				34,
				"Sine/InOut",
				P(
					B(-8, 16, 0, -4, 14),
					{ -60, 0, 20, 0.4, 0, -0.3 },
					{ 60, 0, -20, -0.4, 0, -0.3 }
				),
			},
			{
				48,
				"Sine/InOut",
				P(
					B(-9, 20, 0.01, -4, 14),
					{ -64, 0, 22, 0.4, 0, -0.3 },
					{ 64, 0, -22, -0.4, 0, -0.3 }
				),
			},
		},
	},
	-- The Feint's punish: from behind the attacker, a spinning back-fist, the right arm flung out at head height.
	TrkR = {
		frames = 30,
		strike = 5,
		keys = {
			{ 0, "Sine/InOut", G },
			{ 3, "Quad/Out", P(B(6, 50, -0.04, -8, 16), { 30, 0, 130, 0.5, -0.3, -0.35 }, LA) },
			{ 5, "Cubic/Out", P(B(14, -60, -0.08, -10, 22), { -96, 0, 84, 0.4, 0, -0.3 }, LA) },
			{ 13, "Quad/InOut", P(B(14, -66, -0.08, -10, 22), { -100, 0, 78, 0.4, 0, -0.3 }, LA) },
			{ 30, "Sine/InOut", G },
		},
	},
	-- The Flip: a crouch, then a hop back with the body thrown back and the legs tucked, landing low.
	TrkT = {
		frames = 36,
		strike = 4,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				4,
				"Quad/In",
				P(
					B(20, 0, -0.4, -6, 8),
					{ 10, 0, -30, 0.3, 0.1, -0.2 },
					{ -10, 0, 30, -0.3, 0.1, -0.2 }
				),
			},
			{
				10,
				"Sine/Out",
				P(
					B(-40, 0, 0.1, 0, 0),
					{ -40, 0, 170, 0.2, -0.2, -0.35 },
					{ 40, 0, -170, -0.2, -0.2, -0.35 },
					{ 2, 0, 80, 0, 0.5, 0 },
					{ 1.5, 0, -80, 0, 0.5, 0 }
				),
			},
			{
				20,
				"Sine/InOut",
				P(
					B(-20, 0, 0.05, 0, 0),
					{ -50, 0, 130, 0.2, -0.2, -0.35 },
					{ 50, 0, -130, -0.2, -0.2, -0.35 },
					{ 2, 0, 50, 0, 0.35, 0 },
					{ 1.5, 0, -50, 0, 0.35, 0 }
				),
			},
			{
				26,
				"Quad/Out",
				P(
					B(16, 0, -0.36, -10, 14),
					{ -30, 0, 60, 0.3, 0, -0.3 },
					{ 30, 0, -60, -0.3, 0, -0.3 }
				),
			},
			{ 36, "Sine/InOut", G },
		},
	},
}
