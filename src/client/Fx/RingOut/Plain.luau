--!strict
-- RingOut/Plain - the plain ring-out finisher (design/ringout_vfx_plan.md, "The plain finisher"): for a fall nobody is
-- credited with, a class whose scene isn't built yet, or a fifth ring-out while four scenes play. The light alone:
-- the flash at the crossing, the column, the sparkles, gone in about a second. No copy of the body.

local Common = require(script.Parent.Common)

local Plain = {}

--- Plays the plain light for a place (from Core/RingOutFinisher.place) on an arena whose floor is at `floorY`.
function Plain.play(place: any, floorY: number)
	local at, up, height = Common.lightFor(place, floorY)
	Common.light(at, up, height, Common.PLAIN)
end

return Plain
