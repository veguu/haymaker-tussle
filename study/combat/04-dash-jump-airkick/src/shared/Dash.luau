--!strict
-- Dash - the Q dash as plain maths, no Instances (Lune specs require it). Piece 4.
--
-- User rule (brief 2026-11-26): TAP only. A tap fires a sudden, fast burst in the FACING direction, its strength
-- scaled by the current running speed (an anime speed blitz: fast and sudden, but its direction and timing
-- readable). Cooldown 4 s, with a clear cue when Q is pressed but not ready. Its job: catch up after a hit and
-- extend a combo.
--
-- The burst is a velocity ON TOP of the run along a direction fixed when the dash starts: full for HoldSeconds,
-- then it fades to nothing over FadeSeconds (smooth), so the run carries on under it with no seam and no dead stop.
-- Drive.luau hands it to physics through the same ControllerManager target as the run, plus one impulse at the
-- start so it is sudden (User rule: movement is physics; no LinearVelocity, tweens or curves).
--
-- The client predicts the dash at once; the server checks the cooldown on its own clock (arrival times) with a
-- small slack for network jitter, behind a rate limit.

local Dash = {}

export type Settings = {
	Base: number, -- studs/s of burst at rest
	SpeedScale: number, -- extra burst per stud/s of running speed
	Max: number, -- burst cap
	HoldSeconds: number,
	FadeSeconds: number,
	Cooldown: number,
	ServerSlack: number, -- the server accepts a dash this much earlier than the cooldown (arrival jitter)
	RequestsPerSecond: number,
	RequestBurst: number,
	-- First try (owner): "you cannot turn very easily because theres a LOT of friction. dont make it so you cant turn at
	-- all though". While the burst is on, the run turns at TurnFactor x its normal rate, and every radian turned costs
	-- TurnBleed of the burst's strength (the friction).
	TurnFactor: number?,
	TurnBleed: number?,
	[string]: any,
}

export type State = {
	readyAt: number,
	startAt: number,
	dx: number,
	dz: number,
	strength: number,
	count: number,
}

export type TryResult = "started" | "cooldown" | "blocked"

function Dash.new(): State
	return { readyAt = -math.huge, startAt = -math.huge, dx = 0, dz = -1, strength = 0, count = 0 }
end

--- The burst's peak (studs/s on top of the run) at this running speed.
function Dash.strength(cfg: Settings, speed: number): number
	return math.min(cfg.Base + cfg.SpeedScale * math.max(speed, 0), cfg.Max)
end

--- How long until Q is ready again (0 when ready).
function Dash.remaining(s: State, now: number): number
	return math.max(s.readyAt - now, 0)
end

--- The player tapped Q at `now`, running at `speed` with facing (hx, hz). `blocked` = knocked or in the air.
function Dash.try(
	cfg: Settings,
	s: State,
	now: number,
	speed: number,
	hx: number,
	hz: number,
	blocked: boolean?
): TryResult
	if blocked then
		return "blocked"
	end
	if now < s.readyAt then
		return "cooldown"
	end
	local len = math.sqrt(hx * hx + hz * hz)
	if len < 1e-6 then
		hx, hz, len = 0, -1, 1
	end
	s.dx, s.dz = hx / len, hz / len
	s.strength = Dash.strength(cfg, speed)
	s.startAt = now
	s.readyAt = now + cfg.Cooldown
	s.count += 1
	return "started"
end

--- The share of the burst left at `now` (1 while held, smooth fade to 0, 0 when done or not dashing).
function Dash.share(cfg: Settings, s: State, now: number): number
	local t = now - s.startAt
	if t < 0 then
		return 0
	end
	if t <= cfg.HoldSeconds then
		return 1
	end
	local f = (t - cfg.HoldSeconds) / math.max(cfg.FadeSeconds, 1e-6)
	if f >= 1 then
		return 0
	end
	-- smoothstep down: no kink where the hold ends, none where it reaches zero
	return 1 - f * f * (3 - 2 * f)
end

--- The burst velocity (x, z) at `now`, on top of the run.
function Dash.burst(cfg: Settings, s: State, now: number): (number, number)
	local k = Dash.share(cfg, s, now) * s.strength
	return s.dx * k, s.dz * k
end

--- The run turned by `angle` radians this frame while dashing: the burst now points along the new heading (hx, hz) and
--- loses TurnBleed of its strength per radian (turning against a dash is costly, never impossible).
function Dash.turned(cfg: Settings, s: State, angle: number, hx: number, hz: number)
	local len = math.sqrt(hx * hx + hz * hz)
	if len > 1e-6 then
		s.dx, s.dz = hx / len, hz / len
	end
	s.strength *= math.max(0, 1 - (cfg.TurnBleed or 0) * math.abs(angle))
end

--- The turn-rate share the run gets right now (TurnFactor while the burst is on, else 1).
function Dash.turnScale(cfg: Settings, s: State, now: number): number
	return if Dash.share(cfg, s, now) > 0 then cfg.TurnFactor or 1 else 1
end

--- True while the burst is still adding speed.
function Dash.active(cfg: Settings, s: State, now: number): boolean
	return Dash.share(cfg, s, now) > 0
end

--- Server: a dash request ARRIVED at `arrival`. Accepts it if the cooldown (less the slack) has passed since the
--- last accepted one, on the server's own clock. The client's own timing is never trusted.
function Dash.serverAccept(cfg: Settings, s: State, arrival: number): boolean
	if arrival < s.readyAt - cfg.ServerSlack then
		return false
	end
	s.startAt = arrival
	s.readyAt = arrival + cfg.Cooldown
	s.count += 1
	return true
end

return Dash
