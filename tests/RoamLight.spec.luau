--!strict
local RoamLight = require("../src/shared/Core/RoamLight")

local P: RoamLight.Params = {
	every = { 1.8, 3.6 },
	reach = 120,
	edge = 122,
	hop = 60,
	speed = 45,
	turn = 100,
	turnAccel = 300,
	arrive = 25,
}
local SEEDS = { 1, 2, 7, 33, 404, 9001, 123457 }

local function dist(ax: number, az: number, bx: number, bz: number): number
	return math.sqrt((ax - bx) ^ 2 + (az - bz) ^ 2)
end

return {
	["the hash is spread over [0, 1) and neighbours don't follow each other"] = function()
		local n, sum, corr = 4000, 0, 0
		local prev = RoamLight.hash(5, 0, 3)
		for k = 1, n do
			local h = RoamLight.hash(5, k, 3)
			assert(h >= 0 and h < 1, `out of range: {h}`)
			sum += h
			corr += (h - 0.5) * (prev - 0.5)
			prev = h
		end
		local mean = sum / n
		assert(math.abs(mean - 0.5) < 0.03, `mean {mean}`)
		assert(math.abs(corr / n / (1 / 12)) < 0.08, `neighbours correlate: {corr / n * 12}`)
		assert(
			RoamLight.hash(5, 2 ^ 30, 3) ~= RoamLight.hash(5, 2 ^ 30 + 1, 3),
			"big indices still differ"
		)
	end,

	["every gap between two spots is inside `every`"] = function()
		for _, seed in SEEDS do
			for k = -50, 400 do
				local gap = RoamLight.knotTime(P, seed, k + 1) - RoamLight.knotTime(P, seed, k)
				assert(gap >= 1.8 - 1e-9 and gap <= 3.6 + 1e-9, `gap {gap} at seed {seed} knot {k}`)
			end
		end
		-- and at a server clock's size (seconds since 1970 / the mean gap)
		local k = math.floor(1.8e9 / 2.7)
		local gap = RoamLight.knotTime(P, 3, k + 1) - RoamLight.knotTime(P, 3, k)
		assert(gap >= 1.8 - 1e-6 and gap <= 3.6 + 1e-6, `gap {gap} at a big clock`)
	end,

	["spots stay inside reach and every hop is long (the light always travels)"] = function()
		local short, total, worst = 0, 0, math.huge
		for _, seed in SEEDS do
			local px, pz = RoamLight.spot(P, seed, -1)
			for k = 0, 600 do
				local x, z = RoamLight.spot(P, seed, k)
				assert(math.sqrt(x * x + z * z) <= P.reach + 1e-9, "a spot outside reach")
				local d = dist(x, z, px, pz)
				worst = math.min(worst, d)
				total += 1
				if d < P.hop then
					short += 1
				end
				px, pz = x, z
			end
		end
		assert(short / total < 0.005, `{short} of {total} hops shorter than hop`)
		assert(worst >= 0.5 * P.hop, `shortest hop {worst}`)
	end,

	["knotAt finds the aim that holds t"] = function()
		for _, seed in SEEDS do
			for i = 0, 2000 do
				local t = i * 0.731 - 40
				local k = RoamLight.knotAt(P, seed, t)
				assert(RoamLight.knotTime(P, seed, k) <= t + 1e-9, "starts after t")
				assert(RoamLight.knotTime(P, seed, k + 1) > t, "ends before t")
			end
		end
	end,

	["a steady glide: one speed, turns that ease in and out, never stops, stays on the floor"] = function()
		local step = RoamLight.STEP
		local speed, maxTurn, accel =
			P.speed :: number, math.rad(P.turn :: number), math.rad(P.turnAccel :: number)
		local farthest, nearest = 0, math.huge
		local quadrants = {}
		for _, seed in SEEDS do
			for _, t0 in { 0, math.floor(1.8e9 / RoamLight.GRID) * RoamLight.GRID } do
				local w = RoamLight.start(P, seed, t0)
				for _ = 1, 3 * 60 * 30 do -- three minutes
					local n = RoamLight.advance(P, seed, w, step)
					local d = dist(w.x, w.z, n.x, n.z)
					assert(math.abs(d - speed * step) < 1e-9, `the speed changed: {d / step}`)
					local turned =
						math.abs((n.heading - w.heading + math.pi) % (2 * math.pi) - math.pi)
					assert(
						turned <= maxTurn * step + 1e-9,
						`a snap turn: {math.deg(turned / step)} degrees a second`
					)
					assert(
						math.abs(n.turnRate - w.turnRate) <= accel * step + 1e-9,
						"the turn rate jumped"
					)
					local r = math.sqrt(n.x * n.x + n.z * n.z)
					assert(r <= P.edge, `left the floor: {r} at seed {seed}`)
					farthest = math.max(farthest, r)
					nearest = math.min(nearest, r)
					quadrants[(if n.x > 0 then 1 else 0) + (if n.z > 0 then 2 else 0)] = true
					w = n
				end
			end
		end
		assert(farthest > 0.75 * P.reach, `it never goes out toward the edge: {farthest}`)
		assert(nearest < 0.25 * P.reach, `it never crosses the middle: {nearest}`)
		assert(
			quadrants[0] and quadrants[1] and quadrants[2] and quadrants[3],
			"it roams every quarter"
		)
	end,

	["drawn between two steps it never jumps"] = function()
		local a = RoamLight.start(P, 5, 300)
		local b = RoamLight.advance(P, 5, a, RoamLight.STEP)
		local lx, lz = RoamLight.place(P, a, b, 0)
		assert(dist(lx, lz, a.x, a.z) < 1e-9)
		for i = 1, 10 do
			local x, z = RoamLight.place(P, a, b, i / 10)
			assert(
				dist(x, z, lx, lz) <= (P.speed :: number) * RoamLight.STEP / 10 + 1e-9,
				"uneven between steps"
			)
			lx, lz = x, z
		end
		assert(dist(lx, lz, b.x, b.z) < 1e-9)
	end,

	["a seed is its own path, and the path never loops"] = function()
		local a = RoamLight.start(P, 11, 600)
		local b = RoamLight.start(P, 11, 600)
		local c = RoamLight.start(P, 12, 600)
		local apart = 0
		for _ = 1, 30 * 60 do
			a = RoamLight.advance(P, 11, a, RoamLight.STEP)
			b = RoamLight.advance(P, 11, b, RoamLight.STEP)
			c = RoamLight.advance(P, 12, c, RoamLight.STEP)
			assert(a.x == b.x and a.z == b.z, "the same seed and start: the same light")
			if dist(a.x, a.z, c.x, c.z) > 20 then
				apart += 1
			end
		end
		assert(apart > 30 * 60 * 0.8, "another seed is another path")
		-- the aims never repeat: a run of 12 spots never comes back in 2,000 knots
		local first = {}
		for k = 0, 11 do
			first[k] = { RoamLight.spot(P, 11, k) }
		end
		for shift = 1, 2000 do
			local match = true
			for k = 0, 11 do
				local x, z = RoamLight.spot(P, 11, k + shift)
				if dist(x, z, first[k][1], first[k][2]) > 1 then
					match = false
					break
				end
			end
			assert(not match, `the path repeats after {shift} spots`)
		end
	end,

	["the lantern glows most when the beam points at the viewer"] = function()
		assert(RoamLight.glow(0, 12, 2) == 1)
		assert(RoamLight.glow(12, 12, 2) == 0)
		assert(RoamLight.glow(30, 12, 2) == 0)
		local last = 1
		for a = 0, 12, 0.5 do
			local g = RoamLight.glow(a, 12, 2)
			assert(g <= last + 1e-12, "falls as the beam turns away")
			last = g
		end
	end,

	["isIce reads the mask's cells (row 1 the north edge, the lowest bit the west cell)"] = function()
		-- 8 x 8 cells of 2 studs: x and z from -8 to 8; ice at cell (i 0, j 0) and (i 5, j 7)
		local mask: RoamLight.Mask = {
			cell = 2,
			size = 8,
			rows = { "10", "00", "00", "00", "00", "00", "00", "02" },
		}
		assert(RoamLight.isIce(mask, -7.5, -7.5), "north-west cell")
		assert(not RoamLight.isIce(mask, -5.5, -7.5), "its east neighbour")
		assert(RoamLight.isIce(mask, 3, 7), "cell i 5 on the south row")
		assert(not RoamLight.isIce(mask, 1, 7))
		assert(not RoamLight.isIce(mask, -20, 0), "off the mask")
	end,

	["Map 3's ice mask: the stream where harbour_floor drew it, north up (-z)"] = function()
		local mask: any = require("../src/shared/Config/HarbourIce")
		-- the stream's middle line at Blender (41.8, -56.2) and (-18.7, 56.2): the game's z is -Blender y
		assert(RoamLight.isIce(mask, 41.8, 56.2), "the stream's south bend")
		assert(RoamLight.isIce(mask, -18.7, -56.2), "the stream's north bend")
		assert(not RoamLight.isIce(mask, 41.8, -56.2), "not mirrored north to south")
		assert(not RoamLight.isIce(mask, -18.7, 56.2))
		local ice, inside = 0, 0
		for i = 0, 179 do
			for j = 0, 179 do
				local x, z = -179 + 2 * i, -179 + 2 * j
				if x * x + z * z < 176 * 176 then
					inside += 1
					if RoamLight.isIce(mask, x, z) then
						ice += 1
					end
				end
			end
		end
		local share = ice / inside
		assert(share > 0.17 and share < 0.22, `ice share {share}`)
	end,

	["every map's beam is sound and its whole patch stays on the floor"] = function()
		local Envs: any = require("../src/shared/Config/MapEnvironments")
		local any = false
		for id, entry in Envs.Maps do
			local b = entry.beam
			if b then
				any = true
				local bad = RoamLight.problems(b)
				assert(#bad == 0, `{id}: {table.concat(bad, "; ")}`)
				local pc = b.patch or {}
				local radius = math.max(pc.radius or 45, (pc.noLight and pc.noLight.radius) or 0)
				assert(
					b.edge + radius <= entry.arena.semiX,
					`{id}: the patch's disc can leave the floor`
				)
				assert(type(b.lamp) == "table" and #b.lamp == 3, `{id}: lamp is not 3 numbers`)
				assert(
					b.every[1] == 1.8 and b.every[2] == 3.6,
					`{id}: the owner's 1.8-3.6 s between spots`
				)
			end
		end
		assert(any, "the harbour has its beam")
	end,

	["the moving spotlight is off on phones and at the lowest graphics setting, on everywhere else"] = function()
		local light = { phone = false, minSlider = 2 }
		assert(RoamLight.useLight(light, nil, false), "a computer on Automatic")
		assert(
			RoamLight.useLight(light, 10, false) and RoamLight.useLight(light, 2, false),
			"graphics 2 and up"
		)
		assert(
			not RoamLight.useLight(light, 1, false),
			"graphics 1: its light moved in lagging blocks"
		)
		assert(not RoamLight.useLight(light, nil, true), "phones: the disc alone")
		assert(
			RoamLight.useLight({ minSlider = 2 }, 5, true),
			"phones keep it unless `phone` is false"
		)
		assert(not RoamLight.useLight(nil, 10, false), "no light table, no light")
	end,

	["problems catches a bad beam path"] = function()
		assert(#RoamLight.problems(P) == 0)
		assert(#RoamLight.problems({ every = { 3, 1 }, reach = 10, edge = 20, hop = 5 }) > 0)
		assert(#RoamLight.problems({ every = { 1, 3 }, reach = 30, edge = 20, hop = 5 }) > 0)
		assert(#RoamLight.problems({ every = { 1, 3 }, reach = 30, edge = 40, hop = 50 }) > 0)
		assert(#RoamLight.problems(nil) > 0)
	end,
}
