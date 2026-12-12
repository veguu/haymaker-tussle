--!strict
-- WallStickLook - the rules of the wall stick's look (Fx/WallStickFx; design/push-dash-restart/wall-stick-plan-draft.md,
-- from ox-UqSuAV4w 3:50.867-3:55.833): how big the crater may be with a floor under it, where on its rim the wall's
-- flakes leave and which way, which flights pass too close to a camera, what colours a wall's broken pieces take, how
-- the flakes are dealt to the rim, and how the body clip is stretched to the game's hold. Pure numbers: the effect does
-- the ray casts and the drawing, and passes in what it found.

local WallStickLook = {}

export type Band = {
	SlowSpeed: number,
	FastSpeed: number,
	SmallSize: number,
	BigSize: number,
	FaintShow: number,
	FullShow: number,
}

export type Rim = {
	angle: number, -- radians from the wall's up, turning toward its right
	throws: boolean, -- one of the upper five, which throw flakes
}

export type ColourRule = {
	DarkWall: number,
	LipDark: number,
	FlakeDark: number,
	LightStoneRGB: { number },
	LightFlakeRGB: { number },
	RockRGB: { number },
}

-- How white a textured wall's own colour must be to say nothing (the texture carries its colour).
local NEAR_WHITE = 0.92

local function bad(value: number): boolean
	return value ~= value or value == math.huge or value == -math.huge
end

--- The speed band for MoveFxScale.ofSpeed: smallest at the slowest knock that sticks (`knock.WallStickSpeed`), biggest
--- at the strongest launch (`punch.LaunchCeiling`), with the look's own sizes and visibilities.
function WallStickLook.band(knock: any, punch: any, look: any): Band
	return {
		SlowSpeed = knock.WallStickSpeed,
		FastSpeed = math.max(punch.LaunchCeiling, knock.WallStickSpeed),
		SmallSize = look.SmallSize,
		BigSize = look.BigSize,
		FaintShow = look.FaintShow,
		FullShow = look.FullShow,
	}
end

--- The crater's visible diameter: `wanted`, made smaller so its lowest point stays `clear` above a floor
--- `centreY - floorY` below its middle. Nil when even `least` would be cut (skip the crater). No floor: `wanted`.
function WallStickLook.fit(
	centreY: number,
	floorY: number?,
	wanted: number,
	clear: number,
	least: number
): number?
	if bad(wanted) or wanted <= 0 then
		return nil
	end
	if floorY == nil or bad(floorY) then
		return wanted
	end
	local room = 2 * (centreY - floorY - clear)
	local size = math.min(wanted, room)
	if size < least then
		return nil
	end
	return size
end

--- The rim's points, `count` of them evenly round from the top (the wall's up). The upper five of eight (the top, the
--- two upper diagonals and the two sides) throw flakes: everything thrown from them goes up and stays in the air.
function WallStickLook.rimPoints(count: number?): { Rim }
	local n = math.max(1, math.floor(count or 8))
	local points: { Rim } = {}
	for i = 0, n - 1 do
		local angle = i * 2 * math.pi / n
		-- at or above the sides: cos(angle) >= 0 (a small margin for the sides themselves)
		table.insert(points, { angle = angle, throws = math.cos(angle) > -1e-6 })
	end
	return points
end

--- The way a rim point at `angle` throws: the wall's normal (nx, ny, nz), tipped `upTilt` toward the wall's up
--- (ux, uy, uz) and `outTilt` away from the crater's middle. Unit length. The wall's right is up x normal.
function WallStickLook.throwWay(
	nx: number,
	ny: number,
	nz: number,
	ux: number,
	uy: number,
	uz: number,
	angle: number,
	upTilt: number,
	outTilt: number
): (number, number, number)
	-- right = up x normal
	local rx, ry, rz = uy * nz - uz * ny, uz * nx - ux * nz, ux * ny - uy * nx
	local c, s = math.cos(angle), math.sin(angle)
	local ox, oy, oz = ux * c + rx * s, uy * c + ry * s, uz * c + rz * s
	local x = nx + ux * upTilt + ox * outTilt
	local y = ny + uy * upTilt + oy * outTilt
	local z = nz + uz * upTilt + oz * outTilt
	local length = math.sqrt(x * x + y * y + z * z)
	if length < 1e-9 then
		return nx, ny, nz
	end
	return x / length, y / length, z / length
end

--- Whether a flight from (px, py, pz) along the unit way (dx, dy, dz) for `travel` studs comes within `clear` studs of
--- a camera at (cx, cy, cz): such a near-black flake would fill the stuck player's screen.
function WallStickLook.passesNear(
	px: number,
	py: number,
	pz: number,
	dx: number,
	dy: number,
	dz: number,
	travel: number,
	cx: number,
	cy: number,
	cz: number,
	clear: number
): boolean
	local vx, vy, vz = cx - px, cy - py, cz - pz
	local along = math.clamp(vx * dx + vy * dy + vz * dz, 0, math.max(travel, 0))
	local qx, qy, qz = px + dx * along - cx, py + dy * along - cy, pz + dz * along - cz
	return qx * qx + qy * qy + qz * qz < clear * clear
end

local function brightness(r: number, g: number, b: number): number
	return 0.299 * r + 0.587 * g + 0.114 * b
end

local function rgb(list: { number }): { number }
	return { list[1] / 255, list[2] / 255, list[3] / 255 }
end

--- The colours of the broken wall's lip and flakes, each { r, g, b } from 0 to 1, from the wall's colour (r, g, b,
--- 0 to 1). A textured wall whose own colour is near white and has no painted colour says nothing: it counts as rock.
--- A wall at or above `rule.DarkWall` brightness: its own colour darkened. A darker one: lighter broken stone, or the
--- dark pieces would vanish. The colour the wall counts as is returned third.
function WallStickLook.colours(
	r: number,
	g: number,
	b: number,
	textured: boolean,
	painted: boolean,
	rule: ColourRule
): ({ number }, { number }, { number })
	local wall = { r, g, b }
	if textured and not painted and math.min(r, g, b) >= NEAR_WHITE then
		wall = rgb(rule.RockRGB)
	end
	if brightness(wall[1], wall[2], wall[3]) < rule.DarkWall then
		return rgb(rule.LightStoneRGB), rgb(rule.LightFlakeRGB), wall
	end
	local function darker(share: number): { number }
		return { wall[1] * share, wall[2] * share, wall[3] * share }
	end
	return darker(rule.LipDark), darker(rule.FlakeDark), wall
end

--- How many flakes in all: `base` at size 1 and full quality, scaled and rounded (each point throws only 1 or 2, and a
--- caller's own quality scaling would leave amounts that small untouched).
function WallStickLook.total(base: number, size: number, quality: number): number
	if bad(base) or bad(size) or bad(quality) then
		return 0
	end
	return math.max(0, math.floor(base * size * quality + 0.5))
end

--- `total` flakes dealt round `order` (indices into the rim's throwing points), one each in turn: how many each gets.
function WallStickLook.deal(total: number, order: { number }): { [number]: number }
	local dealt: { [number]: number } = {}
	if #order == 0 then
		return dealt
	end
	for i = 1, math.max(0, math.floor(total)) do
		local point = order[(i - 1) % #order + 1]
		dealt[point] = (dealt[point] or 0) + 1
	end
	return dealt
end

--- A transparency `value` shown `shown` as much (FxKit's rule): 1 - (1 - value) x shown.
function WallStickLook.show(value: number, shown: number): number
	return 1 - (1 - value) * math.clamp(shown, 0, 1)
end

--- The body clip's speed for its middle part, from `snap` s into the clip to `holdEnd` s, so that part fills the game's
--- hold of `seconds`: it plays at 1 up to `snap`, at this speed to `holdEnd`, and at 1 again for the peel. A hold no
--- longer than the snap gives 1.
function WallStickLook.holdSpeed(seconds: number, snap: number, holdEnd: number): number
	local left = seconds - snap
	if bad(left) or left <= 0.01 or holdEnd <= snap then
		return 1
	end
	return math.clamp((holdEnd - snap) / left, 0.05, 4)
end

return WallStickLook
