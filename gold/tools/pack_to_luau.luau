-- Turn a pack file (src/client/Fx/Pack/<Name>.rbxm) into Luau that rebuilds it in the Studio place, for when Rojo is
-- not serving and the place is written by tools/write_scripts.py (which carries scripts only).
-- lune run gold/tools/pack_to_luau.luau <pack.rbxm> <Name> > out.luau     then run out.luau in Studio's Edit mode.
-- Covers what a pack holds: Parts, Attachments and ParticleEmitters with their attributes.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local PROPS = {
	Part = { "Size", "CFrame", "Transparency", "Anchored", "CanCollide" },
	Attachment = { "CFrame" },
	ParticleEmitter = {
		"Texture", "Color", "Size", "Transparency", "Squash", "Lifetime", "Speed", "Rotation", "RotSpeed",
		"SpreadAngle", "Acceleration", "Drag", "Rate", "Enabled", "LightEmission", "LightInfluence", "Brightness",
		"ZOffset", "Orientation", "EmissionDirection", "LockedToPart", "VelocityInheritance", "TimeScale",
		"Shape", "ShapeInOut", "ShapeStyle", "ShapePartial", "FlipbookLayout", "FlipbookMode",
		"FlipbookFramerate", "FlipbookStartRandom", "WindAffectsDrag",
	},
}

local function n(x: number): string
	return string.format("%.6g", x)
end

local function lit(v: any): string?
	local t = typeof(v)
	if t == "number" then
		return n(v)
	elseif t == "boolean" then
		return tostring(v)
	elseif t == "string" then
		return string.format("%q", v)
	elseif t == "Vector3" then
		return `Vector3.new({n(v.X)}, {n(v.Y)}, {n(v.Z)})`
	elseif t == "Vector2" then
		return `Vector2.new({n(v.X)}, {n(v.Y)})`
	elseif t == "NumberRange" then
		return `NumberRange.new({n(v.Min)}, {n(v.Max)})`
	elseif t == "Color3" then
		return `Color3.new({n(v.R)}, {n(v.G)}, {n(v.B)})`
	elseif t == "CFrame" then
		local parts = {}
		for _, c in { v:GetComponents() } do
			table.insert(parts, n(c))
		end
		return `CFrame.new({table.concat(parts, ", ")})`
	elseif t == "NumberSequence" then
		local keys = {}
		for _, k in v.Keypoints do
			table.insert(keys, `NumberSequenceKeypoint.new({n(k.Time)}, {n(k.Value)}, {n(k.Envelope)})`)
		end
		return `NumberSequence.new(\{{table.concat(keys, ", ")}\})`
	elseif t == "ColorSequence" then
		local keys = {}
		for _, k in v.Keypoints do
			table.insert(keys, `ColorSequenceKeypoint.new({n(k.Time)}, {lit(k.Value)})`)
		end
		return `ColorSequence.new(\{{table.concat(keys, ", ")}\})`
	elseif t == "EnumItem" then
		return `{tostring(v.EnumType)}.{v.Name}`
	end
	return nil
end

local out = {}
local count = 0
local function emit(item: any, parent: string)
	local props = PROPS[item.ClassName]
	if not props then
		return
	end
	count += 1
	local name = "i" .. count
	table.insert(out, `local {name} = Instance.new("{item.ClassName}")`)
	table.insert(out, `{name}.Name = {string.format("%q", item.Name)}`)
	for _, prop in props do
		local ok, value = pcall(function()
			return item[prop]
		end)
		local text = if ok and value ~= nil then lit(value) else nil
		if text then
			table.insert(out, `pcall(function() {name}.{prop} = {text} end)`)
		end
	end
	for key, value in item:GetAttributes() do
		local text = lit(value)
		if text then
			table.insert(out, `{name}:SetAttribute({string.format("%q", key)}, {text})`)
		end
	end
	for _, child in item:GetChildren() do
		emit(child, name)
	end
	table.insert(out, `{name}.Parent = {parent}`)
end

local roots = roblox.deserializeModel(fs.readFile(process.args[1]))
local packName = process.args[2]
table.insert(out, `local pack = game:GetService("StarterPlayer").StarterPlayerScripts.Client.Fx.Pack`)
table.insert(out, `local old = pack:FindFirstChild({string.format("%q", packName)})`)
table.insert(out, `if old then old:Destroy() end`)
table.insert(out, `local folder = Instance.new("Folder")`)
table.insert(out, `folder.Name = {string.format("%q", packName)}`)
for _, root in roots do
	for _, piece in if root.ClassName == "Folder" then root:GetChildren() else { root } do
		emit(piece, "folder")
	end
end
table.insert(out, `folder.Parent = pack`)
table.insert(out, `return folder:GetFullName() .. " with " .. #folder:GetDescendants() .. " instances"`)
print(table.concat(out, "\n"))
