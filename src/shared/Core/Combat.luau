--!strict
-- Combat - the punch, knockback and stagger rules, as plain maths with no Roblox
-- instances. Everything here runs on the server; clients are never asked for a result.

local Combat = {}

local MAX_STAGGER_SLOWDOWN = 0.8 -- the rework's stagger slows far more than the old fifth (CombatConfig)

export type PunchSettings = {
	Cooldown: number,
	CooldownTolerance: number,
	Range: number,
	TargetRadius: number,
	OverlapRadius: number,
	HitCancelsPunch: boolean,
	ComboResetSeconds: number,
	MissSpeedKeep: number,
	HitRecoilSpeed: number,
	HitSpeedKeep: number,
	HookOuterDegrees: number,
	HookInnerDegrees: number,
	UppercutDegrees: number,
	CloseRange: number,
	CloseDegrees: number,
	VerticalLimit: number,
	ActiveSeconds: number?,
	MissRecovery: number?,
	BufferSeconds: number?,
	GraceSeconds: number?,
	SweepStep: number?,
	PointBlankRadius: number?,
}

export type KnockbackSettings = {
	BaseSpeed: number,
	UpwardFraction: number,
	UpwardMax: number,
	AirborneUpwardFraction: number,
	UppercutLift: number,
}

export type StaggerSettings = {
	Max: number,
	PerHit: number,
	HitRelief: number,
	MaxKnockbackMultiplier: number,
	RecoveryEnabled: boolean,
	RecoveryDelay: number,
	RecoveryPerSecond: number,
	SpeedPenaltyMax: number,
	SpeedPenaltyCurve: number,
}

--- Knockback multiplier: 1 at no stagger, rising in a straight line to the cap at full.
function Combat.staggerMultiplier(cfg: StaggerSettings, stagger: number): number
	local share = math.clamp(stagger / cfg.Max, 0, 1)
	return 1 + (cfg.MaxKnockbackMultiplier - 1) * share
end

--- The one thing stagger does to running: a share of normal speed. It isn't stacked per hit, only
--- read from the stagger value, so it comes back smoothly as stagger recovers. A slight curve keeps
--- it light at first. However it's set, it never takes away more than MAX_STAGGER_SLOWDOWN.
function Combat.staggerSpeedShare(cfg: StaggerSettings, stagger: number): number
	local share = math.clamp(stagger / cfg.Max, 0, 1)
	return 1 - math.min(cfg.SpeedPenaltyMax, MAX_STAGGER_SLOWDOWN) * share ^ cfg.SpeedPenaltyCurve
end

--- How hard a combo's last punch launches, in studs/s. THE RULE: `staggerBefore` is the target's
--- stagger from before this hit. The hit's own stagger only affects the next one. How fast the attacker
--- was going adds nothing (the user, 2026-11-15: no speed gimmick).
function Combat.punchStrength(
	knock: KnockbackSettings,
	stagger: StaggerSettings,
	staggerBefore: number
): number
	return knock.BaseSpeed * Combat.staggerMultiplier(stagger, staggerBefore)
end

-- THE M1 STRING (2026-11-15). Four punches: the first three stun and drag, only the last knocks back.

export type ComboSettings = {
	ComboHits: number,
	ComboResetSeconds: number,
	LockDistance: number,
}

--- Which punch of the string (1 to ComboHits) a swing thrown now is: `nextStep` after a hit not long
--- ago, otherwise the first. Anything that isn't a step in the string counts as the first.
function Combat.comboStep(
	cfg: ComboSettings,
	nextStep: number?,
	now: number,
	lastHitAt: number?
): number
	if
		nextStep == nil
		or lastHitAt == nil
		or now - lastHitAt >= cfg.ComboResetSeconds
		or nextStep ~= nextStep
		or nextStep < 1
		or nextStep > cfg.ComboHits
	then
		return 1
	end
	return math.floor(nextStep)
end

--- The step after a swing that was step `step`: the next one (the first again after the last). A miss
--- counts as a swing (the owner, 2026-12-06, design/cooldowns-plan.md piece 2: "Looks good, build it"):
--- before that a miss started the string over, so clicking at the air threw the quick first punch for
--- ever and never reached the slow last one or the rest after it. A string left alone for
--- ComboResetSeconds still starts over (comboStep).
function Combat.comboAfter(cfg: ComboSettings, step: number): number
	if step ~= step or step >= cfg.ComboHits then
		return 1
	end
	return math.max(math.floor(step), 1) + 1
end

-- THE STRING REST (design/cooldowns-plan.md piece 1). When the string's last punch has been thrown, M1
-- waits StringRestSeconds more after that punch's own lock is over before anything of the M1 family can
-- go again. Dash, jump, block and the skills only wait for the lock, as before.

export type RestSettings = {
	ComboHits: number,
	StringRestSeconds: number?,
}

--- When the rest after this swing ends, or nil if it owes none. Only the grounded string's last punch
--- owes one (a running, charged or air punch never does, though the first two count as the last step).
--- `lockEndsAt` is when the swing's own lock (startup, active time and recovery) is over.
function Combat.stringRestEnds(
	cfg: RestSettings,
	kind: string,
	air: boolean,
	step: number,
	lockEndsAt: number
): number?
	if kind ~= "chain" or air or step ~= step or step < cfg.ComboHits then
		return nil
	end
	local rest = cfg.StringRestSeconds
	if type(rest) ~= "number" or rest ~= rest or rest <= 0 then
		return nil
	end
	return lockEndsAt + math.min(rest, 5)
end

--- Is the rest over at `now`? `tolerance` is the slack the server gives a client's clock.
function Combat.restOver(restUntil: number?, now: number, tolerance: number?): boolean
	return restUntil == nil or now >= restUntil - (tolerance or 0)
end

--- Does this step of the string knock back (the last one) rather than stun?
function Combat.isFinisher(cfg: ComboSettings, step: number): boolean
	return step >= cfg.ComboHits
end

--- While a string's stun lasts the target is LOCKED in front of the puncher (the user, 2026-11-15:
--- "locked in front of you"): its spot is `distance` studs (Combat.lockDistance; LockDistance if left
--- out) ahead of where the puncher faces, so it goes wherever they step or turn. `lookX, lookZ` is the
--- puncher's facing; with none, straight ahead along -Z. Returns the spot's flat position.
function Combat.lockSpot(
	cfg: any,
	ax: number,
	az: number,
	lookX: number,
	lookZ: number,
	distance: number?
): (number, number)
	if ax ~= ax or az ~= az then
		return 0, 0
	end
	local size = if lookX == lookX and lookZ == lookZ
		then math.sqrt(lookX * lookX + lookZ * lookZ)
		else 0
	local fx, fz = 0, -1
	if size > 0.001 then
		fx, fz = lookX / size, lookZ / size
	end
	local ahead = if distance and distance == distance then distance else cfg.LockDistance
	return ax + fx * ahead, az + fz * ahead
end

--- How far in front the target is held for this string: as far as they were when the lock began, kept
--- between LockMinDistance and LockMaxDistance. The user, 2026-11-15: the lock "drag[ged] the person to
--- you and teleport[ed] them"; holding them where they were means the first hit pulls nobody in.
function Combat.lockDistance(cfg: any, distance: number?): number
	if distance == nil or distance ~= distance then
		return cfg.LockDistance
	end
	return math.clamp(distance, cfg.LockMinDistance, cfg.LockMaxDistance)
end

--- One frame of a locked target following its spot, seamlessly (never a jump): carried along at the
--- puncher's own flat velocity (`vx, vz`, capped at LockCarryMax), so a punch's step moves both bodies
--- together, and the gap that's left closes smoothly at LockFollowRate, never faster than
--- LockCatchUpSpeed. From (`cx, cz`) toward the spot (`sx, sz`) over `dt` seconds; returns where to be.
function Combat.lockFollow(
	cfg: any,
	cx: number,
	cz: number,
	sx: number,
	sz: number,
	vx: number,
	vz: number,
	dt: number
): (number, number)
	if dt ~= dt or dt <= 0 or cx ~= cx or cz ~= cz or sx ~= sx or sz ~= sz then
		return cx, cz
	end
	if vx ~= vx or vz ~= vz then
		vx, vz = 0, 0
	end
	local speed = math.sqrt(vx * vx + vz * vz)
	if speed > cfg.LockCarryMax then
		vx, vz = vx / speed * cfg.LockCarryMax, vz / speed * cfg.LockCarryMax
	end
	local px, pz = cx + vx * dt, cz + vz * dt
	local share = 1 - math.exp(-cfg.LockFollowRate * dt)
	local mx, mz = (sx - px) * share, (sz - pz) * share
	local move = math.sqrt(mx * mx + mz * mz)
	local most = cfg.LockCatchUpSpeed * dt
	if move > most then
		mx, mz = mx / move * most, mz / move * most
	end
	return px + mx, pz + mz
end

--- How far a stunning punch knocks its target on (the user, 2026-11-16: "each hit should knockback the enemy by a
--- small amount but it wont push the player who hit them ... like dribbling a soccer ball"): Push, cut short so the
--- target still fits before a wall `wallDistance` studs ahead of the puncher (nil: none in reach).
function Combat.hitPush(cfg: any, wallDistance: number?): number
	if wallDistance == nil or wallDistance ~= wallDistance then
		return cfg.Push
	end
	local room = wallDistance - cfg.LockDistance - 2 * cfg.LockBodyRadius
	return math.clamp(room, 0, cfg.Push)
end

--- Running speed while throwing M1s (the user, 2026-11-16: "you are mobile while doing them ... run while
--- punching", but nobody drags anyone across the map): never above MoveSpeed for MoveSeconds after a press.
--- `pressedAt` is the last ground punch's press (nil: none). Returns the speed to keep.
function Combat.stringSpeed(cfg: any, speed: number, pressedAt: number?, now: number): number
	if pressedAt == nil or now - pressedAt > cfg.MoveSeconds or speed ~= speed then
		return speed
	end
	return math.min(speed, cfg.MoveSpeed)
end

--- How much further the puncher may run along (`dirX, dirZ`, a unit) while throwing M1s before someone in
--- front would be nearer than LockMinDistance (measured in a play test 2026-11-16: fighters don't collide, so a
--- puncher running at MoveSpeed caught a target standing between punches and ran straight through it). `others`
--- are flat offsets from the puncher to everyone else. math.huge with nobody ahead.
function Combat.frontRoom(
	cfg: any,
	dirX: number,
	dirZ: number,
	others: { { x: number, z: number } }
): number
	local room = math.huge
	for _, other in others do
		local along = other.x * dirX + other.z * dirZ
		local across = math.abs(other.x * dirZ - other.z * dirX)
		if along > 0 and across < 2 * cfg.LockBodyRadius then
			room = math.min(room, along - cfg.LockMinDistance)
		end
	end
	return math.max(room, 0)
end

--- A dash pressed while a punch's stun held you goes off the moment it ends (the user, 2026-11-16: "after
--- getting hit a player can dash away and escape the combo"), if it was pressed within DashBufferSeconds.
function Combat.dashBuffered(cfg: any, pressedAt: number?, now: number): boolean
	return pressedAt ~= nil and now - pressedAt <= cfg.DashBufferSeconds
end

--- The lock spot clipped at the first wall (the user, 2026-11-15: never pushed through walls; the target
--- stops there until the puncher turns or moves). From the puncher's body (`ax, az`) toward the spot
--- (`sx, sz`), a ray found something solid `wallDistance` studs along (nil: nothing). The target's body
--- radius is kept clear of the wall. Returns the spot to use.
function Combat.clipLock(
	cfg: any,
	ax: number,
	az: number,
	sx: number,
	sz: number,
	wallDistance: number?
): (number, number)
	if wallDistance == nil or wallDistance ~= wallDistance then
		return sx, sz
	end
	local dx, dz = sx - ax, sz - az
	local length = math.sqrt(dx * dx + dz * dz)
	if length < 0.001 then
		return ax, az
	end
	local along = math.clamp(wallDistance - cfg.LockBodyRadius, 0, length)
	return ax + dx / length * along, az + dz / length * along
end

function Combat.addStagger(cfg: StaggerSettings, stagger: number): number
	return math.min(stagger + cfg.PerHit, cfg.Max)
end

--- Stagger left after landing a hit. Winning an exchange is a way back from behind.
function Combat.relieveStagger(cfg: StaggerSettings, stagger: number): number
	return math.max(stagger - cfg.HitRelief, 0)
end

--- Stagger after `dt` seconds, given how long it has been since the last hit.
function Combat.recoverStagger(
	cfg: StaggerSettings,
	stagger: number,
	sinceHit: number,
	dt: number
): number
	if not cfg.RecoveryEnabled or sinceHit < cfg.RecoveryDelay then
		return stagger
	end
	return math.max(stagger - cfg.RecoveryPerSecond * dt, 0)
end

--- Upward launch speed. Only a grounded target gets a real lift, and it's capped, so
--- repeated punches can't carry anyone up into the sky.
function Combat.upwardSpeeds(cfg: KnockbackSettings, strength: number): (number, number)
	local grounded = math.min(strength * cfg.UpwardFraction, cfg.UpwardMax)
	local airborne = math.min(strength * cfg.AirborneUpwardFraction, cfg.UpwardMax)
	return grounded, airborne
end

--- The lift for a particular swing. An uppercut really throws them upward, on the ground or
--- already in the air.
function Combat.swingLift(cfg: KnockbackSettings, side: string, strength: number): (number, number)
	if side == "Uppercut" then
		return cfg.UppercutLift, cfg.UppercutLift
	end
	return Combat.upwardSpeeds(cfg, strength)
end

--- The arc a swing's reach covers, in degrees from straight ahead, positive to the attacker's right. A
--- hook sweeps in from its own side and only a little past the middle. An uppercut goes straight up the
--- middle, and it's what's used when the swing isn't known yet.
function Combat.swingArc(cfg: PunchSettings, side: string?): (number, number)
	if side == "Left" then
		return -cfg.HookOuterDegrees, cfg.HookInnerDegrees
	elseif side == "Right" then
		return -cfg.HookInnerDegrees, cfg.HookOuterDegrees
	end
	return -cfg.UppercutDegrees, cfg.UppercutDegrees
end

-- The smallest turn between two angles, in radians.
local function angleBetween(a: number, b: number): number
	local gap = (a - b) % (math.pi * 2)
	return if gap > math.pi then math.pi * 2 - gap else gap
end

-- How far a point at this distance and angle is from a sector of this radius and angular span, both
-- from the attacker. Zero means the point is inside it.
local function gapToSector(
	distance: number,
	angle: number,
	low: number,
	high: number,
	radius: number
): number
	if angle >= low and angle <= high then
		return math.max(distance - radius, 0)
	end
	local turn = math.min(angleBetween(angle, low), angleBetween(angle, high))
	-- The nearest point on the sector's straight edge.
	local along = distance * math.cos(turn)
	if along <= 0 then
		return distance
	end
	along = math.min(along, radius)
	return math.sqrt(distance * distance + along * along - 2 * distance * along * math.cos(turn))
end

--- Does this swing reach the target? Facing is a flat unit vector. Returns the answer and, when it's no,
--- why. Line of sight is checked separately by the service.
---
--- The target is its hurtbox: an upright capsule of TargetRadius, with no regard for accessories or effects.
--- The attack is three shapes together, and it connects when the hurtbox touches any of them:
--- - the swing's reach, a sector of Range over the arc from swingArc,
--- - a close sector of CloseRange over CloseDegrees either way, for someone at your side,
--- - a contact disc of OverlapRadius, centre to centre, for someone you're inside.
--- These overlap, so the reach falls away smoothly toward the back rather than at a cliff.
function Combat.inHitbox(
	cfg: PunchSettings,
	ax: number,
	ay: number,
	az: number,
	fx: number,
	fz: number,
	tx: number,
	ty: number,
	tz: number,
	side: string?
): (boolean, string?)
	if math.abs(ty - ay) > cfg.VerticalLimit then
		return false, "height"
	end
	local dx, dz = tx - ax, tz - az
	local distance = math.sqrt(dx * dx + dz * dz)
	if distance > cfg.Range + cfg.TargetRadius then
		return false, "range"
	end
	if distance <= cfg.OverlapRadius then
		return true, nil
	end
	local forward = dx * fx + dz * fz
	local right = dx * -fz + dz * fx
	local angle = math.atan2(right, forward)
	local low, high = Combat.swingArc(cfg, side)
	if
		gapToSector(distance, angle, math.rad(low), math.rad(high), cfg.Range) <= cfg.TargetRadius
	then
		return true, nil
	end
	local close = math.rad(cfg.CloseDegrees)
	if gapToSector(distance, angle, -close, close, cfg.CloseRange) <= cfg.TargetRadius then
		return true, nil
	end
	return false, "facing"
end

--- The way a landed punch throws its target, as a flat unit vector. Away from the attacker, except when
--- the two are so far inside each other (`PointBlankRadius`) that the offset between them is only noise:
--- then it's the way the punch was thrown, the attacker's facing `fx, fz`, so the shove is steady.
function Combat.punchAway(
	cfg: PunchSettings,
	dx: number,
	dz: number,
	fx: number,
	fz: number
): (number, number)
	local size = math.sqrt(dx * dx + dz * dz)
	if size <= math.max(cfg.PointBlankRadius or 0, 0.001) then
		return fx, fz
	end
	return dx / size, dz / size
end

--- The stretch of time a swing looks at for contact, on the server's clock, as (from, to). It starts
--- `GraceSeconds` before the active frames, so bodies that crossed just before the swing went live still
--- count, but never before the press was accepted: running past someone and then pressing is a miss.
--- `checkedTo` is how far an earlier look got, so each moment is looked at once and contact that happens
--- entirely between two server frames is still found. Nil when there's nothing new to look at.
function Combat.contactWindow(
	cfg: PunchSettings,
	acceptedAt: number,
	activeFrom: number,
	activeUntil: number,
	checkedTo: number?,
	now: number
): (number?, number?)
	if now < activeFrom then
		return nil, nil
	end
	local from = math.max(acceptedAt, activeFrom - (cfg.GraceSeconds or 0))
	if checkedTo then
		from = math.max(from, checkedTo)
	end
	local to = math.min(now, activeUntil)
	-- Nothing new: each moment is looked at once.
	if to < from or (checkedTo ~= nil and to <= from) then
		return nil, nil
	end
	return from, to
end

--- Moments from `from` to `to`, at most `step` apart, always ending exactly on `to`.
function Combat.sweepTimes(from: number, to: number, step: number): { number }
	local times = {}
	local span = to - from
	local count = math.max(math.ceil(span / math.max(step, 0.001) - 1e-6), 0)
	for index = 0, count do
		times[index + 1] = if count == 0 then to else from + span * index / count
	end
	return times
end

export type SweepSample = {
	ax: number,
	ay: number,
	az: number,
	tx: number,
	ty: number,
	tz: number,
}

--- The first moment in a swept look where the swing reaches the target, as an index into `samples`
--- (earliest first), or nil and the reason it missed at the latest moment. Each sample pairs where the
--- attacker was with where the target was then, so height and walls are judged at that contact. `sight`,
--- when given, is asked only about moments inside the hitbox, and a blocked one keeps looking.
function Combat.sweepReach(
	cfg: PunchSettings,
	samples: { SweepSample },
	fx: number,
	fz: number,
	side: string?,
	sight: ((index: number) -> boolean)?
): (number?, string?)
	local why: string? = nil
	local blocked = false
	for index, s in samples do
		local inside, reason =
			Combat.inHitbox(cfg, s.ax, s.ay, s.az, fx, fz, s.tx, s.ty, s.tz, side)
		if inside then
			if not sight or sight(index) then
				return index, nil
			end
			blocked = true
		else
			why = reason
		end
	end
	return nil, if blocked then "blocked" else why
end

--- The swing after this one: right hook, left hook, and round again. The launcher is its own button
--- now (the heavy kick), so the string is only ever the two hooks.
function Combat.nextSwing(side: string): string
	if side == "Right" then
		return "Left"
	end
	return "Right"
end

--- An attack skill's throw (R): outward speed ArcBase and lift Lift, both times `power` (1 unless a
--- move sets it), the outward speed also times the target's stagger like any hit. How fast the thrower
--- was going adds nothing. Returns outward speed, then lift.
--- `ceiling` is the hardest it may launch outward (the M1 family's, Config/CombatConfig.Punch.LaunchCeiling): the
--- lift is not held by it. Left out, there is none.
function Combat.uppercutArc(
	cfg: any,
	staggerMultiplier: number,
	power: number?,
	ceiling: number?
): (number, number)
	local scale = if power and power == power then math.max(power, 0) else 1
	local outward = cfg.ArcBase * staggerMultiplier * scale
	if type(ceiling) == "number" and ceiling == ceiling and ceiling >= 0 then
		outward = math.min(outward, ceiling)
	end
	return outward, cfg.Lift * scale
end

--- A hit on a fighter frozen in ice breaks it and throws them harder: `bonus` times the launch and the lift, but the
--- launch never above `ceiling` (the skills', Config/CombatConfig.Punch.SkillLaunchCeiling). A bonus under 1, or one
--- that is not a number, is no bonus.
function Combat.shatter(
	launch: number,
	lift: number,
	bonus: number,
	ceiling: number?
): (number, number)
	local times = if type(bonus) == "number" and bonus == bonus then math.max(bonus, 1) else 1
	local out = launch * times
	if type(ceiling) == "number" and ceiling == ceiling and ceiling >= 0 then
		out = math.min(out, math.max(ceiling, launch)) -- (it never makes a hit WEAKER than it was unfrozen)
	end
	return out, lift * times
end

--- The swing to throw now: the next in the order, or back to the first after a pause.
function Combat.comboSwing(
	cfg: PunchSettings,
	nextSide: string,
	now: number,
	lastPunch: number?
): string
	if lastPunch == nil or now - lastPunch >= cfg.ComboResetSeconds then
		return "Right"
	end
	return nextSide
end

--- FIRST TO LAND WINS (the owner, 2026-12-11: "first to land punch wins, cancells the other punch. only special
--- moves should have armored windup"; this replaced the trade of 2026-11-23, where two punches that met both landed).
--- Does a hit that landed on a fighter at `hitAt` cancel the attack they pressed at `pressedAt`? Yes if it came at or
--- after the press and the attack has not landed yet, in its windup or its active frames alike. An attack that has
--- already landed has won and goes on. An `armored` one (a heavy special with ArmoredWindup) is never cancelled by a hit.
function Combat.hitCancels(
	pressedAt: number?,
	hitAt: number?,
	landed: boolean?,
	armored: boolean?
): boolean
	if armored or landed or pressedAt == nil or hitAt == nil then
		return false
	end
	return hitAt >= pressedAt
end

--- Was this punch beaten to it? The rule above for an M1, a heavy punch or an attack skill's swing (none of them armoured),
--- behind the HitCancelsPunch setting.
function Combat.punchCancelled(
	cfg: PunchSettings,
	pressedAt: number?,
	lastHitAt: number?,
	landed: boolean?
): boolean
	return cfg.HitCancelsPunch and Combat.hitCancels(pressedAt, lastHitAt, landed, false)
end

--- Two swings that have each reached the other, both to be decided in the same server step: which lands? The one due
--- to strike first (`impactAt`, the press moved back by the thrower's ping, plus the windup) lands and cancels the
--- other. An exact tie lands neither: both are cancelled, so nobody wins on a name or on the order the server heard
--- them. ("a", "b" or "neither".)
function Combat.firstToLand(aImpactAt: number, bImpactAt: number): string
	if aImpactAt < bImpactAt then
		return "a"
	elseif bImpactAt < aImpactAt then
		return "b"
	end
	return "neither"
end

--- A swing's edge, for drawing it: a ring of points around someone at the origin facing
--- -Z. Each is the furthest a target's centre can be in that direction, found by asking
--- inHitbox itself, so a drawing can't disagree with what really hits.
function Combat.hitboxOutline(
	cfg: PunchSettings,
	segments: number,
	side: string?
): { { x: number, z: number } }
	local reach = cfg.Range + cfg.TargetRadius
	local outline = {}
	for index = 1, segments do
		local angle = (index - 1) / segments * math.pi * 2
		local dirX, dirZ = math.sin(angle), -math.cos(angle)
		local low, high = 0, reach
		for _ = 1, 14 do
			local middle = (low + high) / 2
			if Combat.inHitbox(cfg, 0, 0, 0, 0, -1, dirX * middle, 0, dirZ * middle, side) then
				low = middle
			else
				high = middle
			end
		end
		outline[index] = { x = dirX * low, z = dirZ * low }
	end
	return outline
end

--- The hitbox check for a punch pressed now, using where both will be when it lands, a
--- windup later, at their current speeds. For telling a player when to press. The server
--- still decides the real hit at that moment.
function Combat.inHitboxAtImpact(
	cfg: PunchSettings,
	windup: number,
	ax: number,
	ay: number,
	az: number,
	fx: number,
	fz: number,
	avx: number,
	avz: number,
	tx: number,
	ty: number,
	tz: number,
	tvx: number,
	tvz: number,
	side: string?
): (boolean, string?)
	return Combat.inHitbox(
		cfg,
		ax + avx * windup,
		ay,
		az + avz * windup,
		fx,
		fz,
		tx + tvx * windup,
		ty,
		tz + tvz * windup,
		side
	)
end

--- What a punch does to the one who threw it: a push, as flat x and z, and the share of
--- running speed to keep. A miss slows them. A hit stops them and pushes them back, away
--- from `awayX, awayZ`, the summed directions to everyone hit. `fx, fz` is their facing,
--- used when those directions cancel out.
function Combat.punchAftermath(
	cfg: PunchSettings,
	hits: number,
	awayX: number,
	awayZ: number,
	fx: number,
	fz: number
): (number, number, number)
	if hits <= 0 then
		return 0, 0, cfg.MissSpeedKeep
	end
	local size = math.sqrt(awayX * awayX + awayZ * awayZ)
	local dirX, dirZ = fx, fz
	if size > 0.001 then
		dirX, dirZ = awayX / size, awayZ / size
	end
	return -dirX * cfg.HitRecoilSpeed, -dirZ * cfg.HitRecoilSpeed, cfg.HitSpeedKeep
end

--- May a punch start now? The small tolerance forgives honest inputs arriving
--- bunched up by a network hiccup; it can't make punches faster over time. `extra` is any recovery
--- on top of the cooldown, which is what a whiffed swing owes.
function Combat.cooldownReady(
	cfg: PunchSettings,
	now: number,
	lastPunch: number?,
	extra: number?
): boolean
	if lastPunch == nil then
		return true
	end
	return now - lastPunch >= cfg.Cooldown + (extra or 0) - cfg.CooldownTolerance
end

--- Is a press this early worth remembering? Only one that's just ahead of the swing being ready.
function Combat.pressBuffers(cfg: PunchSettings, now: number, readyAt: number): boolean
	return readyAt - now <= (cfg.BufferSeconds or 0)
end

--- Is a remembered press still fresh enough to throw? It dies quickly, so a swing never comes out
--- after the player stopped asking for one.
function Combat.bufferLive(cfg: PunchSettings, now: number, pressedAt: number?): boolean
	return pressedAt ~= nil and now - pressedAt <= (cfg.BufferSeconds or 0)
end

export type Bucket = { tokens: number, at: number }

--- A token bucket for rate limiting. Holds at most one second's worth of requests.
function Combat.takeToken(bucket: Bucket, now: number, perSecond: number): boolean
	local elapsed = math.max(now - bucket.at, 0)
	bucket.tokens = math.min(bucket.tokens + elapsed * perSecond, perSecond)
	bucket.at = now
	if bucket.tokens < 1 then
		return false
	end
	bucket.tokens -= 1
	return true
end

--- How fast two characters are approaching each other along the line between them.
--- Positive means getting closer; zero or below means they're apart or separating.
function Combat.closingSpeed(
	ax: number,
	az: number,
	avx: number,
	avz: number,
	bx: number,
	bz: number,
	bvx: number,
	bvz: number
): number
	local dx, dz = bx - ax, bz - az
	local distance = math.sqrt(dx * dx + dz * dz)
	if distance < 0.001 then
		return 0
	end
	return ((avx - bvx) * dx + (avz - bvz) * dz) / distance
end

export type BumpSettings = {
	BumpBasePush: number,
	BumpPushPerSpeed: number,
	BumpDashSpeed: number,
	BumpDashPerSpeed: number,
	BumpMaxPush: number,
	BumpSpeedKeep: number,
	BumpDashSpeedKeep: number,
	BumpStaggerShare: number,
	BumpStaggerFullPush: number,
}

export type BumpOutcome = {
	knockA: number,
	knockB: number,
	staggerA: number,
	staggerB: number,
	keepA: number, -- share of running speed A keeps
	keepB: number,
}

-- What one side takes from the other running into it at `speed`: a small shove (BumpBasePush plus
-- BumpPushPerSpeed a stud/s), unless the other was dashing (BumpDashSpeed or faster), which is a real
-- hit (BumpDashPerSpeed a stud/s, up to BumpMaxPush) that also costs more running speed.
local function bumpTaken(
	cfg: BumpSettings,
	staggerCfg: StaggerSettings,
	speed: number
): (number, number, number)
	local dashed = speed >= cfg.BumpDashSpeed
	local knock = if dashed
		then math.min(speed * cfg.BumpDashPerSpeed, cfg.BumpMaxPush)
		else cfg.BumpBasePush + speed * cfg.BumpPushPerSpeed
	local stagger = staggerCfg.PerHit
		* cfg.BumpStaggerShare
		* math.min(knock / cfg.BumpStaggerFullPush, 3)
	return knock,
		math.floor(stagger * 10 + 0.5) / 10,
		if dashed then cfg.BumpDashSpeedKeep else cfg.BumpSpeedKeep
end

--- Two fighters run into each other. Both are bumped back, each by how fast the OTHER was going: walk
--- into someone standing and you bounce off them a little while they're barely moved, and the faster
--- you go, the harder they're shoved. An ordinary run is a small shove; a dash into someone throws them.
--- `closing` and `propelSpeed` are no longer used and are kept so callers don't change.
function Combat.bumpOutcome(
	cfg: BumpSettings,
	staggerCfg: StaggerSettings,
	_propelSpeed: number,
	_closing: number,
	avx: number,
	avz: number,
	bvx: number,
	bvz: number
): BumpOutcome
	local speedA = math.sqrt(avx * avx + avz * avz)
	local speedB = math.sqrt(bvx * bvx + bvz * bvz)
	local knockA, staggerA, keepA = bumpTaken(cfg, staggerCfg, speedB)
	local knockB, staggerB, keepB = bumpTaken(cfg, staggerCfg, speedA)
	return {
		knockA = knockA,
		knockB = knockB,
		staggerA = staggerA,
		staggerB = staggerB,
		keepA = keepA,
		keepB = keepB,
	}
end

--- The line of a collision, as a unit vector: the way A was travelling relative to B. A
--- recoils back along it and B is pushed forward along it. Their positions only decide it
--- if neither is moving, because two fast runners can already have overlapped or passed
--- by the time a bump is noticed, which would throw them the wrong way.
function Combat.bumpDirection(
	ax: number,
	az: number,
	avx: number,
	avz: number,
	bx: number,
	bz: number,
	bvx: number,
	bvz: number
): (number, number)
	local x, z = avx - bvx, avz - bvz
	local size = math.sqrt(x * x + z * z)
	if size < 0.001 then
		x, z = bx - ax, bz - az
		size = math.sqrt(x * x + z * z)
	end
	if size < 0.001 then
		return 1, 0
	end
	return x / size, z / size
end

export type BumpContactSettings = {
	BumpDistance: number,
	BumpMinClosingSpeed: number,
	BumpPairCooldown: number,
	BumpReleaseMargin: number,
	BumpMaxSweep: number,
}

--- What the server remembers about one pair between bump checks.
export type BumpPair = {
	prevX: number?, -- the flat offset from A to B at the last check
	prevZ: number?,
	inContact: boolean,
	lastBump: number?,
}

function Combat.newBumpPair(): BumpPair
	return { prevX = nil, prevZ = nil, inContact = false, lastBump = nil }
end

-- The nearest the line from p to q passes to the origin.
local function nearestOnSegment(px: number, pz: number, qx: number, qz: number): number
	local sx, sz = qx - px, qz - pz
	local length = sx * sx + sz * sz
	local t = if length > 1e-9 then math.clamp(-(px * sx + pz * sz) / length, 0, 1) else 0
	local x, z = px + sx * t, pz + sz * t
	return math.sqrt(x * x + z * z)
end

--- One bump check for a pair. `dx, dz` is the flat offset from A to B now, `rvx, rvz` A's velocity minus
--- B's, as the server measured them. Returns the pair's new state and, if a bump starts now, how hard
--- they closed on each other (nil otherwise).
---
--- A bump is coming into contact, once: continuous contact never bumps again, and only separating past
--- `BumpDistance + BumpReleaseMargin` ends it. Contact that happened entirely between two checks (a fast
--- crossing) counts too. How hard they closed is judged along the line they approached on, the offset at
--- the previous check, because by the moment of overlap the centres can coincide or already be past each
--- other. One moving fighter is enough; matching speeds side by side, or idling inside each other, never
--- bump. A pair bumps at most once per `BumpPairCooldown`.
function Combat.stepBumpPair(
	cfg: BumpContactSettings,
	pair: BumpPair,
	dx: number,
	dz: number,
	rvx: number,
	rvz: number,
	now: number
): (BumpPair, number?)
	local distance = math.sqrt(dx * dx + dz * dz)
	local inside = distance <= cfg.BumpDistance
	local px, pz = pair.prevX, pair.prevZ
	local nextPair: BumpPair = {
		prevX = dx,
		prevZ = dz,
		inContact = pair.inContact,
		lastBump = pair.lastBump,
	}
	if pair.inContact then
		if distance > cfg.BumpDistance + cfg.BumpReleaseMargin then
			nextPair.inContact = false
		end
		return nextPair, nil
	end
	-- A jump between checks bigger than any running or knockback can make is a teleport (a respawn, a
	-- reset), not a pass through each other.
	if px ~= nil and pz ~= nil then
		local sx, sz = dx - px, dz - pz
		if math.sqrt(sx * sx + sz * sz) > cfg.BumpMaxSweep then
			px, pz = nil, nil
		end
	end
	local crossed = false
	if not inside and px ~= nil and pz ~= nil then
		crossed = nearestOnSegment(px, pz, dx, dz) <= cfg.BumpDistance
	end
	if not inside and not crossed then
		return nextPair, nil
	end
	nextPair.inContact = inside
	-- With nothing to compare against (a pair just seen for the first time), it isn't a run into anyone.
	if px == nil or pz == nil then
		return nextPair, nil
	end
	local lineX, lineZ = px, pz
	local lineSize = math.sqrt(lineX * lineX + lineZ * lineZ)
	if lineSize < 0.001 then
		lineX, lineZ, lineSize = dx, dz, distance
	end
	local closing = if lineSize < 0.001
		then math.sqrt(rvx * rvx + rvz * rvz)
		else (rvx * lineX + rvz * lineZ) / lineSize
	if closing < cfg.BumpMinClosingSpeed then
		return nextPair, nil
	end
	if pair.lastBump ~= nil and now - pair.lastBump < cfg.BumpPairCooldown then
		return nextPair, nil
	end
	nextPair.lastBump = now
	return nextPair, closing
end

--- What to do with a bump that has qualified, given the punches between the same two fighters. A punch
--- that lands on this pair is the whole impact, so the bump is dropped; while one is still being decided
--- the bump waits; a punch that misses leaves the bump to happen. It only ever concerns this one pair.
--- `pending` is whether either of the two is mid-swing, `hitSince` whether a punch between them landed
--- close enough to this bump to be the same impact, and `held` whether the bump is still inside its short
--- hold (`BumpHoldSeconds`), the moment a press made just before contact needs to reach the server.
function Combat.bumpPriority(pending: boolean, hitSince: boolean, held: boolean?): string
	if hitSince then
		return "drop"
	elseif pending or held then
		return "wait"
	end
	return "bump"
end

return Combat
