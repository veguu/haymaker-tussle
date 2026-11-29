--!strict
-- MapLifeKinds - the pure rules for the kinds of map life Map 2 brought (owner 2026-11-26/27, The Old Quarry; every
-- motion approved in his Blender preview: design/maps/suite/quarry_life.py, tumbleweed_kit.py, quarry_details.py):
-- the GUSTS that blow leaves and sand across the arena, jackdaws PERCHED on the swinging derrick boom, old ROPES hanging
-- from it, torn BANNERS, the DRIFTING blocks, a hovering KESTREL, DRAGONFLIES darting over the lakes, TUMBLEWEEDS rolling
-- across the floor (batted aside by a fighter who runs into one), and dry TUFTS in the floor's cracks bending away from
-- feet. Shared/MapLifeKinds moves the parts with these, from the map's `life` entry (Config/MapEnvironments).
-- Arena-local Roblox axes: x, y up, z. Core modules require nothing. Specs: tests/MapLifeKinds.spec.luau.

local Kinds = {}

local TAU = 2 * math.pi

--- A steady pseudo-random number 0 to 1 for thing `i`, key `k` (Core/MapLife.rand's: the same every run and client).
function Kinds.rand(i: number, k: number): number
	local x = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
	return x - math.floor(x)
end
local rand = Kinds.rand

local function ease(x: number): number
	local k = math.clamp(x, 0, 1)
	return k * k * (3 - 2 * k)
end

-- ===== gusts =========================================================================================================

export type Gusts = {
	cycle: number, -- seconds: the gusts repeat on this
	list: { { number } }, -- { from, to, strength } in seconds into the cycle
	ramp: number?, -- seconds a gust takes to rise and to die away
}

--- How hard the wind gusts at clock `t`: 0 in the calm, up to the gust's strength (it rises and dies away smoothly).
function Kinds.gust(t: number, g: Gusts): number
	local c = t % g.cycle
	local ramp = g.ramp or 0.6
	for _, s in g.list do
		if c >= s[1] and c <= s[2] then
			return s[3] * ease(math.min((c - s[1]) / ramp, (s[2] - c) / ramp, 1))
		end
	end
	return 0
end

--- The gust that STARTED between clocks `last` (not included) and `t`: its strength, or nil (leaves fly once a gust).
function Kinds.gustStart(last: number, t: number, g: Gusts): number?
	if t <= last or t - last > g.cycle then
		return nil
	end
	local base = math.floor(last / g.cycle) * g.cycle
	for _, at in { base, base + g.cycle } do
		for _, s in g.list do
			local start = at + s[1]
			if start > last and start <= t then
				return s[3]
			end
		end
	end
	return nil
end

-- ===== on the derrick: perched birds, ropes; and banners ===========================================================

--- A perched jackdaw's head bob (radians about its own x) at clock `t`: bird `k` (0-based) on its own beat.
function Kinds.perch(k: number, t: number, bob: number, period: number): number
	return bob * math.sin(t / period * TAU + k)
end

--- Rope `k`'s segment `s` (both 0-based) at clock `t`: its swing (radians about x) and its twist (about the rope's
--- length), each segment a little more than the one above and a little behind it, so the rope ripples.
function Kinds.rope(k: number, s: number, t: number, r: any): (number, number)
	local swing = (r.swing[1] + r.swing[2] * s) * math.sin(t / r.period * TAU + k + 0.6 * s)
	local twist = r.twist * math.sin(t / r.twistPeriod * TAU + 2 * k + s)
	return swing, twist
end

--- A banner's strip `k` (0-based, from the pole out) at clock `t`: its turn about the vertical (radians), each strip
--- wider and later than the one before it, so the cloth waves out from the pole.
function Kinds.strip(k: number, t: number, b: any): number
	return (b.wave[1] + b.wave[2] * k) * math.sin(t / b.period * TAU - b.lag * k)
end

-- ===== drifting blocks ===============================================================================================

--- Drifting block `i` at clock `t`: how far it has risen (studs), how far it has turned (radians about the vertical,
--- a slow steady turn one way) and its tilt (radians), each block on its own rhythm.
function Kinds.block(i: number, t: number, b: any): (number, number, number)
	local amp = b.bob[1] + (b.bob[2] - b.bob[1]) * rand(i, 31)
	local per = b.period / (if rand(i, 32) < 0.5 then 1 else 2)
	local rise = amp * math.sin(t / per * TAU + rand(i, 33) * TAU)
	local way = if rand(i, 34) < 0.5 then -1 else 1
	return rise, way * TAU * b.turn * t / b.period, b.tilt * math.sin(t / b.period * TAU + i)
end

-- ===== the kestrel ===================================================================================================

--- The kestrel at clock `t`: its sway along x and its drop (studs) from where it hovers, and its wings (radians):
--- fast shallow beats while it holds still, a dive and a climb back now and then.
function Kinds.kestrel(t: number, c: any): (number, number, number)
	local q = (t / c.divePeriod) % 1
	local drop = if q > 0.6 and q < 0.85 then c.dive * math.sin((q - 0.6) / 0.25 * math.pi) else 0
	return c.sway * math.sin(t / c.swayPeriod * TAU), -drop, c.amp * math.sin(t * c.flap * TAU)
end

-- ===== dragonflies ===================================================================================================

--- Dragonfly `i`'s stop number `n` round its lake (arena-local offsets from the lake's centre, studs): anywhere over
--- the middle of the water, a little above it.
function Kinds.dartStop(
	i: number,
	n: number,
	radius: number,
	lift: { number }
): (number, number, number)
	local key = i * 131 + n
	return (rand(key, 41) * 2 - 1) * radius * 0.6,
		lift[1] + (lift[2] - lift[1]) * rand(key, 43),
		(rand(key, 42) * 2 - 1) * radius * 0.5
end

--- How long dragonfly `i` hovers at stop `n` (seconds), and how long a dart of `dist` studs takes at `speed`.
function Kinds.dartTimes(
	i: number,
	n: number,
	dist: number,
	hover: { number },
	speed: number
): (number, number)
	return hover[1] + (hover[2] - hover[1]) * rand(i * 131 + n, 44), math.max(0.125, dist / speed)
end

-- ===== tumbleweeds ===================================================================================================
-- tumbleweed_kit.crossing, stepped instead of keyed: blown in over the upwind rim in a short arc, rolling the WHOLE way
-- (never stopping), off the downwind edge and down into the sky. Its own frame: u along the wind, v across it.

export type Tumble = {
	motion: number, -- 1 steady roll, 2 gusty bounds, 3 wander, 4 skip
	u: number,
	v: number,
	y: number, -- the centre's height over the floor
	vy: number,
	heading: number, -- radians off the wind
	t: number,
	groundT: number,
	ph1: number,
	ph2: number,
	hopAt: number,
	skipT: number,
	skipH: number,
	eu: number, -- a bump's push, fading
	ev: number,
	cool: number, -- seconds before it can be bumped again
	done: boolean,
}

--- A new crossing in `motion`, on a random line (cfg.lines) at a small random angle to the wind (cfg.spread).
--- `roll` gives random numbers 0 to 1.
function Kinds.tumbleStart(motion: number, roll: () -> number, cfg: any): Tumble
	local line = cfg.lines[1] + (cfg.lines[2] - cfg.lines[1]) * roll()
	local chord = math.sqrt(math.max(0, cfg.edge * cfg.edge - line * line))
	return {
		motion = motion,
		u = -chord - 6,
		v = line,
		y = cfg.radius + 5,
		vy = 2,
		heading = (roll() * 2 - 1) * cfg.spread,
		t = 0,
		groundT = 0,
		ph1 = roll() * TAU,
		ph2 = roll() * TAU,
		hopAt = 1.5 + 2 * roll(),
		skipT = 0.85 + 0.3 * roll(),
		skipH = 2.4 + 0.8 * roll(),
		eu = 0,
		ev = 0,
		cool = 0,
		done = false,
	}
end

--- The ball's speed (studs a second) and heading (radians off the wind) in its motion at its own time.
local function pace(s: Tumble): (number, number)
	local t, m = s.t, s.motion
	if m == 1 then
		return 17 + 0.8 * math.sin(t * 1.3 + s.ph1), s.heading
	elseif m == 2 then
		local g = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(TAU * t / 6 + s.ph1))
		return 12 + 14 * (g - 0.55) / 0.45, s.heading
	elseif m == 3 then
		return 16 + 4 * math.sin(TAU * t / 5.3 + s.ph1) + 1.5 * math.sin(TAU * t / 2.1 + s.ph2),
			s.heading + 0.32 * math.sin(TAU * t / 8 + s.ph2)
	end
	return 27 + math.sin(t * 2 + s.ph1), s.heading + 0.06 * math.sin(TAU * t / 3 + s.ph2)
end

--- One step of `dt` seconds (at most 1/20; the caller splits longer frames). Returns how far it moved along u and v
--- (studs), from which the caller turns the ball (it spins the way it actually moves).
function Kinds.tumbleStep(s: Tumble, dt: number, roll: () -> number, cfg: any): (number, number)
	local R = cfg.radius
	s.t += dt
	s.cool = math.max(0, s.cool - dt)
	local v, hd = pace(s)
	local hu, hv = math.cos(hd), math.sin(hd)
	local onFloor = math.sqrt(s.u * s.u + s.v * s.v) < cfg.edge + R * 0.5
	local ground = if onFloor then R else -math.huge
	s.vy -= (if s.motion ~= 4 then cfg.gravity else 8 * s.skipH / (s.skipT * s.skipT)) * dt
	s.y += s.vy * dt
	if s.y <= ground then
		s.y = ground
		s.groundT += dt
		local m = s.motion
		if m == 1 then
			s.vy = 0
			s.y = R + 0.28 * math.abs(math.sin(math.pi * (s.u + hu * v * dt) / 5)) -- little bumps over the joints
		elseif m == 2 then
			if s.groundT > 0.12 then
				s.vy, s.groundT = 5 + 9 * (v - 12) / 14, 0
			else
				s.vy = 0
			end
		elseif m == 3 then
			s.vy = 0
			s.y = R
				+ 0.35
					* math.abs(math.sin(math.pi * math.sqrt(s.u * s.u + s.v * s.v) / 4 + s.ph1))
			if s.t > s.hopAt then
				s.vy, s.hopAt = 9, s.t + 2.5 + 2 * roll()
			end
		else
			if s.groundT > 0.06 then
				s.vy, s.groundT = 4 * s.skipH / s.skipT, 0
				s.skipT, s.skipH = 0.85 + 0.3 * roll(), 2.4 + 0.8 * roll()
			else
				s.vy = 0
			end
		end
	end
	local du, dv = (hu * v + s.eu) * dt, (hv * v + s.ev) * dt
	local fade = math.exp(-dt / 1.1)
	s.eu *= fade
	s.ev *= fade
	s.u += du
	s.v += dv
	if s.y < -80 or s.t > 60 then
		s.done = true
	end
	return du, dv
end

--- A fighter at (dx, dz) from the ball's centre (studs, in the ball's u/v frame), `dy` from it in height, moving at
--- (fu, fv) studs a second: if touching, the ball is batted off its path (owner's detail 3: "a tumbleweed a fighter
--- bumps bounces off its path and keeps rolling"): pushed the fighter's way at most of his speed (a light twig ball), a
--- hop, then it rolls on with the wind. A fighter standing still in its way: it bounces off him instead of passing
--- through. Returns whether it was bumped.
function Kinds.tumbleBump(
	s: Tumble,
	dx: number,
	dz: number,
	dy: number,
	fu: number,
	fv: number,
	cfg: any
): boolean
	if s.cool > 0 or s.done then
		return false
	end
	local d = math.sqrt(dx * dx + dz * dz)
	if d > cfg.radius + cfg.touch or dy < -2 or dy > 5 then
		return false
	end
	local speed = math.sqrt(fu * fu + fv * fv)
	local hop
	if speed >= cfg.moving then
		s.eu += fu * cfg.push + 3
		s.ev += fv * cfg.push
		hop = math.clamp(4.9 + 0.158 * speed, cfg.hop[1], cfg.hop[2])
	else
		local au, av = if d > 0.05 then -dx / d else -1, if d > 0.05 then -dz / d else 0
		local v = pace(s)
		s.eu += au * math.max(6, v * 0.6)
		s.ev += av * math.max(6, v * 0.6)
		hop = cfg.hop[1]
	end
	s.vy = math.max(s.vy, hop)
	s.y = math.max(s.y, cfg.radius + 0.05)
	s.cool = 0.35
	return true
end

--- The next motion from a shuffled bag (all four turn up in every few crossings, in a random order); `bag` refills.
function Kinds.nextMotion(bag: { number }, motions: { number }, roll: () -> number): number
	if #bag == 0 then
		for _, m in motions do
			table.insert(bag, math.floor(roll() * (#bag + 1)) + 1, m)
		end
	end
	return table.remove(bag) :: number
end

-- ===== tufts =========================================================================================================

--- The lean a foot at (dx, dz) studs from a tuft pushes it to (radians, along x and z, away from the foot): up to
--- `bend` at the foot, nothing at `reach`.
function Kinds.tuftPush(dx: number, dz: number, reach: number, bend: number): (number, number)
	local d = math.sqrt(dx * dx + dz * dz)
	if d >= reach then
		return 0, 0
	end
	local k = bend * ease(1 - d / reach)
	if d > 0.05 then
		return dx / d * k, dz / d * k
	end
	return k, 0
end

--- A tuft's lean (lx, lz) and its speed (vx, vz) after `dt` seconds on a damped spring toward (tx, tz): under-damped,
--- so it springs back with a small overshoot. Stepped in pieces of at most 1/96 s (stable at any frame rate).
function Kinds.tuftStep(
	lx: number,
	lz: number,
	vx: number,
	vz: number,
	tx: number,
	tz: number,
	dt: number,
	spring: number,
	damping: number
): (number, number, number, number)
	local n = math.max(1, math.ceil(dt * 96))
	local h = dt / n
	local c = 2 * math.sqrt(spring) * damping
	for _ = 1, n do
		vx += ((tx - lx) * spring - vx * c) * h
		vz += ((tz - lz) * spring - vz * c) * h
		lx += vx * h
		lz += vz * h
	end
	return lx, lz, vx, vz
end

-- ===== the config ====================================================================================================

local function num(v: any, lo: number, hi: number): boolean
	return type(v) == "number" and v == v and v >= lo and v <= hi
end

local function pair(v: any, lo: number, hi: number): boolean -- a range: {least, most}
	return type(v) == "table" and #v == 2 and num(v[1], lo, hi) and num(v[2], v[1], hi)
end

local function twoNums(v: any, lo: number, hi: number): boolean -- {base, more each step}
	return type(v) == "table" and #v == 2 and num(v[1], lo, hi) and num(v[2], lo, hi)
end

--- What is wrong with a `life` entry's new kinds (empty when nothing). Gentle, small and cheap: scenery, not a show.
function Kinds.problems(c: any): { string }
	local out = {}
	local g = c.gusts
	if g then
		local ok = num(g.cycle, 4, 120) and type(g.list) == "table" and #g.list > 0
		for _, s in if ok then g.list else {} do
			ok = ok
				and type(s) == "table"
				and num(s[1], 0, g.cycle)
				and num(s[2], s[1], g.cycle)
				and num(s[3], 0, 1)
		end
		if not ok then
			table.insert(out, "gusts: cycle 4-120 s, list of {from, to, strength 0-1} inside it")
		end
		if g.sand and not (num(g.sand.phone, 0, 1)) then
			table.insert(out, "gusts.sand: phone 0-1 (a share of the rate)")
		end
		if
			g.leaves and not (num(g.leaves.count, 0, 40) and num(g.leaves.phone, 0, g.leaves.count))
		then
			table.insert(out, "gusts.leaves: count 0-40 a gust, phone at most that")
		end
		if g.follow and not (num(g.follow.upwind, 0, 300) and num(g.follow.within, 0, 1000)) then
			table.insert(
				out,
				"gusts.follow: upwind 0-300 studs, within 0-1000 studs of the arena's middle"
			)
		end
	end
	local p = c.perches
	if p and not (num(p.bob, 0, 0.5) and num(p.period, 0.5, 20)) then
		table.insert(out, "perches: bob 0-0.5 rad, period 0.5-20 s")
	end
	local r = c.ropes
	if
		r
		and not (
			twoNums(r.swing, 0, 0.6)
			and num(r.period, 1, 30)
			and num(r.twist, 0, 0.5)
			and num(r.twistPeriod, 1, 30)
		)
	then
		table.insert(
			out,
			"ropes: swing {0-0.6, more each segment}, period 1-30 s, twist 0-0.5, twistPeriod 1-30 s"
		)
	end
	local b = c.banners
	if b and not (twoNums(b.wave, 0, 1) and num(b.period, 0.5, 20) and num(b.lag, 0, 3)) then
		table.insert(out, "banners: wave {0-1, more each strip}, period 0.5-20 s, lag 0-3")
	end
	local bl = c.blocks
	if
		bl
		and not (
			pair(bl.bob, 0, 10)
			and num(bl.period, 4, 120)
			and num(bl.turn, 0, 1)
			and num(bl.tilt, 0, 0.3)
		)
	then
		table.insert(
			out,
			"blocks: bob {0-10 studs}, period 4-120 s, turn 0-1 a period, tilt 0-0.3 rad"
		)
	end
	local k = c.kestrel
	if
		k
		and not (
			num(k.sway, 0, 10)
			and num(k.swayPeriod, 0.5, 30)
			and num(k.dive, 0, 40)
			and num(k.divePeriod, 2, 60)
			and num(k.flap, 0, 12)
			and num(k.amp, 0, 1)
		)
	then
		table.insert(
			out,
			"kestrel: sway 0-10, swayPeriod 0.5-30, dive 0-40, divePeriod 2-60, flap 0-12, amp 0-1"
		)
	end
	local d = c.dragonflies
	if d then
		local ok = pair(d.hover, 0.1, 10)
			and num(d.speed, 1, 80)
			and pair(d.lift, 0, 20)
			and num(d.flap, 0, 30)
			and num(d.amp, 0, 1)
			and type(d.lakes) == "table"
		for _, l in if ok then d.lakes else {} do
			ok = ok and type(l.centre) == "table" and #l.centre == 3 and num(l.radius, 1, 200)
		end
		if not ok then
			table.insert(
				out,
				"dragonflies: hover {s}, speed 1-80, lift {studs}, flap 0-30, amp 0-1, lakes {centre, radius}"
			)
		end
	end
	local tw = c.tumbleweeds
	if tw then
		local ok = num(tw.most, 0, 4)
			and pair(tw.gap, 1, 60)
			and pair(tw.lines, -400, 400)
			and num(tw.spread, 0, 1)
			and num(tw.edge, 10, 400)
			and num(tw.radius, 0.3, 5)
			and num(tw.gravity, 5, 200)
			and num(tw.touch, 0, 5)
			and num(tw.push, 0, 2)
			and num(tw.moving, 0, 40)
			and pair(tw.hop, 0, 30)
			and type(tw.motions) == "table"
			and #tw.motions > 0
		for _, m in if ok then tw.motions else {} do
			ok = ok and (m == 1 or m == 2 or m == 3 or m == 4)
		end
		if not ok then
			table.insert(
				out,
				"tumbleweeds: most 0-4 at once, gap/lines/hop pairs, spread, edge, radius, gravity, touch, push, moving, motions 1-4"
			)
		end
	end
	local tf = c.tufts
	if
		tf
		and not (
			num(tf.reach, 0.5, 8)
			and num(tf.bend, 0, math.rad(80))
			and num(tf.spring, 10, 1000)
			and num(tf.damping, 0.05, 2)
			and num(tf.pool, 0, 400)
			and num(tf.phonePool, 0, tf.pool)
			and num(tf.see, 10, 400)
			and num(tf.phone, 0, 1)
		)
	then
		table.insert(
			out,
			"tufts: reach 0.5-8, bend up to 80 degrees, spring, damping, pool 0-400 (phonePool at most that), see, phone 0-1"
		)
	end
	return out
end

return Kinds
