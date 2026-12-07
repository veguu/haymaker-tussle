--!strict
-- FlashoverFx - the look and sound of the Inferno's ultimate (Core/UltimateFlashover, cue by cue). UltimateFx plays these
-- instead of Haymaker Rush's when the kit is the Inferno.
--
-- Kept simple on purpose. The owner on the first version (2026-12-02): "the sfx and the weird crack textures on the enemy
-- and player look weird". So: no cracks on anyone, and two sounds that matter, the punch and the boom.
--
-- THE BOOM (Benimaru's Crimson Moon, tTUEM9KdxfQ 5.5-8 s): for a quarter of a second, on the two fighters' screens only, a
-- white card stands behind the pair and another lies under them, and both bodies wear a solid black shell. Solid pieces,
-- not a drawing on the screen: the bodies stay the real ones, in their real poses.
--
-- Textures: Config/VfxLibrary only. Fire: an artist's originals (Fx/Pack). Rocks: the kits' Blender models (Fx/KitModels).

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local FxKit = require(script.Parent.FxKit)
local KitModels = require(script.Parent.KitModels)
local StepBurstFx = require(script.Parent.StepBurstFx)
local PackFx = require(script.Parent.Pack.PackFx)
local M1Fx = require(script.Parent.M1.M1Fx)
local Crater = require(script.Parent.Kits.Crater)
local Sets = require(script.Parent.Kits.KitM1Sets)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Ultimates = require(ReplicatedStorage.Shared.Core.Ultimates)
local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)

local UP = Vector3.yAxis
local BLACK = Color3.new(0, 0, 0)
local HOT = Color3.fromRGB(255, 236, 170)
local ORANGE = Color3.fromRGB(255, 130, 36)
local RED = Color3.fromRGB(190, 34, 10)
local SOOT = Color3.fromRGB(46, 24, 20)
-- white without a glare: pure white neon bleeds over the black bodies (seen in Studio)
local PAPER = Color3.fromRGB(166, 168, 172)

local FlashoverFx = {}

type Tools = {
	sound: (role: string, ctx: any, state: any, options: any?) -> Sound?,
	foreground: (ctx: any, state: any, role: string, options: any?) -> (),
	drawn: (ctx: any, name: string) -> (),
}

local function partOf(model: Model, name: string): BasePart?
	local part = model:FindFirstChild(name)
	return if part and part:IsA("BasePart") then part else nil
end

local function tween(object: Instance, seconds: number, goal: { [string]: any })
	TweenService:Create(
		object,
		TweenInfo.new(seconds * FxKit.slowness(), Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		goal
	):Play()
end

local function folder(): Instance
	local fx = Workspace:FindFirstChild("HT_Fx")
	if not fx then
		fx = Instance.new("Folder")
		fx.Name = "HT_Fx"
		fx.Parent = Workspace
	end
	return fx :: Instance
end

-- A thin, weightless piece for show.
local function plain(name: string, size: Vector3, colour: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.Color = colour
	part.Material = Enum.Material.Neon
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CastShadow = false
	part.Massless = true
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	return part
end

local function weld(part: BasePart, to: BasePart, offset: CFrame)
	part.Anchored = false
	part.CFrame = to.CFrame * offset
	local joint = Instance.new("Weld")
	joint.Part0, joint.Part1, joint.C0 = to, part, offset
	joint.Parent = part
end

-- A fire that keeps burning on `host` until it is switched off.
local function fire(host: Instance, layers: { [string]: any }): ParticleEmitter
	local e = M1Fx.emitter(layers :: any, (Sets :: any).Inferno.palette, 1, 1)
	e.LockedToPart = layers.locked == true
	e.Rate = layers.rate
	e.Enabled = true
	e.Parent = host
	return e
end

local function flames(size: number, rate: number, locked: boolean?): { [string]: any }
	return {
		name = "flames",
		tex = Lib.VsFlamePuffs,
		count = 1,
		size = { { 0, size * 0.5 }, { 0.3, size }, { 1, size * 0.3 } },
		life = { 0.22, 0.34 },
		over = { HOT, ORANGE, RED },
		bright = 2.4,
		emit = 0.6,
		speed = { 2, 4 },
		accel = Vector3.new(0, 14, 0),
		spread = { 25, 25 },
		rot = { -30, 30 },
		rate = rate,
		locked = locked,
	}
end

local function soot(size: number, rate: number): { [string]: any }
	return {
		name = "soot",
		tex = Lib.VsCartoonSmoke,
		count = 1,
		size = { { 0, size * 0.6 }, { 1, size * 1.3 } },
		life = { 0.5, 0.7 },
		over = { SOOT, SOOT },
		bright = 0.9,
		emit = 0,
		speed = { 1, 3 },
		rot = { 0, 360 },
		transp = { { 0, 0.2 }, { 0.6, 0.4 }, { 1, 1 } },
		rate = rate,
		z = -0.6,
	}
end

-- A solid shell over everything `model` wears, following it; `colourOf` gives each piece's colour.
local function shell(model: Model, into: Instance)
	for _, item in model:GetDescendants() do
		if
			not item:IsA("BasePart")
			or item.Name == "HumanoidRootPart"
			or item.Transparency > 0.9
		then
			continue
		end
		local copy = item:Clone()
		for _, child in copy:GetDescendants() do
			if child:IsA("SpecialMesh") then
				child.TextureId = ""
				child.VertexColor = Vector3.one
				child.Scale *= 1.04
			else
				child:Destroy()
			end
		end
		if copy:IsA("MeshPart") then
			copy.TextureID = ""
		end
		copy.Name = item.Name
		copy.Size = item.Size + Vector3.one * 0.06
		copy.Material = Enum.Material.Neon
		copy.Color = BLACK
		copy.Transparency = 0
		copy.LocalTransparencyModifier = 0
		copy.CanCollide, copy.CanQuery, copy.CanTouch = false, false, false
		copy.CastShadow, copy.Massless = false, true
		weld(copy, item, CFrame.identity)
		copy.Parent = into
	end
end

-- Takes down whatever the white world put up.
local function clearWhite(state: any)
	if state.whiteStep then
		state.whiteStep:Disconnect()
		state.whiteStep = nil
	end
	for _, item in state.worn or {} do
		item.LocalTransparencyModifier = 0
	end
	for _, item in state.hidden or {} do
		item.LocalTransparencyModifier = 0
	end
	state.worn, state.hidden = nil, nil
	if state.white then
		state.white:Destroy()
		state.white = nil
	end
end

--- The ultimate is over, or was cut short: whatever is still up comes down (the white world, the burning fist, and
--- the glow in the chest, which the boom takes away when it isn't cut short).
function FlashoverFx.finish(state: any)
	clearWhite(state)
	for _, burning in state.fist or {} do
		burning.Enabled = false
	end
	if state.chest then
		state.chest:Destroy()
		state.chest = nil
	end
end

--- The cues, given UltimateFx's own sound and impact-frame tools.
function FlashoverFx.cues(tools: Tools): { [string]: (any, any) -> () }
	local cues: { [string]: (any, any) -> () } = {}

	-- THE FIST LIGHTS
	function cues.light(ctx, state)
		local arm = partOf(ctx.attacker, "Right Arm")
		if not arm then
			return
		end
		local fist = Instance.new("Attachment")
		fist.Name = "HT_FlashoverFist"
		fist.Position = Vector3.new(0, -0.9, 0)
		fist.Parent = arm
		state.fist = { fire(fist, flames(2, 60)), fire(fist, flames(1.1, 40, true)) }
		Debris:AddItem(fist, 8 * FxKit.slowness())
	end

	function cues.dash(ctx, state)
		local root = partOf(ctx.attacker, "HumanoidRootPart")
		local floor = root and FxKit.floorUnder(root.Position, 8, { ctx.attacker, ctx.target })
		if floor then
			StepBurstFx.play(floor, 1.8, true)
		end
		tools.foreground(ctx, state, "dash", { volume = 0.6, pitch = 1.15, cut = 0.25 })
	end

	-- THE PUNCH: the kit's own hit at full size, and a glow left burning in the chest. The swell under it is timed so its
	-- boom (1.6 s in) lands on ours.
	function cues.hit(ctx, state)
		local torso = partOf(ctx.target, "Torso") or partOf(ctx.target, "UpperTorso")
		if not torso then
			return
		end
		local out = ctx.anchor.LookVector
		local at = torso.Position - out * 0.6
		local set = (Sets :: any).Inferno
		M1Fx.play(torso, set.hit, set.palette, {
			torso = { cframe = M1Fx.frame(at, out, UP) },
			behind = { cframe = M1Fx.frame(at + out * 0.3, out, UP) },
		}, {
			unit = 2.4,
			scale = 1.2,
			countScale = 1,
			hot = 1,
			finisher = true,
			spinSign = 1,
			screenWays = { default = out },
			ending = M1Fx.HIT_END,
			name = "HT_FlashoverHit",
		})
		tools.drawn(ctx, "contact")
		tools.foreground(ctx, state, "m1_finish")
		local line = Ultimates.timeline("Inferno") :: any
		local swell = tools.sound("ult_release", ctx, state, { volume = 1 })
		if swell then
			swell.TimePosition += 1.6 - (line.boom - line.hit)
		end

		local chest = Instance.new("Attachment")
		chest.Name = "HT_FlashoverChest"
		chest.Position = Vector3.new(0, 0, -0.6)
		chest.Parent = torso
		state.chest = chest
		state.heat = fire(chest, {
			name = "heat",
			tex = Lib.LibGlow,
			count = 1,
			size = { { 0, 1.8 }, { 0.5, 2.4 }, { 1, 1.8 } },
			life = { 0.12 },
			over = { HOT, ORANGE },
			bright = 1.1,
			emit = 0.8,
			rate = 14,
			locked = true,
			z = 0.6,
		})
		state.embers = fire(chest, {
			name = "embers",
			tex = Lib.SmallEmberSpecs,
			count = 1,
			size = { { 0, 0.35 }, { 1, 0 } },
			life = { 0.3, 0.5 },
			over = { HOT, ORANGE },
			bright = 6,
			speed = { 6, 16 },
			spread = { 80, 80 },
			rate = 70,
		})
		local light = Instance.new("PointLight")
		light.Color, light.Range, light.Brightness, light.Shadows = ORANGE, 9, 1.6, false
		light.Parent = chest
		state.light = light
		Debris:AddItem(chest, 8 * FxKit.slowness())
	end

	-- IT HEATS UP: white-blue, brighter, one ring.
	function cues.heat(_ctx, state)
		local chest: Attachment? = state.chest
		if not chest or not chest.Parent then
			return
		end
		state.heat.Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(150, 205, 255))
		state.heat.Size = NumberSequence.new(2.4, 3.2)
		state.heat.Brightness = 1.8
		state.light.Color = Color3.fromRGB(190, 222, 255)
		tween(state.light, 0.2, { Brightness = 3, Range = 11 })
		local ring = M1Fx.emitter(
			{
				name = "ring",
				tex = Lib.RingGlowWhite,
				at = "here",
				count = 1,
				size = { { 0, 11 }, { 1, 1.5 } }, -- closing in on the fist
				life = { 0.24 },
				over = { HOT, HOT },
				colour = "hot",
				bright = 2,
				emit = 0.9,
				transp = { { 0, 1 }, { 0.3, 0 }, { 1, 0 } },
			} :: any,
			(Sets :: any).Inferno.palette,
			1,
			1
		)
		ring.Parent = chest
		ring:Emit(1)
	end

	-- THE BOOM: the white world.
	function cues.boom(ctx, state)
		if state.chest then
			state.chest:Destroy()
		end
		for _, burning in state.fist or {} do
			burning.Enabled = false
		end
		if not ctx.mine then
			return
		end
		clearWhite(state)
		local world = Instance.new("Folder")
		world.Name = "HT_FlashoverWhite"
		world.Parent = folder()
		state.white = world

		local card = plain("Card", Vector3.new(600, 600, 1), PAPER)
		card.Anchored = true
		card.Parent = world
		local root = partOf(ctx.target, "HumanoidRootPart")
		local middle = if root then root.Position else ctx.anchor.Position
		local under = FxKit.floorUnder(middle, 16, { ctx.attacker, ctx.target })
			or (middle - UP * 3)
		local ground = plain("Ground", Vector3.new(90, 0.04, 90), PAPER)
		ground.Anchored = true
		ground.CFrame = CFrame.new(under + UP * 0.5)
		ground.Parent = world

		local worn: { BasePart } = {}
		for _, fighter in { ctx.attacker, ctx.target } do
			for _, item in fighter:GetDescendants() do
				if
					item:IsA("BasePart")
					and item.Parent
					and (
						item.Parent:IsA("Accessory")
						or string.sub(item.Name, 1, 14) == "HT_Weapon_Bot_" -- a bot's hair or hood
					)
				then
					table.insert(worn, item)
				end
			end
		end
		state.worn = worn
		-- and the map round them, its floor too: there is only the white (the card covers what is further off)
		local hidden: { BasePart } = {}
		local near: { Instance } = Workspace:GetPartBoundsInRadius(middle, 26)
		-- (the grass tufts answer no search, so they are looked through)
		local map = Workspace:FindFirstChild("HT_Map")
		local life = map and map:FindFirstChild("HT_Life")
		for _, item in if life then life:GetDescendants() else {} do
			if item:IsA("BasePart") and (item.Position - middle).Magnitude < 34 then
				table.insert(near, item)
			end
		end
		for _, item in near :: { BasePart } do
			if
				item.Anchored
				and item.Transparency < 1
				and not item:IsDescendantOf(world)
				and not item:IsDescendantOf(ctx.attacker)
				and not item:IsDescendantOf(ctx.target)
			then
				item.LocalTransparencyModifier = 1
				table.insert(hidden, item)
			end
		end
		state.hidden = hidden
		shell(ctx.attacker, world)
		shell(ctx.target, world)

		-- black chunks breaking off along the punch; each splits in two on the way (never shrinks)
		local torso = partOf(ctx.target, "Torso")
		local from = if torso then torso.Position else middle
		local out, side = ctx.anchor.LookVector, ctx.anchor.RightVector
		type Piece = {
			part: BasePart,
			at: Vector3,
			speed: Vector3,
			axis: Vector3,
			split: number,
			size: Vector3,
		}
		local pieces: { Piece } = {}
		local function rock(at: Vector3, speed: Vector3, tall: number, split: number, index: number)
			local part, size =
				KitModels.piece(if index % 2 == 0 then "Rock_ChunkA" else "Rock_ChunkB", tall)
			local skin = part:FindFirstChildOfClass("SurfaceAppearance")
			if skin then
				skin:Destroy()
			end
			if part:IsA("MeshPart") then
				part.TextureID = ""
			end
			part.Reflectance = 0
			part.Material, part.Color, part.Transparency = Enum.Material.Neon, BLACK, 0
			part.Size = size
			part.Parent = world
			table.insert(pieces, {
				part = part,
				at = at,
				speed = speed,
				axis = Vector3.new(index % 3 - 1, 1, (index % 4) / 2 - 0.7).Unit,
				split = split,
				size = size,
			})
		end
		for index = 1, 9 do
			local turn = math.rad(index * 137)
			local ring = side * math.cos(turn) + UP * math.sin(turn)
			rock(
				from + ring * 0.9 + out * 0.4,
				out * (5 + index % 4 * 2.4) + ring * (3.5 + index % 3 * 1.8) + UP * 2,
				0.35 + (index % 5) * 0.14,
				0.16 + (index % 4) * 0.1,
				index
			)
		end
		local last, born = os.clock(), os.clock()
		state.whiteStep = RunService.RenderStepped:Connect(function()
			local now = os.clock()
			local dt = math.min(now - last, 0.1) / FxKit.slowness()
			last = now
			local age = (now - born) / FxKit.slowness()
			for _, item in worn do
				item.LocalTransparencyModifier = 1
			end
			local camera = Workspace.CurrentCamera
			if camera then
				-- just behind the pair, square to the lens, so it fills the frame whatever the camera does
				local depth = (from - camera.CFrame.Position):Dot(camera.CFrame.LookVector)
				card.CFrame = camera.CFrame * CFrame.new(0, 0, -(depth + 13))
			end
			for index = #pieces, 1, -1 do
				local p = pieces[index]
				p.speed -= UP * 5 * dt
				p.at += p.speed * dt
				p.part.CFrame = CFrame.new(p.at) * CFrame.fromAxisAngle(p.axis, age * 2.2 + index)
				if age >= p.split and p.size.Y > 0.3 then
					table.remove(pieces, index)
					p.part:Destroy()
					local apart = p.speed:Cross(p.axis).Unit * 1.6
					rock(p.at, p.speed + apart, p.size.Y * 0.68, math.huge, index + 1)
					rock(p.at, p.speed - apart, p.size.Y * 0.68, math.huge, index + 2)
				end
			end
		end)
		Debris:AddItem(world, 20 * FxKit.slowness())
	end

	-- THE THROW: colour back, the explosion, and they leave like a comet.
	function cues.throw(ctx, state)
		clearWhite(state)
		local root = partOf(ctx.target, "HumanoidRootPart")
		if not root then
			return
		end
		Crater.tint(root.Position, Color3.fromRGB(255, 96, 48), 0.45, 0.7, 90)
		PackFx.play("InfernoBlast", root.Position - ctx.anchor.LookVector * 1.5, 1.35)
		local floor = FxKit.floorUnder(root.Position, 16, { ctx.attacker, ctx.target })
		if floor then
			StepBurstFx.play(floor, 2, true)
			Crater.ring(floor, 2, 6, 10, 1.2, 0.6)
		end
		local flight = GameConfig.Ultimate.FlightSeconds + 0.6
		local tail = Instance.new("Attachment")
		tail.Name = "HT_FlashoverComet"
		tail.Parent = root
		local burn, smoke = fire(tail, flames(3.6, 90)), fire(tail, soot(3, 34))
		task.delay(flight * FxKit.slowness(), function()
			burn.Enabled, smoke.Enabled = false, false
		end)
		Debris:AddItem(tail, (flight + 1) * FxKit.slowness())
	end

	return cues
end

return FlashoverFx
