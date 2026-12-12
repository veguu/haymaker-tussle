--!strict
-- PushFloorFx - the push dash on the floor (design/push-dash-restart/dash-floor-plan-draft.md). The owner saw the
-- first versions and said "Restart all six"; these three looks are rebuilt from ONE reference each, not from the old
-- code:
--   kick-off  the footfall dust in mI8kcuIM4zA 0:59.6-1:00.8: pale grey dust kicked BACK from the heel, low along the
--             floor, in a narrow wedge that stops 3 to 4 studs back and hangs while it fades. Made of the DustBlast
--             original's own smoke (PackFx "DashFloorDust", its five layers under "Smoke", Cloud1 left out), aimed
--             back in a 20-degree fan in place of the artist's flat 360-degree ring.
--   line      Jinwoo's pass in IQxr7-rXtUk 3:32.08-3:34.18: ONE thin bright line lying flat on the floor under the
--             middle of the body for the push's fast part, widest where the body was fastest, dying from its old
--             end. A Trail with the library's TrailFullWind2, its two attachments ACROSS the travel on a carrier laid
--             on the floor: never facing the camera, never on a leg. White (owner question 2).
--   wake      the same pass, 0.45-1.15 s after it: a faint soft grey band along the same path, breaking into
--             wisps. A second flat Trail (VsSmokeTrail) hidden for its first 0.4 s.
--   turn      the close shot out of the hairpin, IQxr7-rXtUk 3:35.40-3:35.65: thin white rays along the floor from
--             the feet, and the same dust thrown flat round the feet into a ragged ring that hangs. No ring band and
--             no shockwave. Rays: the library's PfStreak, the thin line of the dash's own shockwave.
-- Thrown away (2026-12-11): the slam layer's upward flakes at the kick-off, the two leg ribbons that stood up like
-- planks, and the dash's ring copied to every bend.
--
-- Sizes follow speed and power (Core/MoveFxScale): `share` 0 is the lightest push or turn, 1 the heaviest. Counts
-- follow FxKit.QUALITY. Every cloud leaves the floor high enough for its size that it cannot cut into it. Cosmetic
-- only: a missing layer or floor skips the look, never errors.

local CollectionService = game:GetService("CollectionService")
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)
local MoveFxConfig = require(ReplicatedStorage.Shared.Config.MoveFxConfig)
local MoveFxScale = require(ReplicatedStorage.Shared.Core.MoveFxScale)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local FxKit = require(script.Parent.FxKit)
local PackFx = require(script.Parent.Pack.PackFx)

local PushFloorFx = {}

local CFG = MoveFxConfig
local KICK_RIGS = 6
local TURN_RIGS = 4
local CARRIERS_FIRST = 3
local CARRIERS_MOST = 12
local FLOOR_REACH = 4.5 -- studs under the root's middle (3 above the soles) to look for the floor
local RAY_YAWS = { 7, 71, 131, 174, 252, 297 } -- six slots round the circle, 60 degrees apart, each nudged a little
local BIG_LAYER_SIZE = 10 -- an artist's layer at least this big takes CFG.DustBigLayer as well
local TINY = Vector3.new(0.2, 0.2, 0.2)

-- One of the artist's smoke emitters, with its own values kept so that every play scales from them and never
-- compounds.
type Smoke = {
	emitter: ParticleEmitter,
	size: { NumberSequenceKeypoint },
	speed: NumberRange,
	life: NumberRange,
	count: number,
	zOffset: number,
	transparency: NumberSequence,
	spread: Vector2,
	direction: Enum.NormalId,
	layer: number, -- this layer's own size factor
}
type DustRig = { part: Part, smokes: { Smoke }, busyUntil: number }
type TurnRig = { dust: DustRig, rays: Part, rayEmitters: { ParticleEmitter }, busyUntil: number }
type Carrier = {
	part: Part,
	lineA: Attachment,
	lineB: Attachment,
	wakeA: Attachment,
	wakeB: Attachment,
	line: Trail,
	wake: Trail,
}
type Streak = {
	root: BasePart,
	carrier: Carrier,
	params: RaycastParams,
	startedAt: number,
	reached: boolean,
	lastDir: Vector3,
}

local folder: Folder? = nil
local kickRigs: { DustRig } = {}
local turnRigs: { TurnRig } = {}
local freeCarriers: { Carrier } = {}
local carriersMade = 0
local active: { [Model]: Streak } = setmetatable({}, { __mode = "k" }) :: any
local connection: RBXScriptConnection? = nil
local rng = Random.new()

local function dustColour(): Color3
	local rgb = CFG.DashDustRGB
	return Color3.fromRGB(rgb[1], rgb[2], rgb[3])
end

local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

local function fastFloor(): number
	return CombatConfig.Dash.PushFastShare * CombatConfig.Movement.RunSpeed
end

-- The workspace folder every part lives in, remade (with empty pools) if something removed it.
local function home(): Folder
	local parent = folder
	if parent and parent.Parent ~= nil then
		return parent
	end
	local made = Instance.new("Folder")
	made.Name = "HT_PushFloorFx"
	made.Parent = workspace
	folder = made
	kickRigs, turnRigs, freeCarriers, carriersMade = {}, {}, {}, 0
	return made
end

local function largest(sequence: NumberSequence): number
	local most = 0
	for _, key in sequence.Keypoints do
		most = math.max(most, key.Value + key.Envelope)
	end
	return most
end

-- A hidden part holding the artist's smoke layers on one attachment, each unlit and in the dash's dust grey.
local function dustRig(parent: Folder, name: string): DustRig
	local part = FxKit.hiddenPart(name, TINY, parent)
	local at = FxKit.attach(part)
	local smokes: { Smoke } = {}
	local copy = PackFx.copy("DashFloorDust")
	if copy then
		local colour = ColorSequence.new(dustColour())
		for _, item in copy:GetDescendants() do
			if not item:IsA("ParticleEmitter") then
				continue
			end
			item.Enabled = false
			item.Rate = 0
			item.LockedToPart = false
			item.LightEmission = 0
			item.Color = colour
			table.insert(smokes, {
				emitter = item,
				size = item.Size.Keypoints,
				speed = item.Speed,
				life = item.Lifetime,
				count = tonumber(item:GetAttribute("EmitCount")) or 1,
				zOffset = item.ZOffset,
				transparency = item.Transparency,
				spread = item.SpreadAngle,
				direction = item.EmissionDirection,
				layer = if largest(item.Size) >= BIG_LAYER_SIZE then CFG.DustBigLayer else 1,
			})
			item.Parent = at
		end
		copy:Destroy()
	end
	return { part = part, smokes = smokes, busyUntil = 0 }
end

local function rayRig(parent: Folder): (Part, { ParticleEmitter })
	local part = FxKit.hiddenPart("HT_PushTurnRays", TINY, parent)
	local emitters: { ParticleEmitter } = {}
	for _, yaw in RAY_YAWS do
		local at = Instance.new("Attachment")
		at.CFrame = CFrame.Angles(0, math.rad(yaw), 0) -- its front looks out, level
		at.Parent = part
		local ray = Instance.new("ParticleEmitter")
		ray.Name = "Ray"
		ray.Texture = Lib.PfStreak.id
		ray.Enabled = false
		ray.Rate = 0
		ray.Orientation = Enum.ParticleOrientation.VelocityParallel
		ray.EmissionDirection = Enum.NormalId.Front
		ray.SpreadAngle = Vector2.new(2, 2)
		ray.Speed = NumberRange.new(50, 75)
		ray.Drag = 20
		ray.Lifetime = NumberRange.new(0.1, 0.14)
		ray.Color = ColorSequence.new(FxKit.WHITE)
		ray.LightEmission = 1
		ray.LightInfluence = 0
		ray.Brightness = CFG.TurnRayBrightness
		ray.ZOffset = 0.5
		ray.Rotation = NumberRange.new(0)
		ray.RotSpeed = NumberRange.new(0)
		ray.Transparency = FxKit.fade(0, 0, 0.6, 0.15, 1, 1)
		ray.Parent = at
		table.insert(emitters, ray)
	end
	return part, emitters
end

local function trail(at0: Attachment, at1: Attachment, texture: string, parent: Instance): Trail
	local made = Instance.new("Trail")
	made.Attachment0 = at0
	made.Attachment1 = at1
	made.Texture = texture
	made.FaceCamera = false -- true is what stood the old ribbons up like boards
	made.MinLength = 0.05
	made.MaxLength = 0
	made.Enabled = false
	made.Parent = parent
	return made
end

local function newCarrier(parent: Folder): Carrier
	local part = FxKit.hiddenPart("HT_StreakCarrier", TINY, parent)
	local lineA, lineB = FxKit.attach(part), FxKit.attach(part)
	local wakeA, wakeB = FxKit.attach(part), FxKit.attach(part)

	local line = trail(lineA, lineB, Lib.TrailFullWind2.id, part)
	line.TextureMode = Enum.TextureMode.Stretch -- the texture's own ends taper the line's
	line.Color = ColorSequence.new(FxKit.WHITE)
	line.LightEmission = CFG.StreakLight
	line.LightInfluence = 0
	line.Brightness = CFG.StreakBrightness
	line.Transparency = FxKit.fade(0, 0.15, 0.45, 0.3, 0.75, 0.65, 1, 1)
	line.WidthScale = FxKit.fade(0, 0.7, 0.15, 1, 1, 0.3)

	local wake = trail(wakeA, wakeB, Lib.VsSmokeTrail.id, part)
	wake.TextureMode = Enum.TextureMode.Static -- the smoke stays where it was laid while the body runs on
	wake.TextureLength = CFG.WakeTextureLength
	wake.Color = ColorSequence.new(dustColour())
	wake.LightEmission = 0
	wake.LightInfluence = 1
	wake.Brightness = 1
	wake.Transparency = FxKit.fade(0, 1, 0.35, 1, 0.42, 0.72, 0.7, 0.8, 1, 1)
	wake.WidthScale = FxKit.fade(0, 1, 0.6, 1.1, 1, 0.6)

	carriersMade += 1
	return {
		part = part,
		lineA = lineA,
		lineB = lineB,
		wakeA = wakeA,
		wakeB = wakeB,
		line = line,
		wake = wake,
	}
end

local function takeCarrier(): Carrier?
	local parent = home()
	local carrier = table.remove(freeCarriers)
	if carrier then
		return carrier
	end
	if carriersMade >= CARRIERS_MOST then
		return nil
	end
	return newCarrier(parent)
end

local function newTurnRig(parent: Folder): TurnRig
	local rays, rayEmitters = rayRig(parent)
	return {
		dust = dustRig(parent, "HT_PushTurnDust"),
		rays = rays,
		rayEmitters = rayEmitters,
		busyUntil = 0,
	}
end

-- A free rig from its pool, making one if the pool is not full yet. Nil if every one is busy.
local function freeKickRig(now: number): DustRig?
	local parent = home()
	for _, rig in kickRigs do
		if rig.busyUntil <= now then
			return rig
		end
	end
	if #kickRigs >= KICK_RIGS then
		return nil
	end
	local rig = dustRig(parent, "HT_PushKickDust")
	table.insert(kickRigs, rig)
	return rig
end

local function freeTurnRig(now: number): TurnRig?
	local parent = home()
	for _, rig in turnRigs do
		if rig.busyUntil <= now then
			return rig
		end
	end
	if #turnRigs >= TURN_RIGS then
		return nil
	end
	local rig = newTurnRig(parent)
	table.insert(turnRigs, rig)
	return rig
end

type Dress = {
	scale: number, -- size and throw against the artist's
	speed: number, -- times the scaled throw
	life: number, -- share of the artist's life
	share: number, -- share of the artist's counts
	least: number, -- never fewer clouds than this in all
	direction: Enum.NormalId?, -- nil keeps the artist's
	spread: (Vector2) -> Vector2,
}

-- Sizes, aims and releases one rig's smoke. Returns how long its longest cloud lives.
local function puff(rig: DustRig, dress: Dress): number
	local slow = FxKit.slowness()
	local total = 0
	for _, smoke in rig.smokes do
		total += smoke.count
	end
	if total <= 0 then
		return 0
	end
	local wanted = math.max(dress.least, math.round(total * dress.share * FxKit.QUALITY))
	local opacity = CFG.KickDustOpacity
	local sum, given, longest = 0, 0, 0
	for _, smoke in rig.smokes do
		local emitter = smoke.emitter
		local f = dress.scale * smoke.layer
		local keys = {}
		for _, key in smoke.size do
			table.insert(
				keys,
				NumberSequenceKeypoint.new(key.Time, key.Value * f, key.Envelope * f)
			)
		end
		emitter.Size = NumberSequence.new(keys)
		emitter.Squash = NumberSequence.new(-0.3) -- a little wider than tall
		local throw = dress.scale * dress.speed
		emitter.Speed = NumberRange.new(smoke.speed.Min * throw, smoke.speed.Max * throw)
		emitter.Acceleration = Vector3.new(0, CFG.KickDustRise, 0) -- rises with its size, never sinks
		emitter.Lifetime = NumberRange.new(smoke.life.Min * dress.life, smoke.life.Max * dress.life)
		emitter.TimeScale = 1 / slow
		emitter.ZOffset = smoke.zOffset * dress.scale
		emitter.EmissionDirection = dress.direction or smoke.direction
		emitter.SpreadAngle = dress.spread(smoke.spread)
		if math.abs(opacity - 1) > 1e-3 then
			local faded = {}
			for _, key in smoke.transparency.Keypoints do
				local shown = math.min((1 - key.Value) * opacity, 1)
				table.insert(faded, NumberSequenceKeypoint.new(key.Time, 1 - shown, key.Envelope))
			end
			emitter.Transparency = NumberSequence.new(faded)
		else
			emitter.Transparency = smoke.transparency
		end
		-- the clouds are shared out in proportion to the artist's own counts, so the total comes out exact
		sum += smoke.count * wanted / total
		local amount = math.round(sum) - given
		given += amount
		if amount > 0 then
			emitter:Emit(amount)
			longest = math.max(longest, smoke.life.Max * dress.life * slow)
		end
	end
	return longest
end

--- LAYER 1, THE KICK-OFF DUST: a push driven off the floor at `floor` (the point under the body), the body going
--- `way`. `share` (0 to 1) is how much speed the push added.
function PushFloorFx.kickOff(floor: Vector3, way: Vector3, share: number)
	local flat = Vector3.new(way.X, 0, way.Z)
	if flat.Magnitude < 0.01 then
		return
	end
	flat = flat.Unit
	local now = os.clock()
	local rig = freeKickRig(now)
	if not rig or #rig.smokes == 0 then
		return
	end
	local hard = math.clamp(if share ~= share then 0 else share, 0, 1)
	local at = floor + Vector3.new(0, CFG.KickDustLift, 0) - flat * CFG.KickDustBack
	-- Back (+Z) is against the push; turning about the right axis by minus the tilt lifts it, so the fan runs from
	-- level to twice the tilt up and nothing goes into the floor.
	rig.part.CFrame = CFrame.lookAt(at, at + flat)
		* CFrame.Angles(-math.rad(CFG.KickDustTilt), 0, 0)
	local fan = Vector2.new(CFG.KickDustFan, CFG.KickDustTilt)
	local lives = puff(rig, {
		scale = lerp(CFG.KickDustScaleLight, CFG.KickDustScaleHeavy, hard),
		speed = lerp(CFG.KickDustSpeedLight, CFG.KickDustSpeedHeavy, hard),
		life = lerp(CFG.KickDustLifeLight, CFG.KickDustLifeHeavy, hard),
		share = lerp(CFG.KickDustCountLight, CFG.KickDustCountHeavy, hard),
		least = CFG.KickDustLeast,
		direction = Enum.NormalId.Back,
		spread = function(_artist: Vector2)
			return fan
		end,
	})
	rig.busyUntil = now + lives + 0.05
end

--- LAYERS 4 AND 5, THE TURN BURST: a push turned hard over the floor at `floor`. `share` (0 to 1) is how fast it
--- was going. It stays where it happened while the body runs on.
function PushFloorFx.turn(floor: Vector3, share: number)
	local now = os.clock()
	local rig = freeTurnRig(now)
	if not rig then
		return
	end
	local hard = math.clamp(if share ~= share then 0 else share, 0, 1)
	local slow = FxKit.slowness()

	-- the dust: the artist's own flat 360-degree spread, its up-and-down spread cut so none goes into the floor;
	-- each burst turned its own way (on purpose) so two never line up
	local yaw = CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0)
	rig.dust.part.CFrame = CFrame.new(floor + Vector3.new(0, CFG.TurnDustLift, 0)) * yaw
	local lives = puff(rig.dust, {
		scale = lerp(CFG.TurnDustScaleLight, CFG.TurnDustScaleHeavy, hard),
		speed = lerp(CFG.TurnDustSpeedLight, CFG.TurnDustSpeedHeavy, hard),
		life = lerp(CFG.TurnDustLifeLight, CFG.TurnDustLifeHeavy, hard),
		share = lerp(CFG.TurnDustCountLight, CFG.TurnDustCountHeavy, hard),
		least = CFG.TurnDustLeast,
		direction = nil,
		spread = function(artist: Vector2)
			return Vector2.new(math.min(artist.X, CFG.TurnDustSpread), artist.Y)
		end,
	})

	-- the rays: 3 to 5 of the six evenly spread slots, turned with the burst
	rig.rays.CFrame = CFrame.new(floor + Vector3.new(0, CFG.TurnRayLift, 0))
		* CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0)
	local count = math.clamp(math.round(lerp(CFG.TurnRaysLight, CFG.TurnRaysHeavy, hard)), 1, 6)
	local slots: { number } = { 1, 3, 5 }
	if count == 4 then
		slots = { 1, 2, 4, 5 }
	elseif count >= 5 then
		-- five fire all but one slot, picked at random; six fire all
		local skip = if count == 5 then rng:NextInteger(1, 6) else 0
		slots = {}
		for slot = 1, 6 do
			if slot ~= skip then
				table.insert(slots, slot)
			end
		end
	end
	local size = lerp(CFG.TurnRaySizeLight, CFG.TurnRaySizeHeavy, hard)
	for _, slot in slots do
		local ray = rig.rayEmitters[slot]
		ray.Size = FxKit.fade(0, size, 1, 0.25 * size)
		ray.Brightness = CFG.TurnRayBrightness
		ray.TimeScale = 1 / slow
		ray:Emit(1)
	end
	rig.busyUntil = now + math.max(lives, 0.14 * slow) + 0.05
end

local function stopStreak(character: Model, streak: Streak)
	active[character] = nil
	local carrier = streak.carrier
	carrier.line.Enabled = false
	carrier.wake.Enabled = false
	-- back to the pool only once its tails have faded, so none is ever cleared early
	local wait = math.max(carrier.line.Lifetime, carrier.wake.Lifetime) + 0.1
	task.delay(wait, function()
		if carrier.part.Parent ~= nil and not table.find(freeCarriers, carrier) then
			table.insert(freeCarriers, carrier)
		end
	end)
end

-- Lays the carrier flat on the floor under the root, its X across the travel, and sets both trails' widths from
-- the speed. False if there is no floor in reach.
local function lay(streak: Streak, speed: number, flatDir: Vector3): boolean
	local root = streak.root
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -FLOOR_REACH, 0), streak.params)
	if not hit then
		return false
	end
	local normal = hit.Normal
	local across = flatDir:Cross(normal)
	if across.Magnitude < 1e-3 then
		return true -- the travel along the normal: keep the last frame's
	end
	local carrier = streak.carrier
	carrier.part.CFrame =
		CFrame.fromMatrix(hit.Position + normal * CFG.StreakLift, across.Unit, normal)
	local share = MoveFxScale.between(speed, fastFloor(), CFG.StreakFullSpeed)
	local half = CFG.StreakWidth * math.sqrt(share) / 2
	carrier.lineA.Position = Vector3.new(-half, 0, 0)
	carrier.lineB.Position = Vector3.new(half, 0, 0)
	local wakeHalf = CFG.WakeWidth * (0.7 + 0.3 * share) / 2
	-- 0.1 stud lower than the line, so the wake lies just under it
	carrier.wakeA.Position = Vector3.new(-wakeHalf, -0.1, 0)
	carrier.wakeB.Position = Vector3.new(wakeHalf, -0.1, 0)
	return true
end

local function flatOf(root: BasePart, last: Vector3): (number, Vector3)
	local v = root.AssemblyLinearVelocity
	local flat = Vector3.new(v.X, 0, v.Z)
	local speed = flat.Magnitude
	return speed, if speed > 1 then flat / speed else last
end

local function step()
	local now = os.clock()
	local floorSpeed = fastFloor()
	for character, streak in active do
		local root = streak.root
		if
			streak.carrier.part.Parent == nil
			or root.Parent == nil
			or not root:IsDescendantOf(workspace)
		then
			stopStreak(character, streak)
			continue
		end
		local speed, dir = flatOf(root, streak.lastDir)
		streak.lastDir = dir
		if not lay(streak, speed, dir) then
			stopStreak(character, streak)
			continue
		end
		local age = now - streak.startedAt
		if speed >= floorSpeed then
			streak.reached = true
		end
		if
			(streak.reached and speed < floorSpeed)
			or (not streak.reached and age > CFG.StreakWaitSeconds)
			or age > CFG.StreakMaxSeconds
		then
			stopStreak(character, streak)
		end
	end
	if next(active) == nil and connection then
		connection:Disconnect()
		connection = nil
	end
end

--- LAYERS 2 AND 3, THE LINE AND ITS WAKE: drawn under `character` for its push's fast part. A new push by the
--- same body ends the old line first (its tail still fades).
function PushFloorFx.streak(character: Model)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return
	end
	local old = active[character]
	if old then
		stopStreak(character, old)
	end
	local carrier = takeCarrier()
	if not carrier then
		return
	end
	local skip: { Instance } = CollectionService:GetTagged("HT_Combatant")
	table.insert(skip, character)
	table.insert(skip, home())
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = skip
	params.IgnoreWater = true
	local look = Vector3.new(root.CFrame.LookVector.X, 0, root.CFrame.LookVector.Z)
	local streak: Streak = {
		root = root,
		carrier = carrier,
		params = params,
		startedAt = os.clock(),
		reached = false,
		lastDir = if look.Magnitude > 1e-3 then look.Unit else Vector3.new(0, 0, -1),
	}
	local speed, dir = flatOf(root, streak.lastDir)
	streak.lastDir = dir
	-- on the push's own frame: placed, cleared, then switched on, so no first stretch can join an old spot
	if not lay(streak, speed, dir) then
		table.insert(freeCarriers, carrier)
		return
	end
	local slow = FxKit.slowness()
	carrier.line.Lifetime = CFG.StreakSeconds * slow
	carrier.wake.Lifetime = CFG.WakeSeconds * slow
	carrier.line:Clear()
	carrier.wake:Clear()
	carrier.line.Enabled = true
	carrier.wake.Enabled = CFG.WakeOn >= 0.5
	active[character] = streak
	if not connection then
		connection = RunService.Heartbeat:Connect(step)
	end
end

--- Makes every rig and the first carriers ahead of the first push, so their textures are loading before they are
--- needed.
function PushFloorFx.preload()
	local parent = home()
	while #kickRigs < KICK_RIGS do
		table.insert(kickRigs, dustRig(parent, "HT_PushKickDust"))
	end
	while #turnRigs < TURN_RIGS do
		table.insert(turnRigs, newTurnRig(parent))
	end
	while carriersMade < CARRIERS_FIRST do
		table.insert(freeCarriers, newCarrier(parent))
	end
	ContentProvider:PreloadAsync({ parent })
end

return PushFloorFx
