--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- One sound per run of hits, not one per hit (the owner, 2026-12-11).
local SoundBeat = require("../src/shared/Core/SoundBeat")

-- Plays the hits at `times` through the rule, the way CombatController does, and returns which ones sounded.
local function sounded(times: { number }): { boolean }
	local out = {}
	local last: number? = nil
	for _, now in times do
		table.insert(out, SoundBeat.starts(now, last))
		last = now
	end
	return out
end

return {
	["the first hit sounds"] = function()
		assert(SoundBeat.starts(5, nil) == true)
	end,
	["a six-beat barrage at 0.125 s is one sound"] = function()
		local got = sounded({ 0, 0.125, 0.25, 0.375, 0.5, 0.625 })
		assert(got[1] == true, "the first beat sounds")
		for index = 2, #got do
			assert(got[index] == false, `beat {index} is silent`)
		end
	end,
	["a long run stays one sound while the hits keep coming"] = function()
		local times = {}
		for index = 0, 8 do
			table.insert(times, index * 0.15) -- the Cyclone's beat, 1.2 s in all
		end
		local got = sounded(times)
		for index = 2, #got do
			assert(got[index] == false, `tick {index} is silent`)
		end
	end,
	["fighters struck in the same moment are one sound"] = function()
		local got = sounded({ 2, 2, 2 })
		assert(got[1] == true and got[2] == false and got[3] == false)
	end,
	["a hit after a pause starts a new run"] = function()
		local got = sounded({ 0, 0.1, 0.1 + SoundBeat.GAP })
		assert(got[1] == true and got[2] == false and got[3] == true)
	end,
	["the gap can be given"] = function()
		assert(SoundBeat.starts(1, 0.5, 0.4) == true)
		assert(SoundBeat.starts(1, 0.7, 0.4) == false)
	end,
}
