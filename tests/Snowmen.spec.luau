--!strict
local Snowmen = require("../src/shared/Core/Snowmen")
local RoamLight = require("../src/shared/Core/RoamLight")
local MapLife = require("../src/shared/Core/MapLife")
local Envs: any = require("../src/shared/Config/MapEnvironments")
local Ice: any = require("../src/shared/Config/HarbourIce")

local P: Snowmen.Params = Envs.Maps.harbour.life.snowmen

-- a seeded roll (the client uses Random; the rules only need numbers 0 to 1)
local function roller(seed: number): () -> number
	local x = seed
	return function(): number
		x = (x * 1103515245 + 12345) % 2147483648
		return x / 2147483648
	end
end

local function isIce(x: number, z: number): boolean
	return RoamLight.isIce(Ice, x, z)
end

return {
	["the snowy map's snowmen entry passes its rules and MapLife's"] = function()
		local bad = Snowmen.problems(P)
		assert(#bad == 0, table.concat(bad, "; "))
		local life = MapLife.problems(Envs.Maps.harbour.life)
		assert(#life == 0, table.concat(life, "; "))
		assert(#Snowmen.problems({ count = 5 }) > 0, "a broken entry must be caught")
	end,

	["a set is picked on the snow: in range, apart, never on or next to the ice"] = function()
		local onIce = 0
		for x = -170, 170, 2 do
			for z = -170, 170, 2 do
				if isIce(x, z) then
					onIce += 1
				end
			end
		end
		assert(onIce > 1000, "the ice mask reads as ice somewhere (" .. onIce .. " cells)")
		for seed = 1, 40 do
			local roll = roller(seed)
			local taken = {}
			for _ = 1, P.count do
				local x, z = Snowmen.pick(P, roll, isIce, taken)
				assert(x and z, "no room for a snowman, seed " .. seed)
				local r = math.sqrt(x * x + z * z)
				assert(r >= P.within[1] - 1e-6 and r <= P.within[2] + 1e-6, "out of range: " .. r)
				assert(Snowmen.clear(isIce, x, z, P.iceClear), "next to the ice")
				for _, t in taken do
					local d = math.sqrt((x - t[1]) ^ 2 + (z - t[2]) ^ 2)
					assert(d >= P.gap - 1e-6, "too close: " .. d)
				end
				table.insert(taken, { x, z })
			end
		end
	end,

	["a fighter smashes it only when close and not far above"] = function()
		assert(Snowmen.hits(P, 0, 0, 0, 2, 3, 1.5), "close, standing")
		assert(not Snowmen.hits(P, 0, 0, 0, 4, 3, 0), "a stud out of reach")
		assert(not Snowmen.hits(P, 0, 0, 0, 0, 3 + P.height + 1, 0), "flying over")
	end,

	["the carrot lands point-first at a random tilt, never straight, a different flight each time"] = function()
		local len, y0 = 1.3, 4.76
		local seen: { [string]: boolean } = {}
		local lo, hi = math.huge, 0
		for seed = 1, 60 do
			local f = Snowmen.carrot(P, roller(seed), 0.7, y0, len)
			local deg = math.deg(f.tilt)
			lo, hi = math.min(lo, deg), math.max(hi, deg)
			assert(
				deg >= P.carrot.tilt[1] - 1e-6 and deg <= P.carrot.tilt[2] + 1e-6,
				"tilt " .. deg
			)
			-- at landing its root is where a carrot stuck at that tilt has it
			local _, dy, _, u = Snowmen.carrotAt(f, f.land)
			local rest = len * (1 - P.carrot.bury) * math.cos(f.tilt)
			assert(math.abs(y0 + dy - rest) < 1e-6, "lands at the right height")
			assert(u == 1, "its turn is done when it lands")
			assert(f.land > 0.4 and f.land < 2, "a short cartoony flight: " .. f.land)
			seen[string.format("%.2f %.2f %.2f", f.tilt, f.lean, f.vx)] = true
		end
		local n = 0
		for _ in seen do
			n += 1
		end
		assert(n == 60, "every flight its own")
		assert(hi - lo > 15, "the tilts spread over the range")
	end,

	["the stuck carrot wobbles and settles"] = function()
		local f = Snowmen.carrot(P, roller(3), 0, 4.76, 1.3)
		assert(Snowmen.wobble(f, 0) == 0)
		local early = 0
		for i = 1, 20 do
			early = math.max(early, math.abs(Snowmen.wobble(f, i / 60)))
		end
		assert(early > math.rad(5), "a visible wobble")
		assert(Snowmen.wobble(f, 3) == 0, "settled after 3 s")
	end,

	["a thrown piece lands, hops once and rests on the floor"] = function()
		local h = Snowmen.hop(5, 10, -3, 2.5, P.chunks.gravity, P.chunks.bounce)
		local _, yLand = Snowmen.hopAt(h, h.land)
		assert(math.abs(yLand) < 1e-6, "touches down at its resting height")
		local _, yUp = Snowmen.hopAt(h, h.land + h.hop / 2)
		assert(yUp > 0.05, "the hop lifts it")
		local x1, y1, z1, rest = Snowmen.hopAt(h, h.land + h.hop + 0.1)
		local x2, _, z2 = Snowmen.hopAt(h, h.land + h.hop + 5)
		assert(rest and y1 == 0, "at rest on the floor")
		assert(x1 == x2 and z1 == z2, "and it stays")
	end,

	["a new one rises from under the floor and settles without a pop"] = function()
		assert(math.abs(Snowmen.rise(0) - 1) < 1e-9, "starts wholly below")
		assert(Snowmen.rise(1) == 0, "ends in its place")
		local lowest = 0
		for i = 0, 100 do
			lowest = math.min(lowest, Snowmen.rise(i / 100))
		end
		assert(lowest > -0.03, "overshoot under 3% of the depth: " .. lowest)
	end,

	["the snow poofs away: nothing white is left (his rule)"] = function()
		assert(Snowmen.poof(0) == 1, "whole at the smash")
		assert(Snowmen.poof(1) == 0 and Snowmen.poof(2) == 0, "gone at the end")
		local last = 1
		for i = 1, 20 do
			local k = Snowmen.poof(i / 20)
			assert(k <= last, "it only shrinks")
			last = k
		end
		assert(P.chunks.poof > 0 and P.chunks.poof < 1 and P.moundPoof < 1, "gone within a second")
		assert(
			P.vanish == 1 and P.vanishTime > 0 and P.vanishTime < 0.5,
			"the leftovers: 1 s after they settle (his rule)"
		)
	end,

	["the snow ring grows, fades and is gone"] = function()
		local s0 = Snowmen.ring(P, 0)
		local s1, a1 = Snowmen.ring(P, P.ring.grow)
		assert(s0 and s1 and s1 > s0, "it grows")
		assert(a1 and a1 < 1, "still seen at full size")
		assert(Snowmen.ring(P, P.ring.grow * 2) == nil, "gone")
	end,
}
