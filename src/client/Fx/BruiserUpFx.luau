--!strict
-- BruiserUpFx - the Bruiser's own uppercut (design/kits/bruiser_uppercut_fx_plan_v1.md, agreed 2026-12-11). One
-- reference, the SSB uppercut the clip was built from (YouTube jURuDnqkyaM at 611.8 s): a launcher is drawn with
-- lines going UP, not with a bigger burst; the wind-up gets one dark heavy smear; the contact a short flash; the
-- light goes on the floor under the attacker. Every other kit keeps Fx/SkillFx's shared column until its turn.
--
-- WIND-UP: a soft dust smear left by the fist through the scoop (no glow), and dust kicked off the floor
-- at the bottom of it. HIT: a white flash and the kit's gold star chunk with its dark twin on the victim, stone chips
-- thrown up; thin black and white lines rising past the victim for about a third of a second; a one-frame white-gold
-- flare on the floor under the attacker's front foot, a white dust ring and a gold crack. All particles, this client
-- only; nothing here touches the hit itself.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)
local Common = require(script.Parent.KitFxCommon)
local FxKit = require(script.Parent.FxKit)

local BruiserUpFx = {}

local Tex = FxKit.Tex
local fade, keys, curve = FxKit.fade, FxKit.keys, FxKit.curve

-- The Bruiser palette (Fx/KitFxCommon) and the M1 set's stone (Fx/Kits/KitM1Sets).
local WHITE = Color3.fromRGB(255, 250, 226)
local BRIGHT = Color3.fromRGB(255, 224, 112)
local GOLD = Color3.fromRGB(255, 176, 40)
local CRACK = Color3.fromRGB(255, 150, 30)
local STONE = Color3.fromRGB(52, 48, 52)
local ROCK = Color3.fromRGB(120, 112, 104) -- the chips: near-black chips read as black blobs on a pale sky
local INK = Color3.fromRGB(30, 30, 35)
local DUST = Color3.fromRGB(150, 140, 130)
local FLOOR_DUST = Color3.fromRGB(236, 232, 222)

local function grid(emitter: ParticleEmitter, texture: any, mode: Enum.ParticleFlipbookMode)
	emitter.FlipbookLayout = if texture.cols == 2
		then Enum.ParticleFlipbookLayout.Grid2x2
		elseif texture.cols == 8 then Enum.ParticleFlipbookLayout.Grid8x8
		else Enum.ParticleFlipbookLayout.Grid4x4
	emitter.FlipbookMode = mode
end

local hits = FxKit.pool("HT_BruiserUpFx", 3, function(parent, add)
	local centre = FxKit.hiddenPart("HT_BruiserUpCentre", Vector3.new(0.2, 0.2, 0.2), parent)
	local at = FxKit.attach(centre)
	-- The lines rise from a box round the victim's path, from about knee height.
	local base = FxKit.hiddenPart("HT_BruiserUpLines", Vector3.new(3, 0.6, 3), parent)
	local floor = FxKit.hiddenPart("HT_BruiserUpFloor", Vector3.new(0.2, 0.2, 0.2), parent)
	local onFloor = FxKit.attach(floor)

	-- 0 f. The contact: a white flash for two frames, the gold star chunk and its dark twin behind it.
	local flash = add(at, "Flash", Lib.MxGlow.id, 1, 0, keys(0, 1.6, 1, 1.2))
	Common.flash(flash, 2 * FxKit.FRAME)
	flash.Color = ColorSequence.new(WHITE)
	local twin = add(at, "StarTwin", Lib.StarChunkShaded.id, 1, 0, keys(0, 2.7, 1, 3))
	grid(twin, Lib.StarChunkShaded, Enum.ParticleFlipbookMode.OneShot)
	twin.Lifetime = NumberRange.new(0.14)
	twin.Color = ColorSequence.new(STONE)
	twin.LightEmission = 0
	twin.Brightness = 1
	twin.ZOffset = -0.5
	twin.Rotation = NumberRange.new(0, 360)
	local star = add(at, "Star", Lib.StarChunkShaded.id, 1, 0, keys(0, 2.4, 1, 2.6))
	grid(star, Lib.StarChunkShaded, Enum.ParticleFlipbookMode.OneShot)
	star.Lifetime = NumberRange.new(0.12)
	star.Color = Common.ramp(WHITE, GOLD)
	star.Brightness = 2
	star.ZOffset = 0.5
	star.Rotation = NumberRange.new(0, 360)

	-- 0 f. Stone chips thrown up in a narrow cone, falling back, gone by 0.4 s.
	local chips = add(
		at,
		"Chips",
		Lib.VsRocks.id,
		6,
		0,
		keys(0, 0.35, 1, 0.25),
		{ speed = NumberRange.new(26, 36) }
	)
	grid(chips, Lib.VsRocks, Enum.ParticleFlipbookMode.Random)
	chips.EmissionDirection = Enum.NormalId.Top
	chips.SpreadAngle = Vector2.new(25, 25)
	chips.Acceleration = Vector3.new(0, -90, 0)
	chips.Drag = 0.5
	chips.Lifetime = NumberRange.new(0.3, 0.4)
	chips.Rotation = NumberRange.new(0, 360)
	chips.RotSpeed = NumberRange.new(-300, 300)
	chips.Color = ColorSequence.new(ROCK)
	chips.LightEmission = 0
	chips.Brightness = 1
	chips.Transparency = fade(0, 0, 0.75, 0, 1, 1)

	-- 0 f to 9 f. The launch lines: thin needles rising past the victim, black and white about half and half,
	-- staggered so they keep coming for a beat.
	for index, wave in { { 0, 3, 2 }, { 3, 2, 2 }, { 6, 2, 1 }, { 9, 1, 1 } } do
		local delay, dark, light = wave[1], wave[2], wave[3]
		for _, look in { { "Dark", dark }, { "Light", light } } do
			local line = add(
				base,
				"Line" .. look[1] .. index,
				Tex.Needle,
				look[2],
				delay,
				curve(0, 2.6, 0.4, 1, 2.4, 0.4),
				{ speed = NumberRange.new(80, 135) }
			)
			Common.streaks(line, -2.6, 0.2, 0.3)
			line.EmissionDirection = Enum.NormalId.Top
			line.SpreadAngle = Vector2.new(4, 4)
			line.Drag = 3
			if look[1] == "Dark" then
				line.Color = ColorSequence.new(INK)
				line.LightEmission = 0
				line.Brightness = 1
			else
				line.Color = ColorSequence.new(WHITE)
				line.LightEmission = 0.3
				line.Brightness = 2
			end
		end
	end

	-- 1 f. The floor flare under the attacker's front foot, one frame of light; a white dust ring; a gold crack.
	local flare =
		add(onFloor, "Flare", Tex.Glow, 1, 1, keys(0, 3, 1, 3.4), { flat = true, onFloor = true })
	flare.Lifetime = NumberRange.new(0.06)
	flare.Color = Common.ramp(WHITE, BRIGHT)
	flare.Brightness = 3
	flare.Transparency = fade(0, 0, 0.6, 0.3, 1, 1)
	local ring = add(
		onFloor,
		"Ring",
		Tex.Circle,
		1,
		1,
		keys(0, 1.2, 0.35, 4, 1, 5),
		{ flat = true, onFloor = true }
	)
	Common.ring(ring, 0.3)
	local dust = add(
		onFloor,
		"Dust",
		Tex.Smoke,
		5,
		1,
		curve(0, 1.2, 0.3, 1, 2.6, 0.6),
		{ speed = NumberRange.new(5, 10), onFloor = true }
	)
	Common.smoke(dust, FLOOR_DUST, 0.35, 0.5)
	dust.SpreadAngle = Vector2.new(85, 85)
	local crack = add(
		onFloor,
		"Crack",
		Lib.VsCrack.id,
		1,
		1,
		keys(0, 1.8, 1, 1.8),
		{ flat = true, onFloor = true }
	)
	grid(crack, Lib.VsCrack, Enum.ParticleFlipbookMode.OneShot)
	crack.Lifetime = NumberRange.new(0.5)
	crack.Color = ColorSequence.new(CRACK)
	crack.Brightness = 2
	crack.Rotation = NumberRange.new(0, 360)
	crack.Transparency = fade(0, 0, 0.7, 0.2, 1, 1)

	return { centre = centre, base = base, floor = floor }
end)

-- The dust kicked off the floor at the bottom of the scoop.
local kicks = FxKit.pool("HT_BruiserUpKickFx", 3, function(parent, add)
	local floor = FxKit.hiddenPart("HT_BruiserUpKick", Vector3.new(0.2, 0.2, 0.2), parent)
	local onFloor = FxKit.attach(floor)
	local puffs = add(
		onFloor,
		"Puffs",
		Tex.Smoke,
		4,
		0,
		curve(0, 0.8, 0.3, 1, 1.2, 0.5),
		{ speed = NumberRange.new(2, 5), onFloor = true }
	)
	Common.smoke(puffs, DUST, 0.3, 0.4)
	puffs.LightEmission = 0
	puffs.SpreadAngle = Vector2.new(70, 70)
	return { floor = floor }
end)

--- The wind-up: from `start` seconds the fist (the bottom of `arm`) leaves a dark smear until `windup` seconds;
--- at `low` seconds, as the fist passes nearest the floor, dust kicks off the floor behind the body.
function BruiserUpFx.windup(root: BasePart, arm: BasePart?, windup: number)
	local slow = FxKit.slowness()
	local start = windup * 0.3
	local low = windup * 0.55
	if arm then
		task.delay(start * slow, function()
			if not arm.Parent then
				return
			end
			Common.stream(
				arm,
				"BruiserUpSmear",
				windup - start,
				Vector3.new(0, -arm.Size.Y / 2 + 0.2, 0),
				function(at)
					local smear = Common.emitter(at, "Smear", Tex.Smoke, 60)
					smear.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
					smear.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
					-- Soft dust only (the owner, 2026-12-11, over the plan's dark stone smoke): the dark smear read as
					-- dirt by the knee in the first film.
					smear.Color = ColorSequence.new({
						ColorSequenceKeypoint.new(0, DUST),
						ColorSequenceKeypoint.new(1, FLOOR_DUST),
					})
					smear.LightEmission = 0
					smear.Brightness = 1
					smear.Lifetime = NumberRange.new(0.22, 0.28)
					smear.Size = NumberSequence.new({
						NumberSequenceKeypoint.new(0, 0.9),
						NumberSequenceKeypoint.new(1, 0.6),
					})
					smear.Transparency = fade(0, 0.35, 0.5, 0.55, 1, 1)
					smear.Rotation = NumberRange.new(0, 360)
					smear.RotSpeed = NumberRange.new(-40, 40)
					smear.Acceleration = Vector3.new(0, 4, 0)
					return { smear }
				end
			)
		end)
	end
	task.delay(low * slow, function()
		if not root.Parent then
			return
		end
		local ground = FxKit.floorUnder(root.Position - root.CFrame.LookVector * 0.6, 8)
		if ground then
			local rig = kicks.take()
			local floor = rig.parts.floor :: Part
			floor.CFrame = CFrame.new(ground + Vector3.yAxis * 0.1)
			FxKit.fire(rig, 1, nil, nil, true)
		end
	end)
end

--- The hit, on `target` (the victim's root), thrown by `attacker` (the attacker's root).
function BruiserUpFx.hit(target: BasePart, attacker: BasePart?)
	local rig = hits.take()
	local centre = rig.parts.centre :: Part
	local base = rig.parts.base :: Part
	local floor = rig.parts.floor :: Part
	centre.CFrame = CFrame.new(target.Position)
	base.CFrame = CFrame.new(target.Position - Vector3.yAxis * 1.5)
	local ground = nil
	if attacker then
		local look = attacker.CFrame.LookVector
		ground = FxKit.floorUnder(attacker.Position + Vector3.new(look.X, 0, look.Z) * 0.8, 10)
		if ground then
			floor.CFrame = CFrame.new(ground + Vector3.yAxis * 0.1)
		end
	end
	FxKit.fire(rig, 1, nil, nil, ground ~= nil)
end

function BruiserUpFx.preload()
	hits.preload()
	kicks.preload()
end

return BruiserUpFx
