--!strict
-- The combat rework's movement rules (design/combat-rework-prompt.md, section 1), checked against the
-- real numbers in Config/CombatConfig. Spec files are required BY the runner: paths are relative to tests/.
local Momentum = require("../src/shared/Core/Momentum")
local VelocityMeter = require("../src/shared/Core/VelocityMeter")
local GameConfig = require("../src/shared/Config/GameConfig")
local CombatConfig = require("../src/shared/Config/CombatConfig")

local CFG = CombatConfig.movementSettings(GameConfig.Movement :: any)
local METER = CombatConfig.Meter
local STEP = 1 / 60
local TOP_GEAR = METER.Max -- a full meter

local function run(
	state: Momentum.State,
	x: number,
	z: number,
	seconds: number,
	top: number?
): Momentum.State
	for _ = 1, math.floor(seconds / STEP + 0.5) do
		state = Momentum.step(state, CFG, x, z, true, STEP, nil, nil, top)
	end
	return state
end

-- Running at this speed toward -Z.
local function atSpeed(speed: number): Momentum.State
	local state = Momentum.new(0, -1)
	state.speed = speed
	return state
end

local function near(a: number, b: number, tolerance: number): boolean
	return math.abs(a - b) <= tolerance
end

return {
	["holding Shift fills the meter to 100, and it sets the running speed"] = function()
		assert(METER.Max == 100, "DESIGN: the meter caps at 100")
		assert(
			METER.MaxSpeed == CFG.MaxSpeed,
			"Movement.MaxSpeed must equal the meter's fastest speed"
		)
		local value = 0
		for _ = 1, 60 * 10 do
			value = VelocityMeter.step(METER, value, true, STEP)
		end
		assert(value == METER.Max, `held long enough it is full, got {value}`)
		assert(VelocityMeter.topSpeed(METER, 0) == METER.MinSpeed)
		assert(VelocityMeter.topSpeed(METER, METER.Max) == METER.MaxSpeed)
		assert(VelocityMeter.topSpeed(METER, 9999) == METER.MaxSpeed, "past full is still the cap")
		assert(VelocityMeter.topSpeed(METER, 60) > VelocityMeter.topSpeed(METER, 30))
		assert(VelocityMeter.meter(METER, 0 / 0) == 0, "nonsense is empty")
		local start = VelocityMeter.start(METER)
		assert(start >= 0 and start <= METER.Max)
	end,

	["letting go drains the meter, but only above 50 studs/s"] = function()
		local floor = VelocityMeter.forSpeed(METER, METER.DrainAboveSpeed)
		assert(near(VelocityMeter.topSpeed(METER, floor), METER.DrainAboveSpeed, 0.001))
		local value = METER.Max
		local oneSecond = value
		for step = 1, 60 * 30 do
			value = VelocityMeter.step(METER, value, false, STEP)
			if step == 60 then
				oneSecond = value
			end
		end
		assert(
			near(oneSecond, METER.Max - METER.DrainPerSecond, 0.01),
			`a second of drain, got {oneSecond}`
		)
		assert(near(value, floor, 0.001), `it stops draining at the 50 studs/s mark, got {value}`)
		-- At or below that mark nothing drains: it stays where it was left.
		local low = floor * 0.5
		for _ = 1, 60 * 30 do
			low = VelocityMeter.step(METER, low, false, STEP)
		end
		assert(low == floor * 0.5, `below the mark the meter is kept, got {low}`)
		assert(VelocityMeter.step(METER, low, true, 1) > low, "and Shift fills it from there")
	end,

	["turning is free up to 50 studs/s and only heavy in the fastest gears"] = function()
		local free = Momentum.turnRate(CFG, 50)
		assert(
			near(math.deg(free), CFG.TurnRateLowSpeed, 0.01),
			`50 studs/s turns at {math.deg(free)}`
		)
		assert(Momentum.turnRate(CFG, 75) < free, "75 is heavier than 50")
		assert(near(math.deg(Momentum.turnRate(CFG, CFG.MaxSpeed)), CFG.TurnRateHighSpeed, 0.01))
		local quick = run(atSpeed(50), 1, 0, 0.2, 50)
		assert(
			quick.headingX > 0.99,
			`at 50 a right-angle turn is there in 0.2 s, heading x {quick.headingX}`
		)
	end,

	["top gear at rest still has to accelerate from zero"] = function()
		local top = VelocityMeter.topSpeed(METER, TOP_GEAR)
		local state = run(Momentum.new(0, -1), 0, -1, 0.1, top)
		assert(
			state.speed <= CFG.Acceleration * 0.1 + 0.01,
			`0.1 s in and already at {state.speed}`
		)
		assert(state.speed > 0)
		assert(
			near(run(state, 0, -1, 10, top).speed, top, 0.01),
			"it does get to the meter's speed"
		)
	end,

	["speed builds only as far as the gear allows"] = function()
		local walk = VelocityMeter.topSpeed(METER, 0)
		assert(near(run(Momentum.new(0, -1), 0, -1, 10, walk).speed, walk, 0.01))
	end,

	["shifting down eases the speed off as a coast, it never deletes it"] = function()
		local walk = VelocityMeter.topSpeed(METER, 0)
		local state = run(atSpeed(CFG.MaxSpeed), 0, -1, 1, walk)
		assert(
			near(state.speed, CFG.MaxSpeed - CFG.OverspeedDeceleration, 0.2),
			`after one second over the meter's speed: {state.speed}`
		)
		assert(state.speed > walk)
	end,

	["letting go of every key coasts gradually to rest on the same heading"] = function()
		local state = run(atSpeed(CFG.MaxSpeed), 0, 0, 1)
		assert(
			near(state.speed, CFG.MaxSpeed - CFG.CoastDeceleration, 0.2),
			`one second of coast: {state.speed}`
		)
		assert(state.headingX == 0 and state.headingZ == -1, "a coast never turns")
		assert(run(state, 0, 0, 10).speed == 0, "and it does stop")
	end,

	["the opposite direction brakes first, and only then builds speed the other way"] = function()
		local early = run(atSpeed(CFG.MaxSpeed), 0, 1, 0.3)
		assert(early.headingZ == -1, "still travelling the old way while braking")
		assert(
			early.speed < CFG.MaxSpeed and early.speed > 0,
			`braking, not flipped: {early.speed}`
		)
		local late = run(early, 0, 1, 3)
		assert(late.headingZ > 0.99, "turned round once the speed was gone")
		assert(late.speed > 10, "and running the other way")
	end,

	["a turn is immediate when slow and a wide arc when fast"] = function()
		local slow = run(atSpeed(6), 1, 0, 0.2, 6)
		assert(
			slow.headingX > 0.99,
			`at a walk the turn is there in 0.2 s, heading x {slow.headingX}`
		)
		local fast = run(atSpeed(CFG.MaxSpeed), 1, 0, 0.2)
		assert(
			fast.headingX < 0.5,
			`at full speed 0.2 s is only part of the arc, heading x {fast.headingX}`
		)
		assert(fast.headingZ < 0, "and the old travel is still carrying them forward")
		assert(near(fast.speed, CFG.MaxSpeed, 0.01), "turning keeps the speed")
		local done = run(fast, 1, 0, 3)
		assert(done.headingX > 0.99, "the arc does line up with the new heading in the end")
	end,

	["a diagonal is no faster than a straight line"] = function()
		local top = VelocityMeter.topSpeed(METER, TOP_GEAR)
		local state = run(Momentum.new(0, -1), 1, -1, 10, top)
		assert(state.speed <= top + 0.001, `diagonal speed {state.speed} over {top}`)
	end,
}
