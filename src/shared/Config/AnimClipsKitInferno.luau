--!strict
-- AnimClipsKitInferno - the Inferno's two specials (its stance, block and M1 string are in AnimClipsKitStyles).
-- Keys: { frame at 60 fps, "<easing to the next key>", pose }; Shared/KitClipBake bakes them exactly as Eclipse
-- Animator plays keys.
--   InfR     the Fireball throw ; InfT the Blastoff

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
	-- The Fireball: the right hand drawn back to the hip as the body coils away, then thrown out level with a step,
	-- the whole body behind it (GPO and JJS projectile casts: a big wind-up, a long follow-through; research v1).
	InfR = {
		frames = 50,
		strike = 13,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				9,
				"Quad/In",
				P(
					B(6, 52, -0.1, -10, 18),
					{ 20, 0, 10, 0.5, 0.3, -0.2 },
					{ -10, 0, -100, -0.4, 0, -0.35 }
				),
			},
			{
				13,
				"Cubic/Out",
				P(
					B(26, -36, -0.16, -26, 30),
					{ -4, 0, 94, 0.15, 0.05, -0.45 },
					{ -10, 0, -40, -0.5, 0.1, -0.25 }
				),
			},
			{
				26,
				"Quad/InOut",
				P(
					B(27, -40, -0.17, -26, 30),
					{ -4, 0, 92, 0.15, 0.05, -0.45 },
					{ -10, 0, -36, -0.5, 0.1, -0.25 }
				),
			},
			{ 50, "Sine/InOut", G },
		},
	},
	-- The Blastoff: a deep crouch with the fists down, then launched straight up, stretched, both fists over the head;
	-- held in the air with the knees tucked (TSB's uppercut launch, sheet tsb_garou_uppercut_slam_6fps).
	InfT = {
		frames = 40,
		strike = 11,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				7,
				"Quad/In",
				P(
					B(22, 0, -0.46, -8, 10),
					{ 10, 0, -30, 0.3, 0.1, -0.2 },
					{ -10, 0, 30, -0.3, 0.1, -0.2 }
				),
			},
			{
				11,
				"Cubic/Out",
				P(
					B(-10, 0, 0.2, -10, -10),
					{ -15, 0, 176, 0.2, -0.2, -0.35 },
					{ 15, 0, -176, -0.2, -0.2, -0.35 }
				),
			},
			{
				20,
				"Sine/InOut",
				P(
					B(-4, 0, 0.1, 0, 0),
					{ -30, 0, 160, 0.2, -0.2, -0.35 },
					{ 30, 0, -160, -0.2, -0.2, -0.35 },
					{ 2, 0, 50, 0, 0.45, 0 },
					{ 1.5, 0, -30, 0, 0.3, 0 }
				),
			},
			{
				40,
				"Sine/InOut",
				P(
					B(-2, 0, 0.1, 0, 0),
					{ -40, 0, 150, 0.2, -0.2, -0.35 },
					{ 40, 0, -150, -0.2, -0.2, -0.35 },
					{ 2, 0, 44, 0, 0.4, 0 },
					{ 1.5, 0, -24, 0, 0.25, 0 }
				),
			},
		},
	},
}
