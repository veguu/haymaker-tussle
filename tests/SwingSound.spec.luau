--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
local SwingSound = require("../src/shared/Core/SwingSound")

local HITS = 4

return {
	["the first three punches of the string are light"] = function()
		for step = 1, HITS - 1 do
			assert(SwingSound.weight("Left", step, HITS) == "light", `left step {step}`)
			assert(SwingSound.weight("Right", step, HITS) == "light", `right step {step}`)
		end
	end,

	["the string's last punch is a finish, not the heavy woosh"] = function()
		assert(SwingSound.weight("Left", HITS, HITS) == "finish")
		assert(SwingSound.weight("Right", HITS, HITS) == "finish")
	end,

	["a step past the end still counts as the last"] = function()
		assert(SwingSound.weight("Right", HITS + 1, HITS) == "finish")
	end,

	["a punch with no step is light"] = function()
		assert(SwingSound.weight("Left", nil, HITS) == "light")
		assert(SwingSound.weight("Right", 0, HITS) == "light")
	end,

	["a swing that is no plain punch is heavy, whatever its step"] = function()
		for _, side in { "Charged", "Uppercut", "DashPunch", "Cyclone", "Glacier" } do
			assert(SwingSound.weight(side, nil, HITS) == "heavy", side)
			assert(SwingSound.weight(side, 0, HITS) == "heavy", side)
			assert(SwingSound.weight(side, 1, HITS) == "heavy", side)
		end
	end,

	["no side at all falls back to the step"] = function()
		assert(SwingSound.weight(nil, 1, HITS) == "light")
		assert(SwingSound.weight(nil, HITS, HITS) == "finish")
	end,
}
