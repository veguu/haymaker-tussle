--!strict
-- WallStickFx - the wall stick's look (design/push-dash-restart/wall-stick-plan-draft.md). The owner saw the first one
-- and said "Restart all six": it showed the wall being touched, not broken (the floor crater's floor-coloured grit that
-- fell at once, an air puff, a bump ring, and no mark left in the wall). This is rebuilt from ONE reference,
-- ox-UqSuAV4w 3:50.867-3:55.833, where the subject is the crater: a dark round hole with a ragged lip, simply there at
-- full size on its first frame, lasting, the body pressed into it.
--   hole    the wall itself darkened: a black alpha card (VFX Studio 4092) lying flat on the wall's face, the wall seen
--           through it at 45 %, full size and full darkness on frame 0, held until the body has dropped and a second
--           more, then fading. The water wheel's "Dark Ground Crack" original (PackFx WallHole).
--   lip     the same original with a jagged ring (4368) in the wall's colour at 30 %, just outside the hole and on top
--           of it, turned the same way so the two read as one broken edge (PackFx WallLip).
--   flakes  thin near-black shards of that wall (Clorinde's "Rock 3", PackFx WallSlab with 108, WallChip with 4283)
--           thrown from the five upper rim points along fixed ways, slowed by drag within 0.2 s, then hanging and
--           tumbling for about a second. None leaves from the floor or falls into it.
-- No dust, no glow: every layer is lit like the wall (LightInfluence 1, LightEmission 0). The only random values are
-- the crater's turn, the flakes' turn and their slow spin. Size and visibility follow the knock's speed at the wall
-- (Core/MoveFxScale over Core/WallStickLook.band); the flake counts follow FxKit.QUALITY. Cosmetic only: a missing
-- layer, wall or camera skips that part, never errors, and the caller runs it in its own thread.

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MoveFxConfig = require(ReplicatedStorage.Shared.Config.MoveFxConfig)
local WallStickLook = require(ReplicatedStorage.Shared.Core.WallStickLook)
local FxKit = require(script.Parent.FxKit)
local PackFx = require(script.Parent.Pack.PackFx)

local WallStickFx = {}

local CFG: any = MoveFxConfig.WallStick
local TINY = Vector3.new(0.2, 0.2, 0.2)
local LN2 = math.log(2)
-- The slabs are dealt top, upper-left, upper-right, left, right, and round again; the chips to the diagonals and sides.
-- Indices into the rim's points as Core/WallStickLook.rimPoints(8) lists them (1 top, 2 upper-right, 3 right, ...,
-- 7 left, 8 upper-left).
local SLAB_ORDER = { 1, 8, 2, 7, 3 }
local CHIP_ORDER = { 8, 2, 7, 3 }
-- The tumble: thin, wide, thin three times over a flake's life (plus narrows, minus widens).
local TUMBLE = { 0, 0, 0.12, 0.7, 0.25, -0.5, 0.4, 0.7, 0.58, -0.5, 0.78, 0.6, 1, 0 }

export type Spec = {
	centre: Vector3, -- the crater's middle, on the wall's face
	normal: Vector3, -- the wall's face
	up: Vector3, -- the wall's up (world up laid flat on the face)
	diameter: number?, -- the crater's visible diameter; nil skips the hole and the lip (no room on the wall)
	size: number, -- MoveFxScale size (1 = the hardest stick)
	shown: number, -- MoveFxScale visibility
	lip: Color3,
	flake: Color3,
	hold: number, -- seconds the body is held
	camera: Vector3?, -- the viewer's camera: no flake flies close past it
}

type Rig = {
	part: Part,
	crater: Attachment,
	flakes: Attachment,
	hole: ParticleEmitter?,
	lip: ParticleEmitter?,
	slab: ParticleEmitter?,
	chip: ParticleEmitter?,
	busyUntil: number,
}

local folder: Folder? = nil
local rigs: { Rig } = {}

local function home(): Folder
	local parent = folder
	if parent and parent.Parent ~= nil then
		return parent
	end
	local made = Instance.new("Folder")
	made.Name = "HT_WallStickFx"
	made.Parent = workspace
	folder = made
	rigs = {}
	return made
end

-- One layer of an original, parented to `at`, only ever released by hand.
local function layer(name: string, at: Attachment): ParticleEmitter?
	local copy = PackFx.copy(name)
	local emitter = copy and copy:FindFirstChildWhichIsA("ParticleEmitter", true)
	if not emitter then
		if copy then
			copy:Destroy()
		end
		return nil
	end
	emitter.Enabled = false
	emitter.Rate = 0
	emitter.LockedToPart = false
	emitter.Parent = at
	if copy then
		copy:Destroy()
	end
	return emitter
end

local function newRig(parent: Folder): Rig
	local part = FxKit.hiddenPart("HT_WallStick", TINY, parent)
	local crater = FxKit.attach(part)
	crater.Name = "Crater"
	local flakes = FxKit.attach(part)
	flakes.Name = "Flakes"
	return {
		part = part,
		crater = crater,
		flakes = flakes,
		hole = layer("WallHole", crater),
		lip = layer("WallLip", crater),
		slab = layer("WallSlab", flakes),
		chip = layer("WallChip", flakes),
		busyUntil = 0,
	}
end

-- The first free rig; a new one while the pool is short of MaxRigs; past that, the one that frees soonest.
local function takeRig(now: number): Rig
	local parent = home()
	for _, rig in rigs do
		if rig.busyUntil <= now then
			return rig
		end
	end
	if #rigs < CFG.MaxRigs then
		local rig = newRig(parent)
		table.insert(rigs, rig)
		return rig
	end
	local soonest = rigs[1]
	for _, rig in rigs do
		if rig.busyUntil < soonest.busyUntil then
			soonest = rig
		end
	end
	return soonest
end

local function flat(keys: { number }): NumberSequence
	local made = {}
	for i = 1, #keys, 2 do
		table.insert(made, NumberSequenceKeypoint.new(keys[i], keys[i + 1]))
	end
	return NumberSequence.new(made)
end

-- A constant size whose drawn card (twice its Size across) shows `least` to `most` studs of a texture whose drawing
-- fills `share` of it.
local function sizeBetween(least: number, most: number, share: number): NumberSequence
	local mid = (least + most) / 4 / share
	local envelope = math.max(most - least, 0) / 4 / share
	return NumberSequence.new({
		NumberSequenceKeypoint.new(0, mid, envelope),
		NumberSequenceKeypoint.new(1, mid, envelope),
	})
end

-- Every property the stick's look sets on the crater's two cards (plan 4.1, 4.2). Written in full each stick, so
-- nothing carries over from the last.
local function setCard(
	emitter: ParticleEmitter,
	size: number,
	opacity: number,
	shown: number,
	life: number,
	holdShare: number,
	colour: Color3,
	turn: number,
	z: number
)
	local at = WallStickLook.show(opacity, shown)
	emitter.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	emitter.EmissionDirection = Enum.NormalId.Top
	emitter.Shape = Enum.ParticleEmitterShape.Box
	emitter.SpreadAngle = Vector2.zero
	emitter.Speed = NumberRange.new(0.001)
	emitter.Drag = 0
	emitter.Acceleration = Vector3.zero
	emitter.Lifetime = NumberRange.new(life)
	emitter.Size = NumberSequence.new(size)
	emitter.Squash = NumberSequence.new(0) -- round: the original's squash would make an oval
	emitter.Transparency = flat({ 0, at, math.clamp(holdShare, 0.01, 0.98), at, 1, 1 })
	emitter.Rotation = NumberRange.new(turn)
	emitter.RotSpeed = NumberRange.new(0)
	emitter.Color = ColorSequence.new(colour)
	emitter.LightEmission = 0
	emitter.LightInfluence = 1
	emitter.Brightness = 1
	emitter.ZOffset = z
	emitter.FlipbookLayout = Enum.ParticleFlipbookLayout.None
end

-- Every property set on a flake layer (plan 4.3, 4.4).
local function setFlake(
	emitter: ParticleEmitter,
	studs: { number },
	share: number,
	size: number,
	speed: { number },
	life: { number },
	shown: number,
	colour: Color3,
	grid: boolean
)
	local spread = CFG.Spread
	emitter.Orientation = Enum.ParticleOrientation.FacingCamera
	emitter.EmissionDirection = Enum.NormalId.Top
	emitter.Shape = Enum.ParticleEmitterShape.Box
	emitter.SpreadAngle = Vector2.new(spread, spread)
	emitter.Speed = NumberRange.new(speed[1], speed[2])
	emitter.Drag = CFG.Drag
	emitter.Acceleration = Vector3.new(0, -CFG.Sink, 0)
	emitter.Lifetime = NumberRange.new(life[1], life[2])
	emitter.Size = sizeBetween(studs[1] * size, studs[2] * size, share)
	emitter.Squash = flat(TUMBLE)
	emitter.Rotation = NumberRange.new(0, 360)
	emitter.RotSpeed = NumberRange.new(-30, 30)
	local solid = WallStickLook.show(0, shown)
	emitter.Transparency = flat({ 0, solid, 0.7, solid, 1, 1 })
	emitter.Color = ColorSequence.new(colour)
	emitter.LightEmission = 0
	emitter.LightInfluence = 1
	emitter.Brightness = 1
	emitter.ZOffset = 0
	if grid then
		emitter.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		-- each slab one random shard (a rate of 0), or a turning loop if the board says so
		pcall(function()
			emitter.FlipbookMode = Enum.ParticleFlipbookMode.Loop
			emitter.FlipbookStartRandom = true
			emitter.FlipbookFramerate = NumberRange.new(math.max(CFG.SlabFrameRate, 0))
		end)
	else
		emitter.FlipbookLayout = Enum.ParticleFlipbookLayout.None
	end
end

--- THE WALL STICK: the crater on the wall and the wall's flakes, once.
function WallStickFx.show(spec: Spec)
	if (CFG.On or 0) < 0.5 then
		return
	end
	local n, up = spec.normal, spec.up
	if n.Magnitude < 0.5 or up.Magnitude < 0.5 then
		return
	end
	n, up = n.Unit, up.Unit
	local right = up:Cross(n) -- the same right as Core/WallStickLook.throwWay
	local now = os.clock()
	local hold = math.max(spec.hold, 0)
	local life = hold + CFG.Linger + CFG.Fade
	local rig = takeRig(now)
	rig.busyUntil = now + life + 0.1
	rig.part.CFrame = CFrame.new(spec.centre)

	-- The crater: on the face, its up axis along the wall's normal, so the flat cards lie on the wall.
	local diameter = spec.diameter
	if diameter then
		local turn = math.random() * 360 -- each crater's spikes fall differently, the hole's and the lip's together
		local holdShare = (hold + CFG.Linger) / life
		local holeSize = diameter / (2 * CFG.HoleShare)
		rig.crater.WorldCFrame = CFrame.fromMatrix(spec.centre + n * CFG.CardOut, right, n)
		local hole, lip = rig.hole, rig.lip
		if hole then
			setCard(
				hole,
				holeSize,
				CFG.HoleShade,
				spec.shown,
				life,
				holdShare,
				FxKit.WHITE,
				turn,
				0
			)
			hole:Emit(1)
		end
		if lip then
			-- its own spot, a little further out, so it always draws over the hole
			local lipSize = holeSize * CFG.LipScale * CFG.HoleShare / CFG.LipShare
			setCard(lip, lipSize, CFG.LipShade, spec.shown, life, holdShare, spec.lip, turn, 0)
			rig.crater.WorldCFrame =
				CFrame.fromMatrix(spec.centre + n * (CFG.CardOut + CFG.LipOut), right, n)
			lip:Emit(1)
		end
	end

	-- The flakes, from the upper rim (or the hit point when there is no crater).
	local slab, chip = rig.slab, rig.chip
	if slab then
		setFlake(
			slab,
			CFG.SlabStuds,
			CFG.SlabShare,
			spec.size,
			CFG.SlabSpeed,
			CFG.SlabLife,
			spec.shown,
			spec.flake,
			true
		)
	end
	if chip then
		setFlake(
			chip,
			CFG.ChipStuds,
			CFG.ChipShare,
			spec.size,
			CFG.ChipSpeed,
			CFG.ChipLife,
			spec.shown,
			spec.flake,
			false
		)
	end
	local points = WallStickLook.rimPoints(8)
	local radius = (diameter or 0) / 2 * CFG.RimAt
	local slabs =
		WallStickLook.deal(WallStickLook.total(CFG.Slabs, spec.size, FxKit.QUALITY), SLAB_ORDER)
	local chips =
		WallStickLook.deal(WallStickLook.total(CFG.Chips, spec.size, FxKit.QUALITY), CHIP_ORDER)
	local reach = math.max(CFG.SlabSpeed[2], CFG.ChipSpeed[2]) / (CFG.Drag * LN2)
	for index, point in points do
		local count = (slabs[index] or 0) + (chips[index] or 0)
		if not point.throws or count == 0 then
			continue
		end
		local c, s = math.cos(point.angle), math.sin(point.angle)
		local from = if diameter
			then spec.centre + n * CFG.CardOut + (up * c + right * s) * radius
			else spec.centre + n * CFG.CardOut -- no crater: from the hit point
		local x, y, z = WallStickLook.throwWay(
			n.X,
			n.Y,
			n.Z,
			up.X,
			up.Y,
			up.Z,
			point.angle,
			CFG.UpTilt,
			CFG.OutTilt
		)
		local way = Vector3.new(x, y, z)
		local camera = spec.camera
		if
			camera
			and WallStickLook.passesNear(
				from.X,
				from.Y,
				from.Z,
				x,
				y,
				z,
				reach,
				camera.X,
				camera.Y,
				camera.Z,
				CFG.CameraClear
			)
		then
			continue -- a near-black card would fill the stuck player's screen
		end
		-- the throw way is the attachment's up axis (EmissionDirection Top)
		local side = if math.abs(way:Dot(right)) < 0.95 then right else up
		local back = side:Cross(way).Unit
		rig.flakes.WorldCFrame = CFrame.fromMatrix(from, way:Cross(back).Unit, way, back)
		if slab and (slabs[index] or 0) > 0 then
			slab:Emit(slabs[index])
		end
		if chip and (chips[index] or 0) > 0 then
			chip:Emit(chips[index])
		end
	end
end

--- The wall's colour pieces would take when it counts as `wall` (0 to 1 each), textured or painted: the lip's and the
--- flakes' colours by the colour rule (Core/WallStickLook.colours).
function WallStickFx.colours(wall: Color3, textured: boolean, painted: boolean): (Color3, Color3)
	local lip, flake = WallStickLook.colours(wall.R, wall.G, wall.B, textured, painted, CFG)
	return Color3.new(lip[1], lip[2], lip[3]), Color3.new(flake[1], flake[2], flake[3])
end

--- How long the crater lasts for a hold of `hold` seconds (its rig is busy that long).
function WallStickFx.life(hold: number): number
	return math.max(hold, 0) + CFG.Linger + CFG.Fade
end

--- One rig made ahead and its four textures loaded, so the first stick draws no hard squares. (PackFx also draws each
--- original once, unseen, at start-up.)
function WallStickFx.preload()
	local rig = takeRig(os.clock())
	local list: { Instance } = {}
	for _, emitter in { rig.hole, rig.lip, rig.slab, rig.chip } do
		if emitter then
			table.insert(list, emitter)
		end
	end
	if #list > 0 then
		pcall(function()
			ContentProvider:PreloadAsync(list)
		end)
	end
end

return WallStickFx
