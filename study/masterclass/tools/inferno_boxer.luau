-- The Inferno's basic string, v2 (the owner, 2026-12-05: "Yes, use Boxer's"). v1, a real string kept whole, was "kinda stiff"; three
-- livelier real strings were "doing too much with the rotation ... keep these m1s plain". So: the Boxer's three APPROVED punches (his
-- left jab, right jab and left hook, from their uploaded animations, untouched in the middle), started from and settled back into the
-- Inferno's own stance; then one plain round kick ("5m1_1m1", 2022-06-15): its shuffle back shortened, its whole 13-frame whip, and
-- no frozen hold after it (the leg goes straight home). The kick starts in the pose the hook is in when the next press comes.
-- Run in Studio (Edit) with Eclipse open; needs _G.J (calls CoreGui.EclipseAnimatorMCP). Projects "Inferno v2 hit 1" to "4".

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
	Head = { 0, 0, 0, 0.93274, -0.35805, 0.04257, 0.35413, 0.93188, 0.07874, -0.06787, -0.05836, 0.99599 },
	["Left Arm"] = { -0.82001, -0.58, -0.48, -0.83028, 0.45532, -0.32144, -0.52632, -0.83026, 0.18344, -0.18335, 0.32149, 0.92899 },
	["Left Leg"] = { 0.17, 0.11, -0.03999, 0.8011, 0.54198, 0.25392, -0.57706, 0.81203, 0.08733, -0.15886, -0.21649, 0.96327 },
	["Right Arm"] = { 0.53, -0.61, -0.47, -0.88275, -0.35863, 0.30353, 0.42642, -0.88278, 0.19713, 0.19727, 0.30345, 0.93221 },
	["Right Leg"] = { 0.08, 0.25999, -0.06, 0.98228, -0.04701, 0.18138, 0.00137, 0.9698, 0.2439, -0.18736, -0.23933, 0.95268 },
	Torso = { 0, 0, -0.10001, 0.91351, 0.40062, -0.07063, -0.4068, 0.89964, -0.15862, -2e-05, 0.17363, 0.98482 },
}
local JAB_L, JAB_R, HOOK_L, KICK = 124418989579511, 126572193274244, 106250553055691, 9914335191
local HOME = { style = "Bezier", direction = "InOut", bezier = { 0.33, 0.1, 0.45, 1 } }
local FROM = { style = "Bezier", direction = "InOut", bezier = { 0.4, 0, 0.6, 1 } }
local LINEAR = { style = "Linear", direction = "In" }

local cache = {}
local function poses(id: number)
	if cache[id] then
		return cache[id]
	end
	local out = {}
	local sequence = game:GetService("KeyframeSequenceProvider"):GetKeyframeSequenceAsync("rbxassetid://" .. id)
	for _, keyframe in sequence:GetKeyframes() do
		local frame = math.round(keyframe.Time * 60)
		for _, pose in keyframe:GetDescendants() do
			if pose:IsA("Pose") and C0[pose.Name] and pose.Weight > 0 then
				out[pose.Name] = out[pose.Name] or {}
				out[pose.Name][frame] = C0[pose.Name] * pose.CFrame
			end
		end
	end
	cache[id] = out
	return out
end

-- steps: { source id, from, to, onto, scale, parts ("arms" = all but the legs, "legs", nil = all) }
local PLANS = {
	{ steps = { { JAB_L, 3, 28, 3 } }, last = 44, stanceStart = true },
	{ steps = { { JAB_R, 0, 30, 0 } }, last = 46 },
	{ steps = { { HOOK_L, 0, 30, 0 } }, last = 46 },
	{ steps = { { HOOK_L, 19, 19, 0, 1, "arms" }, { KICK, 8, 8, 0, 1, "legs" }, { KICK, 22, 22, 4 }, { KICK, 23, 35, 5 } }, last = 50, kick = true },
}

local function build(hit: number, track)
	local plan = PLANS[hit]
	local keys, used = {}, {}
	local function put(part, frame, value, easing)
		local id = part .. ":" .. frame
		if used[id] then
			return
		end
		used[id] = true
		table.insert(keys, { track = track[part], frame = frame, space = "LocalPose", value = { kind = "CFrame", components = { value:GetComponents() } }, easing = easing or LINEAR })
	end
	for s, step in plan.steps do
		local data = poses(step[1])
		for f = step[2], step[3] do
			local onto = step[4] + math.round((f - step[2]) * (step[5] or 1))
			for part, frames in data do
				local leg = part:find("Leg") ~= nil
				local wanted = (step[6] == nil and (plan.kick or not leg)) or (step[6] == "arms" and not leg) or (step[6] == "legs" and leg)
				-- the kick's arms go from the hook's pose to the kick's over 8 frames, not 4 (they swung at up to 100 studs/s)
				local armsWait = plan.kick and part:find("Arm") ~= nil and onto > 0 and onto < 8
				if frames[f] and wanted and not armsWait then
					put(part, onto, frames[f], if s == #plan.steps and f == step[3] then HOME else nil)
				end
			end
		end
	end
	for part in track do
		local standing = C0[part] * N(table.unpack(STANCE[part]))
		put(part, plan.last, standing)
		if plan.stanceStart or (part:find("Leg") and not plan.kick) then
			put(part, 0, standing, FROM)
		end
	end
	for i = 1, #keys, 30 do
		local r = J("animation.set_keys", { keys = { table.unpack(keys, i, math.min(#keys, i + 29)) }, label = "Inferno v2 hit " .. hit })
		if not r.ok then
			return "failed: " .. tostring(r.error)
		end
	end
	return #keys .. " keys"
end

return { build = build, PLANS = PLANS }
