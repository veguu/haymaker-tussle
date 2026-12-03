-- Print every setting of an effect as Markdown: one row per emitter, then its beams, trails and meshes.
-- lune run gold/tools/recipe.luau <unpacked.rbxm> <piece path> [<piece path> ...]
-- A piece path starts below the model's root, for example "VFX/explosion".
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local function num(n: number): string
	local text = string.format("%.2f", n)
	text = (text:gsub("0+$", ""))
	return (text:gsub("%.$", ""))
end

local function range(value): string
	if not value then
		return "-"
	end
	if value.Min == value.Max then
		return num(value.Min)
	end
	return num(value.Min) .. " to " .. num(value.Max)
end

local function sequence(value): string
	if not value then
		return "-"
	end
	local keys = {}
	local flat = true
	for _, key in value.Keypoints do
		if math.abs(key.Value - value.Keypoints[1].Value) > 0.005 then
			flat = false
		end
		table.insert(keys, num(key.Value) .. "@" .. num(key.Time))
	end
	if flat then
		return num(value.Keypoints[1].Value)
	end
	if #keys > 6 then -- keep the shape readable: first, last and four between
		local short = {}
		for i = 0, 5 do
			table.insert(short, keys[1 + math.floor(i * (#keys - 1) / 5 + 0.5)])
		end
		keys = short
	end
	return table.concat(keys, " ")
end

local function colours(value): string
	if not value then
		return "-"
	end
	local keys = {}
	for _, key in value.Keypoints do
		local c = key.Value
		local hex = string.format(
			"%02x%02x%02x",
			math.floor(c.R * 255 + 0.5),
			math.floor(c.G * 255 + 0.5),
			math.floor(c.B * 255 + 0.5)
		)
		if keys[#keys] ~= hex then
			table.insert(keys, hex)
		end
	end
	return table.concat(keys, " ")
end

local function read(item, property: string)
	local ok, value = pcall(function()
		return item[property]
	end)
	return if ok then value else nil
end

local function assetId(text): string
	return if text then (tostring(text):match("%d%d%d+") or tostring(text)) else "-"
end

local function enumName(value): string
	return if value then (tostring(value):match("[^%.]+$") or "-") else "-"
end

-- unpack.py leaves a custom grid's size ("5x5") in FlipbookIncompatible
local function layout(item): string
	local name = enumName(read(item, "FlipbookLayout"))
	if name == "-" or name == "Custom" then
		return tostring(read(item, "FlipbookIncompatible") or "custom grid")
	end
	return name
end

local roots = roblox.deserializeModel(fs.readFile(process.args[1]))

local function find(path: string)
	local node
	for name in path:gmatch("[^/]+") do
		local found
		local from = if node then node:GetChildren() else roots
		for _, child in from do
			if child.Name == name then
				found = child
				break
			end
		end
		if not found then
			error("no piece " .. path .. " (missing " .. name .. ")")
		end
		node = found
	end
	return node
end

for i = 2, #process.args do
	local path = process.args[i]
	local piece = find(path)
	print("\n## " .. path .. "\n")
	print(
		"| Emitter | Texture | Count | Delay | Life | Size | Transparency | Colour | Glow | Bright | Z | Speed | Drag | Spread | Faces | Flipbook |"
	)
	print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
	local others = {}
	for _, item in piece:GetDescendants() do
		if item.ClassName == "ParticleEmitter" then
			local spread = read(item, "SpreadAngle")
			local row = {
				item.Name:sub(1, 34),
				assetId(read(item, "Texture")),
				tostring(
					item:GetAttribute("EmitCount") or ("rate " .. num(read(item, "Rate") or 0))
				),
				num(tonumber(item:GetAttribute("EmitDelay")) or 0),
				range(read(item, "Lifetime")),
				sequence(read(item, "Size")),
				sequence(read(item, "Transparency")),
				colours(read(item, "Color")),
				num(read(item, "LightEmission") or 0),
				num(read(item, "Brightness") or 1),
				num(read(item, "ZOffset") or 0),
				range(read(item, "Speed")),
				num(read(item, "Drag") or 0),
				if spread then num(spread.X) .. "," .. num(spread.Y) else "-",
				enumName(read(item, "Orientation")),
				layout(item),
			}
			for k, cell in row do
				row[k] = (cell:gsub("|", "/"))
			end
			print("| " .. table.concat(row, " | ") .. " |")
		elseif item.ClassName == "Beam" or item.ClassName == "Trail" then
			table.insert(
				others,
				string.format(
					"- %s `%s`: texture %s, colour %s, transparency %s, brightness %s",
					item.ClassName,
					item.Name,
					assetId(read(item, "Texture")),
					colours(read(item, "Color")),
					sequence(read(item, "Transparency")),
					num(read(item, "Brightness") or 1)
				)
			)
		elseif item.ClassName == "SpecialMesh" or item.ClassName == "MeshPart" then
			table.insert(
				others,
				string.format(
					"- %s `%s`: mesh %s",
					item.ClassName,
					item.Name,
					assetId(read(item, "MeshId"))
				)
			)
		end
	end
	if #others > 0 then
		print("\nOther parts:\n")
		for _, line in others do
			print(line)
		end
	end
end
