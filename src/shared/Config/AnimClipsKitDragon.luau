--!strict
-- AnimClipsKitDragon - the Dragon's two specials (its stance, block and M1 string are in AnimClipsKitStyles).
-- Keys: { frame at 60 fps, "<easing to the next key>", pose }; Shared/KitClipBake bakes them exactly as Eclipse
-- Animator plays keys.
--   DrgR     the Breath ; DrgT the Wingbeat

local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}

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
	-- The Breath: rearing back with the chest up and the arms spread wide like wings (the inhale), then thrown forward
	-- and down, head first, the arms spread forward, held while the fire pours (the dragon references).
	DrgR = {
		frames = 90,
		strike = 21,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				16,
				"Quad/In",
				P(
					B(-16, 0, 0.04, -10, 18),
					{ -100, 0, 60, 0.3, -0.1, -0.3 },
					{ 100, 0, -60, -0.3, -0.1, -0.3 }
				),
			},
			{
				21,
				"Cubic/Out",
				P(
					B(22, 0, -0.24, -22, 28),
					{ -50, 0, 80, 0.3, 0, -0.35 },
					{ 50, 0, -80, -0.3, 0, -0.35 }
				),
			},
			{
				45,
				"Sine/InOut",
				P(
					B(24, 0, -0.26, -22, 28),
					{ -54, 0, 76, 0.3, 0, -0.35 },
					{ 54, 0, -76, -0.3, 0, -0.35 }
				),
			},
			{
				70,
				"Sine/InOut",
				P(
					B(22, 0, -0.24, -22, 28),
					{ -50, 0, 80, 0.3, 0, -0.35 },
					{ 50, 0, -80, -0.3, 0, -0.35 }
				),
			},
			{ 90, "Sine/InOut", G },
		},
	},
	-- The Wingbeat: both arms raised high out to the sides, then beaten down hard, the knees bending with it; held in
	-- the air with the arms spread.
	DrgT = {
		frames = 36,
		strike = 6,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				3,
				"Quad/In",
				P(
					B(-6, 0, 0.04, -6, 10),
					{ -150, 0, 20, 0.2, -0.2, -0.3 },
					{ 150, 0, -20, -0.2, -0.2, -0.3 }
				),
			},
			{
				6,
				"Cubic/Out",
				P(
					B(14, 0, -0.3, -8, 12),
					{ -30, 0, 10, 0.3, 0.1, -0.2 },
					{ 30, 0, -10, -0.3, 0.1, -0.2 }
				),
			},
			{
				10,
				"Sine/InOut",
				P(
					B(10, 0, -0.2, -8, 12),
					{ -40, 0, 14, 0.3, 0.1, -0.2 },
					{ 40, 0, -14, -0.3, 0.1, -0.2 }
				),
			},
			{
				36,
				"Sine/InOut",
				P(B(4, 0, 0, -6, 10), { -80, 0, 20, 0.3, 0, -0.3 }, { 80, 0, -20, -0.3, 0, -0.3 }),
			},
		},
	},
}
