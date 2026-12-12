-- The Inferno's basic string in Eclipse Animator: ONE animator's five-hit string ("1m1_1m1" to "5m1_1m1", 2022-06-15), its hits 2 to 5
-- kept whole (the owner picked it from two real strings, 2026-12-04: "Use 1"). Their game threw each punch straight out of the last:
-- a clip holds the punch before it for 8 frames, then whips in 7. Ours: a press every 19 frames, the fist landing on frame 10 (the
-- kick on 17), so each hit starts in the animator's own hold, lands, holds as the next of his clips does, then goes back to the stance.
-- Hit 1 has nothing before it: its right hand stays at the chin while the jab lands (held straight out behind, it read as a plank), and
-- draws back for the cross only in the hold. Eclipse saved one project without its keys ("Inferno hit 1 (empty, broken save)"): check a
-- save's size in ServerStorage before trusting it.
-- Run in Studio (Edit) with Eclipse open; _G.J calls CoreGui.EclipseAnimatorMCP. Writes the projects "Inferno hit 1" to "Inferno hit 4".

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
local CLIPS = { 9914327212, 9914329824, 9914333153, 9914335191 } -- the animator's hits 2 to 5
local HOME = { style = "Bezier", direction = "InOut", bezier = { 0.33, 0.1, 0.4, 1 } }
local LINEAR = { style = "Linear", direction = "In" }

local sources = {}
local function source(id: number)
	if not sources[id] then
		sources[id] = game:GetObjects("rbxassetid://" .. id)[1]
	end
	return sources[id]
end
-- every weighted pose of a clip, by part and by frame (these clips are keyed on every frame)
local function poses(id: number)
	local out = {}
	for _, keyframe in source(id):GetKeyframes() do
		local frame = math.round(keyframe.Time * 60)
		for _, pose in keyframe:GetDescendants() do
			if pose:IsA("Pose") and C0[pose.Name] and pose.Weight > 0 then
				out[pose.Name] = out[pose.Name] or {}
				out[pose.Name][frame] = C0[pose.Name] * pose.CFrame
			end
		end
	end
	return out
end

-- hit: 1 to 4. plan: { { clip index, from frame, to frame, onto frame } ... } in order (frames between are mapped evenly)
local function build(hit: number, plan, last: number, legsOwn: boolean, track)
	local keys, used = {}, {}
	local function put(part, frame, value, easing)
		local id = part .. ":" .. frame
		if used[id] then
			return
		end
		used[id] = true
		table.insert(keys, { track = track[part], frame = frame, space = "LocalPose", value = { kind = "CFrame", components = { value:GetComponents() } }, easing = easing or LINEAR })
	end
	local lastOnto = 0
	for _, step in plan do
		local data = poses(CLIPS[step[1]])
		for f = step[2], step[3] do
			local onto = step[4] + math.round((f - step[2]) * (step[5] or 1))
			lastOnto = math.max(lastOnto, onto)
			for part, frames in data do
				local skip = (part:find("Leg") and not legsOwn) or (hit == 1 and part == "Right Arm" and onto < 18)
				if frames[f] and not skip then
					put(part, onto, frames[f], if onto == lastOnto and step == plan[#plan] and f == step[3] then HOME else nil)
				end
			end
		end
	end
	if hit == 1 then -- the guard hand stays at his chin while the jab lands, and draws back for the cross only in the hold
		local guard = C0["Right Arm"] * N(table.unpack(STANCE["Right Arm"]))
		put("Right Arm", 0, guard)
		put("Right Arm", 10, guard, { style = "Bezier", direction = "InOut", bezier = { 0.4, 0, 0.5, 1 } })
	end
	for part in track do
		local standing = C0[part] * N(table.unpack(STANCE[part]))
		put(part, last, standing)
		if (part:find("Leg") and not legsOwn) or hit == 1 then
			put(part, 0, standing, { style = "Bezier", direction = "InOut", bezier = { 0.4, 0, 0.6, 1 } })
		end
	end
	for i = 1, #keys, 30 do
		local r = J("animation.set_keys", { keys = { table.unpack(keys, i, math.min(#keys, i + 29)) }, label = "Inferno hit " .. hit })
		if not r.ok then
			return "failed: " .. tostring(r.error)
		end
	end
	return #keys .. " keys"
end

-- each hit: the animator's whip ending on the hit frame, then the hold of his next clip, then home
return {
	build = build,
	PLANS = {
		-- from the stance, joining his jab as the chest comes round (his frames 10 to 15), held as his cross begins
		{ plan = { { 1, 10, 15, 5 }, { 2, 0, 8, 10 } }, last = 42 },
		{ plan = { { 2, 5, 15, 0 }, { 3, 0, 8, 10 } }, last = 42 },
		{ plan = { { 3, 5, 15, 0 }, { 4, 0, 8, 10 } }, last = 42 },
		-- the kick: his shuffle back (frames 8 to 22) in 4 frames, then the whole 13-frame whip; he holds it out, then home
		{ plan = { { 4, 8, 22, 0, 4 / 14 }, { 4, 23, 35, 5 }, { 4, 35, 35, 25 } }, last = 58, legs = true },
	},
	CLIPS = CLIPS,
}
