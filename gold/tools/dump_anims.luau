-- Write every KeyframeSequence in an unpacked model or place as one JSON file.
-- lune run gold/tools/dump_anims.luau <unpacked.rbxm> <out.json>
-- Each pose is the joint's Transform: position, then the rotation matrix row by row.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local function enumName(value): string
	return tostring(value):match("[^%.]+$") or tostring(value)
end

local function round(n: number): number
	return math.floor(n * 100000 + 0.5) / 100000
end

local out = {}
local function visit(sequence)
	local keys = {}
	for _, key in sequence:GetChildren() do
		if key.ClassName == "Keyframe" then
			local poses = {}
			for _, pose in key:GetDescendants() do
				if pose.ClassName == "Pose" and pose.Weight > 0 then
					local cf = { pose.CFrame:GetComponents() }
					for i, n in cf do
						cf[i] = round(n)
					end
					poses[pose.Name] = {
						cf = cf,
						style = enumName(pose.EasingStyle),
						dir = enumName(pose.EasingDirection),
					}
				end
			end
			local markers = {}
			for _, item in key:GetDescendants() do
				if item.ClassName == "KeyframeMarker" then
					table.insert(markers, item.Name)
				end
			end
			table.insert(keys, {
				t = round(key.Time),
				name = key.Name,
				poses = poses,
				markers = if #markers > 0 then markers else nil,
			})
		end
	end
	table.sort(keys, function(a, b)
		return a.t < b.t
	end)
	table.insert(out, {
		id = sequence.Name,
		name = sequence:GetAttribute("AssetName") or sequence.Name,
		uploaded = sequence:GetAttribute("Uploaded"),
		priority = sequence:GetAttribute("Priority"),
		loop = sequence.Loop,
		keys = keys,
	})
end

for _, root in roblox.deserializeModel(fs.readFile(process.args[1])) do
	if root.ClassName == "KeyframeSequence" then
		visit(root)
	end
	for _, item in root:GetDescendants() do
		if item.ClassName == "KeyframeSequence" then
			visit(item)
		end
	end
end
fs.writeFile(process.args[2], serde.encode("json", out))
print(#out .. " animations written")
