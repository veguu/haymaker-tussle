--!strict
-- How far apart the two fighters must stand for each blow of the Inferno's ultimate (Core/UltimateFlashover) to land:
-- both bodies posed from their baked clips (tests/support/Rig), the striking limb's end against the target's torso.
--   lune run lune/flashover_gap
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame: any, Vector3: any = roblox.CFrame, roblox.Vector3
local Rig = require("../tests/support/Rig")
local env = setmetatable({ CFrame = CFrame }, { __index = getfenv() })
local Bake = luau.load(fs.readFile("src/shared/KitClipBake.luau"), { environment = env })() :: any
local styles = require("../src/shared/Config/AnimClipsKitStyles") :: any
local mine, theirs = Bake.bake(styles.InfUlt), Bake.bake(styles.InfUltHit)

-- the attacker at z = 0 facing -Z; the target ahead of it, turned to face it
for _, blow in
	{
		{ "punch", 31, "Right Arm" },
		{ "a frame in", 33, "Right Arm" },
		{ "held", 48, "Right Arm" },
		{ "before the boom", 63, "Right Arm" },
	}
do
	local name, frame, limb = blow[1], blow[2] :: number, blow[3] :: string
	local t = frame / 60
	local parts = Rig.parts(CFrame.new(), Rig.sample(mine, t))
	local tip = (parts[limb] * CFrame.new(0, -1, 0)).Position
	local line = {}
	for gap = 2, 4.6, 0.2 do
		local root = CFrame.fromMatrix(
			Vector3.new(0, 0, -gap),
			Vector3.new(-1, 0, 0),
			Vector3.new(0, 1, 0),
			Vector3.new(0, 0, -1)
		)
		local pose = Rig.parts(root, Rig.sample(theirs, t))
		local l = pose.Torso:PointToObjectSpace(tip)
		table.insert(line, string.format("%.1f:%.1f,%.1f,%.1f", gap, l.X, l.Y, l.Z))
	end
	print(`{name} tip x {string.format("%.2f y %.2f z %.2f", tip.X, tip.Y, tip.Z)}`)
	print("   ", table.concat(line, "  "))
end
