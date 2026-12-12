--!strict
-- RingOutFinisher - the rules of the ring-out finisher (design/ringout_vfx_plan.md, agreed by the owner 2026-12-11:
-- "Yes, Dragon first"). When a body crosses the out line, every screen plays a short scene in the theme of the class
-- of whoever knocked them off, then a column of light where they went out; a fall with nobody credited gets the plain
-- light alone. Pure Luau, no instances: RingOutFinisherController turns the answers into an effect.
--
--   look   which finisher plays: the pusher's class when its scene is built, otherwise "Plain".
--   place  where the scene stands and which way its light leans: on the line from the arena's centre through the
--          crossing, OUT_PAST studs past the edge (clear of the arena's side, and of the victim's own camera, which
--          RoundCinema keeps 8 studs out), at the crossing's height; leaning in toward the arena, LEAN_BOTTOM degrees
--          for an out through the bottom, LEAN_SIDE for an out past the side, as Smash tilts its corner blasts.
--   admit  whether one more scene may start while others play; past the cap a ring-out gets the light alone.

local RoundCinema: any
if script then
	RoundCinema = require((script :: any).Parent.RoundCinema)
else
	RoundCinema = (require :: any)("./RoundCinema") -- the Lune test runner
end

local RingOutFinisher = {}

-- The classes whose scene is built. The rest show the plain light until theirs is made (plan: Dragon first).
RingOutFinisher.BUILT = {
	Dragon = true,
} :: { [string]: boolean }

RingOutFinisher.OUT_PAST = 18 -- studs past the arena's edge
RingOutFinisher.LEAN_BOTTOM = 15 -- degrees in from upright
RingOutFinisher.LEAN_SIDE = 45
RingOutFinisher.MAX_SCENES = 4 -- at once

export type Arena = {
	CenterX: number,
	CenterY: number,
	CenterZ: number,
	StartRadius: number,
	SemiX: number?,
	SemiZ: number?,
	EliminationDepth: number,
}

export type Place = {
	x: number,
	y: number,
	z: number,
	-- the light's axis, a unit vector: up, leaning in toward the arena
	upX: number,
	upY: number,
	upZ: number,
	-- the flat way out from the arena at that point, a unit (x, z)
	outX: number,
	outZ: number,
	side: boolean, -- out past the side rather than through the bottom
}

--- Which finisher to play for a pusher's class (nil: nobody credited).
function RingOutFinisher.look(class: any): string
	if type(class) == "string" and RingOutFinisher.BUILT[class] then
		return class
	end
	return "Plain"
end

--- Where the finisher for a crossing at (x, y, z) stands. nil for a position that isn't one.
function RingOutFinisher.place(arena: Arena, x: any, y: any, z: any): Place?
	if type(x) ~= "number" or type(y) ~= "number" or type(z) ~= "number" then
		return nil
	end
	if x ~= x or y ~= y or z ~= z then
		return nil
	end
	local ex, ez = RoundCinema.edgePoint(arena, x, z)
	local ox, oz = RoundCinema.outward(arena, ex, ez, nil, nil)
	local side = y >= arena.CenterY - arena.EliminationDepth
	local lean = math.rad(if side then RingOutFinisher.LEAN_SIDE else RingOutFinisher.LEAN_BOTTOM)
	local flat = math.sin(lean)
	return {
		x = ex + ox * RingOutFinisher.OUT_PAST,
		y = y,
		z = ez + oz * RingOutFinisher.OUT_PAST,
		upX = -ox * flat,
		upY = math.cos(lean),
		upZ = -oz * flat,
		outX = ox,
		outZ = oz,
		side = side,
	}
end

--- May another scene start while `playing` are running?
function RingOutFinisher.admit(playing: number): boolean
	return playing < RingOutFinisher.MAX_SCENES
end

return RingOutFinisher
