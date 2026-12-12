--!strict
-- Check that the wall push-off's ring is lifted off a near floor, moved away from a near side wall and shrunk only
-- when it is still cut, never past its limits (Core/WallRingFit).
local MoveFxConfig = require("../src/shared/Config/MoveFxConfig")
local WallRingFit = require("../src/shared/Core/WallRingFit")

local FIT = MoveFxConfig.WallPushFit
local OPEN = 100

local function near(a: number, b: number, tolerance: number?): boolean
	return math.abs(a - b) < (tolerance or 1e-6)
end

return {
	["open space all round changes nothing"] = function()
		local lift, shift, scale = WallRingFit.fit(4.5, OPEN, OPEN, OPEN, OPEN, FIT)
		assert(near(lift, 0) and near(shift, 0) and near(scale, 1))
	end,

	["a floor 3 studs under a 4.5-stud ring lifts it by the shortfall and its clearance"] = function()
		local lift, shift, scale = WallRingFit.fit(4.5, 3, OPEN, OPEN, OPEN, FIT)
		assert(near(lift, 1.8) and near(shift, 0) and near(scale, 1, 1e-4))
	end,

	["a floor too close lifts it the most and then shrinks it to the room left"] = function()
		local lift, _, scale = WallRingFit.fit(5.9, 3, OPEN, OPEN, OPEN, FIT)
		assert(near(lift, FIT.MaxLift))
		assert(near(scale, (3 + FIT.MaxLift - FIT.Clear) / 5.9))
		assert(near(scale, 0.8, 0.01))
	end,

	["a low ceiling limits the lift"] = function()
		local lift, _, scale = WallRingFit.fit(4.5, 3, 5, OPEN, OPEN, FIT)
		assert(near(lift, 0.2))
		assert(near(scale, (3.2 - FIT.Clear) / 4.5))
	end,

	["a side wall moves it away the most and then shrinks it"] = function()
		local lift, shift, scale = WallRingFit.fit(4.5, OPEN, OPEN, 2, OPEN, FIT)
		assert(near(lift, 0) and near(shift, FIT.MaxShift))
		assert(near(scale, (2 + FIT.MaxShift - FIT.Clear) / 4.5))
		local _, other = WallRingFit.fit(4.5, OPEN, OPEN, OPEN, 2, FIT)
		assert(near(other, -FIT.MaxShift))
	end,

	["two near sides shrink it, never below the least share"] = function()
		local _, shift, scale = WallRingFit.fit(4.8, OPEN, OPEN, 3, 3, FIT)
		assert(near(shift, 0))
		assert(near(scale, FIT.Least))
	end,

	["values that are not numbers or below zero change nothing"] = function()
		for _, args in
			{
				{ 0 / 0, 3, OPEN, OPEN, OPEN },
				{ 4.5, 0 / 0, OPEN, OPEN, OPEN },
				{ 4.5, 3, OPEN, -1, OPEN },
				{ -4.5, 3, OPEN, OPEN, OPEN },
				{ 0, 3, OPEN, OPEN, OPEN },
			}
		do
			local lift, shift, scale =
				WallRingFit.fit(args[1], args[2], args[3], args[4], args[5], FIT)
			assert(lift == 0 and shift == 0 and scale == 1)
		end
	end,

	["the result always stays inside its limits"] = function()
		for radius = 1, 7 do
			for room = 0, 10 do
				local lift, shift, scale = WallRingFit.fit(radius, room, room + 1, room, OPEN, FIT)
				assert(lift >= 0 and lift <= FIT.MaxLift + 1e-9)
				assert(math.abs(shift) <= FIT.MaxShift + 1e-9)
				assert(scale >= FIT.Least - 1e-9 and scale <= 1)
			end
		end
	end,

	["the fitting limits are sane"] = function()
		assert(FIT.Clear >= 0 and FIT.MaxLift > 0 and FIT.MaxShift > 0)
		assert(FIT.Least > 0 and FIT.Least <= 1)
	end,
}
