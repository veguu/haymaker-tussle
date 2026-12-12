--!strict
-- WallPushFx - the wall push-off's look (design/push-dash-restart/wall-push-off-plan-draft.md). The owner saw the first
-- version and said "Restart all six". It was the dash's sonic-boom band aimed along the leave direction (so it stood
-- across the wall and the wall cut it into torn arcs), four lumps of crater rubble and a grey puff, all one size
-- whatever the push. This is rebuilt from ONE reference, Jinwoo's pillar kick in IQxr7-rXtUk 3:37.884-3:38.301:
--   ring     a soft, see-through ring of pale wind lying FLAT on the wall where the body kicked, born more than half
--            open, full in about 0.05 s, gone by about 0.15 s, fading as it opens. It is the WindAndSmokeOS original's
--            six "Main" layers (PackFx "WallRing"): the artist's own textures, grey ramp and light, only laid on the
--            wall and resized and retimed through the artist's own curves.
--   shade    the ring's soft band drawn once more, matte cool grey and faint, under the light: added light alone
--            vanishes on the game's pale stone walls. Not in the reference (the stated game necessity).
--   remnant  one thin pale stroke (the same original's Wind44) facing the camera just above the ring's middle, shown
--            as the ring dies and gone by 0.35 s, opening toward where the body went. Ships OFF
--            (MoveFxConfig.WallPushRemnantOn) until the owner has seen the ring alone.
-- What the hard landing's failed rebuild did and this does not: no random throws or counts (each layer releases the
-- artist's own count from one point), nothing typed into an empty emitter, nothing crossing a surface (the ring lies in
-- the wall's plane and Core/WallRingFit lifts or moves it clear of floors and side walls), and the artist's own fade.
--
-- Size and visibility follow the arrival speed (Core/MoveFxScale). The two faintest layers drop at low FxKit.QUALITY.
-- Every colour is the artist's neutral grey: white light, the same for every kit. Cosmetic only: a missing layer,
-- wall or camera skips the look, never errors.

local CollectionService = game:GetService("CollectionService")
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local MoveFxConfig = require(ReplicatedStorage.Shared.Config.MoveFxConfig)
local MoveFxScale = require(ReplicatedStorage.Shared.Core.MoveFxScale)
local WallRingFit = require(ReplicatedStorage.Shared.Core.WallRingFit)
local FxKit = require(script.Parent.FxKit)
local PackFx = require(script.Parent.Pack.PackFx)

local WallPushFx = {}

local CFG = MoveFxConfig
local RIGS = 3 -- a rig comes round again only after two more push-offs, long after its particles are dead
local TINY = Vector3.new(0.2, 0.2, 0.2)
local REMNANT_AT = Vector3.new(0, 0.2, 0.5) -- on the plate: 0.2 further off the wall, 0.5 up it
local SHADE_COLOUR = Color3.fromRGB(112, 116, 124)
local TWIN_COLOUR = Color3.fromRGB(104, 108, 116)
local SHADE_GROWS = 1.04 -- a soft darker edge just outside the white band
local TWIN_GROWS = 1.08
local TWIN_OPACITY = 0.35 -- the twin is the stroke's curve at this share of its opacity
local REMNANT_ENDS = 0.92 -- the stroke's size at its death, against its birth
local CAMERA_NEAR = 2 -- studs off the wall's plane: a camera this close and over the ring skips it
local SKIP_FOLDERS = { "HT_PunchHitFx", "HT_StepBurstFx", "HT_ClashFx", "HT_Fx", "HT_PushFloorFx" }

-- One of the artist's emitters, with its own values kept so that every play scales from them and never compounds.
type Layer = {
	emitter: ParticleEmitter,
	size: { NumberSequenceKeypoint },
	transparency: { NumberSequenceKeypoint },
	life: NumberRange,
	bright: number,
	count: number,
	faint: boolean, -- one of the two faintest layers, skipped at low quality
}
type Rig = {
	part: Part,
	ring: { Layer },
	shade: Layer?,
	remnant: Layer?,
	twin: Layer?,
	busyUntil: number,
}

export type Spec = {
	at: Vector3, -- where the push-off's ray met the wall
	normal: Vector3, -- the wall's face
	from: Vector3, -- the body's middle (its root) at the push-off
	way: Vector3, -- the way the body leaves
	arrival: number, -- studs/s it was going when it met the wall
}
-- FOR THE STUDY HARNESS ONLY (nil in the game): one step's override, judged beside the untouched original.
export type Study = {
	untouched: boolean?, -- the artist's size, life and envelope, only turned onto the wall
	k: number?, -- times the artist's size
	life: number?, -- seconds
	start: number?, -- share of the full size it is born at
	spread: number?, -- times the artist's envelope
	bright: number?, -- times the artist's Brightness
	shade: boolean?,
	remnant: boolean?,
}

local folder: Folder? = nil
local rigs: { Rig } = {}
local nextRig = 1
local lastRig: Rig? = nil

-- The workspace folder every rig lives in, remade (with an empty pool) if something removed it.
local function home(): Folder
	local parent = folder
	if parent and parent.Parent ~= nil then
		return parent
	end
	local made = Instance.new("Folder")
	made.Name = "HT_WallPushFx"
	made.Parent = workspace
	folder = made
	rigs, nextRig, lastRig = {}, 1, nil
	return made
end

local function layerOf(emitter: ParticleEmitter, faint: boolean): Layer
	emitter.Enabled = false
	emitter.Rate = 0 -- only ever released by hand, so switching it on can never make it stream
	emitter.LockedToPart = false -- born on the wall and stays there
	return {
		emitter = emitter,
		size = emitter.Size.Keypoints,
		transparency = emitter.Transparency.Keypoints,
		life = emitter.Lifetime,
		bright = emitter.Brightness,
		count = math.max(1, math.round(tonumber(emitter:GetAttribute("EmitCount")) or 1)),
		faint = faint,
	}
end

local function newRig(parent: Folder): Rig
	local part = FxKit.hiddenPart("HT_WallRing", TINY, parent)
	local ringAt = FxKit.attach(part)
	ringAt.Name = "Ring"
	local remnantAt = FxKit.attach(part, REMNANT_AT)
	remnantAt.Name = "Remnant"
	local rig: Rig = { part = part, ring = {}, busyUntil = 0 }
	local copy = PackFx.copy("WallRing")
	if not copy then
		return rig
	end
	local emitters: { ParticleEmitter } = {}
	for _, item in copy:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			table.insert(emitters, item)
		end
	end
	-- a stable order: by name, then texture (the two "Transparenct Blast 5" share a name)
	table.sort(emitters, function(a: ParticleEmitter, b: ParticleEmitter): boolean
		if a.Name ~= b.Name then
			return a.Name < b.Name
		end
		return a.Texture < b.Texture
	end)
	-- the soft band is the brighter of the two "blast 5"; the other adds about 2 % light
	local band: ParticleEmitter? = nil
	for _, emitter in emitters do
		if
			emitter.Name:lower():find("blast 5", 1, true)
			and (band == nil or emitter.Brightness > (band :: ParticleEmitter).Brightness)
		then
			band = emitter
		end
	end
	local stroke: ParticleEmitter? = nil
	for _, emitter in emitters do
		if emitter.Name:lower() == "wind44" then
			stroke = emitter
		end
	end

	-- the shade and the remnant are cloned from the artist's untouched layers before anything changes them
	if band then
		local shade = band:Clone()
		shade.Name = "Shade"
		shade.LightEmission = 0 -- it darkens pale stone ...
		shade.LightInfluence = 0 -- ... the same in any light
		shade.Color = ColorSequence.new(SHADE_COLOUR)
		shade.Brightness = 1
		shade.ZOffset = -0.1 -- drawn first, so the white light adds over it
		shade.Parent = ringAt
		rig.shade = layerOf(shade, false)
	end
	if stroke then
		local function remnantOf(name: string, z: number): ParticleEmitter
			local made = (stroke :: ParticleEmitter):Clone()
			made.Name = name
			made.Orientation = Enum.ParticleOrientation.FacingCamera -- it stands facing the viewer
			made.Speed = NumberRange.new(0) -- it hangs where the ring was
			made.Drag = 0
			made.Acceleration = Vector3.zero
			made.RotSpeed = NumberRange.new(0)
			made.ZOffset = z -- with its gap off the wall, the sprite never cuts into it at a grazing view
			made.Lifetime = NumberRange.new(CFG.WallPushRemnantSeconds)
			made.Parent = remnantAt
			return made
		end
		rig.remnant = layerOf(remnantOf("Remnant", 1), false)
		local twin = remnantOf("RemnantTwin", 0.9)
		twin.LightEmission = 0 -- a soft grey edge on pale stone, barely there on a dark wall
		twin.LightInfluence = 0
		twin.Color = ColorSequence.new(TWIN_COLOUR)
		twin.Brightness = 1
		rig.twin = layerOf(twin, false)
	end
	for _, emitter in emitters do
		local name = emitter.Name:lower()
		local faint = name:find("drawn crescent", 1, true) ~= nil
			or (name:find("blast 5", 1, true) ~= nil and emitter ~= band)
		emitter.Parent = ringAt
		table.insert(rig.ring, layerOf(emitter, faint))
	end
	copy:Destroy()
	return rig
end

-- A free rig, round the pool in turn, making one if the pool is not full yet. Nil if every one is busy.
local function takeRig(now: number): Rig?
	local parent = home()
	if #rigs < RIGS then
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

-- The artist's size curve times `k`, its spread times `spread`, and (with `start`) its first key, a dot in the
-- artist's curve, set to that share of the full size so the first drawn frame is already open.
local function sized(
	keys: { NumberSequenceKeypoint },
	k: number,
	spread: number,
	start: number?
): NumberSequence
	local last = keys[#keys]
	local made = {}
	for index, key in keys do
		local value, envelope = key.Value * k, key.Envelope * k * spread
		if index == 1 and start then
			value = math.max(value, start * last.Value * k)
			envelope = math.max(envelope, start * last.Envelope * k * spread)
		end
		table.insert(made, NumberSequenceKeypoint.new(key.Time, value, envelope))
	end
	return NumberSequence.new(made)
end

-- The artist's fade, shown `show` as much (keys past 1 stay past 1, so the curve's shape is the artist's).
local function shown(keys: { NumberSequenceKeypoint }, show: number): NumberSequence
	local made = {}
	for _, key in keys do
		table.insert(
			made,
			NumberSequenceKeypoint.new(key.Time, 1 - (1 - key.Value) * show, key.Envelope)
		)
	end
	return NumberSequence.new(made)
end

local function probeParams(): RaycastParams
	local skip: { Instance } = CollectionService:GetTagged("HT_Combatant")
	table.insert(skip, home())
	for _, name in SKIP_FOLDERS do
		local found = workspace:FindFirstChild(name)
		if found then
			table.insert(skip, found)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = skip
	params.RespectCanCollide = true
	params.IgnoreWater = true
	return params
end

-- How far the open wall reaches from `from` along `dir`, up to `reach`.
local function room(from: Vector3, dir: Vector3, reach: number, params: RaycastParams): number
	local hit = workspace:Raycast(from, dir * reach, params)
	return if hit then (hit.Position - from).Magnitude else reach
end

--- THE WALL PUSH-OFF: the ring on the wall, its shade, and (if switched on) the remnant stroke.
function WallPushFx.play(spec: Spec, study: Study?)
	local test: Study = study or {}
	if CFG.WallPushRingOn < 0.5 and study == nil then
		return
	end
	if spec.normal.Magnitude < 0.5 then
		return
	end
	local n = spec.normal.Unit
	if math.abs(n.Y) > 0.95 then
		return -- not a wall
	end
	local params = probeParams()

	-- the wall point nearest the body, at the body's middle height; on a narrow pillar that point can fall past
	-- its edge, so it is checked against the same face and otherwise the ray's own hit is used
	local foot = spec.from - n * (spec.from - spec.at):Dot(n)
	local point = spec.at
	local check = workspace:Raycast(foot + n * 0.5, -n * 1.2, params)
	if check and check.Normal:Dot(n) > 0.9 then
		point = check.Position
	end
	local base = point + n * CFG.WallPushRingGap

	-- size and visibility from the arrival, over the window a push-off can happen in
	local gate = CombatConfig.Movement.RunSpeed * CombatConfig.Dash.PushFastShare
	local mult, show =
		MoveFxScale.ofSpeedBetween(CFG, gate, CFG.WallPushFullSpeed, spec.arrival or gate)
	local spread = test.spread or CFG.WallPushRingSpread
	local full = CFG.WallPushRingSize * mult
	local radius = full * (1 + 0.4 * spread) -- the largest stroke

	-- fitted so no floor, side wall or ceiling cuts it
	local across = n:Cross(Vector3.yAxis)
	local centre = base
	local fitScale = 1
	if across.Magnitude > 1e-3 then
		local t = across.Unit
		local u = t:Cross(n).Unit -- the wall's own up
		local fit = CFG.WallPushFit
		local upReach = radius + fit.Clear + fit.MaxLift
		local sideReach = radius + fit.Clear + fit.MaxShift
		local lift, shift, scale = WallRingFit.fit(
			radius,
			room(base, -u, upReach, params),
			room(base, u, upReach, params),
			room(base, -t, sideReach, params),
			room(base, t, sideReach, params),
			fit
		)
		centre = base + u * lift + t * shift
		fitScale = scale
	end
	full *= fitScale
	radius *= fitScale

	-- a camera pressed against the wall over the ring (the lock-on back-dash) would sit inside it: skip
	local camera = workspace.CurrentCamera
	if camera then
		local rel = camera.CFrame.Position - centre
		local off = rel:Dot(n)
		if math.abs(off) < CAMERA_NEAR and (rel - n * off).Magnitude < radius + 1 then
			return
		end
	end

	local now = os.clock()
	local rig = takeRig(now)
	if not rig or #rig.ring == 0 then
		return
	end
	lastRig = rig
	-- the plate's +Y on the wall's normal, so each flat particle (square to its +Y) lies in the wall's plane; +Z up it
	rig.part.CFrame = CFrame.lookAt(centre, centre + n) * CFrame.Angles(-math.pi / 2, 0, 0)

	local slow = FxKit.slowness()
	local untouched = test.untouched == true
	local k = test.k or (if untouched then 1 else full / rig.ring[1].size[#rig.ring[1].size].Value)
	local useSpread = if untouched then 1 else spread
	local start: number? = if untouched then nil else (test.start or CFG.WallPushRingStart)
	local life = test.life or CFG.WallPushRingSeconds
	local lifeRange = NumberRange.new(math.max(life - 0.02, 0.02), life + 0.02)
	local bright = test.bright or CFG.WallPushRingBright
	local ringShow = if untouched then 1 else show
	local low = FxKit.QUALITY < CFG.WallPushFaintBelow
	local longest = 0

	for _, layer in rig.ring do
		if low and layer.faint then
			continue
		end
		local emitter = layer.emitter
		emitter.Size = sized(layer.size, k, useSpread, start)
		emitter.Transparency = shown(layer.transparency, ringShow)
		emitter.Brightness = layer.bright * bright
		emitter.Lifetime = if untouched then layer.life else lifeRange
		emitter.TimeScale = 1 / slow
		emitter:Emit(if low then math.max(1, math.floor(layer.count / 2)) else layer.count)
		longest = math.max(longest, emitter.Lifetime.Max)
	end

	local shade = rig.shade
	local wantShade = if test.shade ~= nil then test.shade else CFG.WallPushShadeOn >= 0.5
	if shade and wantShade then
		-- the band's own fade, scaled to WallPushShadeOpacity at birth
		local birth = 1 - shade.transparency[1].Value
		local share = if birth > 1e-3 then CFG.WallPushShadeOpacity / birth else 0
		shade.emitter.Size = sized(shade.size, k * SHADE_GROWS, useSpread, start)
		shade.emitter.Transparency = shown(shade.transparency, share * ringShow)
		shade.emitter.Lifetime = if untouched then shade.life else lifeRange
		shade.emitter.TimeScale = 1 / slow
		shade.emitter:Emit(1)
	end

	local remnant, twin = rig.remnant, rig.twin
	local wantRemnant = if test.remnant ~= nil then test.remnant else CFG.WallPushRemnantOn >= 0.5
	if remnant and twin and wantRemnant then
		local size = CFG.WallPushRemnantSize * mult * fitScale
		local v = show
		-- hidden until 0.12 s, at the rim's strength by 0.15 s, held to 0.27 s, faint at 0.31 s, gone at 0.35 s
		local fade = FxKit.fade(
			0,
			1,
			0.34,
			1,
			0.43,
			1 - 0.55 * v,
			0.77,
			1 - 0.5 * v,
			0.89,
			1 - 0.22 * v,
			1,
			1
		)
		-- opens toward the side of the screen the body left to
		local turn = CFG.WallPushRemnantTurn + (if FxKit.sideOf(spec.way) > 0 then 180 else 0)
		local function release(layer: Layer, grows: number, opacity: number)
			local emitter = layer.emitter
			emitter.Size = FxKit.fade(0, size * grows, 1, size * grows * REMNANT_ENDS)
			emitter.Transparency = shown(fade.Keypoints, opacity)
			emitter.Rotation = NumberRange.new(turn)
			emitter.TimeScale = 1 / slow
			emitter:Emit(1)
		end
		remnant.emitter.Brightness = remnant.bright * bright
		release(remnant, 1, 1)
		release(twin, TWIN_GROWS, TWIN_OPACITY)
		longest = math.max(longest, CFG.WallPushRemnantSeconds)
	end
	rig.busyUntil = now + longest * slow + 0.05
end

--- FOR THE STUDY HARNESS: holds the last ring still (true) or lets it play on (false), for the frozen stills.
function WallPushFx.freeze(frozen: boolean)
	local rig = lastRig
	if not rig then
		return
	end
	for _, item in rig.part:GetDescendants() do
		if item:IsA("ParticleEmitter") then
			item.TimeScale = if frozen then 0 else 1 / FxKit.slowness()
		end
	end
end

--- Makes every rig ahead of the first push-off, so their textures are loading before they are needed (PackFx draws
--- the WallRing layers once at start-up as well).
function WallPushFx.preload()
	local parent = home()
	while #rigs < RIGS do
		table.insert(rigs, newRig(parent))
	end
	ContentProvider:PreloadAsync({ parent })
end

return WallPushFx
