--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The air punch's arc (design/air-punch-plan.md, agreed 2026-12-06), on the game's real settings: one push, worked
-- out like a throw, that lands the body at the aim when the punch strikes, at any frame rate, under gravity.
local AirPunch = require("../src/shared/Core/AirPunch")
local CombatConfig = require("../src/shared/Config/CombatConfig")
local GameConfig = require("../src/shared/Config/GameConfig")

local AIR: any = (CombatConfig :: any).AirPunch
local WINDUP: number = GameConfig.Punch.AirWindup
local REACH: number = GameConfig.Punch.AirReach
local GRAVITY = 196.2

type Vec = { number }
local ZERO: Vec = { 0, 0, 0 }

-- Flies one air punch the way the movement script does: at each frame it asks for the share to hold, holds it
-- until the next frame, and physics does the rest. `frame(k)` is how long frame k lasts. Returns where the body is
-- when the punch strikes, the biggest change in velocity the script made in one frame, and whether it fell short.
local function fly(
	to: Vec,
	own: Vec,
	shed: Vec,
	gravity: number,
	seconds: number,
	frame: (number) -> number,
	cfg: any?
): (Vec, number, boolean)
	local settings = cfg or AIR
	local px, py, pz, short = AirPunch.push(
		settings,
		to[1],
		to[2],
		to[3],
		own[1],
		own[2],
		own[3],
		shed[1],
		shed[2],
		shed[3],
		gravity,
		seconds
	)
	local t, given, k = 0, 0, 0
	local step = frame(0) -- the script only knows how long the LAST frame was
	local lastX, lastY, lastZ = shed[1], shed[2], shed[3]
	local worst = 0
	while t < seconds do
		local share = AirPunch.share(settings, t, step, given)
		local x = AirPunch.carried(px, shed[1], share)
		local y = AirPunch.carried(py, shed[2], share)
		local z = AirPunch.carried(pz, shed[3], share)
		worst = math.max(worst, math.sqrt((x - lastX) ^ 2 + (y - lastY) ^ 2 + (z - lastZ) ^ 2))
		lastX, lastY, lastZ = x, y, z
		local length = frame(k)
		given += share * (math.min(t + length, seconds) - t)
		t += length
		step = length
		k += 1
	end
	local rest = seconds - given
	return {
		own[1] * seconds + px * given + shed[1] * rest,
		own[2] * seconds + py * given + shed[2] * rest - 0.5 * gravity * seconds * seconds,
		own[3] * seconds + pz * given + shed[3] * rest,
	},
		worst,
		short
end

local function even(fps: number): (number) -> number
	return function()
		return 1 / fps
	end
end

-- Frames of uneven length: a hitching screen.
local function uneven(k: number): number
	return ({ 0.011, 0.034, 0.016, 0.05, 0.008, 0.022, 0.07, 0.016 })[k % 8 + 1]
end

local function off(at: Vec, to: Vec): number
	return math.sqrt((at[1] - to[1]) ^ 2 + (at[2] - to[2]) ^ 2 + (at[3] - to[3]) ^ 2)
end

return {
	["the numbers make sense together"] = function()
		assert(
			AIR.BuildSeconds > 0 and AIR.BuildSeconds < WINDUP / 2,
			"the push is in well before the strike"
		)
		assert(AIR.HitKeep > 0 and AIR.HitKeep < 1)
		assert(AIR.Fade > 0 and AIR.StopShort > 0)
		assert(AIR.MaxPush <= 100, "no faster than the old glide could go, give or take")
	end,

	["it stops short of the aim and never goes past its reach"] = function()
		assert(AirPunch.travel(AIR, 12, REACH) == 12 - AIR.StopShort)
		assert(AirPunch.travel(AIR, AIR.StopShort - 1, REACH) == 0, "already on top of them")
		assert(AirPunch.travel(AIR, 500, REACH) == REACH)
		assert(AirPunch.travel(AIR, 0 / 0, REACH) == 0)
	end,

	["the push builds in a ramp and then runs half a build behind the clock"] = function()
		local b = AIR.BuildSeconds
		assert(AirPunch.reach(b, 0) == 0 and AirPunch.reach(b, -1) == 0)
		assert(math.abs(AirPunch.reach(b, b) - b / 2) < 1e-9)
		assert(math.abs(AirPunch.reach(b, b / 2) - b / 8) < 1e-9, "a quarter of that at half way")
		assert(math.abs(AirPunch.reach(b, 0.2) - (0.2 - b / 2)) < 1e-9)
		assert(AirPunch.reach(0, 0.2) == 0.2, "no build: all of it at once")
		assert(AirPunch.reach(b, 0 / 0) == 0)
	end,

	["a level target 12 studs away is reached as the punch strikes, at any frame rate"] = function()
		local to = { 12, 0, 0 }
		for _, fps in { 15, 30, 60, 144 } do
			local at, _, short = fly(to, ZERO, ZERO, GRAVITY, WINDUP, even(fps))
			assert(not short, `{fps} fps fell short`)
			assert(off(at, to) < 0.05, `{fps} fps ended {off(at, to)} studs off`)
		end
		local at = fly(to, ZERO, ZERO, GRAVITY, WINDUP, uneven)
		assert(off(at, to) < 0.5, `uneven frames ended {off(at, to)} studs off`)
	end,

	["gravity is never switched off: a level throw goes up first and comes down onto the aim"] = function()
		local _, py = AirPunch.push(AIR, 12, 0, 0, 0, 0, 0, 0, 0, 0, GRAVITY, WINDUP)
		assert(py > 15, `a level throw needs lift against gravity, got {py}`)
		local _, weightless = AirPunch.push(AIR, 12, 0, 0, 0, 0, 0, 0, 0, 0, 0, WINDUP)
		assert(weightless == 0, "and only against gravity")
		-- Half way there the body is above the straight line, at the end it is on it: an arc.
		local px, py2, pz = AirPunch.push(AIR, 12, 0, 0, 0, 0, 0, 0, 0, 0, GRAVITY, WINDUP)
		local t = WINDUP / 2
		local given = AirPunch.reach(AIR.BuildSeconds, t)
		local height = py2 * given - 0.5 * GRAVITY * t * t
		assert(height > 0.5, `mid-flight it is {height} above the line`)
		assert(px > 0 and pz == 0)
	end,

	["at 60 frames a second no step of a 12 stud throw jolts the body"] = function()
		local _, worst = fly({ 12, 0, 0 }, ZERO, ZERO, GRAVITY, WINDUP, even(60))
		assert(worst <= 16, `one step changed the velocity by {worst}`)
		-- and the ramp is what does it: with no build the whole push lands in one step
		local sudden = table.clone(AIR)
		sudden.BuildSeconds = 0
		local _, jolt = fly({ 12, 0, 0 }, ZERO, ZERO, GRAVITY, WINDUP, even(60), sudden)
		assert(jolt > 40, `with no build it should jolt, got {jolt}`)
	end,

	["the push is added to what the body is already doing"] = function()
		local function size(own: Vec): number
			local x, y, z =
				AirPunch.push(AIR, 12, 0, 0, own[1], own[2], own[3], 0, 0, 0, GRAVITY, WINDUP)
			return math.sqrt(x * x + y * y + z * z)
		end
		local still = size(ZERO)
		assert(size({ 30, 0, 0 }) < still, "already heading there: a smaller push")
		assert(size({ -30, 0, 0 }) > still, "flying away: a larger one")
		-- and the body's own travel is kept: it still arrives
		for _, own in { { 30, 0, 0 }, { 0, 0, 25 }, { 10, -40, 0 } } do
			local at, _, short = fly({ 12, 0, 0 }, own, ZERO, GRAVITY, WINDUP, even(60))
			assert(not short and off(at, { 12, 0, 0 }) < 0.05, "it arrives whatever it was doing")
		end
	end,

	["reach on the level is what it was, and reach upward is shorter"] = function()
		local level, _, levelShort = fly({ REACH, 0, 0 }, ZERO, ZERO, GRAVITY, WINDUP, even(60))
		assert(
			not levelShort and off(level, { REACH, 0, 0 }) < 0.05,
			"16 studs on the level, from rest"
		)
		local up, _, upShort = fly({ 0, REACH, 0 }, ZERO, ZERO, GRAVITY, WINDUP, even(60))
		assert(upShort, "16 studs straight up is out of reach")
		assert(up[2] < REACH - 2, `it climbed {up[2]}`)
		-- the plan's own cases: 6 studs above and 6 below a target 12 away are both reached
		for _, dy in { 6, -6 } do
			local at, _, short = fly({ 12, dy, 0 }, ZERO, ZERO, GRAVITY, WINDUP, even(60))
			assert(not short and off(at, { 12, dy, 0 }) < 0.05, `{dy} studs off level`)
		end
		local _, belowY = AirPunch.push(AIR, 12, -6, 0, 0, 0, 0, 0, 0, 0, GRAVITY, WINDUP)
		local _, aboveY = AirPunch.push(AIR, 12, 6, 0, 0, 0, 0, 0, 0, 0, GRAVITY, WINDUP)
		assert(aboveY > belowY + 30, "a target above takes far more of the push")
	end,

	["a throw that would need too much gets the ceiling along the same line and falls short"] = function()
		local own = { -70, 0, 0 } -- flying hard away from the aim
		local x, y, z, short = AirPunch.push(AIR, 12, 0, 0, own[1], 0, 0, 0, 0, 0, GRAVITY, WINDUP)
		assert(short)
		assert(
			math.abs(math.sqrt(x * x + y * y + z * z) - AIR.MaxPush) < 1e-6,
			"all of the ceiling"
		)
		local free = table.clone(AIR)
		free.MaxPush = 1e6
		local fx, fy = AirPunch.push(free, 12, 0, 0, own[1], 0, 0, 0, 0, 0, GRAVITY, WINDUP)
		assert(math.abs(x * fy - y * fx) < 1e-6, "along the line the full throw would have taken")
		local at = fly({ 12, 0, 0 }, own, ZERO, GRAVITY, WINDUP, even(60))
		assert(at[1] < 10, "and it does not arrive")
	end,

	["in a launch the share it gives up leaves as the push arrives, with no jump"] = function()
		-- thrown at 60 along z and rising at 40: it keeps 70 % and sheds the rest over the build
		local own, shed = { 0, 28, 42 }, { 0, 12, 18 }
		assert(
			AirPunch.carried(50, 18, 0) == 18,
			"at the click it still carries all it is shedding"
		)
		assert(AirPunch.carried(50, 18, 1) == 50, "and at the end only the push")
		for _, fps in { 15, 60 } do
			local at, worst, short = fly({ 10, 0, 0 }, own, shed, GRAVITY * 0.7, WINDUP, even(fps))
			assert(
				not short and off(at, { 10, 0, 0 }) < 0.05,
				`{fps} fps ended {off(at, { 10, 0, 0 })} off`
			)
			if fps == 60 then
				-- A throw across a launch is the biggest change there is (here about 97 studs/s in all), and
				-- it still arrives as a ramp: no step makes more than its own slice of the build.
				local px, py, pz =
					AirPunch.push(AIR, 10, 0, 0, 0, 28, 42, 0, 12, 18, GRAVITY * 0.7, WINDUP)
				local whole = math.sqrt((px - 0) ^ 2 + (py - 12) ^ 2 + (pz - 18) ^ 2)
				local slice = whole * (1 / 60) / AIR.BuildSeconds
				assert(
					worst <= slice + 1e-6,
					`one step changed the velocity by {worst}, a slice is {slice}`
				)
				assert(worst < whole / 3, "nowhere near the whole change in one step")
			end
		end
	end,

	["a late step is made up for, and the share stays between nothing and all of it"] = function()
		local b = AIR.BuildSeconds
		assert(AirPunch.share(AIR, 0, 1 / 60, 0) > 0 and AirPunch.share(AIR, 0, 1 / 60, 0) < 0.2)
		assert(
			AirPunch.share(AIR, 0.2, 1 / 60, AirPunch.reach(b, 0.2)) > 0.999,
			"on the clock: all of it"
		)
		assert(AirPunch.share(AIR, 0.2, 1 / 60, 10) == 0, "ahead of the clock: it waits")
		assert(AirPunch.share(AIR, 0.2, 1 / 60, 0) == 1, "behind: never more than all of it")
		local behind = AirPunch.share(AIR, b / 2, 1 / 60, 0)
		local onTime = AirPunch.share(AIR, b / 2, 1 / 60, AirPunch.reach(b, b / 2))
		assert(behind > onTime, "a body behind the clock is given more")
		assert(
			AirPunch.share(AIR, 0.01, 0, 0) == 0 and AirPunch.share(AIR, 0.2, 0, 0) == 1,
			"no step to hold"
		)
		assert(AirPunch.share(AIR, 0 / 0, 1 / 60, 0) == 0)
	end,

	["with no time left there is no push at all"] = function()
		local x, y, z, short = AirPunch.push(AIR, 12, 0, 0, 0, 0, 0, 0, 0, 0, GRAVITY, 0)
		assert(x == 0 and y == 0 and z == 0 and short)
		local nx, ny, nz = AirPunch.push(AIR, 0 / 0, 0, 0, 0, 0, 0, 0, 0, 0, GRAVITY, WINDUP)
		assert(nx == 0 and ny == 0 and nz == 0, "a bad number throws nothing")
	end,

	["after the strike the push fades steadily and never turns round"] = function()
		local x, z = AirPunch.fade(AIR, 30, 40, 0.1)
		local left = math.sqrt(x * x + z * z)
		assert(math.abs(left - (50 - AIR.Fade * 0.1)) < 1e-9, "at the fade's rate")
		assert(math.abs(x / z - 0.75) < 1e-9, "along the same line")
		local gx, gz = AirPunch.fade(AIR, 3, 4, 1)
		assert(gx == 0 and gz == 0, "to nothing, not backward")
		local sx, sz = AirPunch.fade(AIR, 0, 0, 0.1)
		assert(sx == 0 and sz == 0)
		local bx, bz = AirPunch.fade(AIR, 0 / 0, 4, 0.1)
		assert(bx == 0 and bz == 0)
		-- a miss carries the body on past the aim: the plan's "about 8 to 20 studs"
		local speed, past = 12 / (WINDUP - AIR.BuildSeconds / 2), 0
		while speed > 0 do
			past += speed / 60
			speed = math.max(speed - AIR.Fade / 60, 0)
		end
		assert(past > 8 and past < 25, `a missed 12 stud throw carries {past} studs past`)
	end,

	["the switch reads as on or off"] = function()
		local off0 = table.clone(AIR)
		off0.Arc = 0
		local on1 = table.clone(AIR)
		on1.Arc = 1
		assert(AirPunch.on(on1) and not AirPunch.on(off0))
	end,
}
