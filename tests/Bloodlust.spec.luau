--!strict
-- Check when a full meter stops qualifying for a finisher and how aim breaks ties.
local Bloodlust = require("../src/shared/Core/Bloodlust")
local CombatConfig = require("../src/shared/Config/CombatConfig")

local CFG = CombatConfig.Bloodlust

return {
	["a full meter stays ready through the wait and loses readiness as soon as it fades"] = function()
		local hit = Bloodlust.gain(CFG, nil, CFG.Max, 0)
		assert(Bloodlust.ready(CFG, hit, CFG.DecayDelay))
		local elapsed = math.min(0.001, CFG.Max / CFG.DecayPerSecond / 2)
		local now = CFG.DecayDelay + elapsed
		assert(not Bloodlust.ready(CFG, hit, now))
		assert(
			math.abs(Bloodlust.value(CFG, hit, now) - (CFG.Max - elapsed * CFG.DecayPerSecond))
				< 1e-6
		)
	end,

	["an empty or overfull reading stays inside the meter's range"] = function()
		for _, now in { -1, 0, CFG.DecayDelay + CFG.Max / CFG.DecayPerSecond / 2 } do
			assert(Bloodlust.value(CFG, { value = -1, lastHit = 0 }, now) == 0)
			assert(Bloodlust.value(CFG, { value = 2 * CFG.Max, lastHit = 0 }, now) == CFG.Max)
		end
	end,

	["a hit worth zero, a negative amount or NaN adds nothing and restarts the wait"] = function()
		local old = { value = CFG.Max, lastHit = 0 }
		local now = CFG.DecayDelay + CFG.Max / (2 * CFG.DecayPerSecond)
		for _, amount in { 0, -1, 0 / 0 } do
			local hit = Bloodlust.gain(CFG, old, amount, now)
			assert(math.abs(hit.value - CFG.Max / 2) < 1e-6 and hit.lastHit == now)
		end
		assert(old.value == CFG.Max and old.lastHit == 0)
	end,

	["fighters equally well aimed at keep their list order regardless of distance"] = function()
		local offsets = { { x = -30, z = 40 }, { x = -3, z = 4 } }
		assert(Bloodlust.aimed(-3, 4, offsets) == 1)
	end,

	["a fighter on top of the attacker counts as dead ahead until the offset reaches the cutoff"] = function()
		for _, distance in { 0, 0.0099, 0.01, 0.0101 } do
			local offsets = { { x = distance, z = 0 }, { x = 0, z = 1 } }
			local expected = if distance < 0.01 then 1 else 2
			assert(Bloodlust.aimed(0, 1, offsets) == expected, `offset {distance}`)
		end
	end,

	["without a clear aim the first fighter wins and at the cutoff the direction counts"] = function()
		local offsets = { { x = -1, z = 0 }, { x = 1, z = 0 } }
		for _, aim in { 0, 0.0009, 0.001, 0.0011 } do
			local expected = if aim < 0.001 then 1 else 2
			assert(Bloodlust.aimed(aim, 0, offsets) == expected, `aim {aim}`)
		end
	end,
}
