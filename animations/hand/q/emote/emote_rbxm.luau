--!strict
-- Writes the five emotes (design/emotes.md) as looping KeyframeSequences into animations/export/<Clip>.rbxm, for
-- animations/upload_clips.py. Their bakes come from animations/hand/q/emote/emote_bake.py
-- (animations/hand/out/<Clip>.json: every frame at 60 a second, each part's Motor6D transform as x y z and the
-- rotation rows). Built as lune/export_hand_rbxm.luau builds a clip (HumanoidRootPart > Torso > limbs, linear poses),
-- but straight from the bake: emotes are not game clips in Config, so the game's exporter does not see them.
--
--   lune run animations/hand/q/emote/emote_rbxm.luau
--
-- Loop is on and the priority is Action: an emote plays over the idle and the walk, and the emote code stops it on
-- moving, punching or a hit.

local fs = require("@lune/fs")
local net = require("@lune/net")
local roblox = require("@lune/roblox")
local Instance, CFrame, Enum = roblox.Instance, roblox.CFrame, roblox.Enum

local CLIPS = { "EmoteWave", "EmoteFlex", "EmoteBeckon", "EmoteVictory", "EmoteFloss" }
local LIMBS = { "Head", "Right Arm", "Left Arm", "Right Leg", "Left Leg" }
local OUT = "animations/export"

for _, name in CLIPS do
	local bake = net.jsonDecode(fs.readFile(`animations/hand/out/{name}.json`))
	local clip = bake[1]
	local sequence = Instance.new("KeyframeSequence")
	sequence.Name = name
	sequence.Loop = true
	sequence.Priority = Enum.AnimationPriority.Action
	for _, key in clip.keys do
		local keyframe = Instance.new("Keyframe")
		keyframe.Time = key.t
		local function poseFor(part: string)
			local pose = Instance.new("Pose")
			pose.Name = part
			pose.EasingStyle = Enum.PoseEasingStyle.Linear
			pose.Weight = 1
			local c = key.poses[part].cf
			pose.CFrame = CFrame.new(c[1], c[2], c[3], c[4], c[5], c[6], c[7], c[8], c[9], c[10], c[11], c[12])
			return pose
		end
		local root = Instance.new("Pose")
		root.Name = "HumanoidRootPart"
		root.Weight = 0
		local torso = poseFor("Torso")
		torso.Parent = root
		for _, limb in LIMBS do
			poseFor(limb).Parent = torso
		end
		root.Parent = keyframe
		keyframe.Parent = sequence
	end
	fs.writeFile(`{OUT}/{name}.rbxm`, roblox.serializeModel({ sequence }))
	print(`{name}: {#clip.keys} keyframes, {clip.keys[#clip.keys].t} s, looped`)
end
