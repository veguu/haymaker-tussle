--!strict
-- Check the root carry: read between frames, forward only, stopped by a wall, and the landing crouch's own curve ends
-- the clip over the root with no backward travel anywhere.
local RootCarry = require("../src/shared/Core/RootCarry")
local BlenderMoves = require("../src/shared/Config/KitMoves/BlenderMoves")

local function near(a: number, b: number, eps: number?): boolean
	return math.abs(a - b) < (eps or 1e-6)
end

local CURVE = { 0, 0, 1, 2, 2 }

return {
	["the curve is read between its frames and held at its ends"] = function()
		assert(near(RootCarry.at(CURVE, 0), 0))
		assert(near(RootCarry.at(CURVE, 2.5 / 60), 1.5))
		assert(near(RootCarry.at(CURVE, 3 / 60), 2))
		assert(near(RootCarry.at(CURVE, 10), 2))
		assert(near(RootCarry.at(CURVE, -1), 0))
	end,

	["no curve, an empty one or a bad time carries nothing"] = function()
		assert(RootCarry.at(nil, 1) == 0)
		assert(RootCarry.at({}, 1) == 0)
		assert(RootCarry.at(CURVE, 0 / 0) == 0)
		assert(not RootCarry.has(nil) and not RootCarry.has({}) and not RootCarry.has({ 0, 0 }))
		assert(RootCarry.has(CURVE))
	end,

	["a step is what is still due, and never backward"] = function()
		assert(near(RootCarry.step(CURVE, 2 / 60, 0), 1))
		assert(near(RootCarry.step(CURVE, 3 / 60, 1), 1))
		assert(RootCarry.step(CURVE, 1 / 60, 1.5) == 0)
		assert(RootCarry.step(CURVE, 10, 2) == 0)
	end,

	["a wall in reach cuts the carry short and stops it"] = function()
		local moved, blocked = RootCarry.clear(0.1, nil, 1)
		assert(near(moved, 0.1) and not blocked)
		moved, blocked = RootCarry.clear(0.1, 5, 1)
		assert(near(moved, 0.1) and not blocked)
		moved, blocked = RootCarry.clear(0.1, 1.05, 1)
		assert(near(moved, 0.05) and blocked)
		moved, blocked = RootCarry.clear(0.1, 0.5, 1)
		assert(moved == 0 and blocked)
		moved, blocked = RootCarry.clear(0, 0.5, 1)
		assert(moved == 0 and not blocked)
	end,

	["the landing crouch carries nothing until its rise, then 1.45 forward, never back"] = function()
		local clip: any = (BlenderMoves :: any).HardLand
		local carry: { number } = clip.carry
		assert(RootCarry.has(carry), "HardLand has no carry")
		assert(#carry == #clip.frames, "one carry value per frame")
		for i = 1, 41 do
			assert(carry[i] == 0, `carried before the rise (frame {i - 1})`)
		end
		for i = 2, #carry do
			assert(carry[i] >= carry[i - 1], `carry goes back at frame {i - 1}`)
		end
		assert(near(carry[#carry], 1.45, 0.01), `ends at {carry[#carry]}`)
	end,

	["root plus clip: the crouch ends over the root and the body never travels backward"] = function()
		local clip: any = (BlenderMoves :: any).HardLand
		local carry: { number } = clip.carry
		-- the root joint's Transform y is the torso's offset back from the root (negative: ahead of it)
		local last = clip.frames[#clip.frames].pose.Torso
		assert(
			near(last[4], 0, 0.01) and near(last[5], 0, 0.01),
			"the clip does not end over the root"
		)
		local before: number? = nil
		for i, frame in clip.frames do
			local back = frame.pose.Torso[5] - carry[i] -- where the body is, root carry included
			if before and i > 41 then
				assert(back <= before + 0.005, `the body travels backward at frame {i - 1}`)
			end
			if before then
				assert(math.abs(back - before) < 0.15, `the body jumps at frame {i - 1}`)
			end
			before = back
		end
	end,
}
