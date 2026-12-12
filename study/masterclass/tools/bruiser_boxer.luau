-- The Bruiser's basic string (the owner, 2026-12-05: "Yes, option B"). Plain regular hits, but the Bruiser's own order: a lead hook, a
-- rear straight, a lead hook, then the stepping straight. All four are the Boxer's APPROVED clips, from their uploaded animations,
-- untouched in the middle: his left hook, his right jab (the rear straight) and his finishing right straight. Each hit settles back into
-- the Bruiser's own stance; hit 1 starts from it. Hit 2 follows a hook here, not the Boxer's jab, so it starts in the pose the hook is in
-- when the next press comes (frame 23: a Bruiser presses every 23 frames) and goes into the Boxer's straight over 6 frames.
-- Timing needs no change: a Bruiser's startup is 0.13 s for hits 1 to 3 (the fist lands on frame 10) and 0.234 s for hit 4 (frame 14).
-- Run in Studio (Edit) with Eclipse open; needs _G.J (calls CoreGui.EclipseAnimatorMCP). Projects "Bruiser hit 1" to "4".

local J = _G.J
local N = CFrame.new
local SPIN, RIGHT, LEFT = { -1, 0, 0, 0, 0, 1, 0, 1, 0 }, { 0, 0, 1, 0, 1, 0, -1, 0, 0 }, { 0, 0, -1, 0, 1, 0, 1, 0, 0 }
local function at(x, y, z, r)
	return N(x, y, z, table.unpack(r))
end
local C0 = {
	Torso = at(0, 0, 0, SPIN),
	Head = at(0, 1, 0, SPIN),
	["Right Arm"] = at(1, 0.5, 0, RIGHT),
	["Left Arm"] = at(-1, 0.5, 0, LEFT),
	["Right Leg"] = at(1, -1, 0, RIGHT),
	["Left Leg"] = at(-1, -1, 0, LEFT),
}
local STANCE = {
	Head = { 0, 0, 0, 0.98302, -0.18219, 0.02182, 0.1813, 0.98273, 0.03716, -0.02821, -0.03258, 0.99907 },
	["Left Arm"] = { -0.83, -0.5, -0.2, -0.68967, 0.68967, -0.2207, -0.71851, -0.68967, 0.09009, -0.09007, 0.2207, 0.97118 },
	["Left Leg"] = { 0.2, 0.32001, -0.11, 0.86191, 0.46408, 0.20433, -0.506, 0.81345, 0.28685, -0.03308, -0.35063, 0.93593 },
	["Right Arm"] = { 0.67999, -0.53, -0.19, -0.73418, -0.64955, 0.19766, 0.67323, -0.73418, 0.088, 0.08797, 0.19768, 0.97632 },
	["Right Leg"] = { 0.03999, 0.44, -0.14999, 0.99718, -0.00157, 0.07498, -0.02876, 0.91536, 0.40161, -0.06926, -0.40263, 0.91273 },
	Torso = { 0, 0, -0.24001, 0.97813, 0.20595, -0.02896, -0.20798, 0.96861, -0.13618, 2e-05, 0.13922, 0.99026 },
}
local JAB_R, HOOK_L, STRAIGHT_R = 126572193274244, 106250553055691, 96365922229306
local HOME = { style = "Bezier", direction = "InOut", bezier = { 0.33, 0.1, 0.45, 1 } }
local FROM = { style = "Bezier", direction = "InOut", bezier = { 0.4, 0, 0.6, 1 } }
local LINEAR = { style = "Linear", direction = "In" }

-- steps: { source id, from, to, onto, parts ("upper" = all but the legs) }; legs are Core/Legs' in the game (stance keys only)
local PLANS = {
	{ steps = { { HOOK_L, 3, 30, 3 } }, last = 46, stanceStart = true },
	{ steps = { { HOOK_L, 23, 23, 0 }, { JAB_R, 6, 30, 6 } }, last = 46 },
	{ steps = { { HOOK_L, 0, 30, 0 } }, last = 46 },
	{ steps = { { STRAIGHT_R, 0, 40, 0 } }, last = 58 },
}

return { PLANS = PLANS, STANCE = STANCE, C0 = C0, HOME = HOME, FROM = FROM, LINEAR = LINEAR, J = J }
