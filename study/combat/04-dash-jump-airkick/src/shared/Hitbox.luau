--!strict
-- Hitbox - the punch's box in the puncher's own frame, and the body history the server sweeps it through.
-- No Instances: CFrame and Vector3 values only, so Lune (with @lune/roblox values) runs the same code.

local Hitbox = {}

-- Piece 3 builds CFrames and Vector3s; Lune has no globals for them, so the specs hand in @lune/roblox's.
local CF: any = CFrame -- nil under Lune until setLib
local V3: any = Vector3
function Hitbox.setLib(cframe: any, vector3: any)
	CF, V3 = cframe, vector3
end

type Vec = { x: number, y: number, z: number }
export type Settings = {
	HitboxSize: Vec,
	HitboxOffset: Vec,
	TargetRadius: number,
	[string]: any,
}

--- Is `targetPos` inside the puncher's box (grown by the target's radius)?
--- Piece 3: `extra` studs added to the box's FRONT only (the speed reach); its back edge stays put.
function Hitbox.contains(cfg: Settings, rootCF: CFrame, targetPos: Vector3, extra: number?): boolean
	return Hitbox.outside(cfg, rootCF, targetPos, extra) <= 0
end

--- Piece 3: how far (studs) the target point is outside the grown box; 0 or less = inside. The miss log uses it.
function Hitbox.outside(cfg: Settings, rootCF: CFrame, targetPos: Vector3, extra: number?): number
	local p = rootCF:PointToObjectSpace(targetPos)
	local o, size, r = cfg.HitboxOffset, cfg.HitboxSize, cfg.TargetRadius
	local e = math.max(extra or 0, 0)
	local cz, dz = o.z - e / 2, size.z + e
	return math.max(
		math.abs(p.X - o.x) - (size.x / 2 + r),
		math.abs(p.Y - o.y) - (size.y / 2 + r),
		math.abs(p.Z - cz) - (dz / 2 + r)
	)
end

--- Piece 3: the box's CFrame and size in the world (for drawing the volume the server tested).
function Hitbox.volume(cfg: Settings, rootCF: CFrame, extra: number?): (CFrame, Vector3)
	local o, size = cfg.HitboxOffset, cfg.HitboxSize
	local e = math.max(extra or 0, 0)
	return rootCF * CF.new(o.x, o.y, o.z - e / 2), V3.new(size.x, size.y, size.z + e)
end

-- Piece 3: lag compensation (vault: 56 Field Notes/Server Melee Checks Run on Stale Positions).
--   * The server sees a client-moved ATTACKER late (its physics buffer), so the swing is judged from where it is
--     `lead` seconds later: position + velocity x lead, yaw + yaw rate x lead. Velocity and yaw rate come from the
--     server's own samples (never the client-reported velocity), the speed capped at LeadMaxSpeed, the lead at
--     LeadCap.
--   * The attacker's screen shows TARGETS late (the display delay), so the target is rewound by that, capped at
--     RewindCap: nobody can be hit where they were longer ago than that.
--   * The server starts the windup when the press ARRIVES (a piece 1 rule), so its active window runs `travel`
--     later than the attacker's: lead - travel, rewind + travel (compFor). `travel` = arrival time - the press's
--     own clock stamp, capped at TravelCap; a client faking it can only move the rewind inside RewindCap.
export type Comp = {
	LeadSeconds: number,
	LeadCap: number,
	LeadMaxSpeed: number,
	LeadMaxYawRate: number, -- rad/s
	DisplayDelay: number,
	RewindCap: number,
	[string]: any,
}

function Hitbox.lead(cfg: Comp, seconds: number): number
	return math.clamp(seconds, 0, cfg.LeadCap)
end

function Hitbox.rewind(cfg: Comp, travel: number): number
	return math.clamp(travel + cfg.DisplayDelay, 0, cfg.RewindCap)
end

local function yawOf(cf: CFrame): number
	local look = cf.LookVector
	return math.atan2(-look.X, -look.Z)
end

--- Velocity (x, z) and yaw rate of the body over the `window` seconds that end at `t`, from the samples.
function Hitbox.motionAt(h: History, t: number, window: number): (number, number, number)
	local a, b = Hitbox.at(h, t - window), Hitbox.at(h, t)
	if not a or not b then
		return 0, 0, 0
	end
	local vx = (b.Position.X - a.Position.X) / window
	local vz = (b.Position.Z - a.Position.Z) / window
	local dyaw = yawOf(b) - yawOf(a)
	dyaw = math.atan2(math.sin(dyaw), math.cos(dyaw))
	return vx, vz, dyaw / window
end

--- The attacker's pose at `t`, led by `lead` seconds (capped speed and yaw rate). lead 0 = Hitbox.at.
function Hitbox.ledAt(cfg: Comp, h: History, t: number, lead: number, window: number): CFrame?
	local cf = Hitbox.at(h, t)
	if not cf or lead <= 0 then
		return cf
	end
	local vx, vz, yawRate = Hitbox.motionAt(h, t, window)
	local speed = math.sqrt(vx * vx + vz * vz)
	if speed > cfg.LeadMaxSpeed then
		vx, vz = vx * cfg.LeadMaxSpeed / speed, vz * cfg.LeadMaxSpeed / speed
	end
	yawRate = math.clamp(yawRate, -cfg.LeadMaxYawRate, cfg.LeadMaxYawRate)
	local pos = cf.Position + V3.new(vx * lead, 0, vz * lead)
	return CF.new(pos) * CF.Angles(0, yawRate * lead, 0) * cf.Rotation
end

-- A short history of one body's CFrame, sampled by the server every Heartbeat.
export type Sample = { t: number, cf: CFrame }
export type History = { samples: { Sample }, keep: number }

function Hitbox.history(keepSeconds: number): History
	return { samples = {}, keep = keepSeconds }
end

function Hitbox.record(h: History, t: number, cf: CFrame)
	local samples = h.samples
	table.insert(samples, { t = t, cf = cf })
	while #samples > 2 and t - samples[1].t > h.keep do
		table.remove(samples, 1)
	end
end

--- The body's CFrame at time `t`, interpolated between samples, clamped to the oldest and newest.
--- (Piece 3 relies on the clamp: a rewind past the oldest sample uses the oldest, never something older.)
function Hitbox.at(h: History, t: number): CFrame?
	local samples = h.samples
	local n = #samples
	if n == 0 then
		return nil
	end
	if t <= samples[1].t then
		return samples[1].cf
	end
	if t >= samples[n].t then
		return samples[n].cf
	end
	for i = n, 2, -1 do
		local a, b = samples[i - 1], samples[i]
		if a.t <= t and t <= b.t then
			local alpha = (t - a.t) / math.max(b.t - a.t, 1e-6)
			return a.cf:Lerp(b.cf, alpha)
		end
	end
	return samples[n].cf
end

--- Horizontal speed (studs/s) over the last `window` seconds of the server's own samples. Never the body's
--- reported velocity, which the owning client controls.
function Hitbox.speed(h: History, window: number): (number, number, number)
	local samples = h.samples
	local n = #samples
	if n < 2 then
		return 0, 0, 0
	end
	local newest = samples[n]
	local oldest = newest
	for i = n - 1, 1, -1 do
		oldest = samples[i]
		if newest.t - oldest.t >= window then
			break
		end
	end
	local dt = newest.t - oldest.t
	if dt <= 1e-6 then
		return 0, 0, 0
	end
	local dx = (newest.cf.Position.X - oldest.cf.Position.X) / dt
	local dz = (newest.cf.Position.Z - oldest.cf.Position.Z) / dt
	return math.sqrt(dx * dx + dz * dz), dx, dz
end

--- The moments to check between `from` and `to`, no more than `step` apart, `to` always included.
function Hitbox.sweepTimes(from: number, to: number, step: number): { number }
	local times = {}
	if to < from then
		return times
	end
	local count = math.max(1, math.ceil((to - from) / step - 1e-9))
	for i = 1, count do
		table.insert(times, from + (to - from) * i / count)
	end
	return times
end

--- Piece 3: the lead, rewind and speed reach for one attacker, by Punch.HitMode. A server-moved attacker (the bot)
--- needs no lead and sees the server's own present, so it gets neither.
function Hitbox.compFor(
	cfg: any,
	isPlayer: boolean,
	ping: number, -- the press's travel time (see below)
	speed: number,
	liveLag: number? -- piece 3: this player's measured delay (LiveLead), else LeadSeconds
): (number, number, number)
	local mode = cfg.HitMode or "fixed"
	if mode == "piece2" or not isPlayer then
		local extra = if mode == "fixed"
			then math.min(cfg.SpeedReach * speed, cfg.SpeedReachMax)
			else 0
		return 0, 0, extra
	end
	local extra = if mode == "fixed" then math.min(cfg.SpeedReach * speed, cfg.SpeedReachMax) else 0
	-- `travel` (the press's trip to the server) shifts both: the server's window runs that much later than the one
	-- on the attacker's screen, so the attacker needs that much LESS lead and the target that much MORE rewind.
	-- Measured 2026-11-23 (build speed-3): without it, crossing hits landed on the box's very side edge.
	local travel = math.clamp(ping, 0, cfg.TravelCap or 0.15)
	local base = if liveLag and cfg.LiveLead then liveLag else cfg.LeadSeconds
	return Hitbox.lead(cfg, base - travel), Hitbox.rewind(cfg, travel), extra
end

--- Piece 3, second round: how late the server saw a position the owning client reported. `tc` is the client's
--- (synced) server time when it was there; the server's samples are searched for the moment its record passed
--- closest to (x, z). Returns nil when the record never came within `near` studs, or the body was slower than
--- `minSpeed` there (a standing body matches any time).
function Hitbox.lagOf(
	h: History,
	tc: number,
	x: number,
	z: number,
	near: number,
	minSpeed: number
): number?
	local samples = h.samples
	local bestD, bestT = math.huge, nil
	for i = 2, #samples do
		local a, b = samples[i - 1], samples[i]
		local ax, az = a.cf.Position.X, a.cf.Position.Z
		local dx, dz = b.cf.Position.X - ax, b.cf.Position.Z - az
		local len2 = dx * dx + dz * dz
		local dt = b.t - a.t
		if dt > 1e-6 and len2 > 1e-9 and math.sqrt(len2) / dt >= minSpeed then
			local k = math.clamp(((x - ax) * dx + (z - az) * dz) / len2, 0, 1)
			local px, pz = ax + dx * k - x, az + dz * k - z
			local d = math.sqrt(px * px + pz * pz)
			if d < bestD then
				bestD, bestT = d, a.t + dt * k
			end
		end
	end
	if bestT and bestD <= near then
		return bestT - tc
	end
	return nil
end

--- Piece 3: one sweep moment. How far the target is outside the attacker's box at server time `t` (0 or less = a
--- hit), with the attacker led by `lead` and the target rewound by `rewind`. Also returns the poses tested.
function Hitbox.probe(
	cfg: any,
	attacker: History,
	target: History,
	t: number,
	lead: number,
	rewind: number,
	extra: number
): (number, CFrame?, Vector3?)
	local acf = Hitbox.ledAt(cfg, attacker, t, lead, cfg.LeadWindow or 0.1)
	local tcf = Hitbox.at(target, t - rewind)
	if not acf or not tcf then
		return math.huge, nil, nil
	end
	return Hitbox.outside(cfg, acf, tcf.Position, extra), acf, tcf.Position
end

return Hitbox
