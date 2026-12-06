--!strict
-- LateHit: a late hit confirmation is given to the swing that landed, and anything unsure stays with the latest swing.
local LateHit = require("../src/shared/Core/LateHit")

local WINDOW = 0.6

return {
	["a confirmation for the latest swing's step stays with the latest swing"] = function()
		assert(LateHit.previous(3, 2, 0.2, 3, WINDOW) == false)
	end,
	["hit 3 confirmed after hit 4 started belongs to hit 3"] = function()
		assert(LateHit.previous(4, 3, 0.25, 3, WINDOW) == true)
		assert(LateHit.previous(1, 4, 0.25, 4, WINDOW) == true, "the chain wrapped round to hit 1")
	end,
	["a previous swing that struck too long ago, or never struck, is not used"] = function()
		assert(LateHit.previous(4, 3, WINDOW, 3, WINDOW) == true, "exactly at the window")
		assert(LateHit.previous(4, 3, WINDOW + 0.01, 3, WINDOW) == false)
		assert(LateHit.previous(4, 3, nil, 3, WINDOW) == false, "refused before its strike")
		assert(LateHit.previous(4, 3, -0.1, 3, WINDOW) == false)
	end,
	["a step that matches neither swing stays with the latest"] = function()
		assert(LateHit.previous(4, 3, 0.2, 2, WINDOW) == false)
	end,
	["a repeated step stays with the latest swing"] = function()
		assert(LateHit.previous(1, 1, 0.2, 1, WINDOW) == false)
	end,
	["unknown steps stay with the latest swing"] = function()
		assert(LateHit.previous(4, 3, 0.2, nil, WINDOW) == false)
		assert(LateHit.previous(4, nil, 0.2, 3, WINDOW) == false)
		assert(
			LateHit.previous(nil, 3, 0.2, 3, WINDOW) == true,
			"the latest is not a chain punch, the one before was"
		)
	end,
}
