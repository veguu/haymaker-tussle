--!nocheck
-- The kits' M1 effects (design/kits/m1_vfx_blueprint_v1.md section 9.1): library textures only, the right flipbook
-- grids, a dark and a hot layer in every swing and hit, lifetimes inside the effect, no vanishing flat layers, the
-- finisher a notch up, the charge a monotone spectrum, and a measured cut plane for every weapon M1 clip.
-- The client modules are loaded with a stand-in `game` and Lune's Roblox datatypes (no engine here).
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local function load(path: string, extra: { [string]: any }?): any
	local env = {
		Color3 = roblox.Color3,
		Vector3 = roblox.Vector3,
		Vector2 = roblox.Vector2,
		CFrame = roblox.CFrame,
		Instance = roblox.Instance,
		NumberSequence = roblox.NumberSequence,
		NumberSequenceKeypoint = roblox.NumberSequenceKeypoint,
		NumberRange = roblox.NumberRange,
		ColorSequence = roblox.ColorSequence,
		Enum = roblox.Enum,
		math = math,
		string = string,
		table = table,
		pairs = pairs,
		ipairs = ipairs,
		type = type,
		typeof = typeof,
		setmetatable = setmetatable,
		tostring = tostring,
		task = task,
	}
	for k, v in extra or {} do
		env[k] = v
	end
	return luau.load(fs.readFile(path), { debugName = path, environment = env })()
end

local Lib = load("src/shared/Config/VfxLibrary.luau")
local Arcs = load("src/shared/Config/M1Arcs.luau")
local Styles = require("../src/shared/Config/AnimClipsKitStyles")
local function service()
	return { Shared = { Config = { VfxLibrary = Lib, AnimClipsKitStyles = Styles } } }
end
local fakeGame = {
	GetService = function(_, _name)
		return service()
	end,
}
local function kit(name: string): any
	return load(`src/client/Fx/M1/M1{name}.luau`, {
		game = fakeGame,
		require = function(x)
			return x
		end,
	})
end
local KITS = {
	Boxer = kit("Boxer"),
	Samurai = kit("Samurai"),
	Greataxe = kit("Greataxe"),
	Archer = kit("Archer"),
}
local M1Fx = load("src/client/Fx/M1/M1Fx.luau", {
	game = fakeGame,
	require = function(x)
		return x
	end,
})

local byId = {}
for _, entry in Lib do
	byId[entry.id] = entry
end

local function eachLayer(fn)
	for kitName, k in KITS do
		for _, beat in { "windup", "swing", "hit" } do
			for _, layer in k[beat] do
				fn(kitName, beat, layer)
			end
		end
	end
end

local function isDark(layer): boolean
	return (layer.emit or 1) <= 0 and layer.bright <= 0.4
end
local function isHot(layer): boolean
	return layer.bright >= 5
end
local function peak(size): number
	if type(size) == "number" then
		return size
	end
	local m = 0
	for _, pair in size do
		m = math.max(m, pair[2])
	end
	return m
end

return {
	["every M1 texture is a library texture, used with its own grid"] = function()
		eachLayer(function(kitName, beat, layer)
			assert(
				layer.tex and byId[layer.tex.id],
				`{kitName} {beat} {layer.name}: not a library texture`
			)
			local entry = byId[layer.tex.id]
			assert(
				entry.cols >= 1 and entry.rows >= 1 and entry.frames <= entry.cols * entry.rows,
				entry.name
			)
		end)
		for _, style in
			{ KITS.Archer.flight.core, KITS.Archer.flight.body, KITS.Archer.flight.glint }
		do
			assert(byId[style.tex.id], "the arrow's streak is a library texture")
		end
	end,

	["the library holds only what it says: catalogue numbers unique, ids well formed"] = function()
		local numbers = {}
		for key, entry in Lib do
			assert(string.match(entry.id, "^rbxassetid://%d+$"), key)
			assert(not numbers[entry.n], `catalogue number {entry.n} twice`)
			numbers[entry.n] = true
			-- the two that showed blank on the picture wall are never used (blueprint 9.4)
			assert(entry.n ~= 305 and entry.n ~= 310, `#{entry.n} showed blank in Studio`)
		end
	end,

	["each kit's swing and hit has a dark layer and a hot layer, and enough of them"] = function()
		local minimum = {
			Boxer = { swing = 3, hit = 7 },
			Samurai = { swing = 10, hit = 10 },
			Greataxe = { swing = 9, hit = 11 },
			Archer = { swing = 5, hit = 9 },
		}
		for kitName, k in KITS do
			for _, beat in { "swing", "hit" } do
				local plain, dark, hot = 0, false, false
				for _, layer in k[beat] do
					if not layer.finisher then
						plain += 1
						dark = dark or isDark(layer)
						hot = hot or isHot(layer)
					end
				end
				-- the Boxer's swing is a glint and a crack of air: its dark is the hit's, by design (blueprint 5)
				if not (kitName == "Boxer" and beat == "swing") then
					assert(dark, `{kitName} {beat}: no dark layer`)
				end
				assert(hot, `{kitName} {beat}: no hot layer`)
				assert(plain >= minimum[kitName][beat], `{kitName} {beat}: {plain} plain layers`)
			end
		end
	end,

	["lifetimes end inside the effect; flashes are one or two frames"] = function()
		eachLayer(function(kitName, beat, layer)
			local life = layer.life[2] or layer.life[1]
			if beat ~= "windup" then
				assert(
					(layer.delay or 0) + life <= 0.5 + 1e-6,
					`{kitName} {layer.name} outlives the effect`
				)
			end
			if string.find(layer.name, "flash") then
				assert(life <= 0.06, `{kitName} {layer.name} is a flash of {life} s`)
			end
		end)
	end,

	["flat layers never stand still (Speed 0 makes them vanish) and every flipbook plays once"] = function()
		eachLayer(function(kitName, _beat, layer)
			if layer.orient == "flat" and layer.speed then
				assert(layer.speed[1] > 0, `{kitName} {layer.name}: speed 0`)
			end
			-- Lune's Roblox database predates FlipbookLayout.Custom (5x5, 4x5, 6x3 ... sheets): those are built and
			-- checked in Studio instead (blueprint 9.2).
			local c, r = layer.tex.cols, layer.tex.rows
			if c * r > 1 and not (c == r and (c == 2 or c == 4 or c == 8)) then
				return
			end
			local e = M1Fx.emitter(layer, KITS[kitName].palette, 1, 1)
			if layer.tex.cols * layer.tex.rows > 1 and not layer.static then
				assert(e.FlipbookMode == roblox.Enum.ParticleFlipbookMode.OneShot, layer.name)
			end
			if layer.orient == "flat" then
				assert(e.Speed.Min > 0, `{kitName} {layer.name}: built at speed 0`)
			end
		end)
	end,

	["nothing is pushed toward the camera past the study's limit"] = function()
		eachLayer(function(kitName, _beat, layer)
			assert((layer.z or 0) <= 2 + 1e-6, `{kitName} {layer.name}: ZOffset {layer.z}`)
		end)
	end,

	["colours come from the kit's palette"] = function()
		eachLayer(function(kitName, _beat, layer)
			assert(
				KITS[kitName].palette[layer.colour],
				`{kitName} {layer.name}: colour {layer.colour}`
			)
		end)
	end,

	["the finisher is a notch up and the charge a spectrum"] = function()
		local s0, c0, h0 = M1Fx.scaling(false, 0)
		local s1, c1 = M1Fx.scaling(true, 0)
		assert(s0 == 1 and c0 == 1 and h0 == 1, "a tap is exactly the plain hit")
		assert(s1 > s0 and c1 > c0, "the finisher is bigger and fuller")
		local last = 0
		for i = 0, 10 do
			local s = M1Fx.scaling(false, i / 10)
			assert(s >= last, "the charge only ever grows the effect")
			last = s
		end
		assert(M1Fx.scaling(false, 5) == M1Fx.scaling(false, 1), "a charge is held to 1")
		for kitName, k in KITS do
			for _, beat in { "swing", "hit" } do
				local extra = 0
				for _, layer in k[beat] do
					if layer.finisher then
						extra += 1
					end
				end
				assert(extra >= 2, `{kitName} {beat}: the finisher adds {extra} layers`)
			end
		end
	end,

	["every weapon M1 clip has a measured cut plane"] = function()
		for clip, info in M1Fx.Clips do
			if info.kit == "Samurai" or info.kit == "Greataxe" then
				local arc = Arcs[info.arc or clip]
				assert(arc, `{clip} has no arc in M1Arcs`)
				assert(math.abs(arc.normal.Magnitude - 1) < 1e-2, `{clip}: normal not unit`)
				assert(arc.radius >= 3 and arc.radius <= 7, `{clip}: radius {arc.radius}`)
				-- the blade travels the positive way round the normal (the crescents' spin depends on it)
				assert(
					arc.strike:Cross(arc.tangent):Dot(arc.normal) > 0,
					`{clip}: travel not signed`
				)
			end
		end
		-- the Run twins find their clip
		local info, base = M1Fx.clipInfo("SamCut2Run")
		assert(info and base == "SamCut2", "a Run twin is its clip")
		assert(M1Fx.clipInfo("SamSlash") == nil, "a special is not an M1")
	end,

	["sizes are sized to their unit: a crescent spans its cut, a hit stays near the torso"] = function()
		for kitName, k in KITS do
			for _, layer in k.swing do
				if k.unitSwing == "arc" and layer.at == "arc" then
					local drawn = peak(layer.size) * 2 -- a particle draws twice its Size
					assert(
						drawn >= 0.9 and drawn <= 1.7,
						`{kitName} {layer.name}: a crescent {drawn} radii wide`
					)
				end
			end
			for _, layer in k.hit do
				-- at most about 1.6 torso heights across before the finisher's 1.25 (blueprint: confined to the torso,
				-- a burst may go a little bigger)
				if not layer.finisher and layer.orient ~= "screen" then
					assert(
						peak(layer.size) * 2 <= (if kitName == "Boxer" then 2.2 else 3.4),
						`{kitName} hit {layer.name} is {peak(layer.size) * 2} torsos`
					)
				end
			end
		end
	end,
}
