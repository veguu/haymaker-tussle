--!strict
-- MoveService - the server's side of the rework's jump, dash, block, counter and combined moves
-- (design/combat-rework-prompt.md, sections 3 to 6 and 8; rules in Core/ComboInput and Core/Moves, numbers
-- in Config/CombatConfig).
--
-- A client sends three things through ONE remote (MoveInput), so they always arrive in order:
--   "down", key     a key went down (M1, Space, Q, F)
--   "up", key       it came up
--   "move", name, aim   "this move goes off now", with where it is aimed (a Vector3 or nothing)
-- The client owns its own body, so it does the moving itself. Everything that touches anyone ELSE is
-- decided here: whether the move may go off now (this server's own view of the punch or dash it upgrades, and
-- never the client's word), how fast the body is really going (SpeedAuditService), who is hit, and how hard.
-- (Every move goes off on its key's press since 2026-12-06, design/flow-plan.md; the delayed strike was removed.)
--
--   jump, propulsion   record a takeoff of the player's OWN (and how strong), which the slam needs
--   dash               nothing but the cooldown, and showing it to others
--   uppercut           an UPGRADE of a punch still in its startup (CombatService:CancelStartup), then a swing
--   dashPunch          an upgrade of a punch in its startup, or of a dash still flying; followed along its dash:
--                      a punch goes the moment someone is in reach, or on arrival
--   slam, slamLand     armed in the air by a jump of your own; the landing hits everyone around it
--   F / counter        blocking (HT_Blocking on the body) and the counter's moment; Defend is asked by
--                      CombatService for every hit before it lands
--
-- A hit on someone (CombatService:MarkHit -> Interrupted) throws away their held keys, their own takeoff
-- and any dash attack of theirs: an enemy launch never grants the slam, and nothing held fires afterwards.
--
-- BOTS (design/bot-links-plan.md, agreed 2026-12-06) have no keys and no client. DummyService's brain asks for a move
-- through DashAs, JumpAs and UppercutAs, which check it on the players' own rules and numbers (the cooldowns, the
-- endlag with its hit-confirm cancel, the knock lock) and show it to everyone; DummyService then moves the body.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local AbilityKit = require(ReplicatedStorage.Shared.Core.AbilityKit)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local Combat = require(ReplicatedStorage.Shared.Core.Combat)
local ComboInput = require(ReplicatedStorage.Shared.Core.ComboInput)
local HitRules = require(ReplicatedStorage.Shared.Core.HitRules)
local Jump = require(ReplicatedStorage.Shared.Core.Jump)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local Net = require(ReplicatedStorage.Shared.Net)
local FeelTap = require(ReplicatedStorage.Shared.FeelTap)
local Combatants = require(script.Parent.Parent.Combatants)

local cfg: any = CombatConfig
local KEYS = { M1 = true, Space = true, Q = true, F = true }
local BLOCK_ATTRIBUTE = "HT_Blocking"
local CLASS_ATTRIBUTE = "HT_Class"
local INPUTS_PER_SECOND = 40
-- A dash punch's "I have arrived" beats the body's own position here by up to about 0.2 s (measured 2026-12-03: the punch
-- was thrown with the body still out of range, and missed). It waits this long to see it arrive.
local ARRIVE_SLACK = 0.2
local DASH_SLACK = 0.12 -- a dash is followed this much past its length, for what the server sees late
local JUMP_FLOOR_REACH = 14 -- a jump's request arrives a moment after takeoff: this near the floor still counts
local LAND_FLOOR_REACH = 7
local SHOVE_RANGE = 16 -- a countered attacker further away than this is not shoved: only their move is cancelled
local SLAM_LAND_WAIT = 0.6 -- how long a slam's landing waits for the server to see the body reach the floor

local MoveService = Knit.CreateService({
	Name = "MoveService",
})

-- A flight of the player's own: how strong its takeoff was, when, and WHERE (this server's view), because a
-- slam's reach is measured from the takeoff. A slam diving also carries the allowance it was given.
type Takeoff = { strength: number, at: number, origin: Vector3, allowance: number? }
type Record = {
	down: { [string]: number }, -- when the server saw each key go down
	bucket: Combat.Bucket,
	blocking: boolean,
	counterAt: number?, -- when the counter's M1 came, until it meets a hit or runs out
	counterCredit: number?, -- how long that press took to get here (capped)
	lastCounter: number,
	blockLockedUntil: number, -- a missed counter leaves the block down until then
	guard: number?, -- the guard left after the last hit the block took (Moves.guardTake; nil: full)
	guardAt: number?, -- and when that hit came
	selfAir: Takeoff?, -- a jump or propulsion of their own, not yet landed or used
	slam: Takeoff?, -- a slam diving: its landing is still to come
	lastDash: number,
	lastUppercut: number,
	plainDashUntil: number?, -- a plain dash is flying until then (this clock): M1 can turn it into the dash punch
}
-- A dash attack being followed along its path.
type Dash = {
	kind: string, -- "dashPunch"
	player: Player?, -- nil for a bot's
	untilAt: number,
	arrivedAt: number?, -- a dash punch: when its own client said it had arrived
	lastPos: Vector3,
	dir: Vector3, -- flat unit
	outcome: HitRules.Outcome?,
}

local records: { [Player]: Record } = {}
local dashes: { [Model]: Dash } = {}
-- A round's fill bots keep the same record, keyed by the body (design/bots/ai-rework-plan.md section 8): their
-- block and counter run on exactly the rules a player's do (BlockAs, CounterAs).
local botRecords: { [Model]: Record } = setmetatable({}, { __mode = "k" }) :: any

local function trace(message: string)
	if workspace:GetAttribute("HaymakerCombatDebug") then
		print(`[Combat] {message}`)
	end
	if FeelTap.on then
		FeelTap.note("trace", message) -- the feel recorder keeps these lines (FeelLogService)
	end
end

local function recordFor(player: Player): Record
	local record = records[player]
	if not record then
		record = {
			down = {},
			bucket = { tokens = INPUTS_PER_SECOND, at = os.clock() },
			blocking = false,
			lastCounter = -math.huge,
			blockLockedUntil = 0,
			lastDash = -math.huge,
			lastUppercut = -math.huge,
		}
		records[player] = record
	end
	return record
end

local function botRecordFor(model: Model): Record
	local record = botRecords[model]
	if not record then
		record = {
			down = {},
			bucket = { tokens = INPUTS_PER_SECOND, at = os.clock() },
			blocking = false,
			lastCounter = -math.huge,
			blockLockedUntil = 0,
			lastDash = -math.huge,
			lastUppercut = -math.huge,
		}
		botRecords[model] = record
	end
	return record
end

local function setBlocking(record: Record, character: Model?, on: boolean)
	record.blocking = on
	if not on then
		record.counterAt = nil
	end
	if character and character.Parent then
		character:SetAttribute(BLOCK_ATTRIBUTE, if on then true else nil)
	end
end

-- Not stunned, held on a spawn, frozen or in a finisher.
local function canAct(character: Model): boolean
	return Combatants.isAlive(character)
		and character:GetAttribute("HT_Stunned") == nil
		and character:GetAttribute("HT_RoundHold") == nil
		and character:GetAttribute("HT_Frozen") == nil
		and character:GetAttribute("HT_Spectating") == nil
		and not Knit.GetService("UltimateService"):IsBusy(character)
end

-- Is there floor within `reach` studs below this body's root? Fighters are looked past.
local function nearFloor(character: Model, reach: number): boolean
	local root = Combatants.rootOf(character)
	if not root then
		return false
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = CollectionService:GetTagged(Combatants.TAG)
	params.IgnoreWater = true
	return workspace:Raycast(root.Position, Vector3.new(0, -reach, 0), params) ~= nil
end

-- How fast this body is really going, flat, as the server measured it.
local function speedOf(character: Model): number
	local vx, vz = Knit.GetService("SpeedAuditService"):GetVelocity(character)
	local speed = math.sqrt(vx * vx + vz * vz)
	return if speed == speed then speed else 0
end

-- The flat way a move is aimed: the client's aim if it is a direction at all, else the way the body faces.
local function flatAim(character: Model, aim: Vector3?): Vector3
	if aim then
		local x, _, z = Moves.aim(aim.X, 0, aim.Z)
		if x and z then
			return Vector3.new(x, 0, z)
		end
	end
	local root = Combatants.rootOf(character)
	local look = if root then root.CFrame.LookVector else Vector3.new(0, 0, -1)
	local flat = Vector3.new(look.X, 0, look.Z)
	return if flat.Magnitude > 0.001 then flat.Unit else Vector3.new(0, 0, -1)
end

local function profileOf(player: Player): any
	return Moves.class(cfg.Classes, player:GetAttribute(CLASS_ATTRIBUTE))
end

-- A dash's speed and length in seconds, for a body going `speed`: the running burst at speed, the standing dash
-- from rest. How long Q was held changes nothing (design/no-charge-plan.md).
local function dashOf(speed: number): (number, number)
	if (cfg.Dash.PushOn or 0) >= 0.5 then
		-- THE PUSH DASH: its top speed, and its fast part (until it has fallen to PushFastShare x the run)
		local run = cfg.Movement.RunSpeed
		local to = Moves.pushSpeed(cfg.Dash, speed, speed < cfg.Input.MoveSpeed)
		return to,
			cfg.Dash.PushOnset + Moves.pushSeconds(cfg.Dash, to, run * cfg.Dash.PushFastShare, run)
	end
	if speed >= cfg.Input.MoveSpeed then
		return Moves.burstSpeed(cfg.Dash, speed), cfg.Dash.BurstSeconds
	end
	local distance, seconds = Moves.standingDash(cfg.Dash)
	return distance / seconds, seconds
end

local function dashReady(player: Player, record: Record, now: number): boolean
	return player:GetAttribute("HT_NoCooldowns") == true
		or now - record.lastDash >= cfg.Dash.Cooldown - GameConfig.Punch.CooldownTolerance
end

--- Someone was hit: their held keys, their own takeoff and any dash attack of theirs are gone.
function MoveService:Interrupted(target: Model)
	dashes[target] = nil
	Knit.GetService("SpecialService"):Interrupted(target)
	local player = Combatants.playerOf(target)
	local record = player and records[player]
	if record then
		local blockAt = record.down.F
		table.clear(record.down)
		record.down.F = blockAt -- F is still physically held: the block itself is untouched
		record.selfAir = nil
		record.slam = nil
		record.plainDashUntil = nil -- a dash knocked out of its flight can't become a dash punch afterwards
	end
end

--- A hit is about to land on `target` (CombatService asks before every hit). ONE outcome per contact
--- (Moves.defend): a counter timed just before it wins, even over a guard-breaking hit; else a held guard
--- absorbs a blockable hit; a guard-BREAKING hit (`breaksGuard`) beats the guard and opens the defender.
--- A counter cancels the attacker's move and gives them one short shove of its own modest strength, which
--- can never itself be blocked or countered. `away` is the flat way the hit throws.
function MoveService:Defend(
	attacker: Model,
	target: Model,
	launch: number,
	stagger: number,
	hitstun: number,
	away: Vector3,
	breaksGuard: boolean?
): Moves.Defence
	-- The Trickster's Feint: a hit on its open stance hits an afterimage. It is answered as a counter with no
	-- shove (every caller treats a counter as "did not land"); SpecialService cancels the attacker's move and
	-- schedules the backfist from behind.
	if Knit.GetService("SpecialService"):Evade(target, attacker) then
		self._defence:FireAllClients(target, attacker, "evade", 0)
		return { result = "counter", launch = 0, stagger = 0, hitstun = 0, shove = 0 }
	end
	local player = Combatants.playerOf(target)
	local record = if player then records[player] else botRecords[target]
	local blocking = record ~= nil
		and record.blocking
		and target:GetAttribute(BLOCK_ATTRIBUTE) ~= nil
		and target:GetAttribute("HT_Stunned") == nil
	local defence = Moves.defend(
		cfg.Block,
		blocking,
		record and record.counterAt,
		os.clock(),
		launch,
		stagger,
		hitstun,
		breaksGuard,
		nil,
		record and record.counterCredit
	)
	if defence.result == "none" then
		return defence
	end
	-- THE GUARD (Moves.guardTake, balance pass 3): a block pays each hit's stagger; the hit that empties it breaks it.
	if defence.result == "block" and record then
		local now = os.clock()
		local left, broken = Moves.guardTake(cfg.Block, record.guard, record.guardAt, now, stagger)
		record.guard, record.guardAt = left, now
		if broken then
			record.guard, record.guardAt = nil, nil
			defence =
				Moves.defend(cfg.Block, true, nil, now, launch, stagger, hitstun, true, nil, nil)
		end
	elseif defence.result == "break" and record then
		record.guard, record.guardAt = nil, nil -- a guard broken by a heavy hit is full again after it
	end
	self._defence:FireAllClients(target, attacker, defence.result, defence.hitstun)
	trace(`{target.Name} {defence.result}: {attacker.Name}'s hit of {math.floor(launch)}`)
	if defence.result == "break" and record then
		-- The guard is forced open: the hit lands (CombatService carries on with it), and the block is down.
		setBlocking(record, target, false)
		record.blockLockedUntil = os.clock() + cfg.Block.MissLock
	elseif defence.result == "counter" and record then
		record.counterAt = nil
		local combat = Knit.GetService("CombatService")
		-- The attacker's move is over: this swing's remaining contacts, any dash attack, anything held.
		combat:CancelSwing(attacker)
		Knit.GetService("SpecialService"):Cancel(attacker, "cancelled")
		combat:MarkHit(attacker)
		Knit.GetService("StatusService"):Stun(attacker, cfg.Block.CounterHitstun)
		-- The shove itself only when they are close enough to be a melee threat: a distant shooter's shot
		-- is simply cancelled.
		local mine, theirs = Combatants.rootOf(target), Combatants.rootOf(attacker)
		if mine and theirs and (theirs.Position - mine.Position).Magnitude <= SHOVE_RANGE then
			local gap = Vector3.new(
				theirs.Position.X - mine.Position.X,
				0,
				theirs.Position.Z - mine.Position.Z
			)
			local back = if gap.Magnitude > 0.05
				then gap.Unit
				elseif away.Magnitude > 0.001 then -away.Unit
				else Vector3.new(0, 0, 1)
			Knit.GetService("RoundService"):NoteHit(attacker, target)
			Knit.GetService("KnockbackService")
				:Launch(attacker, back.X * defence.shove, back.Z * defence.shove, 0, 0)
			combat:ConfirmHit(target, attacker, defence.shove)
		end
	end
	return defence
end

--- A fill bot raises or drops its guard (its F held or let go), on the same rules as a player's: the guard only
--- opens when it may act, is not punching, has no counter lock and no committed special. Returns whether it is up.
function MoveService:BlockAs(model: Model, on: boolean): boolean
	local record = botRecordFor(model)
	if not on then
		if record.blocking then
			setBlocking(record, model, false)
		end
		return false
	end
	local now = os.clock()
	if
		not record.blocking
		and canAct(model)
		and now >= record.blockLockedUntil
		and not ((cfg.Input.PunchHoldsJumpBlock or 0) >= 0.5 and Knit.GetService("EndlagService")
			:IsPunchBusy(model, now))
		and Knit.GetService("SpecialService"):GuardAsked(model)
	then
		setBlocking(record, model, true)
	end
	return record.blocking
end

--- A fill bot's counter (M1 while blocking), on a player's rules: its cooldown, its catch window, and a whiff that
--- leaves the guard down for MissLock. A bot's press has no travel time, so it gets no ping credit.
function MoveService:CounterAs(model: Model)
	local record = botRecordFor(model)
	local now = os.clock()
	if not record.blocking or now - record.lastCounter < cfg.Block.CounterCooldown then
		return
	end
	record.lastCounter = now
	record.counterAt = now
	record.counterCredit = 0
	trace(`{model.Name} counter attempt`)
	task.delay(cfg.Block.CounterWindow + 0.03, function()
		if record.counterAt == now then
			setBlocking(record, model, false)
			record.blockLockedUntil = os.clock() + cfg.Block.MissLock
			if model.Parent then
				self._defence:FireAllClients(model, nil, "counterMiss")
			end
			trace(`{model.Name} counter missed`)
		end
	end)
end

--- A fill bot's jump (Space), on a player's rules: its takeoff is recorded for a slam. Returns the takeoff strength,
--- or nil when it may not jump now. DummyService lifts the body.
function MoveService:JumpAs(model: Model): number?
	return self._jumpAs and self._jumpAs(model)
end

--- A fill bot's slam toward `aim` (a point on the floor), only after a jump of its own. Returns where the dive may
--- land (Moves.slamTarget, inside the takeoff's allowance), or nil when refused. Every client plays the slam.
function MoveService:SlamAs(model: Model, aim: Vector3): Vector3?
	if not self._slamAs then
		return nil
	end
	return (self._slamAs(model, aim))
end

--- A fill bot's dive touched down: the slam lands, as a player's does.
function MoveService:SlamLandAs(model: Model)
	if self._slamLandAs then
		self._slamLandAs(model)
	end
end

--- How much of a fill bot's guard is left, 0 to 1 (Moves.guardTake keeps it; full when it has not blocked lately).
function MoveService:GuardShareOf(model: Model): number
	local record = botRecords[model]
	if not record then
		return 1
	end
	local left = Moves.guardLeft(cfg.Block, record.guard, record.guardAt, os.clock())
	if left == math.huge then
		return 1
	end
	return math.clamp(left / math.max(cfg.Block.GuardMax, 1), 0, 1)
end

--- Is this fighter holding a block right now?
function MoveService:IsBlocking(model: Model): boolean
	return model:GetAttribute(BLOCK_ATTRIBUTE) ~= nil
end

-- BOTS' MOVES (design/bot-links-plan.md). Their own cooldown clocks; everything else is the players' rules.
type BotMoves = { lastDash: number, lastJump: number, lastUppercut: number }
local bots: { [Model]: BotMoves } = setmetatable({}, { __mode = "k" }) :: any

local function botFor(model: Model): BotMoves
	local bot = bots[model]
	if not bot then
		bot = { lastDash = -math.huge, lastJump = -math.huge, lastUppercut = -math.huge }
		bots[model] = bot
	end
	return bot
end

--- Which links this bot may start now: its dash, its jump and its uppercut. The players' cooldowns, the endlag (a
--- landed punch's recovery lets the dash and the jump cut it, a missed one holds them back), and the knock lock.
function MoveService:BotReady(model: Model, now: number, speed: number): (boolean, boolean, boolean)
	if
		not canAct(model)
		or Knit.GetService("KnockbackService"):KnockLocked(model, now, speed)
		or dashes[model] ~= nil
	then
		return false, false, false
	end
	local endlag = Knit.GetService("EndlagService")
	local bot = botFor(model)
	local tolerance = GameConfig.Punch.CooldownTolerance
	local dash = now - bot.lastDash >= cfg.Dash.Cooldown - tolerance
		and not endlag:IsBusyFor(model, now, "Dash")
	local jump = Jump.ready(GameConfig.Jump :: any, now, bot.lastJump)
		and not (
			(cfg.Input.PunchHoldsJumpBlock or 0) >= 0.5 and endlag:IsPunchBusy(model, now, "Jump")
		)
	local uppercut = now - bot.lastUppercut >= cfg.Uppercut.Cooldown - tolerance
		and not endlag:IsBusy(model, now)
		and Knit.GetService("CombatService"):BotRestOver(model, now) -- an upgraded punch, so its string rest too
	return dash, jump, uppercut
end

--- How far a dash would carry a body going `speed`, flat studs (the players' running burst or standing dash).
function MoveService:DashReach(speed: number): number
	local dashSpeed, seconds = dashOf(speed)
	return dashSpeed * seconds
end

--- A bot's dash along `dir` (flat), going `speed`: "dash", or "dashPunch", which throws its punch the moment someone
--- is in reach or on arrival, as a player's does. Returns the dash's speed and seconds for DummyService to fly the
--- body, or nil when it may not go.
function MoveService:DashAs(
	model: Model,
	kind: string,
	dir: Vector3,
	speed: number,
	now: number
): (number?, number?)
	local ready = self:BotReady(model, now, speed)
	local root = Combatants.rootOf(model)
	local flat = Vector3.new(dir.X, 0, dir.Z)
	if not ready or not root or flat.Magnitude < 0.001 then
		return nil, nil
	end
	flat = flat.Unit
	botFor(model).lastDash = now
	local dashSpeed, seconds = dashOf(speed)
	if kind == "dashPunch" then
		dashes[model] = {
			kind = "dashPunch",
			player = nil,
			untilAt = now + seconds + DASH_SLACK,
			lastPos = root.Position,
			dir = flat,
			outcome = Moves.classOutcome(
				Moves.class(cfg.Classes, nil),
				Moves.dashPunch(cfg.DashPunch, dashSpeed),
				cfg.Punch.LaunchCeiling
			),
		}
		self._started:FireAllClients(model, "dashPunch", 0, flat)
	else
		Knit.GetService("EndlagService"):Start(model, "Dash", now)
		local running = speed >= cfg.Input.MoveSpeed
		self._started:FireAllClients(
			model,
			"dash",
			if running then 0 else cfg.Dash.StandingFxPower,
			flat
		)
	end
	trace(
		`{model.Name} (bot) {kind}: {math.floor(dashSpeed)} studs/s for {string.format(
			"%.2f",
			seconds
		)} s`
	)
	return dashSpeed, seconds
end

--- A bot's jump, going `speed`: the upward speed for DummyService to give the body (the players' standing hop, or the
--- running jump's lift for its speed), or nil when it may not go.
function MoveService:JumpAs(model: Model, speed: number, now: number): number?
	local _, ready = self:BotReady(model, now, speed)
	if not ready or not nearFloor(model, 4.5) then
		return nil
	end
	botFor(model).lastJump = now
	local running = speed >= cfg.Input.MoveSpeed
	local up = if running
		then (Jump.launch(GameConfig.Jump :: any, speed))
		else Moves.standingJump(cfg.Jump)
	trace(
		`{model.Name} (bot) jump: {if running then "running" else "standing"}, up {math.floor(up)}`
	)
	return up
end

--- A bot's punch turned into the uppercut (it throws it in place of the punch: the upgrade a player makes with Space
--- in the punch's startup). The players' cooldown and windup, plus the bot's extra windup. False when it may not.
function MoveService:UppercutAs(model: Model, speed: number, now: number): boolean
	local _, _, ready = self:BotReady(model, now, speed)
	if not ready or not nearFloor(model, 4.5) then
		return false
	end
	botFor(model).lastUppercut = now
	local profile = Moves.class(cfg.Classes, nil)
	Knit.GetService("CombatService"):ThrowMove(
		nil,
		model,
		"Uppercut",
		cfg.Uppercut.Windup * profile.Windup + GameConfig.TestBot.ExtraWindup,
		nil,
		nil,
		Moves.uppercutPower(cfg.Uppercut) * profile.Launch
	)
	trace(`{model.Name} (bot) uppercut`)
	return true
end

function MoveService:KnitInit()
	self._input = Net.server("MoveInput")
	self._started = Net.server("MoveStarted")
	self._defence = Net.server("DefenceResult")
	self._class = Net.server("ClassSelect")
end

function MoveService:KnitStart()
	local combat = Knit.GetService("CombatService")
	local endlag = Knit.GetService("EndlagService")

	-- Each move, once its keys have been checked and used up. `holds` is how long each key was held, on
	-- this clock. Returns nothing: a move that can't go off simply doesn't.
	local moves: { [string]: (Player, Record, Model, { [string]: number }, Vector3?, number) -> () } =
		{}

	-- A PUNCH HOLDS BACK A JUMP AND A BLOCK (the owner, 2026-12-05; Core/Endlag.punchBusy, Input.PunchHoldsJumpBlock).
	-- With `wanted` ("Jump"), a LANDED punch lets it through (the hit-confirm cancel, design/flow-plan.md): only a miss
	-- holds a jump back now. A block still waits for every punch.
	local function punching(character: Model, now: number, wanted: string?): boolean
		return (cfg.Input.PunchHoldsJumpBlock or 0) >= 0.5
			and endlag:IsPunchBusy(character, now, wanted)
	end

	-- THE KNOCK LOCK (KnockbackService:KnockLocked): no dash and no jump out of a hit's slide.
	local function knocked(player: Player, character: Model, now: number, move: string): boolean
		if Knit.GetService("KnockbackService"):KnockLocked(character, now, speedOf(character)) then
			trace(`{player.Name} {move} refused: still knocked`)
			return true
		end
		return false
	end

	moves.jump = function(player, record, character, _holds, _aim, now)
		if
			not nearFloor(character, JUMP_FLOOR_REACH) or knocked(player, character, now, "jump")
		then
			return
		end
		if punching(character, now, "Jump") then
			trace(`{player.Name} jump refused: still punching`)
			return
		end
		local speed = speedOf(character)
		local running = speed >= cfg.Input.MoveSpeed
		local strength =
			Moves.takeoffStrength(running, speed, cfg.Movement.MaxSpeed, cfg.Jump.StandingStrength)
		local root = Combatants.rootOf(character)
		if not root then
			return
		end
		record.selfAir = { strength = strength, at = now, origin = root.Position }
		trace(
			`{player.Name} jump: {if running then "running" else "standing"}, strength {string.format(
				"%.2f",
				strength
			)}`
		)
	end

	moves.dash = function(player, record, character, _holds, aim, now)
		if
			not dashReady(player, record, now)
			or endlag:IsBusyFor(character, now, "Dash")
			or knocked(player, character, now, "dash")
		then
			return
		end
		record.lastDash = now
		local speed = speedOf(character) -- read once: the flight and the effect must agree on running or standing
		local _, flies = dashOf(speed)
		-- (with its flight: a kit skill may cut the dash's end, Input.DashEndCancels)
		endlag:Start(character, "Dash", now, nil, flies)
		record.plainDashUntil = now + flies + DASH_SLACK + math.min(player:GetNetworkPing(), 0.2)
		local running = speed >= cfg.Input.MoveSpeed
		-- (The third value is how big the dash's effect plays for those watching: it was the charge.)
		local power = if running then 0 else cfg.Dash.StandingFxPower
		self._started:FireAllClients(character, "dash", power, flatAim(character, aim))
		trace(`{player.Name} dash: {if running then "running burst" else "standing"}`)
	end

	moves.propulsion = function(player, record, character, _holds, aim, now)
		if
			not dashReady(player, record, now)
			or endlag:IsBusyFor(character, now, "Dash")
			or knocked(player, character, now, "propulsion")
		then
			return
		end
		record.lastDash = now
		endlag:Start(character, "Dash", now)
		local _, strength = Moves.propulsion(cfg.Propulsion)
		local root = Combatants.rootOf(character)
		if not root then
			return
		end
		-- Voluntary airtime: it counts as a takeoff of their own, so M1 can slam out of it. Taken in the air
		-- during a jump of their own it is the SAME flight: the takeoff point stands (no second range
		-- allowance), and only its strength can rise.
		local flight = record.selfAir
		if
			flight
			and now - flight.at <= cfg.Jump.SelfAirSeconds
			and not nearFloor(character, 4.5)
		then
			flight.strength = math.max(flight.strength, strength)
		else
			record.selfAir = { strength = strength, at = now, origin = root.Position }
		end
		self._started:FireAllClients(
			character,
			"propulsion",
			cfg.Propulsion.FxPower,
			aim or flatAim(character, nil)
		)
		trace(`{player.Name} propulsion: strength {strength}`)
	end

	moves.slam = function(player, record, character, _holds, aim, now)
		if profileOf(player).AirShot then
			trace(`{player.Name} slam refused: this class never slams`)
			return
		end
		local takeoff = record.selfAir
		if not takeoff or now - takeoff.at > cfg.Jump.SelfAirSeconds then
			trace(`{player.Name} slam refused: not in a jump of their own`)
			return
		end
		-- One slam per voluntary flight: the takeoff is used up here.
		record.selfAir = nil
		local allowance = Moves.slamAllowance(cfg.Slam, takeoff.strength)
		record.slam = {
			strength = takeoff.strength,
			at = now,
			origin = takeoff.origin,
			allowance = allowance,
		}
		self._started:FireAllClients(character, "slam", takeoff.strength, aim)
		trace(
			`{player.Name} slam dives: takeoff strength {string.format("%.2f", takeoff.strength)}, allowance {math.floor(
				allowance
			)} studs`
		)
	end

	-- Space during a standing punch's startup: the punch becomes the uppercut (design/flow-plan.md). It is only ever an
	-- upgrade, so with no young punch here to take over it is refused.
	moves.uppercut = function(player, record, character, _holds, _aim, now)
		if not nearFloor(character, 4.5) then
			combat:RefuseSwing(player, character)
			return
		end
		-- Its own cooldown (Config/CombatConfig.Uppercut.Cooldown; free practice has none, as for a dash). Checked
		-- before the punch is taken back, so a refused uppercut leaves the punch as it was.
		if
			player:GetAttribute("HT_NoCooldowns") ~= true
			and now - record.lastUppercut
				< cfg.Uppercut.Cooldown - GameConfig.Punch.CooldownTolerance
		then
			trace(`{player.Name} uppercut refused: cooldown`)
			combat:RefuseSwing(player, character)
			return
		end
		if not combat:CancelStartup(character, now) then
			trace(`{player.Name} uppercut refused: no punch in its startup to turn upward`)
			combat:RefuseSwing(player, character)
			return
		end
		if not combat:CanSwing(player, character, now) then
			combat:RefuseSwing(player, character)
			return
		end
		record.lastUppercut = now
		local profile = profileOf(player)
		combat:ThrowMove(
			player,
			character,
			"Uppercut",
			cfg.Uppercut.Windup * profile.Windup,
			nil,
			nil,
			Moves.uppercutPower(cfg.Uppercut) * profile.Launch
		)
	end

	-- THE DASH PUNCH, always an upgrade (design/flow-plan.md): Shift during a punch's startup (the punch is taken back and
	-- a dash punch goes, paying the dash's cooldown), or M1 during a plain dash still flying (the dash goes on as the
	-- dash punch, with no second cooldown). With neither it is refused.
	local function startDash(
		kind: string,
		player: Player,
		record: Record,
		character: Model,
		_holds: { [string]: number },
		aim: Vector3?,
		now: number
	)
		local root = Combatants.rootOf(character)
		if not root or knocked(player, character, now, kind) then
			combat:RefuseSwing(player, character)
			return
		end
		local dashEnds = record.plainDashUntil
		local fromDash = dashEnds ~= nil and now <= dashEnds
		if fromDash then
			record.plainDashUntil = nil
		elseif
			not dashReady(player, record, now)
			or not combat:CancelStartup(character, now)
			or not combat:CanSwing(player, character, now)
		then
			trace(
				`{player.Name} {kind} refused: no young punch or flying dash to upgrade, or not ready`
			)
			combat:RefuseSwing(player, character)
			return
		else
			record.lastDash = now
		end
		local dashSpeed, seconds = dashOf(speedOf(character))
		local dir = flatAim(character, aim)
		dashes[character] = {
			kind = kind,
			player = player,
			-- (out of a plain dash, only what is left of that dash's flight)
			untilAt = if fromDash and dashEnds
				then dashEnds
				else now + seconds + DASH_SLACK + math.min(player:GetNetworkPing(), 0.2),
			lastPos = root.Position,
			dir = dir,
			outcome = if kind == "dashPunch"
				then Moves.classOutcome(
					profileOf(player),
					Moves.dashPunch(cfg.DashPunch, dashSpeed),
					cfg.Punch.LaunchCeiling
				)
				else nil,
		}
		self._started:FireAllClients(character, kind, 0, dir)
		trace(
			`{player.Name} {kind}: dash {math.floor(dashSpeed)} studs/s for {string.format(
				"%.2f",
				seconds
			)} s`
		)
	end
	moves.dashPunch = function(player, record, character, holds, aim, now)
		startDash("dashPunch", player, record, character, holds, aim, now)
	end

	moves.counter = function(player, record, character, _holds, _aim, now)
		if not record.blocking or now - record.lastCounter < cfg.Block.CounterCooldown then
			return
		end
		record.lastCounter = now
		record.counterAt = now
		record.counterCredit =
			math.min(player:GetNetworkPing() / 2, GameConfig.Punch.MaxRewindSeconds)
		trace(`{player.Name} counter attempt`)
		task.delay(cfg.Block.CounterWindow + 0.03, function() -- past the end of its catch
			if record.counterAt == now then
				-- It met nothing: the block is down for a moment, and everyone sees the whiff.
				setBlocking(record, character, false)
				record.blockLockedUntil = os.clock() + cfg.Block.MissLock
				if character.Parent then
					self._defence:FireAllClients(character, nil, "counterMiss")
				end
				trace(`{player.Name} counter missed`)
			end
		end)
	end

	-- The slam's landing: everyone around it is stunned and staggered, with no sideways launch.
	local function slamLand(
		who: string,
		profile: any,
		record: Record,
		character: Model,
		now: number
	)
		local dive = record.slam
		record.slam = nil
		local root = Combatants.rootOf(character)
		if not dive or not root or now - dive.at > cfg.Slam.ArmSeconds then
			return
		end
		-- The client says "landed" the frame its own body touches down, and this server still sees that body a
		-- moment behind, in the air (measured 2026-11-29: a dive at 150 studs/s was refused every time). So the
		-- landing waits, briefly, until the body is near the floor HERE, and hits from where it then is.
		local deadline = os.clock() + SLAM_LAND_WAIT
		while not nearFloor(character, LAND_FLOOR_REACH) do
			if os.clock() > deadline or not character.Parent then
				return
			end
			RunService.Heartbeat:Wait()
		end
		if not canAct(character) then
			return
		end
		now = os.clock()
		-- How fast it was closing on the floor just before contact, from where this server saw the body over
		-- the last moments (never the client's word).
		local audit = Knit.GetService("SpeedAuditService")
		local closing = 0
		local later = root.Position.Y
		for step = 1, 8 do
			local past = audit:PositionAt(character, step * 0.05)
			if past then
				closing = math.max(closing, (past.Y - later) / 0.05)
				later = past.Y
			end
		end
		-- Its reach is measured from the TAKEOFF. A landing further out than the flight's allowance (plus
		-- what the server sees late) earns nothing for its takeoff: it resolves as a light contact.
		local range = Vector3.new(
			root.Position.X - dive.origin.X,
			0,
			root.Position.Z - dive.origin.Z
		).Magnitude
		local commit = if range <= (dive.allowance or 0) + cfg.Slam.RangeSlack
			then dive.strength
			else 0
		local impact = Moves.slamImpact(cfg.Slam, commit, closing)
		local gain = if impact.tier == "heavy"
			then cfg.Bloodlust.HeavyGain
			elseif impact.tier == "medium" then cfg.Bloodlust.LaunchGain
			else cfg.Bloodlust.SetupGain
		local hits = 0
		-- One result per victim: the centre hit or the outer one, never both.
		for _, target in Combatants.all() do
			local theirs = target ~= character and Combatants.rootOf(target)
			if not theirs then
				continue
			end
			local offset = theirs.Position - root.Position
			local flat = Vector3.new(offset.X, 0, offset.Z)
			if math.abs(offset.Y) > cfg.Slam.Tall then
				continue
			end
			local stun, stagger, centre = Moves.slamHit(impact, flat.Magnitude)
			if stun and stagger then
				local result = combat:MoveHit(
					character,
					target,
					stun * profile.Hitstun,
					stagger * profile.Stagger,
					if flat.Magnitude > 0.01 then flat.Unit else Vector3.new(0, 0, -1),
					gain,
					impact.slamDown and centre == true,
					-- A heavy slam breaks guard at its centre only; its outer splash is blockable.
					impact.tier == "heavy" and centre == true
				)
				if result == "hit" then
					hits += 1
				end
			end
		end
		endlag:Start(character, if impact.tier == "heavy" then "DiveSlamHeavy" else "DiveSlam", now)
		self._started:FireAllClients(character, "slamLand", impact.strength, root.Position)
		trace(
			`{who} slam lands: {impact.tier}, strength {string.format("%.2f", impact.strength)}, closing {math.floor(
				closing
			)}, range {math.floor(range)} of {math.floor(dive.allowance or 0)}, radius {impact.radius}, {hits} hit(s)`
		)
	end

	-- A ROUND'S FILL BOT jumps and slams on a player's rules (bot plan section 8): the same floor, knock-lock and
	-- punch checks, the same takeoff record (so a slam is only allowed after a jump of its own), the same landing.
	-- Its body is moved by DummyService with the player's own numbers. A bot's class is its body's.
	local function botProfile(model: Model): any
		return Moves.class(cfg.Classes, model:GetAttribute(CLASS_ATTRIBUTE))
	end
	self._jumpAs = function(model: Model): number?
		local record = botRecordFor(model)
		local now = os.clock()
		if not canAct(model) or not nearFloor(model, JUMP_FLOOR_REACH) then
			return nil
		end
		if
			Knit.GetService("KnockbackService"):KnockLocked(model, now, speedOf(model))
			or punching(model, now, "Jump")
		then
			return nil
		end
		local root = Combatants.rootOf(model)
		if not root then
			return nil
		end
		local speed = speedOf(model)
		local running = speed >= cfg.Input.MoveSpeed
		local strength =
			Moves.takeoffStrength(running, speed, cfg.Movement.MaxSpeed, cfg.Jump.StandingStrength)
		record.selfAir = { strength = strength, at = now, origin = root.Position }
		trace(`{model.Name} jump: strength {string.format("%.2f", strength)}`)
		return strength
	end
	self._slamAs = function(model: Model, aim: Vector3): (Vector3?, number?)
		local record = botRecordFor(model)
		local now = os.clock()
		if botProfile(model).AirShot or not canAct(model) then
			return nil, nil
		end
		local takeoff = record.selfAir
		local root = Combatants.rootOf(model)
		if not takeoff or now - takeoff.at > cfg.Jump.SelfAirSeconds or not root then
			return nil, nil
		end
		record.selfAir = nil
		local allowance = Moves.slamAllowance(cfg.Slam, takeoff.strength)
		record.slam = {
			strength = takeoff.strength,
			at = now,
			origin = takeoff.origin,
			allowance = allowance,
		}
		self._started:FireAllClients(model, "slam", takeoff.strength, aim)
		local tx, tz = Moves.slamTarget(
			takeoff.origin.X,
			takeoff.origin.Z,
			root.Position.X,
			root.Position.Z,
			aim.X,
			aim.Z,
			allowance,
			cfg.Slam.LocalDive
		)
		trace(`{model.Name} slam dives, allowance {math.floor(allowance)} studs`)
		return Vector3.new(tx, aim.Y, tz), takeoff.strength
	end
	self._slamLandAs = function(model: Model)
		local record = botRecords[model]
		if record and record.slam then
			task.spawn(slamLand, model.Name, botProfile(model), record, model, os.clock())
		end
	end

	self._input.OnServerEvent:Connect(function(player: Player, kind: any, a: any, b: any, ...)
		if select("#", ...) ~= 0 or type(kind) ~= "string" then
			return
		end
		local record = recordFor(player)
		local now = os.clock()
		if not Combat.takeToken(record.bucket, now, INPUTS_PER_SECOND) then
			return
		end
		local character = player.Character
		if not character or not Combatants.isAlive(character) then
			return
		end
		if kind == "down" then
			if type(a) ~= "string" or not KEYS[a] or b ~= nil then
				return
			end
			if a == "F" then
				-- A block throws away everything that was being held.
				table.clear(record.down)
				record.down.F = now
				-- A guard opens unless a committed special is running (a barrage is stopped for it).
				-- (Inside a punch the key is only noted: the step below raises the guard when the punch is over.)
				if
					canAct(character)
					and now >= record.blockLockedUntil
					and not punching(character, now)
					and Knit.GetService("SpecialService"):GuardAsked(character)
				then
					setBlocking(record, character, true)
				end
			elseif not record.blocking and canAct(character) then
				record.down[a] = now
			end
		elseif kind == "up" then
			if type(a) ~= "string" or not KEYS[a] or b ~= nil then
				return
			end
			record.down[a] = nil
			if a == "F" then
				setBlocking(record, character, false)
			end
		elseif kind == "move" then
			if type(a) ~= "string" or (b ~= nil and typeof(b) ~= "Vector3") then
				return
			end
			local aim: Vector3? = b
			if aim and (aim ~= aim or aim.Magnitude > 1e5) then
				return
			end
			if a == "slamLand" then
				slamLand(player.Name, profileOf(player), record, character, now)
				return
			elseif a == "dashEnd" then
				-- A dash punch arrived (short of its full length, at its aim point): its punch goes now.
				local dash = dashes[character]
				if dash and dash.kind == "dashPunch" and not dash.arrivedAt then
					dash.arrivedAt = now
					dash.untilAt = now + ARRIVE_SLACK
				end
				return
			end
			local handler = moves[a]
			if not handler then
				return
			end
			if not canAct(character) then
				-- Locked: whatever was held is thrown away with it.
				local blockAt = record.down.F
				table.clear(record.down)
				record.down.F = blockAt
				return
			end
			if record.blocking ~= (a == "counter") then
				return -- only the counter goes off in a block, and only in one
			end
			if not ComboInput.known(a) then
				return
			end
			-- (Every move goes off on its press now, design/flow-plan.md: nothing is held, so nothing is read here.)
			handler(player, record, character, {}, aim, now)
		end
	end)

	-- Dash attacks are followed along their path every step, so nothing a fast dash passes is missed.
	RunService.Heartbeat:Connect(function()
		local now = os.clock()
		-- A HELD F opens the guard the moment it legally can (rework-13). Until then the guard only opened
		-- at the instant F went down: pressed during a stun, or still held after a missed counter's lock,
		-- it never came up, and the fighter stood open with the key down (measured 2026-11-29).
		for player, record in records do
			local character = player.Character
			if
				record.down.F
				and not record.blocking
				and now >= record.blockLockedUntil
				and character
				and canAct(character)
				and not punching(character, now)
				and not Knit.GetService("SpecialService"):IsCasting(character)
			then
				setBlocking(record, character, true)
			end
		end
		for character, dash in dashes do
			local root = Combatants.rootOf(character)
			if not root or not Combatants.isAlive(character) or not canAct(character) then
				dashes[character] = nil
				continue
			end
			local pos = root.Position
			if dash.kind == "dashPunch" then
				local contact = false
				for _, target in Combatants.all() do
					local theirs = target ~= character and Combatants.rootOf(target)
					if theirs and combat:CanFight(character, target) then
						local offset = theirs.Position - pos
						local flat = Vector3.new(offset.X, 0, offset.Z)
						if
							flat.Magnitude <= cfg.DashPunch.ContactRange
							and math.abs(offset.Y) <= cfg.Dash.BodyTall
							and flat:Dot(dash.dir) > 0
						then
							contact = true
							break
						end
					end
				end
				if contact or now >= dash.untilAt then
					dashes[character] = nil
					-- The punch goes on contact, or on arrival: one swing, carrying the dash.
					combat:ThrowMove(
						dash.player,
						character,
						"Right",
						-- (a bot's swing is slower to read, as its every punch is: TestBot.ExtraWindup)
						cfg.DashPunch.Windup
							+ (if dash.player then 0 else GameConfig.TestBot.ExtraWindup),
						"momentum",
						dash.outcome,
						nil,
						dash.arrivedAt
					)
				end
			end
		end
	end)

	-- A DEVELOPER'S TEST SETTING (Studio, or the place's admins): wear one of the active kits right now,
	-- even in the middle of a round. Ordinary players choose their kit on the existing Classes page, between
	-- rounds, through AbilityService as before; both go through the same saved profile.
	self._class.OnServerEvent:Connect(function(player: Player, name: any, ...)
		if select("#", ...) ~= 0 or type(name) ~= "string" then
			return
		end
		if not (RunService:IsStudio() or player:GetAttribute("HT_Admin") == true) then
			return
		end
		local book: any = Abilities
		if not book.Kits[name] then
			return
		end
		Knit.GetService("PlayerDataService"):Update(player, function(profile)
			local worn = AbilityKit.equip(book, profile, name)
			return worn or profile
		end)
	end)

	-- A fighter's CLASS is their kit's (Config/Abilities: Boxer is the Brawler, and so on). It follows the
	-- kit they wear, whenever that changes.
	local function wearClass(player: Player)
		local kit = (Abilities.Kits :: any)[player:GetAttribute("HT_Kit")]
		local class = kit and kit.class
		player:SetAttribute(
			CLASS_ATTRIBUTE,
			if type(class) == "string" and type(cfg.Classes[class]) == "table"
				then class
				else cfg.Classes.Default
		)
	end

	local function onPlayer(player: Player)
		wearClass(player)
		player:GetAttributeChangedSignal("HT_Kit"):Connect(function()
			wearClass(player)
		end)
		-- A new body: nothing held, no block, no takeoff carries over.
		player.CharacterRemoving:Connect(function(character)
			dashes[character] = nil
			local record = records[player]
			if record then
				table.clear(record.down)
				record.blocking = false
				record.counterAt, record.selfAir, record.slam = nil, nil, nil
				record.blockLockedUntil = 0
			end
		end)
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		records[player] = nil
	end)
end

return MoveService
