-- Take pieces of an original effect out of its model, as a file Rojo can read.
-- lune run gold/tools/build_pack.luau <unpacked.rbxm> <out.rbxm> "Model>Piece" ["!Name" ...]
-- A name after "!" leaves that part of the piece out.
-- The game plays the result with src/client/Fx/Pack/PackFx. Nothing about the look is changed here: sounds, camera shake
-- and editor leftovers are dropped, and what Rojo's older format can't hold is kept as attributes for PackFx to restore.
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")
local Instance = roblox.Instance

local KEEP =
	{ EmitCount = true, EmitDelay = true, Duration = true, MinInitRot = true, MaxInitRot = true }
-- Model and Beam: the artist's player tweens those, and PackFx doesn't
local DROP = {
	Sound = true,
	RayValue = true,
	LocalScript = true,
	Model = true,
	Beam = true,
}

local root = roblox.deserializeModel(fs.readFile(process.args[1]))
local function find(path: string)
	local node
	for name in path:gmatch("[^>]+") do
		local found
		for _, child in if node then node:GetChildren() else root do
			if child.Name == name then
				found = child
				break
			end
		end
		node = assert(found, "no piece " .. path)
	end
	return node
end

local function read(item, property: string)
	local ok, value = pcall(function()
		return item[property]
	end)
	return if ok then value else nil
end

local out = Instance.new("Folder")
out.Name = "Pack"
local emitters, fliers = 0, 0
local without, paths = {}, {}
for i = 3, #process.args do
	local arg = process.args[i]
	if arg:sub(1, 1) == "!" then
		without[arg:sub(2)] = true
	else
		table.insert(paths, arg)
	end
end
for _, path in paths do
	local piece = find(path):Clone()
	for _, item in piece:GetDescendants() do
		pcall(function()
			if without[item.Name] then
				item:Destroy()
			elseif item.ClassName == "Folder" then
				for _, child in item:GetChildren() do
					child.Parent = item.Parent -- the game's player doesn't look inside folders
				end
				item:Destroy()
			end
		end)
	end
	for _, item in piece:GetDescendants() do
		pcall(function() -- already gone if what held it was dropped
			if DROP[item.ClassName] then
				item:Destroy()
			end
		end)
	end
	for _, item in piece:GetDescendants() do
		local ease = item:GetAttribute("Easing_Curve")
		for name in item:GetAttributes() do
			if not KEEP[name] then
				item:SetAttribute(name, nil) -- the curves are raw bytes, which a sync can't carry as text
			end
		end
		if ease and #ease >= 32 then
			-- the piece's speed along its path: one cubic curve, as four x,y points
			local numbers = {}
			local raw = buffer.fromstring(ease)
			for k = 0, 7 do
				table.insert(numbers, string.format("%.4f", buffer.readf32(raw, k * 4)))
			end
			item:SetAttribute("Ease", table.concat(numbers, " "))
			fliers += 1
		end
		if item.ClassName == "ParticleEmitter" then
			emitters += 1
			-- The game's player releases EmitCount once. An aura's layer left switched on would also pour out at its
			-- Rate for as long as the copy lives (found 2026-12-06: sparks lingering four seconds after a dash).
			item.Enabled = false
			local layout = read(item, "FlipbookLayout")
			local grid = read(item, "FlipbookIncompatible")
			item:SetAttribute("Grid", if layout == nil and grid then grid else nil)
			if layout == nil then
				item.FlipbookLayout = roblox.Enum.ParticleFlipbookLayout.Grid4x4
			end
			item.FlipbookIncompatible = ""
		end
	end
	if piece.ClassName == "Attachment" then -- a group inside a bigger effect: give it a part of its own
		local body = Instance.new("Part")
		body.Name = piece.Name
		body.Size = roblox.Vector3.new(1, 1, 1)
		body.Transparency = 1
		body.Anchored = true
		piece.CFrame = roblox.CFrame.new() -- centred on it, not where it sat in the bigger effect
		piece.Parent = body
		piece = body
	end
	piece.Parent = out
end
fs.writeFile(process.args[2], roblox.serializeModel({ out }))
print(emitters .. " emitters, " .. fliers .. " flying pieces, written to " .. process.args[2])
