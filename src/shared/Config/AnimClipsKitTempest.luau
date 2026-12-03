--!strict
-- AnimClipsKitTempest - the Tempest's two specials (its stance, block and M1 string are in AnimClipsKitStyles).
-- Keys: { frame at 60 fps, "<easing to the next key>", pose }; Shared/KitClipBake bakes them exactly as Eclipse
-- Animator plays keys.
--   TmpR     the Twister ; TmpT the Gale Step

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
	-- The Twister: the body wound right with both arms swept out, then whipped left through 120 degrees, the arms
	-- flinging the wind forward, the body leaning after it (the tornado references: a cast that spins).
	TmpR = {
		frames = 44,
		strike = 15,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				10,
				"Quad/In",
				P(
					B(6, -70, -0.1, -12, 20),
					{ -90, 0, 30, 0.3, 0, -0.3 },
					{ 40, 0, -100, -0.3, 0, -0.3 }
				),
			},
			{
				15,
				"Cubic/Out",
				P(
					B(18, 52, -0.16, -14, 24),
					{ 10, 0, 96, 0.2, 0, -0.4 },
					{ 90, 0, -60, -0.3, 0, -0.3 }
				),
			},
			{
				30,
				"Quad/InOut",
				P(
					B(19, 60, -0.17, -14, 24),
					{ 14, 0, 92, 0.2, 0, -0.4 },
					{ 94, 0, -56, -0.3, 0, -0.3 }
				),
			},
			{ 44, "Sine/InOut", G },
		},
	},
	-- The Gale Step: a blink dash, the body thrown flat forward and the arms trailing straight back (the dash poses of
	-- TSB and JJS: the hardest lean of any move).
	TmpT = {
		frames = 40,
		strike = 6,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				6,
				"Cubic/Out",
				P(
					B(42, 0, -0.3, -34, 30),
					{ 10, 0, -50, 0.3, 0.1, -0.2 },
					{ -10, 0, 50, -0.3, 0.1, -0.2 }
				),
			},
			{
				10,
				"Sine/InOut",
				P(
					B(44, 0, -0.32, -36, 32),
					{ 10, 0, -56, 0.3, 0.1, -0.2 },
					{ -10, 0, 56, -0.3, 0.1, -0.2 }
				),
			},
			{
				26,
				"Quad/InOut",
				P(
					B(30, 0, -0.2, -20, 24),
					{ -10, 0, 60, 0.4, -0.1, -0.3 },
					{ 10, 0, -60, -0.4, -0.1, -0.3 }
				),
			},
			{ 40, "Sine/InOut", G },
		},
	},
}
