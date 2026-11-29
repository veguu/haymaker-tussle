--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The owner's admin panel (2026-11-27): who may have it, which requests the server accepts, and the panel's maths.
local Admin = require("../src/shared/Core/Admin")
local Cfg = require("../src/shared/Config/Admin")

local CFG: any = Cfg

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

return {
	["only the listed UserId gets the panel outside Studio"] = function()
		assert(Admin.allowed(CFG, CFG.UserIds[1], false))
		assert(not Admin.allowed(CFG, 1, false))
		assert(not Admin.allowed(CFG, 0, false))
		assert(not Admin.allowed(CFG, nil, false))
		assert(not Admin.allowed(CFG, tostring(CFG.UserIds[1]), false), "a string id is not an id")
		assert(not Admin.allowed(CFG, 0 / 0, false))
	end,

	["anyone in a Studio test gets it, unless the kill switch is off"] = function()
		assert(Admin.allowed(CFG, 1, true))
		local off = table.clone(CFG)
		off.Enabled = false
		assert(not Admin.allowed(off, CFG.UserIds[1], true))
		assert(not Admin.allowed(off, CFG.UserIds[1], false))
		local noStudio = table.clone(CFG)
		noStudio.StudioAnyone = false
		assert(not Admin.allowed(noStudio, 1, true))
		assert(Admin.allowed(noStudio, CFG.UserIds[1], true))
		assert(not Admin.allowed(nil, CFG.UserIds[1], false), "no config fails closed")
	end,

	["unknown commands and wrong kinds are refused"] = function()
		assert(not (Admin.check(CFG, "give.coins", 100, 1)))
		assert(not (Admin.check(CFG, nil, nil, 0)))
		assert(not (Admin.check(CFG, 5, nil, 0)))
		assert(not (Admin.check(CFG, "round.pause", "yes", 1)))
		assert(not (Admin.check(CFG, "round.pause", 1, 1)))
		assert(not (Admin.check(CFG, "map.switch", 5, 1)))
		assert(not (Admin.check(CFG, "npc.spawn", "3", 1)))
	end,

	["a command takes exactly what it says, nothing extra"] = function()
		assert(Admin.check(CFG, "round.start", nil, 0))
		assert(not (Admin.check(CFG, "round.start", true, 1)))
		assert(not (Admin.check(CFG, "round.pause", true, 2)))
		assert(not (Admin.check(CFG, "round.pause", nil, 0)))
		local ok, value = Admin.check(CFG, "round.pause", false, 1)
		assert(ok and value == false)
	end,

	["spawn counts are whole and within the cap"] = function()
		assert(Admin.check(CFG, "npc.spawn", 1, 1))
		assert(Admin.check(CFG, "npc.spawn", CFG.MaxSpawn, 1))
		assert(not (Admin.check(CFG, "npc.spawn", 0, 1)))
		assert(not (Admin.check(CFG, "npc.spawn", CFG.MaxSpawn + 1, 1)))
		assert(not (Admin.check(CFG, "npc.spawn", 2.5, 1)))
		assert(not (Admin.check(CFG, "npc.spawn", 0 / 0, 1)))
		assert(not (Admin.check(CFG, "npc.spawn", math.huge, 1)))
	end,

	["a round length is 0 (no limit) or within the range"] = function()
		local limit = CFG.FightLimit
		assert(Admin.check(CFG, "round.length", 0, 1))
		assert(Admin.check(CFG, "round.length", limit.Min, 1))
		assert(Admin.check(CFG, "round.length", limit.Max, 1))
		assert(not (Admin.check(CFG, "round.length", limit.Min - 1, 1)))
		assert(not (Admin.check(CFG, "round.length", limit.Max + 1, 1)))
		assert(not (Admin.check(CFG, "round.length", -15, 1)))
		assert(not (Admin.check(CFG, "round.length", 30.5, 1)))
	end,

	["ids are short and plain"] = function()
		assert(Admin.check(CFG, "map.switch", "quarry", 1))
		assert(Admin.check(CFG, "self.teleport", "mark-launch-isle", 1))
		assert(not (Admin.check(CFG, "map.switch", "", 1)))
		assert(not (Admin.check(CFG, "map.switch", "../HT_Maps", 1)))
		assert(not (Admin.check(CFG, "map.switch", "a b", 1)))
		assert(not (Admin.check(CFG, "map.switch", string.rep("a", 41), 1)))
	end,

	["requests faster than the rate are dropped"] = function()
		assert(Admin.rateOk(nil, 10, 0.08))
		assert(not Admin.rateOk(10, 10.05, 0.08))
		assert(Admin.rateOk(10, 10.08, 0.08))
	end,

	["spots: centre and edges inside the floor, landmarks after, ids unique"] = function()
		local arena =
			{ SemiX = 180, SemiZ = 180, StartRadius = 180, SpawnSemiX = 162, SpawnRadius = 162 }
		local spots = Admin.spots(arena, {
			{ name = "Sundial", x = 486, y = 60, z = -38 },
			{ name = "Launch isle", x = 378, y = -20, z = 290 },
			{ name = "Sundial", x = 1, y = 2, z = 3 },
			{ name = "bad" }, -- no position: skipped
		}, { { name = "Spot_Pond", x = 0, y = 0, z = 0 } })
		assert(spots[1].id == "centre" and spots[1].x == 0 and spots[1].z == 0)
		local seen = {}
		for _, s in spots do
			assert(not seen[s.id], `repeated id {s.id}`)
			seen[s.id] = true
			if string.sub(s.id, 1, 5) == "edge-" then
				assert(math.sqrt(s.x * s.x + s.z * s.z) < 180, "an edge spot stands on the floor")
			end
		end
		assert(seen["mark-sundial"] and seen["mark-sundial-2"] and seen["mark-launch-isle"])
		assert(seen["spot-spot-pond"])
		assert(not seen["mark-bad"])
		assert(seen["spawn"])
	end,

	["spots on an oval arena use its own semi-axes"] = function()
		local arena =
			{ SemiX = 213, SemiZ = 176, StartRadius = 176, SpawnSemiX = 138, SpawnRadius = 114 }
		local byId = {}
		for _, s in Admin.spots(arena, nil, nil) do
			byId[s.id] = s
		end
		assert(near(byId["edge-east"].x, 205) and near(byId["edge-far"].z, -168))
		assert(near(byId["spawn"].x, 138))
	end,

	["a ring's points lie on its oval"] = function()
		local points = Admin.ring(10, -5, 240, 200, 96, 0)
		assert(#points == 96)
		for _, p in points do
			local u, v = (p.x - 10) / 240, (p.z + 5) / 200
			assert(near(u * u + v * v, 1))
		end
		assert(near(points[1].x, 250) and near(points[1].z, -5))
		assert(#Admin.ring(0, 0, 1, 1, 1) == 3, "never fewer than three points")
	end,

	["measure: median, 95th percentile and fps"] = function()
		local frames = {}
		for i = 1, 100 do
			frames[i] = if i <= 90 then 1 / 60 else 1 / 20
		end
		local s = Admin.summary(frames) :: any
		assert(s.frames == 100)
		assert(near(s.medianMs, 1000 / 60))
		assert(near(s.p95Ms, 50))
		assert(near(s.fps, 60))
		assert(Admin.summary({}) == nil)
	end,

	["countdown left and clock text"] = function()
		assert(Admin.left(nil, 5) == nil)
		assert(Admin.left(10, 4) == 6)
		assert(Admin.left(10, 12) == 0)
		assert(Admin.clock(nil) == "-")
		assert(Admin.clock(65) == "1:05")
		assert(Admin.clock(0.2) == "0:01")
	end,

	["walk speed: 0 hands it back, otherwise stepped and clamped"] = function()
		assert(Admin.walkSpeed(CFG, 0) == nil)
		assert(Admin.walkSpeed(CFG, -3) == nil)
		assert(Admin.walkSpeed(CFG, 1) == CFG.WalkSpeed.Min)
		assert(Admin.walkSpeed(CFG, 10_000) == CFG.WalkSpeed.Max)
		assert(Admin.walkSpeed(CFG, 33) == 34)
	end,
}
