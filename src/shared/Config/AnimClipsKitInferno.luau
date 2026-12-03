--!strict
-- AnimClipsKitInferno - the Inferno's own clips. The M1 string is v2 (design/kits/elemental_redo_blueprint_v2.md,
-- 2026-12-03; the v1 string was rejected as stiff); the specials' keys are v1. Keys: { frame at 60 fps, "<easing to
-- the next key>", pose }; Shared/KitClipBake bakes them exactly as Eclipse Animator plays keys.
--
-- The actor: a hot-headed boxer who throws everything wide and fast, fists trailing flame, up on the toes.
-- Basis (research v1): GPO Iron Fist's string and the fire-fist showcase UWFAzh9Wk90; TSB Garou's step-in. Light hits
-- 20 frames, strike on frame 6; each ends on the next hit's load.
--   InfHit1  a wide left hook, the elbow up, the body whipping right
--   InfHit2  a wide right hook back the other way
--   InfHit3  a left uppercut out of a crouch, rising onto the toes
--   InfHit4  the finisher (and the charged punch): a right straight with the whole body thrown behind it
--   InfR     the Fireball throw (v1 keys); InfT the Blastoff (v1 keys)

local G = {
	["Torso"] = { 7, 0, -12, 0, 0, 0.09 },
	["Head"] = { -4.1, 0, 8.25, 0, 0, 0 },
	["Right Arm"] = { -7.564, 2.755, 160.1, 0.63, -0.775, -0.635 },
	["Left Arm"] = { -7.564, -2.755, -160.1, -0.902, -0.635, -0.695 },
	["Right Leg"] = { 1.998, -0.119, -2.95, -0.001, -0.017, 0 },
	["Left Leg"] = { 1.666, -0.738, -23.074, -0.006, -0.015, 0 },
}
local RA, LA = G["Right Arm"], G["Left Arm"]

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
	B(12, -52, -0.04, -10, 22),
	{ -40, 0, 120, 0.6, -0.3, -0.3 },
	{ -10, 0, -130, -0.65, -0.45, -0.45 }
)
local LOAD3 = P(
	B(10, 48, -0.06, -14, 20),
	{ -8, 0, 140, 0.5, -0.5, -0.45 },
	{ 0, 0, -40, -0.6, -0.1, -0.3 }
)
local LOAD4 = P(
	B(6, 36, 0.02, -16, 22),
	{ -12, 0, 118, 0.62, -0.35, -0.3 },
	{ -10, 0, -150, -0.75, -0.55, -0.5 }
)

return {
	InfHit1 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", G },
			{ 3, "Quad/Out", P(B(8, 24, 0, -4, 16), RA, { 30, 0, -110, -0.8, -0.4, -0.4 }) },
			-- the elbow up level with the fist, the arm sweeping round past the line
			{
				6,
				"Sine/InOut",
				P(B(16, -46, -0.04, -10, 22), RA, { -40, 0, -92, -0.2, 0.05, -0.3 }),
			},
			{
				11,
				"Quad/InOut",
				P(B(17, -54, -0.04, -10, 22), RA, { -48, 0, -90, -0.15, 0.05, -0.3 }),
			},
			{ 20, "Sine/InOut", LOAD2 },
		},
	},
	InfHit2 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD2 },
			{
				3,
				"Quad/Out",
				P(B(13, -58, -0.05, -12, 24), { -50, 0, 112, 0.65, -0.3, -0.3 }, LOAD2["Left Arm"]),
			},
			{ 6, "Sine/InOut", P(B(18, 46, -0.06, -14, 22), { 40, 0, 92, 0.2, 0.05, -0.3 }, LA) },
			{ 11, "Quad/InOut", P(B(18, 54, -0.06, -14, 22), { 48, 0, 90, 0.15, 0.05, -0.3 }, LA) },
			{ 20, "Sine/InOut", LOAD3 },
		},
	},
	InfHit3 = {
		frames = 20,
		strike = 6,
		keys = {
			{ 0, "Sine/Out", LOAD3 },
			{
				3,
				"Quad/Out",
				P(B(16, 30, -0.3, -12, 20), LOAD3["Right Arm"], { 0, 0, -20, -0.5, 0, -0.25 }),
			},
			-- the left fist drives straight up the middle, the body rising onto its toes and leaning back
			{
				6,
				"Sine/InOut",
				P(B(-8, -14, 0.08, -12, 18), RA, { -18, 0, -170, -0.3, -0.2, -0.4 }),
			},
			{
				11,
				"Quad/InOut",
				P(B(-9, -16, 0.09, -12, 18), RA, { -20, 0, -174, -0.28, -0.2, -0.4 }),
			},
			{ 20, "Sine/InOut", LOAD4 },
		},
	},
	InfHit4 = {
		frames = 40,
		strike = 11,
		keys = {
			{ 0, "Sine/Out", LOAD4 },
			{
				7,
				"Quad/In",
				P(B(10, 46, -0.05, -18, 24), { -20, 0, 110, 0.7, -0.3, -0.25 }, LOAD4["Left Arm"]),
			},
			-- the straight: the right arm level and fully out, the shoulder through, the rear heel up
			{
				11,
				"Sine/Out",
				P(
					B(28, -40, -0.12, -28, 30),
					{ 0, 0, 92, 0.1, 0.1, -0.45 },
					{ -20, 0, -140, -0.7, -0.5, -0.45 }
				),
			},
			{
				24,
				"Sine/InOut",
				P(
					B(29, -44, -0.13, -28, 30),
					{ 0, 0, 90, 0.1, 0.1, -0.45 },
					{ -20, 0, -140, -0.7, -0.5, -0.45 }
				),
			},
			{ 40, "Sine/InOut", G },
		},
	},
	InfR = {
		frames = 50,
		strike = 13,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				11,
				"Quad/In",
				{
					["Torso"] = { 6, 2, -42, 0, 0.12, -0.05 },
					["Head"] = { -4, 0, 38, 0, 0, 0 },
					["Right Arm"] = { -6, 4, -28, 0.15, 0.15, 0.2 },
					["Left Arm"] = { 0, 12, -96, -0.3, 0, -0.2 },
					["Right Leg"] = { 2, 34, 6, 0, 0.06, 0.05 },
					["Left Leg"] = { 1.5, 32, -24, 0, 0.06, 0 },
				},
			},
			{
				13,
				"Cubic/Out",
				{
					["Torso"] = { 12, -2, 34, 0, -0.22, -0.06 },
					["Head"] = { -6, 0, -28, 0, 0, 0 },
					["Right Arm"] = { 0, -4, 92, 0.42, -0.1, -0.32 },
					["Left Arm"] = { -10, -6, -150, -0.8, -0.6, -0.6 },
					["Right Leg"] = { 4, -32, 6, 0, 0.1, 0.05 },
					["Left Leg"] = { -2, -30, -26, 0, 0.08, 0 },
				},
			},
			{
				24,
				"Quad/InOut",
				{
					["Torso"] = { 12, -2, 38, 0, -0.24, -0.06 },
					["Head"] = { -6, 0, -31, 0, 0, 0 },
					["Right Arm"] = { 0, -4, 90, 0.43, -0.1, -0.33 },
					["Left Arm"] = { -10, -6, -148, -0.8, -0.6, -0.6 },
					["Right Leg"] = { 4, -35, 6, 0, 0.1, 0.05 },
					["Left Leg"] = { -2, -33, -27, 0, 0.08, 0 },
				},
			},
			{ 50, "Sine/InOut", G },
		},
	},

	InfT = {
		frames = 40,
		strike = 11,
		keys = {
			{ 0, "Sine/InOut", G },
			{
				7,
				"Quad/In",
				{
					["Torso"] = { 22, 0, 0, 0, 0, -0.45 },
					["Head"] = { -14, 0, 0, 0, 0, 0 },
					["Right Arm"] = { -10, 0, -30, 0.1, 0.1, 0.1 },
					["Left Arm"] = { -10, 0, 30, -0.1, 0.1, 0.1 },
					["Right Leg"] = { 0, 0, 24, 0, 0.42, 0 },
					["Left Leg"] = { 0, 0, -24, 0, 0.42, 0 },
				},
			},
			{
				11,
				"Cubic/Out",
				{
					["Torso"] = { -12, 0, 0, 0, 0, 0.1 },
					["Head"] = { 10, 0, 0, 0, 0, 0 },
					["Right Arm"] = { -145, 0, 0, 0, 0, 0 },
					["Left Arm"] = { -145, 0, 0, 0, 0, 0 },
					["Right Leg"] = { 0, 0, -16, 0, 0, 0 },
					["Left Leg"] = { 0, 0, 16, 0, 0, 0 },
				},
			},
			{
				20,
				"Sine/Out",
				{
					["Torso"] = { 14, 0, 0, 0, 0, 0 },
					["Head"] = { -6, 0, 0, 0, 0, 0 },
					["Right Arm"] = { -110, 0, 0, 0, 0, 0 },
					["Left Arm"] = { -110, 0, 0, 0, 0, 0 },
					["Right Leg"] = { 0, 0, 62, 0, 0.35, -0.35 },
					["Left Leg"] = { 0, 0, -62, 0, 0.35, -0.35 },
				},
			},
			{
				40,
				"Sine/InOut",
				{
					["Torso"] = { 10, 0, 0, 0, 0, 0 },
					["Head"] = { -4, 0, 0, 0, 0, 0 },
					["Right Arm"] = { -95, 0, 0, 0, 0, 0 },
					["Left Arm"] = { -95, 0, 0, 0, 0, 0 },
					["Right Leg"] = { 0, 0, 40, 0, 0.2, -0.2 },
					["Left Leg"] = { 0, 0, -40, 0, 0.2, -0.2 },
				},
			},
		},
	},
}
