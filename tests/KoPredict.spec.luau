--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The KO-hit prediction (design/kill_mark_plan.md): does a launch carry a fighter off the oval?
local KoPredict = require("../src/shared/Core/KoPredict")

local phys = { groundDecay = 60, airDecay = 20, gravity = 196.2, maxSpeed = 200 }
local circle = { cx = 0, cz = 0, semiX = 100, semiZ = 100 }

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

return {
	["a floor slide goes v squared over twice the decay"] = function()
		assert(near(KoPredict.travel(phys, 60, 0), 30))
		assert(near(KoPredict.travel(phys, 120, 0), 120))
		assert(KoPredict.travel(phys, 0, 0) == 0)
	end,
	["lift carries it further, because the air fades slower"] = function()
		assert(KoPredict.travel(phys, 60, 30) > KoPredict.travel(phys, 60, 0))
	end,
	["the knock ceiling caps the carry"] = function()
		assert(near(KoPredict.travel(phys, 500, 0), KoPredict.travel(phys, 200, 0)))
	end,
	["a strong hit near the rim, outward, carries out"] = function()
		assert(KoPredict.carriesOut(phys, circle, 90, 0, 80, 0, 0, 3))
	end,
	["the same hit inward does not"] = function()
		assert(not KoPredict.carriesOut(phys, circle, 90, 0, -80, 0, 0, 3))
	end,
	["a weak hit in the middle does not"] = function()
		assert(not KoPredict.carriesOut(phys, circle, 0, 0, 40, 0, 0, 3))
	end,
	["only just reaching the rim is not enough, past the margin is"] = function()
		-- 60 studs/s slides 30 studs; from x = 70 the rim is 30 away
		assert(not KoPredict.carriesOut(phys, circle, 70, 0, 60, 0, 0, 3))
		assert(KoPredict.carriesOut(phys, circle, 75, 0, 60, 0, 0, 3))
	end,
	["the oval's short side is closer"] = function()
		local oval = { cx = 0, cz = 0, semiX = 100, semiZ = 50 }
		assert(KoPredict.carriesOut(phys, oval, 0, 0, 0, 80, 0, 3)) -- 53 studs of slide against a 50-stud runway
		assert(not KoPredict.carriesOut(phys, oval, 0, 0, 80, 0, 0, 3))
	end,
	["no launch, no call"] = function()
		assert(not KoPredict.carriesOut(phys, circle, 99, 0, 0, 0, 50, 3))
	end,
	["one call per victim per gap"] = function()
		assert(KoPredict.shouldCall(nil, 5, 1))
		assert(not KoPredict.shouldCall(5, 5.5, 1))
		assert(KoPredict.shouldCall(5, 6, 1))
	end,
}
