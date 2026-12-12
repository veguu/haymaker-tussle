--!strict
-- Exports EVERY clip the game plays (the baked ones, the hand-keyed ones and the copies the game derives) as one
-- .rbxm KeyframeSequence each, into animations/export/, for animations/upload_clips.py (or an Open Cloud upload) to send.
--
--   lune run export_hand_rbxm [ClipName ...]      (no names: every hand clip, Run variants included)
--
-- The sequence is built exactly as Shared/AnimSequence.build does in the game (same poses, the same weapon pose
-- hung under the right arm, the "Hit" marker on the strike frame), with Lune's Roblox library instead of Studio:
-- parenting stands in for AddSubPose / AddPose / AddKeyframe / AddMarker. The Run variants (the clip without its
-- leg tracks, AnimController) are exported too, since the game asks for them by name.

local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Instance, CFrame, Enum = roblox.Instance, roblox.CFrame, roblox.Enum

local MODULES = {
	"AnimClipsHand",
	"AnimClipsHandMirror",
	"AnimClipsBoxer",
	"AnimClipsBoxerPunches",
}
local LIMBS = { "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg" }
local STRIKE_EVENT = "Hit"
local WEAPON_ARM = "Right Arm"
local OUT = "animations/export"

local function build(name: string, clip: any)
	local sequence = Instance.new("KeyframeSequence")
	sequence.Name = name
	sequence.Loop = clip.loop
	sequence.Priority = (Enum.AnimationPriority :: any)[clip.priority]
	for _, frame in clip.frames do
		local keyframe = Instance.new("Keyframe")
		keyframe.Time = frame.t
		if clip.strike and math.abs(frame.t - clip.strike) < 0.0001 then
			local marker = Instance.new("KeyframeMarker")
			marker.Name = STRIKE_EVENT
			marker.Parent = keyframe
		end
		local function poseFor(part: string)
			local pose = Instance.new("Pose")
			pose.Name = part
			pose.EasingStyle = Enum.PoseEasingStyle.Linear
			local values = frame.pose[part]
			if values then
				pose.Weight = 1
				pose.CFrame = CFrame.new(values[4], values[5], values[6])
					* CFrame.Angles(math.rad(values[1]), math.rad(values[2]), math.rad(values[3]))
			else
				pose.Weight = 0
			end
			return pose
		end
		local root = Instance.new("Pose")
		root.Name = "HumanoidRootPart"
		root.Weight = 0
		local torso = poseFor("Torso")
		torso.Parent = root
		local limbs = {}
		for _, limb in LIMBS do
			if frame.pose[limb] then
				limbs[limb] = poseFor(limb)
				limbs[limb].Parent = torso
			end
		end
		for part in frame.pose do
			if part ~= "Torso" and not table.find(LIMBS, part) then
				local arm = limbs[WEAPON_ARM]
				if not arm then
					arm = poseFor(WEAPON_ARM)
					limbs[WEAPON_ARM] = arm
					arm.Parent = torso
				end
				poseFor(part).Parent = arm
			end
		end
		root.Parent = keyframe
		keyframe.Parent = sequence
	end
	return sequence
end

local function legless(clip: any)
	local copy = table.clone(clip)
	copy.frames = {}
	for index, frame in clip.frames do
		local pose = table.clone(frame.pose)
		pose["Right Leg"], pose["Left Leg"] = nil, nil
		copy.frames[index] = { t = frame.t, pose = pose }
	end
	return copy
end

-- THE GAME'S OWN CLIP TABLE, built the way Client/Controllers/AnimController builds it, so every name it asks
-- AnimAssetIds for gets a file: the baked clips and their variants, the ultimate's, every hand-keyed clip, the legless
-- Run copies of its list, the kit stances (the kit's guard on Guard's own joints, plus the weapon) and StanceBody.
local AnimVariants = require("../src/shared/AnimVariants") :: any
local all = AnimVariants.all(require("../src/shared/Config/AnimClips") :: any)
for name, clip in require("../src/shared/Config/AnimClipsUltimate") :: any do
	all[name] = clip
end
for _, module in MODULES do
	local path = `src/shared/Config/{module}.luau`
	if fs.isFile(path) then
		for name, clip in require(`../{path}`) :: any do
			all[name] = clip
		end
	end
end
-- AnimController's list of clips that get a legless Run copy (keep in step with it).
local RUN_LIST = {
	"JabRight",
	"JabLeft",
	"StraightRight",
	"BoxHookLeft",
	"BoxUppercut",
	"BoxCharged",
	"BlockHold",
	"BlockRock",
	"GuardBreak",
}
for _, name in RUN_LIST do
	if all[name] then
		all[name .. "Run"] = legless(all[name])
	end
end
-- THE REMADE ELEMENTAL KITS' keyed clips (Config/AnimClipsKitStyles), baked by the game's own Shared/KitClipBake, and a
-- legless Run copy of each one that doesn't loop (AnimController; keep in step). KitClipBake uses Roblox's CFrame,
-- which Lune only has in its Roblox library, so it is loaded with that in its globals.
do
	local luau = require("@lune/luau")
	local env = setmetatable({ CFrame = CFrame }, { __index = getfenv() })
	local KitClipBake = luau.load(
		fs.readFile("src/shared/KitClipBake.luau"),
		{ debugName = "KitClipBake", environment = env }
	)() :: any
	local remade: any = {}
	for _, file in fs.readDir("src/shared/Config/KitMoves") do
		for name, clip in
			require(`../src/shared/Config/KitMoves/{string.gsub(file, "%.luau$", "")}`) :: any
		do
			remade[name] = clip
		end
	end
	local kitStyles = require("../src/shared/Config/AnimClipsKitStyles") :: any
	for name, keyed in kitStyles do
		local clip = remade[name] or KitClipBake.bake(keyed)
		all[name] = clip
		if not clip.loop and not clip.whole then
			all[name .. "Run"] = legless(clip)
		end
	end
	-- a remade clip with no keyed stub of its name (a move's ending pieces, and the `own` clips no kit has: HardLand,
	-- WallStuck, WallPushOffR/L), as it is (Shared/ClipBuild; keep in step)
	for name, clip in remade do
		if all[name] == nil then
			all[name] = clip
		end
	end
end

local wanted = process.args
fs.writeDir(OUT)
local count = 0
for name, clip in all do
	if #wanted == 0 or table.find(wanted, name) then
		fs.writeFile(`{OUT}/{name}.rbxm`, roblox.serializeModel({ build(name, clip) }))
		count += 1
	end
end
print(`{count} clips exported to {OUT}`)
