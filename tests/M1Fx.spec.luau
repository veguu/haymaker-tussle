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
		ColorSequenceKeypoint = roblox.ColorSequenceKeypoint, -- a layer whose colour changes over its life (`over`)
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
local Styles = require("../src/shared/Config/AnimClipsKitStyles")
local Limbs = { limbs = require("../src/shared/ClipBuild").limbs(Styles) }
local function service()
	return {
		Shared = {
			Config = { VfxLibrary = Lib, AnimClipsKitStyles = Styles },
			ClipData = {
				get = function()
					return Limbs
				end,
			},
		},
	}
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
}
local KitSets = load("src/client/Fx/Kits/KitM1Sets.luau", {
	game = fakeGame,
	require = function(x)
		return x
	end,
})
-- the hits remade for motion (2026-12-05); the other kits still wear the old shared template
local BURST_KITS = {
	Boxer = KITS.Boxer,
	Frost = KitSets.Frost,
	Inferno = KitSets.Inferno,
	Tempest = KitSets.Tempest,
	Trickster = KitSets.Trickster,
	Beast = KitSets.Beast,
	Dragon = KitSets.Dragon,
	Bruiser = KitSets.Bruiser,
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
			-- a simple hit and a near-empty swing (the owner, 2026-12-04; the newer battlegrounds M1s and Frigid Rush):
			-- a haze, a pop and a crown of dashes on the hit; two hairlines on the swing
			Boxer = { swing = 1, hit = 4 },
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
				-- nor has its simple hit one since 2026-12-04: the references' plain hits are a bright spark and nothing dark
				if kitName ~= "Boxer" then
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

	-- Lib.LibLight's line runs ACROSS a particle. A VelocityParallel layer of it with no turn slides sideways like a shard
	-- (the owner, 2026-12-04: "why are there sparks flying sideways?"; measured in Studio the same day).
	["a streak points the way it flies"] = function()
		eachLayer(function(kitName, _beat, layer)
			if layer.orient == "along" and layer.tex.id == Lib.LibLight.id then
				assert(
					layer.rot and layer.rot[1] == 90 and (layer.rot[2] or 90) == 90,
					`{kitName} {layer.name}: a streak needs rot = \{ 90 \} to lie along its flight`
				)
				for _, key in layer.squash or {} do
					assert(
						key[2] >= 0,
						`{kitName} {layer.name}: a negative squash widens it across its flight`
					)
				end
			end
		end)
	end,

	["a remade hit bursts: born big, thrown hard, never swelling"] = function()
		-- The owner, 2026-12-05, after playing hits that had the right layers: "they sorta just get bigger over time
		-- slowly ... its not about the size or the particles but rather how they move". Numbers from the downloads'
		-- settings and the reference videos (vault: "M1 Hit Effects - Study ...", section "Motion").
		local FRAME = 1 / 60
		for kitName in BURST_KITS do
			for _, layer in BURST_KITS[kitName].hit do
				assert((layer.delay or 0) == 0, `{kitName} {layer.name} arrives late`)
				assert(
					not layer.world,
					`{kitName} {layer.name} must ride the victim, not stay in the air`
				)
				local biggest, peakAt = 0, 0
				for _, key in layer.size do
					if key[2] > biggest * 1.03 then
						biggest, peakAt = key[2], key[1]
					end
				end
				assert(
					layer.size[1][2] >= biggest * 0.4,
					`{kitName} {layer.name}: born at under 40 % of its size, so it swells instead of bursting`
				)
				assert(
					peakAt <= 0.3,
					`{kitName} {layer.name}: still growing after 30 % of its life`
				)
				if layer.speed and layer.speed[#layer.speed] >= 8 then
					local drag = layer.drag or 0
					assert(
						drag > 0,
						`{kitName} {layer.name}: thrown with no drag, so it drifts instead of bursting`
					)
					local life = (layer.life[1] + layer.life[#layer.life]) / 2
					local share = (1 - 2 ^ (-drag * 2 * FRAME)) / (1 - 2 ^ (-drag * life))
					assert(
						share >= 0.4,
						`{kitName} {layer.name}: only {math.floor(share * 100)} % of its travel in two frames (the pro hits: 44 to 55 %)`
					)
				end
			end
		end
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

	["a Run twin finds its clip, and a special is not an M1"] = function()
		local info, base = M1Fx.clipInfo("FrsHit2Run")
		assert(info and base == "FrsHit2", "a Run twin is its clip")
		assert(M1Fx.clipInfo("FrsR") == nil, "a special is not an M1")
		assert(M1Fx.clipInfo("FrsUp") == nil, "nor is an uppercut")
		local dash = M1Fx.clipInfo("TmpDash")
		assert(
			dash and dash.kit == "Tempest" and dash.finisher,
			"a dash punch lands like a finisher"
		)
	end,

	["sizes are sized to their unit: a hit stays near the torso"] = function()
		for kitName, k in KITS do
			for _, layer in k.hit do
				-- cores are 3 to 4 studs and one soft glow opens to 6 (the pro files, 2026-12-05); nothing bigger than that
				-- on a plain hit
				if not layer.finisher and layer.orient ~= "screen" then
					assert(
						peak(layer.size) * 2 <= 6.2,
						`{kitName} hit {layer.name} is {peak(layer.size) * 2} torsos`
					)
				end
			end
		end
	end,
}
