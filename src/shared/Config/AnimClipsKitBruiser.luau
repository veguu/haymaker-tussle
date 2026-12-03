--!strict
-- AnimClipsKitBruiser - the Bruiser's own clips, v2 (design/kits/elemental_redo_blueprint_v2.md section 3; the v1 set
-- was rejected 2026-12-03 as stiff). Keys: { frame at 60 fps, "<easing to the next key>", pose }; Shared/KitClipBake
-- bakes them exactly as Eclipse Animator plays keys.
--
-- The actor: a big, slow-footed brawler who hits with the shoulders and hips; every punch drags the body forward.
-- Basis (research v1): GPO Iron Fist's string (the body driving into each hit, a running stride, never back to guard
-- between hits), TSB Garou's step-in, gallery sheet 73 (knockout and body shot). Rules: light hits are 20 frames with
-- the strike on frame 6 (the game's 0.1 s startup); each hit ENDS on the next hit's load, so the string is continuous
-- (hold 3-6 frames, snap in 1-3: vault Guide 9); the finisher keeps a real recovery.
--   BrzHit1  lead (left) hook: the torso whips right through ~75 degrees, ends loaded for the right hand
--   BrzHit2  rear (right) overhand, sinking: ends crouched and turned, loaded for the body shot
--   BrzHit3  left hook to the body from the crouch, digging up: ends with both fists rising for the hammer
--   BrzHit4  the finisher (and the charged punch): both fists over the head, hammered down, knees dropping
--   BrzR     the Quake: crouch, rise onto the toes with the fists high, slam both fists into the floor
--   BrzT     the Charge: shoulder down, head tucked, a heavy driving stride
--
-- Measured axes (animations/hand/pose_probe.py, 2026-12-03): Torso +X leans forward, +Z turns to its own left, pz is
-- height. Right Arm +Z raises forward (90 = level), -X out to the side. Right Leg +Z swings forward, Left Leg +Z back.

local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}
local RA, LA = G["Right Arm"], G["Left Arm"]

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
local LOAD2 = P(
	B(14, -48, -0.12, -14, 22),
	{ -30, 0, 128, 0.55, -0.35, -0.35 },
	{ -10, -30, -112, -0.6, -0.4, -0.45 }
)
local LOAD3 = P(
	B(26, 40, -0.38, -22, 24),
	{ -10, -20, 120, 0.4, -0.3, -0.5 },
	{ 10, 15, -62, -0.55, -0.25, -0.3 }
)
local LOAD4 = P(
	B(-6, -8, -0.08, -10, 18),
	{ -15, -10, 188, 0.2, -0.2, -0.3 },
	{ -15, 10, -188, -0.2, -0.2, -0.3 }
)

return {
	BrzHit1 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", G },
			-- load: the torso turns left, the left fist drops back and out, weight on the back foot
			{
				3,
				"Quad/Out",
				P(B(10, 18, -0.06, -4, 18), RA, { 15, -25, -125, -0.75, -0.45, -0.4 }),
			},
			-- strike: the torso whips right, the left arm swings level across the line, lead foot planted
			{
				6,
				"Sine/InOut",
				P(B(20, -40, -0.12, -12, 26), RA, { -20, 35, -96, -0.25, 0, -0.3 }),
			},
			{
				11,
				"Quad/InOut",
				P(B(21, -46, -0.13, -13, 26), RA, { -18, 46, -92, -0.2, 0, -0.3 }),
			},
			{ 20, "Sine/InOut", LOAD2 },
		},
	},
	BrzHit2 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD2 },
			{
				3,
				"Quad/Out",
				P(B(16, -54, -0.18, -18, 24), { -38, 0, 136, 0.6, -0.4, -0.3 }, LOAD2["Left Arm"]),
			},
			-- strike: the right fist comes over the top and down, the body sinking behind it
			{ 6, "Sine/InOut", P(B(30, 38, -0.3, -24, 28), { -12, -22, 96, 0.15, 0, -0.35 }, LA) },
			{
				11,
				"Quad/InOut",
				P(B(31, 44, -0.33, -24, 28), { -10, -26, 90, 0.12, 0, -0.35 }, LA),
			},
			{ 20, "Sine/InOut", LOAD3 },
		},
	},
	BrzHit3 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD3 },
			{
				3,
				"Quad/Out",
				P(
					B(28, 46, -0.42, -22, 24),
					LOAD3["Right Arm"],
					{ 14, 10, -56, -0.6, -0.25, -0.25 }
				),
			},
			-- strike: the left fist digs up into the body, the torso turning right and rising a little
			{
				6,
				"Sine/InOut",
				P(B(20, -34, -0.3, -18, 28), RA, { -14, 42, -78, -0.15, 0, -0.35 }),
			},
			{
				11,
				"Quad/InOut",
				P(B(19, -40, -0.28, -18, 28), RA, { -12, 48, -84, -0.12, 0, -0.35 }),
			},
			{ 20, "Sine/InOut", LOAD4 },
		},
	},
	BrzHit4 = {
		frames = 40,
		strike = 10,
		keys = {
			{ 0, "Sine/Out", LOAD4 },
			-- up on the toes, the fists high and back over the head
			{
				6,
				"Quad/In",
				P(
					B(-12, -4, 0.12, -8, 16),
					{ -10, -15, 205, 0.1, -0.1, -0.2 },
					{ -10, 15, -205, -0.1, -0.1, -0.2 }
				),
			},
			-- strike: both fists hammered down onto the target, the knees dropping
			{
				10,
				"Sine/Out",
				P(
					B(36, 0, -0.5, -20, 30),
					{ -6, -24, 72, 0.1, 0, -0.4 },
					{ -6, 24, -72, -0.1, 0, -0.4 }
				),
			},
			{
				22,
				"Sine/InOut",
				P(
					B(38, 2, -0.52, -20, 30),
					{ -6, -26, 68, 0.1, 0, -0.4 },
					{ -6, 26, -68, -0.1, 0, -0.4 }
				),
			},
			{ 40, "Sine/InOut", G },
		},
	},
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
