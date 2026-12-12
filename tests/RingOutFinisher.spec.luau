--!strict
local RingOutFinisher = require("../src/shared/Core/RingOutFinisher")

local function near(a: number, b: number, msg: string)
	assert(math.abs(a - b) < 1e-6, `{msg}: expected {b}, got {a}`)
end

local arena = {
	CenterX = 3000,
	CenterY = 100,
	CenterZ = 0,
	StartRadius = 97,
	EliminationDepth = 30,
}

return {
	["look: a built class plays its own scene"] = function()
		assert(RingOutFinisher.look("Dragon") == "Dragon", "Dragon")
	end,
	["look: nobody credited, an unbuilt, archived or odd class gets the plain light"] = function()
		for _, class in { nil, "Brawler", "Samurai", "Berserker", "", 5, true } :: { any } do
			assert(RingOutFinisher.look(class) == "Plain", `{tostring(class)} should be Plain`)
		end
	end,
	["place: an out through the bottom stands past the edge, at the crossing's height, leaning in"] = function()
		local p = RingOutFinisher.place(arena, 3000 + 104, 69, 0)
		assert(p, "a place")
		near(p.x, 3000 + 97 + RingOutFinisher.OUT_PAST, "x past the edge")
		near(p.z, 0, "z")
		near(p.y, 69, "crossing height")
		assert(not p.side, "a bottom out")
		near(p.upY, math.cos(math.rad(15)), "15 degrees from upright")
		assert(p.upX < 0, "leans back toward the centre")
		near(p.upX * p.upX + p.upY * p.upY + p.upZ * p.upZ, 1, "a unit axis")
		near(p.outX, 1, "out along +X")
	end,
	["place: an out past the side leans 45 degrees in"] = function()
		local p = RingOutFinisher.place(arena, 3000, 140, -200)
		assert(p, "a place")
		assert(p.side, "a side out")
		near(p.upY, math.cos(math.rad(45)), "45 degrees")
		assert(p.upZ > 0, "leans back toward the centre (+Z from the -Z side)")
		near(p.z, -(97 + RingOutFinisher.OUT_PAST), "past the edge on the -Z side")
	end,
	["place: every side of the oval leans toward the centre"] = function()
		for i = 0, 7 do
			local a = i * math.pi / 4
			local p = RingOutFinisher.place(arena, 3000 + math.cos(a) * 110, 60, math.sin(a) * 110)
			assert(p, "a place")
			local towardX, towardZ = 3000 - p.x, 0 - p.z
			assert(p.upX * towardX + p.upZ * towardZ > 0, `side {i} leans in`)
		end
	end,
	["place: no position, or not a number, gives nothing"] = function()
		assert(RingOutFinisher.place(arena, nil, 60, 0) == nil, "nil x")
		assert(RingOutFinisher.place(arena, 0, "a", 0) == nil, "string y")
		assert(RingOutFinisher.place(arena, 0 / 0, 60, 0) == nil, "nan")
	end,
	["admit: up to the cap at once, then the light alone"] = function()
		assert(RingOutFinisher.admit(0), "none playing")
		assert(RingOutFinisher.admit(RingOutFinisher.MAX_SCENES - 1), "one below the cap")
		assert(not RingOutFinisher.admit(RingOutFinisher.MAX_SCENES), "at the cap")
	end,
}
