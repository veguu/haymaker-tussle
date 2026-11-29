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
-- The patch roams by Core/RoamLight's rule, seeded by the map's Seq (a new path every map load; every client with the
-- same seed and server clock sees the same light). Reduced Motion: it roams at a third of the speed (Core/MapMotion).
-- PHONES (touch, no keyboard): the entry's `phone*` numbers (fewer shaft layers, fewer glints). What it costs:
-- HT_Beam's BeamAvgMs / BeamPeakMs on this client, each second.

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

-- A soft disc of `n` nested circles whose alphas stack to peak * (1 - r^2)^2 from the middle (r 0) to the rim (r 1).
-- Returns the circles and each one's own alpha, so a caller can fade the whole disc.
local function disc(
	parent: Instance,
	n: number,
	peak: number,
	colour: Color3
): ({ Frame }, { number })
	local function profile(r: number): number
		return peak * (1 - r * r) ^ 2
	end
	local frames, alphas = {}, {}
	for i = 1, n do
		local inner = profile((i - 0.5) / n)
		local outer = if i < n then profile((i + 0.5) / n) else 0
		local a = 1 - (1 - inner) / (1 - outer)
		local fr = Instance.new("Frame")
		fr.AnchorPoint = Vector2.new(0.5, 0.5)
		fr.Position = UDim2.fromScale(0.5, 0.5)
		fr.Size = UDim2.fromScale(i / n, i / n)
		fr.BackgroundColor3 = colour
		fr.BackgroundTransparency = 1 - a
		fr.BorderSizePixel = 0
		fr.ZIndex = n - i + 1
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(0.5, 0)
		corner.Parent = fr
		fr.Parent = parent
		table.insert(frames, fr)
		table.insert(alphas, a)
	end
	return frames, alphas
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
	local x0, z0 = RoamLight.at(cfg, seed, 0)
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
	disc(gui, pc.rings or 16, pc.peak or 0.5, colour)

	-- the light over it (lights the fighters in the patch too)
	local lc = cfg.light
	local holder: BasePart? = nil
	if lc and not (touch and lc.phone == false) then
		local h = ghost("Light", Vector3.one, CFrame.new(world(x0, lc.height or 60, z0)), folder)
		local spot = Instance.new("SpotLight")
		spot.Face = Enum.NormalId.Bottom
		spot.Angle = lc.angle or 110
		spot.Range = lc.range or 120
		spot.Brightness = lc.brightness or 8
		spot.Color = colour
		spot.Shadows = false
		spot.Parent = h
		holder = h
	end

	-- the lamp, the shaft and the halo
	local lampAt = world(cfg.lamp[1], cfg.lamp[2], cfg.lamp[3])
	local lamp = ghost("Lamp", Vector3.one, CFrame.new(lampAt), folder)
	local a0 = Instance.new("Attachment")
	a0.Parent = lamp
	local a1 = Instance.new("Attachment")
	a1.Parent = patch
	local sc = cfg.shaft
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
			b.FaceCamera = true
			b.Segments = 1
			b.LightEmission = 1
			b.LightInfluence = 0
			b.Color = ColorSequence.new(colour)
			local t = layer[3]
			b.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, t),
				NumberSequenceKeypoint.new(0.75, math.min(1, t + 0.04)),
				NumberSequenceKeypoint.new(1, math.min(1, t + 0.06)),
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
			local at = Instance.new("Attachment")
			at.Parent = lamp
			local e = Instance.new("ParticleEmitter")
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
	local clock, last = 0, nil :: number?
	local seg: RoamLight.Segment? = nil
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
		if not last then
			clock = t -- on the server's clock, so every client starting together sees the same light
		end
		clock = MapMotion.advance(clock, last, t, GuiService.ReducedMotionEnabled)
		local dt = if last then math.clamp(t - last, 0, 0.25) else 0
		last = t
		local s = seg
		if not s or clock < s.t0 or clock >= s.t0 + s.span then
			s = RoamLight.segment(cfg, seed, RoamLight.knotAt(cfg, seed, clock))
			seg = s
		end
		local x, z = RoamLight.eval(cfg, s :: RoamLight.Segment, clock)
		local centre = world(x, lift, z)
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
					local a = rng:NextNumber() * 2 * math.pi
					local q = reach * math.sqrt(rng:NextNumber())
					local gx, gz = x + math.cos(a) * q, z + math.sin(a) * q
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
		folder:Destroy()
	end

	return self :: Beam
end

return MapBeam
