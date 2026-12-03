-- The owner's rules for legs (Core/Legs): the foot is never in front of the knee, and a planted foot never slides.
local roblox = require("@lune/roblox")
local CFrame = roblox.CFrame
local Legs = require("../src/shared/Core/Legs") :: any

local TORSO = CFrame.new(0, 0, 0)

-- how far the foot is in front of the knee, for a leg that faces -z
local function ahead(leg): number
	local way = -leg.ZVector
	return (leg * roblox.Vector3.new(0, -1, 0) - leg * roblox.Vector3.new(0, 1, 0)):Dot(
		way * roblox.Vector3.new(1, 0, 1)
	)
end

-- a leg turned about its hip: degrees > 0 swings the foot forward
local function swung(degrees: number)
	return CFrame.new(0.5, -1, 0) * CFrame.Angles(math.rad(degrees), 0, 0) * CFrame.new(0, -1, 0)
end

return {
	["a leg standing on its heel gets its foot back behind the knee"] = function()
		for _, degrees in { 5, 15, 25, 40 } do
			assert(ahead(swung(degrees)) > 0, "the test's own leg should be wrong")
			local bent = Legs.bend(TORSO, swung(degrees))
			assert(ahead(bent) < 0, `still on the heel at {degrees} degrees`)
		end
	end,
	["a leg that is already bent back is left alone"] = function()
		local leg = swung(-35)
		assert((Legs.bend(TORSO, leg).Position - leg.Position).Magnitude < 0.03)
	end,
	["a standing leg turned outwards is pointed straight ahead"] = function()
		local out = CFrame.Angles(0, math.rad(-35), math.rad(8)) * swung(10)
		local leg = Legs.bend(TORSO, out)
		assert(math.abs(leg.LookVector.X) < 0.02 and math.abs(leg.UpVector.X) < 0.02)
	end,
	["a kick is left alone"] = function()
		local leg = swung(95)
		assert(Legs.bend(TORSO, leg) == leg)
	end,
	["feet take steps, never slide, and never pass the knee"] = function()
		for _, travel in { 0, 1, 3.5, 5 } do
			local w = Legs.new(0, 0, 0)
			local at, steps = 0, 0
			for frame = 0, 75 do
				local since = frame % 19
				if since == 0 then
					Legs.punch(w, 0, -(at + travel), if steps % 2 == 0 then -1 else 1, 0)
					steps += 1
				end
				local goal = steps * travel
				local speed = math.min(26, (goal - at) * 60)
				at += speed / 60
				local before = { w.right.x, w.right.z, w.left.x, w.left.z }
				local up = { w.right.swing, w.left.swing }
				Legs.update(w, 1 / 60, 0, -at, 0, -speed, 0)
				for k, foot in { w.right, w.left } do
					if not foot.swing and not up[k] and foot.up == 0 then -- (its toes may be trailing)
						assert(
							foot.x == before[k * 2 - 1] and foot.z == before[k * 2],
							"a planted foot slid"
						)
					end
					local leg = Legs.pose(TORSO, foot.side, foot.x, foot.z + at, foot.up, foot.step)
					assert(ahead(leg) < 0, "the foot is in front of the knee")
				end
			end
		end
	end,
}
