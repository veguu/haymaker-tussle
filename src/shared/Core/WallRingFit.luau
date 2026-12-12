--!strict
-- WallRingFit - where a flat ring lying on a wall may sit so that nothing cuts it: the floor under it, a side wall
-- or a ceiling. A ring crossing a surface shows a hard straight seam, the fault the floor rule names. So the ring is
-- lifted off a near floor, pushed away from a near side wall, and only shrunk if it is still cut, never below a
-- least share. Used by the wall push-off (Fx/WallPushFx; design/push-dash-restart/wall-push-off-plan-draft.md).
-- Pure numbers: the effect does the ray casts and passes in how much room there is.

local WallRingFit = {}

export type Config = {
	Clear: number, -- studs kept free between the ring's edge and a surface
	MaxLift: number, -- the most the centre is lifted up the wall
	MaxShift: number, -- the most it is moved sideways along the wall
	Least: number, -- the smallest share of its size it may be shrunk to
}

local function bad(value: number): boolean
	return value ~= value or value < 0
end

--- `radius` is the ring's outer radius. `down`, `up`, `left` and `right` are the free distances along the wall from
--- its centre (as far as the caller looked: open space may be given as any distance past the ring's reach).
--- Returns how far to lift the centre up the wall, how far to move it toward `right` (minus: toward `left`), and
--- the share of its size to draw it at. Anything not a number, or below zero, leaves it as it is.
function WallRingFit.fit(
	radius: number,
	down: number,
	up: number,
	left: number,
	right: number,
	cfg: Config
): (number, number, number)
	if bad(radius) or bad(down) or bad(up) or bad(left) or bad(right) or radius <= 0 then
		return 0, 0, 1
	end
	local need = radius + cfg.Clear

	-- up off the floor, by the shortfall, as far as the room above allows
	local lift = 0
	if down < need then
		lift = math.max(math.min(need - down, cfg.MaxLift, up - need), 0)
	end

	-- away from a near side wall, as far as the far side allows; between two near ones, to the middle
	local shift = 0
	if left < need and right >= need then
		shift = math.max(math.min(need - left, cfg.MaxShift, right - need), 0)
	elseif right < need and left >= need then
		shift = -math.max(math.min(need - right, cfg.MaxShift, left - need), 0)
	elseif left < need and right < need then
		shift = math.clamp((right - left) / 2, -cfg.MaxShift, cfg.MaxShift)
	end

	-- still cut: shrink to the room left
	local room = math.min(down + lift, up - lift, left + shift, right - shift)
	local scale = 1
	if room < need then
		scale = math.clamp((room - cfg.Clear) / radius, cfg.Least, 1)
	end
	return lift, shift, scale
end

return WallRingFit
