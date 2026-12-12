--!strict
-- Check that movement effects grow smoothly with speed and power and never leave their limits.
local MoveFxConfig = require("../src/shared/Config/MoveFxConfig")
local MoveFxScale = require("../src/shared/Core/MoveFxScale")
local CombatConfig = require("../src/shared/Config/CombatConfig")
local Moves = require("../src/shared/Core/Moves")

local CFG = MoveFxConfig

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

return {
	["a slow movement gets the smallest, faintest effect and a fast one the biggest"] = function()
		local size, show = MoveFxScale.ofSpeed(CFG, CFG.SlowSpeed)
		assert(near(size, CFG.SmallSize) and near(show, CFG.FaintShow))
		size, show = MoveFxScale.ofSpeed(CFG, CFG.FastSpeed)
		assert(near(size, CFG.BigSize) and near(show, CFG.FullShow))
	end,

	["speeds outside the range stay at the ends"] = function()
		local size, show = MoveFxScale.ofSpeed(CFG, 0)
		assert(near(size, CFG.SmallSize) and near(show, CFG.FaintShow))
		size, show = MoveFxScale.ofSpeed(CFG, CFG.FastSpeed * 10)
		assert(near(size, CFG.BigSize) and near(show, CFG.FullShow))
		size, show = MoveFxScale.ofSpeed(CFG, 0 / 0)
		assert(near(size, CFG.SmallSize) and near(show, CFG.FaintShow))
	end,

	["a faster movement never gets a smaller or fainter effect"] = function()
		local lastSize, lastShow = 0, 0
		for speed = 0, 120, 4 do
			local size, show = MoveFxScale.ofSpeed(CFG, speed)
			assert(size >= lastSize and show >= lastShow)
			lastSize, lastShow = size, show
		end
	end,

	["power is read as a share from none to full"] = function()
		local size, show = MoveFxScale.ofShare(CFG, 0.5)
		assert(near(size, (CFG.SmallSize + CFG.BigSize) / 2))
		assert(near(show, (CFG.FaintShow + CFG.FullShow) / 2))
		size, show = MoveFxScale.ofShare(CFG, 5)
		assert(near(size, CFG.BigSize) and near(show, CFG.FullShow))
	end,

	["a range with no width does not divide by zero"] = function()
		local flat = table.clone(CFG)
		flat.FastSpeed = flat.SlowSpeed
		local size = MoveFxScale.ofSpeed(flat, flat.SlowSpeed + 1)
		assert(near(size, CFG.BigSize))
	end,

	["between gives the share of a span, kept inside 0 to 1"] = function()
		assert(near(MoveFxScale.between(15, 10, 20), 0.5))
		assert(near(MoveFxScale.between(5, 10, 20), 0))
		assert(near(MoveFxScale.between(25, 10, 20), 1))
	end,

	["between reads a value that is not a number as none"] = function()
		assert(near(MoveFxScale.between(0 / 0, 10, 20), 0))
	end,

	["between on an empty or turned-round span is a step"] = function()
		assert(near(MoveFxScale.between(10, 10, 10), 1))
		assert(near(MoveFxScale.between(9, 10, 10), 0))
		assert(near(MoveFxScale.between(15, 20, 10), 1))
		assert(near(MoveFxScale.between(5, 20, 10), 0))
	end,

	["between never falls as the value rises"] = function()
		local last = 0
		for value = 0, 160, 5 do
			local share = MoveFxScale.between(value, 75, 130)
			assert(share >= last)
			last = share
		end
	end,

	["the push dash's floor looks have sane limits"] = function()
		for _, key in { "KickDustOn", "KickDustHidesPuff", "StreakOn", "WakeOn", "TurnBurstOn" } do
			local on = (CFG :: any)[key]
			assert(on == 0 or on == 1, key)
		end
		assert(CFG.KickDustLeastAdd < CFG.KickDustFullAdd)
		assert(CFG.KickDustScaleLight > 0 and CFG.KickDustScaleLight <= CFG.KickDustScaleHeavy)
		assert(CFG.TurnDustScaleLight > 0 and CFG.TurnDustScaleLight <= CFG.TurnDustScaleHeavy)
		assert(
			CFG.TurnRaysLight >= 1
				and CFG.TurnRaysLight <= CFG.TurnRaysHeavy
				and CFG.TurnRaysHeavy <= 6
		)
		assert(CFG.StreakSeconds > 0 and CFG.WakeSeconds > CFG.StreakSeconds)
		assert(#CFG.DashDustRGB == 3)
		for _, channel in CFG.DashDustRGB do
			assert(channel >= 0 and channel <= 255)
		end
	end,

	["ofSpeedBetween keeps its own window's ends"] = function()
		local size, show = MoveFxScale.ofSpeedBetween(CFG, 75, 115, 75)
		assert(near(size, CFG.SmallSize) and near(show, CFG.FaintShow))
		size, show = MoveFxScale.ofSpeedBetween(CFG, 75, 115, 115)
		assert(near(size, CFG.BigSize) and near(show, CFG.FullShow))
		size, show = MoveFxScale.ofSpeedBetween(CFG, 75, 115, 0 / 0)
		assert(near(size, CFG.SmallSize) and near(show, CFG.FaintShow))
		size = MoveFxScale.ofSpeedBetween(CFG, 75, 115, 500)
		assert(near(size, CFG.BigSize))
	end,

	["ofSpeedBetween on an empty window is a step at its fast end"] = function()
		local size = MoveFxScale.ofSpeedBetween(CFG, 100, 100, 100)
		assert(near(size, CFG.BigSize))
		size = MoveFxScale.ofSpeedBetween(CFG, 100, 100, 99)
		assert(near(size, CFG.SmallSize))
		size = MoveFxScale.ofSpeedBetween(CFG, 120, 100, 90)
		assert(near(size, CFG.SmallSize))
		size = MoveFxScale.ofSpeedBetween(CFG, 120, 100, 110)
		assert(near(size, CFG.BigSize))
	end,

	["ofSpeedBetween never gets smaller or fainter when faster"] = function()
		local lastSize, lastShow = 0, 0
		for speed = 0, 160, 5 do
			local size, show = MoveFxScale.ofSpeedBetween(CFG, 75, 115, speed)
			assert(size >= lastSize and show >= lastShow)
			lastSize, lastShow = size, show
		end
	end,

	["the wall push-off ring is sized over the window a push-off can happen in"] = function()
		local dash = CombatConfig.Dash
		local gate = CombatConfig.Movement.RunSpeed * dash.PushFastShare
		assert(CFG.WallPushFullSpeed > gate and CFG.WallPushFullSpeed <= dash.PushMax)
		local size = MoveFxScale.ofSpeedBetween(CFG, gate, CFG.WallPushFullSpeed, gate)
		assert(near(size, CFG.SmallSize))
		size = MoveFxScale.ofSpeedBetween(CFG, gate, CFG.WallPushFullSpeed, CFG.WallPushFullSpeed)
		assert(near(size, CFG.BigSize))
		-- the arrival drawn at the reference's size (multiplier 1) ...
		local share = (1 - CFG.SmallSize) / (CFG.BigSize - CFG.SmallSize)
		local reference = gate + share * (CFG.WallPushFullSpeed - gate)
		assert(reference >= 95 and reference <= 105)
		-- ... falls in the middle of the travel in which a top push from a run can still push off a wall
		local run = CombatConfig.Movement.RunSpeed
		local toReference = Moves.pushDistance(dash, dash.PushMax, reference, run)
		local toGate = Moves.pushDistance(dash, dash.PushMax, gate, run)
		assert(toGate > 0 and toReference / toGate > 0.3 and toReference / toGate < 0.7)
	end,

	["the wall push-off's looks have sane limits"] = function()
		for _, key in { "WallPushRingOn", "WallPushShadeOn", "WallPushRemnantOn" } do
			local on = (CFG :: any)[key]
			assert(on == 0 or on == 1, key)
		end
		assert(CFG.WallPushRingSize > 0 and CFG.WallPushRemnantSize > 0)
		assert(CFG.WallPushRingStart > 0 and CFG.WallPushRingStart < 1)
		assert(CFG.WallPushRingSpread > 0 and CFG.WallPushRingSpread <= 1)
		assert(CFG.WallPushRingSeconds > 0.05 and CFG.WallPushRingSeconds < 0.4)
		assert(CFG.WallPushRemnantSeconds > CFG.WallPushRingSeconds)
		assert(CFG.WallPushRingBright > 0 and CFG.WallPushRingBright <= 3)
		assert(CFG.WallPushRingGap > 0 and CFG.WallPushRingGap < 1)
		assert(CFG.WallPushShadeOpacity >= 0 and CFG.WallPushShadeOpacity <= 0.5)
		assert(CFG.WallPushHoldsTurn >= CombatConfig.Dash.TurnBurstSeconds)
	end,

	["the limits are sane"] = function()
		assert(CFG.SlowSpeed < CFG.FastSpeed)
		assert(CFG.SmallSize > 0 and CFG.SmallSize <= CFG.BigSize)
		assert(CFG.FaintShow > 0 and CFG.FaintShow <= CFG.FullShow and CFG.FullShow <= 1)
		assert(CFG.BoomFromCharge > 0 and CFG.BoomFromCharge <= 1)
	end,
}
