--!strict
local RoundCinema = require("../src/shared/Core/RoundCinema")

local function near(a: number, b: number, msg: string)
	assert(math.abs(a - b) < 1e-6, `{msg}: expected {b}, got {a}`)
end

local circle = { CenterX = 10, CenterZ = -5, StartRadius = 50 }
local oval = { CenterX = 0, CenterZ = 0, StartRadius = 30, SemiX = 60, SemiZ = 30 }

return {
	["edgePoint: a point far out lands on the circle on the same line"] = function()
		local x, z = RoundCinema.edgePoint(circle, 10 + 300, -5)
		near(x, 60, "x")
		near(z, -5, "z")
	end,
	["edgePoint: on an oval, each axis meets its own semi-axis"] = function()
		local x, z = RoundCinema.edgePoint(oval, 0, 90)
		near(x, 0, "x on the z axis")
		near(z, 30, "z semi-axis")
		x, z = RoundCinema.edgePoint(oval, -200, 0)
		near(x, -60, "x semi-axis")
		near(z, 0, "z on the x axis")
	end,
	["edgePoint: the centre itself still gives an edge"] = function()
		local x, z = RoundCinema.edgePoint(circle, 10, -5)
		near(x, 60, "along +X")
		near(z, -5, "z")
	end,
	["outward: from the centre when nobody knocked you"] = function()
		local x, z = RoundCinema.outward(circle, 60, -5, nil, nil)
		near(x, 1, "x")
		near(z, 0, "z")
	end,
	["outward: away from the knocker when they stood inside the ring"] = function()
		local x, z = RoundCinema.outward(circle, 60, -5, 40, -15)
		near(x, 2 / math.sqrt(5), "x")
		near(z, 1 / math.sqrt(5), "z")
	end,
	["outward: a knocker standing outside the edge is ignored"] = function()
		local x, z = RoundCinema.outward(circle, 60, -5, 80, -5)
		near(x, 1, "back to the centre's direction")
		near(z, 0, "z")
	end,
}
