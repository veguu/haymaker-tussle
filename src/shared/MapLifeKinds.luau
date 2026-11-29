--!strict
-- MapLifeKinds - Map 2's kinds of life on THIS client (owner 2026-11-26/27, The Old Quarry, every motion approved in
-- his Blender preview), moved by Core/MapLifeKinds' rules from the map's `life` entry (Config/MapEnvironments). Made and
-- stepped by Shared/MapLife inside its one loop: its parts go into MapLife's one BulkMoveTo. Cosmetic only: nothing here
-- collides, is queried or touched, and nothing is sent anywhere; a missing piece is skipped, never an error.
--
-- What the map's model holds (built in Studio by design/maps/suite/studio_quarry_life.py from the Blender game build,
-- design/maps/suite/quarry_life_game.py), under HT_Life:
--   Perches/<one each>: Body, WingL, WingR (on the derrick's boom: they swing with it, the head bobbing)
--   Ropes/<one each>: Seg1..Seg4, Knot (hanging from the boom: they swing with it and ripple)
--   Banners/<one each>: Strip1..Strip4 (the pole is a still piece)          Kestrel: Body, WingL, WingR
--   Dragonflies/<one each, HT_Lake>: Body, WingFR, WingBR, WingFL, WingBL (the right wings carry HT_Hinge)
--   Tumbleweeds: A, D (the two models, parked; each client rolls its own copies across the floor)
--   Tufts (HT_Offset<shape> CFrames): Tuft<shape>_<n> in the floor's cracks
--   Gusts: parts holding the blown sand's emitters (Sand*, HT_Rate = the rate in a full gust) and the leaves' (Leaf*)
-- and, in the map itself, the drifting blocks: every part with HT_Block (its number) and HT_BlockPivot (arena-local).
-- Every moving part carries HT_PivotOffset (a CFrame: the part from its pivot), as in Shared/MapLife.
--
-- PHONES (touch, no keyboard): the tufts keep `tufts.phone` of their number and bend at most `phonePool` at once; the
-- leaves and sand are fewer; the rest is a few parts that move every few frames and stays. Far pieces freeze: the
-- derrick's and the islands' past the map's `far`, the dragonflies past their `see`, the tufts past theirs. Reduced
-- Motion: the clock runs at a third (Core/MapMotion.REDUCED) and so do the gusts' particles.

local GuiService = game:GetService("GuiService")

local Core = require(script.Parent.Core.MapLifeKinds)
local LifeCore = require(script.Parent.Core.MapLife)
local MapMotion = require(script.Parent.Core.MapMotion)

local MapLifeKinds = {}

export type Fighter = { root: BasePart, x: number, y: number, z: number, vx: number, vz: number } -- this frame's place
export type Ctx = {
	t: number,
	clock: number,
	frame: number,
	cam: Vector3,
	seen: (Vector3, number) -> boolean,
	far: number,
	fighters: { Fighter },
	parts: { BasePart },
	frames: { CFrame },
}
export type LifeKinds = {
	step: (self: LifeKinds, ctx: Ctx) -> (),
	destroy: (self: LifeKinds) -> (),
}

-- a chain of pivots (rope segments, banner strips), each from the one before it as built
type Chain = {
	k: number,
	links: { BasePart },
	rels: { CFrame },
	offs: { CFrame },
	tail: BasePart?,
	tailRel: CFrame,
	at: Vector3,
}
-- a tuft that is bending: its lean and lean speed (radians along x and z), where the feet push it, its rest pivot
type Bent = { lx: number, lz: number, vx: number, vz: number, tx: number, tz: number, pivot: CFrame }

local FLIP = CFrame.Angles(0, 0, math.pi) -- a right wing turned half a turn about the body's length: the left wing
local PARK = Vector3.new(0, -5000, 0) -- where an idle tumbleweed waits (far under the map, out of every view)
local CLOSE = 400 -- studs: nearer the camera than this, the pieces on the swinging boom move every frame

local function offsetOf(p: BasePart): CFrame
	local o = p:GetAttribute("HT_PivotOffset")
	if typeof(o) == "CFrame" then
		return o
	end
	return if typeof(o) == "Vector3" then CFrame.new(o) else CFrame.identity
end

local function vec(p: Instance?, name: string): Vector3
	local v = p and p:GetAttribute(name)
	return if typeof(v) == "Vector3" then v else Vector3.zero
end

local function children(folder: Instance?): { Instance }
	local list = if folder then folder:GetChildren() else {}
	table.sort(list, function(a, b)
		return a.Name < b.Name
	end)
	return list
end

local function part(holder: Instance, name: string): BasePart?
	local p = holder:FindFirstChild(name)
	return if p and p:IsA("BasePart") then p else nil
end

--- The new kinds of life for `model` (the live map, pivoted on the arena's centre), or nil when its entry has none.
function MapLifeKinds.new(model: Model, entry: any, touch: boolean, root: Instance): LifeKinds?
	local cfg = entry and entry.life
	if not cfg or #Core.problems(cfg) > 0 then
		return nil
	end
	local centre = model:GetPivot().Position
	local moved: { BasePart } = {}
	local homes: { CFrame } = {}
	local made: { Instance } = {}
	local function track(p: BasePart)
		table.insert(moved, p)
		table.insert(homes, p.CFrame)
	end

	-- the derrick's swing, exactly as Shared/MapExtras turns the boom (the same mover and the same clock)
	local swing, hub, axis = nil :: any, Vector3.zero, Vector3.yAxis
	for _, s in entry.spinners or {} do
		if s.mode == "swing" and #MapMotion.problems(s) == 0 then
			swing = s
			hub = centre + Vector3.new(s.hub[1], s.hub[2], s.hub[3])
			axis = Vector3.new(s.axis[1], s.axis[2], s.axis[3]).Unit
			break
		end
	end
	local function swingTurn(clock: number): CFrame
		if not swing then
			return CFrame.identity
		end
		local angle, rise = MapMotion.pose(swing, clock)
		return CFrame.new(hub + Vector3.new(0, rise, 0))
			* CFrame.fromAxisAngle(axis, angle)
			* CFrame.new(-hub)
	end

	-- a chain of pivots (rope segments, banner strips): each from the one before it, as built (at rest)
	local function chain(f: Instance, k: number, prefix: string, tailName: string?): Chain?
		local links, pivots = {}, {}
		for s = 1, 12 do
			local p = part(f, prefix .. s)
			if not p then
				break
			end
			track(p)
			table.insert(links, p)
			table.insert(pivots, p.CFrame * offsetOf(p):Inverse())
		end
		if #links == 0 then
			return nil
		end
		local rels, offs = { pivots[1] }, {}
		for s, p in links do
			offs[s] = offsetOf(p)
			if s > 1 then
				rels[s] = pivots[s - 1]:Inverse() * pivots[s]
			end
		end
		local tail = if tailName then part(f, tailName) else nil
		if tail then
			track(tail)
		end
		return {
			k = k,
			links = links,
			rels = rels,
			offs = offs,
			tail = tail,
			tailRel = if tail then pivots[#pivots]:Inverse() * tail.CFrame else CFrame.identity,
			at = pivots[1].Position,
		}
	end

	-- ---- gather ---------------------------------------------------------------------------------------------------
	local perches = {}
	for k, f in children(if cfg.perches then root:FindFirstChild("Perches") else nil) do
		local body = part(f, "Body")
		if not body then
			continue
		end
		local pivot = body.CFrame * offsetOf(body):Inverse()
		local rel = {}
		for _, p in f:GetChildren() do
			if p:IsA("BasePart") then
				track(p)
				table.insert(rel, { part = p, rel = pivot:Inverse() * p.CFrame })
			end
		end
		table.insert(perches, { k = k - 1, pivot = pivot, rel = rel })
	end
	local ropes: { Chain } = {}
	for k, f in children(if cfg.ropes then root:FindFirstChild("Ropes") else nil) do
		local c = chain(f, k - 1, "Seg", "Knot")
		if c then
			table.insert(ropes, c)
		end
	end
	local banners: { Chain } = {}
	for k, f in children(if cfg.banners then root:FindFirstChild("Banners") else nil) do
		local c = chain(f, k - 1, "Strip", nil)
		if c then
			table.insert(banners, c)
		end
	end

	local blocks = {}
	if cfg.blocks then
		local byIndex = {}
		for _, d in model:GetDescendants() do
			local i = d:GetAttribute("HT_Block")
			if d:IsA("BasePart") and type(i) == "number" then
				local b = byIndex[i]
				if not b then
					b = { i = i, pivot = centre + vec(d, "HT_BlockPivot"), parts = {}, homes = {} }
					byIndex[i] = b
					table.insert(blocks, b)
				end
				track(d)
				table.insert(b.parts, d)
				table.insert(b.homes, d.CFrame)
			end
		end
	end

	local kestrel = nil :: any
	local kf = root:FindFirstChild("Kestrel")
	if cfg.kestrel and kf then
		local body, wl, wr = part(kf, "Body"), part(kf, "WingL"), part(kf, "WingR")
		if body and wl and wr then
			track(body)
			track(wl)
			track(wr)
			kestrel = {
				body = body,
				wingL = wl,
				wingR = wr,
				pivot = body.CFrame * offsetOf(body):Inverse(),
				offB = offsetOf(body),
				offW = offsetOf(wr),
				hinge = vec(wr, "HT_Hinge"),
			}
		end
	end

	local dcfg = cfg.dragonflies
	local darters = {}
	for i, f in children(if dcfg then root:FindFirstChild("Dragonflies") else nil) do
		local lake = dcfg.lakes[f:GetAttribute("HT_Lake") or 1]
		local body, fr, br, fl, bl =
			part(f, "Body"),
			part(f, "WingFR"),
			part(f, "WingBR"),
			part(f, "WingFL"),
			part(f, "WingBL")
		if not (lake and body and fr and br and fl and bl) then
			continue
		end
		for _, p in { body, fr, br, fl, bl } do
			track(p)
		end
		local home = centre + Vector3.new(lake.centre[1], lake.centre[2], lake.centre[3])
		local n = 1 + math.floor(Core.rand(i, 45) * 6)
		local sx, sy, sz = Core.dartStop(i, n, lake.radius, dcfg.lift)
		local at = home + Vector3.new(sx, sy, sz)
		table.insert(darters, {
			i = i,
			radius = lake.radius,
			home = home,
			body = body,
			wings = { fr, br, fl, bl },
			offB = offsetOf(body),
			offW = offsetOf(fr),
			hinges = { vec(fr, "HT_Hinge"), vec(br, "HT_Hinge") },
			n = n,
			from = at,
			to = at,
			leave = 0,
			arrive = 0,
			hoverUntil = Core.rand(i, 46) * dcfg.hover[2],
			face = Vector3.new(math.cos(i), 0, math.sin(i)),
		})
	end

	-- tumbleweeds: each client its own (a scene effect), copies of the two models parked till they roll
	local tcfg = cfg.tumbleweeds
	local rng = Random.new()
	local function roll(): number
		return rng:NextNumber()
	end
	local pool: { [string]: { BasePart } } = {}
	local rolling = {}
	local tf = root:FindFirstChild("Tumbleweeds")
	if tcfg and tf then
		for _, key in { "A", "D" } do
			local template = part(tf, key)
			if template then
				template.CFrame = CFrame.new(PARK) -- the templates themselves never show
				pool[key] = {}
				for c = 1, tcfg.most do
					local p = template:Clone()
					p.Name = `{key}_{c}`
					p.Parent = tf
					table.insert(made, p)
					table.insert(pool[key], p)
				end
			end
		end
	end
	local models = {}
	for key in pool do
		table.insert(models, key)
	end
	table.sort(models)
	local gcfg = cfg.gusts
	local way = if gcfg and gcfg.way then gcfg.way else { 1, 0 }
	local wl = math.sqrt(way[1] * way[1] + way[2] * way[2])
	local wx, wz = way[1] / wl, way[2] / wl
	local bag: { number } = {}
	local nextAt = if tcfg then roll() * 3 else math.huge

	-- tufts: still where they grow; only those at a fighter's feet near the camera move (a capped pool)
	local tucfg = cfg.tufts
	local tufts: { BasePart } = {}
	local tuftOff: { CFrame } = {}
	local tuftX: { number } = {} -- where each stands (world x, z at rest: read once, never from the moving part)
	local tuftZ: { number } = {}
	local grid: { [number]: { number } } = {}
	local CELL = 6
	local function key(x: number, z: number): number
		return (math.floor(x / CELL) + 512) * 4096 + (math.floor(z / CELL) + 512)
	end
	local tfold = root:FindFirstChild("Tufts")
	if tucfg and tfold then
		local offsets = {}
		for s = 0, 9 do
			local o = tfold:GetAttribute("HT_Offset" .. s)
			if typeof(o) == "CFrame" then
				offsets[s] = o
			end
		end
		local list = children(tfold)
		local keep = math.floor(#list * tucfg.phone + 0.5)
		for i, p in list do
			if not p:IsA("BasePart") then
				continue
			end
			if touch and not LifeCore.kept(i, #list, keep) then
				p.Parent = nil -- this client's copy only
				continue
			end
			local shape = tonumber(string.match(p.Name, "^Tuft(%d+)_")) or 0
			table.insert(tufts, p)
			local n = #tufts
			tuftOff[n] = offsets[shape] or CFrame.identity
			tuftX[n], tuftZ[n] = p.Position.X, p.Position.Z
			local q = p.Position - centre
			local cell = key(q.X, q.Z)
			grid[cell] = grid[cell] or {}
			table.insert(grid[cell], n)
		end
	end
	local bent: { [number]: Bent } = {}
	local bentCount = 0

	-- gusts: the blown sand's rate follows the gust; the leaves fly once at each gust's start
	-- the gusts' boxes follow the camera, upwind of it (map2s-4: spread over the whole floor, a full gust put about
	-- three grains near a player's eye and none read; a box round each player's view keeps the same few specks in
	-- sight anywhere on the arena, with fewer particles in all), held within `follow.within` of the arena's middle
	local followers: { { part: BasePart, y: number } } = {}
	local sand: { { e: ParticleEmitter, rate: number } } = {}
	local leaves: { ParticleEmitter } = {}
	local gf = root:FindFirstChild("Gusts")
	for _, d in if gcfg and gf and gcfg.follow then gf:GetChildren() else {} do
		if d:IsA("BasePart") then
			table.insert(followers, { part = d, y = d.Position.Y - centre.Y })
		end
	end
	for _, d in if gcfg and gf then gf:GetDescendants() else {} do
		if d:IsA("ParticleEmitter") then
			if string.sub(d.Name, 1, 4) == "Sand" then
				local r = d:GetAttribute("HT_Rate")
				table.insert(sand, { e = d, rate = if type(r) == "number" then r else d.Rate })
				d.Rate = 0
			elseif string.sub(d.Name, 1, 4) == "Leaf" then
				table.insert(leaves, d)
			end
		end
	end
	local function pace()
		local k = if GuiService.ReducedMotionEnabled then MapMotion.REDUCED else 1
		for _, s in sand do
			s.e.TimeScale = k
		end
		for _, e in leaves do
			e.TimeScale = k
		end
	end
	pace()
	local watch = GuiService:GetPropertyChangedSignal("ReducedMotionEnabled"):Connect(pace)
	local gustNow = -1
	local lastClock: number? = nil -- the clock last frame (how far the rolling and the springs step)
	local lastGust: number? = nil -- the clock at the last gust check (every other frame)

	local self = {} :: any

	local function wingPair(
		body: CFrame,
		h: Vector3,
		off: CFrame,
		lift: number,
		r: BasePart,
		l: BasePart,
		ctx: Ctx
	)
		table.insert(ctx.parts, r)
		table.insert(ctx.frames, body * CFrame.new(h) * CFrame.Angles(0, 0, lift) * off)
		table.insert(ctx.parts, l)
		table.insert(
			ctx.frames,
			body * CFrame.new(-h.X, h.Y, h.Z) * CFrame.Angles(0, 0, -lift) * FLIP * off
		)
	end

	local function within(p: Vector3, r: number, far: number, ctx: Ctx): boolean
		return (p - ctx.cam).Magnitude < far and ctx.seen(p, r)
	end

	function self.step(_self: LifeKinds, ctx: Ctx)
		local clock, frame = ctx.clock, ctx.frame
		local cdt = if lastClock then math.clamp(clock - (lastClock :: number), 0, 0.25) else 0
		local parts, frames = ctx.parts, ctx.frames

		-- on the derrick: the perched pair and the ropes swing with the boom, every other frame from afar (the arena is
		-- 600+ studs off: the boom's step between two frames is under a pixel there) but every frame within `CLOSE` studs
		-- of the camera, so they never slip along the boom, which turns every frame; the banners wave on their islands
		local even = frame % 2 == 0
		local turn = if even or #perches + #ropes > 0 then swingTurn(clock) else CFrame.identity
		local close2 = CLOSE * CLOSE
		local function due(p: Vector3): boolean
			if even then
				return true
			end
			local dx, dy, dz = p.X - ctx.cam.X, p.Y - ctx.cam.Y, p.Z - ctx.cam.Z
			return dx * dx + dy * dy + dz * dz < close2
		end
		do
			local pc = cfg.perches
			for _, b in perches do
				if due(b.pivot.Position) and within(b.pivot.Position, 30, ctx.far, ctx) then
					local now = turn
						* b.pivot
						* CFrame.Angles(Core.perch(b.k, clock, pc.bob, pc.period), 0, 0)
					for _, r in b.rel do
						table.insert(parts, r.part)
						table.insert(frames, now * r.rel)
					end
				end
			end
			for _, c in ropes do
				if due(c.at) and within(c.at, 40, ctx.far, ctx) then
					local a = turn
					for s, p in c.links do
						local swingX, twist = Core.rope(c.k, s - 1, clock, cfg.ropes)
						a = a
							* c.rels[s]
							* CFrame.Angles(0, 0, -twist)
							* CFrame.Angles(swingX, 0, 0)
						table.insert(parts, p)
						table.insert(frames, a * c.offs[s])
					end
					if c.tail then
						table.insert(parts, c.tail)
						table.insert(frames, a * c.tailRel)
					end
				end
			end
			for _, c in banners do
				if even and within(c.at, 20, ctx.far, ctx) then
					local a = CFrame.identity
					for s, p in c.links do
						a = a
							* c.rels[s]
							* CFrame.Angles(0, Core.strip(s - 1, clock, cfg.banners), 0)
						table.insert(parts, p)
						table.insert(frames, a * c.offs[s])
					end
				end
			end
			-- the kestrel: holding still in the wind, fast shallow beats, a dive and a climb now and then
			if kestrel and even and within(kestrel.pivot.Position, 12, ctx.far, ctx) then
				local dx, dy, lift = Core.kestrel(clock, cfg.kestrel)
				local body = CFrame.new(kestrel.pivot.Position + Vector3.new(dx, dy, 0))
					* kestrel.pivot.Rotation
				table.insert(parts, kestrel.body)
				table.insert(frames, body * kestrel.offB)
				wingPair(body, kestrel.hinge, kestrel.offW, lift, kestrel.wingR, kestrel.wingL, ctx)
			end
		end

		-- the drifting blocks (every third frame: slow, far away)
		if frame % 3 == 1 then
			for _, b in blocks do
				if within(b.pivot, 30, ctx.far, ctx) then
					local rise, spin, tilt = Core.block(b.i, clock, cfg.blocks)
					local m = CFrame.new(b.pivot + Vector3.new(0, rise, 0))
						* CFrame.Angles(0, spin, 0)
						* CFrame.Angles(tilt, 0, 0)
						* CFrame.new(-b.pivot)
					for j, p in b.parts do
						table.insert(parts, p)
						table.insert(frames, m * b.homes[j])
					end
				end
			end
		end

		-- dragonflies: hover, then a quick dart to the next spot over the water, wings a blur (only near the camera)
		for _, d in darters do
			if (d.home - ctx.cam).Magnitude > dcfg.see + d.radius or not ctx.seen(d.to, 8) then
				continue
			end
			local at: Vector3
			if clock < d.hoverUntil then -- hovering
				at = d.to
			elseif clock < d.arrive then -- darting
				at = d.from:Lerp(d.to, LifeCore.ease((clock - d.leave) / (d.arrive - d.leave)))
			elseif d.arrive > d.hoverUntil then -- just arrived: hover a moment
				d.hoverUntil = clock + Core.dartTimes(d.i, d.n, 0, dcfg.hover, dcfg.speed)
				at = d.to
			else -- the hover is over: dart to the next spot
				d.n += 1
				local sx, sy, sz = Core.dartStop(d.i, d.n, d.radius, dcfg.lift)
				d.from, d.to = d.to, d.home + Vector3.new(sx, sy, sz)
				local flat = Vector3.new(d.to.X - d.from.X, 0, d.to.Z - d.from.Z)
				if flat.Magnitude > 0.1 then
					d.face = flat.Unit
				end
				local _, dart =
					Core.dartTimes(d.i, d.n, (d.to - d.from).Magnitude, dcfg.hover, dcfg.speed)
				d.leave, d.arrive = clock, clock + dart
				at = d.from
			end
			local body = CFrame.lookAt(at, at + d.face)
				* CFrame.new(0, 0.12 * math.sin(clock * 3 + d.i), 0)
			table.insert(parts, d.body)
			table.insert(frames, body * d.offB)
			for w = 1, 2 do
				local lift = dcfg.amp
					* math.sin(clock * dcfg.flap * 2 * math.pi + (if w == 1 then 0.75 else -0.6))
				wingPair(body, d.hinges[w], d.offW, lift, d.wings[w], d.wings[w + 2], ctx)
			end
		end

		-- tumbleweeds: one or two at a time, each on its own random line at its own random time, model A or D, one of
		-- the four motions; rolling the whole way, batted aside by a fighter who runs into one
		if tcfg and #models > 0 then
			if #rolling < tcfg.most and clock >= nextAt then
				local want = models[1 + math.floor(roll() * #models)]
				local free: BasePart? = nil
				for _, k in { want, models[1], models[#models] } do
					for _, p in pool[k] or {} do
						if not p:GetAttribute("HT_Rolling") then
							free = p
							break
						end
					end
					if free then
						break
					end
				end
				if free then
					free:SetAttribute("HT_Rolling", true)
					local motion = Core.nextMotion(bag, tcfg.motions, roll)
					table.insert(rolling, {
						s = Core.tumbleStart(motion, roll, tcfg),
						part = free,
						off = offsetOf(free),
						rot = CFrame.Angles(roll() * 6.3, roll() * 6.3, roll() * 6.3),
					})
				end
				nextAt = clock + tcfg.gap[1] + (tcfg.gap[2] - tcfg.gap[1]) * roll()
			end
			for j = #rolling, 1, -1 do
				local b = rolling[j]
				local s = b.s
				local left = cdt
				while left > 1e-6 and not s.done do
					local h = math.min(left, 1 / 20)
					left -= h
					local du, dv = Core.tumbleStep(s, h, roll, tcfg)
					local mx, mz = du * wx - dv * wz, du * wz + dv * wx
					local dist = math.sqrt(mx * mx + mz * mz)
					if dist > 1e-6 then
						b.rot = CFrame.fromAxisAngle(
							Vector3.new(mz, 0, -mx) / dist,
							dist / tcfg.radius
						) * b.rot
					end
				end
				local at = centre + Vector3.new(s.u * wx - s.v * wz, s.y, s.u * wz + s.v * wx)
				for _, f in ctx.fighters do
					local fx, fz = f.x - at.X, f.z - at.Z
					if math.abs(fx) < 4 and math.abs(fz) < 4 then
						Core.tumbleBump(
							s,
							fx * wx + fz * wz,
							-fx * wz + fz * wx,
							f.y - at.Y,
							f.vx * wx + f.vz * wz,
							-f.vx * wz + f.vz * wx,
							tcfg
						)
					end
				end
				if s.done then
					b.part:SetAttribute("HT_Rolling", nil)
					table.insert(parts, b.part)
					table.insert(frames, CFrame.new(PARK))
					table.remove(rolling, j)
				else
					table.insert(parts, b.part)
					table.insert(frames, CFrame.new(at) * b.rot * b.off)
				end
			end
		end

		-- tufts: a fighter's feet push the ones within reach away; each springs back with a small overshoot
		if tucfg and #tufts > 0 then
			local cap = if touch then tucfg.phonePool else tucfg.pool
			local reach, bend = tucfg.reach, tucfg.bend
			local see2 = tucfg.see * tucfg.see
			for _, f in ctx.fighters do
				local up = f.y - centre.Y
				local cx_, cz_ = f.x - ctx.cam.X, f.z - ctx.cam.Z
				if up < 0 or up > 6 or cx_ * cx_ + cz_ * cz_ > see2 then
					continue
				end
				local qx, qz = f.x - centre.X, f.z - centre.Z
				for cx = -1, 1 do
					for cz = -1, 1 do
						for _, n in grid[key(qx + cx * CELL, qz + cz * CELL)] or {} do
							local tx, tz =
								Core.tuftPush(tuftX[n] - f.x, tuftZ[n] - f.z, reach, bend)
							if tx == 0 and tz == 0 then
								continue
							end
							local b = bent[n]
							if not b then
								if bentCount >= cap then
									continue
								end
								b = {
									lx = 0,
									lz = 0,
									vx = 0,
									vz = 0,
									tx = 0,
									tz = 0,
									pivot = tufts[n].CFrame * tuftOff[n]:Inverse(),
								}
								bent[n] = b
								bentCount += 1
							end
							b.tx += tx
							b.tz += tz
						end
					end
				end
			end
			for n, b in bent do
				local tl = math.sqrt(b.tx * b.tx + b.tz * b.tz)
				if tl > bend then
					b.tx, b.tz = b.tx / tl * bend, b.tz / tl * bend
				end
				b.lx, b.lz, b.vx, b.vz = Core.tuftStep(
					b.lx,
					b.lz,
					b.vx,
					b.vz,
					b.tx,
					b.tz,
					cdt,
					tucfg.spring,
					tucfg.damping
				)
				local still = tl == 0
					and math.abs(b.lx) + math.abs(b.lz) < 0.004
					and math.abs(b.vx) + math.abs(b.vz) < 0.02
				b.tx, b.tz = 0, 0
				local p = tufts[n]
				table.insert(parts, p)
				if still then
					table.insert(frames, b.pivot * tuftOff[n])
					bent[n] = nil
					bentCount -= 1
				else
					local lean = math.sqrt(b.lx * b.lx + b.lz * b.lz)
					local tip = if lean > 1e-6
						then CFrame.fromAxisAngle(Vector3.new(b.lz, 0, -b.lx) / lean, lean)
						else CFrame.identity
					table.insert(
						frames,
						CFrame.new(b.pivot.Position) * tip * b.pivot.Rotation * tuftOff[n]
					)
				end
			end
		end

		-- the gusts (every other frame): the sand's rate follows the wind; leaves fly once as each gust comes in
		if gcfg and #followers > 0 and frame % 6 == 3 then
			local up = gcfg.follow.upwind
			local ox, oz = ctx.cam.X - centre.X - wx * up, ctx.cam.Z - centre.Z - wz * up
			local d = math.sqrt(ox * ox + oz * oz)
			local most = gcfg.follow.within
			if d > most then
				ox, oz = ox / d * most, oz / d * most
			end
			for _, f in followers do
				f.part.CFrame = CFrame.new(centre.X + ox, centre.Y + f.y, centre.Z + oz)
			end
		end
		if gcfg and frame % 2 == 1 then
			local g = Core.gust(clock, gcfg)
			if math.abs(g - gustNow) > 0.04 or (g == 0 and gustNow ~= 0) then
				gustNow = g
				local share = if touch and gcfg.sand then gcfg.sand.phone else 1
				for _, s in sand do
					s.e.Rate = s.rate * g * share
				end
			end
			local start = if lastGust then Core.gustStart(lastGust :: number, clock, gcfg) else nil
			lastGust = clock
			if start and #leaves > 0 and gcfg.leaves then
				local n = math.floor(
					(if touch then gcfg.leaves.phone else gcfg.leaves.count) * start + 0.5
				)
				for k, e in leaves do
					e:Emit(math.floor(n / #leaves) + (if k <= n % #leaves then 1 else 0))
				end
			end
		end
		lastClock = clock
	end

	function self.destroy(_self: LifeKinds)
		watch:Disconnect()
		for i, p in moved do
			if p.Parent then
				p.CFrame = homes[i]
			end
		end
		for _, s in sand do
			s.e.Rate = s.rate
			s.e.TimeScale = 1
		end
		for _, e in leaves do
			e.TimeScale = 1
		end
		for _, c in made do
			c:Destroy()
		end
		table.clear(made)
		table.clear(rolling)
		table.clear(bent)
	end

	return self :: LifeKinds
end

return MapLifeKinds
