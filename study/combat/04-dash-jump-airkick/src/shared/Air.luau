--!strict
-- Air - the arc jump and the air kick as plain maths, no Instances (Lune specs require it). Piece 4.
--
-- Arc jump (User rule: Space is the arc jump only): a LOW, FORWARD arc, like a car briefly leaving the ground, not a
-- straight-up platformer jump. Its height and distance scale with speed (one impulse at take-off: up + forward
-- along the heading). During the fall it gains extra downward velocity (a physics force while falling). No air
-- control: the arc carries on. Landing hands back to running at the body's real speed.
--
-- Air kick (User rule: left click in the air = a kick, "like the old game"): Part 1's timeline with its own numbers
-- (Config.Kick). Its box points FORWARD AND DOWN along the way you face (or travel: the "landing" direction), pitched
-- down by Pitch. NO AUTO AIM (User rule): nothing here takes a target's position to choose the direction; the
-- contact search only tests targets against a box whose pose comes from the attacker alone.
-- The owner's answer (2026-11-26): the kick also LUNGES the body down along that line (a short impulse).
-- Landing bonus: a kick that connects within Window seconds before touchdown gets extra knockback from the downward
-- speed, capped.

local Air = {}

local CF: any = CFrame -- nil under Lune until setLib
local V3: any = Vector3
function Air.setLib(cframe: any, vector3: any)
	CF, V3 = cframe, vector3
end

export type JumpSettings = {
	UpBase: number, -- take-off vertical speed at rest
	UpScale: number, -- extra vertical speed per stud/s of running speed
	UpMax: number,
	ForwardBase: number, -- extra forward speed at take-off, at rest
	ForwardScale: number, -- extra forward speed per stud/s of running speed
	FallExtra: number, -- extra downward acceleration (studs/s^2) while falling
	Cooldown: number,
	Buffer: number, -- a press this close before landing jumps on landing
	Coyote: number, -- a press this soon after running off an edge still jumps
	MinAirSeconds: number, -- the ground sensor is ignored this long after take-off
	ServerSlack: number,
	[string]: any,
}

export type State = {
	airborne: boolean,
	takeoffAt: number,
	landedAt: number,
	readyAt: number,
	seenUp: boolean, -- server: its own samples have shown the body off the ground
	count: number,
}

function Air.new(): State
	return {
		airborne = false,
		takeoffAt = -math.huge,
		landedAt = -math.huge,
		readyAt = -math.huge,
		seenUp = false,
		count = 0,
	}
end

--- The take-off impulse as a velocity CHANGE: (forward x, up, forward z), scaled by the running speed.
function Air.launch(
	cfg: JumpSettings,
	speed: number,
	hx: number,
	hz: number
): (number, number, number)
	local v = math.max(speed, 0)
	local up = math.min(cfg.UpBase + cfg.UpScale * v, cfg.UpMax)
	local fwd = cfg.ForwardBase + cfg.ForwardScale * v
	local len = math.sqrt(hx * hx + hz * hz)
	if len < 1e-6 then
		return 0, up, 0
	end
	return hx / len * fwd, up, hz / len * fwd
end

--- Air control (owner, second try: "you should be able to control the direction mid air"): the heading (hx, hz) turns
--- toward the input (ix, iz) at no more than AirTurnRate deg/s. No input (or AirTurnRate 0) keeps it. Only the
--- direction changes: Drive keeps the flat speed the body already has.
function Air.steer(
	cfg: JumpSettings,
	hx: number,
	hz: number,
	ix: number,
	iz: number,
	dt: number
): (number, number)
	local m = math.sqrt(ix * ix + iz * iz)
	local rate = cfg.AirTurnRate or 0
	if m < 0.05 or rate <= 0 or dt <= 0 then
		return hx, hz
	end
	local wx, wz = ix / m, iz / m
	local remaining = math.atan2(hx * wz - hz * wx, hx * wx + hz * wz)
	local maxStep = math.rad(rate) * dt
	local a = math.clamp(remaining, -maxStep, maxStep)
	local c, sn = math.cos(a), math.sin(a)
	return hx * c - hz * sn, hx * sn + hz * c
end

--- Extra downward acceleration while falling (negative), 0 while rising.
function Air.extraFall(cfg: JumpSettings, vy: number): number
	return if vy < 0 then -cfg.FallExtra else 0
end

export type JumpResult = "started" | "cooldown" | "air" | "blocked"

--- Space pressed at `now`. `onGround` from the ground sensor (with coyote time applied by the caller).
function Air.tryJump(
	cfg: JumpSettings,
	s: State,
	now: number,
	onGround: boolean,
	blocked: boolean?
): JumpResult
	if blocked then
		return "blocked"
	end
	if s.airborne or not onGround then
		return "air"
	end
	if now < s.readyAt then
		return "cooldown"
	end
	s.airborne = true
	s.takeoffAt = now
	s.readyAt = now + cfg.Cooldown
	s.seenUp = false
	s.count += 1
	return "started"
end

--- May the ground sensor end the jump yet? (It still sees the floor for a few frames after take-off.)
function Air.canLand(cfg: JumpSettings, s: State, now: number): boolean
	return s.airborne and now - s.takeoffAt >= cfg.MinAirSeconds
end

function Air.land(s: State, now: number)
	s.airborne = false
	s.landedAt = now
	s.seenUp = false
end

--- Server: a jump request arrived. Cooldown on the server's clock, less the slack.
function Air.serverJump(cfg: JumpSettings, s: State, arrival: number): boolean
	if arrival < s.readyAt - cfg.ServerSlack then
		return false
	end
	s.airborne = true
	s.takeoffAt = arrival
	s.readyAt = arrival + cfg.Cooldown
	s.seenUp = false
	s.count += 1
	return true
end

--- Server: one sample of the body's height above its standing height. It lands once it has been seen up and is
--- back down (or after `timeout` without ever being seen up: a refused or blocked jump).
function Air.serverSample(
	s: State,
	now: number,
	height: number,
	upAt: number,
	downAt: number,
	timeout: number
)
	if not s.airborne then
		return
	end
	if height > upAt then
		s.seenUp = true
	elseif (s.seenUp and height <= downAt) or (not s.seenUp and now - s.takeoffAt > timeout) then
		Air.land(s, now)
	end
end

-- Air kick ---------------------------------------------------------------------------------------------------------

export type KickSettings = {
	Startup: number,
	Active: number,
	HitRecovery: number,
	MissRecovery: number,
	Buffer: number,
	TradeGrace: number,
	CancelLockout: number?,
	HitboxSize: { x: number, y: number, z: number },
	HitboxOffset: { x: number, y: number, z: number },
	TargetRadius: number,
	Pitch: number, -- degrees the box (and the lunge) point down from level
	Aim: "facing" | "travel",
	Lunge: number, -- studs/s of the lunge along the kick's line (0 = none)
	BonusWindow: number, -- seconds before touchdown a hit counts as "landing"
	BonusScale: number, -- knockback per stud/s of downward speed
	BonusCap: number,
	[string]: any,
}

--- The kick may only start in the air.
function Air.canKick(s: State): boolean
	return s.airborne
end

--- The kick's frame: at the root, yawed along the facing (Aim "facing") or the flat travel (Aim "travel", falls back to
--- facing when barely moving), pitched down by Pitch. Takes NOTHING about targets (User rule: no auto aim).
function Air.kickFrame(cfg: KickSettings, rootCF: CFrame, vx: number, vz: number): CFrame
	local look = rootCF.LookVector
	local fx, fz = look.X, look.Z
	if cfg.Aim == "travel" then
		local sp = math.sqrt(vx * vx + vz * vz)
		if sp > 4 then
			fx, fz = vx / sp, vz / sp
		end
	end
	local len = math.sqrt(fx * fx + fz * fz)
	if len < 1e-6 then
		fx, fz, len = 0, -1, 1
	end
	fx, fz = fx / len, fz / len
	local pos = rootCF.Position
	-- From a yaw angle, not CFrame.lookAt: under Lune, lookAt from a CFrame's Position flipped a straight -Z look to +Z
	-- (piece 4 trap; Roblox itself is fine).
	local level = CF.new(pos.X, pos.Y, pos.Z) * CF.Angles(0, math.atan2(-fx, -fz), 0)
	return level * CF.Angles(-math.rad(cfg.Pitch), 0, 0)
end

--- The lunge as a velocity change along the kick's line (down and forward).
function Air.lunge(cfg: KickSettings, frame: CFrame): Vector3
	return frame.LookVector * cfg.Lunge
end

--- How far the target point is outside the kick's box (0 or less = inside), the box posed by `frame`.
function Air.outside(cfg: KickSettings, frame: CFrame, targetPos: Vector3): number
	local p = frame:PointToObjectSpace(targetPos)
	local o, size, r = cfg.HitboxOffset, cfg.HitboxSize, cfg.TargetRadius
	return math.max(
		math.abs(p.X - o.x) - (size.x / 2 + r),
		math.abs(p.Y - o.y) - (size.y / 2 + r),
		math.abs(p.Z - o.z) - (size.z / 2 + r)
	)
end

function Air.volume(cfg: KickSettings, frame: CFrame): (CFrame, Vector3)
	local o, size = cfg.HitboxOffset, cfg.HitboxSize
	return frame * CF.new(o.x, o.y, o.z), V3.new(size.x, size.y, size.z)
end

--- Seconds until a body `height` studs above its standing height, moving up at `vy`, touches down under gravity `g`
--- (gravity + the extra fall). 0 when already down.
function Air.timeToGround(height: number, vy: number, g: number): number
	if height <= 0 then
		return 0
	end
	return (vy + math.sqrt(vy * vy + 2 * g * height)) / g
end

--- The landing bonus: extra knockback when the kick connects within BonusWindow before touchdown, from the downward
--- speed, capped. Nothing when not airborne at contact, or earlier in the jump.
function Air.landingBonus(
	cfg: KickSettings,
	airborne: boolean,
	toGround: number,
	downSpeed: number
): number
	if not airborne or toGround > cfg.BonusWindow then
		return 0
	end
	return math.clamp(downSpeed * cfg.BonusScale, 0, cfg.BonusCap)
end

--- The attacker's height `lead` seconds on from a sample at height `y` moving up at `vy` (ballistic, falling with
--- gravity g once vy < 0 ... approximated with g throughout), never below `floorY`.
function Air.ledY(y: number, vy: number, lead: number, g: number, floorY: number): (number, number)
	if lead <= 0 then
		return y, vy
	end
	local ny = y + vy * lead - 0.5 * g * lead * lead
	local nvy = vy - g * lead
	if ny <= floorY then
		return floorY, 0
	end
	return ny, nvy
end

--- The kicker's height above standing and vertical speed at time `t`, PREDICTED from what the server itself accepted:
--- the jump (arrived at `jumpAt`, take-off speed `up`), gravity `g` plus the extra fall, and the kick's lunge (a vertical
--- change `lungeVy` at `lungeAt`). Build move-5 measured why: at 15 fps the server's samples still showed the kicker
--- standing (height 0, vy 0) when the kick connected, so the landing bonus could never be judged from them.
--- Returns 0, 0 once it has touched down (or before the jump).
function Air.predict(
	up: number,
	jumpAt: number,
	g: number,
	fallExtra: number,
	lungeAt: number?,
	lungeVy: number,
	t: number
): (number, number)
	if t <= jumpAt then
		return 0, 0
	end
	local h, vy = 0, up
	local step = 1 / 480
	local clock = jumpAt
	local lunged = false
	while clock < t and clock - jumpAt < 3 do
		local dt = math.min(step, t - clock)
		if lungeAt and not lunged and clock + dt >= lungeAt then
			lunged = true
			vy += lungeVy
		end
		local a = -(g + (if vy < 0 then fallExtra else 0))
		vy += a * dt
		h += vy * dt
		clock += dt
		if h <= 0 then
			return 0, 0
		end
	end
	return h, vy
end

-- The server's kick sweep. `H` is the Hitbox module (handed in so this file stays require-free for Lune); `comp` the
-- lag-compensation settings (Config.Punch). The attacker is LED (piece 3: flat position and yaw, plus the height
-- ballistically) and each target REWOUND, as for the punch. Targets only ever go into Air.outside: the box's pose
-- comes from the attacker's own samples alone.
export type Target = { id: any, history: any }
export type Contact = {
	id: any,
	at: number,
	frame: CFrame,
	tpos: Vector3,
	vy: number,
	height: number,
}

--- The kick's frame at server time `t` (attacker led by `lead`), its vertical speed and its height above standing.
function Air.poseAt(
	cfg: KickSettings,
	comp: any,
	H: any,
	h: any,
	t: number,
	lead: number,
	gravity: number,
	fallExtra: number,
	standY: number,
	heightAt: ((number) -> (number, number))?
): (CFrame?, number, number)
	local window = comp.LeadWindow or 0.1
	local led = H.ledAt(comp, h, t, lead, window)
	local a, b = H.at(h, t - 0.05), H.at(h, t)
	if not led or not a or not b then
		return nil, 0, 0
	end
	local vy = (b.Position.Y - a.Position.Y) / 0.05
	local g = gravity + (if vy < 0 then fallExtra else 0)
	local y, nvy = Air.ledY(b.Position.Y, vy, lead, g, standY)
	if heightAt then
		-- The server's prediction from the jump and the lunge it accepted (Air.predict), not its late samples.
		local ph, pvy = heightAt(t)
		y, nvy = standY + ph, pvy
	end
	local vx, vz = H.motionAt(h, t, window)
	local posed = CF.new(led.Position.X, y, led.Position.Z) * led.Rotation
	return Air.kickFrame(cfg, posed, vx, vz), nvy, y - standY
end

--- Every target's first contact between `from` and `to` (sweep steps no more than `step` apart).
function Air.sweep(
	cfg: KickSettings,
	comp: any,
	H: any,
	attacker: any,
	targets: { Target },
	from: number,
	to: number,
	step: number,
	lead: number,
	rewind: number,
	gravity: number,
	fallExtra: number,
	standY: number,
	heightAt: ((number) -> (number, number))?
): ({ Contact }, { [any]: { outside: number, t: number } })
	local out: { Contact } = {}
	local best: { [any]: { outside: number, t: number } } = {} -- each target's closest approach, for the miss log
	local times = H.sweepTimes(from, to, step)
	for _, target in targets do
		for _, t in times do
			local frame, vy, height =
				Air.poseAt(cfg, comp, H, attacker, t, lead, gravity, fallExtra, standY, heightAt)
			local tcf = H.at(target.history, t - rewind)
			if frame and tcf then
				local outside = Air.outside(cfg, frame, tcf.Position)
				if best[target.id] == nil or outside < best[target.id].outside then
					best[target.id] = { outside = outside, t = t }
				end
				if outside <= 0 then
					table.insert(out, {
						id = target.id,
						at = t,
						frame = frame,
						tpos = tcf.Position,
						vy = vy,
						height = height,
					})
					break
				end
			end
		end
	end
	return out, best
end

return Air
