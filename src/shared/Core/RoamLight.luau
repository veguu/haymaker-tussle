--!strict
-- RoamLight - the pure rules for Map 3's lighthouse light that ROAMS the arena (owner 2026-11-28: "make it so the
-- lighthouse makes it so moves around teh arena randomly ... do what I asked"; 2026-11-29: "light from light tower will
-- light up the arena HUGELY"). Shared/MapBeam draws it; the tunables are a map's `beam` table in Config/MapEnvironments.
--
-- THE PATH: the lamp aims at a new random spot on the floor every `every[1]`..`every[2]` seconds and GLIDES through the
-- spots without ever stopping (a cubic Hermite curve through them, each spot's tangent along the bisector of the hop in
-- and the hop out, at the slower hop's speed: so the curve never doubles back into a cusp, where it would all but
-- stop; the Catmull-Rom tangent did, measured 0.8 studs a second). Every spot is a function of (seed, its index) only,
-- so the path needs no state, never repeats (no loop), and two clients with the same seed and clock see the same
-- light. A new seed (the map's Seq: bumped on every map load) is a new path.
--   * spot times: knot k sits at k * mean + a jitter of at most a quarter of the range each way, so every gap between
--     two spots is inside `every` exactly (the jitters of two neighbours add at most half the range).
--   * no lingering: odd spots are free (uniform over the disc of radius `reach`); each even spot is drawn again (up to
--     8 tries, then the best) until it is at least `hop` studs from BOTH odd neighbours, so every hop is long and the
--     light always travels. If the spots either side of one coincide, its tangent turns across the hop instead of
--     vanishing, so it loops round rather than stopping to reverse.
--   * on the floor: past `reach` the curve's overshoot is eased in (never past `edge`), so the patch stays on the arena.
-- THE GLOW (life D, harbour_life.py piece D): the lantern brightens as the beam turns toward the viewer: `glow` maps the
-- angle at the lamp between the beam and the camera to 0..1.
-- THE ICE (life D): `isIce` reads a floor mask (Config/HarbourIce, the floor picture's ice cells) at an arena-local x, z.
-- Arena-local Roblox axes: x, z (y up, -z north toward the lighthouse). Core modules require nothing.
-- Specs: tests/RoamLight.spec.luau.

local RoamLight = {}

export type Params = {
	every: { number }, -- seconds between spots: { shortest, longest }
	reach: number, -- studs from the centre the spots fall within
	edge: number, -- studs from the centre the patch's centre never passes
	hop: number, -- studs: the shortest hop between two neighbouring spots
}

export type Segment = {
	k: number, -- the knot this segment starts at
	t0: number, -- its start time
	span: number, -- its length in seconds
	ax: number,
	az: number,
	bx: number,
	bz: number,
	-- tangents at both ends, studs per second
	max: number,
	maz: number,
	mbx: number,
	mbz: number,
}

export type Mask = {
	cell: number, -- studs a cell
	size: number, -- cells a side; cell (i, j) covers x from -size*cell/2 + i*cell, z likewise from the north edge
	rows: { string }, -- one hex string a row (4 cells a digit, the lowest bit first), row 1 the NORTH edge (-z)
}

local P31 = 2147483647 -- 2^31 - 1: a Lehmer generator's modulus (products stay exact in a double)
local TAU = 2 * math.pi
local TRIES = 8

local function lehmer(x: number): number
	return (x * 48271) % P31
end

local function stir(h: number, v: number): number
	h = bit32.bxor(h, v % 4294967296) % P31
	if h == 0 then
		h = 1
	end
	h = lehmer(h)
	h = bit32.bxor(h, bit32.rshift(h, 15)) % P31
	return lehmer(if h == 0 then 1 else h)
end

--- A deterministic number in [0, 1) from three whole numbers (a seed, an index, a salt). No engine Random, no sin:
--- exact for indices up to 2^31 (a clock in seconds for decades).
function RoamLight.hash(seed: number, k: number, salt: number): number
	local h = stir(stir(stir(12345, math.floor(seed)), math.floor(k)), math.floor(salt))
	return h / P31
end

local function mean(p: Params): number
	return (p.every[1] + p.every[2]) / 2
end

--- When knot `k` is reached.
function RoamLight.knotTime(p: Params, seed: number, k: number): number
	local jitter = (p.every[2] - p.every[1]) / 4
	return k * mean(p) + (RoamLight.hash(seed, k, 1) * 2 - 1) * jitter
end

local function uniform(p: Params, seed: number, k: number, try: number): (number, number)
	local r = p.reach * math.sqrt(RoamLight.hash(seed, k, 10 + try * 2))
	local a = TAU * RoamLight.hash(seed, k, 11 + try * 2)
	return r * math.cos(a), r * math.sin(a)
end

--- Spot `k` (arena-local x, z), where the light aims at knot k.
function RoamLight.spot(p: Params, seed: number, k: number): (number, number)
	if k % 2 ~= 0 then
		return uniform(p, seed, k, 0)
	end
	local px, pz = uniform(p, seed, k - 1, 0)
	local nx, nz = uniform(p, seed, k + 1, 0)
	local bestX, bestZ, best = 0, 0, -1
	for try = 0, TRIES - 1 do
		local x, z = uniform(p, seed, k, try)
		local d =
			math.min(math.sqrt((x - px) ^ 2 + (z - pz) ^ 2), math.sqrt((x - nx) ^ 2 + (z - nz) ^ 2))
		if d >= p.hop then
			return x, z
		end
		if d > best then
			bestX, bestZ, best = x, z, d
		end
	end
	return bestX, bestZ
end

-- the tangent at knot k (studs a second), from its neighbours and the gaps either side
local function tangent(
	p: Params,
	seed: number,
	k: number,
	x: number,
	z: number,
	gapIn: number,
	gapOut: number
): (number, number)
	local px, pz = RoamLight.spot(p, seed, k - 1)
	local nx, nz = RoamLight.spot(p, seed, k + 1)
	local ix, iz = x - px, z - pz
	local ox, oz = nx - x, nz - z
	local li, lo = math.sqrt(ix * ix + iz * iz), math.sqrt(ox * ox + oz * oz)
	if li < 1e-6 or lo < 1e-6 then
		return 0, 0
	end
	-- the slower hop's speed: the curve never overshoots its chords into a cusp (a near-stop)
	local speed = math.min(li / gapIn, lo / gapOut)
	-- along the bisector of the way in and the way out, so it is never more than 90 degrees off either hop
	local cx, cz = ix / li + ox / lo, iz / li + oz / lo
	local c = math.sqrt(cx * cx + cz * cz)
	if c < 1e-3 then
		-- straight back the way it came: turn across the hop instead (loop round, never stop and reverse)
		cx, cz = -oz, ox
		c = lo
	end
	return cx / c * speed, cz / c * speed
end

--- The segment that starts at knot `k` (its ends, times and tangents), for `eval`.
function RoamLight.segment(p: Params, seed: number, k: number): Segment
	local t0 = RoamLight.knotTime(p, seed, k)
	local t1 = RoamLight.knotTime(p, seed, k + 1)
	local tPrev = RoamLight.knotTime(p, seed, k - 1)
	local t2 = RoamLight.knotTime(p, seed, k + 2)
	local ax, az = RoamLight.spot(p, seed, k)
	local bx, bz = RoamLight.spot(p, seed, k + 1)
	local max, maz = tangent(p, seed, k, ax, az, t0 - tPrev, t1 - t0)
	local mbx, mbz = tangent(p, seed, k + 1, bx, bz, t1 - t0, t2 - t1)
	return {
		k = k,
		t0 = t0,
		span = t1 - t0,
		ax = ax,
		az = az,
		bx = bx,
		bz = bz,
		max = max,
		maz = maz,
		mbx = mbx,
		mbz = mbz,
	}
end

--- The knot whose segment holds time `t`.
function RoamLight.knotAt(p: Params, seed: number, t: number): number
	local k = math.floor(t / mean(p))
	-- a knot is at most a quarter of the range off k * mean, less than half a mean: k - 1, k or k + 1
	if RoamLight.knotTime(p, seed, k) > t then
		return k - 1
	elseif RoamLight.knotTime(p, seed, k + 1) <= t then
		return k + 1
	end
	return k
end

-- past `reach`, ease the distance in so it never passes `edge`
local function onFloor(p: Params, x: number, z: number): (number, number)
	local r = math.sqrt(x * x + z * z)
	if r <= p.reach or r < 1e-9 then
		return x, z
	end
	local room = p.edge - p.reach
	local eased = p.reach + room * (1 - math.exp(-(r - p.reach) / math.max(room, 1e-6)))
	return x / r * eased, z / r * eased
end

--- Where the patch's centre is at time `t` within segment `s` (arena-local x, z).
function RoamLight.eval(p: Params, s: Segment, t: number): (number, number)
	local u = math.clamp((t - s.t0) / s.span, 0, 1)
	local u2, u3 = u * u, u * u * u
	local h00 = 2 * u3 - 3 * u2 + 1
	local h10 = u3 - 2 * u2 + u
	local h01 = -2 * u3 + 3 * u2
	local h11 = u3 - u2
	local x = h00 * s.ax + h10 * s.span * s.max + h01 * s.bx + h11 * s.span * s.mbx
	local z = h00 * s.az + h10 * s.span * s.maz + h01 * s.bz + h11 * s.span * s.mbz
	return onFloor(p, x, z)
end

--- Where the patch's centre is at time `t` (arena-local x, z). The client keeps the segment (`segment`, `eval`) and
--- builds a new one only when `t` passes its end; this does both, for the specs.
function RoamLight.at(p: Params, seed: number, t: number): (number, number)
	return RoamLight.eval(p, RoamLight.segment(p, seed, RoamLight.knotAt(p, seed, t)), t)
end

--- The lantern's glow, 0..1, from the angle in degrees at the lamp between the beam and the camera: 1 when the beam
--- points at the viewer, falling to 0 at `wide` degrees, eased by `power` (piece D cubed the facing).
function RoamLight.glow(angle: number, wide: number, power: number): number
	local g = math.clamp(1 - angle / math.max(wide, 1e-6), 0, 1)
	return g ^ power
end

--- Is arena-local (x, z) on ice in `mask`? Off the mask is not ice.
function RoamLight.isIce(mask: Mask, x: number, z: number): boolean
	local half = mask.size * mask.cell / 2
	local i = math.floor((x + half) / mask.cell)
	local j = math.floor((z + half) / mask.cell)
	if i < 0 or j < 0 or i >= mask.size or j >= mask.size then
		return false
	end
	local row = mask.rows[j + 1]
	if not row then
		return false
	end
	local digit = tonumber(string.sub(row, i // 4 + 1, i // 4 + 1), 16)
	return digit ~= nil and bit32.btest(digit, bit32.lshift(1, i % 4))
end

--- What is wrong with a `beam` table's path numbers (empty when nothing).
function RoamLight.problems(p: any): { string }
	local out = {}
	if type(p) ~= "table" then
		return { "not a table" }
	end
	local e = p.every
	if
		type(e) ~= "table"
		or type(e[1]) ~= "number"
		or type(e[2]) ~= "number"
		or e[1] < 0.5
		or e[2] < e[1]
		or e[2] > 30
	then
		table.insert(out, "every must be { shortest, longest } seconds, 0.5 to 30")
	end
	if type(p.reach) ~= "number" or p.reach <= 0 then
		table.insert(out, "reach must be above 0")
	end
	if type(p.edge) ~= "number" or type(p.reach) ~= "number" or p.edge < p.reach then
		table.insert(out, "edge must be at least reach")
	end
	if type(p.hop) ~= "number" or p.hop < 0 or (type(p.reach) == "number" and p.hop > p.reach) then
		table.insert(out, "hop must be 0 to reach")
	end
	return out
end

return RoamLight
