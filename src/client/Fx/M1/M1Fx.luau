--!strict
-- M1Fx - the four kits' M1 effects (design/kits/m1_vfx_blueprint_v1.md): the swing of every M1 (hit or miss) and
-- the hit on contact, each kit in its own look, built only from library textures (Config/VfxLibrary).
--
-- Each kit's effects are DATA (Fx/M1/M1Boxer, Fx/Kits/KitM1Sets): lists of layers. This module turns a
-- list into emitters on a small invisible carrier welded to the body it belongs to, places each layer at its anchor,
-- emits each its count after its delay and removes the carrier when the longest layer is over. No code moves a
-- particle once it is emitted: speed, drag, curves and flipbooks do (the vault method, 63 VFX Creation/How Roblox VFX
-- Is Built - From 18 Tutorials).
--
-- Orientation facts, measured in Studio 2026-12-02 (blueprint section 4.3):
--   * a VelocityPerpendicular particle emitted from an attachment's Top lies flat in the plane square to the
--     attachment's up axis; the texture's image-up points along the attachment's LookVector at Rotation 0, and a
--     positive Rotation turns it clockwise as seen from the tip of the up axis;
--   * a camera-facing particle's positive Rotation turns it counter-clockwise on screen;
--   * a particle draws about twice its Size across;
--   * a VelocityParallel ("along") particle keeps the texture's sideways axis ACROSS its flight at Rotation 0: a
--     texture whose line runs across the image (Lib.LibLight) needs `rot = { 90 }` to lie along the flight, and then a
--     POSITIVE squash lengthens it. Without the turn it slides sideways like a shard (measured 2026-12-04). Each
--     streak texture has its own direction: test a new one with one particle before using it.

local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local M1Fx = {}

export type Seq = number | { { number } } -- a constant, or {{time, value}, ...}
export type Layer = {
	name: string,
	tex: any, -- a Config/VfxLibrary entry
	at: string, -- the anchor (see anchors below)
	orient: string?, -- "camera" (default), "flat", "along", "screen" (camera-facing, turned to a direction on screen)
	size: Seq,
	life: { number },
	count: number,
	colour: string, -- a palette role
	over: { Color3 }?, -- instead: these colours in turn over its life
	bright: number,
	emit: number?, -- LightEmission
	z: number?,
	transp: { { number } }?,
	speed: { number }?,
	drag: number?,
	accel: Vector3?,
	spread: { number }?,
	rot: { number }?,
	spin: { number }?, -- degrees a second; for a flat layer on an arc, multiplied by the arc's sweep sign
	squash: { { number } }?,
	delay: number?,
	turn: number?, -- extra in-plane turn of a flat layer, degrees clockwise seen from its up axis
	static: boolean?, -- a variant sheet: one random frame held, not an animation
	loop: number?, -- a looping emitter at this Rate (a windup lick), switched off by the caller
	hot: boolean?, -- its brightness rises with the charge
	finisher: boolean?, -- only on the finisher, dash and charged swings
	points: number?, -- arc anchors: this many points along the arc
	studs: boolean?, -- sizes and speeds in studs, not in the effect's unit (the arc's radius, the torso)
	world: boolean?, -- stays where it was emitted and does not ride the body (a hit marks the place it landed)
}
export type Kit = {
	palette: { [string]: Color3 },
	windup: { Layer },
	swing: { Layer },
	hit: { Layer },
	unitSwing: string, -- "arc" (the cut's radius) or "palm" (studs)
}

-- Every M1 clip and what it is. A body with no kit throws the shared hooks: those are the Boxer's look.
local CLIPS: { [string]: { kit: string, finisher: boolean?, charged: boolean?, arc: string?, arm: string? } } =
	{
		JabLeft = { kit = "Boxer" },
		JabRight = { kit = "Boxer" },
		BoxHookLeft = { kit = "Boxer" },
		BoxHook = { kit = "Boxer" },
		HookLeft = { kit = "Boxer" },
		HookRight = { kit = "Boxer" },
		StraightRight = { kit = "Boxer", finisher = true },
		BoxCharged = { kit = "Boxer", finisher = true, charged = true },
		BoxDash = { kit = "Boxer", finisher = true },
	}
-- The elemental kits' strings (Config/AnimClipsKitStyles, through Shared/ClipData so a live game doesn't load the
-- keyframes): `arm` is whatever lands, a fist or a foot.
do
	local KITS = {
		Inf = "Inferno",
		Frs = "Frost",
		Tmp = "Tempest",
		Trk = "Trickster",
		Bst = "Beast",
		Drg = "Dragon",
		Brz = "Bruiser",
	}
	for name, limb in require(game:GetService("ReplicatedStorage").Shared.ClipData).get().limbs do
		-- the string, the counter and the dash punch; the uppercut and the slam have effects of their own (FxController)
		local move = string.sub(name, 4)
		if move ~= "Up" and move ~= "Slam" then
			CLIPS[name] = {
				kit = KITS[string.sub(name, 1, 3)],
				arm = limb,
				finisher = if move == "Hit4" or move == "Dash" then true else nil,
			}
		end
	end
end
M1Fx.Clips = CLIPS

local FINISHER_SCALE = 1.25
local FINISHER_COUNT = 1.5
local SWING_END = 0.5 -- every swing particle is gone by this (the owner: "all the particles should dissappear together")
local HIT_END = 0.5
local HIT_FREEZE_SCALE = 0.15 -- the hit's particles move this fast through the hit-stop

--- The clip's entry with its Run twin's suffix taken off, or nil when the clip is not an M1.
function M1Fx.clipInfo(clip: string?): ({
	kit: string,
	finisher: boolean?,
	charged: boolean?,
	arc: string?,
	arm: string?,
}?, string?)
	if not clip then
		return nil, nil
	end
	local base = if string.sub(clip, -3) == "Run" then string.sub(clip, 1, -4) else clip
	return CLIPS[base], base
end

--- How a play is scaled: size, count and hot brightness, from the finisher flag and the charge share (blueprint 4.4).
function M1Fx.scaling(finisher: boolean?, charge: number?): (number, number, number)
	local c = math.clamp(charge or 0, 0, 1)
	local size = (if finisher then FINISHER_SCALE else 1) * (1 + 0.3 * c)
	local count = (if finisher then FINISHER_COUNT else 1) * (1 + 0.6 * c)
	local hot = 1 + 0.4 * c
	return size, count, hot
end

-- ---- building -------------------------------------------------------------------------------------------------

local function numberSeq(value: Seq, unit: number): NumberSequence
	if type(value) == "number" then
		return NumberSequence.new(value * unit)
	end
	local keys = {}
	for _, pair in value :: { { number } } do
		table.insert(
			keys,
			NumberSequenceKeypoint.new(pair[1], pair[2] * unit, (pair[3] or 0) * unit)
		)
	end
	return NumberSequence.new(keys)
end

local function plainSeq(list: { { number } }): NumberSequence
	local keys = {}
	for _, pair in list do
		table.insert(keys, NumberSequenceKeypoint.new(pair[1], pair[2]))
	end
	return NumberSequence.new(keys)
end

local ORIENT = {
	camera = Enum.ParticleOrientation.FacingCamera,
	screen = Enum.ParticleOrientation.FacingCamera,
	flat = Enum.ParticleOrientation.VelocityPerpendicular,
	along = Enum.ParticleOrientation.VelocityParallel,
}

local function flipbook(emitter: ParticleEmitter, tex: any)
	local cols, rows = tex.cols, tex.rows
	if cols * rows <= 1 then
		emitter.FlipbookLayout = Enum.ParticleFlipbookLayout.None
		return
	end
	if cols == rows and (cols == 2 or cols == 4 or cols == 8) then
		emitter.FlipbookLayout = if cols == 2
			then Enum.ParticleFlipbookLayout.Grid2x2
			elseif cols == 4 then Enum.ParticleFlipbookLayout.Grid4x4
			else Enum.ParticleFlipbookLayout.Grid8x8
	else
		emitter.FlipbookLayout = Enum.ParticleFlipbookLayout.Custom
		emitter.FlipbookSizeX = cols
		emitter.FlipbookSizeY = rows
	end
	emitter.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
end

--- One layer's emitter. `unit` multiplies every size; `hot` multiplies the brightness of the hot layers.
function M1Fx.emitter(
	layer: Layer,
	palette: { [string]: Color3 },
	unit: number,
	hot: number
): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = layer.name
	e.Enabled = false
	e.Rate = layer.loop or 0
	e.Texture = layer.tex.id
	flipbook(e, layer.tex)
	if layer.static then
		e.FlipbookMode = Enum.ParticleFlipbookMode.Loop
		e.FlipbookFramerate = NumberRange.new(0)
		e.FlipbookStartRandom = true
	end
	e.Size = numberSeq(layer.size, unit)
	e.Lifetime = NumberRange.new(layer.life[1], layer.life[2] or layer.life[1])
	e.Transparency = plainSeq(layer.transp or { { 0, 0 }, { 0.7, 0 }, { 1, 1 } })
	if layer.over then
		local keys = {}
		for i, colour in layer.over do
			table.insert(keys, ColorSequenceKeypoint.new((i - 1) / (#layer.over - 1), colour))
		end
		e.Color = ColorSequence.new(keys)
	else
		e.Color = ColorSequence.new(palette[layer.colour] or Color3.new(1, 1, 1))
	end
	e.Brightness = layer.bright * (if layer.hot then hot else 1)
	e.LightEmission = layer.emit or 1
	e.LightInfluence = 0
	e.ZOffset = layer.z or 0
	e.Orientation = ORIENT[layer.orient or "camera"]
	e.EmissionDirection = Enum.NormalId.Top
	local speed = layer.speed or (if layer.orient == "flat" then { 0.001 } else { 0 })
	e.Speed = NumberRange.new(speed[1] * unit, (speed[2] or speed[1]) * unit)
	e.Drag = layer.drag or 0
	e.Acceleration = (layer.accel or Vector3.zero) * unit
	local spread = layer.spread or { 0, 0 }
	e.SpreadAngle = Vector2.new(spread[1], spread[2] or spread[1])
	local rot = layer.rot or { 0 }
	e.Rotation = NumberRange.new(rot[1], rot[2] or rot[1])
	local spin = layer.spin or { 0 }
	e.RotSpeed = NumberRange.new(spin[1], spin[2] or spin[1])
	if layer.squash then
		e.Squash = plainSeq(layer.squash)
	end
	-- A launched body flies off at once (seen in Studio 2026-12-03: the whole hit rode away on the victim's chest), so a
	-- `world` layer is left behind at the contact.
	e.LockedToPart = not layer.world
	e:SetAttribute("EmitCount", layer.count)
	return e
end

-- ---- placing --------------------------------------------------------------------------------------------------

--- `v` turned `degrees` about the unit `axis` (right-hand rule).
function M1Fx.turnAbout(v: Vector3, axis: Vector3, degrees: number): Vector3
	local a = math.rad(degrees)
	return v * math.cos(a) + axis:Cross(v) * math.sin(a) + axis * axis:Dot(v) * (1 - math.cos(a))
end

--- A frame whose up axis is `up` and whose look is `look` (made square to `up`).
function M1Fx.frame(position: Vector3, up: Vector3, look: Vector3): CFrame
	local u = up.Unit
	local l = look - u * look:Dot(u)
	if l.Magnitude < 1e-4 then
		l = if math.abs(u.Y) < 0.9 then Vector3.yAxis - u * u.Y else Vector3.zAxis - u * u.Z
	end
	l = l.Unit
	local right = l:Cross(u)
	return CFrame.fromMatrix(position, right, u, -l)
end

--- The on-screen angle (degrees, counter-clockwise, the camera-facing particle's Rotation) of the world direction
--- `way` drawn from `point`.
function M1Fx.screenAngle(point: Vector3, way: Vector3): number
	local camera = Workspace.CurrentCamera
	if not camera then
		return 0
	end
	local a = camera:WorldToViewportPoint(point)
	local b = camera:WorldToViewportPoint(point + way.Unit)
	local dx, dy = b.X - a.X, b.Y - a.Y
	if math.abs(dx) + math.abs(dy) < 1e-3 then
		return 0
	end
	return math.deg(math.atan2(-dy, dx))
end

-- An invisible carrier welded to `body`, so LockedToPart particles ride that body.
local function carrierOn(body: BasePart, name: string): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = Vector3.new(0.2, 0.2, 0.2)
	part.Transparency = 1
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Massless = true
	part.Anchored = false
	part.CastShadow = false
	part.CFrame = body.CFrame
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = body
	weld.Part1 = part
	weld.Parent = part
	local folder = Workspace:FindFirstChild("HT_Fx")
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "HT_Fx"
		folder.Parent = Workspace
	end
	part.Parent = folder
	return part
end

-- ---- reusing ----------------------------------------------------------------------------------------------------

-- The swing and the hit of an M1 are played more than anything else in a fight, always from the same few layer lists, so
-- their carriers are kept and used again (opts.pooled). A carrier is one use's until its longest layer is over; a busy one
-- is never taken, another is made. The same emitters, set the same way: only the making is saved.
type Slot = { attachment: Attachment, emitter: ParticleEmitter }
type Rig = {
	carrier: Part,
	weld: WeldConstraint,
	slots: { [number]: Slot },
	busy: boolean,
	use: number,
}
local rigs: { [any]: { Rig } } = {}
local loops: { [any]: boolean } = {} -- whether a layer list has a looping emitter: its caller switches it off, so it is never reused
local function hasLoop(layers: { Layer }): boolean
	if loops[layers] == nil then
		loops[layers] = false
		for _, layer in layers do
			if layer.loop then
				loops[layers] = true
			end
		end
	end
	return loops[layers]
end
local PARK = CFrame.new(0, -400, 0)
local FAR = 220 -- studs from the camera: past this an M1's effects are a speck

local function takeRig(layers: { Layer }, body: BasePart, name: string): Rig
	local list = rigs[layers]
	if not list then
		list = {}
		rigs[layers] = list
	end
	for index = #list, 1, -1 do
		local rig = list[index]
		if not rig.carrier.Parent then
			table.remove(list, index) -- it went with the body it was on
		elseif not rig.busy then
			rig.busy = true
			rig.use += 1
			rig.weld.Enabled = false
			rig.carrier.CFrame = body.CFrame
			rig.carrier.Anchored = false
			rig.weld.Part0 = body
			rig.weld.Enabled = true
			return rig
		end
	end
	local carrier = carrierOn(body, name)
	local rig: Rig = {
		carrier = carrier,
		weld = carrier:FindFirstChildOfClass("WeldConstraint") :: WeldConstraint,
		slots = {},
		busy = true,
		use = 1,
	}
	table.insert(list, rig)
	return rig
end

local function freeRig(rig: Rig, after: number)
	local use = rig.use
	task.delay(after, function()
		if rig.use == use and rig.carrier.Parent then
			rig.carrier.Anchored = true
			rig.weld.Enabled = false
			rig.weld.Part0 = nil
			rig.carrier.CFrame = PARK
			rig.busy = false
		end
	end)
end

-- Everything about a layer's emitter that changes from one play to the next (M1Fx.emitter sets the same).
local function dress(e: ParticleEmitter, layer: Layer, unit: number, hot: number)
	e:Clear()
	e.TimeScale = 1
	e.Size = numberSeq(layer.size, unit)
	e.Lifetime = NumberRange.new(layer.life[1], layer.life[2] or layer.life[1])
	e.Brightness = layer.bright * (if layer.hot then hot else 1)
	local speed = layer.speed or (if layer.orient == "flat" then { 0.001 } else { 0 })
	e.Speed = NumberRange.new(speed[1] * unit, (speed[2] or speed[1]) * unit)
	e.Acceleration = (layer.accel or Vector3.zero) * unit
	local rot = layer.rot or { 0 }
	e.Rotation = NumberRange.new(rot[1], rot[2] or rot[1])
	local spin = layer.spin or { 0 }
	e.RotSpeed = NumberRange.new(spin[1], spin[2] or spin[1])
end

export type Anchor = { cframe: CFrame, ways: { CFrame }? } -- world frames; `ways` for multi-point anchors

--- Plays `layers` on a carrier welded to `body`. `anchors` maps each layer's `at` to world frames (layers whose
--- anchor is missing are skipped). Returns the carrier's emitters so a caller can freeze or stop them.
function M1Fx.play(
	body: BasePart,
	layers: { Layer },
	palette: { [string]: Color3 },
	anchors: { [string]: Anchor },
	opts: {
		unit: number,
		scale: number,
		countScale: number,
		hot: number,
		finisher: boolean?,
		spinSign: number?,
		screenWays: { [string]: Vector3 }?,
		ending: number,
		name: string,
		quality: number?, -- FxKit.QUALITY: the share of the bigger counts this screen plays
		pooled: boolean?, -- `layers` is one of the kits' own lists, with nothing looping: its carrier is used again
	}
): { ParticleEmitter }
	if opts.pooled then
		local camera = Workspace.CurrentCamera
		if camera and (camera.CFrame.Position - body.Position).Magnitude > FAR then
			return {}
		end
	end
	local rig = if opts.pooled and not hasLoop(layers)
		then takeRig(layers, body, opts.name)
		else nil
	local use = if rig then rig.use else 0
	local carrier = if rig then rig.carrier else carrierOn(body, opts.name)
	local emitters: { ParticleEmitter } = {}
	local longest = 0
	for order, layer in layers do
		if layer.finisher and not opts.finisher then
			continue
		end
		local anchor = anchors[layer.at]
		if not anchor then
			continue
		end
		local frames = anchor.ways or { anchor.cframe }
		local count = math.max(1, math.floor(layer.count * opts.countScale / #frames + 0.5))
		if count > 3 then
			count = math.max(3, math.floor(count * (opts.quality or 1) + 0.5)) -- fewer on a phone, as every effect
		end
		for point, world in frames do
			local turn = layer.turn or 0
			local placed = world
			if turn ~= 0 then
				-- clockwise seen from the up axis = a negative turn about it
				placed = world * CFrame.Angles(0, -math.rad(turn), 0)
			end
			local unit = (if layer.studs then 1 else opts.unit) * opts.scale
			local slot = if rig then rig.slots[order * 64 + point] else nil
			local attachment: Attachment
			local e: ParticleEmitter
			if slot then
				attachment, e = slot.attachment, slot.emitter
				attachment.CFrame = body.CFrame:ToObjectSpace(placed)
				dress(e, layer, unit, opts.hot)
			else
				attachment = Instance.new("Attachment")
				attachment.CFrame = body.CFrame:ToObjectSpace(placed)
				attachment.Parent = carrier
				e = M1Fx.emitter(layer, palette, unit, opts.hot)
				if rig then
					rig.slots[order * 64 + point] = { attachment = attachment, emitter = e }
				end
			end
			if layer.spin and opts.spinSign and layer.orient == "flat" then
				e.RotSpeed = NumberRange.new(
					layer.spin[1] * opts.spinSign,
					(layer.spin[2] or layer.spin[1]) * opts.spinSign
				)
			end
			if layer.orient == "screen" and opts.screenWays then
				local way = opts.screenWays[layer.name] or opts.screenWays.default
				if way then
					local angle = M1Fx.screenAngle(placed.Position, way)
						+ (layer.rot and layer.rot[1] or 0)
					e.Rotation = NumberRange.new(angle)
				end
			end
			-- every particle ends with the effect (the owner: no stragglers)
			local life = e.Lifetime
			local delay = layer.delay or 0
			local cap = math.max(0.02, opts.ending - delay)
			e.Lifetime = NumberRange.new(math.min(life.Min, cap), math.min(life.Max, cap))
			e.Parent = attachment
			table.insert(emitters, e)
			longest = math.max(longest, delay + e.Lifetime.Max)
			if layer.loop then
				e.Enabled = true
			elseif delay > 0 then
				task.delay(delay, function()
					if e.Parent and (not rig or rig.use == use) then
						e:Emit(count)
					end
				end)
			else
				e:Emit(count)
			end
		end
	end
	-- STUDIO ONLY: the review (blueprint 9.2) holds the effect on screen while it is photographed frozen.
	if not (RunService:IsStudio() and Workspace:GetAttribute("HT_FxHold") == true) then
		if rig then
			freeRig(rig, longest + 0.15)
		else
			Debris:AddItem(carrier, longest + 0.15)
		end
	end
	return emitters
end

--- Freezes `emitters` (TimeScale) for `seconds`, then lets them run on: the hit's particles stop with the body
--- through the hit-stop (the fancyslash technique, blueprint 4.5).
function M1Fx.freeze(emitters: { ParticleEmitter }, seconds: number)
	if seconds <= 0 then
		return
	end
	for _, e in emitters do
		e.TimeScale = HIT_FREEZE_SCALE
	end
	task.delay(seconds, function()
		for _, e in emitters do
			-- only our own slow-down is undone (anything else that changed it, such as the Studio review's
			-- freeze, is left alone)
			if e.Parent and e.TimeScale == HIT_FREEZE_SCALE then
				e.TimeScale = 1
			end
		end
	end)
end

M1Fx.SWING_END = SWING_END
M1Fx.HIT_END = HIT_END

return M1Fx
