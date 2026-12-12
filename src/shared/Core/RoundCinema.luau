--!strict
-- RoundCinema - plain rules for the round's camera moments (design/combat-cinematics-plan.md M2, M3): where a keyed
-- track is anchored. Pure Luau, no instances; CinematicController turns the answers into CFrames.

local RoundCinema = {}

type Arena = {
	CenterX: number,
	CenterZ: number,
	StartRadius: number,
	SemiX: number?,
	SemiZ: number?,
}

--- The point on the arena's edge (its walkable oval) on the line from the centre through (x, z): where someone who
--- went out there left the ring. A point at the centre itself gives the edge along +X.
function RoundCinema.edgePoint(arena: Arena, x: number, z: number): (number, number)
	local a = arena.SemiX or arena.StartRadius
	local b = arena.SemiZ or arena.StartRadius
	local dx, dz = x - arena.CenterX, z - arena.CenterZ
	if math.abs(dx) < 1e-6 and math.abs(dz) < 1e-6 then
		return arena.CenterX + a, arena.CenterZ
	end
	local scale = 1 / math.sqrt((dx / a) ^ 2 + (dz / b) ^ 2)
	return arena.CenterX + dx * scale, arena.CenterZ + dz * scale
end

--- The flat outward direction for an anchor at the edge point (ex, ez): away from whoever knocked you when they stood
--- clear of it, otherwise away from the arena's centre. Returns a unit (x, z).
function RoundCinema.outward(
	arena: Arena,
	ex: number,
	ez: number,
	fromX: number?,
	fromZ: number?
): (number, number)
	local ox, oz = ex - arena.CenterX, ez - arena.CenterZ
	if fromX and fromZ then
		local fx, fz = ex - fromX, ez - fromZ
		if fx * fx + fz * fz > 4 and fx * ox + fz * oz > 0 then -- clear of the edge, and on the ring's side of it
			ox, oz = fx, fz
		end
	end
	local length = math.sqrt(ox * ox + oz * oz)
	if length < 1e-6 then
		return 1, 0
	end
	return ox / length, oz / length
end

return RoundCinema
