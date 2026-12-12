--!strict
-- AirPunch - how a body travels during an air punch, as plain maths with no Roblox instances.
--
-- THE AIR PUNCH (design/air-punch-plan.md, agreed 2026-12-06). It used to be a glide: for 0.18 s the body's whole
-- velocity was written each frame as "straight at the aim, at one speed", with gravity off. Measured with the feel
-- recorder that was 19 studs a second to 82 in one step, a dead straight line, then 76 to 12 in one step, with
-- nothing hit at either jump.
--
-- Now it is ONE PUSH, worked out the way you would throw a ball: added to whatever the body is already doing, and
-- sized so that the arc it starts, with gravity pulling the whole way, puts the body at the aim at the moment the
-- punch strikes. The push comes in over a short build (the body's effort) and is then left alone; after the strike
-- it fades. Nothing here writes a position, and nothing switches gravity off.
--
-- A body thrown by a launch gives up a share of that launch as it punches (the owner's decision of 2026-12-03: an
-- air punch softens a launch, it does not cancel it). That share is `shed`: it leaves over the same build the push
-- arrives over, so the two cross-fade and no step sees a jump.

local AirPunch = {}

export type Settings = {
	Arc: number, -- 1: the arc. 0: the old straight glide (kept to compare in play)
	MaxPush: number, -- the most the push may change the body's velocity by, studs/s
	BuildSeconds: number, -- the push comes in over this long
	HitKeep: number, -- share of the forward speed left when the punch connects
	FadeRate: number, -- after the strike the push loses this share of what is left every second
	FadeFloor: number, -- and this many studs/s every second on top, so it comes to an end
	StopShort: number, -- the body stops this far short of the aim, so the fist meets it
	LateShare: number, -- a throw that starts late may push this many times MaxPush to arrive on time
}

local FLOOR_SLACK = 1 -- an aim within this many studs above where the body would stand counts as on the floor

local function finite(value: number): boolean
	return value == value and math.abs(value) ~= math.huge
end

--- Is the arc switched on?
function AirPunch.on(cfg: Settings): boolean
	return cfg.Arc >= 0.5
end

--- How far the body should travel toward an aim `distance` away: short of it by StopShort, and never further
--- than `reach`.
function AirPunch.travel(cfg: Settings, distance: number, reach: number): number
	if not finite(distance) then
		return 0
	end
	return math.clamp(distance - cfg.StopShort, 0, math.max(reach, 0))
end

--- The push builds in a straight ramp from nothing to all of it over `build` seconds. This is how many seconds'
--- worth of the FULL push have been delivered `t` seconds in: t squared over twice the build while it builds, and
--- half a build behind the clock from then on.
function AirPunch.reach(build: number, t: number): number
	if not finite(t) or t <= 0 then
		return 0
	end
	if build <= 0 then
		return t
	end
	if t < build then
		return t * t / (2 * build)
	end
	return t - build / 2
end

--- The push for an air punch: the change in velocity that lands the body `(dx, dy, dz)` from where it is now,
--- `seconds` from now. `own` is the velocity it keeps of its own, `shed` the velocity it is giving up over the
--- build (zero outside a launch), and `gravity` what pulls it down, in studs/s every second.
---
--- Never more than MaxPush for a throw with its whole windup: one that would need more gets all of MaxPush along
--- the same line and falls short (`short` is then true). So a target above costs more of the push than one on the
--- level, one too far above is not reached, and a body already falling fast reaches less far on the level.
---
--- `whole` is the punch's whole windup, when the throw is starting late (a slow screen works the push out a frame
--- after the click, with less time left). How far it reaches is decided as if it had the whole windup, and the push
--- is then sized to get there in the time that is left, up to LateShare times MaxPush: a slow screen pushes
--- harder, it does not reach less far. Left out, `seconds` is the whole windup.
---
--- `floorDrop` is how far the body can fall before a floor stops it, when there is one near. An aim at or below
--- where it would stand needs no lift: the floor will hold it up, so the push is not spent fighting the fall.
---
--- `keepRise` is for a body a launch is still carrying UP: the push may bend its path sideways but never pushes
--- it down, so the launch's rise carries on (the owner, 2026-12-03: an air punch softens a launch, it does not
--- cancel it). Measured without this, 2026-12-06: a level aim took a body rising at 113 to falling at 29.
function AirPunch.push(
	cfg: Settings,
	dx: number,
	dy: number,
	dz: number,
	ownX: number,
	ownY: number,
	ownZ: number,
	shedX: number,
	shedY: number,
	shedZ: number,
	gravity: number,
	seconds: number,
	whole: number?,
	floorDrop: number?,
	keepRise: boolean?
): (number, number, number, boolean)
	for _, value in { dx, dy, dz, ownX, ownY, ownZ, shedX, shedY, shedZ, gravity, seconds } do
		if not finite(value) then
			return 0, 0, 0, true
		end
	end
	local left = math.max(seconds, 0)
	if AirPunch.reach(cfg.BuildSeconds, left) <= 0.01 then
		-- No time to throw anything: a push this late could only be a jolt.
		return 0, 0, 0, true
	end
	local onFloor = floorDrop ~= nil and finite(floorDrop) and dy <= -floorDrop + FLOOR_SLACK
	-- The push that covers (tx, ty, tz) in `time`. Left alone the body covers own * time, plus what it is still
	-- shedding, less what gravity takes.
	local function throw(tx: number, ty: number, tz: number, time: number): (number, number, number)
		local full = AirPunch.reach(cfg.BuildSeconds, time)
		local fading = time - full
		local y = (ty - ownY * time - shedY * fading + 0.5 * gravity * time * time) / full
		if (onFloor and y > 0) or (keepRise and y < 0) then
			y = 0
		end
		return (tx - ownX * time - shedX * fading) / full,
			y,
			(tz - ownZ * time - shedZ * fading) / full
	end
	local most = math.max(cfg.MaxPush, 0)
	local nominal = if whole and finite(whole) then math.max(whole, left) else left
	local x, y, z = throw(dx, dy, dz, nominal)
	local size = math.sqrt(x * x + y * y + z * z)
	local short = size > most
	if short then
		local share = if size > 0 then most / size else 0
		x, y, z = x * share, y * share, z * share
	end
	if nominal - left < 1e-4 then
		return x, y, z, short
	end
	-- Starting late. Where the whole-windup throw would have put the body, reached in the time that is left.
	local full = AirPunch.reach(cfg.BuildSeconds, nominal)
	local fading = nominal - full
	local lx, ly, lz = throw(
		ownX * nominal + shedX * fading + x * full,
		ownY * nominal + shedY * fading + y * full - 0.5 * gravity * nominal * nominal,
		ownZ * nominal + shedZ * fading + z * full,
		left
	)
	if y == 0 then
		ly = 0 -- the on-time throw left the fall or the rise alone, so the late one does too
	end
	local lateSize = math.sqrt(lx * lx + ly * ly + lz * lz)
	local lateMost = most * math.max(cfg.LateShare, 1)
	if lateSize > lateMost then
		local share = if lateSize > 0 then lateMost / lateSize else 0
		return lx * share, ly * share, lz * share, true
	end
	return lx, ly, lz, short
end

--- The share of the push (0 to 1) to hold for the coming `step` seconds, `t` seconds after the throw, when
--- `given` seconds' worth of the full push have really been delivered so far. It follows the clock, not the frame:
--- a step that came late is made up for in the next one, so the body is where the arc says at any frame rate.
function AirPunch.share(cfg: Settings, t: number, step: number, given: number): number
	if not (finite(t) and finite(step) and finite(given)) or step <= 0 then
		return if finite(t) and t >= cfg.BuildSeconds then 1 else 0
	end
	local due = AirPunch.reach(cfg.BuildSeconds, math.max(t, 0) + step)
	return math.clamp((due - given) / step, 0, 1)
end

--- What the body is carrying from the throw at this share of the build: the push so far, plus what is left of
--- the velocity it is shedding. One axis at a time.
function AirPunch.carried(push: number, shed: number, share: number): number
	return push * share + shed * (1 - share)
end

--- After the strike the flat push fades the way drag takes speed: fast while it is fast, gently at the end,
--- and it never turns round. Worked out exactly for the step, so a slow screen fades it the same. (A steady
--- 120 studs/s every second was tried first: at full push a miss then carried 37 studs, where the plan meant
--- 8 to 20. This way a miss carries about 7 studs at a gentle push and 17 at the ceiling.)
function AirPunch.fade(cfg: Settings, x: number, z: number, dt: number): (number, number)
	if not (finite(x) and finite(z) and finite(dt)) then
		return 0, 0
	end
	local size = math.sqrt(x * x + z * z)
	local rate, floor, step = math.max(cfg.FadeRate, 0), math.max(cfg.FadeFloor, 0), math.max(dt, 0)
	local left
	if rate > 0 then
		local rest = floor / rate
		left = (size + rest) * math.exp(-rate * step) - rest
	else
		left = size - floor * step
	end
	if size <= 0 or left <= 0 then
		return 0, 0
	end
	return x / size * left, z / size * left
end

return AirPunch
