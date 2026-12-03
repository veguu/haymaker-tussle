--!strict
-- AnimClipsKitBruiser - the Bruiser's two specials (its stance, block and M1 string are in AnimClipsKitStyles).
-- Keys: { frame at 60 fps, "<easing to the next key>", pose }; Shared/KitClipBake bakes them exactly as Eclipse
-- Animator plays keys.
--   BrzR     the Quake: crouch, rise onto the toes with the fists high, slam both fists into the floor
--   BrzT     the Charge: shoulder down, head tucked, a heavy driving stride

local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}

-- The body below the arms: torso lean (X), turn (Z) and height (pz, negative = down); the head keeps looking at the
-- target (it counter-turns the torso); the legs keep the feet on the floor (they counter the lean, the turn and the
-- drop) and take a stride: rStep / lStep in degrees, positive = that foot FORWARD.
local function B(
	lean: number,
	turn: number,
	drop: number,
	rStep: number,
	lStep: number,
	look: number?
)
	local face = look or 0
	-- A turned AND leaned torso tilts sideways (CFrame.Angles applies the turn inside the lean), lifting one hip and
	-- dropping the other by about sin(lean) x sin(turn) studs: measured +0.22 / -0.20 at lean 20, turn -40. Each leg
	-- slides along its length to cancel it, and up by the drop.
	local tilt = math.sin(math.rad(lean)) * math.sin(math.rad(turn))
	return {
		["Torso"] = { lean, 0, turn, 0, 0, drop },
		["Head"] = { -lean * 0.6, 0, -turn * 0.85 + face, 0, 0, 0 },
		-- a forward lean swings the hips back and the feet with them: each leg swings forward by the lean to stay under
		["Right Leg"] = { 2, -turn * 0.8, lean + rStep, 0, -drop + tilt, 0 },
		["Left Leg"] = { 1.5, -turn * 0.8, -lean - lStep, 0, -drop - tilt, 0 },
	}
end

-- A pose: the body from B plus the two arms.
local function P(body: { [string]: { number } }, ra: { number }, la: { number })
	local pose = table.clone(body)
	pose["Right Arm"] = ra
	pose["Left Arm"] = la
	return pose
end

-- The string's shared poses (each hit's end is the next one's start).

return {
	BrzR = {
		frames = 60,
		strike = 24,
		keys = {
			{ 0, "Sine/InOut", G },
			-- the load: a crouch, the fists swung down and back
			{
				9,
				"Sine/InOut",
				P(
					B(22, 0, -0.35, -6, 6),
					{ -10, 0, -30, 0.2, 0, -0.2 },
					{ -10, 0, 30, -0.2, 0, -0.2 }
				),
			},
			-- the rise: up on the toes, leaning back, both fists over the head
			{
				19,
				"Quad/In",
				P(
					B(-14, 0, 0.3, -4, 4),
					{ -12, 0, 200, 0.1, -0.1, -0.3 },
					{ -12, 0, -200, -0.1, -0.1, -0.3 }
				),
			},
			-- the slam: the fists into the floor, the body folded over them, the feet wide
			{
				24,
				"Cubic/Out",
				P(
					B(48, 0, -0.85, -10, 10),
					{ 0, 0, 30, 0.15, 0.1, -0.2 },
					{ 0, 0, -30, -0.15, 0.1, -0.2 }
				),
			},
			{
				40,
				"Quad/InOut",
				P(
					B(50, 0, -0.88, -10, 10),
					{ 0, 0, 28, 0.15, 0.1, -0.2 },
					{ 0, 0, -28, -0.15, 0.1, -0.2 }
				),
			},
			{ 60, "Sine/InOut", G },
		},
	},
	BrzT = {
		frames = 40,
		strike = 7,
		keys = {
			{ 0, "Sine/Out", G },
			-- shoulder down: the left shoulder leads, the head tucked, the arms tight; then a driving stride
			{
				7,
				"Sine/InOut",
				P(
					B(36, -50, -0.15, -28, 30),
					{ -10, 0, 60, 0.3, 0, -0.2 },
					{ 10, -30, -70, -0.2, -0.3, -0.3 }
				),
			},
			{
				17,
				"Sine/InOut",
				P(
					B(38, -50, -0.2, 26, -22),
					{ -10, 0, 66, 0.3, 0, -0.2 },
					{ 10, -30, -70, -0.2, -0.3, -0.3 }
				),
			},
			{
				27,
				"Sine/InOut",
				P(
					B(36, -50, -0.15, -28, 30),
					{ -10, 0, 60, 0.3, 0, -0.2 },
					{ 10, -30, -70, -0.2, -0.3, -0.3 }
				),
			},
			{
				40,
				"Sine/InOut",
				P(
					B(38, -50, -0.2, 26, -22),
					{ -10, 0, 66, 0.3, 0, -0.2 },
					{ 10, -30, -70, -0.2, -0.3, -0.3 }
				),
			},
		},
	},
}
