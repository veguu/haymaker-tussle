--!strict
-- MapParticles - the pure rules for MAP 3's PARTICLES, piece 3b (owner 2026-11-28, The Frozen Harbour: "why not just do
-- all of it", then "yeah its good" after watching them play in his Blender; design/maps/suite/harbour_life.py pieces A,
-- B, C, K, M): the falling SNOW and the SPINDRIFT (fixed fields over the map), the CORNICE puffs that blow off the
-- north islands' lips in the gusts, the SPARKLES running down the frozen fall on the preview's own paths, and the
-- BREATH of the fighters nearest the camera. Shared/MapParticles steers the emitters with these, from the map's
-- `life.particles` entry (Config/MapEnvironments). Arena-local Roblox axes: x, y up, z. Core modules require nothing.
-- Specs: tests/MapParticles.spec.luau.

local Particles = {}

--- Whether the moment `at` (seconds into a cycle of `cycle`) came between clocks `last` (not included) and `t`: a puff
--- or a pass that starts then. A step longer than a cycle (a hitch, a reload) starts nothing, so nothing bursts at once.
function Particles.crossed(last: number, t: number, at: number, cycle: number): boolean
	if t <= last or t - last >= cycle then
		return false
	end
	local k = math.floor((last - at) / cycle) + 1 -- the first start after `last`
	return at + k * cycle <= t
end

--- Where in its cycle a thing that starts at `start` and repeats every `cycle` seconds is at clock `t` (0 to cycle).
function Particles.phase(t: number, start: number, cycle: number): number
	return (t - start) % cycle
end

--- A point along keyed `points` at `u` seconds into the pass (`times`, one per point, rising from 0), played linearly
--- as Blender plays its keys; held at the ends.
function Particles.along(
	times: { number },
	points: { { number } },
	u: number
): (number, number, number)
	local n = #times
	if u <= times[1] then
		local p = points[1]
		return p[1], p[2], p[3]
	end
	if u >= times[n] then
		local p = points[n]
		return p[1], p[2], p[3]
	end
	local lo, hi = 1, n
	while hi - lo > 1 do
		local mid = (lo + hi) // 2
		if times[mid] <= u then
			lo = mid
		else
			hi = mid
		end
	end
	local a, b = points[lo], points[hi]
	local k = (u - times[lo]) / (times[hi] - times[lo])
	return a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k
end

--- A steady number 0 to 1 from a name (a fighter breathes on its own beat, the same on every client).
function Particles.beat(name: string): number
	local v = 0
	for i = 1, #name do
		v = (v * 31 + string.byte(name, i)) % 1000003
	end
	return v / 1000003
end

--- The `n` nearest of `dists` (their indices, nearest first; ties by index, so the choice never flickers).
function Particles.nearest(dists: { number }, n: number): { number }
	local order = table.create(#dists)
	for i = 1, #dists do
		order[i] = i
	end
	table.sort(order, function(a: number, b: number): boolean
		if dists[a] ~= dists[b] then
			return dists[a] < dists[b]
		end
		return a < b
	end)
	local out = table.create(math.min(n, #order))
	for i = 1, math.min(n, #order) do
		out[i] = order[i]
	end
	return out
end

local function num(v: any, lo: number, hi: number): boolean
	return type(v) == "number" and v >= lo and v <= hi
end

--- What is wrong with a map's `life.particles` entry (empty: nothing).
function Particles.problems(c: any): { string }
	local out = {}
	if type(c) ~= "table" then
		return { "particles is not a table" }
	end
	for _, key in { "snow", "streaks" } do
		local b = c[key]
		if b ~= nil and (type(b) ~= "table" or not num(b.phone, 0, 1)) then
			table.insert(out, key .. ": { phone = a share 0..1 }")
		elseif b ~= nil and b.prewarm ~= nil and not num(b.prewarm, 0, 30) then
			table.insert(out, key .. ".prewarm: seconds 0..30")
		end
	end
	local g = c.gusts
	if g ~= nil then
		if type(g) ~= "table" or not num(g.cycle, 1, 600) or type(g.list) ~= "table" then
			table.insert(out, "gusts: { cycle, list = { { from, to, strength } } }")
		else
			for i, s in g.list do
				if not (num(s[1], 0, g.cycle) and num(s[2], s[1], g.cycle) and num(s[3], 0, 1)) then
					table.insert(out, `gusts.list[{i}]: from <= to within the cycle, strength 0..1`)
				end
			end
		end
	end
	local f = c.fall
	if
		f ~= nil and (type(f) ~= "table" or not num(f.phone, 0, 64) or not num(f.see, 0, 100000))
	then
		table.insert(out, "fall: { phone (sparkles a phone keeps), see (studs) }")
	end
	local b = c.breath
	if b ~= nil then
		if
			type(b) ~= "table"
			or not num(b.every, 0.2, 30)
			or not num(b.count, 0, 64)
			or not num(b.phone, 0, 64)
		then
			table.insert(out, "breath: { every (seconds), count, phone }")
		elseif not num(b.puffs, 1, 8) or not num(b.reach, 0, 1000) then
			table.insert(out, "breath: puffs 1..8, reach (studs from the camera)")
		end
	end
	return out
end

return Particles
