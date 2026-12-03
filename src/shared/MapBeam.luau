--!strict
-- MapBeam - Map 3's LIGHTHOUSE LIGHT on THIS client (owner 2026-11-28/29: "a huge lighthouse shining the arena and
-- showing its flash onto the arena"; "make it so the lighthouse makes it so moves around teh arena randomly"; "light
-- from light tower will light up the arena HUGELY"), from the map's `beam` entry (Config/MapEnvironments). Shared/
-- MapExtras makes one and steps it each frame. Cosmetic only: nothing here collides, is queried or touched, nothing is
-- sent anywhere, and a missing piece is skipped, never an error.
--
-- What it makes (in a client-only folder HT_Beam under the map, gone with it):
--   * the PATCH: a big soft disc of light on the floor (a SurfaceGui of nested circles on a flat ghost part: no
--     texture, no upload) and a SpotLight above it (lights the floor AND the fighters in it; Range at most 120);
--   * the SHAFT: a few camera-facing Beams from the lantern to the patch, additive (LightEmission 1), widest on the
--     floor (left out when the entry has none);
--   * life D (harbour_life.py piece D): the lantern's HALO, a billboard of the same soft disc at the lamp, brighter as
--     the beam turns toward this player's camera (Core/RoamLight.glow); and GLINTS on the ice the patch crosses: one
--     emitter whose attachment hops to a random ice cell under the patch (Config/<glint.mask>, Core/RoamLight.isIce).
-- The patch roams by Core/RoamLight's steady glide (one speed, eased turns: the owner's "smooth conisistently"), seeded
-- by the map's Seq (a new path every map load; clients that start together walk together), walked at a fixed step and
-- drawn between two steps so it is smooth at any frame rate. Reduced Motion: it roams at a third of the speed.
-- FOCUS (the entry's `beam.focus`, owner 2026-11-29 map3s-3a: "hold on 1-2 people for a couple seconds"): the fighters
-- (every HT_Combatant, by name so every client sorts them alike) are read twice a second, their positions each step;
-- Core/RoamLight picks one now and then, holds on them, and the patch (and its spotlight) tightens and brightens by
-- the entry's `scale` / `bright` while it does (a held pair: wide enough for both).
-- PHONES (touch, no keyboard): the entry's `phone*` numbers (fewer shaft layers, fewer glints, no spotlight: the
-- disc alone, bigger and brighter). The same disc-only look at the lowest graphics setting. What it costs:
-- HT_Beam's BeamAvgMs / BeamPeakMs on this client, each second.

local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")

local MapMotion = require(script.Parent.Core.MapMotion)
local RoamLight = require(script.Parent.Core.RoamLight)

local MapBeam = {}

export type Beam = {
	step: (self: Beam, t: number) -> (),
	destroy: (self: Beam) -> (),
}

local function rgb(c: { number }?, fallback: Color3): Color3
	return if c then Color3.fromRGB(c[1], c[2], c[3]) else fallback
end

local function ghost(name: string, size: Vector3, cf: CFrame, parent: Instance): BasePart
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Transparency = 1
	p.Size = size
	p.CFrame = cf
	p.Parent = parent
	return p
end

-- Each ring's own alpha for a soft disc of `n` nested circles whose alphas stack to peak * (1 - r^2)^2 from the middle
-- (r 0) to the rim (r 1).
local function ringAlphas(n: number, peak: number): { number }
	local function profile(r: number): number
		return peak * (1 - r * r) ^ 2
	end
	local alphas = {}
	for i = 1, n do
		local inner = profile((i - 0.5) / n)
		local outer = if i < n then profile((i + 0.5) / n) else 0
		table.insert(alphas, 1 - (1 - inner) / (1 - outer))
	end
	return alphas
end

-- A soft disc (see ringAlphas). Returns the circles and each one's own alpha, so a caller can fade the whole disc.
local function disc(
	parent: Instance,
	n: number,
	peak: number,
	colour: Color3
): ({ Frame }, { number })
	local frames, alphas = {}, ringAlphas(n, peak)
	for i = 1, n do
		local fr = Instance.new("Frame")
		fr.AnchorPoint = Vector2.new(0.5, 0.5)
		fr.Position = UDim2.fromScale(0.5, 0.5)
		fr.Size = UDim2.fromScale(i / n, i / n)
		fr.BackgroundColor3 = colour
		fr.BackgroundTransparency = 1 - alphas[i]
		fr.BorderSizePixel = 0
		fr.ZIndex = n - i + 1
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(0.5, 0)
		corner.Parent = fr
		fr.Parent = parent
		table.insert(frames, fr)
	end
	return frames, alphas
end

-- the player's graphics slider (1..10), nil on Automatic or where it can't be read (EnvironmentKit's way)
local function savedQuality(): number?
	local ok, v = pcall(function()
		return (UserSettings():GetService("UserGameSettings") :: any).SavedQualityLevel
	end)
	if not ok or typeof(v) ~= "EnumItem" or v == Enum.SavedQualitySetting.Automatic then
		return nil
	end
	return (v :: EnumItem).Value
end

--- The light for `model` (the live map, pivoted on the arena's centre) from its entry, or nil when it has none.
function MapBeam.new(model: Model, entry: any, touch: boolean): Beam?
	local cfg = entry and entry.beam
	if not cfg or #RoamLight.problems(cfg) > 0 or type(cfg.lamp) ~= "table" then
		return nil
	end
	local pivot = model:GetPivot()
	local function world(x: number, y: number, z: number): Vector3
		return pivot:PointToWorldSpace(Vector3.new(x, y, z))
	end
	local colour = rgb(cfg.colour, Color3.fromRGB(255, 222, 150))
	local seed = tonumber(model:GetAttribute("Seq")) or 0
	local folder = Instance.new("Folder")
	folder.Name = "HT_Beam"

	-- the patch on the floor
	local pc = cfg.patch or {}
	local radius = pc.radius or 45
	local lift = pc.lift or 0.15
	local x0, z0 = RoamLight.spot(cfg, seed, 0) -- moved onto its walk at the first step
	local patch = ghost(
		"Patch",
		Vector3.new(2 * radius, 0.05, 2 * radius),
		CFrame.new(world(x0, lift, z0)),
		folder
	)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Top
	gui.LightInfluence = 0
	gui.Brightness = pc.brightness or 1.6
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = pc.pixelsPerStud or 3
	gui.Parent = patch
	local rings = pc.rings or 32
	local discFrames = disc(gui, rings, pc.peak or 0.5, colour)

	-- the light over it (lights the floor round it and the fighters in it). Not made on phones (`phone` false); where
	-- the player's graphics slider is below `minSlider` it is switched off and the disc grows brighter instead
	-- (`patch.noLight`): Roblox's lowest-quality lighting moved it in blocks that lagged and popped (map3s-2, measured
	-- at Studio's Level01; clean at Level03 and up). Rechecked whenever the slider moves.
	local lc = cfg.light
	local holder: BasePart? = nil
	local spot: SpotLight? = nil
	if lc and not (touch and lc.phone == false) then
		local h = ghost("Light", Vector3.one, CFrame.new(world(x0, lc.height or 60, z0)), folder)
		local s = Instance.new("SpotLight")
		s.Face = Enum.NormalId.Bottom
		s.Angle = lc.angle or 110
		s.Range = lc.range or 120
		s.Brightness = lc.brightness or 8
		s.Color = colour
		s.Shadows = false
		s.Parent = h
		holder, spot = h, s
	end
	local lit: boolean? = nil
	local baseR, baseB, focusSeen = radius, pc.brightness or 1.6, -1
	local function style()
		local on = RoamLight.useLight(lc, savedQuality(), touch)
		if on == lit then
			return
		end
		lit = on
		local nl = pc.noLight or {}
		local r = if on then radius else (nl.radius or radius)
		patch.Size = Vector3.new(2 * r, 0.05, 2 * r)
		gui.Brightness = if on
			then (pc.brightness or 1.6)
			else (nl.brightness or pc.brightness or 1.6)
		baseR, baseB, focusSeen = r, gui.Brightness, -1
		local alphas =
			ringAlphas(rings, if on then (pc.peak or 0.5) else (nl.peak or pc.peak or 0.5))
		for i, fr in discFrames do
			fr.BackgroundTransparency = 1 - alphas[i]
		end
		if spot then
			spot.Enabled = on
		end
	end
	style()
	local sliderWatch: RBXScriptConnection? = nil
	pcall(function()
		sliderWatch = (UserSettings():GetService("UserGameSettings") :: any)
			:GetPropertyChangedSignal("SavedQualityLevel")
			:Connect(style)
	end)

	-- the lamp, the shaft and the halo
	local lampAt = world(cfg.lamp[1], cfg.lamp[2], cfg.lamp[3])
	local lamp = ghost("Lamp", Vector3.one, CFrame.new(lampAt), folder)
	local a0 = Instance.new("Attachment")
	a0.Parent = lamp
	local a1 = Instance.new("Attachment")
	a1.Parent = patch
	local sc = cfg.shaft
	local shafts: { { beam: any, share: number } } = {} -- (their floor ends follow the patch's size on a fighter; `Beam` here is this module's type)
	if sc and sc.layers then
		local keep = if touch then (sc.phoneLayers or #sc.layers) else #sc.layers
		for i, layer in sc.layers do
			if i > keep then
				break
			end
			-- { width at the lamp, width on the floor as a share of the patch's radius, transparency }
			local b = Instance.new("Beam")
			b.Attachment0 = a0
			b.Attachment1 = a1
			b.Width0 = layer[1]
			b.Width1 = layer[2] * radius
			table.insert(shafts, { beam = b, share = layer[2] })
			b.FaceCamera = true
			b.Segments = 1
			b.LightEmission = 1
			b.LightInfluence = 0
			b.Color = ColorSequence.new(colour)
			-- even down the length, then gone right where it meets the patch: a ribbon that ended at full strength
			-- showed a hard line in the air across the patch (map3s-2 mock)
			local t = layer[3]
			b.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, t),
				NumberSequenceKeypoint.new(0.9, math.min(1, t + 0.03)),
				NumberSequenceKeypoint.new(0.97, t + (1 - t) * 0.6),
				NumberSequenceKeypoint.new(1, 1),
			})
			b.Parent = lamp
		end
	end
	local gc = cfg.glow
	local halo: BillboardGui? = nil
	local haloFrames: { Frame }, haloAlphas: { number } = {}, {}
	if gc then
		local bb = Instance.new("BillboardGui")
		bb.Size = UDim2.fromScale(gc.size or 34, gc.size or 34)
		bb.LightInfluence = 0
		bb.Brightness = gc.brightness or 2
		bb.Parent = lamp
		haloFrames, haloAlphas = disc(bb, gc.rings or 10, gc.peak or 0.8, rgb(gc.colour, colour))
		halo = bb
	end

	-- glints on the ice under the patch
	local ic = cfg.glint
	local mask: RoamLight.Mask? = nil
	local emitter: ParticleEmitter? = nil
	local spark: Attachment? = nil
	if ic and type(ic.mask) == "string" then
		local module = script.Parent.Config:FindFirstChild(ic.mask)
		local ok, m = pcall(function()
			return if module and module:IsA("ModuleScript") then require(module) :: any else nil
		end)
		if ok and m then
			mask = m
			-- on the patch, the sparks locked to it: made where they were and left behind as it moved on, they read as
			-- parts of the light lagging (owner 2026-11-29, map3s-3a: "like it lags behind")
			local at = Instance.new("Attachment")
			at.Parent = patch
			local e = Instance.new("ParticleEmitter")
			e.LockedToPart = true
			e.Rate = 0
			e.Lifetime = NumberRange.new(ic.lifetime or 0.45)
			e.Speed = NumberRange.new(0)
			e.Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0),
				NumberSequenceKeypoint.new(0.35, ic.size or 1.4),
				NumberSequenceKeypoint.new(1, 0),
			})
			e.Rotation = NumberRange.new(0, 360)
			e.RotSpeed = NumberRange.new(-90, 90)
			e.LightEmission = 1
			e.LightInfluence = 0
			e.Brightness = ic.brightness or 2
			e.Color = ColorSequence.new(rgb(ic.colour, Color3.fromRGB(236, 248, 255)))
			e.ZOffset = 0.5
			e.Parent = at
			emitter, spark = e, at
		end
	end
	folder.Parent = model

	local rng = Random.new(seed)
	local fo = cfg.focus
	local fighters: { RoamLight.Fighter } = {}
	local roots: { { id: string, part: BasePart } } = {}
	local rootsAt = -1
	local function readFighters(t: number): { RoamLight.Fighter }?
		if not fo then
			return nil
		end
		if t - rootsAt >= 0.5 then
			rootsAt = t
			table.clear(roots)
			for _, m in CollectionService:GetTagged("HT_Combatant") do
				local r = if m:IsA("Model")
					then (m.PrimaryPart or m:FindFirstChild("HumanoidRootPart"))
					else nil
				if r and r:IsA("BasePart") then
					table.insert(roots, { id = m.Name, part = r })
				end
			end
			table.sort(roots, function(a, b): boolean
				return a.id < b.id
			end)
		end
		table.clear(fighters)
		for _, r in roots do
			if r.part.Parent then
				local q = pivot:PointToObjectSpace(r.part.Position)
				table.insert(fighters, { id = r.id, x = q.X, z = q.Z })
			end
		end
		return fighters
	end
	local clock, last = 0, nil :: number?
	-- the walk: `cur` is the last fixed step at or before the clock, `nxt` the one after; drawn between them
	local cur: RoamLight.Walk? = nil
	local nxt: RoamLight.Walk? = nil
	local glintDue = 0
	local lastGlow = -1
	local moveParts: { BasePart } = { patch }
	local moveFrames: { CFrame } = { patch.CFrame }
	if holder then
		table.insert(moveParts, holder)
		table.insert(moveFrames, holder.CFrame)
	end
	local spent, peak, count, reportAt = 0, 0, 0, 0
	local self = {} :: any

	function self.step(_self: Beam, t: number)
		local began = os.clock()
		-- the clock starts on the server's time (clients starting together walk together) and then runs on this
		-- machine's own steady timer, so the server clock's small corrections never jolt the light
		if not last then
			clock = t
		end
		clock = MapMotion.advance(clock, last, began, GuiService.ReducedMotionEnabled)
		local dt = if last then math.clamp(began - (last :: number), 0, 0.25) else 0
		last = began
		local step = RoamLight.STEP
		if not (cur and nxt) then
			-- start on the 30 s grid before now and walk up to it (at most 900 steps, once)
			local w =
				RoamLight.start(cfg, seed, math.floor(clock / RoamLight.GRID) * RoamLight.GRID)
			local n = RoamLight.advance(cfg, seed, w, step)
			while n.t <= clock do
				w, n = n, RoamLight.advance(cfg, seed, n, step)
			end
			cur, nxt = w, n
		end
		local a, b = cur :: RoamLight.Walk, nxt :: RoamLight.Walk
		local seen = if b.t <= clock then readFighters(clock) else nil
		while b.t <= clock do
			a, b = b, RoamLight.advance(cfg, seed, b, step, seen)
		end
		cur, nxt = a, b
		local u = math.clamp((clock - a.t) / step, 0, 1)
		local x, z = RoamLight.place(cfg, a, b, u)
		local centre = world(x, lift, z)
		-- on a fighter: the patch tightens and brightens (a held pair: wide enough for both)
		if fo and (fo.scale or fo.bright or fo.pair) then
			local f, sep = RoamLight.focusAt(a, b, u)
			if math.abs(f - focusSeen) > 0.01 then
				focusSeen = f
				local k = 1 + ((fo.scale or 1) - 1) * f
				if sep > 0 then
					k = math.max(k, 1 + ((sep + 12) / baseR - 1) * f)
				end
				patch.Size = Vector3.new(2 * baseR * k, 0.05, 2 * baseR * k)
				-- the shaft's floor end with it: wider than a tightened patch it showed a flat edge on the snow
				for _, sh in shafts do
					sh.beam.Width1 = sh.share * radius * k
				end
				local bk = 1 + ((fo.bright or 1) - 1) * f
				gui.Brightness = baseB * bk
				if spot then
					spot.Brightness = (lc.brightness or 8) * bk
				end
			end
		end
		moveFrames[1] = CFrame.new(centre)
		if holder then
			moveFrames[2] = CFrame.new(world(x, (lc :: any).height or 60, z))
		end
		workspace:BulkMoveTo(moveParts, moveFrames, Enum.BulkMoveMode.FireCFrameChanged)

		-- the halo: brighter as the beam points at this camera
		local camera = workspace.CurrentCamera
		if halo and camera then
			local toPatch = (centre - lampAt).Unit
			local toCam = (camera.CFrame.Position - lampAt).Unit
			local angle = math.deg(math.acos(math.clamp(toPatch:Dot(toCam), -1, 1)))
			local g = RoamLight.glow(angle, gc.wide or 12, gc.power or 2)
			local k = (gc.low or 0.12) + ((gc.high or 0.87) - (gc.low or 0.12)) * g
			if math.abs(k - lastGlow) > 0.01 then
				lastGlow = k
				for i, fr in haloFrames do
					fr.BackgroundTransparency = 1 - haloAlphas[i] * k
				end
				local size = (gc.size or 34) * (0.85 + 0.3 * g)
				halo.Size = UDim2.fromScale(size, size)
			end
		end

		-- glints: a few a second, each on an ice cell under the patch
		if emitter and spark and mask then
			glintDue += dt * (if touch then (ic.phoneRate or ic.rate or 6) else (ic.rate or 6))
			local reach = ic.radius or 22
			while glintDue >= 1 do
				glintDue -= 1
				for _ = 1, 6 do
					local angle = rng:NextNumber() * 2 * math.pi
					local q = reach * math.sqrt(rng:NextNumber())
					local gx, gz = x + math.cos(angle) * q, z + math.sin(angle) * q
					if RoamLight.isIce(mask, gx, gz) then
						spark.WorldPosition = world(gx, 0.3, gz)
						emitter:Emit(1)
						break
					end
				end
			end
		end

		local took = os.clock() - began
		spent += took
		peak = math.max(peak, took)
		count += 1
		if t >= reportAt then
			reportAt = t + 1
			folder:SetAttribute("BeamAvgMs", math.floor(spent / count * 1e5) / 100)
			folder:SetAttribute("BeamPeakMs", math.floor(peak * 1e5) / 100)
			spent, peak, count = 0, 0, 0
		end
	end

	function self.destroy(_self: Beam)
		if sliderWatch then
			sliderWatch:Disconnect()
			sliderWatch = nil
		end
		folder:Destroy()
	end

	return self :: Beam
end

return MapBeam
