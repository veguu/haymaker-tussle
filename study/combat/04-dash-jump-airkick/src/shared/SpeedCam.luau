--!strict
-- SpeedCam - the speed camera's numbers as plain maths (piece 3). No Instances: Lune specs require it.
--
-- The client layers these on the DEFAULT camera (vault: 56 Field Notes/Layering Camera Feedback on the Default
-- Camera): after the camera's own step, it REPLACES (never adds to) its FOV contribution, pulls the camera back and
-- down, and eases the camera's yaw round behind the run direction (the owner picked auto-follow, 2026-11-23).
--
-- "share" = how fast you are going, 0 at StartSpeed or slower, 1 at the run's top speed. Boosting adds the Boost*
-- amounts on top. Every output is smoothed by a critically damped spring that is sub-stepped (1/120 s), with dt
-- clamped and NaN reset (vault: Springs That Survive Long Frames), so a long frame can't blow it up.

local SpeedCam = {}

export type Settings = {
	Enabled: boolean,
	StartSpeed: number, -- below this the camera is the default one
	FovBase: number, -- the default camera's FOV (70)
	FovTop: number, -- at the run's top speed
	FovBoost: number, -- extra while boosting
	PullBack: number, -- studs further back at top speed
	BoostPullBack: number,
	Drop: number, -- studs lower at top speed (a low chase camera)
	PitchDown: number, -- degrees the view tips down to keep the runner framed after the drop
	LinesFrom: number, -- speed lines start at this share
	Smooth: number, -- spring speed (1/s); higher follows faster
	Follow: boolean,
	FollowRate: number, -- 1/s at full share: how fast the yaw eases behind the run
	FollowPause: number, -- seconds the follow waits after you turn the camera yourself
	[string]: any,
}

export type Spring = { x: number, v: number }

export type State = {
	fov: Spring,
	back: Spring,
	drop: Spring,
	lines: Spring,
	pauseLeft: number,
}

local MAX_DT = 0.1
local SUB = 1 / 120

function SpeedCam.new(): State
	return {
		fov = { x = 0, v = 0 },
		back = { x = 0, v = 0 },
		drop = { x = 0, v = 0 },
		lines = { x = 0, v = 0 },
		pauseLeft = 0,
	}
end

--- 0 at StartSpeed or below, 1 at topSpeed.
function SpeedCam.share(cfg: Settings, speed: number, topSpeed: number): number
	local k = (speed - cfg.StartSpeed) / math.max(topSpeed - cfg.StartSpeed, 1e-3)
	-- A NaN speed or top speed (measured: a NaN top got through math.max and made the camera NaN) counts as 0.
	if k ~= k then
		return 0
	end
	return math.clamp(k, 0, 1)
end

--- The values the camera heads for (before smoothing): extra FOV (deg), pull back (studs), drop (studs), lines 0-1.
function SpeedCam.targets(
	cfg: Settings,
	speed: number,
	topSpeed: number,
	boosting: boolean
): (number, number, number, number)
	if not cfg.Enabled then
		return 0, 0, 0, 0
	end
	local k = SpeedCam.share(cfg, speed, topSpeed)
	local b = if boosting then 1 else 0
	local fov = (cfg.FovTop - cfg.FovBase) * k + cfg.FovBoost * b
	local back = cfg.PullBack * k + cfg.BoostPullBack * b
	local drop = cfg.Drop * k
	local lines = math.clamp((k - cfg.LinesFrom) / math.max(1 - cfg.LinesFrom, 1e-3), 0, 1) * 0.7
		+ 0.3 * b
	if k <= cfg.LinesFrom and not boosting then
		lines = 0
	end
	return fov, back, drop, lines
end

-- Critically damped spring toward `target`, exact enough at 1/120 s sub-steps.
local function stepSpring(sp: Spring, target: number, w: number, dt: number)
	if target ~= target then
		target = 0
	end
	local left = math.clamp(dt, 0, MAX_DT)
	while left > 1e-9 do
		local h = math.min(left, SUB)
		left -= h
		local a = w * w * (target - sp.x) - 2 * w * sp.v
		sp.v += a * h
		sp.x += sp.v * h
	end
	if sp.x ~= sp.x or sp.v ~= sp.v or math.abs(sp.x) > 1e4 then
		sp.x, sp.v = target, 0
	end
end

--- One frame. Returns the smoothed extra FOV, pull back, drop and speed-line strength.
function SpeedCam.step(
	cfg: Settings,
	s: State,
	speed: number,
	topSpeed: number,
	boosting: boolean,
	dt: number
): (number, number, number, number)
	if dt ~= dt then
		dt = 0
	end
	local fov, back, drop, lines = SpeedCam.targets(cfg, speed, topSpeed, boosting)
	local w = cfg.Smooth
	stepSpring(s.fov, fov, w, dt)
	stepSpring(s.back, back, w, dt)
	stepSpring(s.drop, drop, w, dt)
	stepSpring(s.lines, lines, w * 1.5, dt)
	return s.fov.x, s.back.x, s.drop.x, math.clamp(s.lines.x, 0, 1)
end

--- The follow: the camera's yaw (radians) eased toward `runYaw` at FollowRate x share, for one frame. `turnedByHand`
--- (the player moved the camera this frame) pauses the follow for FollowPause seconds.
function SpeedCam.followYaw(
	cfg: Settings,
	s: State,
	camYaw: number,
	runYaw: number,
	share: number,
	turnedByHand: boolean,
	dt: number
): number
	dt = math.clamp(if dt == dt then dt else 0, 0, MAX_DT)
	if turnedByHand then
		s.pauseLeft = cfg.FollowPause
	end
	if s.pauseLeft > 0 then
		s.pauseLeft = math.max(s.pauseLeft - dt, 0)
		return camYaw
	end
	if not cfg.Enabled or not cfg.Follow or share <= 0 then
		return camYaw
	end
	local diff = math.atan2(math.sin(runYaw - camYaw), math.cos(runYaw - camYaw))
	local k = 1 - math.exp(-cfg.FollowRate * share * dt)
	local out = camYaw + diff * k
	if out ~= out then
		return camYaw
	end
	return out
end

return SpeedCam
