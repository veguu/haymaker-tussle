--!strict
-- LandingFx - the look of a HARD LANDING (design/push-dash-plan.md, "The rebuild study"), made from two of the owner's
-- references: the ground slam in mI8kcuIM4zA 2:10.7-2:13 (a thin white ring flat on the floor, then a ring of cloud
-- round it) and the train-track landing in ox-UqSuAV4w 3:55.7-3:57 (a LOW, WIDE cloud that spreads sideways and hangs).
--
-- Two layers, nothing else:
--   ring   the library's thin ring (PfThinRing), lying flat on the floor, opening fast and fading in 0.4 s. White, as
--          every shockwave is (the owner, 2026-12-06).
--   dust   the owner's stone smoke (PackFx StoneSmoke, the DustBlast original's soft cloud he picked for the Quake),
--          thrown OUTWARD along the floor from a short upright cylinder instead of up in its cone, slowed by drag so it
--          stops a few body widths out and hangs for about two seconds while it merges and fades.
-- Attempt 1 (the dash's solid band laid flat plus the Quake smoke as played) was thrown away: the band read as a thick
-- tube cut by the floor and the smoke rose to head height and was gone in a second.
-- Everything is sized by how hard the landing was: `share` 0 is the lightest hard landing, 1 the heaviest.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)
local MoveFxConfig = require(ReplicatedStorage.Shared.Config.MoveFxConfig)
local PackFx = require(script.Parent.Pack.PackFx)

local LandingFx = {}

local RIGS = 3

type Rig = {
	ring: Part,
	ringEmitter: ParticleEmitter,
	plate: Part,
	dust: ParticleEmitter?,
}

local folder: Folder? = nil
local rigs: { Rig } = {}
local nextRig = 1

local function hidden(name: string, size: Vector3, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Transparency = 1
	part.Size = size
	part.CFrame = CFrame.new(0, -1000, 0)
	part.Parent = parent
	return part
end

local function make(parent: Folder): Rig
	local ring = hidden("HT_LandRing", Vector3.new(0.2, 0.2, 0.2), parent)
	local at = Instance.new("Attachment")
	at.Parent = ring
	local ringEmitter = Instance.new("ParticleEmitter")
	ringEmitter.Name = "Ring"
	ringEmitter.Texture = Lib.PfThinRing.id
	ringEmitter.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	ringEmitter.EmissionDirection = Enum.NormalId.Top
	ringEmitter.Speed = NumberRange.new(0.01) -- a flat particle needs a direction to lie square to
	ringEmitter.Rate = 0
	ringEmitter.Enabled = false
	ringEmitter.Lifetime = NumberRange.new(0.4)
	-- The texture has a black ground: only full light emission drops it.
	ringEmitter.LightEmission = 1
	ringEmitter.LightInfluence = 0
	ringEmitter.Brightness = 2
	ringEmitter.Color = ColorSequence.new(Color3.new(1, 1, 1))
	ringEmitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.05),
		NumberSequenceKeypoint.new(0.5, 0.4),
		NumberSequenceKeypoint.new(1, 1),
	})
	ringEmitter.Parent = at

	-- A cylinder's axis is its X: the plate is turned so that axis stands up, and "outward" runs along the floor.
	local plate = hidden("HT_LandDust", Vector3.new(0.2, 3, 3), parent)
	local dust = PackFx.layer("StoneSmoke")
	if dust then
		dust.Name = "Dust"
		dust.Shape = Enum.ParticleEmitterShape.Cylinder
		dust.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
		dust.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
		dust.Rate = 0
		dust.Enabled = false
		dust.Drag = 3.5
		dust.Acceleration = Vector3.new(0, -1.5, 0)
		dust.Lifetime = NumberRange.new(1.8, 2.4)
		dust.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.35),
			NumberSequenceKeypoint.new(0.5, 0.55),
			NumberSequenceKeypoint.new(1, 1),
		})
		dust.Parent = plate
	end
	return { ring = ring, ringEmitter = ringEmitter, plate = plate, dust = dust }
end

local function take(): Rig
	local parent = folder
	if not parent or parent.Parent == nil then
		local made = Instance.new("Folder")
		made.Name = "HT_LandingFx"
		made.Parent = workspace
		folder = made
		parent = made
		rigs = {}
		nextRig = 1
	end
	local rig = rigs[nextRig]
	if not rig then
		rig = make(parent :: Folder)
		rigs[nextRig] = rig
	end
	nextRig = nextRig % RIGS + 1
	return rig
end

local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

--- A hard landing on the floor at `floor` (the point under the feet). `share` (0 to 1) is how hard it was.
function LandingFx.play(floor: Vector3, share: number)
	local cfg = MoveFxConfig :: any
	local hard = math.clamp(share, 0, 1)
	local rig = take()

	rig.ring.CFrame = CFrame.new(floor + Vector3.new(0, 0.3, 0))
	local wide = lerp(cfg.HardLandRingLight, cfg.HardLandRingHeavy, hard)
	rig.ringEmitter.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, wide * 0.2),
		NumberSequenceKeypoint.new(0.35, wide * 0.85),
		NumberSequenceKeypoint.new(1, wide),
	})
	rig.ringEmitter:Emit(1)

	local dust = rig.dust
	if dust then
		rig.plate.CFrame = CFrame.new(floor + Vector3.new(0, 0.25, 0))
			* CFrame.Angles(0, 0, math.pi / 2)
		local puff = lerp(cfg.HardLandDustSizeLight, cfg.HardLandDustSizeHeavy, hard)
		dust.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, puff * 0.3, puff * 0.07),
			NumberSequenceKeypoint.new(0.3, puff * 0.7, puff * 0.14),
			NumberSequenceKeypoint.new(1, puff, puff * 0.2),
		})
		local fast = lerp(cfg.HardLandDustSpeedLight, cfg.HardLandDustSpeedHeavy, hard)
		dust.Speed = NumberRange.new(fast * 0.55, fast)
		dust:Emit(math.round(lerp(cfg.HardLandDustLight, cfg.HardLandDustHeavy, hard)))
	end
end

--- Makes the rigs ahead of the first landing, so its textures are loading before they are needed.
function LandingFx.preload()
	for _ = 1, RIGS do
		take()
	end
end

return LandingFx
