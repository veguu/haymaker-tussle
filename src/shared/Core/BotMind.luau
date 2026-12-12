--!strict
-- BotMind - what a round's fill bot decides, as plain maths with no Roblox instances (design/bots/ai-rework-plan.md,
-- sections 3 to 9). BotService gives it what the bot can see; it gives back a stick, and at most one action. The
-- trainers and the 1v1 test bot keep Core/BotBrain.
--
-- The idea in one line: a hit sends its target away from the puncher, so a bot fights for the spot on the
-- centre side of its target, where its hit throws the target toward the nearest edge, and keeps itself on the
-- centre side of whoever threatens it.
--
-- It sees only what a person could: positions `Settings.TrackingLag` old (the caller passes them), a swing
-- only once it shows, nothing of anyone's keys. All of its numbers are one row, `Config/BotStyles.Level`, moved
-- together (the owner, 2026-12-11: "all bots should be same level", "just as good as a regular player. not like a
-- tryhard tho", "but enough for a challenge").

local BotMind = {}

export type Settings = {
	ReactionSeconds: number, -- from seeing something to acting on it
	PressDelayMin: number, -- a person's gap between deciding and the press, at least
	PressDelayMax: number, -- and at most
	MisjudgeStuds: number, -- how far long a swing may guess its reach
	Standoff: number, -- how far behind the target (on its centre side) the angle spot is
	AngleWithin: number, -- a target this far or nearer from its edge is worth taking the angle on
	EdgeMargin: number, -- it keeps this far from the edge, unless tension lets it closer
	TensionPerSecond: number, -- how fast doing nothing makes it bolder
	TensionMax: number,
	TensionEdgeShare: number, -- at full tension the edge margin shrinks by this share
	SwitchMargin: number, -- a new target must score this much better than the current one
	CrowdCost: number, -- each other bot already on a fighter lowers its score by this share
	GrudgeSeconds: number,
	SecondBestChance: number, -- how often it takes the second-best target on purpose (not a tryhard)
	RunInDistance: number, -- inside this it stops curving and runs straight through for the hit
	EscapeWithin: number, -- a threat this close can throw it off if its runway is short
	DashChance: number, -- how often it uses a ready dash when a play wants one
	SlowDecay: number, -- KnockbackDecay: how a slide fades on the floor (for its throw estimates)
	StopDecel: number, -- Movement.ReverseDeceleration: how fast holding back stops a run
	DashReach: number, -- about how far a dash carries (PropelSpeed x PropelSeconds and its coast)
	NoticeDistance: number, -- a target nearer than this is "in view" for the reaction time
	PunchLead: number, -- how far ahead it judges reach: about the punch's windup
	CloseTurnDistance: number, -- nearer than this and not facing them, it brakes to turn instead of circling
	TrackingLag: number,
	BlockChance: number, -- share of approaches it blocks (the plan's "1 in 3")
	CounterChance: number, -- share it also counters (the plan's "about 1 in 8"); inside BlockChance
	GuardDistance: number, -- an attacker this near, facing it and closing, is an approach
	GuardHoldSeconds: number, -- the longest it holds one guard
	GuardLowShare: number, -- below this share of its guard left, it stops blocking
	SpecialEvery: number, -- the least seconds between its skills
	SpecialChance: number, -- share of decisions with a skill chance that take it
	SkillFacing: number, -- it must face the target this squarely (dot of facing and the way to them)
	AttackReach: number, -- its attack skill only on a target this near (the Boxer's Barrage lane is 12)
	MobilityMin: number, -- its mobility skill only on a target this far ...
	MobilityMax: number, -- ... to this far (the Boxer's Gut Punch run is 37 at most)
	JumpEvery: number, -- the least seconds between its jumps
	JumpChance: number, -- share of decisions with a slam chance that take it
	SlamAfter: number, -- seconds into its jump before it dives
	SlamReachMin: number, -- a slam's target is this far away at least
	SlamReachMax: number, -- and at most (Slam.JumpDistance is 37)
	SlamCrowdRadius: number, -- fighters this near each other count as bunched (Slam.Medium.Radius) -- how old the positions it is given are; it reads motion, so it leads a target by this too
}

export type View = {
	id: string,
	x: number,
	z: number,
	vx: number,
	vz: number,
	facingX: number,
	facingZ: number,
	stunned: boolean,
	knocked: boolean,
	lockedBy: string?, -- held in someone's string
	swinging: boolean, -- a swing in its windup, visible
	crowd: number, -- how many bots are on this fighter now
	blocking: boolean?, -- its guard is up (seen)
}

export type Arena = { cx: number, cz: number, semiX: number, semiZ: number }

export type Memory = {
	target: string?,
	targetSince: number,
	tension: number,
	lastActive: number, -- last landed or taken hit
	grudge: string?,
	grudgeAt: number,
	seenSince: { [string]: number }, -- when each fighter first came into reach
	pressAt: number?, -- a decided press waiting for its human delay
	slip: number, -- a fresh random each decision, 0 to 1
	guardFor: string?, -- the fighter coming at it that its guard decision is about
	guardRoll: number?, -- that approach's one roll: block it, counter it, or neither
	guardSince: number?,
	countered: boolean?, -- its one counter for this approach is spent
	jumpedAt: number?, -- its last jump
	specialAt: number?, -- its last skill
	slamAimX: number?, -- where that jump means to slam
	slamAimZ: number?,
}

export type Me = {
	view: View,
	speed: number,
	canSwing: boolean, -- no swing in progress, not resting, not stunned
	nextIsFinisher: boolean,
	dashReady: boolean,
	hitstunOver: boolean,
	guardShare: number?, -- how much of its guard is left, 0 to 1 (full if left out)
	airborne: boolean?, -- off the floor on a jump of its own
	jumpReady: boolean?, -- on the floor and free to jump
	attackReady: boolean?, -- its kit's attack skill is off cooldown
	mobilityReady: boolean?, -- its kit's mobility skill is off cooldown
}

export type Decision = {
	mode: string, -- "hunt" | "strike" | "escape" | "recover" | "idle"
	target: string?,
	stickX: number,
	stickZ: number,
	punch: boolean,
	dash: boolean,
	block: boolean, -- hold the guard up (F)
	counter: boolean, -- press the counter (M1 while blocking)
	jump: boolean,
	special: string?, -- "attack" or "mobility": its kit's skill, aimed at (aimX, aimZ)
	slam: boolean, -- dive onto (aimX, aimZ)
	aimX: number,
	aimZ: number,
	note: string, -- for the debug label
}

function BotMind.newMemory(now: number): Memory
	return {
		target = nil,
		targetSince = now,
		tension = 0,
		lastActive = now,
		grudge = nil,
		grudgeAt = -math.huge,
		seenSince = {},
		pressAt = nil,
		slip = 0.5,
	}
end

--- The oval's outward direction at a point (its normal), and how far the point is from the edge along it,
--- near enough. At the very centre, +X.
function BotMind.outward(arena: Arena, x: number, z: number): (number, number, number)
	local dx, dz = x - arena.cx, z - arena.cz
	local a, b = arena.semiX, arena.semiZ
	local gx, gz = dx / (a * a), dz / (b * b)
	local g = math.sqrt(gx * gx + gz * gz)
	local f = math.sqrt((dx / a) ^ 2 + (dz / b) ^ 2)
	if g < 1e-9 or f < 1e-9 then
		return 1, 0, math.min(a, b)
	end
	return gx / g, gz / g, (1 - f) * f / g
end

--- How far from (x, z) along (dirX, dirZ) the oval's edge is: the distance a body sent that way can slide before
--- it is off the floor. 0 if it is already off.
function BotMind.runway(arena: Arena, x: number, z: number, dirX: number, dirZ: number): number
	local len = math.sqrt(dirX * dirX + dirZ * dirZ)
	if len < 1e-9 then
		return 0
	end
	dirX, dirZ = dirX / len, dirZ / len
	local px, pz = (x - arena.cx) / arena.semiX, (z - arena.cz) / arena.semiZ
	local qx, qz = dirX / arena.semiX, dirZ / arena.semiZ
	local A = qx * qx + qz * qz
	local B = 2 * (px * qx + pz * qz)
	local Cc = px * px + pz * pz - 1
	if Cc > 0 then
		return 0
	end
	local disc = B * B - 4 * A * Cc
	return math.max((-B + math.sqrt(math.max(disc, 0))) / (2 * A), 0)
end

--- How far a knock of `launch` studs/s slides a body that does nothing (v squared over twice the decay).
function BotMind.slide(cfg: Settings, launch: number): number
	return launch * launch / (2 * cfg.SlowDecay)
end

-- The furthest it could throw a target right now: its finisher if the string is there, or a running hit.
local function bestThrow(cfg: Settings, rules: any, me: Me): number
	local throw = 0
	if me.nextIsFinisher then
		throw = BotMind.slide(cfg, rules.FinisherLaunch)
	end
	-- a run-in at full speed: the momentum punch
	local run = math.max(me.speed, rules.MomentumSpeed)
	local momentum =
		math.min(rules.MomentumLaunchBase + rules.MomentumLaunchPerSpeed * run, rules.LaunchCeiling)
	return math.max(throw, BotMind.slide(cfg, momentum))
end

--- How good a target `other` is for this bot now, 0 and up. Kill chance first (its runway along the line the bot
--- would hit it from, against the throw the bot has), then nearness, opportunity, a grudge, less for a crowd.
function BotMind.score(
	cfg: Settings,
	rules: any,
	arena: Arena,
	me: Me,
	other: View,
	memory: Memory,
	now: number
): number
	local dx, dz = other.x - me.view.x, other.z - me.view.z
	local distance = math.sqrt(dx * dx + dz * dz)
	-- the line it would be hit along once the bot has its angle: out along its own normal
	local _, _, fromEdge = BotMind.outward(arena, other.x, other.z)
	local throw = bestThrow(cfg, rules, me)
	local kill = math.clamp(1 - (fromEdge - throw) / 80, 0, 1)
	local near = 1 / (1 + distance / 30)
	local opening = if other.knocked or other.stunned or other.swinging then 0.25 else 0
	-- someone coming at it gets its attention: it turns and fights rather than chasing a back
	local closing = if distance > 1e-6
		then -((other.vx - me.view.vx) * dx + (other.vz - me.view.vz) * dz) / distance
		else 0
	local coming = if closing > 10 and distance < 40 then 0.35 else 0
	local grudge = if memory.grudge == other.id
			and now - memory.grudgeAt < cfg.GrudgeSeconds
		then 0.2
		else 0
	local crowdShare = math.max(1 - cfg.CrowdCost * other.crowd, 0.15)
	return (0.9 * kill + near + opening + grudge + coming) * crowdShare
end

--- How far a dash could carry it before the edge. A dash goes along the way it is already travelling (it only
--- takes the stick's way from a standstill: Momentum.tryPropel), so that is the way measured; a stick that points
--- elsewhere than the travel gives no room at all, since the dash would not go where it wants.
function BotMind.dashRunway(arena: Arena, view: View, stickX: number, stickZ: number): number
	local speed = math.sqrt(view.vx * view.vx + view.vz * view.vz)
	if speed <= 1 then
		return BotMind.runway(arena, view.x, view.z, stickX, stickZ)
	end
	local len = math.sqrt(stickX * stickX + stickZ * stickZ)
	if len < 1e-6 or (view.vx * stickX + view.vz * stickZ) / (speed * len) < 0.85 then
		return 0
	end
	return BotMind.runway(arena, view.x, view.z, view.vx, view.vz)
end

--- How far it slides before it can stop from `speed` with the stick held back.
function BotMind.stopping(cfg: Settings, speed: number): number
	return speed * speed / (2 * math.max(cfg.StopDecel, 1))
end

--- Never run itself off: when the way it is travelling (or the way its stick points) reaches the edge sooner
--- than it could stop plus its margin, the stick turns in. A person does the same without thinking.
function BotMind.keepOn(cfg: Settings, arena: Arena, view: View, margin: number, decision: Decision)
	local onx, onz, myEdge = BotMind.outward(arena, view.x, view.z)
	local speed = math.sqrt(view.vx * view.vx + view.vz * view.vz)
	local need = BotMind.stopping(cfg, speed) + margin
	local travelRunway = if speed > 1
		then BotMind.runway(arena, view.x, view.z, view.vx, view.vz)
		else math.huge
	local stickRunway = BotMind.runway(arena, view.x, view.z, decision.stickX, decision.stickZ)
	if travelRunway >= need and (stickRunway >= margin or myEdge >= margin) then
		return
	end
	-- keep what of the stick runs along the edge, add a pull inward that grows the closer it is
	local outward = decision.stickX * onx + decision.stickZ * onz
	local alongX, alongZ = decision.stickX - onx * outward, decision.stickZ - onz * outward
	local pull = math.clamp(1 - math.min(travelRunway, myEdge + margin) / math.max(need, 1), 0.4, 1)
	local x, z = alongX * (1 - pull) - onx * pull, alongZ * (1 - pull) - onz * pull
	local len = math.sqrt(x * x + z * z)
	if len > 1e-6 then
		decision.stickX, decision.stickZ = x / len, z / len
	else
		decision.stickX, decision.stickZ = -onx, -onz
	end
	decision.dash = false
end

local function unit(x: number, z: number): (number, number)
	local len = math.sqrt(x * x + z * z)
	if len < 1e-6 then
		return 0, 0
	end
	return x / len, z / len
end

--- One decision. `me` is the bot, `others` everyone else still in the round as it sees them, `rules` the punch
--- settings (Config/CombatConfig.Punch: FinisherLaunch, MomentumSpeed, MomentumLaunchBase/PerSpeed,
--- LaunchCeiling) and `hitbox` the punch hitbox check, given by the caller so this module stays pure:
--- `hitbox(fromX, fromZ, faceX, faceZ, atX, atZ, extraReach) -> boolean`.
local function decideMoves(
	cfg: Settings,
	rules: any,
	arena: Arena,
	me: Me,
	others: { View },
	memory: Memory,
	now: number,
	hitbox: (number, number, number, number, number, number, number) -> boolean
): Decision
	local view = me.view
	local decision: Decision = {
		mode = "idle",
		target = nil,
		stickX = 0,
		stickZ = 0,
		punch = false,
		dash = false,
		block = false,
		counter = false,
		jump = false,
		slam = false,
		aimX = 0,
		aimZ = 0,
		note = "",
	}
	-- tension: doing nothing makes it bolder
	memory.tension = math.min((now - memory.lastActive) * cfg.TensionPerSecond, cfg.TensionMax)
	local boldness = memory.tension / math.max(cfg.TensionMax, 1e-6)
	local margin = cfg.EdgeMargin * (1 - cfg.TensionEdgeShare * boldness)
	local onx, onz, myEdge = BotMind.outward(arena, view.x, view.z)

	-- RECOVER: knocked, fight the throw: against it once the hitstun lets go, toward the middle
	if view.knocked then
		decision.mode = "recover"
		if me.hitstunOver then
			local ax, az = unit(-view.vx, -view.vz)
			local mx, mz = unit(arena.cx - view.x, arena.cz - view.z)
			decision.stickX, decision.stickZ = unit(ax + mx, az + mz)
		end
		decision.note = "recover"
		return decision
	end

	-- ESCAPE: a threat close by could throw it off from here
	local threat: View? = nil
	local threatDistance = math.huge
	for _, other in others do
		local d = math.sqrt((other.x - view.x) ^ 2 + (other.z - view.z) ^ 2)
		if
			d < cfg.EscapeWithin
			and d < threatDistance
			and not other.stunned
			and not other.knocked
		then
			threat, threatDistance = other, d
		end
	end
	if threat and myEdge < BotMind.slide(cfg, rules.FinisherLaunch) + margin then
		local tx, tz = unit(view.x - threat.x, view.z - threat.z)
		local runway = BotMind.runway(arena, view.x, view.z, tx, tz)
		if runway < BotMind.slide(cfg, rules.FinisherLaunch) and boldness < 0.8 then
			-- get round to the threat's centre side: a hit from there throws it inward
			local tnx, tnz = BotMind.outward(arena, threat.x, threat.z)
			local sx, sz = threat.x - tnx * cfg.Standoff, threat.z - tnz * cfg.Standoff
			decision.mode = "escape"
			decision.target = threat.id
			decision.stickX, decision.stickZ = unit(sx - view.x, sz - view.z)
			decision.dash = me.dashReady
				and threat.swinging
				and memory.slip < cfg.DashChance
				and BotMind.dashRunway(arena, view, decision.stickX, decision.stickZ)
					> cfg.DashReach + margin
			BotMind.keepOn(cfg, arena, view, margin, decision)
			decision.note = `escape from {threat.id}, runway {math.floor(runway)}`
			-- it still swings at a threat in reach
			if
				me.canSwing
				and hitbox(view.x, view.z, view.facingX, view.facingZ, threat.x, threat.z, 0)
			then
				decision.punch = true
			end
			return decision
		end
	end

	-- HUNT: the best target, kept unless another is clearly better; now and then the second best
	local best, second, bestScore, secondScore = nil :: View?, nil :: View?, -1, -1
	local current: View? = nil
	local currentScore = -1
	for _, other in others do
		local s = BotMind.score(cfg, rules, arena, me, other, memory, now)
		if other.id == memory.target then
			current, currentScore = other, s
		end
		if s > bestScore then
			second, secondScore = best, bestScore
			best, bestScore = other, s
		elseif s > secondScore then
			second, secondScore = other, s
		end
	end
	local pick = best
	if second and memory.slip < cfg.SecondBestChance and secondScore > bestScore * 0.75 then
		pick = second
	end
	if
		current
		and pick
		and current ~= pick
		and currentScore * (1 + cfg.SwitchMargin) >= bestScore
	then
		pick = current
	end
	if not pick then
		-- nobody: back from the edge, else stand
		if myEdge < margin then
			decision.stickX, decision.stickZ = -onx, -onz
		end
		return decision
	end
	if pick.id ~= memory.target then
		memory.target = pick.id
		memory.targetSince = now
	end
	decision.target = pick.id
	decision.mode = "hunt"

	local dx, dz = pick.x - view.x, pick.z - view.z
	local distance = math.sqrt(dx * dx + dz * dz)
	local tnx, tnz, targetEdge = BotMind.outward(arena, pick.x, pick.z)

	-- the string: aim the hits that are left along the target's way to the edge (the lock carries it in front)
	if pick.lockedBy == view.id then
		decision.mode = "strike"
		decision.stickX, decision.stickZ = tnx * 0.35, tnz * 0.35
		decision.note = `string on {pick.id}, aiming out`
	else
		-- the angle: a target near enough an edge is approached from its centre side
		-- it heads for where the target will be (it reads motion), not where it was seen
		local ahead = math.clamp(distance / math.max(me.speed, 30), 0, 0.8) + cfg.TrackingLag
		local sx, sz = pick.x + pick.vx * ahead, pick.z + pick.vz * ahead
		local side = (view.x - pick.x) * tnx + (view.z - pick.z) * tnz -- >0: the bot is on the outer side
		if
			targetEdge < cfg.AngleWithin
			and side > -cfg.Standoff * 0.5
			and distance > cfg.RunInDistance
		then
			sx, sz = pick.x - tnx * cfg.Standoff, pick.z - tnz * cfg.Standoff
			decision.note = `angle on {pick.id}, {math.floor(targetEdge)} from the edge`
		else
			decision.mode = "strike"
			decision.note = `run in on {pick.id}`
		end
		decision.stickX, decision.stickZ = unit(sx - view.x, sz - view.z)
		-- a dash closes a long gap, never toward an edge it could not stop before
		if
			distance > 25
			and distance < 60
			and me.dashReady
			and memory.slip < cfg.DashChance
			and BotMind.dashRunway(arena, view, decision.stickX, decision.stickZ)
				> cfg.DashReach + margin
		then
			decision.dash = true
		end
		-- too close to turn onto them at speed (it would only circle them): it brakes, then turns to face them
		local fx, fz = unit(dx, dz)
		if distance < cfg.CloseTurnDistance and view.facingX * fx + view.facingZ * fz < 0.6 then
			if me.speed > 15 then
				decision.stickX, decision.stickZ = unit(-view.vx, -view.vz)
			else
				decision.stickX, decision.stickZ = fx, fz
			end
			decision.dash = false
			decision.note ..= ", braking to face"
		end
	end

	BotMind.keepOn(cfg, arena, view, margin, decision)

	-- the punch. A person presses for where the two of them WILL be when the fist arrives (the windup ahead), not
	-- where they are. Its reaction time counts from when it chose this target: a person tracks a fighter they are
	-- watching continuously, and reacts late only to something new.
	local lead = cfg.PunchLead
	local inReach = hitbox(
		view.x + view.vx * lead,
		view.z + view.vz * lead,
		view.facingX,
		view.facingZ,
		pick.x + pick.vx * (lead + cfg.TrackingLag),
		pick.z + pick.vz * (lead + cfg.TrackingLag),
		cfg.MisjudgeStuds * memory.slip
	)
	-- and it hits whoever else walks into its reach: a person does not let a free hit go by. It must have had them
	-- in view (nearer than NoticeDistance) for its reaction time, like any new thing.
	local aware = now - memory.targetSince
	for _, other in others do
		local gap = math.sqrt((other.x - view.x) ^ 2 + (other.z - view.z) ^ 2)
		if gap > cfg.NoticeDistance then
			memory.seenSince[other.id] = nil
		elseif not memory.seenSince[other.id] then
			memory.seenSince[other.id] = now
		end
	end
	if not inReach and me.canSwing then
		for _, other in others do
			local since = memory.seenSince[other.id]
			if
				other.id ~= pick.id
				and since ~= nil
				and now - since >= cfg.ReactionSeconds
				and not other.knocked
				and hitbox(
					view.x + view.vx * lead,
					view.z + view.vz * lead,
					view.facingX,
					view.facingZ,
					other.x + other.vx * (lead + cfg.TrackingLag),
					other.z + other.vz * (lead + cfg.TrackingLag),
					0
				)
			then
				inReach = true
				aware = math.huge
				break
			end
		end
	end
	if not inReach then
		memory.pressAt = nil
	elseif me.canSwing and aware >= cfg.ReactionSeconds then
		-- the decided press goes out after a person's small, uneven delay (folded into the lead when it is short)
		if not memory.pressAt then
			memory.pressAt = now
				+ cfg.PressDelayMin
				+ (cfg.PressDelayMax - cfg.PressDelayMin) * memory.slip
		end
		if now >= (memory.pressAt :: number) - cfg.PressDelayMax then
			decision.punch = true
			memory.pressAt = nil
		end
	end
	return decision
end

--- THE GUARD (plan section 4.5). A person cannot react to a 0.08 s windup, so a guard is a read of someone coming
--- at them: each approach (a fighter within GuardDistance, facing it, closing or already swinging) gets one roll.
--- About BlockChance of them it holds a block from its reaction time on, for at most GuardHoldSeconds; about
--- CounterChance it also tries the counter when it sees the swing (late, through its own lag: a real read that a
--- feint or a pause baits, and a whiff leaves it open). Never with a low guard, never while thrown, and it does not
--- swing while blocking.
local function guard(
	cfg: Settings,
	me: Me,
	others: { View },
	memory: Memory,
	now: number,
	decision: Decision
)
	local view = me.view
	if view.knocked or (me.guardShare or 1) < cfg.GuardLowShare then
		memory.guardFor = nil
		return
	end
	local incoming: View? = nil
	local nearest = math.huge
	for _, other in others do
		if not other.stunned and not other.knocked then
			local dx, dz = view.x - other.x, view.z - other.z
			local d = math.sqrt(dx * dx + dz * dz)
			if d < cfg.GuardDistance and d < nearest and d > 1e-6 then
				local facing = (other.facingX * dx + other.facingZ * dz) / d
				local closing = (other.vx * dx + other.vz * dz) / d
					- (view.vx * dx + view.vz * dz) / d
				if facing > 0.7 and (other.swinging or closing > 5) then
					incoming, nearest = other, d
				end
			end
		end
	end
	if not incoming then
		memory.guardFor = nil
		return
	end
	if memory.guardFor ~= incoming.id then
		memory.guardFor = incoming.id
		memory.guardRoll = memory.slip
		memory.guardSince = now
		memory.countered = false
	end
	local roll = memory.guardRoll or 1
	local since = now - (memory.guardSince or now)
	if roll >= cfg.BlockChance or since < cfg.ReactionSeconds or since > cfg.GuardHoldSeconds then
		return
	end
	decision.block = true
	decision.punch = false
	decision.dash = false
	decision.note ..= `, guard up for {incoming.id}`
	if roll < cfg.CounterChance and incoming.swinging and not memory.countered then
		decision.counter = true
		memory.countered = true
	end
end

--- THE JUMP AND THE SLAM (plan section 4.3, the owner: "include slams and jumps"). A slam stuns, it sends nobody: so
--- a bot jumps only to slam onto two or more fighters bunched together, or onto one blocking near the edge (a heavy
--- slam's centre breaks a guard), from SlamReachMin to SlamReachMax studs away, never more than once every
--- JumpEvery seconds and never to a landing near the edge. In the air it dives after SlamAfter seconds, at where
--- the target is going. No hopping for nothing: that is the tryhard the owner does not want.
local function jumpAndSlam(
	cfg: Settings,
	arena: Arena,
	me: Me,
	others: { View },
	memory: Memory,
	now: number,
	decision: Decision
)
	local view = me.view
	if me.airborne then
		if memory.slamAimX and now - (memory.jumpedAt or now) >= cfg.SlamAfter then
			decision.slam = true
			decision.aimX, decision.aimZ = memory.slamAimX :: number, memory.slamAimZ :: number
			decision.note ..= ", slam"
			memory.slamAimX, memory.slamAimZ = nil, nil
		end
		return
	end
	memory.slamAimX, memory.slamAimZ = nil, nil
	if
		not me.jumpReady
		or view.knocked
		or decision.block
		or now - (memory.jumpedAt or -math.huge) < cfg.JumpEvery
		or memory.slip >= cfg.JumpChance
	then
		return
	end
	local lead = cfg.SlamAfter + cfg.TrackingLag + 0.4 -- the jump, the dive and its own lag
	for _, other in others do
		if not other.knocked then
			local x, z = other.x + other.vx * lead, other.z + other.vz * lead
			local d = math.sqrt((x - view.x) ^ 2 + (z - view.z) ^ 2)
			local _, _, edge = BotMind.outward(arena, x, z)
			if d >= cfg.SlamReachMin and d <= cfg.SlamReachMax and edge >= cfg.EdgeMargin then
				local bunched = 0
				for _, near in others do
					if
						not near.knocked
						and math.sqrt((near.x - other.x) ^ 2 + (near.z - other.z) ^ 2)
							<= cfg.SlamCrowdRadius
					then
						bunched += 1
					end
				end
				if bunched >= 2 or (other.blocking and edge < cfg.AngleWithin * 0.5) then
					decision.jump = true
					decision.punch = false
					decision.dash = false
					memory.jumpedAt = now
					memory.slamAimX, memory.slamAimZ = x, z
					decision.note ..= `, jump to slam {other.id}`
					return
				end
			end
		end
	end
end

--- ITS KIT'S SKILLS (plan section 4.4). Used like a person uses them, for what they are for, not on cooldown: the
--- attack skill (the Boxer's Barrage, a lane of punches that walks them back and throws them on the last) only
--- on a target close in front, near enough an edge or stunned, so the lane carries them out; the mobility skill
--- (the Boxer's Gut Punch run) only to close a gap on a target straight ahead, with floor past them to stop on.
--- Never two skills inside SpecialEvery seconds, never on a blocker, a held string or in the air.
local function specials(
	cfg: Settings,
	arena: Arena,
	me: Me,
	others: { View },
	memory: Memory,
	now: number,
	decision: Decision
)
	local view = me.view
	if
		decision.jump
		or decision.slam
		or decision.block
		or decision.counter
		or decision.punch
		or me.airborne
		or not me.canSwing
		or view.knocked
		or decision.target == nil
		or now - (memory.specialAt or -math.huge) < cfg.SpecialEvery
		or memory.slip >= cfg.SpecialChance
	then
		return
	end
	local pick: View? = nil
	for _, other in others do
		if other.id == decision.target then
			pick = other
		end
	end
	if
		not pick
		or pick.blocking
		or pick.knocked
		or (pick.lockedBy ~= nil and pick.lockedBy ~= view.id)
	then
		return
	end
	local dx, dz = pick.x - view.x, pick.z - view.z
	local distance = math.sqrt(dx * dx + dz * dz)
	if distance < 0.5 then
		return
	end
	local fx, fz = dx / distance, dz / distance
	local facing = view.facingX * fx + view.facingZ * fz
	local _, _, targetEdge = BotMind.outward(arena, pick.x, pick.z)
	local attack = me.attackReady
		and distance <= cfg.AttackReach
		and facing >= cfg.SkillFacing
		and (targetEdge < cfg.AngleWithin or pick.stunned)
	local mobility = not attack
		and me.mobilityReady
		and distance >= cfg.MobilityMin
		and distance <= cfg.MobilityMax
		and facing >= cfg.SkillFacing
		and BotMind.runway(arena, view.x, view.z, fx, fz) >= distance + cfg.EdgeMargin
	if attack or mobility then
		decision.special = if attack then "attack" else "mobility"
		decision.aimX, decision.aimZ = pick.x, pick.z
		decision.dash = false
		decision.stickX, decision.stickZ = 0, 0
		memory.specialAt = now
		decision.note ..= `, {decision.special} skill on {pick.id}`
	end
end

--- One decision: the plays (decideMoves), then the guard and the jump on top.
function BotMind.decide(
	cfg: Settings,
	rules: any,
	arena: Arena,
	me: Me,
	others: { View },
	memory: Memory,
	now: number,
	hitbox: (number, number, number, number, number, number, number) -> boolean
): Decision
	local decision = decideMoves(cfg, rules, arena, me, others, memory, now, hitbox)
	if decision.mode ~= "recover" then
		guard(cfg, me, others, memory, now, decision)
		jumpAndSlam(cfg, arena, me, others, memory, now, decision)
		specials(cfg, arena, me, others, memory, now, decision)
	end
	return decision
end

--- A hit landed or taken: the bot is busy again (tension falls), and a hit taken leaves a grudge.
function BotMind.noteHit(memory: Memory, now: number, hitBy: string?)
	memory.lastActive = now
	if hitBy then
		memory.grudge, memory.grudgeAt = hitBy, now
	end
end

return BotMind
