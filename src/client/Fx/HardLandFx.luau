--!strict
-- HardLandFx - the hard landing's look (design/push-dash-restart/hard-landing-plan.md). The owner saw attempt 2 and said
-- "Restart all six". Attempt 2 threw 12 to 24 camera-facing smoke sprites from random points at floor level with a ring
-- typed into an empty emitter: the dust broke into lopsided clumps cut by the floor in straight lines, and the ring
-- stayed white until it popped off. This is rebuilt from ONE reference, the slam in mI8kcuIM4zA 2:10.5-2:15.5, whose
-- structure is: a bright flat ring runs out along the floor, a pale splash lies under and just past it, and the dust is
-- piled up at the ring's edge into ONE continuous ring of cloud, all the way round, that eases out and hangs.
--   ring    DustBlast's soft dappled ring ("Transparenct Blast 5" under "Main", PackFx LandRing), flat on the floor,
--           born 45 % open, white, dimming from its first frame so it never pops; the cloud rising at its edge covers it.
--   splash  DustBlast's "Transparenct Blast 1" under "Wind" (PackFx LandSplash), flat, matte grey-white, under the ring.
--   cloud   DustBlast's realistic smokes under "Smoke" (PackFx LandCloud), PLACED on 28 even spokes at the ring's edge
--           (one random turn per landing, a little jitter in and out), each spoke throwing two puffs fanned a few
--           degrees round the band, out along its spoke and stopped by drag at about 1.35 ring radii, so the band
--           is even, never lopsided, and about three puffs deep at every point, so it merges into one mass. Each starts
--           as high as its largest size, so no puff is ever cut by the floor; a heavy landing at good quality adds a
--           second ring half a step round and further out.
-- Size and visibility follow the fall (Core/MoveFxScale). Every colour is white or neutral grey-white, the same for every
-- kit. Cosmetic only: a missing layer, floor or rig skips the look, never errors. Each landing takes a free rig from a
-- small pool and its emitters are only changed when none of their particles are alive.

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MoveFxConfig = require(ReplicatedStorage.Shared.Config.MoveFxConfig)
local MoveFxScale = require(ReplicatedStorage.Shared.Core.MoveFxScale)
local FxKit = require(script.Parent.FxKit)
local PackFx = require(script.Parent.Pack.PackFx)

local HardLandFx = {}

local CFG = MoveFxConfig.HardLand
local TINY = Vector3.new(0.2, 0.2, 0.2)
local LN2 = math.log(2)
local RING_TEXTURE = "15824417274" -- the soft dappled ring; the other "Transparenct Blast 5" adds about 2 % light

type Rig = {
	part: Part,
	ring: ParticleEmitter?,
	ringSize: { NumberSequenceKeypoint },
	splash: ParticleEmitter?,
	splashSize: { NumberSequenceKeypoint },
	spokes: { Attachment }, -- 2 x CloudCount: the first ring, then the second
	clouds: { ParticleEmitter },
	busyUntil: number,
}

local folder: Folder? = nil
local rigs: { Rig } = {}
local nextRig = 1

local function rgb(list: { number }): Color3
	return Color3.fromRGB(list[1], list[2], list[3])
end

-- The workspace folder every rig lives in, remade (with an empty pool) if something removed it.
local function home(): Folder
	local parent = folder
	if parent and parent.Parent ~= nil then
		return parent
	end
	local made = Instance.new("Folder")
	made.Name = "HT_HardLandFx"
	made.Parent = workspace
	folder = made
	rigs, nextRig = {}, 1
	return made
end

local function quiet(emitter: ParticleEmitter)
	emitter.Enabled = false
	emitter.Rate = 0 -- only ever released by hand
	emitter.LockedToPart = false -- born on the floor and stays there
end

local function emittersOf(name: string): { ParticleEmitter }
	local list: { ParticleEmitter } = {}
	local copy = PackFx.copy(name)
	if not copy then
		return list
	end
	for _, item in copy:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.Parent = nil
			table.insert(list, item)
		end
	end
	copy:Destroy()
	table.sort(list, function(a: ParticleEmitter, b: ParticleEmitter): boolean
		if a.Name ~= b.Name then
			return a.Name < b.Name
		end
		return a.Texture < b.Texture
	end)
	return list
end

local function newRig(parent: Folder): Rig
	local part = FxKit.hiddenPart("HT_HardLand", TINY, parent)
	local ringAt = FxKit.attach(part, Vector3.new(0, CFG.RingLift, 0))
	ringAt.Name = "Ring"
	local splashAt = FxKit.attach(part, Vector3.new(0, CFG.SplashLift, 0))
	splashAt.Name = "Splash"
	local rig: Rig = {
		part = part,
		ringSize = {},
		splashSize = {},
		spokes = {},
		clouds = {},
		busyUntil = 0,
	}

	-- the ring: the brighter "Transparenct Blast 5", the dappled ring texture by preference
	local ring: ParticleEmitter? = nil
	local layers = emittersOf("LandRing")
	for _, emitter in layers do
		if emitter.Texture:find(RING_TEXTURE, 1, true) then
			ring = emitter
		end
	end
	if not ring then
		for _, emitter in layers do
			if ring == nil or emitter.Brightness > (ring :: ParticleEmitter).Brightness then
				ring = emitter
			end
		end
	end
	if ring then
		quiet(ring)
		rig.ringSize = ring.Size.Keypoints
		ring.Color = ColorSequence.new(FxKit.WHITE)
		ring.Brightness = CFG.RingBright
		ring.ZOffset = 0.2 -- drawn over the splash
		ring.Lifetime = NumberRange.new(CFG.RingSeconds)
		ring.Parent = ringAt
		rig.ring = ring
	end

	local splash = emittersOf("LandSplash")[1]
	if splash then
		quiet(splash)
		rig.splashSize = splash.Size.Keypoints
		splash.LightEmission = 0 -- it covers the floor like matte dust, it does not glow
		splash.LightInfluence = 0
		splash.Brightness = 1
		splash.Color = ColorSequence.new(rgb(CFG.SplashRGB))
		splash.ZOffset = 0
		splash.Lifetime = NumberRange.new(CFG.SplashSeconds)
		splash.Transparency = FxKit.fade(0, CFG.SplashBirth, CFG.SplashHold, CFG.SplashBirth, 1, 1)
		splash.Parent = splashAt
		rig.splash = splash
	end

	-- one copy of each smoke texture, alternated round the spokes so neighbours differ
	local smokes: { ParticleEmitter } = {}
	local seen: { [string]: boolean } = {}
	for _, emitter in emittersOf("LandCloud") do
		if not seen[emitter.Texture] then
			seen[emitter.Texture] = true
			table.insert(smokes, emitter)
		end
	end
	if #smokes == 0 then
		return rig
	end
	local spin = CFG.CloudSpin
	for index = 1, CFG.CloudCount * 2 do
		local spoke = FxKit.attach(part)
		spoke.Name = "Spoke"
		local cloud = smokes[(index - 1) % #smokes + 1]:Clone()
		quiet(cloud)
		cloud.Orientation = Enum.ParticleOrientation.FacingCamera
		cloud.EmissionDirection = Enum.NormalId.Top -- out along the spoke (its +Y)
		cloud.SpreadAngle = Vector2.new(CFG.CloudSpread, CFG.CloudSpread) -- the spoke's puffs fan round the band
		cloud.Drag = CFG.CloudDrag
		cloud.Acceleration = Vector3.new(0, CFG.CloudRise, 0) -- rises as it billows, never pulled into the floor
		cloud.LightEmission = 0
		cloud.LightInfluence = 0 -- the same grey on every map
		cloud.Brightness = 1
		cloud.Color = ColorSequence.new(rgb(CFG.CloudRGB))
		cloud.Rotation = NumberRange.new(-180, 180)
		cloud.RotSpeed = NumberRange.new(-spin, spin)
		cloud.Lifetime = NumberRange.new(CFG.CloudLife[1], CFG.CloudLife[2])
		cloud.Transparency = FxKit.fade(0, CFG.CloudBirth, CFG.CloudHold, CFG.CloudBirth, 1, 1)
		cloud.Parent = spoke
		table.insert(rig.spokes, spoke)
		table.insert(rig.clouds, cloud)
	end
	for _, emitter in smokes do
		emitter:Destroy()
	end
	return rig
end

-- A free rig, round the pool in turn, making one if the pool is not full yet. Nil if every one is busy.
local function takeRig(now: number): Rig?
	local parent = home()
	if #rigs < CFG.Rigs then
		local rig = newRig(parent)
		table.insert(rigs, rig)
		return rig
	end
	for _ = 1, #rigs do
		local rig = rigs[nextRig]
		nextRig = nextRig % #rigs + 1
		if rig.busyUntil <= now then
			return rig
		end
	end
	return nil
end

-- The artist's opening curve scaled so it ends at `full`, born at `start` of it, with no envelope (one ring, sized by
-- the fall, not at random).
local function opening(
	keys: { NumberSequenceKeypoint },
	full: number,
	start: number
): NumberSequence
	local last = if #keys > 0 then keys[#keys].Value else 0
	if last <= 0 then
		return NumberSequence.new(full)
	end
	local made = {}
	for index, key in keys do
		local value = key.Value / last * full
		if index == 1 then
			value = math.max(value, start * full)
		end
		table.insert(made, NumberSequenceKeypoint.new(key.Time, value))
	end
	return NumberSequence.new(made)
end

-- A curve with every opacity times `show` (keys at or past 1 stay there).
local function shown(sequence: NumberSequence, show: number): NumberSequence
	local made = {}
	for _, key in sequence.Keypoints do
		table.insert(
			made,
			NumberSequenceKeypoint.new(key.Time, 1 - (1 - key.Value) * show, key.Envelope)
		)
	end
	return NumberSequence.new(made)
end

--- THE HARD LANDING at `floor` (the point under the feet). `share` (0 to 1) is how hard it was: 0 a fall at
--- Movement.HardLandFallSpeed, 1 a fall at HardLand.FullFall or faster.
function HardLandFx.play(floor: Vector3, share: number)
	if CFG.On < 0.5 then
		return
	end
	local camera = workspace.CurrentCamera
	if camera and (camera.CFrame.Position - floor).Magnitude > CFG.Far then
		return
	end
	local hard = if share ~= share then 0 else math.clamp(share, 0, 1)
	local mult, show = MoveFxScale.ofShare(CFG :: any, hard)
	local now = os.clock()
	local rig = takeRig(now)
	if not rig then
		return
	end
	local slow = FxKit.slowness()
	rig.part.CFrame = CFrame.new(floor)
	local radius = CFG.RingSize * mult -- the open ring's drawn radius: a particle draws about twice its Size across

	local ring = rig.ring
	if ring then
		ring.Size = opening(rig.ringSize, CFG.RingSize * mult, CFG.RingStart)
		-- dims from its first frame: about +0.5 over the floor at birth, steadily to nothing
		ring.Transparency = FxKit.fade(0, 1 - (1 - CFG.RingBirth) * show, 1, 1)
		ring.TimeScale = 1 / slow
		ring:Emit(1)
	end

	local second = hard >= CFG.SecondFrom and FxKit.QUALITY >= CFG.SecondQuality
	local splash = rig.splash
	if splash then
		local base = FxKit.fade(0, CFG.SplashBirth, CFG.SplashHold, CFG.SplashBirth, 1, 1)
		splash.Size = opening(rig.splashSize, CFG.RingSize * CFG.SplashGrows * mult, CFG.RingStart)
		splash.Transparency = shown(base, show)
		splash.TimeScale = 1 / slow
		splash:Emit(if second then 2 else 1)
	end

	-- the cloud: CloudPerSpoke puffs per spoke, placed on purpose round the ring's edge
	local count = CFG.CloudCount
	local size = CFG.CloudSize * mult
	local high = CFG.CloudGrowTo * size -- its largest size: its drawn bottom edge never reaches the floor
	local sizes = FxKit.fade(0, CFG.CloudGrowFrom * size, 0.3, size, 1, CFG.CloudGrowTo * size)
	local opacity = shown(FxKit.fade(0, CFG.CloudBirth, CFG.CloudHold, CFG.CloudBirth, 1, 1), show)
	local turn = math.random() * 2 * math.pi
	local step = 2 * math.pi / count
	local rings = if second then 2 else 1
	local placed: { ParticleEmitter } = {}
	for ringIndex = 1, rings do
		local out = if ringIndex == 1 then 0 else CFG.SecondOut * size
		local offset = if ringIndex == 1 then 0 else step / 2
		for index = 1, count do
			local slot = (ringIndex - 1) * count + index
			local spoke, cloud = rig.spokes[slot], rig.clouds[slot]
			if not spoke or not cloud then
				continue
			end
			local angle = turn + offset + (index - 1) * step
			local way = Vector3.new(math.cos(angle), 0, math.sin(angle))
			local jitter = 1 + (math.random() * 2 - 1) * CFG.CloudJitter
			local from = CFG.CloudFrom * radius * jitter + out
			local travel = (CFG.CloudTo - CFG.CloudFrom) * radius * jitter
			-- its +Y out along the spoke, its +Z up: the Top face throws it straight out over the floor
			spoke.CFrame = CFrame.fromMatrix(
				way * from + Vector3.new(0, high, 0),
				way:Cross(Vector3.yAxis),
				way
			)
			-- drag halves the speed every 1/Drag s, so it comes to rest `travel` further out
			local speed = travel * CFG.CloudDrag * LN2
			cloud.Speed = NumberRange.new(speed * 0.95, speed * 1.05)
			cloud.Size = sizes
			cloud.Transparency = opacity
			cloud.TimeScale = 1 / slow
			table.insert(placed, cloud)
		end
	end
	rig.busyUntil = now + (CFG.CloudDelay + CFG.CloudLife[2]) * slow + 0.1
	task.delay(CFG.CloudDelay * slow, function()
		for _, cloud in placed do
			if cloud.Parent then
				cloud:Emit(CFG.CloudPerSpoke)
			end
		end
	end)
end

--- Makes every rig ahead of the first landing, so their textures are loading before they are needed (PackFx draws the
--- LandRing, LandSplash and LandCloud layers once at start-up as well).
function HardLandFx.preload()
	local parent = home()
	while #rigs < CFG.Rigs do
		table.insert(rigs, newRig(parent))
	end
	ContentProvider:PreloadAsync({ parent })
end

return HardLandFx
