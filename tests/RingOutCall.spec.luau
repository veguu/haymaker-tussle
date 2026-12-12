--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The ring-out call (design/sound_ringout_plan.md): once per batch, the same for knocked and fell, none for left.
local RingOutCall = require("../src/shared/Core/RingOutCall")

return {
	["the first knocked or fell out plays"] = function()
		assert(RingOutCall.shouldPlay("knocked", 10, nil, 0.5))
		assert(RingOutCall.shouldPlay("fell", 10, nil, 0.5))
	end,
	["a player who left plays nothing"] = function()
		assert(not RingOutCall.shouldPlay("left", 10, nil, 0.5))
		assert(not RingOutCall.shouldPlay(nil, 10, nil, 0.5))
		assert(not RingOutCall.shouldPlay("other", 10, nil, 0.5))
	end,
	["a second out in the same batch plays nothing"] = function()
		assert(not RingOutCall.shouldPlay("knocked", 10, 10, 0.5))
		assert(not RingOutCall.shouldPlay("fell", 10.49, 10, 0.5))
	end,
	["the next batch plays again"] = function()
		assert(RingOutCall.shouldPlay("knocked", 10.5, 10, 0.5))
		assert(RingOutCall.shouldPlay("fell", 30, 10, 0.5))
	end,
}
