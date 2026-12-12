-- The Trickster's basic string (the owner, 2026-12-05: "Trickster", then "1, end on a punch"). Plain regular hits: the Boxer's four
-- APPROVED punches, from their uploaded animations, untouched in the middle, thrown from the Trickster's own stance
-- (each hit settles back into it): hit 1 his left jab 124418989579511 (frames 3 to 28, stance at 44), hit 2 his right jab
-- 126572193274244 (0 to 30, stance at 46), hit 3 his left hook 106250553055691 (0 to 30, stance at 46), hit 4 his straight right
-- 96365922229306 (0 to 40, stance at 58). Projects "Trickster hit 1" to "3" and "Trickster hit 4 (straight)" in "M1s in Eclipse.rbxl".
--
-- A round kick was tried as hit 4 first (project "Trickster hit 4": the plain round kick 9914335191 with m1 3's landing) and
-- rejected: "the kick endlag looks super snappy". The borrowed landing kept the chest turning 12 frames after contact, then swung it
-- about 175 degrees home in 18 frames (45 a 3 frames; approved kicks: 19 to 30). The straight turns home at 21, like the Frost's (20).
-- Legs: only the stance at the start and the end (Core/Legs' steps do the rest). Run in Studio (Edit) with Eclipse open; needs _G.J.
local J = _G.J
local N = CFrame.new
local SPIN, RIGHT, LEFT = { -1, 0, 0, 0, 0, 1, 0, 1, 0 }, { 0, 0, 1, 0, 1, 0, -1, 0, 0 }, { 0, 0, -1, 0, 1, 0, 1, 0, 0 }
local function at(x, y, z, r) return N(x, y, z, table.unpack(r)) end
local C0 = { Torso = at(0, 0, 0, SPIN), Head = at(0, 1, 0, SPIN), ["Right Arm"] = at(1, 0.5, 0, RIGHT), ["Left Arm"] = at(-1, 0.5, 0, LEFT), ["Right Leg"] = at(1, -1, 0, RIGHT), ["Left Leg"] = at(-1, -1, 0, LEFT) }
local STANCE = {["Head"]={0,0,0,0.67484,-0.73311,0.08455,0.73784,0.66809,-0.09619,0.01404,0.1273,0.99176},["Left Arm"]={-0.49001,-0.42999,0.06,0.65273,0.70711,0.27194,-0.75041,0.65274,0.10393,-0.10402,-0.27191,0.95668},["Left Leg"]={0.24001,0.21001,-0.09,0.88779,0.06348,0.45586,-0.15193,0.97534,0.16006,-0.43445,-0.21136,0.87555},["Right Arm"]={0.5,-0.58,-0.41,-0.4339,-0.80585,0.40291,0.89574,-0.43391,0.09679,0.09683,0.40289,0.91011},["Right Leg"]={0.24001,0.22,-0.10001,0.88077,0.08791,0.4653,-0.1866,0.96754,0.17041,-0.43523,-0.23692,0.86859},["Torso"]={0,0,-0.08,0.58783,0.80849,0.02827,-0.80898,0.58748,0.02058,3e-05,-0.03497,0.99939}}
local JAB_L, JAB_R, HOOK_L, KICK, LAND = 124418989579511, 126572193274244, 106250553055691, 9914335191, 137650569403052
local HOME = { style = "Bezier", direction = "InOut", bezier = { 0.33, 0.1, 0.45, 1 } }
local FROM = { style = "Bezier", direction = "InOut", bezier = { 0.4, 0, 0.6, 1 } }
local SLOW = { style = "Bezier", direction = "InOut", bezier = { 0.4, 0, 0.5, 1 } }
local LIN = { style = "Linear", direction = "In" }
-- steps: { source, from, to, onto, parts ("upper" / "legs" / "kickleg" / nil), shiftX }; land frames map via exact source times
local PLANS = {
	{ steps = { { JAB_L, 3, 28, 3 } }, last = 44, stanceStart = true },
	{ steps = { { JAB_R, 0, 30, 0 } }, last = 46 },
	{ steps = { { HOOK_L, 0, 30, 0 } }, last = 46 },
	{ steps = { { 96365922229306, 0, 40, 0 } }, last = 58 }, -- the Boxer's approved straight right (owner 2026-12-05: "1, end on a punch")
}
local function poses(id)
	local out = {}
	for _, keyframe in game:GetService("KeyframeSequenceProvider"):GetKeyframeSequenceAsync("rbxassetid://" .. id):GetKeyframes() do
		local frame = math.floor(keyframe.Time * 600 + 0.5) / 10
		for _, pose in keyframe:GetDescendants() do
			if pose:IsA("Pose") and C0[pose.Name] and pose.Weight > 0 then out[pose.Name] = out[pose.Name] or {} out[pose.Name][frame] = C0[pose.Name] * pose.CFrame end
		end
	end
	return out
end
local function build(plan, track, hit)
	local keys, used = {}, {}
	local function put(part, frame, value, easing)
		local id = part .. ":" .. frame
		if used[id] then return end
		used[id] = true
		table.insert(keys, { track = track[part], frame = frame, space = "LocalPose", value = { kind = "CFrame", components = { value:GetComponents() } }, easing = easing or LIN })
	end
	local standingAtHit
	for s, step in plan.steps do
		local data = poses(step[1])
		for f = step[2], step[3] do
			local onto = step[4] + (f - step[2])
			for part, frames in data do
				local leg = part:find("Leg") ~= nil
				local wanted = (step[5] == nil and (plan.kick or not leg)) or (step[5] == "upper" and not leg) or (step[5] == "legs" and leg)
				local armsWait = plan.kick and part:find("Arm") ~= nil and onto > 0 and onto < 8
				if frames[f] and wanted and not armsWait then
					put(part, onto, frames[f], if not plan.land and s == #plan.steps and f == step[3] then HOME else nil)
					if plan.land and part == plan.land.standing and onto == 17 then standingAtHit = frames[f] end
				end
			end
		end
	end
	if plan.land then
		put(plan.land.standing, 22, standingAtHit, SLOW) -- the standing foot holds, then turns home slowly
		local data = poses(plan.land.source)
		for src, onto in plan.land.map do
			for part, frames in data do
				local v = frames[src]
				if v and part ~= plan.land.standing then
					if part == "Torso" then v = v + Vector3.new(plan.land.shift, 0, 0) end
					put(part, onto, v, if onto == 40 then HOME else nil)
				end
			end
		end
	end
	for part in track do
		local standing = C0[part] * N(table.unpack(STANCE[part]))
		put(part, plan.last, standing)
		if plan.stanceStart or (part:find("Leg") and not plan.kick) then put(part, 0, standing, FROM) end
	end
	for i = 1, #keys, 30 do local r = J("animation.set_keys", { keys = { table.unpack(keys, i, math.min(#keys, i + 29)) }, label = "Trickster hit " .. hit }) if not r.ok then return "failed: " .. tostring(r.error) end end
	return #keys .. " keys"
end
local function saveSure()
	for _ = 1, 20 do local p = J("animation.project", {}).result if not (p and p.name) or p.saved then return true end J("animation.save_local", {}) task.wait(0.5) end
	return false
end
_G.TRK = function(hit)
	if not saveSure() then return "could not save" end
	local name = "TricksterHit" .. hit
	local old = workspace:FindFirstChild(name) if old then old:Destroy() end
	local rig = game:GetService("Players"):CreateHumanoidModelFromDescription(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R6)
	rig.Name = name rig.Parent = workspace rig.HumanoidRootPart.Anchored = true rig:PivotTo(CFrame.new(1260, 53, 500 + 40 * hit))
	Instance.new("ObjectValue", rig).Name = "AnimSaves"
	J("animation.new_project", { name = "Trickster hit " .. hit .. (hit == 4 and " (straight)" or "") })
	local p for _ = 1, 12 do task.wait(0.5) J("animation.add_rig", { path = { name } }) p = J("animation.project", {}).result if p and p.rigs and p.rigs[1] and p.rigs[1].name == name then break end end
	if not (p and p.rigs and p.rigs[1] and p.rigs[1].name == name) then return "rig not in the project" end
	J("animation.timeline_settings", { fps = 60, endFrame = PLANS[hit].last, recording = false })
	local names = { RootJoint = "Torso", Neck = "Head", ["Right Shoulder"] = "Right Arm", ["Left Shoulder"] = "Left Arm", ["Right Hip"] = "Right Leg", ["Left Hip"] = "Left Leg" }
	local track = {} for _, q in J("animation.tracks").result.tracks do track[names[q.joint]] = q.track end
	local r = build(PLANS[hit], track, hit)
	J("export.bake_animation", { rig = name })
	local best for _, s in rig.AnimSaves:GetChildren() do best = s end
	local n = 0
	for _, k in best:GetKeyframes() do n += 1 for _, q in k:GetDescendants() do if q:IsA("Pose") and C0[q.Name] then local v = { q.CFrame:GetComponents() } for i, x in v do v[i] = string.format("%.5f", x) end print("PUNCHBAKE T" .. hit .. (hit == 4 and "s" or "") .. " " .. string.format("%.4f", k.Time) .. " " .. q.Name .. "=" .. table.concat(v, ",")) end end end
	best:Destroy() saveSure()
	return tostring(p.name) .. ": " .. r .. ", baked " .. n
end
_G.TRKall = nil -- (hit 4 below is the straight; the run line builds only it)
task.spawn(function() local ok, e = pcall(function() _G.TRKall = "4 " .. _G.TRK(4) end) if not ok then _G.TRKall = "error " .. tostring(e) end end)
return "started"
