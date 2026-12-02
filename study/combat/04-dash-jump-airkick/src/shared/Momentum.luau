--!strict
-- Momentum - car-like running as plain maths, no Instances (Lune specs require it).
--
-- A runner has a SPEED and a HEADING and travels along its heading. The owner picked camera-relative keys
-- (2026-11-23): the input is a world direction on the ground (length 0 to 1), and the heading swings toward it
-- at a limited turn rate that falls as speed rises, so a fast turn becomes an arc.
--   * input roughly along the heading (within 90 deg): speed ramps up at Acceleration to MaxSpeed x input length
--   * input 90 to BrakeTurnAngle (135) deg off the travel: brake at BrakeDeceleration while the heading turns
--   * input further off than that (S while running forward): brake in a straight line, no turning. Near
--     standstill the heading snaps to the input, so braking becomes reversing
--   * no input: coast. Speed holds for CoastHoldSeconds, then falls to zero over CoastFallSeconds along
--     1 - (t / fall) ^ CoastFallCurve (the old game's coast)
--   * above the allowed speed (after recoil damping): ease down at OverSpeedDeceleration
-- On top of that sit two hit effects (piece 2):
--   * a PUSH: a flat velocity added on top of the run (the puncher's recoil), fading at PushDecay studs/s^2
--   * DAMPING: the allowed top speed drops by `amount` and recovers over RecoverSeconds along a curve
-- The driver (Drive.luau) turns `velocity` into physics: it never writes the root's CFrame or velocity.

local Momentum = {}

export type Settings = {
	Acceleration: number,
	MaxSpeed: number,
	TurnRateLowSpeed: number, -- deg/s at or below TurnBlendLowSpeed
	TurnRateHighSpeed: number, -- deg/s at MaxSpeed
	TurnBlendLowSpeed: number,
	CoastHoldSeconds: number,
	CoastFallSeconds: number,
	CoastFallCurve: number,
	BrakeDeceleration: number,
	BrakeTurnAngle: number, -- deg: input further than this off the travel brakes straight, without turning
	OverSpeedDeceleration: number,
	RestSnapSpeed: number,
	InputDeadzone: number,
	PushDecay: number,
	-- Piece 3: the held boost (Left Shift). While boosting the top speed is BoostSpeed, reached at
	-- BoostAcceleration, turning at most BoostTurnRate deg/s; with no key held it runs on along the heading.
	BoostSpeed: number?,
	BoostAcceleration: number?,
	BoostTurnRate: number?,
	-- Piece 3, second round: at a full-rate turn the holdable speed drops by this share (0 = no curve friction).
	TurnDrag: number?,
	TurnBlendHighSpeed: number?,
	[string]: any,
}

export type Curve = "easeOut" | "smooth" | "easeIn" | "linear"

export type State = {
	speed: number,
	hx: number,
	hz: number,
	coastElapsed: number,
	coastFrom: number,
	braking: boolean,
	-- the push on top (recoil)
	px: number,
	pz: number,
	-- top-speed damping
	dampAmount: number,
	dampElapsed: number,
	dampSeconds: number,
	dampCurve: Curve,
	boosting: boolean,
	-- presentation/measuring only
	turn: number,
}

function Momentum.new(hx: number?, hz: number?): State
	local x, z = hx or 0, hz or -1
	local len = math.sqrt(x * x + z * z)
	if len < 1e-6 then
		x, z, len = 0, -1, 1
	end
	return {
		speed = 0,
		hx = x / len,
		hz = z / len,
		coastElapsed = 0,
		coastFrom = 0,
		braking = false,
		px = 0,
		pz = 0,
		dampAmount = 0,
		dampElapsed = 0,
		dampSeconds = 1,
		dampCurve = "smooth",
		turn = 0,
		boosting = false,
	}
end

--- 0 -> 0, 1 -> 1. "easeOut" recovers fast then settles, "easeIn" stays damped then snaps back late.
function Momentum.curve(kind: Curve, t: number): number
	t = math.clamp(t, 0, 1)
	if kind == "easeOut" then
		return 1 - (1 - t) * (1 - t)
	elseif kind == "easeIn" then
		return t * t
	elseif kind == "linear" then
		return t
	end
	return t * t * (3 - 2 * t)
end

--- Largest turn rate (radians per second) at this speed.
function Momentum.turnRate(cfg: Settings, speed: number): number
	-- Piece 3, second round: the rate reaches TurnRateHighSpeed at TurnBlendHighSpeed (default: top speed), so a turn
	-- slowed by curve friction keeps its wide arc instead of tightening again (spec: 7.9 studs instead of ~14).
	local span = math.max((cfg.TurnBlendHighSpeed or cfg.MaxSpeed) - cfg.TurnBlendLowSpeed, 1e-3)
	local t = math.clamp((speed - cfg.TurnBlendLowSpeed) / span, 0, 1)
	return math.rad(cfg.TurnRateLowSpeed + (cfg.TurnRateHighSpeed - cfg.TurnRateLowSpeed) * t)
end

--- The share of MaxSpeed allowed right now (1 when not damped).
function Momentum.topShare(s: State): number
	if s.dampAmount <= 0 then
		return 1
	end
	local k = Momentum.curve(s.dampCurve, s.dampElapsed / math.max(s.dampSeconds, 1e-3))
	return 1 - s.dampAmount * (1 - k)
end

local function coastLeft(cfg: Settings, at: number): number
	local t = math.clamp((at - cfg.CoastHoldSeconds) / math.max(cfg.CoastFallSeconds, 1e-3), 0, 1)
	return 1 - t ^ cfg.CoastFallCurve
end

--- One step of `dt` seconds with world input (ix, iz), length 0 to 1. Mutates and returns the state.
function Momentum.step(
	cfg: Settings,
	s: State,
	ix: number,
	iz: number,
	dt: number,
	boosting: boolean?,
	turnScale: number? -- piece 4: the dash cuts the turn rate (Dash.turnScale); 1 when nil
): State
	if dt <= 0 then
		return s
	end
	local m = math.sqrt(ix * ix + iz * iz)
	if m > 1 then
		ix, iz, m = ix / m, iz / m, 1
	end
	local boost = boosting == true and (cfg.BoostSpeed or 0) > 0
	if boost and m <= cfg.InputDeadzone then
		-- Boost with no key: drive on along the heading.
		ix, iz, m = s.hx, s.hz, 1
	end
	local top = (if boost then cfg.BoostSpeed :: number else cfg.MaxSpeed) * Momentum.topShare(s)
	local accel = if boost then cfg.BoostAcceleration or cfg.Acceleration else cfg.Acceleration
	s.boosting = boost
	s.turn = 0

	if m <= cfg.InputDeadzone then
		-- Coast: speed is a fixed curve of time since release, so it's the same at any frame rate.
		if s.coastElapsed == 0 then
			s.coastFrom = s.speed
		end
		s.coastElapsed += dt
		s.speed = s.coastFrom * coastLeft(cfg, s.coastElapsed)
		s.braking = false
	else
		s.coastElapsed = 0
		local wx, wz = ix / m, iz / m
		-- (Not during a dash, piece 4: a key pressed in a dash from rest would snap the heading round at once.)
		if s.speed <= cfg.RestSnapSpeed and (turnScale or 1) >= 1 then
			-- Standing (or nearly): face the input at once and start from there.
			s.hx, s.hz = wx, wz
			s.braking = false
		else
			local remaining = math.atan2(s.hx * wz - s.hz * wx, s.hx * wx + s.hz * wz)
			local maxStep = (
				if boost
					then math.rad(cfg.BoostTurnRate or cfg.TurnRateHighSpeed)
					else Momentum.turnRate(cfg, s.speed)
			)
				* dt
				* (turnScale or 1)
			local hx0, hz0 = s.hx, s.hz
			local applied = math.clamp(remaining, -maxStep, maxStep)
			local c, sn
			-- A hair past 90 deg, so input held exactly square to the heading (a steady turn) never flickers into a
			-- brake on rounding (measured: the bot test lost 70-95% of its speed holding a 90 deg turn).
			s.braking = math.abs(remaining) > math.pi / 2 + 1e-3
			if math.abs(remaining) > math.rad(cfg.BrakeTurnAngle) then
				-- Nearly opposite (S while running): brake in a straight line, no swing round. The model
				-- carries all its speed through a turn, so turning here would be an instant U-turn at full speed
				-- (spec "brake time from top speed" caught it: 0.16 s instead of 0.83 s).
				applied = 0
			end
			c, sn = math.cos(applied), math.sin(applied)
			s.hx, s.hz = hx0 * c - hz0 * sn, hx0 * sn + hz0 * c
			s.turn = if maxStep > 0 then applied / maxStep else 0
		end
		if s.braking then
			s.speed = math.max(s.speed - cfg.BrakeDeceleration * dt, 0)
		else
			-- Curve friction (piece 3, the owner: "give more curve friction to the run"): turning hard lowers the speed
			-- you can hold, by TurnDrag at a full-rate turn, bled off at OverSpeedDeceleration.
			local want = top * m * (1 - (cfg.TurnDrag or 0) * math.abs(s.turn))
			if s.speed < want then
				s.speed = math.min(s.speed + accel * dt, want)
			elseif s.speed > want then
				s.speed = math.max(s.speed - cfg.OverSpeedDeceleration * dt, want)
			end
		end
	end
	-- Damped while coasting too: the coast never carries more than the allowed top speed.
	if s.speed > top then
		s.speed = math.max(s.speed - cfg.OverSpeedDeceleration * dt, top)
		if s.coastElapsed > 0 then
			-- Keep the coast curve going from the capped speed.
			s.coastFrom = s.speed / math.max(coastLeft(cfg, s.coastElapsed), 1e-3)
		end
	end

	-- The push fades on its own.
	local plen = math.sqrt(s.px * s.px + s.pz * s.pz)
	if plen > 0 then
		local left = math.max(plen - cfg.PushDecay * dt, 0)
		s.px, s.pz = s.px * left / plen, s.pz * left / plen
	end
	if s.dampAmount > 0 then
		s.dampElapsed += dt
		if s.dampElapsed >= s.dampSeconds then
			s.dampAmount = 0
		end
	end
	return s
end

--- The flat velocity to drive: the run along the heading plus the push.
function Momentum.velocity(s: State): (number, number)
	return s.hx * s.speed + s.px, s.hz * s.speed + s.pz
end

--- Hands a body something else was moving (a knockback slide) back to running, already travelling this way at
--- this speed. From here the normal rules apply; above top speed it eases down. Counts as coasting, so with no
--- key held it keeps sliding the coast's way instead of stopping dead.
function Momentum.moving(cfg: Settings, s: State, vx: number, vz: number)
	local speed = math.sqrt(vx * vx + vz * vz)
	if speed > 1e-3 then
		s.hx, s.hz = vx / speed, vz / speed
	end
	s.speed = speed
	-- Skip the hold: a handed-back slide is already losing speed.
	s.coastElapsed = if speed > 0 then cfg.CoastHoldSeconds + 1e-6 else 0
	s.coastFrom = speed / math.max(coastLeft(cfg, s.coastElapsed), 1e-3)
	s.px, s.pz = 0, 0
end

--- The puncher's recoil (piece 2): a push of `push` studs/s along (dx, dz) (unit, pointing away from the
--- target), the run speed cut by `amount` (0..1) at once, and the top speed held down by the same amount,
--- recovering over `seconds` along `curve`.
function Momentum.recoil(
	s: State,
	dx: number,
	dz: number,
	push: number,
	amount: number,
	seconds: number,
	curve: Curve
)
	s.px += dx * push
	s.pz += dz * push
	s.speed *= 1 - amount
	s.coastFrom *= 1 - amount
	s.dampAmount = amount
	s.dampElapsed = 0
	s.dampSeconds = seconds
	s.dampCurve = curve
end

return Momentum
