--!strict
-- RoamLight - the pure rules for Map 3's lighthouse light that ROAMS the arena (owner 2026-11-28: "make it so the
-- lighthouse makes it so moves around teh arena randomly ... do what I asked"; 2026-11-29: "light from light tower will
-- light up the arena HUGELY"; then, on the first build: "i dont want the light to be like, glitching, it should be smooth
-- conisistently"). Shared/MapBeam draws it; the tunables are a map's `beam` table in Config/MapEnvironments.
--
-- THE PATH, A STEADY GLIDE: the patch moves at ONE constant `speed` and STEERS toward a new random spot every
-- `every[1]`..`every[2]` seconds, its heading turning at most `turn` degrees a second and that turn rate itself easing
-- in and out (`turnAccel`), so it never surges, brakes, stops or snaps round: smooth arcs at a steady pace. (The first
-- build passed exactly THROUGH each spot on a Hermite curve, so every random hop set its own speed: measured 22 to 85
-- studs a second, with a hard bend at each spot; he saw it as glitching.)
--   * the spots: knot k at k * mean + a jitter of at most a quarter of the range each way (every gap inside `every`);
--     odd spots uniform over the disc of radius `reach`, each even one at least `hop` from both odd neighbours, so the
--     aim keeps moving across the arena. A function of (seed, index) only: no loop, ever. It aims at a spot, it does not
--     have to reach it; within `arrive` studs it holds its heading until the next one.
--   * on the floor: past `reach` (looking 1.5 s ahead) the aim bends toward the middle, fully at `edge`, so the patch
--     turns back inside; `place` clamps to `edge` as a last guard (the specs never see it needed).
--   * the walk is stepped at a FIXED `STEP` from a start on a 30 s grid of the clock, so clients that start together walk
--     the same path; the client draws between two steps (`place`), so it is smooth at any frame rate.
-- THE GLOW (life D, harbour_life.py piece D): the lantern brightens as the beam turns toward the viewer: `glow` maps the
-- angle at the lamp between the beam and the camera to 0..1.
-- THE ICE (life D): `isIce` reads a floor mask (Config/HarbourIce, the floor picture's ice cells) at an arena-local x, z.
-- Arena-local Roblox axes: x, z (y up, -z north toward the lighthouse). Core modules require nothing.
-- Specs: tests/RoamLight.spec.luau.

local RoamLight = {}

export type Params = {
	every: { number }, -- seconds between new aims: { shortest, longest }
	reach: number, -- studs from the centre the spots fall within; past it the aim bends inward
	edge: number, -- studs from the centre the patch's centre never passes
	hop: number, -- studs: the shortest hop between two neighbouring spots
	speed: number?, -- studs a second, constant (45)
	turn: number?, -- degrees a second at most (100)
	turnAccel: number?, -- degrees a second, a second: how fast the turn itself eases in and out (300)
	arrive: number?, -- studs: this close to its spot it stops steering until the next (25)
}

export type Walk = {
	t: number, -- clock time of this step
	x: number,
	z: number,
	heading: number, -- radians, 0 = +x, turning toward +z
	turnRate: number, -- radians a second
	k: number, -- the knot it is aiming at
	tx: number, -- that knot's spot
	tz: number,
}

export type Mask = {
	cell: number, -- studs a cell
	size: number, -- cells a side; cell (i, j) covers x from -size*cell/2 + i*cell, z likewise from the north edge
	rows: { string }, -- one hex string a row (4 cells a digit, the lowest bit first), row 1 the NORTH edge (-z)
}

RoamLight.STEP = 1 / 30 -- seconds a walk step
RoamLight.GRID = 30 -- a walk starts at a multiple of this many seconds of the clock

local P31 = 2147483647 -- 2^31 - 1: a Lehmer generator's modulus (products stay exact in a double)
local TAU = 2 * math.pi
local TRIES = 8
local LOOK = 1.5 -- seconds ahead it checks the floor's edge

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

--- When knot `k` is reached (the light takes aim at spot k).
function RoamLight.knotTime(p: Params, seed: number, k: number): number
	local jitter = (p.every[2] - p.every[1]) / 4
	return k * mean(p) + (RoamLight.hash(seed, k, 1) * 2 - 1) * jitter
end

--- The knot whose aim holds at time `t`.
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

local function uniform(p: Params, seed: number, k: number, try: number): (number, number)
	local r = p.reach * math.sqrt(RoamLight.hash(seed, k, 10 + try * 2))
	local a = TAU * RoamLight.hash(seed, k, 11 + try * 2)
	return r * math.cos(a), r * math.sin(a)
end

--- Spot `k` (arena-local x, z), where the light aims from knot k.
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

local function wrap(a: number): number
	return (a + math.pi) % TAU - math.pi
end

--- A walk at time `t`, as if it had just passed the previous spot heading for the current one.
function RoamLight.start(p: Params, seed: number, t: number): Walk
	local k = RoamLight.knotAt(p, seed, t)
	local x, z = RoamLight.spot(p, seed, k - 1)
	local tx, tz = RoamLight.spot(p, seed, k)
	return {
		t = t,
		x = x,
		z = z,
		heading = math.atan2(tz - z, tx - x),
		turnRate = 0,
		k = k,
		tx = tx,
		tz = tz,
	}
end

--- The walk one step of `dt` seconds on (a new table; `w` is not changed).
function RoamLight.advance(p: Params, seed: number, w: Walk, dt: number): Walk
	local speed = p.speed or 45
	local maxTurn = math.rad(p.turn or 100)
	local accel = math.rad(p.turnAccel or 300)
	local arrive = p.arrive or 25
	local k, tx, tz = w.k, w.tx, w.tz
	local nk = RoamLight.knotAt(p, seed, w.t)
	if nk ~= k then
		k = nk
		tx, tz = RoamLight.spot(p, seed, k)
	end
	-- where it wants to head: its spot, or straight on once there
	local dx, dz = tx - w.x, tz - w.z
	local want = if dx * dx + dz * dz > arrive * arrive then math.atan2(dz, dx) else w.heading
	-- near the floor's edge (looking 1.5 s ahead) the aim bends toward the middle, fully at `edge`
	local ax = w.x + math.cos(w.heading) * speed * LOOK
	local az = w.z + math.sin(w.heading) * speed * LOOK
	local ra = math.sqrt(ax * ax + az * az)
	if ra > p.reach then
		local pull = math.clamp((ra - p.reach) / math.max(p.edge - p.reach, 1e-6), 0, 1)
		local inward = math.atan2(-w.z, -w.x)
		want = want + wrap(inward - want) * pull
	end
	-- the turn eases toward what is wanted, its rate and its change of rate both limited
	local err = wrap(want - w.heading)
	local wantRate = math.clamp(err * 3, -maxTurn, maxTurn)
	local turnRate = w.turnRate + math.clamp(wantRate - w.turnRate, -accel * dt, accel * dt)
	local heading = wrap(w.heading + turnRate * dt)
	return {
		t = w.t + dt,
		x = w.x + math.cos(heading) * speed * dt,
		z = w.z + math.sin(heading) * speed * dt,
		heading = heading,
		turnRate = turnRate,
		k = k,
		tx = tx,
		tz = tz,
	}
end

--- Where to draw the patch's centre a share `u` (0..1) of the way from step `a` to the next step `b`; never past `edge`.
function RoamLight.place(p: Params, a: Walk, b: Walk, u: number): (number, number)
	local x = a.x + (b.x - a.x) * u
	local z = a.z + (b.z - a.z) * u
	local r = math.sqrt(x * x + z * z)
	if r > p.edge then
		x, z = x / r * p.edge, z / r * p.edge
	end
	return x, z
end

--- Does this client light the patch with the moving SpotLight? Not without a `light` table, not on phones when
--- `light.phone` is false, and not where the player's graphics slider (`saved`, 1..10; nil on Automatic) is below
--- `light.minSlider`: Roblox's lowest-quality lighting moved the light in lagging blocks (map3s-2, measured).
function RoamLight.useLight(light: any, saved: number?, touch: boolean): boolean
	if type(light) ~= "table" then
		return false
	end
	if touch and light.phone == false then
		return false
	end
	return saved == nil or saved >= (light.minSlider or 2)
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

local function between(v: any, lo: number, hi: number): boolean
	return v == nil or (type(v) == "number" and v >= lo and v <= hi)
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
	if not between(p.speed, 5, 150) then
		table.insert(out, "speed must be 5 to 150 studs a second")
	end
	if not between(p.turn, 10, 720) then
		table.insert(out, "turn must be 10 to 720 degrees a second")
	end
	if not between(p.turnAccel, 10, 3600) then
		table.insert(out, "turnAccel must be 10 to 3600")
	end
	if not between(p.arrive, 0, 100) then
		table.insert(out, "arrive must be 0 to 100 studs")
	end
	return out
end

return RoamLight
