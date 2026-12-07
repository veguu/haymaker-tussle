--!strict
-- QShape - how each kit's Q move travels over time, pure Luau (design/kits/ringout_q_feel_plan_v1.md, agreed by the
-- owner 2026-12-07: "Yes, build them").
--
-- The owner: "all the Q mobility movves just feel the exact same as the shift dash". Measured, each was a shorter,
-- slower Shift dash: one ramp, one straight even speed, a stop. So each Q now has its own speed over time, a rhythm
-- the Shift dash cannot make:
-- * "build"  (the Jet Dash): starts slower than Shift and keeps accelerating while it burns;
-- * "surges" (the Claw Drag): Count pushes, one per claw bite, each easing off before the next, then a skid;
-- * "glide"  (the Wingbeat): one beat forward and up, then a glide under a share of gravity, its speed fading;
-- * "dive"   (the Roll): front-loaded and short, ending nearly stopped, ready to act.
-- The flight (MovementController) asks `pace` every step; the server times its own window with `seconds`.

local QShape = {}

export type Shape = {
	Shape: string,
	-- build: From to To studs/s over Seconds
	-- surges: Count surges Every seconds apart, each from Peak easing to Low, then a skid from Low to nothing over
	--   SkidSeconds
	-- glide: From easing to To over Seconds; Rise studs up at the top of its arc under GravityShare of gravity
	-- dive: From falling to To over Seconds
	From: number?,
	To: number?,
	Seconds: number?,
	Count: number?,
	Every: number?,
	Peak: number?,
	Low: number?,
	SkidSeconds: number?,
	Rise: number?,
	GravityShare: number?,
}

local function num(value: number?, fallback: number): number
	return if value ~= nil then value else fallback
end

--- How long the whole shape lasts, seconds.
function QShape.seconds(cfg: Shape): number
	if cfg.Shape == "surges" then
		return num(cfg.Count, 3) * num(cfg.Every, 0.13) + num(cfg.SkidSeconds, 0)
	end
	return num(cfg.Seconds, 0.3)
end

--- Forward speed at `t` seconds into the shape, studs/s. Never negative; past the end it is the last speed.
function QShape.pace(cfg: Shape, t: number): number
	local length = QShape.seconds(cfg)
	local at = math.clamp(t, 0, length)
	local kind = cfg.Shape
	if kind == "build" then
		local share = at / math.max(length, 1e-4)
		return num(cfg.From, 0) + (num(cfg.To, 0) - num(cfg.From, 0)) * share
	elseif kind == "surges" then
		local every = math.max(num(cfg.Every, 0.13), 1e-4)
		local count = num(cfg.Count, 3)
		local low = num(cfg.Low, 0)
		local surging = count * every
		if at < surging then
			local into = (at % every) / every
			-- hard on the bite, easing off before the next
			return low + (num(cfg.Peak, low) - low) * (1 - into) * (1 - into)
		end
		local skid = num(cfg.SkidSeconds, 0)
		if skid <= 0 then
			return low
		end
		return math.max(low * (1 - (at - surging) / skid), 0)
	elseif kind == "glide" then
		local left = 1 - at / math.max(length, 1e-4)
		return num(cfg.To, 0) + (num(cfg.From, 0) - num(cfg.To, 0)) * left * left
	else -- "dive"
		local share = at / math.max(length, 1e-4)
		return math.max(num(cfg.From, 0) + (num(cfg.To, 0) - num(cfg.From, 0)) * share, 0)
	end
end

--- How far the whole shape carries the body along the ground, studs (summed in small steps).
function QShape.distance(cfg: Shape): number
	local length = QShape.seconds(cfg)
	local steps = 600
	local dt = length / steps
	local total = 0
	for index = 0, steps - 1 do
		total += QShape.pace(cfg, (index + 0.5) * dt) * dt
	end
	return total
end

--- A glide's upward speed at `t` (studs/s, negative is falling), under `gravity`: it rises Rise studs to the top of
--- its arc and comes back down to where it started at the shape's end, or later. Nil for a shape that stays flat.
function QShape.rise(cfg: Shape, t: number, gravity: number): number?
	if cfg.Shape ~= "glide" or num(cfg.Rise, 0) <= 0 then
		return nil
	end
	local pull = gravity * num(cfg.GravityShare, 1)
	return math.sqrt(2 * pull * num(cfg.Rise, 0)) - pull * t
end

--- Turns the flat way (`dirX`, `dirZ`) toward the way the keys point (`wantX`, `wantZ`) by at most `most` radians.
--- No keys: unchanged. Always a unit vector.
function QShape.steer(
	dirX: number,
	dirZ: number,
	wantX: number,
	wantZ: number,
	most: number
): (number, number)
	local size = math.sqrt(dirX * dirX + dirZ * dirZ)
	if size < 1e-4 then
		return 0, -1
	end
	dirX, dirZ = dirX / size, dirZ / size
	local want = math.sqrt(wantX * wantX + wantZ * wantZ)
	if want < 1e-4 or most <= 0 then
		return dirX, dirZ
	end
	wantX, wantZ = wantX / want, wantZ / want
	local from = math.atan2(dirZ, dirX)
	local to = math.atan2(wantZ, wantX)
	local turn = (to - from + math.pi) % (2 * math.pi) - math.pi
	local angle = from + math.clamp(turn, -most, most)
	return math.cos(angle), math.sin(angle)
end

--- The Jet Dash's shove for a body passing at `speed`: `base` at `ref` studs/s, more when faster, never below `least`
--- or above `most` times `base`.
function QShape.shove(base: number, speed: number, ref: number, least: number, most: number): number
	return base * math.clamp(speed / math.max(ref, 1e-4), least, most)
end

--- Is the Roll's dodge on, `since` seconds after the cast? It opens `from` seconds in and lasts `seconds`.
function QShape.dodging(since: number, from: number, seconds: number): boolean
	return since >= from and since < from + seconds
end

return QShape
