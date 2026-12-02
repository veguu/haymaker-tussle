--!strict
-- BoostMeter - the held boost's meter as plain maths (piece 3). The SERVER owns one per fighter: a client only says
-- "boost on" / "boost off", and the server decides from this meter whether it is boosting. No Instances.
--
--   * start: refused when the meter is below MinStart (so tapping Shift on an empty meter does nothing)
--   * while boosting the meter drains DrainPerSecond; at 0 the boost stops by itself
--   * not boosting: after RefillDelay seconds it refills RefillPerSecond, up to Max
-- Time is passed in (the server clock), so the same calls give the same meter at any frame rate.

local BoostMeter = {}

export type Settings = {
	Max: number,
	MinStart: number,
	DrainPerSecond: number,
	RefillPerSecond: number,
	RefillDelay: number,
	[string]: any,
}

export type State = {
	meter: number,
	active: boolean,
	at: number, -- the time `meter` was last brought up to date
	stoppedAt: number, -- when the last boost ended (refill waits RefillDelay from here)
}

function BoostMeter.new(cfg: Settings, t: number): State
	return { meter = cfg.Max, active = false, at = t, stoppedAt = -math.huge }
end

--- Brings the meter up to time `t`. Returns true if the boost ran out on the way (it is now off).
function BoostMeter.update(cfg: Settings, s: State, t: number): boolean
	local dt = t - s.at
	if dt <= 0 then
		return false
	end
	s.at = t
	if s.active then
		local left = s.meter - cfg.DrainPerSecond * dt
		if left <= 0 then
			-- Ran out part-way through dt: it stopped at that moment, and the refill delay counts from there.
			local emptyAt = t - dt + s.meter / math.max(cfg.DrainPerSecond, 1e-6)
			s.meter = 0
			s.active = false
			s.stoppedAt = emptyAt
			return true
		end
		s.meter = left
		return false
	end
	local refillFrom = math.max(t - dt, s.stoppedAt + cfg.RefillDelay)
	if t > refillFrom then
		s.meter = math.min(cfg.Max, s.meter + cfg.RefillPerSecond * (t - refillFrom))
	end
	return false
end

--- A request to start boosting at `t`. Returns "started", "already" or "empty" (refused).
function BoostMeter.start(cfg: Settings, s: State, t: number): string
	BoostMeter.update(cfg, s, t)
	if s.active then
		return "already"
	end
	if s.meter < cfg.MinStart or s.meter <= 0 then
		return "empty"
	end
	s.active = true
	return "started"
end

function BoostMeter.stop(cfg: Settings, s: State, t: number)
	BoostMeter.update(cfg, s, t)
	if s.active then
		s.active = false
		s.stoppedAt = t
	end
end

return BoostMeter
