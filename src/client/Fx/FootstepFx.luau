--!strict
-- FootstepFx - what a planted foot kicks up, by the floor's material (design/footsteps/PLAN.md, 2026-12-01).
-- FootstepController finds the step; this shows it. Decoration on this client only.
--
-- Every texture is from our library (assets/vfx_library/textures, README for grids and ids). Footsteps are
-- the quietest effect in the game: small (a puff 1.5-2 studs across on a 5-stud fighter), gone in about half
-- a second, no glow (LightEmission 0) and half-lit by the map so they sit in each map's light.
--
-- One hidden part a surface carries that surface's emitters. A step moves the part to the foot and emits
-- once; particles live in world space, so the last puff stays where it was. The part's Top leans back
-- against the run, so clippings and clumps fly off the heel side.

local FxKit = require(script.Parent.FxKit)

local FootstepFx = {}

local TEX = {
	Petals = "rbxassetid://127982287339205", -- splash_petals_white, 5x5, 24 frames: leaf shards fanning, swirling
	Droplets = "rbxassetid://92504092571659", -- droplets_outline, 8x8, 64 variants: small chips and drops
	-- smoke_swirl_pale, 5x5, 21 frames: a soft pale puff that curls and frays. (ground_dust_wide was tried first:
	-- its opaque near-white fill drew a flat pale slab on the floor once tinted, 2026-12-01.)
	Dust = "rbxassetid://127346842015788",
	Puff = "rbxassetid://91310776341435", -- smoke_puff_ring_white, 6x3, 18 frames: a puff that bursts to a ring
}

export type Surface = "grass" | "snow" | "stone" | "sand" | "wood" | "plain"

-- Floor material -> surface. Anything not listed is "plain".
local SURFACE_OF: { [Enum.Material]: Surface } = {
	[Enum.Material.Grass] = "grass",
	[Enum.Material.LeafyGrass] = "grass",
	[Enum.Material.Ground] = "grass",
	[Enum.Material.Mud] = "grass",
	[Enum.Material.Snow] = "snow",
	[Enum.Material.Glacier] = "snow",
	[Enum.Material.Ice] = "snow",
	[Enum.Material.Slate] = "stone",
	[Enum.Material.Rock] = "stone",
	[Enum.Material.Basalt] = "stone",
	[Enum.Material.Cobblestone] = "stone",
	[Enum.Material.Pavement] = "stone",
	[Enum.Material.Granite] = "stone",
	[Enum.Material.Sandstone] = "stone",
	[Enum.Material.Asphalt] = "stone",
	[Enum.Material.CrackedLava] = "stone",
	[Enum.Material.Salt] = "sand",
	[Enum.Material.Sand] = "sand",
	[Enum.Material.Wood] = "wood",
	[Enum.Material.WoodPlanks] = "wood",
}

--- The surface a floor material counts as. A part can override it with a string attribute HT_StepSurface.
function FootstepFx.surfaceOf(material: Enum.Material, part: Instance?): Surface
	local override = part and part:GetAttribute("HT_StepSurface")
	if type(override) == "string" and FootstepFx.SOUND[override :: Surface] then
		return override :: Surface
	end
	return SURFACE_OF[material] or "plain"
end

-- The SoundBank role each surface plays.
FootstepFx.SOUND = {
	grass = "step_grass",
	snow = "step_snow",
	stone = "step_stone",
	sand = "step_sand",
	wood = "step_wood",
	plain = "step_plain",
} :: { [Surface]: string }

type LayerSpec = {
	texture: string,
	grid: { number }, -- columns, rows
	variants: boolean?, -- a sheet of separate shapes: each particle holds one random cell
	colour: Color3,
	size: NumberSequence,
	transparency: NumberSequence,
	life: NumberRange,
	speed: NumberRange,
	spread: number,
	gravity: number,
	drag: number?,
	amount: number,
	lift: number, -- studs above the floor point the layer starts
	rotation: boolean?, -- each particle at its own angle
}

local function seq(...: number): NumberSequence
	return FxKit.fade(...)
end

-- lighter and yellower than the Meadow floor, so the kick reads against it (a floor-coloured green vanished, tested 2026-12-01)
local GRASS_GREEN = Color3.fromRGB(176, 218, 104)
local CLIPPING_GREEN = Color3.fromRGB(58, 96, 38)

-- Each surface's layers, thrown together at the planted foot.
local SPECS: { [Surface]: { LayerSpec } } = {
	grass = {
		{
			texture = TEX.Petals,
			grid = { 5, 5 },
			colour = GRASS_GREEN,
			size = seq(0, 0.75, 1, 1.05),
			transparency = seq(0, 0.05, 0.7, 0.2, 1, 1),
			life = NumberRange.new(0.4),
			speed = NumberRange.new(0.6),
			spread = 20,
			gravity = 0,
			amount = 1,
			lift = 0.55,
			rotation = true,
		},
		{
			texture = TEX.Droplets,
			grid = { 8, 8 },
			variants = true,
			colour = CLIPPING_GREEN,
			size = seq(0, 0.2, 1, 0.14),
			transparency = seq(0, 0, 0.75, 0, 1, 1),
			life = NumberRange.new(0.35, 0.5),
			speed = NumberRange.new(6, 9),
			spread = 35,
			gravity = 42,
			amount = 3,
			lift = 0.2,
			rotation = true,
		},
		{
			texture = TEX.Dust,
			grid = { 5, 5 },
			colour = Color3.fromRGB(214, 206, 160),
			size = seq(0, 0.8, 1, 1.05),
			transparency = seq(0, 0.55, 1, 1),
			life = NumberRange.new(0.45),
			speed = NumberRange.new(0.4),
			spread = 10,
			gravity = 0,
			amount = 1,
			lift = 0.35,
		},
	},
	snow = {
		{
			texture = TEX.Puff,
			grid = { 6, 3 },
			colour = Color3.fromRGB(236, 243, 255),
			size = seq(0, 0.85, 1, 1.15),
			transparency = seq(0, 0, 1, 0),
			life = NumberRange.new(0.5),
			speed = NumberRange.new(1),
			spread = 15,
			gravity = 0,
			drag = 3,
			amount = 1,
			lift = 0.6,
			rotation = true,
		},
		{
			texture = TEX.Droplets,
			grid = { 8, 8 },
			variants = true,
			colour = Color3.fromRGB(245, 249, 255),
			size = seq(0, 0.22, 1, 0.12),
			transparency = seq(0, 0, 0.75, 0, 1, 1),
			life = NumberRange.new(0.35, 0.5),
			speed = NumberRange.new(7, 10),
			spread = 35,
			gravity = 45,
			amount = 4,
			lift = 0.2,
			rotation = true,
		},
	},
	stone = {
		{
			texture = TEX.Dust,
			grid = { 5, 5 },
			colour = Color3.fromRGB(158, 148, 136),
			size = seq(0, 0.9, 1, 1.2),
			transparency = seq(0, 0.1, 1, 0.6),
			life = NumberRange.new(0.5),
			speed = NumberRange.new(0.6),
			spread = 10,
			gravity = 0,
			amount = 1,
			lift = 0.4,
		},
		{
			texture = TEX.Droplets,
			grid = { 8, 8 },
			variants = true,
			colour = Color3.fromRGB(92, 89, 86),
			size = seq(0, 0.15, 1, 0.12),
			transparency = seq(0, 0, 0.8, 0, 1, 1),
			life = NumberRange.new(0.3, 0.42),
			speed = NumberRange.new(6, 8),
			spread = 35,
			gravity = 50,
			amount = 3,
			lift = 0.15,
			rotation = true,
		},
	},
	sand = {
		{
			texture = TEX.Dust,
			grid = { 5, 5 },
			colour = Color3.fromRGB(222, 196, 146),
			size = seq(0, 0.95, 1, 1.25),
			transparency = seq(0, 0.05, 1, 0.5),
			life = NumberRange.new(0.5),
			speed = NumberRange.new(0.6),
			spread = 10,
			gravity = 0,
			amount = 1,
			lift = 0.4,
		},
		{
			texture = TEX.Puff,
			grid = { 6, 3 },
			colour = Color3.fromRGB(230, 208, 160),
			size = seq(0, 0.5, 1, 0.7),
			transparency = seq(0, 0.1, 1, 0.1),
			life = NumberRange.new(0.45),
			speed = NumberRange.new(1),
			spread = 15,
			gravity = 0,
			drag = 3,
			amount = 1,
			lift = 0.5,
			rotation = true,
		},
		{
			texture = TEX.Droplets,
			grid = { 8, 8 },
			variants = true,
			colour = Color3.fromRGB(196, 166, 112),
			size = seq(0, 0.13, 1, 0.1),
			transparency = seq(0, 0, 0.8, 0, 1, 1),
			life = NumberRange.new(0.3, 0.45),
			speed = NumberRange.new(6, 9),
			spread = 40,
			gravity = 45,
			amount = 4,
			lift = 0.15,
			rotation = true,
		},
	},
	wood = {
		{
			texture = TEX.Dust,
			grid = { 5, 5 },
			colour = Color3.fromRGB(214, 206, 192),
			size = seq(0, 0.6, 1, 0.8),
			transparency = seq(0, 0.5, 1, 1),
			life = NumberRange.new(0.4),
			speed = NumberRange.new(0.4),
			spread = 10,
			gravity = 0,
			amount = 1,
			lift = 0.3,
		},
	},
	plain = {
		{
			texture = TEX.Dust,
			grid = { 5, 5 },
			colour = Color3.fromRGB(222, 222, 222),
			size = seq(0, 0.7, 1, 0.9),
			transparency = seq(0, 0.5, 1, 1),
			life = NumberRange.new(0.4),
			speed = NumberRange.new(0.4),
			spread = 10,
			gravity = 0,
			amount = 1,
			lift = 0.3,
		},
	},
}

type Rig = {
	part: Part,
	layers: { { emitter: ParticleEmitter, spec: LayerSpec, attachment: Attachment } },
}

local folder: Folder? = nil
local rigs: { [Surface]: Rig } = {}

local function layout(emitter: ParticleEmitter, grid: { number })
	local columns, rows = grid[1], grid[2]
	if columns == rows and (columns == 2 or columns == 4 or columns == 8) then
		emitter.FlipbookLayout = if columns == 2
			then Enum.ParticleFlipbookLayout.Grid2x2
			elseif columns == 4 then Enum.ParticleFlipbookLayout.Grid4x4
			else Enum.ParticleFlipbookLayout.Grid8x8
	else
		emitter.FlipbookLayout = Enum.ParticleFlipbookLayout.Custom
		pcall(function()
			(emitter :: any).FlipbookSizeX = columns;
			(emitter :: any).FlipbookSizeY = rows
		end)
	end
end

local function rigFor(surface: Surface): Rig
	local holder = folder
	if not holder or holder.Parent == nil then
		local made = Instance.new("Folder")
		made.Name = "HT_FootstepFx"
		made.Parent = workspace
		holder = made
		folder = made
		rigs = {}
	end
	local rig = rigs[surface]
	if rig then
		return rig
	end
	local part = FxKit.hiddenPart(surface, Vector3.new(0.2, 0.2, 0.2), holder :: Folder)
	local layers = {}
	for index, spec in SPECS[surface] do
		local attachment = FxKit.attach(part, Vector3.new(0, spec.lift, 0))
		local emitter = Instance.new("ParticleEmitter")
		emitter.Name = `{surface}_{index}`
		emitter.Texture = spec.texture
		emitter.Enabled = false
		emitter.Rate = 0
		emitter.LightEmission = 0
		emitter.LightInfluence = 0.5
		emitter.Color = ColorSequence.new(spec.colour)
		emitter.Size = spec.size
		emitter.Transparency = spec.transparency
		emitter.Lifetime = spec.life
		emitter.Speed = spec.speed
		emitter.SpreadAngle = Vector2.new(spec.spread, spec.spread)
		emitter.EmissionDirection = Enum.NormalId.Top
		emitter.Acceleration = Vector3.new(0, -spec.gravity, 0)
		emitter.Drag = spec.drag or 0
		emitter.Rotation = if spec.rotation then NumberRange.new(0, 360) else NumberRange.new(0)
		emitter.Orientation = Enum.ParticleOrientation.FacingCamera
		emitter.ZOffset = 0.5
		layout(emitter, spec.grid)
		if spec.variants then
			-- one random cell, held for the particle's whole life
			emitter.FlipbookMode = Enum.ParticleFlipbookMode.Loop
			emitter.FlipbookStartRandom = true
			emitter.FlipbookFramerate = NumberRange.new(0)
		else
			emitter.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		end
		emitter.Parent = attachment
		table.insert(layers, { emitter = emitter, spec = spec, attachment = attachment })
	end
	rig = { part = part, layers = layers }
	rigs[surface] = rig
	return rig
end

--- Kicks up `surface` at floor point `at`. `heading` is the flat run direction (or zero), `scale` 1 for a
--- step, more for a landing.
function FootstepFx.play(surface: Surface, at: Vector3, heading: Vector3, scale: number)
	local rig = rigFor(surface)
	local up = Vector3.yAxis
	if heading.Magnitude > 0.01 then
		up = (Vector3.yAxis - heading.Unit * 0.45).Unit
	end
	local right = up:Cross(Vector3.zAxis)
	if right.Magnitude < 0.01 then
		right = up:Cross(Vector3.xAxis)
	end
	right = right.Unit
	rig.part.CFrame = CFrame.fromMatrix(at, right, up)
	for _, layer in rig.layers do
		local spec = layer.spec
		local emitter = layer.emitter
		layer.attachment.Position = Vector3.new(0, spec.lift * scale, 0)
		if scale ~= 1 then
			local points = {}
			for _, point in spec.size.Keypoints do
				table.insert(
					points,
					NumberSequenceKeypoint.new(
						point.Time,
						point.Value * scale,
						point.Envelope * scale
					)
				)
			end
			emitter.Size = NumberSequence.new(points)
			emitter.Speed = NumberRange.new(
				spec.speed.Min * math.sqrt(scale),
				spec.speed.Max * math.sqrt(scale)
			)
		else
			emitter.Size = spec.size
			emitter.Speed = spec.speed
		end
		local amount = spec.amount
		if scale > 1 and amount > 1 then
			amount = math.floor(amount * scale + 0.5)
		end
		if amount > 1 then
			amount = math.max(1, math.floor(amount * FxKit.QUALITY + 0.5))
		end
		emitter:Emit(amount)
	end
end

return FootstepFx
