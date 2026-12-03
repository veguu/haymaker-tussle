-- Bake a mixed effect (a recipe the owner has approved in the effect lab) into a file Rojo can read.
-- lune run gold/tools/build_mix.luau gold/tests/<name>.json <out.rbxm> <seconds the first part follows its target>
-- Layers that start before that time are locked to the part, so they travel with it. Solid pieces ("meshes") aren't
-- written: Rojo can't sync MeshParts, so they are listed in PackFx's EFFECTS.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Instance = roblox.Instance

local recipe = serde.decode("json", fs.readFile(process.args[1]))
local follow = tonumber(process.args[3]) or 0
local lab = roblox.deserializePlace(fs.readFile("gold/tests/effect_lab.rbxl"))
local sources = {}
for _, item in lab:GetService("ReplicatedStorage").Show:GetDescendants() do
	if item.ClassName == "ParticleEmitter" then
		local id = tostring(item.Texture):match("%d+$")
		if id and not sources[id] then
			sources[id] = item
		end
	end
end

local COPIED = {
	"Texture",
	"Size",
	"Transparency",
	"Drag",
	"FlipbookLayout",
	"FlipbookMode",
	"FlipbookFramerate",
	"FlipbookStartRandom",
	"Shape",
	"ShapeStyle",
	"ShapeInOut",
	"ShapePartial",
	"VelocityInheritance",
	"WindAffectsDrag",
}

local function keys(list, scale: number)
	local points = {}
	for _, key in list do
		table.insert(points, roblox.NumberSequenceKeypoint.new(key[1], key[2] * scale))
	end
	return roblox.NumberSequence.new(points)
end

local function colours(list)
	if #list == 1 then
		return roblox.ColorSequence.new(roblox.Color3.fromHex(list[1]))
	end
	local points = {}
	for i, hex in list do
		local at = (i - 1) / (#list - 1)
		table.insert(points, roblox.ColorSequenceKeypoint.new(at, roblox.Color3.fromHex(hex)))
	end
	return roblox.ColorSequence.new(points)
end

local pack = Instance.new("Folder")
pack.Name = "Pack"
local body = Instance.new("Part")
body.Name = "Mix"
body.Size = roblox.Vector3.new(1, 1, 1)
body.Transparency = 1
body.Anchored = true
body.Parent = pack

for _, layer in recipe.layers do
	local source = assert(sources[string.format("%d", layer.t)], "no source for " .. layer.t)
	-- A new emitter, not a clone: the lab's copies carry newer settings with broken sequences, and one of those in a file
	-- disconnects Rojo ("NumberSequence must end at time=1.0").
	local item = Instance.new("ParticleEmitter")
	item.Name = source.Name
	for _, property in COPIED do
		local ok, value = pcall(function()
			return source[property]
		end)
		if ok and value ~= nil then
			item[property] = value
		end
	end
	item:SetAttribute("Grid", source:GetAttribute("Grid"))
	local peak = 0.01
	for _, key in item.Size.Keypoints do
		peak = math.max(peak, key.Value)
	end
	local size = {}
	for _, key in item.Size.Keypoints do
		table.insert(size, { key.Time, key.Value })
	end
	item.Size = keys(size, layer.s / peak)
	item.Color = colours(layer.c)
	item.LightEmission = layer.glow
	item.LightInfluence = 0
	item.Brightness = layer.b
	item.Lifetime = roblox.NumberRange.new(layer.life[1], layer.life[2] or layer.life[1])
	local still = if layer.o == "VelocityPerpendicular" then 0.01 else 0
	local speed = layer.speed or { still, still }
	item.Speed = roblox.NumberRange.new(speed[1], speed[2])
	item.Drag = layer.drag or item.Drag
	local spread = layer.spread or { 0, 0 }
	item.SpreadAngle = roblox.Vector2.new(spread[1], spread[2])
	local pull = layer.acc or { 0, 0, 0 }
	item.Acceleration = roblox.Vector3.new(pull[1], pull[2], pull[3])
	local turn, spin = layer.rot or { 0, 0 }, layer.spin or { 0, 0 }
	item.Rotation = roblox.NumberRange.new(turn[1], turn[2])
	item.RotSpeed = roblox.NumberRange.new(spin[1], spin[2])
	item.Orientation = roblox.Enum.ParticleOrientation[layer.o]
	item.EmissionDirection = roblox.Enum.NormalId.Top
	item.Squash = keys(layer.sq, 1)
	if layer.a then
		item.Transparency = keys(layer.a, 1)
	end
	item.ZOffset = layer.z or 0
	item.TimeScale = 1
	item.Enabled = false
	item.LockedToPart = (layer.d or 0) < follow
	item:SetAttribute("EmitCount", layer.n or 1)
	item:SetAttribute("EmitDelay", layer.d or 0)
	local holder = Instance.new("Attachment")
	holder.Name = item.Name
	holder.CFrame = roblox.CFrame.new(0, layer.y or 3, 0)
		* roblox.CFrame.Angles(0, 0, -math.rad(layer.dir or 0))
	item.Parent = holder
	holder.Parent = body
end
fs.writeFile(process.args[2], roblox.serializeModel({ pack }))
print(#recipe.layers .. " layers written to " .. process.args[2])
