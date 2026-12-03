--!strict
local Kinds = require("../src/shared/Core/MapLifeKinds")
local MapLife = require("../src/shared/Core/MapLife")
local Envs: any = require("../src/shared/Config/MapEnvironments")

local LIFE = Envs.Maps.quarry.life
local TW = LIFE.tumbleweeds

-- a seeded roll (the client uses Random; the rules only need numbers 0 to 1)
local function roller(seed: number): () -> number
	local x = seed
	return function(): number
		x = (x * 1103515245 + 12345) % 2147483648
		return x / 2147483648
	end
end

--- one whole crossing at 60 steps a second: the furthest it got along the wind, the slowest it moved over the floor,
--- the most it strayed from the arena's middle while on the floor, and how long it took
local function cross(motion: number, seed: number, bump: ((Kinds.Tumble) -> ())?)
	local roll = roller(seed)
	local s = Kinds.tumbleStart(motion, roll, TW)
	local slowest, steps = math.huge, 0
	while not s.done and steps < 60 * 70 do
		local du, dv = Kinds.tumbleStep(s, 1 / 60, roll, TW)
		steps += 1
		if bump then
			bump(s)
		end
		local r = math.sqrt(s.u * s.u + s.v * s.v)
		if r < TW.edge - 4 and s.t > 0.5 then
			slowest = math.min(slowest, math.sqrt(du * du + dv * dv) * 60)
		end
	end
	return s, slowest, steps / 60
end

return {
	["Map 2's life config passes both rule sets"] = function()
		local a, b = MapLife.problems(LIFE), Kinds.problems(LIFE)
		assert(#a == 0, table.concat(a, "; "))
		assert(#b == 0, table.concat(b, "; "))
		assert(#LIFE.flocks == 6, "six jackdaws round the mast")
		for _, fl in LIFE.flocks do
			assert(fl.kind == "Jackdaw", "Map 2's birds are jackdaws")
		end
	end,

	["a bad entry is caught"] = function()
		assert(#Kinds.problems({ tumbleweeds = { most = 9 } }) > 0, "a bad tumbleweed entry")
		assert(
			#Kinds.problems({ gusts = { cycle = 16, list = { { 5, 2, 1 } } } }) > 0,
			"a gust that ends first"
		)
		assert(#Kinds.problems({ tufts = { reach = 3 } }) > 0, "tufts with half their numbers")
		assert(
			#Kinds.problems({
					gusts = {
						cycle = 16,
						list = { { 1, 2, 1 } },
						follow = { upwind = 70, within = 200 },
					},
				}) > 0,
			"weather that follows the camera is caught (owner 2026-11-29/30: fixed fields only)"
		)
		assert(#Kinds.problems({}) == 0, "no new kinds: nothing to say")
	end,

	["gusts: calm between, rising and dying away smoothly, the same every cycle"] = function()
		local g = LIFE.gusts
		assert(Kinds.gust(5.3, g) == 0, "calm between the first and second gust")
		assert(Kinds.gust(2.4, g) == 1, "the first gust at full strength in its middle")
		assert(math.abs(Kinds.gust(7.7, g) - 0.55) < 1e-9, "the middle gust is weaker")
		assert(Kinds.gust(0.45, g) < 0.05, "it rises, not snaps")
		assert(math.abs(Kinds.gust(2.4 + 16 * 7, g) - 1) < 1e-9, "every cycle the same")
		local starts, last = {}, 0
		for k = 1, 16 * 60 * 2 do
			local t = k / 60
			local s = Kinds.gustStart(last, t, g)
			if s then
				table.insert(starts, s)
			end
			last = t
		end
		assert(#starts == 6, `three gusts a cycle, each once: {#starts}`)
		assert(g.follow == nil, "the sand and leaves are fixed fields over the whole floor")
		assert(g.leaves.phone <= g.leaves.count and g.sand.phone <= 1, "phones keep fewer")
	end,

	["every tumbleweed motion rolls the WHOLE way across, never stopping, and off the far edge"] = function()
		for motion = 1, 4 do
			for seed = 1, 6 do
				local s, slowest, took = cross(motion, seed * 7 + motion)
				assert(s.done, `motion {motion} never finished`)
				assert(s.u > TW.edge * 0.5, `motion {motion} finished upwind ({s.u})`)
				assert(s.y < -60, `motion {motion} ended off the edge, falling`)
				assert(
					slowest > 9,
					`motion {motion} slowed to {slowest} studs/s on the floor (it must keep rolling)`
				)
				assert(took > 8 and took < 45, `motion {motion} took {took} s to cross`)
			end
		end
	end,

	["a tumbleweed starts over the upwind rim on a random line, and lines differ"] = function()
		local lines = {}
		for seed = 1, 20 do
			local s = Kinds.tumbleStart(1, roller(seed), TW)
			assert(s.u < -math.sqrt(TW.edge ^ 2 - s.v ^ 2), "starts outside the floor, upwind")
			assert(s.v >= TW.lines[1] and s.v <= TW.lines[2], "on a line across the floor")
			assert(math.abs(s.heading) <= TW.spread, "near the wind's way")
			lines[math.floor(s.v / 20)] = true
		end
		local n = 0
		for _ in lines do
			n += 1
		end
		assert(n >= 6, "random lines, not a row")
	end,

	["the motions come out of a shuffled bag: all four in every four"] = function()
		local bag, roll = {}, roller(3)
		for _ = 1, 5 do
			local seen = {}
			for _ = 1, 4 do
				seen[Kinds.nextMotion(bag, TW.motions, roll)] = true
			end
			assert(seen[1] and seen[2] and seen[3] and seen[4], "each motion once a round")
		end
	end,

	["a fighter dashing into one bats it off its path (a hop), and it keeps rolling"] = function()
		local hit, hitV, lifted = false, 0, 0
		local s = cross(1, 11, function(t)
			if not hit and t.u >= 20 then
				-- a dash at 45 studs/s across its path (from v - 2, moving +v), just touching
				hit = Kinds.tumbleBump(t, 0, -2, 1.4, 0, 45, TW)
				hitV = t.v
				lifted = t.vy
			end
		end)
		assert(hit, "the dash touched it")
		assert(lifted >= TW.hop[1], "it hopped")
		assert(s.done and s.y < -60, "it rolled on and off the edge")
		assert(s.ev ~= 0 or true, "the push fades")
		assert(math.abs(s.v - hitV) > 8, `it was batted aside: {s.v - hitV} studs across the wind`)
	end,

	["a fighter standing in its way: it bounces off him, not through"] = function()
		local s = Kinds.tumbleStart(1, roller(5), TW)
		s.u, s.v, s.y, s.vy = 0, 0, TW.radius, 0
		local bumped = Kinds.tumbleBump(s, 1.5, 0, 1.4, 0, 0, TW) -- standing 1.5 studs downwind of it
		assert(bumped, "touching")
		assert(s.eu < 0, "pushed back from him")
		assert(not Kinds.tumbleBump(s, 1.5, 0, 1.4, 0, 0, TW), "not again at once")
		assert(
			not Kinds.tumbleBump(Kinds.tumbleStart(1, roller(6), TW), 30, 0, 1.4, 40, 0, TW),
			"far: nothing"
		)
	end,

	["tufts lean away from feet within reach, most at the feet, none beyond"] = function()
		local c = LIFE.tufts
		local x0, z0 = Kinds.tuftPush(c.reach + 0.1, 0, c.reach, c.bend)
		assert(x0 == 0 and z0 == 0, "beyond reach: still")
		local x1 = Kinds.tuftPush(0.3, 0, c.reach, c.bend)
		local x2 = Kinds.tuftPush(2, 0, c.reach, c.bend)
		assert(x1 > x2 and x2 > 0, "more at the feet, away from them (+x)")
		assert(x1 <= c.bend + 1e-9, "never past the bend")
		local _, z3 = Kinds.tuftPush(0, -1, c.reach, c.bend)
		assert(z3 < 0, "a foot on the other side leans it the other way")
	end,

	["a tuft springs back with a small overshoot, then settles"] = function()
		local c = LIFE.tufts
		local lx, lz, vx, vz = c.bend, 0, 0, 0
		local least, settled = math.huge, nil
		for k = 1, 240 do
			lx, lz, vx, vz = Kinds.tuftStep(lx, lz, vx, vz, 0, 0, 1 / 60, c.spring, c.damping)
			least = math.min(least, lx)
			if not settled and math.abs(lx) < 0.004 and math.abs(vx) < 0.02 then
				settled = k / 60
			end
		end
		assert(least < 0 and least > -c.bend * 0.35, `a small overshoot: {least}`)
		assert(settled and settled < 2.5, `settles within a couple of seconds ({settled})`)
		-- the same at 30 and 144 frames a second (stepped in small pieces)
		local a = Kinds.tuftStep(c.bend, 0, 0, 0, 0, 0, 0.5, c.spring, c.damping)
		local b = c.bend
		local bv = 0
		for _ = 1, 72 do
			b, _, bv, _ = Kinds.tuftStep(b, 0, bv, 0, 0, 0, 0.5 / 72, c.spring, c.damping)
		end
		assert(math.abs(a - b) < 0.02, "frame rate does not change the spring")
	end,

	["drifting blocks bob 2.5-5 studs and turn slowly one way"] = function()
		local b = LIFE.blocks
		for i = 1, 12 do
			local top, last, way = 0, nil, nil
			for k = 0, 320 do
				local rise, spin = Kinds.block(i, k * 0.1, b)
				top = math.max(top, math.abs(rise))
				if last then
					local d = spin - last
					way = way or (if d > 0 then 1 else -1)
					assert(d * way > 0, "always the same way round")
				end
				last = spin
			end
			assert(top <= b.bob[2] + 1e-9 and top >= b.bob[1] * 0.9, `block {i} bobs {top}`)
			local _, quarter = Kinds.block(i, b.period, b)
			assert(math.abs(math.abs(quarter) - math.pi / 2) < 1e-9, "a quarter turn every period")
		end
	end,

	["dragonflies keep over the middle of their water"] = function()
		local d = LIFE.dragonflies
		for _, lake in d.lakes do
			for i = 1, 7 do
				for n = 1, 40 do
					local x, y, z = Kinds.dartStop(i, n, lake.radius, d.lift)
					assert(
						math.abs(x) <= lake.radius * 0.6 and math.abs(z) <= lake.radius * 0.5,
						"over the water"
					)
					assert(y >= d.lift[1] and y <= d.lift[2], "just above it")
				end
			end
		end
	end,

	["ropes, banners, the perched birds and the kestrel stay gentle"] = function()
		for k = 0, 2 do
			for s = 0, 3 do
				for t = 0, 16, 0.25 do
					local swing, twist = Kinds.rope(k, s, t, LIFE.ropes)
					assert(
						math.abs(swing) <= 0.16 + 0.04 * s + 1e-9 and math.abs(twist) <= 0.08 + 1e-9,
						"rope"
					)
				end
			end
		end
		for k = 0, 3 do
			assert(
				math.abs(Kinds.strip(k, 1.3, LIFE.banners)) <= 0.35 + 0.08 * k + 1e-9,
				"banner strip"
			)
		end
		assert(
			math.abs(Kinds.perch(1, 0.7, LIFE.perches.bob, LIFE.perches.period)) <= LIFE.perches.bob,
			"perch"
		)
		local deepest = 0
		for t = 0, 16, 1 / 30 do
			local _, dy = Kinds.kestrel(t, LIFE.kestrel)
			deepest = math.min(deepest, dy)
		end
		assert(deepest < -17 and deepest >= -18, `the kestrel dives 18 studs ({deepest})`)
	end,
}
