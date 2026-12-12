--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- Your own knockout note (design/kill_mark_plan.md): only yours, one step per knockout, capped at 5, once per batch.
local KillMark = require("../src/shared/Core/KillMark")

return {
	["someone else's knockout, a bot's or nobody's plays nothing"] = function()
		local s = KillMark.new()
		assert(not KillMark.credit(s, 1, 1, 222, 111))
		assert(not KillMark.credit(s, 1, 1, 0, 111))
		assert(not KillMark.credit(s, 1, 1, nil, 111))
		assert(s.count == 0)
	end,
	["a player with no user id never matches a bot's 0"] = function()
		local s = KillMark.new()
		assert(not KillMark.credit(s, 1, 1, 0, 0))
	end,
	["each of my knockouts in a round climbs one step"] = function()
		local s = KillMark.new()
		for i = 1, 4 do
			assert(KillMark.credit(s, 3, i, 111, 111))
			assert(KillMark.step(s) == i)
		end
	end,
	["the fifth is the top and nothing goes higher"] = function()
		local s = KillMark.new()
		for i = 1, 8 do
			KillMark.credit(s, 3, i, 111, 111)
		end
		assert(s.count == 8)
		assert(KillMark.step(s) == 5)
	end,
	["two of mine in one batch play once, at the step I ended on"] = function()
		local s = KillMark.new()
		assert(KillMark.credit(s, 3, 7, 111, 111))
		assert(not KillMark.credit(s, 3, 7, 111, 111))
		assert(KillMark.step(s) == 2)
		assert(KillMark.credit(s, 3, 8, 111, 111))
		assert(KillMark.step(s) == 3)
	end,
	["a new round starts the climb again"] = function()
		local s = KillMark.new()
		KillMark.credit(s, 3, 1, 111, 111)
		KillMark.credit(s, 3, 2, 111, 111)
		assert(KillMark.credit(s, 4, 1, 111, 111))
		assert(KillMark.step(s) == 1)
	end,
	["a class with no instrument speaks as Brawler"] = function()
		assert(KillMark.voice("Frost") == "Frost")
		assert(KillMark.voice("Slayer") == "Brawler")
		assert(KillMark.voice(nil) == "Brawler")
		assert(KillMark.role("Dragon", 5) == "kill_Dragon_5")
		assert(KillMark.role("Sniper", 9) == "kill_Brawler_5")
		assert(KillMark.role("Inferno", 0) == "kill_Inferno_1")
	end,
}
