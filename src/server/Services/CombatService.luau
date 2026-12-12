--!strict
-- CombatService - owns punches. A client only ever says "I pressed punch": no target,
-- no strength, no position. The server rate limits it, checks the cooldown on its own
-- clock, then waits out the windup and keeps the swing live for a short active window,
-- checking it every frame, so a body crossing fast can't slip between checks. Each target
-- is reached once per swing, however many frames overlap it.
--
-- Lag compensation: targets are looked up where they were when the attacker saw them,
-- up to a capped rewind. Only targets rewind, never the attacker.
--
-- Punches are resolved together in the order they really strike, by the estimated moment
-- each player's swing lands, never by which server callback came first. Two that strike
-- at effectively the same moment and reach each other go to ClashService instead of one
-- cancelling the other. See Core/Clash.
--
-- THE M1 STRING (2026-11-15; mobile since 2026-11-16, kits-5b). Punches go in a string of Punch.ComboHits (4).
-- The first three STUN briefly (StatusService, Punch.StunSeconds: shorter than the gap to the next punch, so a
-- string is never a true combo and a dash pressed in the stun escapes) and KNOCK the target on by Punch.Push,
-- held in front of the puncher while the stun lasts (lockSpotFor). The puncher runs on, capped at MoveSpeed.
-- Only the last knocks back (Combat.punchStrength: a fixed strength times stagger; speed adds nothing).
-- A miss, or Punch.ComboResetSeconds without a hit, starts the string over. Every swing goes out
-- on the press: there is no holding a punch.
-- IN THE AIR, a punch is the air punch: the client glides toward its aim (Punch.AirReach) through a
-- longer windup (Punch.AirWindup), and it is always the string's FIRST punch. Plain hitbox, no area.
--
-- THE ATTACK SKILLS (R) are held (the user, 2026-11-15): pressing winds up, letting go throws, and it goes
-- by itself after SkillHold.MaxHoldSeconds (3). How long it was held changes NOTHING about it: no
-- charge, no timing. SkillChargeStart (no arguments) marks the wind-up so everyone sees it coming;
-- getting hit while holding cancels it. The hold is the wind-up: after the release a skill strikes after
-- only SkillHold.ReleaseWindup.
--   the Uppercut (UppercutRequest), side "Uppercut"; the Cyclone (CycloneRequest), "Cyclone", all round;
--   the newer kits' skills (KitSwingRequest; Config/Abilities.KitSwings), side = the skill id.
-- Each throws in an arc on its own numbers (Combat.uppercutArc, times the charge). A skill with
-- `Roots` keeps its thrower still through the strike (HT_KickWindup marks it).
-- The launching kick and the air kick that followed it are gone (the user, 2026-11-15).

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local Bloodlust = require(ReplicatedStorage.Shared.Core.Bloodlust)
local HitRules = require(ReplicatedStorage.Shared.Core.HitRules)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local Clash = require(ReplicatedStorage.Shared.Core.Clash)
local Combat = require(ReplicatedStorage.Shared.Core.Combat)
local Net = require(ReplicatedStorage.Shared.Net)
local FeelTap = require(ReplicatedStorage.Shared.FeelTap)
local Combatants = require(script.Parent.Parent.Combatants)

local punchCfg = GameConfig.Punch
local rules: HitRules.Settings = CombatConfig.Punch -- the rework's M1 rules (Core/HitRules)
local knockCfg = GameConfig.Knockback
local staggerCfg = GameConfig.Stagger
local clashCfg = GameConfig.Clash
local holdCfg = GameConfig.SkillHold
local KICK_WINDUP_ATTRIBUTE = "HT_KickWindup"
-- On a fighter charging an attack skill: the skill, for everyone else to see the wind-up.
local CHARGE_ATTRIBUTE = "HT_ChargingSkill"
local upperCfg = GameConfig.Uppercut
local upperHitbox = table.clone(punchCfg) :: any
upperHitbox.Range = upperCfg.Range
upperHitbox.UppercutDegrees = upperCfg.Degrees
-- The Cyclone (Tempest's attack skill): the same shape, reaching all the way round.
local cycloneCfg: any = Abilities.Cyclone
local cycloneHitbox = table.clone(punchCfg) :: any
cycloneHitbox.Range = cycloneCfg.Range
cycloneHitbox.UppercutDegrees = cycloneCfg.Degrees
-- The attack skills: their own button, hitbox and cooldown. `skill` is the kit skill a player needs to
-- throw it.
local HEAVY: { [string]: { cfg: any, hitbox: any, skill: string? } } = {
	Uppercut = { cfg = upperCfg, hitbox = upperHitbox, skill = "Uppercut" },
	Cyclone = { cfg = cycloneCfg, hitbox = cycloneHitbox, skill = "Cyclone" },
}
-- The newer kits' attack skills (Config/Abilities.KitSwings: Comet, Glacier, Maul, Breath): each a heavy
-- move of its own, side = its skill id, all asked for through the one KitSwingRequest remote.
local kitSwings = Abilities.KitSwings :: { [string]: any }
for skillId, swing in kitSwings do
	local hitbox = table.clone(punchCfg) :: any
	hitbox.Range = swing.Range
	hitbox.UppercutDegrees = swing.Degrees
	HEAVY[skillId] = { cfg = swing, hitbox = hitbox, skill = skillId }
end
-- The drawing is sent whenever it could be wanted, and each client decides whether to show it.
local SHOW_DEBUG = GameConfig.Debug.ShowHitbox or GameConfig.Training.Enabled

type PunchRecord = {
	bucket: Combat.Bucket,
	lastPunch: number?,
	recovery: number,
	nextSide: string,
	nextStep: number, -- which punch of the string comes next
	lastComboHit: number?, -- when a punch of the string was last over, landed or not
	restUntil: number?, -- the string rest: no punch of the M1 family before this (Combat.stringRestEnds)
	refused: number,
	holdBucket: Combat.Bucket, -- the "refused" answers to a flood have their own limit, so a flood isn't answered either
	sent: number, -- how many punches this client has asked for, the same count it keeps itself
	answering: number?, -- the one being answered now
	chargeAt: number?, -- when the server saw this player start charging their attack skill
	chargeCancelled: boolean?, -- a hit landed on them while they charged
	lastHeavy: { [string]: number }?, -- when each attack skill was last thrown
}

-- Someone a swing has reached, waiting on whether it's a hit or a clash.
type Contact = {
	target: Model,
	at: Vector3, -- where the target was at the moment of contact
	from: Vector3, -- where the attacker was at that same moment
	decideAt: number,
}

-- A swing from the press to the end of its active window. One per attacker.
type Punch = {
	attacker: Model,
	player: Player?,
	side: string,
	pressedAt: number, -- when they really pressed, as best the server can tell
	impactAt: number, -- when their swing really strikes, on the same estimate
	lockAt: number?, -- when its recovery counts from, if not acceptedAt (ThrowMove's `since`)
	acceptedAt: number, -- when the server accepted the press; no contact before this counts
	activeFrom: number,
	activeUntil: number,
	checkedTo: number?, -- how far the swept contact check has looked
	ping: number,
	rewind: number,
	wild: boolean,
	sampled: boolean,
	reached: { [Model]: boolean },
	contacts: { Contact },
	reasons: { [Model]: string },
	tested: { [Model]: Vector3 },
	hits: number,
	awayX: number,
	awayZ: number,
	repelled: boolean,
	flat: Vector3?,
	origin: Vector3?,
	cfg: any, -- the hitbox settings for this swing: Punch, or an attack skill's
	step: number, -- a punch's place in the string (1 to ComboHits); 0 for an attack skill
	power: number, -- a multiplier on an attack skill's throw (1 unless something sets it)
	dragging: boolean?, -- this punch already drags someone (only one is dragged)
	-- An M1's kind and what it does on landing (Core/HitRules). Empty for a kit's attack skill.
	kind: HitRules.Kind?,
	outcome: HitRules.Outcome?,
	breaksGuard: boolean?, -- a committed heavy hit: it beats a held block (a timed counter still beats it)
	endlag: string?, -- the endlag name this throw's recovery is kept under (an M1's, by its kind)
	countered: boolean?, -- a counter met this swing: nothing more of it lands on anyone
	serial: number?, -- which of its player's punches this is (PunchRecord.sent)
	-- the record as it was before this punch, for an upgrade in its startup (CancelStartup); nil in the air
	undo: { lastPunch: number, recovery: number, nextSide: string, restUntil: number? }?,
}

local CombatService = Knit.CreateService({
	Name = "CombatService",
})

local records: { [Player]: PunchRecord } = {}
local lastHitAt: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
-- A dodge (the Trickster's Roll, design/kits/ringout_q_feel_plan_v1.md): until this server time nothing reaches them.
local dodgeUntil: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
local punches: { [Model]: Punch } = {}
local botSides: { [Model]: string } = setmetatable({}, { __mode = "k" }) :: any
local botLastSwing: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
local botSteps: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
local botLastComboHit: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any
local botRestUntil: { [Model]: number? } = setmetatable({}, { __mode = "k" }) :: any -- the string rest (Combat.stringRestEnds)
-- When a bot's last swing landed (os.clock()), nil after one that missed: its brain answers the opening (Core/BotBrain).
local botLandedAt: { [Model]: number? } = setmetatable({}, { __mode = "k" }) :: any
-- When a punch last landed between two fighters, either way round. A bump on the same pair at the same
-- impact gives way to it (KnockbackService).
local pairHits: { [Model]: { [Model]: number } } = setmetatable({}, { __mode = "k" }) :: any

local function notePairHit(a: Model, b: Model, now: number)
	pairHits[a] = pairHits[a] or setmetatable({}, { __mode = "k" }) :: any
	pairHits[b] = pairHits[b] or setmetatable({}, { __mode = "k" }) :: any
	pairHits[a][b] = now
	pairHits[b][a] = now
end

-- THE CLASS PROFILES (Config/CombatConfig.Classes): a player's class is their HT_Class attribute. It scales
-- the M1's timing here, and its outcome where the punch is thrown.
local function profileOf(player: Player?): any
	return Moves.class(CombatConfig.Classes, player and player:GetAttribute("HT_Class"))
end

local classPunch: { [any]: any } = {}
-- The punch settings with this player's class cooldown.
local function punchCfgFor(player: Player?): any
	local profile = profileOf(player)
	if profile.Cooldown == 1 then
		return punchCfg
	end
	local made = classPunch[profile]
	if not made then
		made = table.clone(punchCfg) :: any
		made.Cooldown = punchCfg.Cooldown * profile.Cooldown
		classPunch[profile] = made
	end
	return made
end

local function trace(message: string)
	if workspace:GetAttribute("HaymakerCombatDebug") then
		print(`[Combat] {message}`)
	end
	if FeelTap.on then
		FeelTap.note("trace", message) -- the feel recorder keeps these lines (FeelLogService)
	end
end

local function recordFor(player: Player): PunchRecord
	local record = records[player]
	if not record then
		record = {
			bucket = { tokens = punchCfg.RequestsPerSecondLimit, at = os.clock() },
			holdBucket = { tokens = punchCfg.HoldsPerSecondLimit, at = os.clock() },
			sent = 0,
			lastPunch = nil,
			recovery = 0,
			nextSide = "Right",
			nextStep = 1,
			refused = 0,
		}
		records[player] = record
	end
	return record
end

--- A kit skill that is not a swing lands on `target` (a blast, a slam, a cast: AbilityService and
--- SkillCastService decide who it reaches). `away` is the flat unit way they are thrown, `strength`
--- the speed, `up` the lift. It is a hit like any other: refused between fighters who may not fight,
--- it adds stagger and is multiplied by it, credits the attacker, breaks ice and is shrugged off by
--- armour. Returns whether it landed.
function CombatService:SkillHit(
	attacker: Model,
	target: Model,
	away: Vector3,
	strength: number,
	up: number
): boolean
	if
		target == attacker
		or not Combatants.isAlive(target)
		or not Combatants.isAlive(attacker)
		or not self:CanFight(attacker, target)
	then
		return false
	end
	local stagger = Knit.GetService("StaggerService")
	local before = stagger:Get(target)
	local out = strength * Combat.staggerMultiplier(staggerCfg, before)
	local lift = up
	-- Blocked or countered (MoveService): nothing of it lands.
	local defence = Knit.GetService("MoveService")
		:Defend(attacker, target, out, staggerCfg.PerHit, 0, away)
	if defence.result == "block" or defence.result == "counter" then
		trace(`{attacker.Name} skill on {target.Name}: {defence.result}`)
		return false
	end
	stagger:AddHit(target)
	self:MarkHit(target)
	notePairHit(attacker, target, os.clock())
	Knit.GetService("RoundService"):NoteHit(target, attacker)
	if Knit.GetService("StatusService"):Shatter(target) then
		local bonus = (CombatConfig.Specials :: any).FrostDash.ShatterBonus
		out, lift = Combat.shatter(out, lift, bonus, (rules :: any).SkillLaunchCeiling)
	end
	out = math.min(out, (rules :: any).SkillLaunchCeiling) -- the skills' ceiling
	local armored = Knit.GetService("AbilityService"):TakeArmor(target)
	if armored then
		out *= armored
		lift *= armored
	end
	Knit.GetService("KnockbackService"):Launch(target, away.X * out, away.Z * out, lift, lift)
	local ultimate = Knit.GetService("UltimateService")
	ultimate:Gain(attacker, target, CombatConfig.Bloodlust.HeavyGain)
	ultimate:OpenWindow(attacker, target, out)
	self._hitConfirmed:FireAllClients(attacker, target, math.floor(out))
	trace(
		`{attacker.Name} skill hit {target.Name}: strength {math.floor(out)}, lift {math.floor(lift)}`
	)
	return true
end

--- `model` dodges everything from `from` seconds from now for `seconds` (the Roll's window).
function CombatService:Dodge(model: Model, from: number, seconds: number)
	local opens = os.clock() + from
	task.delay(from, function()
		if model.Parent then
			dodgeUntil[model] = opens + seconds
		end
	end)
end

--- Is `model` dodging right now?
function CombatService:IsDodging(model: Model): boolean
	local untilAt = dodgeUntil[model]
	return untilAt ~= nil and os.clock() < untilAt
end

--- May these two fight each other right now? The round step adds its own rule for the 1v1 arena. `b` is the one
--- being hit: someone mid-dodge cannot be.
function CombatService:CanFight(a: Model, b: Model): boolean
	if self:IsDodging(b) then
		return false
	end
	-- Nobody touches either side of an ultimate while it plays.
	local ultimate = Knit.GetService("UltimateService")
	if ultimate:IsBusy(a) or ultimate:IsBusy(b) then
		return false
	end
	local round = Knit.GetService("RoundService"):AllowsFight(a, b)
	if round ~= nil then
		return round
	end
	local lobby = Knit.GetService("LobbyService"):AllowsFight(a, b)
	if lobby ~= nil then
		return lobby
	end
	return Knit.GetService("TrainingService"):AllowsFight(a, b)
end

-- Is anything solid between these two points? Characters don't count.
local function hasLineOfSight(from: Vector3, to: Vector3, ignore: { Instance }): boolean
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignore
	params.IgnoreWater = true
	return workspace:Raycast(from, to - from, params) == nil
end

-- Is any of the target's body in view? One ray to its centre would call a half-covered body blocked.
local function bodyInView(from: Vector3, to: Vector3, ignore: { Instance }): boolean
	if hasLineOfSight(from, to, ignore) then
		return true
	end
	local line = Vector3.new(to.X - from.X, 0, to.Z - from.Z)
	if line.Magnitude < 0.01 then
		return false
	end
	local side = Vector3.new(-line.Z, 0, line.X).Unit * punchCfg.TargetRadius
	return hasLineOfSight(from, to + side, ignore) or hasLineOfSight(from, to - side, ignore)
end

local function flatLook(root: BasePart): Vector3?
	local look = root.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	return if flat.Magnitude > 0.001 then flat.Unit else nil
end

-- Tells the one who threw it how it went, so their client can stop a swing the server has
-- refused or that got beaten, and owe the recovery of a whiff. Everyone needs to see a beaten
-- swing stop, or it looks like a punch passing straight through someone.
local function sendResult(self: any, punch: Punch, kind: string)
	if kind == "cancelled" or kind == "clash" then
		self._punchResult:FireAllClients(punch.attacker, kind, punch.serial)
	elseif punch.player then
		self._punchResult:FireClient(punch.player, punch.attacker, kind, punch.serial)
	end
end

local function sendDebug(self: any, punch: Punch, phase: string)
	if not SHOW_DEBUG or not punch.origin or not punch.flat then
		return
	end
	local verdicts = {}
	if phase == "end" then
		for target, why in punch.reasons do
			table.insert(verdicts, { target = target, why = why, at = punch.tested[target] })
		end
	end
	self._punchDebug:FireAllClients(
		punch.attacker,
		phase,
		punch.side,
		punch.origin,
		punch.flat,
		verdicts,
		punch.hits
	)
end

-- How far in front each held target is, per puncher, fixed when the hold began (Combat.lockDistance).
local holdAhead: { [Model]: { by: Model, ahead: number } } = setmetatable({}, { __mode = "k" }) :: any

-- Where a stunning punch holds its target (2026-11-16, kits-5b; the user: M1s are mobile, "the target should be
-- locked in front of the player", and "each hit should knockback the enemy by a small amount but it wont push the
-- player who hit them ... like dribbling a soccer ball"). Picked HERE, once per punch, from the puncher's own spot
-- and facing: as far in front as the target already was (kept between LockMinDistance and LockMaxDistance) plus
-- the knock (Combat.hitPush, Punch.Push), clipped at a wall. The target's body glides there during the short stun
-- (Combat.lockFollow); the puncher is never moved. Nil when either body is missing.
local function lockSpotFor(attacker: Model, target: Model): Vector3?
	local from = Combatants.rootOf(attacker)
	local body = Combatants.rootOf(target)
	if not from or not body then
		return nil
	end
	local look = Vector3.new(from.CFrame.LookVector.X, 0, from.CFrame.LookVector.Z)
	look = if look.Magnitude > 0.01 then look.Unit else Vector3.new(0, 0, -1)
	local held = holdAhead[target]
	local still = held and held.by == attacker and target:FindFirstChild("HT_DraggedBy") ~= nil
	local ahead = if still and held
		then held.ahead
		else Combat.lockDistance(
			punchCfg,
			Vector3.new(body.Position.X - from.Position.X, 0, body.Position.Z - from.Position.Z).Magnitude
		)
	holdAhead[target] = { by = attacker, ahead = ahead }
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = CollectionService:GetTagged(Combatants.TAG)
	params.RespectCanCollide = true
	params.IgnoreWater = true
	local reach = punchCfg.Push + punchCfg.LockDistance + 2 * punchCfg.LockBodyRadius
	local wall = workspace:Raycast(from.Position, look * reach, params)
	local push = Combat.hitPush(punchCfg, if wall then wall.Distance else nil)
	local x, z =
		Combat.lockSpot(punchCfg, from.Position.X, from.Position.Z, look.X, look.Z, ahead + push)
	local toward = Vector3.new(x - from.Position.X, 0, z - from.Position.Z)
	if toward.Magnitude > 0.01 then
		local hit = workspace:Raycast(
			from.Position,
			toward.Unit * (toward.Magnitude + punchCfg.LockBodyRadius),
			params
		)
		x, z = Combat.clipLock(
			punchCfg,
			from.Position.X,
			from.Position.Z,
			x,
			z,
			if hit then hit.Distance else nil
		)
	end
	return Vector3.new(x, body.Position.Y, z)
end

-- A swing lands on someone. Only ever runs once per target per swing.
local function landHit(self: any, punch: Punch, target: Model, at: Vector3, from: Vector3)
	if punch.countered then
		return
	end
	local stagger = Knit.GetService("StaggerService")
	local knockback = Knit.GetService("KnockbackService")
	local flat = punch.flat :: Vector3
	local before = stagger:Get(target)
	local strength = Combat.punchStrength(knockCfg, staggerCfg, before)
	-- An M1 brings its own launch, hitstun and stagger (Core/HitRules); they are three separate results.
	-- Anything else is a kit's attack skill, on the old numbers.
	local outcome = punch.outcome
	local heavy = HEAVY[punch.side]
	-- Away from where the attacker was at the contact; inside each other, the way the punch was thrown.
	local awayX, awayZ = Combat.punchAway(punchCfg, at.X - from.X, at.Z - from.Z, flat.X, flat.Z)
	local away = Vector3.new(awayX, 0, awayZ)
	-- BLOCK AND COUNTER (MoveService), decided before anything lands. A block stops the knockback (a heavy
	-- hit still staggers a little); a timed counter sends the hit back at the attacker, and nothing of it
	-- reaches the defender. Either way the swing met a body, so the puncher's string carries on.
	local incoming = if outcome
		then outcome.launch
		elseif heavy then (Combat.uppercutArc(
			heavy.cfg,
			1,
			punch.power,
			(rules :: any).LaunchCeiling
		))
		else strength
	local defence = Knit.GetService("MoveService"):Defend(
		punch.attacker,
		target,
		incoming,
		if outcome then outcome.stagger else staggerCfg.PerHit,
		if outcome then outcome.hitstun else 0,
		away,
		punch.breaksGuard
	)
	if defence.result == "block" or defence.result == "counter" then
		notePairHit(punch.attacker, target, os.clock())
		punch.hits += 1
		punch.reasons[target] = "hit"
		-- A counter ends the whole cast: no later contact of this swing lands on anyone.
		punch.countered = defence.result == "counter"
		trace(`{punch.attacker.Name} {punch.side} on {target.Name}: {defence.result}`)
		return
	end
	-- A guard break: the hit lands in full, and the opened defender takes the break's stagger and stun on top.
	if defence.result == "break" then
		stagger:AddAmount(target, CombatConfig.Block.BreakStagger)
		task.defer(function()
			if target.Parent then
				Knit.GetService("StatusService"):Stun(target, defence.hitstun)
			end
		end)
	end
	if outcome then
		strength = outcome.launch
		stagger:AddAmount(target, outcome.stagger)
	else
		stagger:AddHit(target)
	end
	self:MarkHit(target)
	notePairHit(punch.attacker, target, os.clock())
	Knit.GetService("RoundService"):NoteHit(target, punch.attacker)
	punch.awayX += away.X
	punch.awayZ += away.Z
	local up, airUp = Combat.swingLift(knockCfg, punch.side, strength)
	if heavy then
		-- An attack skill: an arc on its own numbers, times the charge and the target's stagger.
		strength, up = Combat.uppercutArc(
			heavy.cfg,
			Combat.staggerMultiplier(staggerCfg, before),
			punch.power,
			(rules :: any).LaunchCeiling
		)
		airUp = up
	elseif
		if outcome then outcome.launch <= 0 else not Combat.isFinisher(punchCfg :: any, punch.step)
	then
		-- A punch before the last of the string: no knockback. They're stunned and DRAGGED: whoever moves
		-- their body (their own client, or DummyService) keeps them in front of the puncher for as long
		-- as the stun lasts (Combat.lockSpot, LOCKED in front), so a string thrown on the run carries them.
		-- Only the first fighter a punch reaches is dragged: everyone dragged to the one spot in front of the
		-- puncher piled up and stun-locked each other (seen with bots, 2026-11-15). Others are stunned in place.
		local drags = not punch.dragging
		punch.dragging = true
		Knit.GetService("StatusService"):Stun(
			target,
			if outcome then outcome.hitstun else punchCfg.StunSeconds,
			if drags then punch.attacker else nil,
			if drags then lockSpotFor(punch.attacker, target) else nil
		)
		Knit.GetService("UltimateService")
			:Gain(punch.attacker, target, CombatConfig.Bloodlust.SetupGain)
		self._hitConfirmed:FireAllClients(punch.attacker, target, 0, punch.step)
		punch.hits += 1
		punch.reasons[target] = "hit"
		trace(`{punch.attacker.Name} punch {punch.step} stunned {target.Name}`)
		return
	end
	-- Frozen in ice (the Frost kit's Frostbite): the hit breaks it, and throws them harder for it.
	if Knit.GetService("StatusService"):Shatter(target) then
		local bonus = (CombatConfig.Specials :: any).FrostDash.ShatterBonus
		strength, up = Combat.shatter(strength, up, bonus, (rules :: any).SkillLaunchCeiling)
		airUp *= bonus
	end
	-- Mid-Charge (the Bruiser's Q), the first hit is mostly shrugged off.
	local armored = Knit.GetService("AbilityService"):TakeArmor(target)
	if armored then
		strength *= armored
		up *= armored
		airUp *= armored
	end
	-- Whatever stun the string left on them ends: they fly.
	Knit.GetService("StatusService"):Unstun(target)
	-- THE BEAT BEFORE A LAUNCH (Core/HitRules.launchHold): with one set, they hold their place stunned for that long,
	-- then fly the way the hit sent them. The hit itself (its effects, the meter, the confirmation) is now.
	local hold, stunFor = 0, 0
	if outcome then
		hold, stunFor = HitRules.launchHold(rules :: any, outcome.hitstun)
	end
	if hold > 0 then
		Knit.GetService("StatusService"):Stun(target, stunFor)
		local pushX, pushZ = away.X * strength, away.Z * strength
		task.delay(hold, function()
			if target.Parent and Combatants.isAlive(target) then
				knockback:Launch(target, pushX, pushZ, up, airUp)
			end
		end)
	else
		knockback:Launch(target, away.X * strength, away.Z * strength, up, airUp)
		-- Hitstun on a launch: their actions stay locked while they fly, so holding against it (the resist in
		-- Momentum's knockback fade) only starts working once this lets go.
		if outcome and outcome.hitstun > 0 then
			Knit.GetService("StatusService"):Stun(target, outcome.hitstun)
		elseif punch.side == "Uppercut" and ((CombatConfig.Uppercut :: any).Hitstun or 0) > 0 then
			-- (2026-12-06: an uppercut gave no hitstun at all, so the one it hit could act in the air at once)
			Knit.GetService("StatusService"):Stun(target, (CombatConfig.Uppercut :: any).Hitstun)
		end
	end
	-- BLOODLUST toward this target (UltimateService): a launch fills it, a heavy one more (Core/Bloodlust.launchGain:
	-- a running punch only by its launch since balance pass 3). A launch strong enough opens the finisher on them, if
	-- the meter toward them is full.
	local ultimate = Knit.GetService("UltimateService")
	ultimate:Gain(
		punch.attacker,
		target,
		Bloodlust.launchGain(
			CombatConfig.Bloodlust :: any,
			heavy ~= nil,
			if outcome then outcome.launch else 0
		)
	)
	ultimate:OpenWindow(punch.attacker, target, strength)
	self._hitConfirmed:FireAllClients(punch.attacker, target, math.floor(strength), punch.step)
	punch.hits += 1
	punch.reasons[target] = "hit"
	trace(
		`{punch.attacker.Name} {punch.side} hit {target.Name}: strength {math.floor(strength)}, power {punch.power}, stagger {before} before`
	)
end

-- The swing's window is over, and everyone it reached has been decided.
local function finishPunch(self: any, punch: Punch)
	punches[punch.attacker] = nil
	for target, why in punch.reasons do
		if why ~= "hit" then
			trace(`{punch.attacker.Name} miss {target.Name}: {why}`)
		end
	end
	trace(`{punch.attacker.Name} {punch.side} punch resolved: {punch.hits} hit(s)`)
	sendDebug(self, punch, "end")

	local record = punch.player and records[punch.player]
	local now = os.clock()
	if record then
		record.recovery = if punch.hits > 0 then 0 else punchCfg.MissRecovery
	end
	-- The string moves on after every swing, hit or miss (design/cooldowns-plan.md piece 2). Attack skills leave it
	-- alone. A momentum punch never advances the chain: it starts over.
	if punch.kind == "momentum" then
		if record then
			record.nextStep = 1
		end
	elseif punch.step > 0 then
		local after = Combat.comboAfter(punchCfg :: any, punch.step)
		if record then
			record.nextStep = after
			record.lastComboHit = now
		elseif not punch.player then
			botSteps[punch.attacker] = after
			botLastComboHit[punch.attacker] = now
			-- A bot's string rests too (its swings have no lock of their own here: the rest counts from now).
			botRestUntil[punch.attacker] = Combat.stringRestEnds(
				punchCfg :: any,
				"chain",
				false,
				punch.step,
				now + CombatConfig.Timing.Finisher.Recovery
			)
		end
	end
	sendResult(self, punch, if punch.hits > 0 then "hit" else "miss")
	if not punch.player then
		botLandedAt[punch.attacker] = if punch.hits > 0 then os.clock() else nil
	end
	if punch.hits > 0 then
		Knit.GetService("StaggerService"):Relieve(punch.attacker)
		-- It landed: the endlag is cut from the whiff's to the hit's.
		Knit.GetService("EndlagService"):Landed(
			punch.attacker,
			if HEAVY[punch.side] then punch.side else (punch.endlag or "Punch"),
			punch.lockAt or punch.acceptedAt,
			os.clock()
		)
	end
	-- The puncher pays either way: a miss slows them, a hit stops them and pushes them back. A
	-- repel has already thrown them, which this would otherwise wipe out.
	-- A heavy move that doesn't root (the uppercut) costs nothing either: its thrower keeps their momentum.
	-- Nor does any M1 (2026-11-16): the puncher keeps running (capped at Punch.MoveSpeed by their own
	-- movement) and is never pushed by their own hit.
	local heavy = HEAVY[punch.side]
	local keepsMomentum = (heavy ~= nil and heavy.cfg.Roots == false)
		or (heavy == nil and punch.step > 0)
	-- A LANDED momentum punch gives some of the puncher's speed to the hit (rework-13). Before
	-- it the puncher kept all of it and ran straight through the fighter they had just launched (measured
	-- 2026-11-29: 66 studs/s at the hit, 86 a moment later, past a target leaving at 63). A miss costs
	-- nothing here: the puncher carries on, which is what makes a sidestep near an edge matter.
	local landedKeep = (CombatConfig.Punch :: any).LandedSpeedKeep
	-- They were hit themselves after their swing had landed, and are flying or stunned from that. Nothing more to pay.
	local hitSince = (lastHitAt[punch.attacker] or -math.huge) >= punch.pressedAt
	if hitSince then
		return
	end
	if punch.hits > 0 and not punch.repelled and punch.kind == "momentum" and landedKeep < 1 then
		Knit.GetService("KnockbackService"):Launch(punch.attacker, 0, 0, 0, 0, landedKeep, true)
	end
	if not punch.repelled and not keepsMomentum then
		local flat = punch.flat or Vector3.new(0, 0, -1)
		local pushX, pushZ, keep =
			Combat.punchAftermath(punchCfg, punch.hits, punch.awayX, punch.awayZ, flat.X, flat.Z)
		Knit.GetService("KnockbackService"):Launch(punch.attacker, pushX, pushZ, 0, 0, keep, true)
	end
end

-- Could this swing reach this target right now? Fills in why not.
local function reaches(
	punch: Punch,
	origin: Vector3,
	flat: Vector3,
	at: Vector3,
	everyone: { Instance }
): (boolean, string?)
	local inside, why = Combat.inHitbox(
		punch.cfg,
		origin.X,
		origin.Y,
		origin.Z,
		flat.X,
		flat.Z,
		at.X,
		at.Y,
		at.Z,
		punch.side
	)
	if not inside then
		return false, why
	end
	if not bodyInView(origin, at, everyone) then
		return false, "blocked"
	end
	return true, nil
end

-- One frame of a live swing: who has it just reached? It looks back over every moment since the last
-- look (Combat.contactWindow), not only this frame, using where the server saw both bodies at each of
-- those moments: the attacker as it was, the target rewound for what the attacker saw. So contact
-- between two server frames counts, and so does a crossing in the short grace before the active frames.
local function sample(self: any, punch: Punch, root: BasePart, now: number)
	local flat = flatLook(root)
	if not flat then
		return
	end
	punch.flat = flat
	punch.origin = root.Position
	if not punch.sampled then
		punch.sampled = true
		sendDebug(self, punch, "active")
	end
	if punch.wild then
		return
	end
	local from, to = Combat.contactWindow(
		punchCfg,
		punch.acceptedAt,
		punch.activeFrom,
		punch.activeUntil,
		punch.checkedTo,
		now
	)
	if not from or not to then
		return
	end
	punch.checkedTo = to
	local audit = Knit.GetService("SpeedAuditService")
	local clash = Knit.GetService("ClashService")
	local everyone: { Instance } = CollectionService:GetTagged(Combatants.TAG)
	local times = Combat.sweepTimes(from, to, punchCfg.SweepStep)
	local attackerAt: { Vector3? } = {}
	for index, moment in times do
		attackerAt[index] = audit:PositionAtTime(punch.attacker, moment)
	end
	-- The list holds each target once, and `reached` keeps it to once across the whole window.
	for _, target in Combatants.all() do
		if
			target == punch.attacker
			or punch.reached[target]
			or not self:CanFight(punch.attacker, target)
		then
			continue
		end
		local targetPlayer = Combatants.playerOf(target)
		-- The bot leaves players alone until they finish the tutorial.
		if
			not punch.player
			and targetPlayer
			and not Knit.GetService("TutorialService"):IsReady(targetPlayer)
		then
			continue
		end
		local samples: { Combat.SweepSample } = {}
		local seen: { { Vector3 } } = {}
		for index, moment in times do
			local a = attackerAt[index]
			local b = audit:PositionAtTime(target, moment - punch.rewind)
			if a and b then
				table.insert(
					samples,
					{ ax = a.X, ay = a.Y, az = a.Z, tx = b.X, ty = b.Y, tz = b.Z }
				)
				table.insert(seen, { a, b })
			end
		end
		if #samples == 0 then
			continue
		end
		punch.tested[target] = seen[#seen][2]
		-- The swing's own hitbox (punch.cfg): a heavy move's reach and arc, not the plain punch's.
		local found, why = Combat.sweepReach(
			punch.cfg,
			samples,
			flat.X,
			flat.Z,
			punch.side,
			function(index: number): boolean
				return bodyInView(seen[index][1], seen[index][2], everyone)
			end
		)
		if not found then
			punch.reasons[target] = why or "range"
			continue
		end
		local hitFrom, at = seen[found][1], seen[found][2]
		punch.reached[target] = true
		punch.reasons[target] = "reached"
		-- A validated attack on someone in a clash bounces off. It does nothing else.
		if clash:IsIn(target) then
			punch.reasons[target] = "repelled"
			if clash:Repel(punch.attacker, target) then
				punch.repelled = true
			end
			continue
		end
		local targetPing = if targetPlayer then targetPlayer:GetNetworkPing() else 0
		table.insert(punch.contacts, {
			target = target,
			at = at,
			from = hitFrom,
			decideAt = os.clock() + Clash.holdSeconds(
				clashCfg,
				punch.activeFrom - punch.acceptedAt,
				punch.ping,
				targetPing
			),
		})
	end
end

-- Do these two punches qualify as a clash? Their strikes have to be at the same moment, on the same
-- rule for everyone, and the other swing has to really reach back. If so, both swings end here.
local function tryClash(self: any, punch: Punch, target: Model): boolean
	local other = punches[target]
	if not other or other.wild or punch.wild or HEAVY[punch.side] or HEAVY[other.side] then
		return false
	end
	if not Clash.simultaneous(clashCfg, punch.impactAt, other.impactAt, punch.ping, other.ping) then
		return false
	end
	local clash = Knit.GetService("ClashService")
	if not clash:CanPair(punch.attacker, target) then
		return false
	end
	local otherRoot = Combatants.rootOf(target)
	local otherFlat = otherRoot and flatLook(otherRoot)
	local at = Knit.GetService("SpeedAuditService"):PositionAt(punch.attacker, other.rewind)
	if not otherRoot or not otherFlat or not at then
		return false
	end
	local everyone: { Instance } = CollectionService:GetTagged(Combatants.TAG)
	local inside, why = reaches(other, otherRoot.Position, otherFlat, at, everyone)
	if not inside then
		trace(
			`{punch.attacker.Name} and {target.Name} no clash: {target.Name} doesn't reach back, {why}`
		)
		return false
	end
	punches[punch.attacker] = nil
	punches[target] = nil
	sendResult(self, punch, "clash")
	sendResult(self, other, "clash")
	clash:Begin(punch.attacker, target)
	return true
end

local function hasContactOn(punch: Punch, target: Model): boolean
	for _, contact in punch.contacts do
		if contact.target == target then
			return true
		end
	end
	return false
end

-- Settles everyone this swing has reached. Returns false if the swing has ended here.
local function settleContacts(self: any, punch: Punch, now: number): boolean
	local clash = Knit.GetService("ClashService")
	for index = #punch.contacts, 1, -1 do
		local contact = punch.contacts[index]
		local target = contact.target
		if tryClash(self, punch, target) then
			return false
		end
		-- FIRST TO LAND WINS: a swing of theirs that has reached us too is weighed against this one (Combat.firstToLand).
		-- Theirs due first: this one waits, and their hit cancels it. An exact tie: neither lands.
		local other = punches[target]
		local verdict = if other and hasContactOn(other, punch.attacker)
			then Combat.firstToLand(punch.impactAt, other.impactAt)
			else "a"
		if verdict == "neither" and other then
			trace(
				`{punch.attacker.Name} and {target.Name} struck at the same moment: neither lands`
			)
			punches[punch.attacker] = nil
			punches[target] = nil
			sendResult(self, punch, "cancelled")
			sendResult(self, other, "cancelled")
			return false
		end
		local beaten = verdict == "b"
		if now >= contact.decideAt and not beaten then
			table.remove(punch.contacts, index)
			if clash:IsIn(target) then
				punch.reasons[target] = "repelled"
				if clash:Repel(punch.attacker, target) then
					punch.repelled = true
				end
			elseif Combatants.isAlive(target) then
				landHit(self, punch, target, contact.at, contact.from)
			end
		end
	end
	return true
end

-- FIRST TO LAND WINS (Combat.punchCancelled): hit since pressing it, and it has not landed yet? Then it is
-- over: no damage, no knockback, and every screen stops its swing ("cancelled"). True if it ended here.
local function beatenToIt(self: any, punch: Punch): boolean
	local attacker = punch.attacker
	if Combat.punchCancelled(punchCfg, punch.pressedAt, lastHitAt[attacker], punch.hits > 0) then
		trace(`{attacker.Name} {punch.side} punch cancelled: hit first`)
		punches[attacker] = nil
		sendResult(self, punch, "cancelled")
		return true
	end
	return false
end

-- A step's first half for one swing: is it still on, and who has it reached since the last look?
local function stepPunch(self: any, punch: Punch, now: number)
	local attacker = punch.attacker
	if beatenToIt(self, punch) then
		return
	end
	if
		(punch.player and punch.player.Character ~= attacker) or not Combatants.isAlive(attacker)
	then
		trace(`{attacker.Name} punch dropped: attacker gone at impact`)
		punches[attacker] = nil
		return
	end
	-- A swing doesn't land from inside a stun, unless it has already landed (it won; the rest of it goes on).
	if attacker:GetAttribute("HT_Stunned") ~= nil and punch.hits == 0 then
		trace(`{attacker.Name} {punch.side} punch dropped: stunned`)
		punches[attacker] = nil
		sendResult(self, punch, "cancelled")
		return
	end
	local root = Combatants.rootOf(attacker)
	if not root then
		punches[attacker] = nil
		return
	end
	-- A slow frame can't skip a swing, or the end of one: looking continues until the whole window has
	-- been looked at, however late the frame.
	if
		now >= punch.activeFrom
		and (not punch.sampled or (punch.checkedTo or -math.huge) < punch.activeUntil)
	then
		sample(self, punch, root, now)
	end
end

-- A step's second half for one swing: what it has reached lands, unless a swing that landed earlier in this
-- same step has just cancelled it.
local function settlePunch(self: any, punch: Punch, now: number)
	if beatenToIt(self, punch) then
		return
	end
	if not settleContacts(self, punch, now) then
		return
	end
	if now >= punch.activeUntil and #punch.contacts == 0 then
		finishPunch(self, punch)
	end
end

-- Earliest strike first, so who's beaten by whom comes from when the swings land, whatever order
-- the server happened to hear about them. Every swing looks for contact before any lands, so two swings
-- that reach each other in the same step are both seen and weighed by Combat.firstToLand.
local function stepAll(self: any)
	if next(punches) == nil then
		return
	end
	local now = os.clock()
	local order: { Punch } = {}
	for _, punch in punches do
		table.insert(order, punch)
	end
	table.sort(order, function(a: Punch, b: Punch)
		if a.impactAt ~= b.impactAt then
			return a.impactAt < b.impactAt
		end
		return a.attacker.Name < b.attacker.Name
	end)
	for _, punch in order do
		if punches[punch.attacker] == punch then
			stepPunch(self, punch, now)
		end
	end
	for _, punch in order do
		if punches[punch.attacker] == punch then
			settlePunch(self, punch, now)
		end
	end
end

-- Starts a swing. A new swing on the same attacker closes the old one first.
local function startPunch(
	self: any,
	attacker: Model,
	player: Player?,
	side: string,
	now: number,
	windup: number,
	ping: number,
	wild: boolean,
	cfg: any?,
	step: number?,
	power: number?,
	kind: HitRules.Kind?,
	outcome: HitRules.Outcome?,
	timing: HitRules.Timing?
)
	local old = punches[attacker]
	if old then
		finishPunch(self, old)
	end
	local oneWay = math.clamp(ping / 2, 0, punchCfg.MaxRewindSeconds)
	punches[attacker] = {
		attacker = attacker,
		player = player,
		side = side,
		pressedAt = now - oneWay,
		impactAt = now - oneWay + windup,
		acceptedAt = now,
		activeFrom = now + windup,
		activeUntil = now + windup + (if timing then timing.active else punchCfg.ActiveSeconds),
		endlag = if timing then timing.name else nil,
		ping = ping,
		rewind = if player
			then math.clamp(ping + punchCfg.InterpolationSeconds, 0, punchCfg.MaxRewindSeconds)
			else 0,
		wild = wild,
		sampled = false,
		reached = {},
		contacts = {},
		reasons = {},
		tested = {},
		hits = 0,
		awayX = 0,
		awayZ = 0,
		repelled = false,
		cfg = cfg or punchCfg,
		step = step or 0,
		power = power or 1,
		kind = kind,
		outcome = outcome,
	}
end

--- Someone was just hit: any punch they're winding up is beaten.
--- Is either of these two mid-swing, with the swing still to be decided? A bump between them waits on it.
function CombatService:PunchPendingBetween(a: Model, b: Model): boolean
	local pa, pb = punches[a], punches[b]
	return (pa ~= nil and not pa.wild) or (pb ~= nil and not pb.wild)
end

--- Did a punch land between these two, either way round, at or after `since` (os.clock())?
function CombatService:HitBetweenSince(a: Model, b: Model, since: number): boolean
	local forA = pairHits[a]
	local at = forA and forA[b]
	return at ~= nil and at >= since
end

function CombatService:MarkHit(target: Model)
	lastHitAt[target] = os.clock()
	-- Held keys, a jump of their own, a dash attack under way: a hit ends them (MoveService).
	Knit.GetService("MoveService"):Interrupted(target)
	-- Getting hit cancels an attack skill being charged.
	local hitPlayer = Combatants.playerOf(target)
	local hitRecord = hitPlayer and records[hitPlayer]
	if hitRecord and hitRecord.chargeAt then
		hitRecord.chargeAt = nil
		hitRecord.chargeCancelled = true
		target:SetAttribute(CHARGE_ATTRIBUTE, nil)
	end
end

--- Sets a fighter's punch cooldown going, as if they'd just thrown one, with nothing extra owed. A
--- clash ends like this for both, so nobody comes out of one with a free swing.
function CombatService:PunchLockout(model: Model)
	local now = os.clock()
	local player = Combatants.playerOf(model)
	local record = player and records[player]
	if record then
		record.lastPunch = now
		record.recovery = 0
	end
	botLastSwing[model] = now
end

--- Tells everyone a hit landed, for the things only clients draw.
function CombatService:ConfirmHit(attacker: Model, target: Model, strength: number)
	self._hitConfirmed:FireAllClients(attacker, target, math.floor(strength))
end

--- A counter met this fighter's attack: the swing they have out is over, here and on every screen, and
--- nothing more of it lands.
function CombatService:CancelSwing(attacker: Model)
	local punch = punches[attacker]
	if punch then
		punch.countered = true
		punches[attacker] = nil
		sendResult(self, punch, "cancelled")
	end
end

--- A punch still in its startup is UPGRADED into another move (design/flow-plan.md, agreed 2026-12-06: Space during
--- it makes the uppercut, Shift the dash punch). It never happened: its lock, its cooldown, its side and the string
--- rest go back to what they were, and every other screen stops its swing ("upgraded"; its own player's client has
--- already moved on). False when there is no such punch: it struck already, was thrown in the air, or isn't a plain M1.
function CombatService:CancelStartup(attacker: Model, now: number): boolean
	local punch = punches[attacker]
	local undo = punch and punch.undo
	local slack = (CombatConfig.Input :: any).UpgradeSlack or 0
	if not punch or not undo or punch.hits > 0 or now > punch.activeFrom + slack then
		return false
	end
	punch.countered = true -- (as a countered swing: nothing more of it lands)
	punches[attacker] = nil
	local record = punch.player and records[punch.player]
	if record then
		record.lastPunch = undo.lastPunch
		record.recovery = undo.recovery
		record.nextSide = undo.nextSide
		record.restUntil = undo.restUntil
	end
	if punch.endlag then
		Knit.GetService("EndlagService"):Undo(attacker, punch.endlag, punch.acceptedAt)
	end
	self._punchResult:FireAllClients(attacker, "upgraded", punch.serial)
	trace(`{attacker.Name} {punch.side} punch upgraded in its startup`)
	return true
end

--- May this player start a swing right now (the punch cooldown at their class's pace, endlag, nothing
--- holding them)? MoveService asks before a move that is a swing.
function CombatService:CanSwing(player: Player, attacker: Model, now: number): boolean
	local record = recordFor(player)
	return Combat.cooldownReady(punchCfgFor(player), now, record.lastPunch, record.recovery)
		and not Knit.GetService("EndlagService"):IsBusy(attacker, now)
		and not Knit.GetService("KickService"):IsBusy(attacker)
end

--- Tells a player their swing was refused, so the one their client already showed stops.
function CombatService:RefuseSwing(player: Player, attacker: Model)
	self._punchResult:FireClient(player, attacker, "refused")
end

--- A rework move's swing, thrown for MoveService once it has checked the keys: the uppercut (`side`
--- "Uppercut", with a `power`), or a dash punch's strike (a punch side with a `kind` and an `outcome`).
--- It is a swing like any other from here: the same hit checks, block, counter and Bloodlust.
--- `player` is nil for a bot's (design/bot-links-plan.md): its string starts over, as a player's does.
function CombatService:ThrowMove(
	player: Player?,
	attacker: Model,
	side: string,
	windup: number,
	kind: HitRules.Kind?,
	outcome: HitRules.Outcome?,
	power: number?,
	since: number? -- when its own player threw it, if this server waited (a dash punch): its recovery counts from then
)
	local now = os.clock()
	local heavy = HEAVY[side]
	local step = if kind then punchCfg.ComboHits else 0
	if player then
		local record = recordFor(player)
		record.lastPunch = since or now
		record.recovery = 0
		record.nextStep = 1
	else
		botLastSwing[attacker] = since or now
		botSteps[attacker] = 1
	end
	self._punchStarted:FireAllClients(attacker, side, step, windup, kind, 0)
	Knit.GetService("EndlagService")
		:Start(
			attacker,
			if heavy then side else "Punch",
			since or now,
			windup + punchCfg.ActiveSeconds
		)
	trace(
		`{attacker.Name} {side} thrown (move): power {power or 1}, launch {if outcome
			then math.floor(outcome.launch)
			else "arc"}`
	)
	startPunch(
		self,
		attacker,
		player,
		side,
		now,
		windup,
		if player then player:GetNetworkPing() else 0,
		false,
		if heavy
			then heavy.hitbox
			elseif outcome then HitRules.hitArea(punchCfg :: any, outcome)
			else nil,
		step,
		power,
		kind,
		outcome
	)
	punches[attacker].lockAt = since
end

--- A rework move that is not a swing lands on `target` (a slam's area, the delayed strike's impact): stun
--- and stagger, never a launch. The same block and counter rule as every hit. `gain` is the Bloodlust it is
--- worth; `opening` makes it a finisher opening. Returns "hit", "block" or "counter", or nil if it can't land.
function CombatService:MoveHit(
	attacker: Model,
	target: Model,
	hitstun: number,
	staggerAmount: number,
	away: Vector3,
	gain: number,
	opening: boolean?,
	breaksGuard: boolean?
): string?
	if
		target == attacker
		or not Combatants.isAlive(target)
		or not Combatants.isAlive(attacker)
		or not self:CanFight(attacker, target)
	then
		return nil
	end
	local stagger = Knit.GetService("StaggerService")
	local defence = Knit.GetService("MoveService")
		:Defend(attacker, target, 0, staggerAmount, hitstun, away, breaksGuard)
	if defence.result == "block" or defence.result == "counter" then
		return defence.result
	end
	-- A guard break lands in full, with the break's own stagger and stun on top.
	staggerAmount, hitstun = defence.stagger, defence.hitstun
	stagger:AddAmount(target, staggerAmount)
	self:MarkHit(target)
	notePairHit(attacker, target, os.clock())
	Knit.GetService("RoundService"):NoteHit(target, attacker)
	local status = Knit.GetService("StatusService")
	status:Shatter(target)
	if hitstun > 0 then
		status:Stun(target, hitstun)
	end
	local ultimate = Knit.GetService("UltimateService")
	ultimate:Gain(attacker, target, gain)
	if opening then
		ultimate:OpenWindow(attacker, target, math.huge)
	end
	self._hitConfirmed:FireAllClients(attacker, target, 0)
	trace(`{attacker.Name} move hit {target.Name}: stun {hitstun}, stagger {staggerAmount}`)
	return "hit"
end

--- ONE hit of a kit special (SpecialService decides who it reaches and when) lands on `target`. `spec`:
--- away (the flat unit way it throws), launch (studs/s; 0 for a hit that only stuns and staggers), up (lift),
--- hitstun, stagger, gain (Bloodlust), breaksGuard and ownHit (its effect is its hit on screen: no punch burst or
--- punch sound on the target). It is a hit like any other: refused between fighters
--- who may not fight, and it goes through the one block / guard-break / counter rule first.
--- Returns "hit", "break", "block" or "counter", or nil if it can't land.
function CombatService:Strike(attacker: Model, target: Model, spec: { [string]: any }): string?
	if
		target == attacker
		or not Combatants.isAlive(target)
		or not Combatants.isAlive(attacker)
		or not self:CanFight(attacker, target)
	then
		return nil
	end
	local away: Vector3 = spec.away
	local launch: number = spec.launch or 0
	local defence = Knit.GetService("MoveService"):Defend(
		attacker,
		target,
		launch,
		spec.stagger or 0,
		spec.hitstun or 0,
		away,
		spec.breaksGuard
	)
	if defence.result == "block" or defence.result == "counter" then
		return defence.result
	end
	Knit.GetService("StaggerService"):AddAmount(target, defence.stagger)
	self:MarkHit(target)
	notePairHit(attacker, target, os.clock())
	Knit.GetService("RoundService"):NoteHit(target, attacker)
	local status = Knit.GetService("StatusService")
	local up = spec.up or 0
	-- Frozen in ice (the Frost kit's Frostbite): the hit breaks it, and throws them harder for it.
	if status:Shatter(target) then
		local bonus = (CombatConfig.Specials :: any).FrostDash.ShatterBonus
		launch, up = Combat.shatter(launch, up, bonus, (rules :: any).SkillLaunchCeiling)
	end
	launch = math.min(launch, (rules :: any).SkillLaunchCeiling) -- the skills' ceiling
	-- In a move that shrugs one hit off (the Bruiser's charge): this one throws them only a share as hard.
	local armored = Knit.GetService("AbilityService"):TakeArmor(target)
	if armored then
		launch *= armored
		up *= armored
	end
	if launch > 0 or up > 0 then
		status:Unstun(target)
		Knit.GetService("KnockbackService"):Launch(target, away.X * launch, away.Z * launch, up, up)
	end
	if defence.hitstun > 0 then
		status:Stun(target, defence.hitstun)
	end
	local ultimate = Knit.GetService("UltimateService")
	ultimate:Gain(attacker, target, spec.gain or 0)
	ultimate:OpenWindow(attacker, target, launch)
	-- (`ownHit`: the special shows its own hit, like the Trickster's bombs: no punch burst or punch sound on top)
	self._hitConfirmed:FireAllClients(
		attacker,
		target,
		math.floor(launch),
		nil,
		spec.ownHit == true
	)
	trace(
		`{attacker.Name} special hit {target.Name}: {defence.result}, launch {math.floor(launch)}, stagger {math.floor(
			defence.stagger
		)}`
	)
	return if defence.result == "break" then "break" else "hit"
end

--- Is this bot past the rest after its string's last punch (Combat.restOver)? Its uppercut waits for it as its punch does.
function CombatService:BotRestOver(model: Model, now: number): boolean
	return Combat.restOver(botRestUntil[model], now)
end

--- What a round's fill bot may know of a fighter's fight right now (Core/BotMind), as a person watching would:
--- whether a swing of theirs is out (its windup shows), and who holds them in a string.
function CombatService:BotSees(model: Model): (boolean, Model?)
	local hold = holdAhead[model]
	return punches[model] ~= nil, if hold then hold.by else nil
end

--- A bot's own string as it stands: whether its next punch would be the string's last (the finisher), and whether
--- it is resting after a string.
function CombatService:BotString(model: Model): (boolean, boolean)
	local now = os.clock()
	local step = Combat.comboStep(punchCfg :: any, botSteps[model], now, botLastComboHit[model])
	return step >= punchCfg.ComboHits, not Combat.restOver(botRestUntil[model], now)
end

--- A punch by the test bot, which its own brain decides to throw. The same hit rules as a player's,
--- but slower to land so it can be dodged. A `wild` swing goes wide and hits nobody, and pays for the
--- miss like anyone else.
---
--- A round's fill bot (`fill`, design/bots/ai-rework-plan.md section 8) throws as a player does: at running speed the
--- tap is the one running punch (its speed measured here, as for a player: SpeedAuditService), and with no extra
--- windup (TestBot.ExtraWindup is the test bot's handicap, not theirs).
function CombatService:PunchAs(model: Model, wild: boolean?, fill: boolean?)
	local now = os.clock()
	-- A stunned bot can't punch any more than a stunned player can.
	if model:GetAttribute("HT_Stunned") ~= nil then
		return
	end
	-- Nor in the rest after its string's last punch.
	if not Combat.restOver(botRestUntil[model], now) then
		return
	end
	local side = Combat.comboSwing(punchCfg, botSides[model] or "Right", now, botLastSwing[model])
	if fill then
		local vx, vz = Knit.GetService("SpeedAuditService"):GetVelocity(model)
		local speed = HitRules.creditedSpeed(rules, math.sqrt(vx * vx + vz * vz))
		if HitRules.kind(rules, speed) == "momentum" then
			local timing = HitRules.timing(
				CombatConfig.Timing,
				"momentum",
				punchCfg.ComboHits,
				punchCfg.ComboHits
			)
			botLastSwing[model] = now
			botSides[model] = Combat.nextSwing(side)
			botSteps[model] = 1 -- a running punch never advances the string: it starts over
			self._punchStarted:FireAllClients(model, side, punchCfg.ComboHits, nil, "momentum", 0)
			startPunch(
				self,
				model,
				nil,
				side,
				now,
				timing.startup,
				0,
				wild == true,
				nil,
				punchCfg.ComboHits,
				nil,
				"momentum",
				HitRules.outcome(rules, "momentum", punchCfg.ComboHits, punchCfg.ComboHits, speed),
				timing
			)
			return
		end
	end
	local step = Combat.comboStep(punchCfg :: any, botSteps[model], now, botLastComboHit[model])
	botLastSwing[model] = now
	botSides[model] = Combat.nextSwing(side)
	self._punchStarted:FireAllClients(model, side, step)
	local windup = punchCfg.Windup + (if fill then 0 else GameConfig.TestBot.ExtraWindup)
	-- Its recovery is locked like a player's (design/bot-links-plan.md): a missed punch holds back the bot's dash and
	-- jump, and a landed one lets them cut it (the hit-confirm cancel). Its next punch keeps its own pace.
	Knit.GetService("EndlagService"):Start(model, "Punch", now, windup + punchCfg.ActiveSeconds)
	startPunch(
		self,
		model,
		nil,
		side,
		now,
		windup,
		0,
		wild == true,
		nil,
		step,
		nil,
		-- Bots throw the chain only, on the same rules as a player's tap.
		"chain",
		HitRules.outcome(rules, "chain", step, punchCfg.ComboHits, 0)
	)
end

--- When this bot's last swing landed (os.clock()), or nil after one that missed (DummyService's links).
function CombatService:BotLandedAt(model: Model): number?
	return botLandedAt[model]
end

--- Would this bot's next punch be its string's last hit?
function CombatService:BotLastHitNext(model: Model, now: number): boolean
	local step = Combat.comboStep(punchCfg :: any, botSteps[model], now, botLastComboHit[model])
	return step >= punchCfg.ComboHits
end

function CombatService:KnitInit()
	self._punchRequest = Net.server("PunchRequest")
	self._skillChargeStart = Net.server("SkillChargeStart")
	self._uppercutRequest = Net.server("UppercutRequest")
	self._cycloneRequest = Net.server("CycloneRequest")
	self._kitSwingRequest = Net.server("KitSwingRequest")
	self._punchStarted = Net.server("PunchStarted")
	self._hitConfirmed = Net.server("HitConfirmed")
	self._punchResult = Net.server("PunchResult")
	self._punchDebug = Net.server("PunchDebug")
	-- Server-side: a player's ordinary punch was accepted (attacker, player). The lobby's bell listens (2026-11-20).
	self.PunchThrown = Instance.new("BindableEvent")
end

function CombatService:KnitStart()
	-- The checks every swing request shares. Returns the attacker, or nil after saying why not. Any
	-- argument the request carried has already been taken off: what is left must be nothing.
	-- `wanted` is "Skill" for a kit's attack skill, which a landed punch's recovery lets through (the hit-confirm cancel,
	-- design/flow-plan.md); nil for a punch.
	local function acceptable(
		player: Player,
		record: PunchRecord,
		now: number,
		wanted: string?,
		...
	): Model?
		-- Rate limit before anything else, so a flood costs almost nothing.
		if not Combat.takeToken(record.bucket, now, punchCfg.RequestsPerSecondLimit) then
			record.refused += 1
			-- Told, so the swing their client already shows stops (a swing that could never hit looked like one
			-- passing through people). Through the presses' limit, so a flood isn't answered either.
			trace(`{player.Name} refused: too many requests`)
			if
				player.Character
				and Combat.takeToken(record.holdBucket, now, punchCfg.HoldsPerSecondLimit)
			then
				self._punchResult:FireClient(player, player.Character, "refused", record.answering)
			end
			return nil
		end
		if select("#", ...) ~= 0 then
			record.refused += 1
			trace(`{player.Name} refused: unexpected arguments`)
			return nil
		end
		local attacker = player.Character
		if not attacker or not Combatants.isAlive(attacker) then
			trace(`{player.Name} refused: no living character`)
			return nil
		end
		-- Held on a spawn through a round's countdown.
		if attacker:GetAttribute("HT_RoundHold") then
			trace(`{player.Name} refused: round countdown`)
			self._punchResult:FireClient(player, attacker, "refused", record.answering)
			return nil
		end
		-- In an ultimate (either side of it): nothing else.
		if Knit.GetService("UltimateService"):IsBusy(attacker) then
			trace(`{player.Name} refused: in an ultimate`)
			self._punchResult:FireClient(player, attacker, "refused", record.answering)
			return nil
		end
		-- Stunned (a punch of someone's string, or ice): nothing at all.
		if attacker:GetAttribute("HT_Stunned") ~= nil then
			trace(`{player.Name} refused: stunned`)
			self._punchResult:FireClient(player, attacker, "refused", record.answering)
			return nil
		end
		-- Blocking (F held, MoveService): no regular attacks.
		if attacker:GetAttribute("HT_Blocking") ~= nil then
			trace(`{player.Name} refused: blocking`)
			self._punchResult:FireClient(player, attacker, "refused", record.answering)
			return nil
		end
		if Knit.GetService("KickService"):IsBusy(attacker) then
			trace(`{player.Name} refused: stunned or in a clash`)
			self._punchResult:FireClient(player, attacker, "refused", record.answering)
			return nil
		end
		local endlag = Knit.GetService("EndlagService")
		-- A landed punch waives both the punch's cooldown and the lock for a kit skill; a plain dash's end only its own
		-- lock (Input.DashEndCancels, design/flow-plan.md rule C3), so "punch, dash, skill" can't skip the cooldown.
		local byHit = wanted ~= nil and endlag:CancelsByHit(attacker, wanted)
		local cancel = wanted ~= nil and endlag:Cancels(attacker, wanted, now)
		if
			not byHit
			and not Combat.cooldownReady(
				punchCfgFor(player),
				now,
				record.lastPunch,
				record.recovery
			)
		then
			record.refused += 1
			trace(`{player.Name} refused: cooldown`)
			self._punchResult:FireClient(player, attacker, "refused", record.answering)
			return nil
		end
		-- Still recovering from the last move (Core/Endlag): nothing new starts.
		if not cancel and endlag:IsBusy(attacker, now) then
			record.refused += 1
			trace(`{player.Name} refused: endlag`)
			self._punchResult:FireClient(player, attacker, "refused", record.answering)
			return nil
		end
		return attacker
	end

	-- Is this body off the floor? A short ray down from its root, ignoring every fighter.
	local function airborne(attacker: Model): boolean
		local root = Combatants.rootOf(attacker)
		if not root then
			return false
		end
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = CollectionService:GetTagged(Combatants.TAG)
		params.IgnoreWater = true
		return workspace:Raycast(root.Position, Vector3.new(0, -4.5, 0), params) == nil
	end

	self._punchRequest.OnServerEvent:Connect(function(player: Player, ...)
		local record = recordFor(player)
		local now = os.clock()
		record.sent += 1
		record.answering = record.sent
		if FeelTap.on then
			FeelTap.note(
				"heard",
				{ remote = "PunchRequest", who = player.Name, serial = record.sent }
			)
		end
		local attacker = acceptable(player, record, now, nil, ...)
		if
			attacker
			and player:GetAttribute("HT_NoCooldowns") ~= true -- free practice with the switch on: no rest either
			and not Combat.restOver(record.restUntil, now, punchCfg.CooldownTolerance)
		then
			-- The rest after the string's last punch (design/cooldowns-plan.md piece 1): no punch of the M1 family.
			record.refused += 1
			trace(`{player.Name} refused: string rest`)
			self._punchResult:FireClient(player, attacker, "refused", record.answering)
			attacker = nil
		end
		record.answering = nil
		if not attacker then
			return
		end
		-- What the record was before this punch, so an upgrade in its startup can put it back (CancelStartup).
		local undo = {
			lastPunch = record.lastPunch,
			recovery = record.recovery,
			nextSide = record.nextSide,
			restUntil = record.restUntil,
		}
		-- Everything is marked before the wait, so a second request can't pass the same check.
		local side = Combat.comboSwing(punchCfg, record.nextSide, now, record.lastPunch)
		local air = airborne(attacker)
		-- What comes out (Core/HitRules) is decided here, from how fast the attacker is really travelling
		-- (SpeedAuditService, never the client's word). It goes on the press: nothing is held (design/flow-plan.md).
		local vx, vz = Knit.GetService("SpeedAuditService"):GetVelocity(attacker)
		local speed = HitRules.creditedSpeed(rules, math.sqrt(vx * vx + vz * vz))
		local kind = HitRules.kind(rules, speed)
		-- A momentum punch is one launching punch. In the air a chain punch is the air punch,
		-- always the string's first.
		local step = if kind ~= "chain"
			then punchCfg.ComboHits
			elseif air then 1
			else Combat.comboStep(punchCfg :: any, record.nextStep, now, record.lastComboHit)
		local profile = profileOf(player)
		local outcome = Moves.classOutcome(
			profile,
			HitRules.outcome(rules, kind, step, punchCfg.ComboHits, speed),
			(rules :: any).LaunchCeiling
		)
		-- Its startup, active time and recovery, by what kind of punch it is (Config/CombatConfig.Timing).
		local timing = HitRules.timing(CombatConfig.Timing, kind, step, punchCfg.ComboHits)
		local windupPace, recoveryPace = HitRules.pace(profile, kind, air, step)
		local windup = (if air then punchCfg.AirWindup else timing.startup) * windupPace
		record.lastPunch = now
		record.recovery = 0
		record.nextSide = Combat.nextSwing(side)
		-- (the last value is which of its player's punches this is: its own client ignores the start of one it has
		-- already taken back for an upgrade, design/flow-plan.md)
		self._punchStarted:FireAllClients(attacker, side, step, nil, kind, 0, record.sent)
		self.PunchThrown:Fire(attacker, player)
		trace(
			`{player.Name} {side} thrown: {kind}, step {step}, speed {math.floor(speed)}, launch {math.floor(
				outcome.launch
			)}{if air then " (air)" else ""}`
		)
		-- (The lock leaves out a single hit's own longer startup: after a miss a client far away still counts the hits differently,
		-- and its next punch was refused. It waits its full time itself.)
		local lockPace = HitRules.pace(profile, kind, air)
		Knit.GetService("EndlagService"):Start(
			attacker,
			timing.name,
			now,
			(if air then punchCfg.AirWindup else timing.startup) * lockPace
				+ HitRules.lead(timing, 0, recoveryPace)
		)
		-- The string's last punch owes a rest once its lock is over (nil for every other punch).
		record.restUntil = Combat.stringRestEnds(
			punchCfg :: any,
			kind,
			air,
			step,
			Knit.GetService("EndlagService"):BusyUntil(attacker)
		)
		startPunch(
			self,
			attacker,
			player,
			side,
			now,
			windup,
			player:GetNetworkPing(),
			false,
			HitRules.hitArea(punchCfg :: any, outcome),
			step,
			nil,
			kind,
			outcome,
			timing
		)
		punches[attacker].serial = record.sent
		-- On the floor it can still become the uppercut or the dash punch while it winds up (design/flow-plan.md).
		if not air then
			punches[attacker].undo = undo
		end
	end)

	-- "I've started charging my attack skill": the start of the hold, on the server's clock.
	self._skillChargeStart.OnServerEvent:Connect(function(player: Player, ...)
		local record = recordFor(player)
		local now = os.clock()
		if not Combat.takeToken(record.bucket, now, punchCfg.RequestsPerSecondLimit) then
			record.refused += 1
			return
		end
		local attacker = player.Character
		if
			select("#", ...) ~= 0
			or not attacker
			or not Combatants.isAlive(attacker)
			or attacker:GetAttribute("HT_Stunned") ~= nil
		then
			return
		end
		record.chargeAt = now
		record.chargeCancelled = nil
		-- Everyone else sees the wind-up: the swing of the skill this kit gives, drawn back and held.
		local abilities = Knit.GetService("AbilityService")
		local book: any = Abilities
		local kitAttack = (book.Kits[abilities:KitOf(player)] or book.Kits[book.DefaultKit]).attack.id
		if HEAVY[kitAttack] then
			attacker:SetAttribute(CHARGE_ATTRIBUTE, kitAttack)
			-- Never left showing: a charge can't outlast its longest hold.
			task.delay(holdCfg.MaxHoldSeconds + 0.5, function()
				if record.chargeAt == now and attacker.Parent then
					attacker:SetAttribute(CHARGE_ATTRIBUTE, nil)
				end
			end)
		end
	end)

	-- An attack skill released: its own cooldown on top of the punch's.
	local function heavy(side: string, player: Player, ...)
		local move = HEAVY[side]
		local record = recordFor(player)
		local now = os.clock()
		local chargeAt, cancelled = record.chargeAt, record.chargeCancelled
		record.chargeAt, record.chargeCancelled = nil, nil
		if player.Character then
			player.Character:SetAttribute(CHARGE_ATTRIBUTE, nil)
		end
		local attacker = acceptable(player, record, now, "Skill", ...)
		if not attacker then
			return
		end
		-- Hit while charging: the charge is gone, and nothing is thrown.
		if cancelled then
			trace(`{player.Name} {side} cancelled: hit while charging`)
			self._punchResult:FireClient(player, attacker, "cancelled")
			return
		end
		local lastHeavy = record.lastHeavy or {}
		record.lastHeavy = lastHeavy
		local last = lastHeavy[side]
		if
			last
			and now - last < move.cfg.Cooldown - punchCfg.CooldownTolerance
			and player:GetAttribute("HT_NoCooldowns") ~= true -- free practice: no cooldown
		then
			record.refused += 1
			trace(`{player.Name} refused: {side} cooldown`)
			self._punchResult:FireClient(player, attacker, "refused")
			return
		end
		lastHeavy[side] = now
		record.lastPunch = now
		record.recovery = 0
		-- How long it was held changes nothing about it (the user, 2026-11-15: no timing).
		local held = if chargeAt then now - chargeAt else 0
		local windup = holdCfg.ReleaseWindup
		if move.cfg.Roots ~= false then
			attacker:SetAttribute(KICK_WINDUP_ATTRIBUTE, true)
			task.delay(windup + move.cfg.RootAfter, function()
				if attacker.Parent then
					attacker:SetAttribute(KICK_WINDUP_ATTRIBUTE, nil)
				end
			end)
		end
		self._punchStarted:FireAllClients(attacker, side, 0, windup)
		trace(`{player.Name} {side} released after {string.format("%.2f", held)} s`)
		local cast = move.cfg.Cast
		Knit.GetService("EndlagService"):Start(
			attacker,
			side,
			now,
			windup + punchCfg.ActiveSeconds + (if cast then cast.Lead or 0 else 0)
		)
		-- A swing with a cast is not a swing: what happens after the windup is the cast's. The hold was the
		-- wind-up, so it strikes after only the release windup.
		if cast then
			local released = table.clone(move.cfg)
			released.Windup = windup
			Knit.GetService("SkillCastService"):Start(attacker, side, released)
			return
		end
		startPunch(
			self,
			attacker,
			player,
			side,
			now,
			windup,
			player:GetNetworkPing(),
			false,
			move.hitbox,
			0
		)
	end
	-- A kit's attack skill: only someone wearing a kit with it can throw it.
	local function kitHeavy(side: string, player: Player, ...)
		local skill = HEAVY[side].skill
		if skill and not Knit.GetService("AbilityService"):HasSkill(player, skill) then
			trace(`{player.Name} refused: no {skill} in their kit`)
			return
		end
		heavy(side, player, ...)
	end
	self._uppercutRequest.OnServerEvent:Connect(function(player: Player, ...)
		kitHeavy("Uppercut", player, ...)
	end)
	self._cycloneRequest.OnServerEvent:Connect(function(player: Player, ...)
		kitHeavy("Cyclone", player, ...)
	end)
	-- A newer kit's attack skill. The request names nothing: the server looks up which swing the kit
	-- this player is wearing gives, if any.
	self._kitSwingRequest.OnServerEvent:Connect(function(player: Player, ...)
		local side = Knit.GetService("AbilityService"):KitSwingOf(player)
		if side and HEAVY[side] then
			kitHeavy(side, player, ...)
		end
	end)

	RunService.Heartbeat:Connect(function()
		stepAll(self)
	end)

	-- Studio only: how work/test-harness throws the bot's punch, or starts a clash, on cue.
	if RunService:IsStudio() then
		workspace:GetAttributeChangedSignal("HT_TestPunch"):Connect(function()
			local name = workspace:GetAttribute("HT_TestPunch")
			local model = name and workspace:FindFirstChild(name)
			if model and model:IsA("Model") then
				self:PunchAs(model)
			end
		end)
		workspace:GetAttributeChangedSignal("HT_TestClash"):Connect(function()
			local names = workspace:GetAttribute("HT_TestClash")
			if not names then
				return
			end
			local first, second = string.match(names, "^(.+)|(.+)$")
			local a = first and workspace:FindFirstChild(first)
			local b = second and workspace:FindFirstChild(second)
			if a and b then
				Knit.GetService("ClashService"):Begin(a, b)
			end
		end)
	end

	Players.PlayerRemoving:Connect(function(player)
		records[player] = nil
	end)

	local function onCharacter(character: Model)
		CollectionService:AddTag(character, Combatants.TAG)
		Knit.GetService("StaggerService"):Reset(character)
	end
	local function onPlayer(player: Player)
		player.CharacterAdded:Connect(onCharacter)
		if player.Character then
			onCharacter(player.Character)
		end
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
end

return CombatService
