--!strict
local RoamLight = require("../src/shared/Core/RoamLight")

local P: RoamLight.Params = { every = { 1.8, 3.6 }, reach = 120, edge = 140, hop = 60 }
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

	["knotAt finds the segment that holds t"] = function()
		for _, seed in SEEDS do
			for i = 0, 2000 do
				local t = i * 0.731 - 40
				local k = RoamLight.knotAt(P, seed, t)
				assert(RoamLight.knotTime(P, seed, k) <= t + 1e-9, "starts after t")
				assert(RoamLight.knotTime(P, seed, k + 1) > t, "ends before t")
			end
		end
	end,

	["it glides: continuous, passes each spot, never stops, never leaves the floor"] = function()
		local dt = 1 / 30
		local slowest, fastest, farthest = math.huge, 0, 0
		for _, seed in SEEDS do
			local lx, lz = RoamLight.at(P, seed, 100)
			for i = 1, 30 * 120 do -- two minutes at 30 frames a second
				local t = 100 + i * dt
				local x, z = RoamLight.at(P, seed, t)
				local v = dist(x, z, lx, lz) / dt
				slowest = math.min(slowest, v)
				fastest = math.max(fastest, v)
				farthest = math.max(farthest, math.sqrt(x * x + z * z))
				lx, lz = x, z
			end
			for k = 40, 80 do
				local t = RoamLight.knotTime(P, seed, k)
				local sx, sz = RoamLight.spot(P, seed, k)
				local x, z = RoamLight.at(P, seed, t)
				assert(dist(x, z, sx, sz) < 1e-6, "passes through its spot")
				-- both segments meet there
				local ex, ez = RoamLight.eval(P, RoamLight.segment(P, seed, k - 1), t)
				assert(dist(x, z, ex, ez) < 1e-6, "a jump between segments")
			end
		end
		assert(farthest <= P.edge + 1e-9, `left the floor: {farthest}`)
		assert(slowest > 8, `it all but stopped: {slowest} studs a second`)
		assert(fastest < 250, `a jump: {fastest} studs a second`)
	end,

	["a seed is its own path, and the path never loops"] = function()
		local same = 0
		for i = 0, 200 do
			local t = i * 0.37
			local ax, az = RoamLight.at(P, 11, t)
			local bx, bz = RoamLight.at(P, 11, t)
			assert(ax == bx and az == bz, "the same seed and clock: the same light")
			local cx, cz = RoamLight.at(P, 12, t)
			if dist(ax, az, cx, cz) < 1 then
				same += 1
			end
		end
		assert(same < 10, "another seed is another path")
		-- no repeat at any shift of the knots: a run of 12 spots never comes back in 2,000 knots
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

	["problems catches a bad beam path"] = function()
		assert(#RoamLight.problems(P) == 0)
		assert(#RoamLight.problems({ every = { 3, 1 }, reach = 10, edge = 20, hop = 5 }) > 0)
		assert(#RoamLight.problems({ every = { 1, 3 }, reach = 30, edge = 20, hop = 5 }) > 0)
		assert(#RoamLight.problems({ every = { 1, 3 }, reach = 30, edge = 40, hop = 50 }) > 0)
		assert(#RoamLight.problems(nil) > 0)
	end,
}
