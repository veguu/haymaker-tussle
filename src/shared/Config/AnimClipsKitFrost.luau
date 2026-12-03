--!strict
-- AnimClipsKitFrost - the Frost's two specials (its stance, block and M1 string are in AnimClipsKitStyles).
-- Keys: { frame at 60 fps, "<easing to the next key>", pose }; Shared/KitClipBake bakes them exactly as Eclipse
-- Animator plays keys.
--   FrsR     the Glacier stomp ; FrsT the Frostbite skate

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
	-- The Glacier stomp: the left knee lifted high with the arms out for balance, then stamped down into a sunk wide
	-- stance, both palms driving at the floor ahead (PSYCHIS' Ice Eruption is cast from a stamp; R6 sheets 70-89).
	FrsR = {
		frames = 50,
		strike = 12,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				8,
				"Quad/In",
				P(
					B(-6, -10, 0.06, -6, 0),
					{ -80, 0, 70, 0.3, -0.1, -0.3 },
					{ 80, 0, -70, -0.3, -0.1, -0.3 },
					nil,
					{ 1.5, 8, -100, 0, 0.35, 0 }
				),
			},
			{
				12,
				"Cubic/Out",
				P(
					B(26, 0, -0.42, -14, 30),
					{ 0, 0, 40, 0.2, 0.1, -0.3 },
					{ 0, 0, -40, -0.2, 0.1, -0.3 }
				),
			},
			{
				30,
				"Quad/InOut",
				P(
					B(27, 0, -0.44, -14, 30),
					{ 0, 0, 36, 0.2, 0.1, -0.3 },
					{ 0, 0, -36, -0.2, 0.1, -0.3 }
				),
			},
			{ 50, "Sine/InOut", G },
		},
	},
	-- The Frostbite skate: a push into a long low glide, the rear leg trailing, both arms swept back (TSB's dashes:
	-- a hard lean, the body low; research v1).
	FrsT = {
		frames = 40,
		strike = 6,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				6,
				"Cubic/Out",
				P(
					B(34, -14, -0.34, -36, 30),
					{ 10, 0, -40, 0.3, 0.1, -0.2 },
					{ -10, 0, 40, -0.3, 0.1, -0.2 }
				),
			},
			{
				24,
				"Sine/InOut",
				P(
					B(32, -10, -0.32, -38, 32),
					{ 10, 0, -46, 0.3, 0.1, -0.2 },
					{ -10, 0, 46, -0.3, 0.1, -0.2 }
				),
			},
			{
				40,
				"Sine/InOut",
				P(
					B(34, -14, -0.34, -36, 30),
					{ 10, 0, -40, 0.3, 0.1, -0.2 },
					{ -10, 0, 40, -0.3, 0.1, -0.2 }
				),
			},
		},
	},
}
