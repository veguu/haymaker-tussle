--!strict
local Environment = require("../src/shared/Core/Environment")
local Envs: any = require("../src/shared/Config/MapEnvironments")
local GameConfig: any = require("../src/shared/Config/GameConfig")
local Round = require("../src/shared/Core/Round")

local LOBBY = GameConfig.Lobby
local ARENA = GameConfig.Arena

return {
	["every map in the rotation has an environment, and every preset is clean"] = function()
		for _, id in GameConfig.Maps.Rotation do
			assert(Envs.Maps[id], `{id} is in the rotation but has no entry in MapEnvironments`)
		end
		for id in Envs.Maps do
			-- each map against its own arena (the oval grows the fight space and the lobby's view)
			local arena = Round.arenaFor(ARENA, Envs.Maps[id], nil)
			local problems = Environment.problems(Environment.resolve(Envs, id), LOBBY, arena)
			assert(#problems == 0, `{id}:\n  ` .. table.concat(problems, "\n  "))
		end
	end,

	["the sky stays spacious: a few modest clouds per map"] = function()
		for id in Envs.Maps do
			local clouds = Environment.resolve(Envs, id).clouds
			local list = clouds.list
			if clouds.drift then
				-- drifting lanes: spread over a whole crossing, so a few more of them still read as a few
				local drift = clouds.drift
				assert(
					#drift.lanes >= 6 and #drift.lanes <= 14,
					`{id} has {#drift.lanes} drift lanes`
				)
				for i, lane in drift.lanes do
					local most = lane.length * (1 + (drift.sizeJitter or 0))
					assert(most <= 190, `{id} drift lane {i} can be {most} long`)
				end
			else
				assert(#list >= 3 and #list <= 7, `{id} has {#list} clouds`)
			end
			for i, c in list do
				assert(c.length <= 160, `{id} cloud {i} is {c.length} long`)
			end
		end
	end,

	["the haze thickens only where the distance blur can't draw, and only on maps that ask (map3s-1)"] = function()
		local a = { density = 0.34, lowDensity = 0.4, lowBelow = 9 }
		assert(
			Environment.hazeDensity(a, nil, true) == 0.34,
			"Automatic with the blur on: the preset's density"
		)
		assert(Environment.hazeDensity(a, 10, true) == 0.34, "the top setting: the blur draws")
		assert(Environment.hazeDensity(a, 9, true) == 0.34, "the second setting: the blur draws")
		assert(Environment.hazeDensity(a, 8, true) == 0.4, "a lower slider: no blur, thicker haze")
		assert(Environment.hazeDensity(a, 1, true) == 0.4, "graphics 1")
		assert(Environment.hazeDensity(a, nil, false) == 0.4, "a phone (the blur off)")
		assert(
			Environment.hazeDensity({ density = 0.34 }, 1, false) == 0.34,
			"a map without lowDensity never changes"
		)
		local p = Environment.resolve(Envs, "harbour")
		assert(p.atmosphere.lowDensity == 0.4 and p.atmosphere.density == 0.34, "Map 3's pick C")
		assert(
			Environment.resolve(Envs, "meadow").atmosphere.lowDensity == nil,
			"Maps 1 and 2 unchanged until he says"
		)
		assert(
			Environment.resolve(Envs, "quarry").atmosphere.lowDensity == nil,
			"Maps 1 and 2 unchanged until he says"
		)
	end,

	["an unknown map falls back to the shared sunny default"] = function()
		local p = Environment.resolve(Envs, "nowhere")
		assert(p.sun.clockTime == Envs.Default.sun.clockTime)
		assert(#p.clouds.list == 0)
	end,

	["a map's preset overrides only what it names; lists are replaced, not merged"] = function()
		local p = Environment.resolve(Envs, "meadow")
		assert(p.sun.clockTime == Envs.Maps.meadow.environment.sun.clockTime)
		assert(p.wind.global == Envs.Default.wind.global, "unnamed values come from the default")
		assert(
			p.clouds.under == Envs.Default.clouds.under,
			"nested defaults survive a partial override"
		)
		assert(#p.clouds.list == #Envs.Maps.meadow.environment.clouds.list)
	end,

	["lighting values keep the vault's rules: bloom above 1, outdoor ambient at least ambient"] = function()
		for id in Envs.Maps do
			local p = Environment.resolve(Envs, id)
			assert(p.bloom.threshold >= 1.2, `{id} bloom threshold`)
			for c = 1, 3 do
				assert(
					p.ambient.outdoor[c] >= p.ambient.ambient[c],
					`{id} outdoor ambient channel {c}`
				)
			end
			assert(p.atmosphere.haze > 0 or p.atmosphere.glare == 0, `{id} glare needs haze`)
		end
	end,

	["the rotation cycles and returns to the first map"] = function()
		local r = { "a", "b", "c" }
		assert(Environment.nextMap(r, "a") == "b")
		assert(Environment.nextMap(r, "c") == "a")
		assert(Environment.nextMap(r, nil) == "a")
		assert(Environment.nextMap(r, "zz") == "a")
	end,

	["a random rotation never picks the same map twice in a row"] = function()
		-- a repeatable stand-in for the server's Random: rolls spread over [0, 1)
		local seed = 12345
		local function roll(): number
			seed = (seed * 16807) % 2147483647 -- Park-Miller: exact in doubles
			return seed / 2147483647
		end
		for _, size in { 2, 3, 6 } do
			local r = {}
			for i = 1, size do
				table.insert(r, `m{i}`)
			end
			local seen: { [string]: number } = {}
			local last: string? = nil
			for _ = 1, 3000 do
				local id = Environment.randomMap(r, last, roll())
				assert(id ~= nil and id ~= last, `size {size}: {id} came twice in a row`)
				seen[id :: string] = (seen[id :: string] or 0) + 1
				last = id
			end
			for _, id in r do
				-- every map gets a fair share (each of n maps about 1/n of the draws)
				local share = (seen[id] or 0) / 3000
				assert(share > 0.6 / size, `size {size}: {id} came {share} of the time`)
			end
		end
		-- two maps simply take turns
		assert(Environment.randomMap({ "a", "b" }, "a", 0.99) == "b")
		assert(Environment.randomMap({ "a", "b" }, "b", 0) == "a")
	end,

	["a random rotation with one map repeats it, and copes with no map and a stranger"] = function()
		assert(Environment.randomMap({ "only" }, "only", 0.5) == "only")
		assert(Environment.randomMap({ "only" }, nil, 0) == "only")
		assert(Environment.randomMap({}, "x", 0.5) == nil)
		-- a last map outside the rotation (the lobby's state, a map taken out) leaves every map in play
		local r = { "a", "b", "c" }
		assert(Environment.randomMap(r, "lobby", 0) == "a")
		assert(Environment.randomMap(r, "lobby", 0.999) == "c")
		-- the ends of the roll stay inside the list
		assert(Environment.randomMap(r, "a", 0) == "b")
		assert(Environment.randomMap(r, "a", 0.9999) == "c")
		assert(Environment.randomMap(r, "c", 0.9999) == "b")
		assert(Environment.randomMap(r, "b", 1) == "c", "a roll of exactly 1 is clamped")
		-- a list that names a map twice still never repeats it
		for k = 0, 99 do
			assert(Environment.randomMap({ "a", "b", "a" }, "a", k / 100) == "b")
		end
	end,

	["the same time gives the same sky: clouds and leaves are pure functions of time"] = function()
		local p = Environment.resolve(Envs, "meadow")
		local wx, wz = Environment.wind(p.wind.direction)
		local drift = p.clouds.drift
		local c1 = Environment.driftCloud(drift, drift.lanes[1], 1, wx, wz, 37.5)
		local c2 = Environment.driftCloud(drift, drift.lanes[1], 1, wx, wz, 37.5)
		assert(c1.x == c2.x and c1.y == c2.y and c1.z == c2.z and c1.length == c2.length)
		local c = c1
		local m1 = Environment.cloudMasses(c, 1)
		local m2 = Environment.cloudMasses(c, 1)
		assert(#m1 == #m2 and m1[3].r == m2[3].r)
		local x1 = Environment.mote(p.motes.list[1], 1, 2, 12.3, wx, wz)
		local x2 = Environment.mote(p.motes.list[1], 1, 2, 12.3, wx, wz)
		assert(x1 == x2)
	end,

	["drifting clouds move one way, fade at the ends and come back as a new cloud"] = function()
		local p = Environment.resolve(Envs, "meadow")
		local wx, wz = Environment.wind(p.wind.direction)
		local drift = p.clouds.drift
		local lane = drift.lanes[1]
		local speed = drift.speed * (lane.speed or 1)
		local crossing = drift.span / speed
		-- always down-wind, never back
		local prev: any = nil
		local start = (1 - lane.phase) * crossing + 1 -- just after a fresh cloud appears
		for k = 0, 40 do
			local c, _, cycle =
				Environment.driftCloud(drift, lane, 1, wx, wz, start + k * crossing / 50)
			local along = c.x * wx + c.z * wz
			if prev and prev.cycle == cycle then
				assert(along > prev.along, "moves down-wind")
			end
			prev = { along = along, cycle = cycle }
		end
		-- invisible at the ends, fully there in the middle
		local _, aStart = Environment.driftCloud(drift, lane, 1, wx, wz, start - 1)
		local _, aMid = Environment.driftCloud(drift, lane, 1, wx, wz, start - 1 + crossing / 2)
		assert(aStart < 0.01 and aMid > 0.99)
		-- the next crossing is a different cloud
		local a = Environment.driftCloud(drift, lane, 1, wx, wz, start + 5)
		local b = Environment.driftCloud(drift, lane, 1, wx, wz, start + 5 + crossing)
		assert(a.length ~= b.length or a.y ~= b.y or a.kind ~= b.kind)
		-- gentle: under 8 studs a second
		assert(speed < 8)
	end,

	["the corridor check finds what's between the lobby and the arena, and ignores what's beside it"] = function()
		local c = Environment.lobbyCorridor(LOBBY, ARENA)
		assert(Environment.inCorridor(c, 0, 5, 150, 1), "between the viewing edge and the arena")
		assert(Environment.inCorridor(c, 0, -40, 0, 1), "under the arena")
		local behind = Environment.lobbyBehindCorridor(LOBBY, ARENA)
		assert(Environment.inCorridor(behind, 0, 20, -300, 1), "right behind the arena")
		assert(not Environment.inCorridor(behind, 0, 20, 150, 1), "the behind view stays behind")
		-- beside the old oval arena (Gnomon's, then the old Quarry's; no map keeps it since map2s-2, so a stand-in
		-- with its numbers: the widest shape a map has had), level with it, is not in either view
		local gnomon =
			Round.arenaFor(ARENA, { arena = { semiX = 213, semiZ = 176, spawnShare = 0.65 } }, nil)
		assert(
			not Environment.inCorridor(Environment.lobbyCorridor(LOBBY, gnomon), 330, 30, -150, 16),
			"beside, near"
		)
		assert(
			not Environment.inCorridor(
				Environment.lobbyBehindCorridor(LOBBY, gnomon),
				330,
				30,
				-150,
				16
			),
			"beside, behind"
		)
		assert(not Environment.inCorridor(c, 600, 50, 150, 10), "far off to the side")
		assert(not Environment.inCorridor(c, 0, 600, -300, 10), "high above")
	end,

	["grass sways downwind, within a gentle bound, and gust bands travel along the wind"] = function()
		for id in Envs.Maps do
			local w = Environment.resolve(Envs, id).wind
			local wx, wz = Environment.wind(w.direction)
			local most = 0
			for i = 0, 200 do
				local t = i * 0.37
				local dx, dz, dy = Environment.grassSway(w, i * 3.1, -i * 1.7, 2, t, i)
				local push = dx * wx + dz * wz
				assert(push > -0.05, `{id}: a tip pushed upwind ({push})`)
				assert(dy <= 0, `{id}: a bending tip doesn't rise`)
				most = math.max(most, math.sqrt(dx * dx + dz * dz))
			end
			-- a 2-stud blade moves visibly but stays a breeze: its tip never travels more than 1.1 studs
			-- (about 29 degrees of lean)
			assert(most > 0.3 and most < 1.1, `{id}: tip travel {most}`)
		end
		-- a band seen at one place is seen further downwind a moment later
		local w = {
			direction = { 1, 0 },
			lean = 0,
			strength = 1,
			gustLength = 40,
			gustSeconds = 4,
			flutter = 0,
		}
		local a = Environment.grassSway(w, 0, 0, 1, 1, 0)
		local b = Environment.grassSway(w, 10, 0, 1, 2, 0) -- 10 studs on, 1 s later (40 studs per 4 s)
		assert(
			math.abs(a - b) < 1e-6,
			"the gust moves along the wind at gustLength per gustSeconds"
		)
	end,

	["the fade steps toward its target and stops there"] = function()
		assert(Environment.fadeStep(0, 1, 0.3, 0.6) == 0.5)
		assert(Environment.fadeStep(0.9, 1, 0.3, 0.6) == 1)
		assert(Environment.fadeStep(1, 0, 0.4, 0.8) == 0.5)
		assert(Environment.fadeStep(0.4, 1, 0.1, 0) == 1)
	end,
}
