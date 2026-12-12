--!strict
-- Check the meter readings used by the HUD and the speed a single movement step allows.
local CombatConfig = require("../src/shared/Config/CombatConfig")
local VelocityMeter = require("../src/shared/Core/VelocityMeter")

local CFG = CombatConfig.Meter

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

return {
	["a new body gets its configured reading clamped to the meter"] = function()
		local cfg = table.clone(CFG)
		for _, start in { -1, 0, CFG.Start, CFG.Max, CFG.Max + 1 } do
			cfg.Start = start
			assert(VelocityMeter.start(cfg) == math.clamp(start, 0, CFG.Max))
		end
		cfg.Start = 0 / 0
		assert(VelocityMeter.start(cfg) == 0)
	end,

	["the HUD keeps fractional readings and clamps both ends"] = function()
		for _, value in { -1, 0, CFG.Max / 3, CFG.Max, CFG.Max + 1 } do
			assert(VelocityMeter.meter(CFG, value) == math.clamp(value, 0, CFG.Max))
		end
	end,

	["each quarter of the speed range takes one quarter of the meter"] = function()
		for _, share in { 0.25, 0.5, 0.75 } do
			local speed = CFG.MinSpeed + share * (CFG.MaxSpeed - CFG.MinSpeed)
			assert(near(VelocityMeter.topSpeed(CFG, share * CFG.Max), speed))
			assert(near(VelocityMeter.forSpeed(CFG, speed), share * CFG.Max))
		end
		assert(VelocityMeter.topSpeed(CFG, -1) == CFG.MinSpeed)
		assert(VelocityMeter.topSpeed(CFG, 0 / 0) == CFG.MinSpeed)
	end,

	["speeds at or outside the running range map to an empty or full meter"] = function()
		for _, speed in { CFG.MinSpeed - 1, CFG.MinSpeed, 0 / 0 } do
			assert(VelocityMeter.forSpeed(CFG, speed) == 0)
		end
		for _, speed in { CFG.MaxSpeed, CFG.MaxSpeed + 1 } do
			assert(VelocityMeter.forSpeed(CFG, speed) == CFG.Max)
		end
	end,

	["a speed range with no rise maps to a full meter"] = function()
		local cfg = table.clone(CFG)
		for _, maximum in { cfg.MinSpeed, cfg.MinSpeed - 1 } do
			cfg.MaxSpeed = maximum
			assert(VelocityMeter.forSpeed(cfg, cfg.MinSpeed) == cfg.Max)
		end
	end,

	["a step without positive elapsed time keeps the clamped reading"] = function()
		for _, dt in { 0, -1, 0 / 0 } do
			for _, held in { false, true } do
				for _, value in { -1, CFG.Max / 2, CFG.Max + 1 } do
					assert(
						VelocityMeter.step(CFG, value, held, dt) == math.clamp(value, 0, CFG.Max)
					)
				end
			end
		end
	end,

	["holding Shift fills from the clamped reading at the configured rate"] = function()
		local quarter = CFG.Max / 4
		local dt = quarter / CFG.FillPerSecond
		assert(near(VelocityMeter.step(CFG, 0 / 0, true, dt), quarter))
		assert(near(VelocityMeter.step(CFG, quarter, true, dt), 2 * quarter))
		assert(VelocityMeter.step(CFG, CFG.Max - quarter / 2, true, dt) == CFG.Max)
	end,

	["releasing just above the drain floor uses only the time needed to reach it"] = function()
		local floor = VelocityMeter.forSpeed(CFG, CFG.DrainAboveSpeed)
		local extra = (CFG.Max - floor) / 100
		local dt = extra / CFG.DrainPerSecond
		assert(VelocityMeter.step(CFG, floor, false, dt) == floor)
		assert(near(VelocityMeter.step(CFG, floor + extra, false, dt / 2), floor + extra / 2))
		assert(near(VelocityMeter.step(CFG, floor + extra, false, dt), floor))
		assert(VelocityMeter.step(CFG, floor + extra, false, dt * 2) == floor)
	end,
}
