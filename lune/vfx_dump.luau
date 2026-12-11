--!strict
-- Lists every ParticleEmitter in an effect file with the properties that shape its look, so an original can be
-- studied (and its structure copied) without opening Studio.
--   lune run vfx_dump <file.rbxm> [path filter]
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local file = process.args[1]
local filter = process.args[2]
local tree = roblox.deserializeModel(fs.readFile(file))

local function seq(s: any): string
	local ok, keys = pcall(function()
		return s.Keypoints
	end)
	if not ok or not keys then
		return tostring(s)
	end
	local out = {}
	for _, k in keys do
		local v = k.Value
		local text = if typeof(v) == "Color3"
			then string.format("%d,%d,%d", v.R * 255, v.G * 255, v.B * 255)
			else string.format("%.2f", v)
		table.insert(out, string.format("%.2f:%s", k.Time, text))
	end
	return table.concat(out, " ")
end

local function range(r: any): string
	local ok, text = pcall(function()
		return string.format("%.2f-%.2f", r.Min, r.Max)
	end)
	return if ok then text else tostring(r)
end

for _, root in tree do
	for _, d in root:GetDescendants() do
		if d.ClassName == "ParticleEmitter" then
			local path = d:GetFullName()
			if filter == nil or string.find(path, filter, 1, true) then
				local raw = d :: any
				local e = setmetatable({}, {
					__index = function(_, key)
						local ok, value = pcall(function()
							return raw[key]
						end)
						return if ok then value else "?"
					end,
				}) :: any
				function e:GetAttribute(name: string): any
					local ok, value = pcall(function()
						return raw:GetAttribute(name)
					end)
					return if ok then value else nil
				end
				print(path)
				print(
					string.format(
						"  tex %s grid %s fps %s mode %s | rate %s emit %s | life %s speed %s spread %s,%s drag %s accel %s",
						e.Texture,
						tostring(e.FlipbookLayout),
						range(e.FlipbookFramerate),
						tostring(e.FlipbookMode),
						tostring(e.Rate),
						tostring(e:GetAttribute("EmitCount")),
						range(e.Lifetime),
						range(e.Speed),
						tostring(e.SpreadAngle.X),
						tostring(e.SpreadAngle.Y),
						tostring(e.Drag),
						tostring(e.Acceleration)
					)
				)
				print(
					string.format(
						"  bright %s lightE %s lightI %s zoff %s orient %s rot %s rotspeed %s locked %s timescale %s delay %s",
						tostring(e.Brightness),
						tostring(e.LightEmission),
						tostring(e.LightInfluence),
						tostring(e.ZOffset),
						tostring(e.Orientation),
						range(e.Rotation),
						range(e.RotSpeed),
						tostring(e.LockedToPart),
						tostring(e.TimeScale),
						tostring(e:GetAttribute("EmitDelay"))
					)
				)
				print("  size " .. seq(e.Size))
				print("  transp " .. seq(e.Transparency))
				print("  colour " .. seq(e.Color) .. " | shape " .. tostring(e.Shape) .. " " .. tostring(e.ShapeStyle))
			end
		end
	end
end
