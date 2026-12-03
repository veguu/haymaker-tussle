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
type Effect = {
	file: string,
	scale: number, -- our size, as a share of the original's
	ramp: { { any } }?, -- { how bright the original colour is, our colour }
	life: ColorSequence?, -- for a pure white original: every bright layer takes this colour over its life instead
	swaps: { Swap }?, -- emitters whose name holds `name` get another texture
	drop: { string }?, -- emitters whose name holds one of these are left out (colours painted in, or the wrong theme)
	flash: number?, -- the giant flash layers (15 studs and up) are this share of their size, so a fight stays visible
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

-- White-hot, then orange, then burnt out to dark red.
local CLAW = ColorSequence.new({
	ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 244, 225)),
	ColorSequenceKeypoint.new(0.25, Color3.fromRGB(255, 140, 60)),
	ColorSequenceKeypoint.new(0.6, Color3.fromRGB(215, 60, 25)),
	ColorSequenceKeypoint.new(1, Color3.fromRGB(95, 22, 12)),
})

local EFFECTS: { [string]: Effect } = {
	-- fancyslash's white sweep, for the Beast's last claw.
	ClawSweep = {
		file = "WhiteSweep",
		scale = 0.75,
		life = CLAW,
		flash = 0.42,
		drop = { "cursed", "smoke", "fog", "rainbow", "cartoon aoe" },
	},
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
		local name, peak = item.Name:lower(), 0
		for _, key in item.Size.Keypoints do
			peak = math.max(peak, key.Value)
		end
		for _, word in effect.drop or {} do
			if name:find(word, 1, true) then
				item:Destroy()
				break
			end
		end
		if effect.flash and peak >= 15 then
			local keys = {}
			for _, key in item.Size.Keypoints do
				table.insert(
					keys,
					NumberSequenceKeypoint.new(
						key.Time,
						key.Value * effect.flash,
						key.Envelope * effect.flash
					)
				)
			end
			item.Size = NumberSequence.new(keys)
		end
	end
	model:ScaleTo(effect.scale)
	for _, item in model:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.ZOffset *= effect.scale -- ScaleTo leaves it, and 35 studs toward the camera can pass behind it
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
	if effect.life then
		for _, item in model:GetDescendants() do
			local glows = item:IsA("ParticleEmitter")
				and item.LightEmission >= 0
				and item.Color.Keypoints[1].Value.R > 0.3 -- leave the black layers that cut the flash's shape
			if glows then
				item.Color = effect.life
				item.Brightness = math.min(item.Brightness, 6)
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

--- Plays the effect `name` at `at`, facing `way`, `size` times as big as its usual size. False if its model isn't in the place.
function PackFx.play(name: string, at: Vector3, size: number?, way: Vector3?): boolean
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
	return true
end

-- Loads an effect's textures and draws each once where nobody can see it.
local function warm(name: string)
	local model = ready(name)
	if not model then
		return
	end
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
