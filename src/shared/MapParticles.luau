--!strict
-- MapParticles - MAP 3's PARTICLES on THIS client, piece 3b (owner 2026-11-28, The Frozen Harbour: every piece approved
-- in his Blender preview, design/maps/suite/harbour_life.py A, B, C, K, M), steered by Core/MapParticles' rules from the
-- map's `life.particles` entry (Config/MapEnvironments). Made and stepped by Shared/MapLife inside its one loop; the
-- sparkles' parts go into its one BulkMoveTo. Cosmetic only: nothing here collides, is queried or touched, and nothing
-- is sent anywhere; a missing piece is skipped, never an error.
--
-- What the map's model holds (built in Studio by design/maps/suite/studio_harbour_particles.py), under HT_Life:
--   Snow       a box part over the arena and round it, from the floor up: its emitters Flakes_<n> (HT_Rate: their flakes
--              a second) - A, the falling snow
--   Spindrift  a thin box part over the whole floor: its emitter Streaks (HT_Rate: the streaks a second in a full gust) - B
--   (Map 4's Fx also holds Sparks_<nn> attachments, emitter Sparks: only paced here, like its smoke)
--   Fx         an anchor part: Cornice_<island>_<gust>_<k> attachments (emitter Cornice, HT_At: the second in the gust
--              cycle its puff blows off the island's lip) - B; Smoke_<nn> attachments (emitter Smoke) - C, steered by
--              Shared/MapLife (phones keep the nearest few), only paced here
--   FallSparkle  Sparkle_<k> parts (emitter Glint, locked to the part): moved down the frozen fall on the preview's own
--              keyed paths (Config/HarbourParticles) - K
-- and, made here on this client: a Breath emitter at the heads of the fighters nearest the camera - M.
-- The snow and the spindrift are FIXED fields over the map, there from the first frame and thick near the ground (owner
-- 2026-11-29: "the snow shouldn't only render where you move and see ... it should already be scattered around the map
-- and it should also be towards the ground more": my first build's box followed the camera from 150 up).
--
-- PHONES (touch, no keyboard): fewer flakes and streaks (`snow.phone`, `streaks.phone`), no cornice puffs, `fall.phone`
-- sparkles, `breath.phone` fighters breathing. At graphics 1 Roblox draws only a few dozen flakes in view whatever the
-- rate, the emitters or the field's size (measured, map3s-3b): a light snowfall there. Reduced Motion: every emitter's
-- TimeScale at a third (Core/MapMotion).

local GuiService = game:GetService("GuiService")

local Core = require(script.Parent.Core.MapParticles)
local Gusts = require(script.Parent.Core.MapLifeKinds)
local MapMotion = require(script.Parent.Core.MapMotion)

local MapParticles = {}

export type Fighter = { root: BasePart, x: number, y: number, z: number }
export type Ctx = {
	clock: number,
	frame: number,
	cam: Vector3,
	seen: (Vector3, number) -> boolean,
	fighters: { Fighter },
	parts: { BasePart },
	frames: { CFrame },
}
export type Particles = {
	step: (self: Particles, ctx: Ctx) -> (),
	destroy: (self: Particles) -> (),
}

type Glint = { part: BasePart, e: ParticleEmitter, path: any, home: CFrame }
type Breather = { att: Attachment, e: ParticleEmitter, beat: number }

local function rate(e: ParticleEmitter): number
	local r = e:GetAttribute("HT_Rate")
	return if type(r) == "number" then r else e.Rate
end

local function emitters(holder: Instance?): { ParticleEmitter }
	local out = {}
	for _, d in if holder then holder:GetDescendants() else {} do
		if d:IsA("ParticleEmitter") then
			table.insert(out, d)
		end
	end
	return out
end

local function seq(points: { { number } }): NumberSequence
	local keys = {}
	for _, p in points do
		table.insert(keys, NumberSequenceKeypoint.new(p[1], p[2], p[3] or 0))
	end
	return NumberSequence.new(keys)
end

--- The particles of `model` (the live map, pivoted on the arena's centre) from its entry, or nil when it has none.
function MapParticles.new(model: Model, entry: any, touch: boolean, root: Instance): Particles?
	local cfg = entry and entry.life and entry.life.particles
	if not cfg or #Core.problems(cfg) > 0 then
		return nil
	end
	local centre = model:GetPivot().Position
	local paced: { ParticleEmitter } = {} -- every emitter this paces for Reduced Motion
	local rates: { [ParticleEmitter]: number } = {} -- what each emitter's Rate was (put back on destroy)
	local function keep(e: ParticleEmitter)
		table.insert(paced, e)
		rates[e] = e.Rate
	end

	-- A, B: the fixed fields (the snow's and the spindrift's boxes)
	local flakes: { ParticleEmitter } = {}
	for _, e in if cfg.snow then emitters(root:FindFirstChild("Snow")) else {} do
		keep(e)
		e.Rate = rate(e) * (if touch then cfg.snow.phone else 1)
		table.insert(flakes, e)
	end
	local streaks: { { e: ParticleEmitter, rate: number } } = {}
	for _, e in if cfg.streaks then emitters(root:FindFirstChild("Spindrift")) else {} do
		keep(e)
		table.insert(streaks, { e = e, rate = rate(e) * (if touch then cfg.streaks.phone else 1) })
		e.Rate = 0
	end

	-- B: the cornice puffs (none on phones); C: the chimney smoke (Shared/MapLife steers it, paced here)
	local cornice: { { e: ParticleEmitter, at: number } } = {}
	local fx = root:FindFirstChild("Fx")
	for _, a in if fx then fx:GetChildren() else {} do
		if not a:IsA("Attachment") then
			continue
		end
		if string.sub(a.Name, 1, 8) == "Cornice_" then
			local e = a:FindFirstChild("Cornice")
			local at = a:GetAttribute("HT_At")
			if e and e:IsA("ParticleEmitter") and type(at) == "number" then
				keep(e)
				e.Rate = 0
				if not touch then
					table.insert(cornice, { e = e, at = at })
				end
			end
		elseif string.sub(a.Name, 1, 6) == "Smoke_" or string.sub(a.Name, 1, 7) == "Sparks_" then
			for _, e in emitters(a) do
				keep(e)
			end
		end
	end

	-- K: the sparkles down the frozen fall, on the preview's own paths (phones `fall.phone` of them)
	local glints: { Glint } = {}
	local config = script.Parent:FindFirstChild("Config")
	local data = cfg.data and config and config:FindFirstChild(cfg.data)
	local paths = if data and data:IsA("ModuleScript") then (require(data) :: any).fall else nil
	local sf = root:FindFirstChild("FallSparkle")
	if cfg.fall and paths and sf then
		for k, path in paths do
			local p = sf:FindFirstChild(path.name)
			local e = p and p:FindFirstChild("Glint")
			if p and p:IsA("BasePart") and e and e:IsA("ParticleEmitter") then
				keep(e)
				e.Rate = 0
				if not touch or k <= cfg.fall.phone then
					table.insert(glints, { part = p, e = e, path = path, home = p.CFrame })
				end
			end
		end
	end

	-- M: breath at the heads of the fighters nearest the camera (made here, this client's own)
	local bcfg = cfg.breath
	local breathers: { [BasePart]: Breather } = {}
	local pickedAt = -math.huge
	local function breathe(head: BasePart, name: string): Breather
		local att = Instance.new("Attachment")
		att.Name = "HT_Breath"
		-- in front of the mouth, tipped up so the puff rises as it drifts forward (the preview: 1.8 forward, 0.7 up)
		att.CFrame = CFrame.new(0, bcfg.mouth[2], bcfg.mouth[3])
			* CFrame.Angles(math.rad(bcfg.tilt), 0, 0)
		local e = Instance.new("ParticleEmitter")
		e.Name = "Breath"
		e.Texture = bcfg.texture
		e.Color = ColorSequence.new(Color3.fromRGB(bcfg.colour[1], bcfg.colour[2], bcfg.colour[3]))
		e.LightInfluence = bcfg.light
		e.Size = seq(bcfg.size)
		e.Transparency = seq(bcfg.transparency)
		e.Lifetime = NumberRange.new(bcfg.life)
		e.Speed = NumberRange.new(bcfg.speed[1], bcfg.speed[2])
		e.SpreadAngle = Vector2.new(bcfg.spread, bcfg.spread)
		e.EmissionDirection = Enum.NormalId.Front
		e.Rotation = NumberRange.new(0, 360)
		e.RotSpeed = NumberRange.new(-20, 20)
		e.Rate = 0
		-- a runner's puff starts with their speed and slows behind them, as breath does (it is never stuck to them)
		e.VelocityInheritance = bcfg.inherit
		e.Drag = bcfg.drag
		e.TimeScale = if GuiService.ReducedMotionEnabled then MapMotion.REDUCED else 1
		e.Parent = att
		att.Parent = head
		return { att = att, e = e, beat = Core.beat(name) * bcfg.every }
	end
	local function pickBreathers(ctx: Ctx)
		local n = if touch then bcfg.phone else bcfg.count
		local heads: { BasePart } = {}
		local names: { string } = {}
		local dists: { number } = {}
		for _, f in ctx.fighters do
			local m = f.root.Parent
			local head = m and m:FindFirstChild("Head")
			if m and head and head:IsA("BasePart") then
				local d = (head.Position - ctx.cam).Magnitude
				if d <= bcfg.reach then
					table.insert(heads, head)
					table.insert(names, m.Name)
					table.insert(dists, d)
				end
			end
		end
		local want: { [BasePart]: string } = {}
		for _, i in Core.nearest(dists, n) do
			want[heads[i]] = names[i]
		end
		for head, b in breathers do
			if not want[head] or not b.att.Parent then
				b.att:Destroy()
				breathers[head] = nil
			end
		end
		for head, name in want do
			if not breathers[head] then
				breathers[head] = breathe(head, name)
			end
		end
	end

	local function pace()
		local k = if GuiService.ReducedMotionEnabled then MapMotion.REDUCED else 1
		for _, e in paced do
			e.TimeScale = k
		end
		for _, b in breathers do
			b.e.TimeScale = k
		end
	end
	pace()
	local watch = GuiService:GetPropertyChangedSignal("ReducedMotionEnabled"):Connect(pace)
	local gcfg = cfg.gusts
	local gustNow = -1
	-- the snow is there when the map appears: `snow.prewarm` seconds of flakes at once, all through the field
	for _, e in flakes do
		e:Emit(math.floor(e.Rate * (cfg.snow.prewarm or 0)))
	end
	local lastClock: number? = nil
	local self = {} :: any

	function self.step(_self: Particles, ctx: Ctx)
		local clock = ctx.clock
		local last = lastClock
		lastClock = clock
		-- the spindrift's rate follows the gusts (every other frame)
		if gcfg and #streaks > 0 and ctx.frame % 2 == 1 then
			local g = Gusts.gust(clock, gcfg)
			if math.abs(g - gustNow) > 0.04 or (g == 0 and gustNow ~= 0) then
				gustNow = g
				for _, s in streaks do
					s.e.Rate = s.rate * g
				end
			end
		end
		if last then
			-- each cornice puff once a cycle, when its moment comes
			if gcfg then
				for _, c in cornice do
					if Core.crossed(last, clock, c.at, gcfg.cycle) then
						c.e:Emit(1)
					end
				end
			end
			-- breath: each fighter on its own beat
			if bcfg then
				for _, b in breathers do
					if Core.crossed(last, clock, b.beat, bcfg.every) and b.att.Parent then
						b.e:Emit(bcfg.puffs)
					end
				end
			end
		end
		-- the sparkles: each glint emitted at its pass's start and carried down its path (only while in view)
		for _, g in glints do
			local path = g.path
			local u = Core.phase(clock, path.start, path.cycle)
			if u > path.life then
				continue
			end
			local x, y, z = Core.along(path.times, path.points, u)
			local at = Vector3.new(centre.X + x, centre.Y + y, centre.Z + z)
			if (at - ctx.cam).Magnitude > cfg.fall.see or not ctx.seen(at, 8) then
				continue
			end
			table.insert(ctx.parts, g.part)
			table.insert(ctx.frames, CFrame.new(at))
			if last and Core.crossed(last, clock, path.start, path.cycle) then
				g.part.CFrame = CFrame.new(at)
				g.e:Emit(1)
			end
		end
		-- who breathes: the nearest fighters, picked twice a second
		if bcfg and (clock - pickedAt >= 0.5 or clock < pickedAt) then
			pickedAt = clock
			pickBreathers(ctx)
		end
	end

	function self.destroy(_self: Particles)
		watch:Disconnect()
		-- the map may already be gone (map3s-3a: putting parts back into a destroyed map stopped the next map's life)
		for _, g in glints do
			if g.part.Parent then
				g.part.CFrame = g.home
			end
		end
		for _, e in paced do
			if e.Parent then
				e.Rate = rates[e]
				e.TimeScale = 1
			end
		end
		for _, b in breathers do
			b.att:Destroy()
		end
		table.clear(breathers)
		table.clear(paced)
		table.clear(glints)
		table.clear(cornice)
		table.clear(streaks)
		table.clear(flakes)
	end

	return self :: Particles
end

return MapParticles
