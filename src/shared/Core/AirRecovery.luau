--!strict
-- AirRecovery - how a body falls, and what a punch thrown in the air does for it, as plain maths with
-- no Roblox instances.
--
-- FALLING. Physics always applies full gravity. `fallVelocity` takes the vertical speed physics left
-- and adjusts it, which is the only gravity adjustment any ordinary airborne body gets, so nothing
-- stacks. Going up, a body keeps the gravity its launch was designed around, so launch heights don't
-- change. From the top of the arc it eases into the falling gravity, `FallGravityScale`, over
-- `FallEaseSpeed`: heavier than the rise, so a body hangs at the top for a readable moment and then
-- drops with weight, up to `MaxFallSpeed`. It never stops falling, and no vertical speed is ever set
-- to zero.
--
-- PUNCHING. Each accepted punch in the air gives one push, toward the movement keys, or where the body
-- faces with no keys. There's no count, meter or fade per punch: what limits it is the punch cadence, how
-- quickly a push fades, the speed cap and the fall. A push never replaces velocity. It's added on top,
-- so a launch still has to be countered, and it only adds up to the cap along its own direction, so
-- pushing against a huge launch always gets all of it while pushing with one gets nothing.

local AirRecovery = {}

export type Settings = {
	BoostSpeed: number,
	BoostFade: number,
	MaxSpeed: number,
	UpAssist: number,
	UpAssistCeiling: number,
	FallGravityScale: number,
	FallEaseSpeed: number,
	MaxFallSpeed: number,
	FallDrag: number,
	MinAirSeconds: number,
}

-- How finely `predictRise` and `timeToDrop` walk the fall. Coarse is fine: they plan a jump.
local PREDICT_STEP = 1 / 30
local PREDICT_LIMIT_SECONDS = 8

local function smooth(t: number): number
	return t * t * (3 - 2 * t)
end

--- The share of gravity a body feels at this vertical speed. `risingScale` is what its launch uses on
--- the way up: 1 normally, less for an uppercut.
function AirRecovery.gravityScale(cfg: Settings, risingScale: number, vy: number): number
	if vy >= 0 then
		return risingScale
	end
	local falling = cfg.FallGravityScale
	local eased = smooth(math.clamp(-vy / math.max(cfg.FallEaseSpeed, 0.001), 0, 1))
	return risingScale + (falling - risingScale) * eased
end

--- One step of the fall. `vy` is the vertical speed physics has just left, after a whole `dt` of full
--- `gravity`. Returns what it should be instead. Past the top speed it's drawn back gently, so the
--- speed of a launch downward doesn't vanish in a frame.
function AirRecovery.fallVelocity(
	cfg: Settings,
	gravity: number,
	risingScale: number,
	vy: number,
	dt: number
): number
	local scale = AirRecovery.gravityScale(cfg, risingScale, vy)
	local nextVy = vy + gravity * (1 - scale) * dt
	if nextVy < -cfg.MaxFallSpeed then
		local before = vy + gravity * dt
		if before < -cfg.MaxFallSpeed then
			-- Already past it before this step: all of this step's gravity goes, and the excess bleeds off.
			return math.min(before + cfg.FallDrag * dt, -cfg.MaxFallSpeed)
		end
		return -cfg.MaxFallSpeed
	end
	return nextVy
end

--- How much higher a body will be after `seconds`, starting at vertical speed `vy`. Negative is lower.
function AirRecovery.predictRise(
	cfg: Settings,
	gravity: number,
	risingScale: number,
	vy: number,
	seconds: number
): number
	local rise, t = 0, 0
	while t < seconds do
		local step = math.min(PREDICT_STEP, seconds - t)
		local before = vy
		vy = AirRecovery.fallVelocity(cfg, gravity, risingScale, vy - gravity * step, step)
		rise += (before + vy) / 2 * step
		t += step
	end
	return rise
end

--- How long until a body starting at vertical speed `vy` has dropped `height` below where it is.
function AirRecovery.timeToDrop(
	cfg: Settings,
	gravity: number,
	risingScale: number,
	vy: number,
	height: number
): number
	local rise, t = 0, 0
	while rise > -height and t < PREDICT_LIMIT_SECONDS do
		local before = vy
		vy = AirRecovery.fallVelocity(
			cfg,
			gravity,
			risingScale,
			vy - gravity * PREDICT_STEP,
			PREDICT_STEP
		)
		rise += (before + vy) / 2 * PREDICT_STEP
		t += PREDICT_STEP
	end
	return t
end

--- Which way a punch's push goes: the keys, or where the body faces with none. Both are already flat,
--- so the camera's pitch can't enter into it. Returns a unit direction.
function AirRecovery.direction(
	inputX: number,
	inputZ: number,
	faceX: number,
	faceZ: number,
	deadzone: number
): (number, number)
	local size = math.sqrt(inputX * inputX + inputZ * inputZ)
	if size >= deadzone and size > 0.0001 then
		return inputX / size, inputZ / size
	end
	local faceSize = math.sqrt(faceX * faceX + faceZ * faceZ)
	if faceSize > 0.0001 then
		return faceX / faceSize, faceZ / faceSize
	end
	return 0, 0
end

--- The flat push one punch gives, given how fast the body is already going. It adds up to the cap along
--- its own direction and no further. Speed the other way doesn't count against it.
function AirRecovery.push(
	cfg: Settings,
	vx: number,
	vz: number,
	dirX: number,
	dirZ: number,
	boost: number?
): (number, number)
	local along = vx * dirX + vz * dirZ
	local add = math.clamp(cfg.MaxSpeed - along, 0, boost or cfg.BoostSpeed)
	return dirX * add, dirZ * add
end

--- The lift one punch gives. It only tops up to a low ceiling, so it does nothing to a body already
--- rising, and repeated punches can't add up to a climb.
function AirRecovery.lift(cfg: Settings, vy: number): number
	return math.clamp(cfg.UpAssistCeiling - vy, 0, cfg.UpAssist)
end

-- THE FALLING LIFT. A punch thrown while falling with no floor close below sets the vertical speed to
-- `LiftSpeed` once, and gravity is lighter for `LiftSeconds`, for a small hop (about 3 studs). It takes
-- the place of `lift` for that punch, so the two never stack. A fall allows `LiftsPerFall` of them,
-- `LiftCooldown` apart, and landing resets the count. Rising, slammed or near the floor: no lift.

export type LiftSettings = {
	LiftEnabled: boolean,
	LiftSpeed: number,
	LiftSeconds: number,
	LiftGravityScale: number,
	LiftCooldown: number,
	LiftsPerFall: number,
	LiftFallingSpeed: number,
	LiftFloorCheck: number,
}

export type Lifts = { count: number, lastAt: number }

function AirRecovery.newLifts(): Lifts
	return { count = 0, lastAt = -math.huge }
end

--- Whether a punch thrown now gets the falling lift. `floorBelow` is the distance down to the nearest
--- floor from the feet, or nil when there's none within the check.
function AirRecovery.canLift(
	cfg: LiftSettings,
	lifts: Lifts,
	vy: number,
	floorBelow: number?,
	slammed: boolean,
	now: number
): boolean
	if not cfg.LiftEnabled or slammed then
		return false
	end
	if vy > -cfg.LiftFallingSpeed then
		return false
	end
	if floorBelow ~= nil and floorBelow <= cfg.LiftFloorCheck then
		return false
	end
	if lifts.count >= cfg.LiftsPerFall then
		return false
	end
	return now - lifts.lastAt >= cfg.LiftCooldown
end

--- The count after a lift is used.
function AirRecovery.usedLift(lifts: Lifts, now: number): Lifts
	return { count = lifts.count + 1, lastAt = now }
end

--- One step during the lift's lighter gravity. `vy` is what physics left after a whole `dt` of full
--- `gravity`; this hands back the share the lift takes away.
function AirRecovery.liftVelocity(
	cfg: LiftSettings,
	gravity: number,
	vy: number,
	dt: number
): number
	return vy + gravity * (1 - cfg.LiftGravityScale) * dt
end

--- AN AIR PUNCH IN A LAUNCH (the owner, 2026-12-03): it softens the launch, it doesn't end it. Is this body being
--- launched, going by its knockback? Its first air punch glides at the aim and takes off what `LaunchKeep` leaves;
--- any later one of the same launch strikes where the body is, and the launch carries on untouched.
function AirRecovery.isLaunched(cfg: any, knockX: number?, knockZ: number?): boolean
	local x, z = knockX or 0, knockZ or 0
	return x * x + z * z >= cfg.LaunchMinSpeed * cfg.LaunchMinSpeed
end

--- The vertical speed a launch carries on with after that glide: what it had, as if the glide's `seconds` had been
--- flown, and no more than its kept share of a rise.
function AirRecovery.afterGlide(cfg: any, vy: number, gravity: number, seconds: number): number
	local later = vy - gravity * seconds
	return if later > 0 then later * cfg.LaunchKeep else later
end

--- Air steering never makes a body that simply left the floor faster than it left it at (walking off a ledge used to
--- add up to 26 studs/s). `baseX`, `baseZ` is its travel without the steering; returns the steering it may have.
function AirRecovery.capSteer(
	baseX: number,
	baseZ: number,
	steerX: number,
	steerZ: number,
	most: number
): (number, number)
	local x, z = baseX + steerX, baseZ + steerZ
	local size = math.sqrt(x * x + z * z)
	if size <= most or size <= 0 then
		return steerX, steerZ
	end
	return x / size * most - baseX, z / size * most - baseZ
end

--- A push fades on its own in the air, at a steady rate.
function AirRecovery.fade(cfg: Settings, x: number, z: number, dt: number): (number, number)
	local size = math.sqrt(x * x + z * z)
	if size <= 0 then
		return 0, 0
	end
	local left = size - cfg.BoostFade * dt
	if left <= 0 then
		return 0, 0
	end
	return x / size * left, z / size * left
end

--- Stops pushes from carrying a body past the cap once whatever they were fighting has faded. A push is
--- trimmed only when it's what puts the body over: a launch can still be faster than the cap, and a push
--- against that launch stays whole. `baseX`, `baseZ` is the velocity without the push.
function AirRecovery.limit(
	cfg: Settings,
	x: number,
	z: number,
	baseX: number,
	baseZ: number
): (number, number)
	local base = math.sqrt(baseX * baseX + baseZ * baseZ)
	local most = math.max(cfg.MaxSpeed, base)
	local totalX, totalZ = baseX + x, baseZ + z
	if totalX * totalX + totalZ * totalZ <= most * most then
		return x, z
	end
	-- The share of the push that lands exactly on the limit: |base + share * push| = most.
	local a = x * x + z * z
	local b = 2 * (baseX * x + baseZ * z)
	local c = baseX * baseX + baseZ * baseZ - most * most
	local root = b * b - 4 * a * c
	if a <= 0 or root < 0 then
		return 0, 0
	end
	local share = math.clamp((-b + math.sqrt(root)) / (2 * a), 0, 1)
	return x * share, z * share
end

return AirRecovery
