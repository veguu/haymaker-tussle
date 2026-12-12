-- motion.luau: how each emitter of an effect MOVES, as numbers, read from its settings.
-- A still cannot show whether an effect bursts; these numbers can. For every ParticleEmitter under the containers
-- whose full name contains one of the filters, prints how far a particle has travelled after 1, 2, 3 and 6 frames
-- (60 a second) and at the end of its life, what share of its final reach it has by frame 2, and how big it is at
-- those same moments as a share of its largest size.
--   lune run gold/tools/motion.luau <file.rbxl|.rbxm> [filter ...]
-- Roblox drag: speed halves every 1/Drag seconds, so distance(t) = v0 / (Drag * ln 2) * (1 - 2^(-Drag * t)).
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local FRAME = 1 / 60

local function reach(speed: number, drag: number, t: number): number
	if drag <= 0 then
		return speed * t
	end
	return speed / (drag * math.log(2)) * (1 - 2 ^ (-drag * t))
end

local function sizeAt(keys: { any }, u: number): number
	local prev = keys[1]
	for _, key in keys do
		if key.Time >= u then
			local span = key.Time - prev.Time
			if span <= 0 then
				return key.Value
			end
			return prev.Value + (key.Value - prev.Value) * (u - prev.Time) / span
		end
		prev = key
	end
	return prev.Value
end

local function fullName(inst: any): string
	local parts = {}
	local cur = inst
	while cur and cur.ClassName ~= "DataModel" do
		table.insert(parts, 1, cur.Name)
		cur = cur.Parent
	end
	return table.concat(parts, "/")
end

local path = process.args[1]
local filters = {}
for i = 2, #process.args do
	table.insert(filters, string.lower(process.args[i]))
end
local bytes = fs.readFile(path)
local roots = if string.sub(path, -5) == ".rbxl"
	then roblox.deserializePlace(bytes):GetChildren()
	else roblox.deserializeModel(bytes)

local function matches(name: string): boolean
	local lower = string.lower(name)
	for _, f in filters do
		if string.find(lower, f, 1, true) then
			return true
		end
	end
	return #filters == 0
end

print("FILE " .. path)
print(
	string.format(
		"%-22s %9s %9s %5s | reach studs @1f @2f @3f @6f end | by 2f | size %% of max @0 @1f @2f @3f @6f | peak at",
		"emitter",
		"life",
		"speed",
		"drag"
	)
)
local function show(e: any)
	local life = (e.Lifetime.Min + e.Lifetime.Max) / 2
	local speed = e.Speed.Max
	local drag = e.Drag
	local keys = e.Size.Keypoints
	local biggest, peakAt = 0, 0
	for _, key in keys do
		if key.Value > biggest then
			biggest, peakAt = key.Value, key.Time
		end
	end
	local function pct(frames: number): string
		local u = math.min(frames * FRAME / life, 1)
		if biggest <= 0 then
			return "  -"
		end
		return string.format("%3d", sizeAt(keys, u) / biggest * 100 + 0.5)
	end
	local function at(frames: number): string
		return string.format("%4.1f", reach(speed, drag, math.min(frames * FRAME, life)))
	end
	local final = reach(speed, drag, life)
	local share = if final > 0.05
		then string.format(
			"%3d%%",
			reach(speed, drag, math.min(2 * FRAME, life)) / final * 100 + 0.5
		)
		else "   -"
	print(
		string.format(
			"%-22s %4.2f-%4.2f %4.0f-%-4.0f %5.1f |             %s %s %s %s %4.1f | %s  |               %s %s %s %s %s | %3.0f%% of life (%.3f s), max %.1f studs",
			string.sub(e.Name, 1, 22),
			e.Lifetime.Min,
			e.Lifetime.Max,
			e.Speed.Min,
			e.Speed.Max,
			drag,
			at(1),
			at(2),
			at(3),
			at(6),
			final,
			share,
			pct(0),
			pct(1),
			pct(2),
			pct(3),
			pct(6),
			peakAt * 100,
			peakAt * life,
			biggest
		)
	)
end
local function walk(inst: any)
	for _, child in inst:GetChildren() do
		if child.ClassName == "ParticleEmitter" and matches(fullName(child)) then
			show(child)
		end
		walk(child)
	end
end
for _, root in roots do
	walk(root)
end
