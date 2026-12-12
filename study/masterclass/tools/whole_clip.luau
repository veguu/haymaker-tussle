-- Puts ONE WHOLE REAL R6 CLIP onto a rig in Eclipse Animator: every limb and their timing together, as its animator made it.
-- Only the frames it plays on, its mirror side and the way back to the kit's stance are ours (the owner, 2026-12-04, after five
-- rounds of patching one arm: "maybe we should just start fresh"). Run in Studio's Edit mode, in the place Eclipse is open in.
--
-- The Tempest's string (projects "Tempest kick 2", "Tempest hit 2", "Tempest hit 3" and "Tempest hit 4" in "M1s in Eclipse.rbxl"),
-- one animator's string played back to back:
--   hit 1  137650569403052, mirrored     {14,8} {15.3,10} {16,11} {16.7,12} {20,15} {22.7,18} {26,21} {28,23} {32.7,27} {34,29} {40,35}, from and back to the stance (43)
--   hit 2  137650569403052               {6,0} {9.3,3} {14,8} {15.3,10} {16,11} {16.7,12} {20,15} {22.7,18} {26,21}, stance at 44
--   hit 3  84528075775070, mirrored      {6,0} {9.3,3} {10,4} {13.3,7} {14,8} {16,10} {18,12} {20.7,15} {24.7,19}, stance at 41 (no legs: Core/Legs')
--   hit 4  132528150221304, mirrored     {0,0} {3.3,4} {6,7} {7.3,9} {9.3,11} {10,12} {11.3,14} {12,15} {15.3,19} {18,22} {20.7,25} {22.7,28} {26,32}, stance at 58
-- The body is moved sideways by 0.25 (hits 1, 2 and 4), towards the spot it stands on. Bake with export.bake_animation.
--
-- J(command, args) calls CoreGui.EclipseAnimatorMCP and returns its decoded result. `track`: part name -> Eclipse track id.
-- `stance`: part name -> the Motor6D transform it stands in (gold/anim/stance_<kit>.json).

local N = CFrame.new
local SPIN, RIGHT, LEFT =
	{ -1, 0, 0, 0, 0, 1, 0, 1, 0 }, { 0, 0, 1, 0, 1, 0, -1, 0, 0 }, { 0, 0, -1, 0, 1, 0, 1, 0, 0 }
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
local C1 = {
	Torso = at(0, 0, 0, SPIN),
	Head = at(0, -0.5, 0, SPIN),
	["Right Arm"] = at(-0.5, 0.5, 0, RIGHT),
	["Left Arm"] = at(0.5, 0.5, 0, LEFT),
	["Right Leg"] = at(0.5, 1, 0, RIGHT),
	["Left Leg"] = at(-0.5, 1, 0, LEFT),
}
local SWAP = {
	["Right Arm"] = "Left Arm",
	["Left Arm"] = "Right Arm",
	["Right Leg"] = "Left Leg",
	["Left Leg"] = "Right Leg",
}

local function mirrored(cf)
	local x, y, z, a, b, c, d, e, f, g, h, i = cf:GetComponents()
	return N(-x, y, z, a, -b, -c, -d, e, f, -g, h, i)
end

--- `sequence`: the real clip. `map`: { { its frame, the new frame } ... }. `shift`: moves the body. `last`: back in the stance.
--- `from`: the easing of a start in the stance, or nil when the clip starts where the hit before it ends.
return function(J, track, stance, sequence, flip, map, shift, last, from)
	local old = {}
	for _, id in track do
		for _, key in J("animation.keys", { tracks = { id } }).result.keys do
			table.insert(old, { track = id, frame = key.frame })
		end
	end
	if #old > 0 then
		J("animation.delete_keys", { keys = old })
	end
	local keys, used = {}, {}
	local function put(part, frame, pose, easing)
		if used[part .. frame] then
			return
		end
		used[part .. frame] = true
		table.insert(keys, {
			track = track[part],
			frame = frame,
			space = "LocalPose",
			value = { kind = "CFrame", components = { pose:GetComponents() } },
			easing = easing or { style = "Linear", direction = "In" },
		})
	end
	local home = { style = "Bezier", direction = "InOut", bezier = { 0.33, 0.15, 0.45, 1 } }
	for part in track do
		local standing = C0[part] * N(table.unpack(stance[part]))
		put(part, last, standing)
		if from then
			put(part, 0, standing, { style = "Bezier", direction = "InOut", bezier = from })
		end
	end
	for _, keyframe in sequence:GetKeyframes() do
		local source = math.floor(keyframe.Time * 600 + 0.5) / 10
		local frame
		for _, pair in map do
			if math.abs(pair[1] - source) < 0.2 then
				frame = pair[2]
			end
		end
		for _, pose in if frame then keyframe:GetDescendants() else {} do
			-- a pose with no weight is only a step in the tree: Roblox ignores it, and keying it bent his chest the wrong way
			if pose:IsA("Pose") and C0[pose.Name] and pose.Weight > 0 then
				local part = flip and SWAP[pose.Name] or pose.Name
				local placed = C0[pose.Name] * pose.CFrame * C1[pose.Name]:Inverse()
				placed = if flip then mirrored(placed) else placed
				placed = if part == "Torso" then placed + shift else placed
				put(
					part,
					frame,
					placed * C1[part],
					if source >= map[#map][1] - 0.2 then home else nil
				)
			end
		end
	end
	for i = 1, #keys, 30 do
		J(
			"animation.set_keys",
			{ keys = { table.unpack(keys, i, math.min(#keys, i + 29)) }, label = "whole clip" }
		)
	end
end
