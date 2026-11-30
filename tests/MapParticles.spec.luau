--!strict
local Particles = require("../src/shared/Core/MapParticles")
local Gusts = require("../src/shared/Core/MapLifeKinds")
local Data = require("../src/shared/Config/HarbourParticles")
local MapEnvironments = require("../src/shared/Config/MapEnvironments")

local function near(a: number, b: number, eps: number?): boolean
	return math.abs(a - b) <= (eps or 1e-6)
end

local function cfg(): any
	return MapEnvironments.Maps.harbour.life.particles
end

return {
	["Map 3's particle config has no problems, and a broken one does"] = function()
		local c = cfg()
		local p = Particles.problems(c)
		assert(#p == 0, table.concat(p, "; "))
		assert(c.data == "HarbourParticles")
		assert(
			MapEnvironments.Maps.harbour.life.smoke.phone == 8,
			"phones keep the 8 nearest chimneys"
		)
		assert(#Particles.problems({ snow = { phone = 2 } }) > 0, "a phone share past 1 is caught")
		assert(
			#Particles.problems({ snow = { phone = 0.25 } }) == 0,
			"a fixed field needs only its phone share"
		)
		assert(
			#Particles.problems({ snow = { phone = 0.25, prewarm = 99 } }) > 0,
			"a prewarm past 30 s is caught"
		)
		assert((cfg().snow.prewarm or 0) > 0, "it is already snowing when the map appears")
		assert(
			#Particles.problems({ gusts = { cycle = 10, list = { { 4, 2, 1 } } } }) > 0,
			"a gust that ends before it starts is caught"
		)
		assert(#Particles.problems({ breath = { every = 2.5 } }) > 0, "breath needs its counts")
		assert(#Particles.problems(nil) == 1)
	end,

	["the gusts are the preview's: three in 30 s, calm between"] = function()
		local g = cfg().gusts
		assert(Gusts.gust(0.5, g) == 0, "calm before the first")
		assert(near(Gusts.gust(4, g), 1), "the first gust full")
		assert(near(Gusts.gust(12.5, g), 0.6), "the second at 0.6")
		assert(near(Gusts.gust(22, g), 0.9), "the third at 0.9")
		assert(Gusts.gust(17, g) == 0 and Gusts.gust(28, g) == 0, "calm between and after")
		assert(near(Gusts.gust(34, g), Gusts.gust(4, g)), "it repeats every 30 s")
	end,

	["a moment in a cycle is crossed once a cycle, never twice, never after a hitch"] = function()
		local count = 0
		local t = 0
		while t < 90 do
			local nt = t + 1 / 60
			if Particles.crossed(t, nt, 2.8333, 30) then
				count += 1
			end
			t = nt
		end
		assert(count == 3, `crossed {count} times in 90 s (3 expected)`)
		assert(Particles.crossed(2.8, 2.9, 2.8333, 30), "crossed inside the step")
		assert(not Particles.crossed(2.8333, 2.9, 2.8333, 30), "the step's start is not included")
		assert(Particles.crossed(2.7, 2.8333, 2.8333, 30), "the step's end is included")
		assert(Particles.crossed(32.7, 32.9, 2.8333, 30), "a later cycle")
		assert(
			not Particles.crossed(0, 31, 2.8333, 30),
			"a step longer than a cycle starts nothing"
		)
		assert(not Particles.crossed(5, 5, 2.8333, 30), "no time, no start")
		assert(Particles.crossed(-0.1, 0.1, 0, 2.5), "at the cycle's start")
	end,

	["the sparkle paths: the preview's 8, each falling down the ice in small steps, none past its cycle"] = function()
		assert(#Data.fall == 8, `{#Data.fall} paths (8 expected)`)
		for _, p in Data.fall do
			assert(#p.times == #p.points and #p.points >= 8, p.name .. ": too few points")
			assert(p.times[1] == 0, p.name .. ": starts at 0")
			for i = 2, #p.times do
				assert(p.times[i] > p.times[i - 1], p.name .. ": times rise")
				local a, b = p.points[i - 1], p.points[i]
				local step = math.sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2 + (a[3] - b[3]) ^ 2)
				assert(
					step < 15,
					`{p.name}: a {step}-stud step (the preview's snap to the pool is left out)`
				)
				assert(b[2] < a[2] + 0.01, p.name .. ": it only runs down")
			end
			assert(
				p.times[#p.times] <= p.life and p.life < p.cycle,
				p.name .. ": shows within its cycle"
			)
			assert(p.start >= 0 and p.start < p.cycle, p.name .. ": starts within its cycle")
			assert(p.size > 0.5 and p.size < 2, p.name .. ": the preview's size")
		end
	end,

	["a point along a path is the keys played linearly, held at the ends"] = function()
		local times = { 0, 1, 3 }
		local points = { { 0, 10, 0 }, { 2, 8, 0 }, { 2, 0, 4 } }
		local x, y, z = Particles.along(times, points, 0.5)
		assert(near(x, 1) and near(y, 9) and near(z, 0))
		x, y, z = Particles.along(times, points, 2)
		assert(near(x, 2) and near(y, 4) and near(z, 2))
		x, y, z = Particles.along(times, points, -1)
		assert(near(x, 0) and near(y, 10) and near(z, 0), "held at the start")
		x, y, z = Particles.along(times, points, 9)
		assert(near(x, 2) and near(y, 0) and near(z, 4), "held at the end")
		assert(near(Particles.phase(7.5, 1.25, 5), 1.25))
		assert(near(Particles.phase(0, 1.25, 5), 3.75))
	end,

	["breath: each fighter its own steady beat; the nearest picked without flicker"] = function()
		local a, b = Particles.beat("Bot_01"), Particles.beat("Bot_02")
		assert(a >= 0 and a < 1 and b >= 0 and b < 1)
		assert(a ~= b, "two fighters breathe on different beats")
		assert(Particles.beat("Bot_01") == a, "the same every time")
		local pick = Particles.nearest({ 30, 10, 20, 10, 50 }, 3)
		assert(
			#pick == 3 and pick[1] == 2 and pick[2] == 4 and pick[3] == 3,
			"nearest first, ties by order"
		)
		assert(#Particles.nearest({ 5 }, 4) == 1, "fewer fighters than places")
		local c = cfg().breath
		assert(c.phone <= c.count and c.puffs >= 1, "phones breathe fewer")
	end,
}
