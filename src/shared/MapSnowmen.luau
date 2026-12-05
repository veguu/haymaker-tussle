--!strict
-- MapSnowmen - Map 3's ARENA SNOWMEN on THIS client (owner 2026-11-28 / 2026-12-04; Core/Snowmen has the rules and his
-- words): a few hero snowmen at random spots on the snow, EACH CLIENT ITS OWN set (his "not same for everyone"), new each
-- time the map loads; a fighter (any HT_Combatant: players and bots) who runs into one smashes it, and a new one rises
-- elsewhere a few seconds later. Made and stepped by Shared/MapLife inside its one loop: the moving pieces go into
-- MapLife's one BulkMoveTo, a piece at rest is not touched again. Cosmetic only: nothing collides, is queried or touched,
-- and nothing is sent anywhere; a missing piece is skipped, never an error.
--
-- What the map's model holds, under HT_Life/Snowmen (built from design/maps/suite/snowman_game.py's GLB):
--   Snowman_<A|B|C>_<base|mid|head|carrot|hat|scarf|armL|armR|mound>   one snowman's pieces, each with HT_At (Vector3:
--     its pivot from the snowman's root on the floor, the snowman facing +z) and HT_PivotOffset (the part from its pivot)
--   Snowman_Chunk_1, Snowman_Chunk_2, Snowman_Coal, Snowman_Ring        the smash's own pieces (HT_PivotOffset too)
-- The templates themselves are parked far under the map; each client clones its own copies.
--
-- PHONES (touch, no keyboard): `phone` snowmen and `chunks.phone` chunks, half the powder and sparkles. Reduced Motion:
-- everything runs on MapLife's clock, which runs at a third (Core/MapMotion.REDUCED).

local Core = require(script.Parent.Core.Snowmen)
local RoamLight = require(script.Parent.Core.RoamLight)

local MapSnowmen = {}

export type Fighter = { root: BasePart, x: number, y: number, z: number, vx: number, vz: number }
export type Ctx = {
	clock: number,
	fighters: { Fighter },
	parts: { BasePart },
	frames: { CFrame },
}
export type Snow = {
	step: (self: Snow, ctx: Ctx) -> (),
	destroy: (self: Snow) -> (),
}

local PARK = CFrame.new(0, -5000, 0) -- where a template waits (far under the map, out of every view)
local PIECES = { "mound", "base", "mid", "head", "scarf", "armL", "armR", "hat", "carrot" }
local BALLS = { base = 3, mid = 3, head = 2 } -- chunks from each ball, as shares of `chunks.count`
local TOSSED = { hat = true, armL = true, armR = true, scarf = true }
local SINK = 0.1 -- studs a resting piece sits down into the snow

-- how far a part of `size` reaches below its centre when turned by `rot` (its box's half height in the world)
local function below(rot: CFrame, size: Vector3): number
	return math.abs(rot.RightVector.Y) * size.X / 2
		+ math.abs(rot.UpVector.Y) * size.Y / 2
		+ math.abs(rot.LookVector.Y) * size.Z / 2
end

local function offsetOf(p: BasePart): CFrame
	local o = p:GetAttribute("HT_PivotOffset")
	if typeof(o) == "CFrame" then
		return o
	end
	return if typeof(o) == "Vector3" then CFrame.new(o) else CFrame.identity
end

type Template = { part: BasePart, at: Vector3, off: CFrame }
type Piece = { name: string, part: BasePart, at: Vector3, off: CFrame }
type Standing = {
	pieces: { Piece },
	x: number,
	z: number,
	root: CFrame,
	from: number?, -- the clock when it began rising (nil: standing still)
}
-- a piece of a wreck in motion: how it moves is one of three ways
type Bit = {
	part: BasePart,
	off: CFrame,
	start: CFrame, -- its pivot at the smash
	hop: Core.Hop?,
	flight: Core.Flight?,
	axis: Vector3?,
	spin: number?, -- radians a second while it flies (hopping pieces)
	len: number?, -- the carrot's length
	finalRot: CFrame?,
	ring: Vector3?, -- the ring's own size, and it grows
	ringAlpha: number?,
	still: boolean?,
	poof: number?, -- seconds until it is gone in the powder (the snow: chunks and the mound)
	size0: Vector3?, -- its size before it shrinks away
	rested: CFrame?, -- its last pivot once it no longer moves
	vanishAt: number?, -- the clock when a settled leftover starts to shrink away (his rule: gone 1 s after)
	gone: boolean?, -- destroyed: nothing more to do
}
type Wreck = { bits: { Bit }, at: number, x: number, z: number, sink: number?, done: boolean }

function MapSnowmen.new(model: Model, entry: any, touch: boolean, root: Instance): Snow?
	local cfg = entry and entry.life and entry.life.snowmen
	local folder = root:FindFirstChild("Snowmen")
	if not cfg or not folder or #Core.problems(cfg) > 0 then
		return nil
	end
	local p: Core.Params = cfg
	-- the ice to keep off: a Config module named by the entry (the floor's own ice cells)
	local maskModule = cfg.ice and script.Parent:FindFirstChild("Config")
	local maskSrc = maskModule and maskModule:FindFirstChild(cfg.ice)
	local mask = if maskSrc and maskSrc:IsA("ModuleScript") then require(maskSrc) :: any else nil
	local function isIce(x: number, z: number): boolean
		return mask ~= nil and RoamLight.isIce(mask, x, z)
	end

	-- the templates: one snowman's pieces per design, the smash's pieces
	local homes: { [BasePart]: CFrame } = {}
	local function template(name: string): Template?
		local t = folder:FindFirstChild(name)
		if not (t and t:IsA("BasePart")) then
			return nil
		end
		if not homes[t] then
			homes[t] = t.CFrame
			t.CFrame = PARK
		end
		local at = t:GetAttribute("HT_At")
		return {
			part = t,
			at = if typeof(at) == "Vector3" then at else Vector3.zero,
			off = offsetOf(t),
		}
	end
	local designs: { { [string]: Template } } = {}
	for _, d in { "A", "B", "C" } do
		local set: { [string]: Template } = {}
		local whole = true
		for _, piece in PIECES do
			local t = template(`Snowman_{d}_{piece}`)
			if t then
				set[piece] = t
			elseif piece ~= "scarf" and piece ~= "hat" then
				whole = false
			end
		end
		if whole then
			table.insert(designs, set)
		end
	end
	local chunkT: { Template } = {}
	for _, n in { "Snowman_Chunk_1", "Snowman_Chunk_2" } do
		local t = template(n)
		if t then
			table.insert(chunkT, t)
		end
	end
	local coalT, ringT = template("Snowman_Coal"), template("Snowman_Ring")
	if #designs == 0 or #chunkT == 0 then
		return nil
	end

	local centre = model:GetPivot().Position
	local floorPart = model:FindFirstChild("Map_Harbour_Floor_Snow", true)
	local floorY = if floorPart and floorPart:IsA("BasePart")
		then floorPart.Position.Y + floorPart.Size.Y / 2
		else centre.Y
	local rng = Random.new()
	local function roll(): number
		return rng:NextNumber()
	end
	local made: { Instance } = {}

	-- the burst's powder and sparkles: one invisible anchor on this client, moved to each smash
	local fxPart = Instance.new("Part")
	fxPart.Name = "SnowmenFx"
	fxPart.Anchored, fxPart.CanCollide, fxPart.CanQuery, fxPart.CanTouch = true, false, false, false
	fxPart.Transparency = 1
	fxPart.Size = Vector3.one
	fxPart.CFrame = PARK
	local powder = Instance.new("ParticleEmitter")
	powder.Name = "Powder"
	powder.Texture = "rbxasset://textures/particles/smoke_main.dds"
	powder.Color = ColorSequence.new(Color3.fromRGB(246, 249, 255))
	powder.LightInfluence = 0.6
	powder.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1.2),
		NumberSequenceKeypoint.new(1, 4.2),
	})
	powder.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.15),
		NumberSequenceKeypoint.new(1, 1),
	})
	powder.Lifetime = NumberRange.new(0.6, 1.1)
	powder.Speed = NumberRange.new(5, 12)
	powder.SpreadAngle = Vector2.new(180, 60)
	powder.Acceleration = Vector3.new(0, -6, 0)
	powder.Drag = 3
	powder.Rate = 0
	powder.Enabled = false
	powder.Parent = fxPart
	local sparkle = Instance.new("ParticleEmitter")
	sparkle.Name = "Sparkles"
	sparkle.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	sparkle.Color = ColorSequence.new(Color3.fromRGB(236, 248, 255))
	sparkle.LightEmission = 0.6
	sparkle.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.45),
		NumberSequenceKeypoint.new(1, 0),
	})
	sparkle.Lifetime = NumberRange.new(0.5, 0.9)
	sparkle.Speed = NumberRange.new(6, 14)
	sparkle.SpreadAngle = Vector2.new(180, 70)
	sparkle.Acceleration = Vector3.new(0, -14, 0)
	sparkle.Rate = 0
	sparkle.Enabled = false
	sparkle.Parent = fxPart
	fxPart.Parent = folder
	table.insert(made, fxPart)

	local standing: { Standing } = {}
	local wrecks: { Wreck } = {}
	local due: { number } = {} -- clocks at which a new one starts rising
	local started = false

	local function taken(): { { number } }
		local list = {}
		for _, s in standing do
			table.insert(list, { s.x, s.z })
		end
		for _, w in wrecks do
			if not w.sink then
				table.insert(list, { w.x, w.z })
			end
		end
		return list
	end

	local function clone(t: Template): BasePart
		local c = t.part:Clone()
		c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
		c.Parent = folder
		table.insert(made, c)
		return c
	end

	local function raise(clock: number?): boolean
		local x, z = Core.pick(p, roll, isIce, taken())
		if not x or not z then
			return false
		end
		local set = designs[1 + math.floor(roll() * #designs)]
		local rootCF = CFrame.new(centre.X + x, floorY, centre.Z + z)
			* CFrame.Angles(0, roll() * 2 * math.pi, 0)
		local s: Standing = { pieces = {}, x = x, z = z, root = rootCF, from = clock }
		for _, name in PIECES do
			local t = set[name]
			if t then
				local c = clone(t)
				table.insert(s.pieces, { name = name, part = c, at = t.at, off = t.off })
				c.CFrame = rootCF * CFrame.new(t.at) * t.off
					+ (if clock then Vector3.new(0, -p.depth, 0) else Vector3.zero)
			end
		end
		table.insert(standing, s)
		return true
	end

	-- a thrown piece, from its CENTRE's frame `start`: it tumbles about its centre and comes to rest with the lowest
	-- point of its turned box just in the snow (never floating, never half under the floor)
	local function hopBit(
		part: BasePart,
		start: CFrame,
		yaw: number,
		up: Core.Range,
		out: Core.Range
	): Bit
		local vx, vy, vz = Core.throw(roll, up, out, yaw, 50)
		local y0 = start.Position.Y - floorY - below(start.Rotation, part.Size)
		return {
			part = part,
			off = CFrame.identity,
			start = start,
			hop = Core.hop(vx, vy, vz, y0, p.chunks.gravity, p.chunks.bounce),
			axis = Vector3.new(roll() - 0.5, roll() - 0.5, roll() - 0.5).Unit,
			spin = 4 + roll() * 9,
		}
	end

	local function smash(k: number, f: Fighter, clock: number)
		local s = table.remove(standing, k) :: Standing
		local here = s.root.Position
		local yaw = math.atan2(here.Z - f.z, here.X - f.x) -- away from the fighter
		local w: Wreck = { bits = {}, at = clock, x = s.x, z = s.z, done = false }
		local nChunks = if touch then p.chunks.phone else p.chunks.count
		for _, piece in s.pieces do
			local pivot = s.root * CFrame.new(piece.at)
			if BALLS[piece.name] then
				-- the ball bursts: it goes, its share of chunks flies from where it was
				local share = math.max(1, math.floor(nChunks * BALLS[piece.name] / 8 + 0.5))
				local r = math.min(piece.part.Size.X, piece.part.Size.Z) / 2
				piece.part:Destroy()
				for _ = 1, share do
					local t = chunkT[1 + math.floor(roll() * #chunkT)]
					local c = clone(t)
					local k2 = p.chunks.size[1] + (p.chunks.size[2] - p.chunks.size[1]) * roll()
					c.Size = t.part.Size * k2 * r
					local from = pivot.Position
						+ Vector3.new(roll() - 0.5, roll() - 0.5, roll() - 0.5) * r
					local bit = hopBit(c, CFrame.new(from), yaw, p.chunks.up, p.chunks.out)
					bit.poof, bit.size0 = p.chunks.poof * (0.7 + 0.6 * roll()), c.Size
					table.insert(w.bits, bit)
				end
			elseif piece.name == "carrot" then
				local len = piece.part.Size.Z
				local fl = Core.carrot(p, roll, yaw, pivot.Position.Y - floorY, len)
				local d = Vector3.new(
					math.sin(fl.tilt) * math.cos(fl.lean),
					-math.cos(fl.tilt),
					math.sin(fl.tilt) * math.sin(fl.lean)
				)
				-- the carrot's tip is its pivot's +z: a frame whose -z (LookVector) is -d puts +z along d
				local finalRot = CFrame.lookAt(
					Vector3.zero,
					-d,
					Vector3.new(math.cos(fl.lean), 0, math.sin(fl.lean))
				)
				table.insert(w.bits, {
					part = piece.part,
					off = piece.off,
					start = pivot,
					flight = fl,
					len = len,
					finalRot = finalRot,
				})
			elseif TOSSED[piece.name] then
				table.insert(
					w.bits,
					hopBit(piece.part, pivot * piece.off, yaw, p.toss.up, p.toss.out)
				)
			else
				-- the mound shrinks away where it stood (his rule: no white stuff left)
				table.insert(w.bits, {
					part = piece.part,
					off = piece.off,
					start = pivot,
					poof = p.moundPoof,
					size0 = piece.part.Size,
				})
			end
		end
		if coalT then
			local head = s.root * CFrame.new(0, 4.6, 0)
			for _ = 1, p.coal do
				local c = clone(coalT)
				table.insert(w.bits, hopBit(c, head, yaw, p.toss.up, p.toss.out))
			end
		end
		if ringT then
			local c = clone(ringT)
			local base = ringT.part.Size
			table.insert(w.bits, {
				part = c,
				off = ringT.off,
				start = CFrame.new(here + Vector3.new(0, 0.15, 0)),
				ring = base,
				ringAlpha = ringT.part.Transparency,
			})
		end
		local k3 = if touch then 0.5 else 1
		fxPart.CFrame = CFrame.new(here + Vector3.new(0, 2.6, 0))
		powder:Emit(math.floor(p.powder * k3))
		sparkle:Emit(math.floor(p.sparkles * k3))
		table.insert(wrecks, w)
		-- too many wrecks: the oldest sinks away into the snow
		local live = 0
		for _, o in wrecks do
			if not o.sink then
				live += 1
			end
		end
		if live > p.wrecks then
			for _, o in wrecks do
				if not o.sink then
					o.sink = clock
					break
				end
			end
		end
		table.insert(due, clock + p.rebuild[1] + (p.rebuild[2] - p.rebuild[1]) * roll())
	end

	local self = {} :: any

	function self.step(_self: Snow, ctx: Ctx)
		local clock = ctx.clock
		local parts, frames = ctx.parts, ctx.frames
		if not started then
			started = true
			for _ = 1, (if touch then p.phone else p.count) do
				raise(nil)
			end
		end
		-- new ones rise where there is room
		for i = #due, 1, -1 do
			if clock >= due[i] then
				table.remove(due, i)
				if not raise(clock) then
					table.insert(due, clock + 2) -- no room yet: try again shortly
				end
			end
		end
		-- the standing: rising ones move; still ones are only checked against the fighters
		for k = #standing, 1, -1 do
			local s = standing[k]
			if s.from then
				local u = (clock - s.from) / p.rise
				local drop = Vector3.new(0, -p.depth * Core.rise(u), 0)
				for _, piece in s.pieces do
					table.insert(parts, piece.part)
					table.insert(frames, s.root * CFrame.new(piece.at) * piece.off + drop)
				end
				if u >= 1 then
					s.from = nil
				end
			else
				local at = s.root.Position
				for _, f in ctx.fighters do
					if Core.hits(p, at.X, at.Y, at.Z, f.x, f.y, f.z) then
						smash(k, f, clock)
						break
					end
				end
			end
		end
		-- the wrecks: flying pieces move until they rest; a sinking wreck goes down and is then gone
		for wi = #wrecks, 1, -1 do
			local w = wrecks[wi]
			local t = clock - w.at
			if w.sink then
				local u = math.clamp((clock - w.sink) / p.melt, 0, 1)
				local down = Vector3.new(0, -p.depth * u * u, 0)
				for _, b in w.bits do
					if b.part.Parent then
						local rest = b.rested or b.start
						table.insert(parts, b.part)
						table.insert(frames, rest * b.off + down)
					end
				end
				if u >= 1 then
					for _, b in w.bits do
						b.part:Destroy()
					end
					table.remove(wrecks, wi)
				end
				continue
			end
			local alive = false
			for _, b in w.bits do
				if b.gone then
					continue
				end
				if b.still and not b.rested then
					b.rested = b.start
				end
				if b.rested then
					-- settled: it stays `vanish` seconds, then shrinks away where it lies and is gone
					if not b.vanishAt then
						b.vanishAt = clock + p.vanish
						b.size0 = b.size0 or b.part.Size
					end
					local u = (clock - (b.vanishAt :: number)) / p.vanishTime
					if u >= 0 then
						local k = Core.poof(u)
						if k <= 0 then
							b.part:Destroy()
							b.gone = true
							continue
						end
						b.part.Size = (b.size0 :: Vector3) * k
					end
					alive = true
					continue
				end
				-- the snow poofs away: it shrinks to nothing inside the powder, then it is gone
				if b.poof then
					local k = Core.poof(t / b.poof)
					if k <= 0 then
						b.part:Destroy()
						b.gone = true
						continue
					end
					b.part.Size = (b.size0 :: Vector3) * k
				end
				local pivot: CFrame
				if b.hop then
					local h = b.hop
					local dx, dy, dz, rest = Core.hopAt(h, t)
					local flying = math.min(t, h.land + h.hop)
					local rot = CFrame.fromAxisAngle(b.axis :: Vector3, (b.spin :: number) * flying)
						* b.start.Rotation
					local y = floorY + dy + below(rot, b.part.Size) - SINK * math.min(t / h.land, 1)
					pivot = CFrame.new(b.start.Position.X + dx, y, b.start.Position.Z + dz) * rot
					if rest and not b.poof then -- a piece that poofs keeps shrinking until it is gone, even at rest
						b.rested = pivot
					end
				elseif b.flight then
					local fl = b.flight
					local dx, dy, dz, u = Core.carrotAt(fl, t)
					local pos = b.start.Position + Vector3.new(dx, dy, dz)
					if u < 1 then
						-- tumbling end over end, turned so it arrives point-first at its tilt
						local rot = b.start.Rotation:Lerp(b.finalRot :: CFrame, u)
							* CFrame.Angles(fl.turns * 2 * math.pi * u, 0, 0)
						pivot = CFrame.new(pos) * rot
					else
						local stuck = (b.len :: number) * (1 - p.carrot.bury)
						local tip = CFrame.new(pos)
							* (b.finalRot :: CFrame)
							* CFrame.new(0, 0, stuck)
						local wob = Core.wobble(fl, t - fl.land)
						pivot = tip * CFrame.Angles(wob, 0, 0) * CFrame.new(0, 0, -stuck)
						-- the carrot's second counts from its landing, so it wobbles and fades within it
						if not b.vanishAt then
							b.vanishAt = clock - (t - fl.land) + p.vanish
							b.size0 = b.part.Size
						end
						local fade = (clock - (b.vanishAt :: number)) / p.vanishTime
						if fade >= 0 then
							local k = Core.poof(fade)
							if k <= 0 then
								b.part:Destroy()
								b.gone = true
								continue
							end
							b.part.Size = (b.size0 :: Vector3) * k
						end
						if wob == 0 and t - fl.land > 0.2 then
							b.rested = pivot
						end
					end
				elseif b.ring then
					local size, alpha = Core.ring(p, t)
					if size and alpha then
						local base = b.ring :: Vector3
						b.part.Size = Vector3.new(size, base.Y, size * base.Z / base.X)
						b.part.Transparency = math.max(alpha, b.ringAlpha or 0)
						pivot = b.start
					else
						b.part:Destroy() -- the ring is gone
						b.gone = true
						continue
					end
				elseif b.poof then
					pivot = b.start -- the mound shrinks where it stands
				else
					b.rested = b.start
					continue
				end
				alive = true
				table.insert(parts, b.part)
				table.insert(frames, pivot * b.off)
			end
			if not alive then
				table.remove(wrecks, wi) -- every piece gone: the wreck is over, its spot free again
			end
		end
	end

	function self.destroy(_self: Snow)
		for t, home in homes do
			if t.Parent then
				t.CFrame = home
			end
		end
		for _, c in made do
			c:Destroy()
		end
		table.clear(made)
		table.clear(standing)
		table.clear(wrecks)
		table.clear(due)
	end

	return self :: Snow
end

return MapSnowmen
