--!strict
-- The bot ring: a tuning tool, not a test (design/bots/ai-rework-plan.md, section 10).
--
-- Plays bots-only fights on a flat model of every map in the rotation, thousands of times, on the game's own
-- movement (Core/Momentum), punch hitbox (Core/Combat), punch outcomes (Core/HitRules) and string rules, and
-- prints how long fights last, how ring-outs happen and how often the bots-only limit would end them. A brain is
-- plugged in by name: "today" is DummyService's `think` as it stands (BotBrain, the 0.2 s lag, the 1.1 s
-- cooldown, the wild swings, the 14-stud edge margin).
--
-- What it leaves out, so its numbers are estimates to be checked in Studio: Roblox physics (bodies pass through
-- each other; bumps are off in the game anyway), animation, the exact air arc (a launch is in the air for the
-- time its small lift gives, then slides), and a body past the floor's edge falls out after the time a 30-stud
-- drop takes unless its own steering brings it back over the floor.
--
-- Run from the project folder: lune run lune/bot_ring [brain] [fights per case] [trace]
-- ("trace" prints the last 20 decisions of every bot that falls out with nobody to credit)
--   e.g. lune run lune/bot_ring today 200

local process = require("@lune/process")
local CombatConfig = require("../src/shared/Config/CombatConfig")
local GameConfig = require("../src/shared/Config/GameConfig")
local MapEnvironments = require("../src/shared/Config/MapEnvironments")
local BotBrain = require("../src/shared/Core/BotBrain")
local BotMind = require("../src/shared/Core/BotMind")
local BotStyles = require("../src/shared/Config/BotStyles")
local Combat = require("../src/shared/Core/Combat")
local HitRules = require("../src/shared/Core/HitRules")
local Momentum = require("../src/shared/Core/Momentum")
local Round = require("../src/shared/Core/Round")

local game_: any = table.clone(GameConfig :: any)
for key, value in GameConfig :: any do
	if type(value) == "table" then
		game_[key] = table.clone(value)
	end
end
CombatConfig.applyOverrides(game_)
local C: any = CombatConfig
local MOVE: any = CombatConfig.movementSettings(game_.Movement)
local PUNCH: any = game_.Punch -- the hitbox and string settings (CombatService's punchCfg)
local RULES: any = C.Punch -- what a hit does (HitRules settings)
local KNOCK: any = game_.Knockback
local BOT: any = game_.TestBot
local ROUND: any = game_.Round
local HITS: number = PUNCH.ComboHits
local BLOCK: any = C.Block
local GRAVITY = 196.2
local STEP = 1 / 30
local FALL_SECONDS = math.sqrt(2 * game_.Arena.EliminationDepth / GRAVITY)
local TRACE = false

export type Fighter = {
	id: string,
	x: number,
	z: number,
	state: Momentum.State,
	out: boolean,
	-- the 0.2 s-ago positions others see (one sample per step)
	trail: { { x: number, z: number } },
	stunUntil: number,
	lockedBy: Fighter?,
	airUntil: number,
	offEdgeSince: number?,
	-- its own swing
	swingAt: number?, -- when the swing in progress lands
	swingWild: boolean,
	step: number?,
	lastComboHit: number?,
	restUntil: number,
	lastPunch: number?,
	reachSince: number?,
	judged: any?,
	-- the round's tally
	ringOuts: number,
	lastHitBy: Fighter?,
	lastHitAt: number,
	punches: number,
	landed: number,
	finishers: number,
	memory: BotMind.Memory?,
	swingKind: string?,
	swingSpeed: number?,
	momentums: number,
	blocking: boolean?, -- its guard is up (MoveService's block, simplified)
	guard: number?, -- guard left (Block.GuardMax when full; it does not regenerate here)
	counterAt: number?,
	blocked: number?,
	countered: number?,
	note: string?,
	history: { string }?,
}

export type World = {
	arena: any,
	semiX: number,
	semiZ: number,
	fighters: { Fighter },
	now: number,
	rng: any,
}

local function seenAt(world: World, f: Fighter, lag: number): (number, number)
	local back = math.floor(lag / STEP + 0.5)
	local sample = f.trail[math.max(#f.trail - back, 1)]
	if sample then
		return sample.x, sample.z
	end
	return f.x, f.z
end

local function onFloor(world: World, x: number, z: number): boolean
	local dx, dz = x - world.arena.CenterX, z - world.arena.CenterZ
	return (dx / world.semiX) ^ 2 + (dz / world.semiZ) ^ 2 <= 1
end

--- TODAY'S BRAIN, as DummyService.think has it: nearest fighter, seen 0.2 s late, BotBrain's stick, a punch
--- once the target has been noticed for the reaction time and the 1.1 s cooldown has passed, a third of
--- swings thrown wide on purpose.
local function todayBrain(world: World, f: Fighter): (number, number, boolean, boolean)
	if f.state.knockX then
		return 0, 0, false, false -- today's bot only drifts while it flies
	end
	local best: Fighter? = nil
	local bestDistance = math.huge
	for _, other in world.fighters do
		if other ~= f and not other.out then
			local d = math.sqrt((other.x - f.x) ^ 2 + (other.z - f.z) ^ 2)
			if d < bestDistance then
				best, bestDistance = other, d
			end
		end
	end
	local cx, cz = world.arena.CenterX, world.arena.CenterZ
	local seenX, seenZ
	if best then
		seenX, seenZ = seenAt(world, best, BOT.TrackingLag)
	end
	local ix, iz = BotBrain.steer(
		BOT,
		world.arena.StartRadius,
		f.x - cx,
		f.z - cz,
		if seenX then seenX - cx else nil,
		if seenZ then seenZ - cz else nil,
		{ semiX = world.semiX, semiZ = world.semiZ, obstacles = world.arena.Obstacles }
	)
	local wantPunch = false
	if seenX and seenZ then
		local noticed = math.sqrt((seenX - f.x) ^ 2 + (seenZ - f.z) ^ 2) <= BOT.NoticeDistance
		if not noticed then
			f.reachSince = nil
		elseif not f.reachSince then
			f.reachSince = world.now
		end
		local fx, fz = Momentum.facing(f.state)
		local inReach = noticed
			and Combat.inHitbox(f.judged or PUNCH, f.x, 0, f.z, fx, fz, seenX, 0, seenZ)
		if inReach and BotBrain.shouldPunch(BOT, world.now, f.reachSince, f.lastPunch) then
			wantPunch = true
		end
	end
	return ix, iz, wantPunch, BotBrain.isWildSwing(BOT, world.rng:NextNumber())
end

--- THE NEW BRAIN (Core/BotMind at Config/BotStyles.Level): it sees everyone TrackingLag late, takes the angle,
--- runs in for the momentum punch, aims its string at the edge, dashes, gets out of bad spots and spreads out.
local LEVEL: any = BotStyles.Level
local hitboxCache: { [number]: any } = {}
local function hitbox(
	fromX: number,
	fromZ: number,
	fx: number,
	fz: number,
	atX: number,
	atZ: number,
	extra: number
): boolean
	local key = math.floor(extra * 4 + 0.5)
	local judged = hitboxCache[key]
	if not judged then
		judged = table.clone(PUNCH)
		judged.Range += key / 4
		hitboxCache[key] = judged
	end
	return Combat.inHitbox(judged, fromX, 0, fromZ, fx, fz, atX, 0, atZ)
end

local function viewOf(world: World, f: Fighter, lag: number, crowd: number): BotMind.View
	local x, z = seenAt(world, f, lag)
	local vx, vz = Momentum.velocity(f.state)
	local fx, fz = Momentum.facing(f.state)
	local stunned = world.now < f.stunUntil
	return {
		id = f.id,
		x = x,
		z = z,
		vx = vx,
		vz = vz,
		facingX = fx,
		facingZ = fz,
		stunned = stunned,
		knocked = f.state.knockX ~= nil,
		lockedBy = if stunned and f.lockedBy then f.lockedBy.id else nil,
		swinging = f.swingAt ~= nil,
		crowd = crowd,
	}
end

local function mindBrain(world: World, f: Fighter): (number, number, boolean, boolean)
	local memory = f.memory
	if not memory then
		memory = BotMind.newMemory(world.now)
		f.memory = memory
	end
	assert(memory)
	memory.slip = world.rng:NextNumber()
	local others: { BotMind.View } = {}
	for _, other in world.fighters do
		if other ~= f and not other.out then
			local crowd = 0
			for _, third in world.fighters do
				if
					third ~= f
					and third ~= other
					and not third.out
					and third.memory
					and third.memory.target == other.id
				then
					crowd += 1
				end
			end
			table.insert(others, viewOf(world, other, LEVEL.TrackingLag, crowd))
		end
	end
	local now = world.now
	local me: BotMind.Me = {
		view = viewOf(world, f, 0, 0),
		speed = f.state.speed,
		canSwing = f.swingAt == nil and now >= f.restUntil and now >= f.stunUntil,
		nextIsFinisher = Combat.comboStep(PUNCH, f.step, now, f.lastComboHit) >= HITS,
		dashReady = (f.state.propelCooldownLeft or 0) <= 0 and (f.state.propelLeft or 0) <= 0,
		hitstunOver = now >= f.stunUntil,
		guardShare = (f.guard or BLOCK.GuardMax) / BLOCK.GuardMax,
	}
	local arena = {
		cx = world.arena.CenterX,
		cz = world.arena.CenterZ,
		semiX = world.semiX,
		semiZ = world.semiZ,
	}
	local d = BotMind.decide(LEVEL, RULES, arena, me, others, memory, now, hitbox)
	local _, _, eNow = BotMind.outward(arena, f.x, f.z)
	f.note = `{d.mode}: {d.note} speed {math.floor(f.state.speed)} dash {d.dash} edge {math.floor(
		eNow
	)} stick {string.format("%.2f,%.2f", d.stickX, d.stickZ)} vel {string.format(
		"%.0f,%.0f",
		me.view.vx,
		me.view.vz
	)}`
	f.history = f.history or {}
	table.insert(f.history :: any, string.format("%.2f ", now) .. f.note)
	if #(f.history :: any) > 20 then
		table.remove(f.history :: any, 1)
	end
	if d.dash and not me.view.knocked then
		local dashed = Momentum.tryPropel(f.state, MOVE, d.stickX, d.stickZ, "forward")
		if dashed then
			f.state = dashed
		end
	end
	f.blocking = d.block and f.swingAt == nil and now >= f.stunUntil
	if f.blocking and d.counter then
		f.counterAt = now
	end
	return d.stickX, d.stickZ, d.punch, false
end

local BRAINS: { [string]: (World, Fighter) -> (number, number, boolean, boolean) } = {
	today = todayBrain,
	mind = mindBrain,
}

-- A swing goes out (CombatService:PunchAs: the chain only, at the bot's windup).
local function startSwing(world: World, f: Fighter, wild: boolean)
	if world.now < f.restUntil or world.now < f.stunUntil or f.swingAt then
		return
	end
	f.lastPunch = world.now
	f.judged = BotBrain.judgedPunch(PUNCH, BOT.MisjudgeStuds, world.rng:NextNumber())
	-- the new brain throws a running punch at running speed (as a player's tap does) and has no extra windup
	if f.memory and f.state.speed >= RULES.MomentumSpeed then
		f.swingKind = "momentum"
		f.swingSpeed = math.min(f.state.speed, RULES.SpeedTrustCap)
	else
		f.swingKind = "chain"
		f.step = Combat.comboStep(PUNCH, f.step, world.now, f.lastComboHit)
	end
	f.swingAt = world.now + PUNCH.Windup + (if f.memory then 0 else BOT.ExtraWindup)
	f.swingWild = wild
	f.punches += 1
end

-- The swing lands (or not): the nearest body in the real hitbox takes the chain hit for its step.
local function landSwing(world: World, f: Fighter)
	f.swingAt = nil
	local step = f.step or 1
	local outcome
	if f.swingKind == "momentum" then
		outcome = HitRules.outcome(RULES, "momentum", 1, HITS, f.swingSpeed or 0)
		f.step = 1 -- a running punch never advances the string
		f.momentums += 1
	else
		outcome = HitRules.outcome(RULES, "chain", step, HITS, 0)
		if step >= HITS then
			f.finishers += 1
		end
		-- the string moves on after every swing, hit or miss, and rests after its last punch
		f.step = Combat.comboAfter(PUNCH, step)
		f.lastComboHit = world.now
		if step >= HITS then
			f.restUntil = world.now + PUNCH.StringRestSeconds
		end
	end
	if f.swingWild then
		return
	end
	local fx, fz = Momentum.facing(f.state)
	local target: Fighter? = nil
	local bestDistance = math.huge
	for _, other in world.fighters do
		if other ~= f and not other.out and world.now >= other.airUntil then
			if Combat.inHitbox(PUNCH, f.x, 0, f.z, fx, fz, other.x, 0, other.z) then
				local d = (other.x - f.x) ^ 2 + (other.z - f.z) ^ 2
				if d < bestDistance then
					target, bestDistance = other, d
				end
			end
		end
	end
	if not target then
		return
	end
	-- a counter timed on it wins; a held guard takes the hit's stagger instead of the hit, and breaks when empty
	local now = world.now
	if target.blocking and target.counterAt then
		local into = now - target.counterAt
		if into >= BLOCK.CounterStartup and into <= BLOCK.CounterWindow then
			target.countered = (target.countered or 0) + 1
			target.counterAt = nil
			f.stunUntil = now + BLOCK.CounterHitstun
			local bx, bz = f.x - target.x, f.z - target.z
			local len = math.max(math.sqrt(bx * bx + bz * bz), 0.01)
			f.state = Momentum.applyKnock(
				f.state,
				MOVE,
				bx / len * BLOCK.CounterShove,
				bz / len * BLOCK.CounterShove
			)
			return
		end
	end
	if target.blocking then
		local left = (target.guard or BLOCK.GuardMax) - outcome.stagger
		if left > 0 then
			target.guard = left
			target.blocked = (target.blocked or 0) + 1
			return
		end
		target.guard = BLOCK.GuardMax -- broken: the hit lands, the guard is full again after it
		target.blocking = false
	end
	f.landed += 1
	target.lastHitBy, target.lastHitAt = f, world.now
	if f.memory then
		BotMind.noteHit(f.memory, world.now, nil)
	end
	if target.memory then
		BotMind.noteHit(target.memory, world.now, f.id)
	end
	target.swingAt = nil -- a hit interrupts their swing
	if outcome.launch > 0 then
		local ax, az = Combat.punchAway(PUNCH, target.x - f.x, target.z - f.z, fx, fz)
		target.state =
			Momentum.applyKnock(target.state, MOVE, ax * outcome.launch, az * outcome.launch)
		local up = Combat.upwardSpeeds(KNOCK, outcome.launch)
		target.airUntil = world.now + 2 * up / GRAVITY
		target.stunUntil = world.now + outcome.hitstun
		target.lockedBy = nil
	else
		target.stunUntil = world.now + outcome.hitstun
		target.lockedBy = f
		target.state = Momentum.stopped(target.state)
	end
end

local function stepWorld(
	world: World,
	brain: (World, Fighter) -> (number, number, boolean, boolean)
)
	world.now += STEP
	local now = world.now
	for _, f in world.fighters do
		if f.out then
			continue
		end
		local stunned = now < f.stunUntil
		local ix, iz = 0, 0
		if not stunned then
			local px, pz, wantPunch, wild = brain(world, f)
			ix, iz = px, pz
			if wantPunch then
				startSwing(world, f, wild)
			end
		end
		if f.swingAt and now >= f.swingAt then
			landSwing(world, f)
		end
		-- locked in front of the puncher through a chain hit's stun
		local by = f.lockedBy
		if stunned and by and not by.out then
			local lx, lz = Momentum.facing(by.state)
			local ahead = Combat.lockDistance(PUNCH, nil)
			f.x, f.z = by.x + lx * ahead, by.z + lz * ahead
		else
			f.lockedBy = nil
			local grounded = now >= f.airUntil and onFloor(world, f.x, f.z)
			f.state = Momentum.step(
				f.state,
				MOVE,
				ix,
				iz,
				grounded,
				STEP,
				nil,
				nil,
				if f.blocking then MOVE.RunSpeed * BLOCK.MoveShare else MOVE.RunSpeed
			)
			local vx, vz = Momentum.velocity(f.state)
			f.x += vx * STEP
			f.z += vz * STEP
		end
		table.insert(f.trail, { x = f.x, z = f.z })
		if #f.trail > 30 then
			table.remove(f.trail, 1)
		end
		-- past the floor's edge it falls; back over the floor in time, it lands
		if onFloor(world, f.x, f.z) then
			f.offEdgeSince = nil
		else
			f.offEdgeSince = f.offEdgeSince or now
			if now - (f.offEdgeSince :: number) >= FALL_SECONDS then
				f.out = true
			end
		end
	end
end

export type Result = {
	seconds: number,
	ended: string, -- "winner" | "limit" | "none" | "stalled"
	knocked: number,
	fell: number,
	punches: number,
	landed: number,
	finishers: number,
}

local function fight(
	mapName: string,
	count: number,
	brain: (World, Fighter) -> (number, number, boolean, boolean),
	rng: any,
	maxSeconds: number
): Result
	local entry = MapEnvironments.Maps[mapName]
	local arena = Round.arenaFor(game_.Arena, entry, nil)
	local semiX, semiZ = Round.semiAxes(arena)
	local world: World = {
		arena = arena,
		semiX = semiX,
		semiZ = semiZ,
		fighters = {},
		now = 0,
		rng = rng,
	}
	local spawns = Round.spawnPoints(arena, count, rng:NextNumber() * math.pi * 2)
	for i = 1, count do
		local s = spawns[i]
		table.insert(
			world.fighters,
			{
				id = `bot{i}`,
				x = s.x,
				z = s.z,
				state = Momentum.new(s.faceX, s.faceZ),
				out = false,
				trail = {},
				stunUntil = 0,
				airUntil = 0,
				swingWild = false,
				restUntil = 0,
				ringOuts = 0,
				lastHitAt = -math.huge,
				punches = 0,
				landed = 0,
				finishers = 0,
				momentums = 0,
			} :: Fighter
		)
	end
	local result: Result = {
		seconds = 0,
		ended = "stalled",
		knocked = 0,
		fell = 0,
		punches = 0,
		landed = 0,
		finishers = 0,
	}
	while world.now < maxSeconds do
		local before: { [Fighter]: boolean } = {}
		for _, f in world.fighters do
			before[f] = f.out
		end
		stepWorld(world, brain)
		local standing = 0
		for _, f in world.fighters do
			if f.out and not before[f] then
				local hitter = f.lastHitBy
				if hitter and world.now - f.lastHitAt <= ROUND.CreditSeconds then
					result.knocked += 1
					hitter.ringOuts += 1
				else
					result.fell += 1
					if TRACE then
						for _, line in f.history or {} do
							print("     " .. line)
						end
						print(
							`  fell {f.id} at {string.format("%.1f", world.now)} s: {f.note} | hit {if f.lastHitBy
								then string.format("%.1f s ago", world.now - f.lastHitAt)
								else "never"} knock {f.state.knockX and math.floor(
								math.sqrt(f.state.knockX ^ 2 + (f.state.knockZ or 0) ^ 2)
							) or 0} propel {f.state.propelLeft or 0}`
						)
					end
				end
			end
			if not f.out then
				standing += 1
			end
		end
		local settled = Round.settle(standing)
		if settled ~= "fight" then
			result.ended = settled
			break
		end
		if world.now >= ROUND.BotsOnlyLimitSeconds and result.ended == "stalled" then
			result.ended = "limit"
			break
		end
	end
	result.seconds = world.now
	for _, f in world.fighters do
		result.punches += f.punches
		result.landed += f.landed
		result.finishers += f.finishers
	end
	return result
end

local function percentile(list: { number }, p: number): number
	table.sort(list)
	return list[math.clamp(math.ceil(#list * p), 1, #list)] or 0
end

local brainName = process.args[1] or "today"
TRACE = process.args[3] == "trace"
local runs = tonumber(process.args[2]) or 100
local brain = BRAINS[brainName]
assert(brain, `no brain called {brainName}`)
math.randomseed(20261211)
local rng = {
	NextNumber = function(_, low: number?, high: number?): number
		local lo, hi = low or 0, high or 1
		return lo + (hi - lo) * math.random()
	end,
}

print(
	`bot ring: brain "{brainName}", {runs} fights per case, bots-only limit {ROUND.BotsOnlyLimitSeconds} s`
)
print(
	"map          bots  median s  slowest5% s  hit limit  knocked/fell  landed/swung  finishers/fight"
)
for _, mapName in game_.Maps.Rotation do
	if not MapEnvironments.Maps[mapName] then
		continue
	end
	for _, count in { 2, 3, 5 } do
		local times: { number } = {}
		local limit, knocked, fell, punches, landed, finishers = 0, 0, 0, 0, 0, 0
		for _ = 1, runs do
			local r = fight(mapName, count, brain, rng, ROUND.BotsOnlyLimitSeconds + 1)
			table.insert(times, r.seconds)
			if r.ended == "limit" then
				limit += 1
			end
			knocked += r.knocked
			fell += r.fell
			punches += r.punches
			landed += r.landed
			finishers += r.finishers
		end
		print(
			string.format(
				"%-12s %4d  %8.1f  %11.1f  %8.0f%%  %6d/%-5d  %5.0f%%        %5.1f",
				mapName,
				count,
				percentile(table.clone(times), 0.5),
				percentile(table.clone(times), 0.95),
				limit / runs * 100,
				knocked,
				fell,
				if punches > 0 then landed / punches * 100 else 0,
				finishers / runs
			)
		)
	end
end
