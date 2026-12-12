--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The ring-out rework's rules (design/kits/ringout_rework_plan_v1.md): which way a mobility move goes, that a throw
-- goes away from its thrower, and how far a throw carries.
local KitThrow = require("../src/shared/Core/KitThrow")

local function near(a: number, b: number, eps: number?): boolean
	return math.abs(a - b) <= (eps or 1e-6)
end

return {
	["aim follows the keys when any is held"] = function()
		local x, z = KitThrow.aim(3, 4, 1, 0)
		assert(near(x, 0.6) and near(z, 0.8))
	end,
	["aim backwards with the keys is allowed"] = function()
		local x, z = KitThrow.aim(0, 1, 0, -1)
		assert(near(x, 0) and near(z, 1))
	end,
	["aim with no keys is the facing"] = function()
		local x, z = KitThrow.aim(0, 0, 0, -2)
		assert(near(x, 0) and near(z, -1))
	end,
	["aim with no keys goes back for the roll"] = function()
		local x, z = KitThrow.aim(0, 0, 0, -1, true)
		assert(near(x, 0) and near(z, 1))
		-- but keys still win over the back-flip default
		local kx, kz = KitThrow.aim(1, 0, 0, -1, true)
		assert(near(kx, 1) and near(kz, 0))
	end,
	["aim with nothing at all still gives a unit way"] = function()
		local x, z = KitThrow.aim(0, 0, 0, 0)
		assert(near(math.sqrt(x * x + z * z), 1))
	end,
	["away points from the thrower to the target"] = function()
		local x, z = KitThrow.away(0, 0, -5, 0, 0, 1)
		assert(near(x, -1) and near(z, 0))
	end,
	["away from a blast on the near side goes away from the thrower, not back over them"] = function()
		-- the thrower at the origin, the blast 10 ahead (+z), a fighter just short of the blast at z = 8:
		-- out from the blast's middle would be -z (back at the thrower); away from the thrower is +z
		local x, z = KitThrow.away(0, 0, 0, 8, 0, -1)
		assert(near(x, 0) and near(z, 1))
	end,
	["away on top of the thrower uses the fallback"] = function()
		local x, z = KitThrow.away(2, 2, 2, 2, 0, -3)
		assert(near(x, 0) and near(z, -1))
	end,
	["carry of a flat throw is its slide"] = function()
		-- v^2 / (2 x decay), the balance sheet's own slide
		assert(near(KitThrow.carry(60, 0, 196.2, 20, 60), 30))
	end,
	["carry grows with a little lift (it fades slower in the air)"] = function()
		local flat = KitThrow.carry(85, 0, 196.2, 20, 60)
		local lifted = KitThrow.carry(85, 35, 196.2, 20, 60)
		assert(lifted > flat)
	end,
	["carry of a near-vertical throw is short"] = function()
		-- the old Glacier: 25 out, 110 up
		assert(KitThrow.carry(25, 110, 196.2, 20, 60) < 20)
	end,
	["carry never goes negative"] = function()
		assert(KitThrow.carry(5, 500, 196.2, 20, 60) >= 0)
		assert(KitThrow.carry(-10, 0, 196.2, 20, 60) == 0)
	end,
}
