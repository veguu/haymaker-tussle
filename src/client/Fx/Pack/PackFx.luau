--!strict
-- PackFx - plays an artist's ORIGINAL effect, edited for one of our moves (recoloured, resized, a part swapped) instead of
-- rebuilt in code. The owner's rule, 2026-12-02: rebuilding effects from a study "does not yield satisfactory results".
-- Vault: 56 Field Notes/Adapting a Pro Effect.
--
-- The originals sit beside this module as .rbxm files made by gold/tools/build_pack.luau. Each effect in EFFECTS names its
-- file and its edits. The edited copy is made once and cloned for every play:
--   * a ParticleEmitter releases its EmitCount after its EmitDelay, as the artist's own player does;
--   * an attachment holding a `Points` curve throws copies of its Part (with their Trails) along that curve.
-- A texture that has never been drawn shows as a hard square, so each effect is drawn once, unseen, after it loads.

local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local PackFx = {}

type Swap = {
	name: string,
	texture: string,
	bright: number,
	emit: number,
	colour: Color3?, -- instead of the ramp's
	single: boolean?, -- the new texture is one picture, not a flipbook
}
-- A solid piece that opens from one size to another while it turns: what carries the shape of most strong effects. Made
-- from its mesh id when the game starts, because Rojo can't sync a MeshPart.
type Solid = {
	mesh: string,
	from: Vector3,
	to: Vector3,
	colour: { Color3 }, -- at its start and its end
	seconds: number,
	delay: number,
	y: number, -- studs above the effect's spot
	rise: number, -- studs it climbs
	turn: number, -- degrees it turns about its upright axis
	tilt: number,
	matte: boolean?, -- plain, not glowing: for the dark ones
}
type Effect = {
	file: string,
	scale: number, -- our size, as a share of the original's
	ramp: { { any } }?, -- { how bright the original colour is, our colour }
	swaps: { Swap }?, -- emitters whose name holds `name` get another texture
	drop: { string }?, -- emitters whose name holds one of these are left out (colours painted in, or the wrong theme)
	keep: { string }?, -- if given, ONLY emitters whose name holds one of these stay: one layer picked out of an original
	under: string?, -- if given, ONLY emitters held by something of this name stay (originals reuse layer names)
	count: number?, -- each layer releases this many times its own count
	tint: Color3?, -- every layer is this one colour, in place of a ramp
	opacity: number?, -- every layer is this many times as opaque (its 1 - Transparency, never past solid)
	speed: number?, -- every layer is thrown this many times as fast (below 1: it piles up near where it starts)
	glow: number?, -- no layer glows more than this: glowing smoke disappears on a bright floor
	lead: number?, -- seconds of the original's own wind-up to skip: our move has its own
	solids: { Solid }?,
	blend: boolean?, -- its flipbooks fade from frame to frame
	follow: number?, -- seconds the effect moves with its target
	solid: number?, -- slash layers glow no more than this, so they cover a bright floor instead of washing into it
}

local FIRE = {
	{ 0, Color3.fromRGB(40, 10, 8) },
	{ 0.15, Color3.fromRGB(70, 18, 10) },
	{ 0.3, Color3.fromRGB(190, 40, 20) },
	{ 0.45, Color3.fromRGB(255, 95, 28) },
	{ 0.62, Color3.fromRGB(255, 160, 50) },
	{ 0.8, Color3.fromRGB(255, 225, 140) },
	{ 1, Color3.fromRGB(255, 255, 255) },
}

-- The Tempest's wind: lime light, emerald body, near-black edges that still read on grass (the owner, 2026-12-02: "i want
-- the wind to be green"; colours from Pew's "Wind Moveset", YouTube -RYr9ZNJPGM).
local GALE = {
	{ 0, Color3.fromRGB(5, 30, 22) },
	{ 0.15, Color3.fromRGB(10, 60, 40) },
	{ 0.3, Color3.fromRGB(20, 125, 65) },
	{ 0.45, Color3.fromRGB(70, 205, 85) },
	{ 0.62, Color3.fromRGB(165, 250, 110) },
	{ 0.8, Color3.fromRGB(235, 255, 205) },
	{ 1, Color3.fromRGB(255, 255, 255) },
}

-- Kicked-up earth: brown enough to read on snow and on grass.
local DUST = {
	{ 0, Color3.fromRGB(40, 28, 20) },
	{ 0.3, Color3.fromRGB(92, 66, 46) },
	{ 0.6, Color3.fromRGB(150, 112, 78) },
	{ 1, Color3.fromRGB(214, 180, 138) },
}

local EFFECTS: { [string]: Effect } = {
	-- Mixed from 24 layers of the artists' originals (gold/tests/dragon_coil.json): a coil of fire winds up round whoever
	-- the Dragon's breath has caught, then bursts. The owner, 2026-12-02: "Yes, put it in".
	DragonCoil = {
		file = "DragonCoil",
		blend = true,
		scale = 1,
		follow = 0.31,
		solids = {
			{
				mesh = "5922911496",
				from = Vector3.new(12, 3, 12),
				to = Vector3.new(8, 5, 8),
				colour = { Color3.fromHex("ffd98a"), Color3.fromHex("ff6a1c") },
				seconds = 0.4,
				delay = 0,
				y = 0.8,
				rise = 2.5,
				turn = -260,
				tilt = -8,
			},
			{
				mesh = "5922911391",
				from = Vector3.new(10.5, 3, 10.5),
				to = Vector3.new(7, 5, 7),
				colour = { Color3.fromHex("ffffff"), Color3.fromHex("ff6a1c") },
				seconds = 0.4,
				delay = 0.053,
				y = 2.8,
				rise = 2.5,
				turn = -260,
				tilt = 8,
			},
			{
				mesh = "5922911173",
				from = Vector3.new(9, 3, 9),
				to = Vector3.new(6, 5, 6),
				colour = { Color3.fromHex("ffd98a"), Color3.fromHex("ff6a1c") },
				seconds = 0.4,
				delay = 0.105,
				y = 4.8,
				rise = 2.5,
				turn = -260,
				tilt = -8,
			},
			{
				mesh = "5922911496",
				from = Vector3.new(7.5, 3, 7.5),
				to = Vector3.new(5, 5, 5),
				colour = { Color3.fromHex("ffffff"), Color3.fromHex("ff6a1c") },
				seconds = 0.4,
				delay = 0.158,
				y = 6.8,
				rise = 2.5,
				turn = -260,
				tilt = 8,
			},
			{
				mesh = "5922911496",
				from = Vector3.new(6, 5, 6),
				to = Vector3.new(21, 2.5, 21),
				colour = { Color3.fromHex("fff0c0"), Color3.fromHex("ff6a1c") },
				seconds = 0.42,
				delay = 0.31,
				y = 2,
				rise = 0,
				turn = -170,
				tilt = 0,
			},
			{
				mesh = "5922911391",
				from = Vector3.new(5, 6, 5),
				to = Vector3.new(17, 5, 17),
				colour = { Color3.fromHex("ffffff"), Color3.fromHex("ffb030") },
				seconds = 0.36,
				delay = 0.31,
				y = 4,
				rise = 0,
				turn = 190,
				tilt = 20,
			},
			{
				mesh = "5922911173",
				from = Vector3.new(6, 6, 6),
				to = Vector3.new(24, 3.5, 24),
				colour = { Color3.fromHex("3a0d08"), Color3.fromHex("140404") },
				seconds = 0.5,
				delay = 0.33,
				y = 1.6,
				rise = 0,
				turn = -150,
				tilt = 0,
				matte = true,
			},
		},
	},
	-- "flame spell os": a fire pillar, for the Inferno's leap (Combust).
	FirePillar = { file = "FirePillar", scale = 0.8, lead = 1.1 },
	-- "WindAndSmokeOS": dust thrown out over the floor with wind in it, for the Bruiser's Quake.
	DustBlast = { file = "DustBlast", scale = 1, ramp = DUST, glow = 0 },
	-- ONE layer of the same original, its soft clumpy cloud ("Cloud1"), in pale grey stone dust: the smoke of the
	-- Bruiser's Quake and of its Charge setting off. In place of the cartoon cloud puffs, which the owner turned
	-- down 2026-12-06: "looks too circular when they should really be able to be combined. probably best to abandon
	-- the cartoon style for something more realistic looking". Picked by the owner from nine candidates filmed
	-- side by side (study/refs/vfx_specials/smoke_candidates/smoke_board.jpg, number 2), shown there at twice the
	-- layer's own count. The board's tan was turned down too ("kinda weird yellow"): neutral grey now.
	StoneSmoke = {
		file = "DustBlast",
		scale = 1,
		keep = { "cloud1" },
		count = 2,
		tint = Color3.fromRGB(205, 203, 199),
		glow = 0,
	},
	-- The push dash's floor dust (Fx/PushFloorFx; design/push-dash-restart/dash-floor-plan-draft.md, layers 1 and 4):
	-- the same original's own smoke, the five layers under its "Smoke" attachment, unlit. Cloud1 is left out: the
	-- landing's review said not to use it again (it rises into curls and reads tan under any tint), and the same
	-- names under "SmokeSide" are upright sheets 4 studs up. PushFloorFx sizes, aims and colours it per play.
	DashFloorDust = {
		file = "DustBlast",
		scale = 1,
		keep = {
			"style smoke",
			"stylized smoke",
			"2x2 smoke grey",
			"grey smoke 13",
			"realistic smoke",
		},
		under = "Smoke",
		glow = 0,
	},
	-- The wall push-off's ring (Fx/WallPushFx; design/push-dash-restart/wall-push-off-plan-draft.md), from Jinwoo's
	-- pillar kick, IQxr7-rXtUk 3:37.926-3:38.051: the same original's six layers on its "Main" attachment, all of
	-- them (Wind5, Wind44, Wind24, both "Transparenct Blast 5", Drawn Crescent). No tint, ramp or glow on purpose: the
	-- artist's neutral grey added as light is the reference ring's soft pale wind. WallPushFx lays it on the wall
	-- and sets its size, life and fade per play.
	WallRing = {
		file = "DustBlast",
		scale = 1,
		keep = { "wind", "blast 5", "drawn crescent" },
		under = "Main",
	},
	-- The hard landing (Fx/HardLandFx; design/push-dash-restart/hard-landing-plan.md), from the slam in mI8kcuIM4zA
	-- 2:10.5-2:15.5: three parts of the same original. The ring: the two "Transparenct Blast 5" under "Main" (HardLandFx
	-- keeps the brighter, the soft dappled ring 15824417274). The splash: "Transparenct Blast 1" under "Wind", a soft
	-- flat blast disc. The cloud: the realistic smokes under "Smoke" (no cartoon Style or Stylized smoke, no Cloud1);
	-- HardLandFx keeps one copy of each texture, places them on spokes round the ring and colours them per landing.
	LandRing = { file = "DustBlast", scale = 1, keep = { "blast 5" }, under = "Main" },
	LandSplash = {
		file = "DustBlast",
		scale = 1,
		keep = { "transparenct blast 1" },
		under = "Wind",
	},
	LandCloud = {
		file = "DustBlast",
		scale = 1,
		keep = { "2x2 smoke grey", "grey smoke 13", "realistic smoke" },
		under = "Smoke",
		glow = 0,
	},
	-- The wall stick's crater (Fx/WallStickFx; design/push-dash-restart/wall-stick-plan-draft.md, from ox-UqSuAV4w
	-- 3:51.767): the water wheel's "Dark Ground Crack" (assets/vfx_library/water_wheel_os.rbxm, holder "Ground"), the
	-- one dark, alpha-blended crack card in the atlas that lasts for seconds. Two copies: the hole (VFX Studio 4092
	-- "Abyss_Ground_01", a black disc with a ragged rim) and the lip (4368 "Crater", a jagged ring), both single images,
	-- no glow. WallStickFx lays them flat on the wall and sets their size, life, colour and fade per stick.
	WallHole = {
		file = "WallCrack",
		scale = 1,
		keep = { "dark ground crack" },
		swaps = {
			{
				name = "dark ground crack",
				texture = "rbxassetid://71146205854637",
				bright = 1,
				emit = 0,
				single = true,
			},
		},
	},
	WallLip = {
		file = "WallCrack",
		scale = 1,
		keep = { "dark ground crack" },
		swaps = {
			{
				name = "dark ground crack",
				texture = "rbxassetid://8172249266",
				bright = 1,
				emit = 0,
				single = true,
			},
		},
	},
	-- The wall stick's flakes: Clorinde's "Debris" (assets/vfx_library/clorinde_skill_remake.rbxm, "Rock 3"), dark lit
	-- pieces of rock thrown hard and stopped by drag. Two copies: slabs (VFX Studio 108 "4x4_Hand_Drawn_Shards (1)",
	-- crisp white angular shards, 4x4) and chips (4283 "debris6alt", a chain of small slivers, single image).
	WallSlab = {
		file = "WallDebris",
		scale = 1,
		keep = { "rock 3" },
		swaps = {
			{ name = "rock 3", texture = "rbxassetid://106607960731042", bright = 1, emit = 0 },
		},
	},
	WallChip = {
		file = "WallDebris",
		scale = 1,
		keep = { "rock 3" },
		swaps = {
			{
				name = "rock 3",
				texture = "rbxassetid://79288171292319",
				bright = 1,
				emit = 0,
				single = true,
			},
		},
	},
	-- ONE layer of "fancyslash" (its ground smoke, "Pure White Fog"): the low cold mist beside Frost's slide (KitFx
	-- frostDash). The owner's pick from six fogs filmed along the real slide
	-- (study/refs/vfx_specials/frost/mist_board/mist_board.jpg, A), 2026-12-06: "A follows the body"; then "A third
	-- stronger" and "Beside the trail". As on that board it is grown so its largest puff is 4.5 studs (its own is 2) and
	-- lets out one puff per release; each puff is a third more opaque than the artist's. It is thrown a quarter as fast
	-- as the artist's, so the puffs stay by the trail's edge and drift out (grown, at full speed they flew up to 10 studs
	-- off). Cold white with a blue lean: on the green grass a plain near-white read as grey-beige dust.
	WhiteFog = {
		file = "WhiteFog",
		scale = 2.25,
		keep = { "white fog" },
		count = 0.1,
		speed = 0.25,
		tint = Color3.fromRGB(214, 232, 250),
		opacity = 4 / 3,
		glow = 0,
	},
	-- "clorinde skill remake": a violet shot's impact, for the Trickster's counter.
	VioletHit = { file = "VioletHit", scale = 1.3, drop = { "circle with a chunky" } },
	-- redcube's spinning fire slash as wind, about 9 studs to each side.
	GaleSlash = {
		file = "RedSlash",
		scale = 1,
		ramp = GALE,
		drop = { "impac" }, -- fire is painted into it
		solid = 0.3,
		swaps = {
			{
				name = "cube",
				texture = "rbxassetid://85858177391804",
				bright = 2,
				emit = 0,
				colour = Color3.fromRGB(40, 120, 60),
				single = true,
			},
		},
	},
	-- slash blue's explosion (the owner's pick of nine, and approved in fire on 2026-12-02). Fits a blast of radius 9.
	InfernoBlast = {
		file = "BlueExplosion",
		scale = 0.25,
		ramp = FIRE,
		swaps = {
			{ name = "butterfly", texture = "rbxassetid://16860461660", bright = 3, emit = 0.3 },
		},
	},
}

local TOUCH = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
local FAR = 260 -- studs from the camera: past this only the particles play, no flying pieces
local LIFE = 4 -- s: the longest layer is over by then

--- The colour `c` becomes on `ramp`, picked by how bright it is, so light layers stay light and dark ones dark.
function PackFx.recolour(c: Color3, ramp: { { any } }): Color3
	local light = 0.299 * c.R + 0.587 * c.G + 0.114 * c.B
	for i = 2, #ramp do
		local a, b = ramp[i - 1], ramp[i]
		if light <= b[1] then
			return a[2]:Lerp(b[2], math.clamp((light - a[1]) / (b[1] - a[1]), 0, 1))
		end
	end
	return ramp[#ramp][2]
end

--- A point on a cubic curve.
function PackFx.cubic(p0: any, p1: any, p2: any, p3: any, t: number): any
	local u = 1 - t
	return p0 * (u * u * u) + p1 * (3 * u * u * t) + p2 * (3 * u * t * t) + p3 * (t * t * t)
end

--- How far along its path a piece is at `t` (0 to 1), from the artist's curve "x0 y0 x1 y1 x2 y2 x3 y3".
function PackFx.ease(curve: { number }, t: number): number
	local low, high = 0, 1
	for _ = 1, 12 do
		local mid = (low + high) / 2
		if PackFx.cubic(curve[1], curve[3], curve[5], curve[7], mid) < t then
			low = mid
		else
			high = mid
		end
	end
	return PackFx.cubic(curve[2], curve[4], curve[6], curve[8], (low + high) / 2)
end

local function make(effect: Effect): Model?
	local source = script.Parent and script.Parent:FindFirstChild(effect.file)
	if not source then
		return nil
	end
	local model = Instance.new("Model")
	for _, piece in source:GetChildren() do
		local copy = piece:Clone()
		if copy:IsA("BasePart") then
			copy:PivotTo(CFrame.new()) -- takes the parts inside it along
		end
		copy.Parent = model
	end
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			item.CanQuery = false
			item.CanTouch = false
			item.CanCollide = false
			item.Anchored = true
		end
	end
	model.WorldPivot = CFrame.new()
	for _, item in model:GetDescendants() do
		if not item:IsA("ParticleEmitter") then
			continue
		end
		local name = item.Name:lower()
		for _, word in effect.drop or {} do
			if name:find(word, 1, true) then
				item:Destroy()
				break
			end
		end
	end
	if effect.keep then
		for _, item in model:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				local name, wanted = item.Name:lower(), false
				for _, word in effect.keep do
					wanted = wanted or name:find(word, 1, true) ~= nil
				end
				if not wanted then
					item:Destroy()
				end
			end
		end
	end
	if effect.under then
		for _, item in model:GetDescendants() do
			if
				item:IsA("ParticleEmitter")
				and (item.Parent == nil or item.Parent.Name ~= effect.under)
			then
				item:Destroy()
			end
		end
	end
	model:ScaleTo(effect.scale)
	for _, item in model:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.ZOffset *= effect.scale -- ScaleTo leaves it, and 35 studs toward the camera can pass behind it
			if effect.blend then
				(item :: any).FlipbookBlendFrames = true
			end
			if effect.lead then
				local delay = tonumber(item:GetAttribute("EmitDelay")) or 0
				item:SetAttribute("EmitDelay", math.max(delay - effect.lead, 0))
			end
			if effect.count then
				local own = tonumber(item:GetAttribute("EmitCount")) or 1
				item:SetAttribute("EmitCount", math.round(own * effect.count))
			end
			if effect.opacity then
				local keys = {}
				for _, key in item.Transparency.Keypoints do
					local shown = math.min((1 - key.Value) * effect.opacity, 1)
					table.insert(
						keys,
						NumberSequenceKeypoint.new(key.Time, 1 - shown, key.Envelope)
					)
				end
				item.Transparency = NumberSequence.new(keys)
			end
			if effect.tint then
				item.Color = ColorSequence.new(effect.tint)
			end
			if effect.speed then
				item.Speed =
					NumberRange.new(item.Speed.Min * effect.speed, item.Speed.Max * effect.speed)
			end
			if effect.glow then
				item.LightEmission = math.min(item.LightEmission, effect.glow)
			end
			local grid = item:GetAttribute("Grid")
			local columns, rows = string.match(tostring(grid), "^(%d+)x(%d+)$")
			if columns then
				item.FlipbookLayout = Enum.ParticleFlipbookLayout.Custom;
				(item :: any).FlipbookSizeX = tonumber(columns);
				(item :: any).FlipbookSizeY = tonumber(rows);
				(item :: any).FlipbookBlendFrames = true
			end
			for _, swap in effect.swaps or {} do
				if item.Name:lower():find(swap.name, 1, true) then
					item.Texture = swap.texture
					item.Brightness = swap.bright
					item.LightEmission = swap.emit
					if swap.single then
						item.FlipbookLayout = Enum.ParticleFlipbookLayout.None
					end
				end
			end
		end
		if
			effect.ramp and (item:IsA("ParticleEmitter") or item:IsA("Trail") or item:IsA("Beam"))
		then
			local keys = {}
			for _, key in item.Color.Keypoints do
				table.insert(
					keys,
					ColorSequenceKeypoint.new(key.Time, PackFx.recolour(key.Value, effect.ramp))
				)
			end
			item.Color = ColorSequence.new(keys)
		end
	end
	for _, swap in effect.swaps or {} do
		for _, item in if swap.colour then model:GetDescendants() else {} do
			if item:IsA("ParticleEmitter") and item.Name:lower():find(swap.name, 1, true) then
				item.Color = ColorSequence.new(swap.colour :: Color3)
			end
		end
	end
	if effect.solid then
		for _, item in model:GetDescendants() do
			if item:IsA("ParticleEmitter") and item.Name:lower():find("slash", 1, true) then
				item.LightEmission = math.min(item.LightEmission, effect.solid)
			end
		end
	end
	return model
end

local made: { [string]: Model } = {}

local function ready(name: string): Model?
	local model = made[name]
	if not model then
		local built = make(EFFECTS[name])
		if not built then
			return nil
		end
		made[name] = built
		model = built
	end
	return model
end

type Flier = {
	part: BasePart,
	start: CFrame,
	points: { Vector3 },
	curve: { number },
	seconds: number,
}

local function emit(item: ParticleEmitter)
	local delay = tonumber(item:GetAttribute("EmitDelay")) or 0
	local count = tonumber(item:GetAttribute("EmitCount")) or 1
	if delay > 0 then
		task.delay(delay, function()
			item:Emit(count)
		end)
	else
		item:Emit(count)
	end
end

-- The copies an attachment throws along its curve: from anywhere in the piece's ball, each turned its own way.
local function fliers(holder: Attachment, body: BasePart, into: Instance): { Flier }
	local template = holder:FindFirstChildWhichIsA("BasePart")
	local points = holder:FindFirstChild("Points")
	local first = points and points:FindFirstChild("1")
	local last = points and points:FindFirstChild("2")
	if not (template and points and first and last) then
		return {}
	end
	local out1 = first:FindFirstChild("T0") or first
	local in2 = last:FindFirstChild("T1") or last
	local path = {}
	for _, point in { first, out1, in2, last } do
		table.insert(
			path,
			(points :: Attachment).WorldCFrame:PointToObjectSpace(
				(point :: Attachment).WorldPosition
			)
		)
	end
	local curve = {}
	for number in
		string.gmatch(tostring(holder:GetAttribute("Ease") or "0 0 0.3 0.3 0.7 0.7 1 1"), "%S+")
	do
		table.insert(curve, tonumber(number) :: number)
	end
	local range = holder:GetAttribute("Duration")
	local seconds = if typeof(range) == "NumberRange" then range else NumberRange.new(1)
	local rng = Random.new()
	local count = tonumber(holder:GetAttribute("EmitCount")) or 1
	local list: { Flier } = {}
	for _ = 1, if TOUCH then math.ceil(count / 2) else count do
		local part = template:Clone()
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		local where = rng:NextUnitVector() * (body.Size.X / 2) * rng:NextNumber() ^ (1 / 3)
		local start = CFrame.new(body.Position + where)
			* CFrame.Angles(rng:NextNumber(0, 6.283), rng:NextNumber(0, 6.283), 0)
		part.CFrame = start
		part.Parent = into
		for _, item in part:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				emit(item)
			end
		end
		table.insert(list, {
			part = part,
			start = start,
			points = path,
			curve = curve,
			seconds = rng:NextNumber(seconds.Min, seconds.Max),
		})
	end
	return list
end

local function fly(list: { Flier })
	local started = os.clock()
	local connection: RBXScriptConnection
	connection = RunService.PreRender:Connect(function()
		local age = os.clock() - started
		local parts, frames = {}, {}
		for _, f in list do
			if f.part.Parent and age <= f.seconds then
				local at = PackFx.ease(f.curve, age / f.seconds)
				local p = PackFx.cubic(f.points[1], f.points[2], f.points[3], f.points[4], at)
				table.insert(parts, f.part)
				table.insert(frames, f.start * CFrame.new(p - f.points[1]))
			end
		end
		if #parts == 0 then
			connection:Disconnect()
			return
		end
		Workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end)
end

local AssetService = game:GetService("AssetService")
local meshes: { [string]: MeshPart } = {}

local function loadSolids(effect: Effect)
	for _, solid in effect.solids or {} do
		if not meshes[solid.mesh] then
			local ok, part = pcall(function()
				return AssetService:CreateMeshPartAsync(
					Content.fromUri("rbxassetid://" .. solid.mesh)
				)
			end)
			if ok then
				part.Anchored = true
				part.CanCollide = false
				part.CanQuery = false
				part.CanTouch = false
				part.CastShadow = false
				meshes[solid.mesh] = part
			end
		end
	end
end

local function open(solids: { Solid }, size: number, copy: Model, follow: number)
	local started = os.clock()
	local parts: { { part: MeshPart, solid: Solid, at: Vector3? } } = {}
	local last = 0
	for _, solid in solids do
		local template = meshes[solid.mesh]
		if template then
			local part = template:Clone()
			part.Material = if solid.matte then Enum.Material.SmoothPlastic else Enum.Material.Neon
			part.Transparency = 1
			part.Parent = copy
			table.insert(parts, { part = part, solid = solid })
			last = math.max(last, solid.delay + solid.seconds)
		end
	end
	local connection: RBXScriptConnection
	connection = RunService.PreRender:Connect(function()
		local age = os.clock() - started
		if age > last or not copy.Parent then
			connection:Disconnect()
			for _, p in parts do
				p.part:Destroy()
			end
			return
		end
		for _, p in parts do
			local solid = p.solid
			local t = (age - solid.delay) / solid.seconds
			if t < 0 or t > 1 then
				p.part.Transparency = 1
				continue
			end
			-- the ones that start with the coil stay with the target; the burst's stay where it happened
			if not p.at or solid.delay < follow then
				p.at = copy:GetPivot().Position
			end
			local out = 1 - (1 - t) ^ 5
			local turned = 1 - (1 - t) ^ 3
			p.part.Size = solid.from:Lerp(solid.to, out) * size
			p.part.Color = solid.colour[1]:Lerp(solid.colour[2], out)
			p.part.Transparency = t * t
			p.part.CFrame = CFrame.new(p.at :: Vector3 + Vector3.new(0, solid.y * size, 0))
				* CFrame.Angles(math.rad(solid.tilt), 0, 0)
				* CFrame.new(0, solid.rise * turned * size, 0)
				* CFrame.Angles(0, math.rad(solid.turn * turned), 0)
		end
	end)
end

--- Plays the effect `name` at `at`, facing `way`, `size` times as big as its usual size. An effect with a `follow` time
--- moves with `on` for that long. False if its model isn't in the place.
function PackFx.play(
	name: string,
	at: Vector3,
	size: number?,
	way: Vector3?,
	on: BasePart?
): boolean
	local model = ready(name)
	if not model then
		return false
	end
	local copy = model:Clone()
	copy.Name = "HT_PackFx"
	if size and math.abs(size - 1) > 0.02 then
		copy:ScaleTo(model:GetScale() * size)
	end
	copy:PivotTo(if way then CFrame.lookAt(at, at + way) else CFrame.new(at))
	copy.Parent = Workspace
	Debris:AddItem(copy, LIFE)
	local camera = Workspace.CurrentCamera
	local near = camera ~= nil and (camera.CFrame.Position - at).Magnitude < FAR
	local flying: { Flier } = {}
	for _, piece in copy:GetChildren() do
		if not piece:IsA("BasePart") then
			continue
		end
		for _, child in piece:GetChildren() do
			if child:IsA("Attachment") and child:FindFirstChild("Points") then
				if near then
					table.move(fliers(child, piece, copy), 1, 100, #flying + 1, flying)
				end
				child:Destroy()
			end
		end
		for _, item in piece:GetDescendants() do
			if item:IsA("ParticleEmitter") then
				emit(item)
			end
		end
	end
	if #flying > 0 then
		fly(flying)
	end
	local effect = EFFECTS[name]
	local follow = effect.follow or 0
	if on and follow > 0 then
		local started, from = os.clock(), at - on.Position
		local connection: RBXScriptConnection
		connection = RunService.PreRender:Connect(function()
			if os.clock() - started > follow or not on.Parent or not copy.Parent then
				connection:Disconnect()
				return
			end
			copy:PivotTo(copy:GetPivot().Rotation + on.Position + from)
		end)
	end
	if effect.solids and near then
		open(effect.solids, copy:GetScale(), copy, follow)
	end
	return true
end

--- A copy of the first layer of an effect, with all its edits, for a caller that releases it itself (a stream that
--- follows a body, one puff at a time). Nil if the effect's file is missing.
function PackFx.layer(name: string): ParticleEmitter?
	local model = ready(name)
	local item = model and model:FindFirstChildWhichIsA("ParticleEmitter", true)
	return if item then item:Clone() else nil
end

--- An unparented copy of a whole effect, with all its edits, for a caller that builds its own rigs from its layers
--- (Fx/PushFloorFx, Fx/WallPushFx). Nil if the effect's file is missing.
function PackFx.copy(name: string): Model?
	local model = ready(name)
	return if model then model:Clone() else nil
end

-- Loads an effect's textures and draws each once where nobody can see it.
local function warm(name: string)
	local model = ready(name)
	if not model then
		return
	end
	loadSolids(EFFECTS[name])
	ContentProvider:PreloadAsync({ model })
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local copy = model:Clone()
	local ahead = camera.CFrame.Position + camera.CFrame.LookVector * 40
	copy:PivotTo(CFrame.new(ahead))
	copy.Parent = Workspace
	for _, item in copy:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.Transparency = NumberSequence.new(0.985)
			item.Brightness = 0.05
			item.LightEmission = 1
			item.ZOffset = 0
			item.Size = NumberSequence.new(12)
			item.Speed = NumberRange.new(0)
			item.Lifetime = NumberRange.new(1)
			item:Emit(1)
		end
	end
	Debris:AddItem(copy, 1.5)
end

task.spawn(function()
	for name in EFFECTS do
		warm(name)
	end
end)

return PackFx
