--!strict
-- Snowmen - the rules of Map 3's ARENA SNOWMEN (owner 2026-11-28 and 2026-12-04, `Arena Maps.md` "SNOWMEN ON SOME ISLANDS"
-- and "THE ARENA SNOWMEN: EACH PLAYER HIS OWN"): a few hero snowmen at random spots on the snow, never on the ice, a new
-- set each time the map loads, EACH CLIENT ITS OWN (nothing is sent between players). A fighter who runs into one SMASHES
-- it: the balls burst into chunks that hop and settle, the hat, arms and scarf are thrown, and the CARROT spins up and
-- lands point-first, stuck at a RANDOM TILT, with a cartoony wobble, a different flight every time; a new snowman rises
-- out of the snow somewhere else a few seconds later. Shared/MapSnowmen plays these rules on the client.
-- Arena-local Roblox axes: x, z (y up, -z north). Core modules require nothing; `roll` is any 0..1 source (the client
-- uses Random, the specs a seeded one). Specs: tests/Snowmen.spec.luau.

local Snowmen = {}

export type Range = { number }

export type Params = {
	count: number, -- standing at once
	phone: number, -- standing at once on a phone
	within: Range, -- studs from the arena's centre a snowman may stand: { nearest, furthest }
	gap: number, -- studs between two snowmen (standing or a wreck) at least
	iceClear: number, -- studs of snow kept between a snowman's centre and any ice
	reach: number, -- studs (across the floor) a fighter must come to smash one
	height: number, -- studs a fighter's root may be above a standing one's (3 over the floor) and still smash it
	rebuild: Range, -- seconds after a smash before a new one starts rising elsewhere
	rise: number, -- seconds a new one takes to rise out of the snow
	depth: number, -- studs below the floor a new one starts
	wrecks: number, -- wrecks kept on the floor at once; past it the oldest sinks away
	melt: number, -- seconds a wreck takes to sink away
	carrot: {
		up: Range, -- studs a second, straight up at the smash
		out: Range, -- studs a second, away from the fighter
		spread: number, -- degrees either side of straight away
		gravity: number, -- studs a second, a second
		turns: Range, -- whole tumbles in the air
		tilt: Range, -- degrees from upright it rests at, once stuck (never dead straight: his rule)
		bury: number, -- of its length, how deep the point goes in
		wobble: { number }, -- { degrees at first, decay a second, swings a second }
	},
	chunks: {
		count: number,
		phone: number,
		up: Range,
		out: Range,
		size: Range, -- of the chunk template's size
		gravity: number,
		bounce: number, -- of the landing speed kept for one hop
		poof: number, -- seconds a chunk flies before it is gone in the powder (his rule: no white stuff left)
	},
	toss: { up: Range, out: Range }, -- the hat, the arms, the scarf
	coal: number, -- coal bits thrown
	ring: { grow: number, size: Range }, -- the snow ring: seconds it grows, studs across from and to
	moundPoof: number, -- seconds the snow mound takes to shrink away at the smash
	vanish: number, -- seconds a leftover piece (carrot, hat, arms, scarf, coal) stays once it has settled
	vanishTime: number, -- seconds it then takes to shrink away
	powder: number, -- powder puffs in the burst
	sparkles: number,
	see: number, -- studs: farther from the camera than this, a standing snowman is not checked or moved
}

export type Hop = {
	vx: number,
	vy: number,
	vz: number,
	g: number,
	bounce: number,
	y0: number, -- height above where it rests
	land: number, -- seconds to the first landing
	vy2: number, -- the hop's upward speed after it
	hop: number, -- seconds the hop lasts
}

export type Flight = {
	vx: number,
	vy: number,
	vz: number,
	g: number,
	land: number, -- seconds until the point is in the snow
	tilt: number, -- radians from upright, resting
	lean: number, -- radians (yaw): the way it leans
	turns: number, -- whole tumbles in the air
	wob: number, -- radians, the first swing
	decay: number,
	freq: number, -- radians a second
}

local function between(roll: () -> number, r: Range): number
	return r[1] + (r[2] - r[1]) * roll()
end

--- the problems in a snowmen entry ({} when it is good); MapLife skips the snowmen when there is any
function Snowmen.problems(p: any): { string }
	local out = {}
	local function num(v: any, name: string, lo: number?)
		if type(v) ~= "number" or v ~= v or (lo and v < lo) then
			table.insert(out, name .. " must be a number" .. (if lo then " >= " .. lo else ""))
		end
	end
	local function range(v: any, name: string, lo: number?)
		if
			type(v) ~= "table"
			or type(v[1]) ~= "number"
			or type(v[2]) ~= "number"
			or v[2] < v[1]
		then
			table.insert(out, name .. " must be { low, high }")
		elseif lo and v[1] < lo then
			table.insert(out, name .. " must start at " .. lo .. " or more")
		end
	end
	if type(p) ~= "table" then
		return { "snowmen must be a table" }
	end
	num(p.count, "count", 0)
	num(p.phone, "phone", 0)
	range(p.within, "within", 0)
	num(p.gap, "gap", 0)
	num(p.iceClear, "iceClear", 0)
	num(p.reach, "reach", 0)
	num(p.height, "height", 0)
	range(p.rebuild, "rebuild", 0)
	num(p.rise, "rise", 0.05)
	num(p.depth, "depth", 0)
	num(p.wrecks, "wrecks", 1)
	num(p.melt, "melt", 0.05)
	num(p.coal, "coal", 0)
	num(p.powder, "powder", 0)
	num(p.sparkles, "sparkles", 0)
	num(p.see, "see", 0)
	num(p.moundPoof, "moundPoof", 0.05)
	num(p.vanish, "vanish", 0)
	num(p.vanishTime, "vanishTime", 0.05)
	local c = p.carrot
	if type(c) ~= "table" then
		table.insert(out, "carrot must be a table")
	else
		range(c.up, "carrot.up", 0.1)
		range(c.out, "carrot.out", 0)
		num(c.spread, "carrot.spread", 0)
		num(c.gravity, "carrot.gravity", 1)
		range(c.turns, "carrot.turns", 0)
		range(c.tilt, "carrot.tilt", 1) -- never dead straight
		num(c.bury, "carrot.bury", 0)
		if type(c.wobble) ~= "table" or #c.wobble ~= 3 then
			table.insert(out, "carrot.wobble must be { degrees, decay, swings }")
		end
	end
	local k = p.chunks
	if type(k) ~= "table" then
		table.insert(out, "chunks must be a table")
	else
		num(k.count, "chunks.count", 0)
		num(k.phone, "chunks.phone", 0)
		range(k.up, "chunks.up", 0)
		range(k.out, "chunks.out", 0)
		range(k.size, "chunks.size", 0.05)
		num(k.gravity, "chunks.gravity", 1)
		num(k.bounce, "chunks.bounce", 0)
		num(k.poof, "chunks.poof", 0.05)
	end
	if type(p.toss) ~= "table" then
		table.insert(out, "toss must be a table")
	else
		range(p.toss.up, "toss.up", 0)
		range(p.toss.out, "toss.out", 0)
	end
	if type(p.ring) ~= "table" then
		table.insert(out, "ring must be a table")
	else
		num(p.ring.grow, "ring.grow", 0.05)
		range(p.ring.size, "ring.size", 0)
	end
	return out
end

--- true when no ice lies within `r` studs (a square) of x, z: `isIce` is read every 1 stud (the mask's cells are 2)
function Snowmen.clear(isIce: (number, number) -> boolean, x: number, z: number, r: number): boolean
	local n = math.ceil(r)
	for dx = -n, n do
		for dz = -n, n do
			if isIce(x + dx, z + dz) then
				return false
			end
		end
	end
	return true
end

--- a random spot on the snow for a new snowman, `gap` from every spot in `taken` ({ x, z } pairs), or nil after `tries`
function Snowmen.pick(
	p: Params,
	roll: () -> number,
	isIce: (number, number) -> boolean,
	taken: { { number } },
	tries: number?
): (number?, number?)
	local lo, hi = p.within[1], p.within[2]
	for _ = 1, tries or 60 do
		-- even over the area: the radius from the square root of an even share between lo^2 and hi^2
		local r = math.sqrt(lo * lo + (hi * hi - lo * lo) * roll())
		local a = roll() * 2 * math.pi
		local x, z = r * math.cos(a), r * math.sin(a)
		local ok = true
		for _, t in taken do
			local dx, dz = x - t[1], z - t[2]
			if dx * dx + dz * dz < p.gap * p.gap then
				ok = false
				break
			end
		end
		if ok and Snowmen.clear(isIce, x, z, p.iceClear) then
			return x, z
		end
	end
	return nil, nil
end

--- is a fighter at (fx, fy, fz) smashing a snowman at (x, y, z) (y = the floor under it)?
function Snowmen.hits(
	p: Params,
	x: number,
	y: number,
	z: number,
	fx: number,
	fy: number,
	fz: number
): boolean
	local dx, dz = fx - x, fz - z
	return dx * dx + dz * dz <= p.reach * p.reach and fy - y <= p.height + 3 and fy > y - 1
end

--- a velocity thrown away from the fighter: `yaw` (radians, atan2(dz, dx) of fighter -> snowman) spread either side
function Snowmen.throw(
	roll: () -> number,
	up: Range,
	out: Range,
	yaw: number,
	spread: number
): (number, number, number)
	local a = yaw + math.rad(spread) * (roll() * 2 - 1)
	local s = between(roll, out)
	return math.cos(a) * s, between(roll, up), math.sin(a) * s
end

--- when a thing thrown up at `vy` from `y0` above its resting height comes down to it (seconds)
function Snowmen.landing(y0: number, vy: number, g: number): number
	-- y0 + vy t - g t^2 / 2 = 0, the later root
	local d = vy * vy + 2 * g * math.max(y0, 0)
	return (vy + math.sqrt(d)) / g
end

--- a thrown piece (a chunk, the hat, an arm) that lands, makes one hop and rests
function Snowmen.hop(vx: number, vy: number, vz: number, y0: number, g: number, bounce: number): Hop
	local land = Snowmen.landing(y0, vy, g)
	local vy2 = (g * land - vy) * bounce -- the landing speed, turned up and cut
	return {
		vx = vx,
		vy = vy,
		vz = vz,
		g = g,
		bounce = bounce,
		y0 = y0,
		land = land,
		vy2 = vy2,
		hop = 2 * vy2 / g,
	}
end

--- where a hopping piece is `t` seconds after the smash: x, y (above its resting height), z from where it started,
--- and whether it has come to rest
function Snowmen.hopAt(h: Hop, t: number): (number, number, number, boolean)
	if t < h.land then
		return h.vx * t, h.y0 + h.vy * t - h.g * t * t / 2, h.vz * t, false
	end
	local x, z = h.vx * h.land, h.vz * h.land
	local s = math.min(t - h.land, h.hop)
	local k = h.bounce -- it skids on less fast after the landing
	x += h.vx * k * s
	z += h.vz * k * s
	return x, math.max(h.vy2 * s - h.g * s * s / 2, 0), z, t - h.land >= h.hop
end

--- the carrot's flight: thrown away from the fighter, tumbling `turns` times, landing point-first at a random tilt
--- toward a random side, wobbling. `y0`: its root's height above the floor when smashed; `len`: its length
function Snowmen.carrot(p: Params, roll: () -> number, yaw: number, y0: number, len: number): Flight
	local c = p.carrot
	local vx, vy, vz = Snowmen.throw(roll, c.up, c.out, yaw, c.spread)
	local tilt = math.rad(between(roll, c.tilt))
	-- it lands when its root is as high as a point stuck `bury` of its length into the snow at that tilt
	local rest = len * (1 - c.bury) * math.cos(tilt)
	return {
		vx = vx,
		vy = vy,
		vz = vz,
		g = c.gravity,
		land = Snowmen.landing(y0 - rest, vy, c.gravity),
		tilt = tilt,
		lean = roll() * 2 * math.pi,
		turns = math.floor(between(roll, c.turns) + 0.5),
		wob = math.rad(c.wobble[1]) * (0.75 + 0.5 * roll()),
		decay = c.wobble[2],
		freq = c.wobble[3] * 2 * math.pi,
	}
end

--- where the carrot's root is `t` s after the smash (x, y, z from its start) and how far through its turn it is (0..1)
function Snowmen.carrotAt(f: Flight, t: number): (number, number, number, number)
	local s = math.min(t, f.land)
	local u = s / f.land
	return f.vx * s, f.vy * s - f.g * s * s / 2, f.vz * s, u
end

--- the stuck carrot's wobble, radians, `since` seconds after it landed (0 once it has settled)
function Snowmen.wobble(f: Flight, since: number): number
	if since <= 0 then
		return 0
	end
	local a = f.wob * math.exp(-f.decay * since)
	if a < 0.002 then
		return 0
	end
	return a * math.sin(f.freq * since)
end

--- a new snowman rising: how far below its place it is, 0..1 of `depth`, `u` (0..1) through the rise: it overshoots a
--- little and settles (the snow pushed up and packed)
function Snowmen.rise(u: number): number
	if u >= 1 then
		return 0
	end
	local v = math.max(u, 0) - 1
	local s = 0.8 -- the overshoot: about 2% of `depth` above its place (1.4 floated it half a stud: a pop)
	return -(v * v * ((s + 1) * v + s)) -- 1 at u = 0, a small dip past 0 near the end, 0 at u = 1
end

--- how big a piece that poofs away still is, `u` (0..1) through its time: it holds, then shrinks fast to nothing
function Snowmen.poof(u: number): number
	if u >= 1 then
		return 0
	end
	local v = math.max(u, 0)
	return 1 - v * v * v
end

--- the snow ring's size `t` seconds after the smash, and how see-through (0..1), nil once it is gone
function Snowmen.ring(p: Params, t: number): (number?, number?)
	local g = p.ring.grow
	if t >= g * 1.6 then
		return nil, nil
	end
	local u = math.min(t / g, 1)
	local e = 1 - (1 - u) * (1 - u)
	return p.ring.size[1] + (p.ring.size[2] - p.ring.size[1]) * e,
		math.clamp(0.25 + 0.75 * (t / (g * 1.6)), 0, 1)
end

return Snowmen
