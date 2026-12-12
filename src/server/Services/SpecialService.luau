--!strict
-- SpecialService - every active kit's specials: R (special attack) and T (mobility attack), all single
-- presses (design/combat-physics-four-kits-prompt.txt, section 7; numbers in Config/CombatConfig.Specials).
--
-- A client says only "I pressed my kit's R" or "T", with an aim (SpecialRequest). The server knows the kit,
-- so it knows the skill. The client moves its own body (it owns it) and shows the move at once; everything
-- that touches anyone else is decided here, on this clock: startup, the active time, who is reached, and how
-- hard. Every hit goes through CombatService:Strike, so the one block / guard-break / counter rule applies
-- to all of them.
--
-- A CAST is one use of a special, from its press to the end of its active time. One per fighter.
--   A COUNTER on any of its hits ends the whole cast: nothing later of it lands (MoveService:Defend calls
--   Cancel). Hits that already landed stand.
--   An ordinary clean hit on the caster ends it too (first to land wins, Core/Combat.hitCancels), EXCEPT when the
--   special has ArmoredWindup (Config/CombatConfig.Specials: the heavy ones with a long windup, the Greataxe's Chop and
--   the Bruiser's Quake): that is hyperarmoured from the press and follows through.
--   Its OWNER can stop only the Boxer's barrage, between beats (R again, or F), through a short exit recovery.
--
--   Barrage     Boxer R      a lane of punch beats; blockable; the last beat launches
--   GutPunch    Boxer T      the run is the client's; the first fighter reached takes one launching punch
--   Slash       Samurai R    a slash travelling down the aim; each fighter once; solid cover stops it
--   BlinkCut    Samurai T    the blink is the client's; a rising slash in a fan at the arrival
--   PowerArrow  Archer R     one arrow with a little drop; stops at the first wall or fighter
--   ArrowRain   Archer T     the vault is the client's; a few arrows straight down under the archer
--   Chop        Greataxe R   a committed overhead chop; a direct hit breaks an ordinary block
--   Spin        Greataxe T   the travel is the client's; everyone met is thrown outward, once

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local BombDrop = require(ReplicatedStorage.Shared.Core.BombDrop)
local Combat = require(ReplicatedStorage.Shared.Core.Combat)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local KitThrow = require(ReplicatedStorage.Shared.Core.KitThrow)
local Moves = require(ReplicatedStorage.Shared.Core.Moves)
local QShape = require(ReplicatedStorage.Shared.Core.QShape)
local SkillMove = require(ReplicatedStorage.Shared.Core.SkillMove)
local Net = require(ReplicatedStorage.Shared.Net)
local FeelTap = require(ReplicatedStorage.Shared.FeelTap)
local Combatants = require(script.Parent.Parent.Combatants)

local book: any = Abilities
local specials: any = CombatConfig.Specials
local CAST_ATTRIBUTE = "HT_Casting"
local MIN_REQUEST_GAP = 0.05
local GUT_RUN_SLACK = 0.2
local MOVE_LATENCY = 0.12 -- how long after a client's own move this server sees the body arrive
local BODY_LAG = 0.25 -- how much later still it can see that body on a slow frame rate or line (measured 2026-12-02: up to 0.3)
local BLINK_ARRIVE_WAIT = 0.6 -- the longest the blink cut waits to see the body arrive
local BLINK_SETTLE = 0.12 -- no new position for this long: the blink has arrived
local RUN_SETS_OFF = 0.6 -- the longest a T run's sweep waits to see the body set off (setsOff)
local CARRY_WAIT = 0.7 -- the longest the Claw Drag's client waits a step behind its catch (SpecialController's CARRY_WAIT)

local SpecialService = Knit.CreateService({
	Name = "SpecialService",
})

type Cast = {
	id: string,
	player: Player?, -- nil for a round's fill bot (CastAs)
	cancelled: boolean,
	armored: boolean, -- an ordinary hit on the caster does not end it (its ArmoredWindup, from the press)
	pressedAt: number, -- when the server took the press
	beatsOpen: boolean, -- its owner may stop it now
	from: Vector3?, -- where the body was at the press (the remade kits' blasts and traps)
	evading: boolean?, -- the Trickster's Feint is open: the next hit on it is evaded
	evaded: Model?, -- and this is who it evaded
}

-- A launch speed that slides a fighter about `distance` studs on its own (knockback fades by
-- CombatConfig.Movement.KnockbackDecay studs/s each second): v^2 / (2 x decay) = distance.
local function slideSpeed(distance: number): number
	return math.sqrt(2 * CombatConfig.Movement.KnockbackDecay * math.max(distance, 0))
end

-- A fighter's flat velocity as this server sees it. Knockback ADDS to what a body already has (measured 2026-12-02: a carry
-- re-pushed at 75 every 0.1 s reached 250 studs/s), so repeated pushes only top a body up to the speed it should have.
local function flatVelocity(model: Model): Vector3
	local root = Combatants.rootOf(model)
	local v = if root then root.AssemblyLinearVelocity else Vector3.zero
	return Vector3.new(v.X, 0, v.Z)
end

-- Is this fighter's dash still to be watched? Until `untilAt`, and a little longer while this server still sees the
-- body rushing: it sees a player's body late, and stopping on the clock alone lost the end of the dash.
local function rushing(model: Model, untilAt: number, speed: number): boolean
	local now = os.clock()
	return now < untilAt
		or (now < untilAt + BODY_LAG and flatVelocity(model).Magnitude > speed * 0.5)
end

-- A run the client moves (the kits' T runs) shows up here late: its startup, then the body's own lag (measured in
-- play 2026-12-07: the Beast's run first seen moving half a second after the cast began, after a window timed from
-- the cast had closed). Waits until this server sees the body leave `from`, at most `cap` seconds.
local function setsOff(model: Model, from: Vector3, cap: number)
	local untilAt = os.clock() + cap
	while os.clock() < untilAt do
		local root = Combatants.rootOf(model)
		if not root then
			return
		end
		local moved = Vector3.new(root.Position.X - from.X, 0, root.Position.Z - from.Z)
		if moved.Magnitude > 1 then
			return
		end
		RunService.Heartbeat:Wait()
	end
end

local casts: { [Model]: Cast } = {}
-- Released projectiles, walls, whirlwinds and traps still running after their thrower was freed (detach): a counter
-- on the thrower still ends them.
local loose: { [Cast]: Model } = {}
local lastUse: { [Player]: { [string]: number } } = {}
local botUse: { [Model]: { [string]: number } } = setmetatable({}, { __mode = "k" }) :: any -- a fill bot's, by body
local lastRequest: { [Player]: number } = {}

local function trace(message: string)
	if workspace:GetAttribute("HaymakerCombatDebug") then
		print(`[Combat] {message}`)
	end
	if FeelTap.on then
		FeelTap.note("trace", message) -- the feel recorder keeps these lines (FeelLogService)
	end
end

local function canAct(character: Model): boolean
	return Combatants.isAlive(character)
		and character:GetAttribute("HT_Stunned") == nil
		and character:GetAttribute("HT_RoundHold") == nil
		and character:GetAttribute("HT_Frozen") == nil
		and character:GetAttribute("HT_Spectating") == nil
		and not Knit.GetService("UltimateService"):IsBusy(character)
end

local function flatLook(character: Model): Vector3
	local root = Combatants.rootOf(character)
	local look = if root then root.CFrame.LookVector else Vector3.new(0, 0, -1)
	local flat = Vector3.new(look.X, 0, look.Z)
	return if flat.Magnitude > 0.001 then flat.Unit else Vector3.new(0, 0, -1)
end

local function solidParams(): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = CollectionService:GetTagged(Combatants.TAG)
	params.RespectCanCollide = true
	params.IgnoreWater = true
	return params
end

-- Is there solid cover between these two points?
local function covered(from: Vector3, to: Vector3): boolean
	return workspace:Raycast(from, to - from, solidParams()) ~= nil
end

-- Every other fighter with a body, and where it is. `asSeen`: where `character`'s player SAW them when they struck,
-- the same capped look back an M1 gets. For strikes from the body; a projectile, a trap or a wave is dodged where it is.
local function others(character: Model, asSeen: boolean?): { { model: Model, at: Vector3 } }
	local list = {}
	local punchCfg = GameConfig.Punch
	local player = if asSeen then Combatants.playerOf(character) else nil
	local rewind = if player
		then math.clamp(
			player:GetNetworkPing() + punchCfg.InterpolationSeconds,
			0,
			punchCfg.MaxRewindSeconds
		)
		else 0
	local audit = if rewind > 0 then Knit.GetService("SpeedAuditService") else nil
	for _, model in Combatants.all() do
		local root = model ~= character and Combatants.rootOf(model)
		if root then
			local at = if audit then audit:PositionAt(model, rewind) else nil
			table.insert(list, { model = model, at = at or root.Position })
		end
	end
	return list
end

-- How far the point is from the stretch between two points, in 3D.
local function gapToSegment(from: Vector3, to: Vector3, point: Vector3): number
	local line = to - from
	local length = line:Dot(line)
	local t = if length > 1e-6 then math.clamp((point - from):Dot(line) / length, 0, 1) else 0
	return (point - (from + line * t)).Magnitude
end

--- Ends this fighter's cast: nothing later of it lands. `why` is "cancelled" (a counter or a hit) or
--- "stopped" (its owner). Safe to call with no cast.
function SpecialService:Cancel(character: Model, why: string?)
	local cast = casts[character]
	if cast and not cast.cancelled then
		cast.cancelled = true
		trace(`{character.Name} {cast.id} {why or "cancelled"}`)
		self._ended:FireAllClients(character, cast.id, why or "cancelled")
	end
	-- a counter also ends what this fighter released and is still running (not its owner stopping a barrage, and
	-- not an ordinary hit on the thrower: a released projectile is on its own)
	if why == nil or why == "cancelled" then
		for released, owner in loose do
			if owner == character and not released.cancelled then
				released.cancelled = true
				-- The Trickster's bombs are drawn on every screen until they go off: tell them the rest are defused, or
				-- every client would still show them blowing up and hitting nobody.
				if released.id == "FlipTrap" then
					self._ended:FireAllClients(character, released.id, "defused")
				end
			end
		end
	end
end

--- An ordinary clean hit landed on this fighter: their cast ends, unless it is hyperarmoured (ArmoredWindup).
function SpecialService:Interrupted(character: Model)
	local cast = casts[character]
	if cast and Combat.hitCancels(cast.pressedAt, os.clock(), false, cast.armored) then
		self:Cancel(character, "interrupted")
	end
end

--- The fighter asked to guard (F). Returns whether a guard may open: always with no cast; a barrage is
--- stopped between its beats (and the guard opens); any other cast is committed and the guard is refused.
function SpecialService:GuardAsked(character: Model): boolean
	local cast = casts[character]
	if not cast or cast.cancelled then
		return true
	end
	if cast.id == "Barrage" and cast.beatsOpen then
		self:Cancel(character, "stopped")
		return true
	end
	return false
end

--- MoveService:Defend asks this before any hit on `target` is weighed: true when `target` is the Trickster
--- with its Feint open, and the hit is evaded (the stance closes; the attacker's move is cancelled and they are
--- held a moment for the backfist).
function SpecialService:Evade(target: Model, attacker: Model): boolean
	local cast = casts[target]
	if not cast or cast.cancelled or not cast.evading or attacker == target then
		return false
	end
	cast.evading = false
	cast.evaded = attacker
	local combat = Knit.GetService("CombatService")
	combat:CancelSwing(attacker)
	self:Cancel(attacker, "cancelled")
	Knit.GetService("StatusService"):Stun(attacker, specials.Feint.Punish + 0.2)
	trace(`{target.Name} evaded {attacker.Name}`)
	return true
end

--- A round's fill bot presses its kit's `slot` ("attack" or "mobility"), aimed at `aim` (a point; its facing if
--- nil). Returns the skill's id and numbers when it starts, nil when refused (cooldown, busy, blocking, no skill).
function SpecialService:CastAs(model: Model, slot: string, aim: Vector3?): (string?, any)
	if not self._castAs then
		return nil, nil
	end
	return self._castAs(model, slot, aim)
end

function SpecialService:IsCasting(character: Model): boolean
	local cast = casts[character]
	return cast ~= nil and not cast.cancelled
end

function SpecialService:KnitInit()
	self._request = Net.server("SpecialRequest")
	self._started = Net.server("SpecialStarted")
	self._ended = Net.server("SpecialEnded")
end

function SpecialService:KnitStart()
	local combat = Knit.GetService("CombatService")
	local endlag = Knit.GetService("EndlagService")

	local function live(cast: Cast, character: Model): boolean
		return not cast.cancelled and character.Parent ~= nil and Combatants.isAlive(character)
	end

	-- Waits `seconds`, a step at a time. False as soon as the cast is over or its caster is gone.
	local function hold(cast: Cast, character: Model, seconds: number): boolean
		local untilAt = os.clock() + seconds
		while os.clock() < untilAt do
			RunService.Heartbeat:Wait()
			if not live(cast, character) then
				return false
			end
		end
		return live(cast, character)
	end

	-- One hit of this special on one fighter. A counter ends the cast (MoveService does that); this only
	-- reports what happened.
	local function strike(
		cast: Cast,
		character: Model,
		target: Model,
		away: Vector3,
		numbers: { [string]: any }
	): string?
		if cast.cancelled then
			return nil
		end
		local owner: Instance = cast.player or character
		local profile = Moves.class(CombatConfig.Classes, owner:GetAttribute("HT_Class"))
		local _ = profile -- the specials carry their own numbers: a class profile scales only the basics
		numbers.away = away
		return combat:Strike(character, target, numbers)
	end

	local run: { [string]: (Cast, Model, Vector3, Vector3, any) -> () } = {}

	-- BOXER R. Authored strike beats down a lane ahead; slight tracking only (the lane is re-read from the
	-- body's facing each beat); the owner may stop it between beats.
	run.Barrage = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		for beat = 1, cfg.Beats do
			local root = Combatants.rootOf(character)
			if not root or not canAct(character) then
				return
			end
			cast.beatsOpen = false
			local look = flatLook(character)
			local last = beat == cfg.Beats
			-- (the beats walk them back along the lane, so the last one reaches a little further)
			local length = if last then cfg.Length + cfg.LastReachExtra else cfg.Length
			for _, other in others(character, true) do
				local offset = other.at - root.Position
				local along = offset.X * look.X + offset.Z * look.Z
				local side = math.abs(offset.X * -look.Z + offset.Z * look.X)
				if
					along >= 0
					and along <= length
					and side <= cfg.HalfWidth
					and math.abs(offset.Y) <= cfg.Tall
					and not covered(root.Position, other.at)
				then
					strike(cast, character, other.model, look, {
						-- every beat but the last tops them up to DragPush back along the lane
						launch = if last
							then cfg.LastLaunch
							else math.max(
								cfg.DragPush - math.max(flatVelocity(other.model):Dot(look), 0),
								0
							),
						up = if last then cfg.LastUp else 0,
						hitstun = if last then cfg.LastHitstun else cfg.Hitstun,
						stagger = if last then cfg.LastStagger else cfg.Stagger,
						gain = cfg.Gain,
					})
				end
			end
			cast.beatsOpen = true
			if not hold(cast, character, cfg.BeatSeconds) then
				return
			end
		end
	end

	-- BOXER T. The run is the client's own; this follows the body and drives ONE punch into the first
	-- fighter it reaches. A wall or a clean sidestep is a miss.
	run.GutPunch = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		-- (measured 2026-12-02: the run takes longer than MaxSeconds to get up to speed, and a long one was seen here
		-- after the wait had ended, so the punch landed on screen and did nothing)
		local untilAt = os.clock() + cfg.MaxSeconds + MOVE_LATENCY + GUT_RUN_SLACK
		while os.clock() < untilAt and live(cast, character) do
			local root = Combatants.rootOf(character)
			if not root then
				return
			end
			local look = flatLook(character)
			for _, other in others(character, true) do
				local offset = other.at - root.Position
				local flat = Vector3.new(offset.X, 0, offset.Z)
				if
					flat.Magnitude <= cfg.Contact
					and math.abs(offset.Y) <= 6
					and flat:Dot(look) > 0
					and combat:CanFight(character, other.model)
				then
					strike(cast, character, other.model, look, {
						launch = cfg.Launch,
						hitstun = cfg.Hitstun,
						stagger = cfg.Stagger,
						gain = cfg.Gain,
					})
					return
				end
			end
			RunService.Heartbeat:Wait()
		end
	end

	-- SAMURAI R. One slash of finite width, life and range, down the aimed lane. It strikes each fighter
	-- once and stops at solid cover.
	run.Slash = function(cast, character, flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local root = Combatants.rootOf(character)
		if not root then
			return
		end
		local at = root.Position
		local travelled = 0
		local cut: { [Model]: boolean } = {}
		-- The slash is on its own once released: its thrower being hit afterwards doesn't unmake it. Only a
		-- counter (which cancels the cast) stops what is left of it.
		while travelled < cfg.Range and not cast.cancelled do
			local dt = RunService.Heartbeat:Wait()
			local step = math.min(cfg.Speed * dt, cfg.Range - travelled)
			local wall = workspace:Raycast(at, flat * step, solidParams())
			local reach = if wall then wall.Distance else step
			local next = at + flat * reach
			for _, other in others(character) do
				if
					not cut[other.model]
					and math.abs(other.at.Y - at.Y) <= cfg.Tall
					and Moves.pathGap(at.X, at.Z, next.X, next.Z, other.at.X, other.at.Z)
						<= cfg.HalfWidth
				then
					cut[other.model] = true
					strike(cast, character, other.model, flat, {
						launch = cfg.Launch,
						hitstun = cfg.Hitstun,
						stagger = cfg.Stagger,
						gain = cfg.Gain,
					})
				end
			end
			if wall then
				return
			end
			at = next
			travelled += reach
		end
	end

	-- SAMURAI T. The blink is the client's own (shortened at a wall there, and swept). Once the body has
	-- arrived here, one rising slash catches whoever is in the fan ahead and lifts them on a real arc.
	run.BlinkCut = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local root = Combatants.rootOf(character)
		if not root then
			return
		end
		-- Wait for the body to ARRIVE here: it has moved, and then stopped moving. (Measured 2026-11-29: a
		-- fixed wait cut from where this server still saw the body, at the START of its blink, and missed.)
		-- "Stopped" means no new position for BLINK_SETTLE seconds, not for one step: the body's position
		-- reaches this server in jumps, several steps apart. (Measured 2026-11-29, rework-13: it showed
		-- half the blink, then nothing for one step; the cut went from 14 studs along a 28 stud blink and
		-- missed a fighter standing 5 studs past the arrival.) The full distance ends the wait at once.
		local from = root.Position
		local before = 0
		local changedAt = os.clock()
		local deadline = os.clock() + cfg.Seconds + BLINK_ARRIVE_WAIT
		while os.clock() < deadline do
			RunService.Heartbeat:Wait()
			if not live(cast, character) then
				return
			end
			local moved = (root.Position - from).Magnitude
			if math.abs(moved - before) >= 0.5 then
				changedAt = os.clock()
				before = moved
			end
			if
				moved >= cfg.Distance - 1 or (moved > 2 and os.clock() - changedAt >= BLINK_SETTLE)
			then
				break
			end
		end
		if not canAct(character) then
			return
		end
		local look = flatLook(character)
		for _, other in others(character, true) do
			local offset = other.at - root.Position
			if
				SkillMove.inFan(
					cfg.Range,
					cfg.Degrees,
					cfg.Tall,
					look.X,
					look.Z,
					offset.X,
					offset.Y,
					offset.Z
				) and not covered(root.Position, other.at)
			then
				strike(cast, character, other.model, look, {
					launch = cfg.Launch,
					up = cfg.Up,
					hitstun = cfg.Hitstun,
					stagger = cfg.Stagger,
					gain = cfg.Gain,
				})
			end
		end
		hold(cast, character, cfg.SlashSeconds)
	end

	-- ARCHER R. One arrow: fast, finite range, a little drop. The swept segment is tested every step; it
	-- stops at the first solid thing or the first fighter.
	run.PowerArrow = function(cast, character, _flat, given, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local root = Combatants.rootOf(character)
		if not root then
			return
		end
		local at = root.Position + Vector3.new(0, 1.5, 0)
		-- Sniper arrows are not aimable (the owner, 2026-11-30): it goes straight the way the body faces at the
		-- release, whatever aim the client sent.
		-- (The Sniper's AIR shot is the one aimed arrow: it uses the aim its client sent.)
		local aim = if cast.id == "AirShot" and given.Magnitude > 0.5
			then given.Unit
			else flatLook(character)
		local velocity = aim * cfg.Speed
		local travelled = 0
		while travelled < cfg.Range and not cast.cancelled do
			local dt = RunService.Heartbeat:Wait()
			velocity -= Vector3.new(0, cfg.Drop * dt, 0)
			local step = velocity * dt
			local wall = workspace:Raycast(at, step, solidParams())
			local next = if wall then wall.Position else at + step
			local nearest: Model? = nil
			local nearestAlong = math.huge
			for _, other in others(character) do
				if
					gapToSegment(at, next, other.at) <= cfg.Radius
					and combat:CanFight(character, other.model)
				then
					local along = (other.at - at).Magnitude
					if along < nearestAlong then
						nearest, nearestAlong = other.model, along
					end
				end
			end
			if nearest then
				local push = Vector3.new(velocity.X, 0, velocity.Z)
				strike(
					cast,
					character,
					nearest,
					if push.Magnitude > 0.01 then push.Unit else flatLook(character),
					{
						launch = cfg.Launch,
						hitstun = cfg.Hitstun,
						stagger = cfg.Stagger,
						gain = cfg.Gain,
					}
				)
				return
			end
			if wall then
				return
			end
			at = next
			travelled += step.Magnitude
		end
	end

	run.AirShot = run.PowerArrow

	-- ARCHER T. The vault is the client's own (one push up, then gravity). A fixed number of arrows go
	-- straight down under the archer as the body rises and falls, with a cap on hits per fighter.
	run.ArrowRain = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup + cfg.FirstBeat) then
			return
		end
		local taken: { [Model]: number } = {}
		for _ = 1, cfg.Beats do
			local root = Combatants.rootOf(character)
			if not root or not canAct(character) then
				return
			end
			for _, other in others(character) do
				local offset = other.at - root.Position
				local flat = Vector3.new(offset.X, 0, offset.Z)
				if
					flat.Magnitude <= cfg.Radius
					and offset.Y <= 2
					and offset.Y >= -cfg.Below
					and (taken[other.model] or 0) < cfg.HitsPerTarget
				then
					local result = strike(
						cast,
						character,
						other.model,
						if flat.Magnitude > 0.05 then flat.Unit else flatLook(character),
						{
							launch = 0,
							hitstun = cfg.Hitstun,
							stagger = cfg.Stagger,
							gain = cfg.Gain,
						}
					)
					if result == "hit" then
						taken[other.model] = (taken[other.model] or 0) + 1
					end
				end
			end
			if not hold(cast, character, cfg.BeatSeconds) then
				return
			end
		end
	end

	-- GREATAXE R. A readable overhead hold, then a committed stroke: hyperarmoured from the press (ArmoredWindup), so
	-- neither its owner nor an ordinary hit stops it. A direct hit breaks an ordinary block.
	run.Chop = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local struck: { [Model]: boolean } = {}
		local untilAt = os.clock() + cfg.Active
		while os.clock() < untilAt and live(cast, character) do
			local root = Combatants.rootOf(character)
			if not root then
				return
			end
			local look = flatLook(character)
			for _, other in others(character, true) do
				local offset = other.at - root.Position
				if
					not struck[other.model]
					and SkillMove.inFan(
						cfg.Range,
						cfg.Degrees,
						cfg.Tall,
						look.X,
						look.Z,
						offset.X,
						offset.Y,
						offset.Z
					)
					and not covered(root.Position, other.at)
				then
					struck[other.model] = true
					strike(cast, character, other.model, look, {
						launch = cfg.Launch,
						hitstun = cfg.Hitstun,
						stagger = cfg.Stagger,
						gain = cfg.Gain,
						breaksGuard = true,
					})
				end
			end
			RunService.Heartbeat:Wait()
		end
	end

	-- GREATAXE T. The forward travel is the client's own. Each fighter the axe meets, on whichever turn, is
	-- thrown outward: one launch each per use.
	run.Spin = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local thrown: { [Model]: boolean } = {}
		local untilAt = os.clock() + cfg.Seconds + MOVE_LATENCY
		while os.clock() < untilAt and live(cast, character) do
			local root = Combatants.rootOf(character)
			if not root then
				return
			end
			for _, other in others(character, true) do
				local offset = other.at - root.Position
				local flat = Vector3.new(offset.X, 0, offset.Z)
				if
					not thrown[other.model]
					and flat.Magnitude <= cfg.Radius
					and math.abs(offset.Y) <= cfg.Tall
					and not covered(root.Position, other.at)
				then
					thrown[other.model] = true
					strike(
						cast,
						character,
						other.model,
						if flat.Magnitude > 0.05 then flat.Unit else flatLook(character),
						{
							launch = cfg.Launch,
							hitstun = cfg.Hitstun,
							stagger = cfg.Stagger,
							gain = cfg.Gain,
						}
					)
				end
			end
			RunService.Heartbeat:Wait()
		end
	end

	-- ---- THE REMADE ELEMENTAL KITS (design/kits/elemental_kits_blueprint_v1.md) ------------------------------------

	local knockback = Knit.GetService("KnockbackService")
	local status = Knit.GetService("StatusService")

	-- Everyone within `radius` (flat) and `tall` (up or down) of `centre`, nearest first, with the flat way from
	-- the centre to them (the facing-free "outward") and how far.
	local function around(
		character: Model,
		centre: Vector3,
		radius: number,
		tall: number
	): { { model: Model, at: Vector3, out: Vector3, gap: number } }
		local list = {}
		for _, other in others(character) do
			local offset = other.at - centre
			local flat = Vector3.new(offset.X, 0, offset.Z)
			if flat.Magnitude <= radius and math.abs(offset.Y) <= tall then
				table.insert(list, {
					model = other.model,
					at = other.at,
					out = if flat.Magnitude > 0.05 then flat.Unit else flatLook(character),
					gap = flat.Magnitude,
				})
			end
		end
		table.sort(list, function(a, b)
			return a.gap < b.gap
		end)
		return list
	end

	-- Everyone a body passed within `radius` of on its way between two points. A fast dash is several studs on by the next
	-- time its body is looked at (and already under way when its press arrives), so looking only at where it IS runs
	-- through people: measured 2026-12-02, a skate froze nobody standing 10 studs ahead of it.
	local function passed(
		character: Model,
		from: Vector3,
		to: Vector3,
		radius: number,
		tall: number
	): { { model: Model, at: Vector3, out: Vector3, gap: number } }
		local line = Vector3.new(to.X - from.X, 0, to.Z - from.Z)
		local length = line.Magnitude
		if length < 0.5 then
			return around(character, to, radius, tall)
		end
		local dir = line / length
		local list = {}
		for _, other in others(character) do
			local along = math.clamp((other.at - from):Dot(dir), 0, length)
			local nearest = from + (to - from) * (along / length)
			local offset = other.at - nearest
			local flat = Vector3.new(offset.X, 0, offset.Z)
			if flat.Magnitude <= radius and math.abs(offset.Y) <= tall then
				table.insert(list, {
					model = other.model,
					at = other.at,
					out = if flat.Magnitude > 0.05 then flat.Unit else dir,
					gap = along,
				})
			end
		end
		table.sort(list, function(a, b)
			return a.gap < b.gap
		end)
		return list
	end

	-- A strike whose push is an arbitrary flat velocity (a pull, a drag, a carry): its direction and speed.
	local function shove(
		cast: Cast,
		character: Model,
		target: Model,
		velocity: Vector3,
		numbers: { [string]: any }
	): string?
		local flat = Vector3.new(velocity.X, 0, velocity.Z)
		numbers.launch = flat.Magnitude
		return strike(
			cast,
			character,
			target,
			if flat.Magnitude > 0.01 then flat.Unit else flatLook(character),
			numbers
		)
	end

	-- Waits for a blink to ARRIVE on this server (see BlinkCut): moved, then still for BLINK_SETTLE.
	local function arrived(
		cast: Cast,
		character: Model,
		root: BasePart,
		distance: number,
		seconds: number
	): boolean
		-- (from the press: by the end of the startup a blink can already be over, and was then waited for half a second)
		local from = cast.from or root.Position
		local before = 0
		local changedAt = os.clock()
		local deadline = os.clock() + seconds + BLINK_ARRIVE_WAIT
		while os.clock() < deadline do
			RunService.Heartbeat:Wait()
			if not live(cast, character) then
				return false
			end
			local moved = (root.Position - from).Magnitude
			if math.abs(moved - before) >= 0.5 then
				changedAt = os.clock()
				before = moved
			end
			if moved >= distance - 1 or (moved > 2 and os.clock() - changedAt >= BLINK_SETTLE) then
				break
			end
		end
		return canAct(character)
	end

	-- A projectile, wall, whirlwind or trap is on its own once released: its thrower is free to cast again, and a hit
	-- on the thrower no longer ends it (a counter on one of its hits still does: strike sees `cancelled`).
	local function detach(cast: Cast, character: Model)
		loose[cast] = character
		if casts[character] == cast then
			casts[character] = nil
			if character.Parent then
				character:SetAttribute(CAST_ATTRIBUTE, nil)
			end
		end
	end

	-- INFERNO R. A fire ball down the facing; it bursts on the first fighter or solid thing, or at its range.
	run.Fireball = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local root = Combatants.rootOf(character)
		if not root then
			return
		end
		local dir = flatLook(character)
		detach(cast, character)
		local thrownFrom = root.Position
		local at = root.Position + Vector3.new(0, 1, 0) + dir * 2
		local travelled = 0
		local burst = at
		while travelled < cfg.Range and not cast.cancelled do
			local dt = RunService.Heartbeat:Wait()
			local step = math.min(cfg.Speed * dt, cfg.Range - travelled)
			local wall = workspace:Raycast(at, dir * step, solidParams())
			local next = if wall then wall.Position else at + dir * step
			local met = false
			for _, other in others(character) do
				if
					gapToSegment(at, next, other.at) <= cfg.Radius
					and combat:CanFight(character, other.model)
				then
					met = true
					next = other.at
					break
				end
			end
			burst = next
			if met or wall then
				break
			end
			at = next
			travelled += step
		end
		if cast.cancelled then
			return
		end
		for _, hit in around(character, burst, cfg.Blast, cfg.Tall) do
			-- away from the Inferno, not out from the blast (a fighter short of it is not thrown back at them)
			local x, z = KitThrow.away(thrownFrom.X, thrownFrom.Z, hit.at.X, hit.at.Z, dir.X, dir.Z)
			strike(cast, character, hit.model, Vector3.new(x, 0, z), {
				launch = cfg.Launch,
				up = cfg.Up,
				hitstun = cfg.Hitstun,
				stagger = cfg.Stagger,
				gain = cfg.Gain,
			})
		end
	end

	-- INFERNO T, the Jet Dash. The run is the client's; everyone it passes is shoved aside, away from its path, once.
	run.Combust = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local shoved: { [Model]: boolean } = {}
		local last = cast.from or (Combatants.rootOf(character) :: BasePart).Position
		setsOff(character, last, RUN_SETS_OFF)
		local seconds = QShape.seconds(cfg)
		local untilAt = os.clock() + seconds + MOVE_LATENCY
		local average = QShape.distance(cfg) / seconds
		while rushing(character, untilAt, average) and live(cast, character) do
			local root = Combatants.rootOf(character)
			if not root then
				return
			end
			local here = root.Position
			local path = passed(character, last, here, cfg.Radius, cfg.Tall)
			last = here
			-- the jet builds: a late pass shoves harder (measured here, from the body's own speed)
			local launch = QShape.shove(
				cfg.Launch,
				flatVelocity(character).Magnitude,
				cfg.ShoveRef,
				cfg.ShoveLeast,
				cfg.ShoveMost
			)
			for _, hit in path do
				if not shoved[hit.model] and combat:CanFight(character, hit.model) then
					shoved[hit.model] = true
					strike(cast, character, hit.model, hit.out, {
						launch = launch,
						up = cfg.Lift,
						hitstun = cfg.Hitstun,
						stagger = cfg.Stagger,
						gain = cfg.Gain,
					})
				end
			end
			RunService.Heartbeat:Wait()
		end
	end

	-- FROST R. A wall of ice runs forward along the floor from the stomp; each fighter it reaches goes up, once.
	run.IceWall = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local root = Combatants.rootOf(character)
		if not root then
			return
		end
		local dir = flatLook(character)
		local at = root.Position
		local from = at
		local travelled = 0
		local thrown: { [Model]: boolean } = {}
		detach(cast, character)
		-- Like a slash, the wall is on its own once it has started: only a counter stops it.
		while travelled < cfg.Range and not cast.cancelled do
			local dt = RunService.Heartbeat:Wait()
			local step = math.min(cfg.Speed * dt, cfg.Range - travelled)
			local wall = workspace:Raycast(at, dir * step, solidParams())
			local reach = if wall then wall.Distance else step
			local next = at + dir * reach
			for _, other in others(character) do
				-- as wide as the ice is where THEY stand: the fan first, then the ridge
				local ahead = dir:Dot(other.at - from)
				local half = if ahead >= cfg.BurstFrom and ahead <= cfg.BurstTo
					then cfg.BurstHalfWidth
					else cfg.HalfWidth
				if
					not thrown[other.model]
					and math.abs(other.at.Y - at.Y) <= cfg.Tall
					and Moves.pathGap(at.X, at.Z, next.X, next.Z, other.at.X, other.at.Z) <= half
					and ahead > 0 -- never someone beside or behind the caster
				then
					thrown[other.model] = true
					strike(cast, character, other.model, dir, {
						launch = cfg.Launch,
						up = cfg.Up,
						hitstun = cfg.Hitstun,
						stagger = cfg.Stagger,
						gain = cfg.Gain,
					})
				end
			end
			if wall then
				return
			end
			at = next
			travelled += reach
		end
	end

	-- FROST T. The skate is the client's; every fighter it passes is frozen in place, once.
	run.FrostDash = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local frozen: { [Model]: boolean } = {}
		local last = cast.from or (Combatants.rootOf(character) :: BasePart).Position
		local untilAt = os.clock() + cfg.Seconds + MOVE_LATENCY
		while rushing(character, untilAt, cfg.Speed) and live(cast, character) do
			local root = Combatants.rootOf(character)
			if not root then
				return
			end
			local here = root.Position
			local path = passed(character, last, here, cfg.Radius, cfg.Tall)
			last = here
			for _, hit in path do
				if not frozen[hit.model] and combat:CanFight(character, hit.model) then
					frozen[hit.model] = true
					local result = strike(cast, character, hit.model, hit.out, {
						launch = 0,
						hitstun = 0,
						stagger = 0,
						gain = cfg.Gain,
					})
					if result == "hit" or result == "break" then
						status:Freeze(hit.model, cfg.FreezeSeconds)
					end
				end
			end
			RunService.Heartbeat:Wait()
		end
	end

	-- TEMPEST R. A whirlwind that crawls forward, holding whoever it catches, then flings them.
	run.Twister = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local root = Combatants.rootOf(character)
		if not root then
			return
		end
		local dir = flatLook(character)
		detach(cast, character)
		local centre = root.Position + dir * cfg.Ahead
		local hits: { [Model]: number } = {}
		local untilAt = os.clock() + cfg.Seconds
		local nextBeat = os.clock()
		while os.clock() < untilAt and not cast.cancelled do
			local dt = RunService.Heartbeat:Wait()
			local wall = workspace:Raycast(centre, dir * cfg.Speed * dt, solidParams())
			if not wall then
				centre += dir * cfg.Speed * dt
			end
			if os.clock() >= nextBeat then
				nextBeat += cfg.Every
				for _, hit in around(character, centre, cfg.Radius, cfg.Tall) do
					local taken = hits[hit.model] or 0
					if taken < cfg.MaxHits then
						hits[hit.model] = taken + 1
						-- in toward the middle, and along with the wind
						local inward = -hit.out * math.min(cfg.Pull, slideSpeed(hit.gap - 0.5))
						shove(
							cast,
							character,
							hit.model,
							inward + dir * cfg.Speed - flatVelocity(hit.model),
							{
								hitstun = cfg.Hitstun,
								stagger = cfg.Stagger,
								gain = cfg.Gain,
							}
						)
					end
				end
			end
		end
		if cast.cancelled then
			return
		end
		-- flung away from the Tempest (where it stands now, or where it cast from), never back over its head
		local tempest = Combatants.rootOf(character)
		local from = if tempest then tempest.Position else root.Position
		for _, hit in around(character, centre, cfg.Radius + 1, cfg.Tall) do
			local x, z = KitThrow.away(from.X, from.Z, hit.at.X, hit.at.Z, dir.X, dir.Z)
			strike(cast, character, hit.model, Vector3.new(x, 0, z), {
				launch = cfg.LastLaunch,
				up = cfg.LastUp,
				hitstun = cfg.LastHitstun,
				stagger = cfg.LastStagger,
				gain = cfg.Gain,
			})
		end
	end

	-- TEMPEST T. The blink is the client's; once it has arrived, everyone near is pulled in to the Tempest.
	run.GaleStep = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local root = Combatants.rootOf(character)
		if not root or not arrived(cast, character, root, cfg.Distance, cfg.Seconds) then
			return
		end
		for _, hit in around(character, root.Position, cfg.Radius, cfg.Tall) do
			shove(
				cast,
				character,
				hit.model,
				-hit.out * math.min(cfg.Pull, slideSpeed(hit.gap - 3)),
				{
					hitstun = cfg.Hitstun,
					stagger = cfg.Stagger,
					gain = cfg.Gain,
				}
			)
		end
	end

	-- TRICKSTER R, the Afterimage strike. After the taunt, the nearest fighter within Reach in a Degrees fan ahead
	-- is the target: every client sees the afterimage pop (the "evaded" message, its name kept from the old counter)
	-- and the Trickster's own client blinks it Behind studs past them; Punish seconds later the backfist throws them
	-- back the way the Trickster came, through the afterimage. Nobody in front: a whiff.
	run.Feint = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup + cfg.Window) then
			return
		end
		local root = Combatants.rootOf(character)
		if not root then
			return
		end
		local look = flatLook(character)
		local target: Model? = nil
		local nearest = math.huge
		for _, other in others(character, true) do
			local offset = other.at - root.Position
			local gap = Vector3.new(offset.X, 0, offset.Z).Magnitude
			if
				gap < nearest
				and SkillMove.inFan(
					cfg.Reach,
					cfg.Degrees,
					cfg.Tall,
					look.X,
					look.Z,
					offset.X,
					offset.Y,
					offset.Z
				)
				and combat:CanFight(character, other.model)
				and not covered(root.Position, other.at)
			then
				target, nearest = other.model, gap
			end
		end
		if not target then
			return
		end
		local origin = root.Position
		self._ended:FireAllClients(character, cast.id, "evaded", target)
		task.wait(cfg.Punish + MOVE_LATENCY)
		local theirs = Combatants.rootOf(target)
		if not theirs or not Combatants.isAlive(target) or not live(cast, character) then
			return
		end
		-- back toward where the Trickster stood, and on past it
		local x, z = KitThrow.away(
			theirs.Position.X,
			theirs.Position.Z,
			origin.X,
			origin.Z,
			-look.X,
			-look.Z
		)
		strike(cast, character, target, Vector3.new(x, 0, z), {
			launch = cfg.Launch,
			up = cfg.Up,
			hitstun = cfg.Hitstun,
			stagger = cfg.Stagger,
			gain = cfg.Gain,
		})
	end

	-- TRICKSTER T. The roll is the client's; bombs drop where it set off and go off one after another (Core/BombDrop:
	-- where they fall and when, the same rule every client draws them with).
	run.FlipTrap = function(cast, character, _flat, _aim, cfg)
		local from = cast.from
		local pressed = os.clock()
		-- the dive dodges every hit in the middle of the roll (timed from the press, as the client's roll is)
		combat:Dodge(character, cfg.DodgeFrom, cfg.DodgeSeconds)
		if not from or not hold(cast, character, cfg.Startup) then
			return
		end
		detach(cast, character)
		-- The trap is on its own once laid: only a counter (which cancels the cast) defuses it.
		local bombs = cfg.Bombs
		local floor = workspace:Raycast(
			from + Vector3.yAxis * 2,
			Vector3.new(0, -bombs.FloorReach, 0),
			solidParams()
		)
		local floorY = if floor then floor.Position.Y else nil
		for index = 1, cfg.Pops do
			task.wait(math.max(pressed + BombDrop.bangAt(cfg, index) - os.clock(), 0))
			if cast.cancelled then
				return
			end
			local last = index == cfg.Pops
			local centre = Vector3.new(
				from.X,
				BombDrop.blastY(cfg, index, from.Y, floorY, workspace.Gravity),
				from.Z
			)
			for _, hit in around(character, centre, cfg.Radius, cfg.Tall) do
				if not covered(centre, hit.at) then
					strike(cast, character, hit.model, hit.out, {
						launch = if last then cfg.LastLaunch else 0,
						up = if last then cfg.LastUp else 0,
						hitstun = if last then cfg.LastHitstun else cfg.Hitstun,
						stagger = if last then cfg.LastStagger else cfg.Stagger,
						gain = cfg.Gain,
						-- the blast is its hit on screen: no punch burst or punch sound on top (plan section 5)
						ownHit = true,
					})
				end
			end
		end
	end

	-- BEAST R. Rakes on the lunge: the first ones drag, the last reaches all round and throws.
	run.Maul = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local lungedAt = os.clock()
		for rake = 1, cfg.Rakes do
			local root = Combatants.rootOf(character)
			if not root or not canAct(character) then
				return
			end
			local look = flatLook(character)
			local last = rake == cfg.Rakes
			-- The lunging body is really further on than this server sees it, while whoever it drags moves at once: the
			-- gap looks longer than it is (measured 2026-12-02: one rake of four landed). So each rake reaches from anywhere
			-- between where the body is seen and where its lunge has really taken it.
			local lunged = cfg.LungeSpeed * 0.9 * (os.clock() - lungedAt)
			local seen = (root.Position - (cast.from or root.Position)):Dot(look)
			local lead = math.clamp(lunged - seen, 0, cfg.LungeSpeed * BODY_LAG)
			for _, other in others(character) do
				local offset = other.at - root.Position
				-- (stopping short of them, as the lunge does)
				offset -= look * math.clamp(offset:Dot(look) - cfg.Behind, 0, lead)
				local reached = if last
					then Vector3.new(offset.X, 0, offset.Z).Magnitude <= cfg.LastReach and math.abs(
						offset.Y
					) <= cfg.Tall
					else SkillMove.inFan(
						cfg.Range,
						cfg.Degrees,
						cfg.Tall,
						look.X,
						look.Z,
						offset.X,
						offset.Y,
						offset.Z
					)
				if reached and not covered(root.Position, other.at) then
					strike(cast, character, other.model, look, {
						launch = math.max(
							(if last then cfg.LastLaunch else cfg.DragPush)
								- math.max(flatVelocity(other.model):Dot(look), 0),
							if last then 30 else 0
						),
						up = if last then cfg.LastUp else cfg.DragLift,
						hitstun = if last then cfg.LastHitstun else cfg.Hitstun,
						stagger = if last then cfg.LastStagger else cfg.Stagger,
						gain = cfg.Gain,
					})
				end
			end
			if not last and not hold(cast, character, cfg.RakeSeconds) then
				return
			end
		end
	end

	-- BEAST T, the Claw Drag. The run is the client's; the first fighter met ahead is raked and carried along with
	-- the Beast to the end of it, then thrown on.
	run.BeastLeap = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local runs = QShape.seconds(cfg)
		local average = QShape.distance(cfg) / runs
		local carried: Model? = nil
		local last = cast.from or (Combatants.rootOf(character) :: BasePart).Position
		setsOff(character, last, RUN_SETS_OFF)
		local setOff = os.clock()
		local untilAt = setOff + runs + MOVE_LATENCY
		-- The keys aim the drag (backwards too) while the body may still face the old way: the drag goes the way the
		-- body travels, the facing only before it has moved.
		local way = flatLook(character)
		while rushing(character, untilAt, average) and live(cast, character) and not carried do
			local root = Combatants.rootOf(character)
			if not root then
				return
			end
			local here = root.Position
			local start = last
			last = here
			local moved = Vector3.new(here.X - start.X, 0, here.Z - start.Z)
			if moved.Magnitude > 0.05 then
				way = moved.Unit
			end
			local look = way
			for _, hit in passed(character, start, here, cfg.Contact, 6) do
				if (hit.at - start):Dot(look) > 0 and combat:CanFight(character, hit.model) then
					local result = shove(cast, character, hit.model, look * average, {
						hitstun = runs + 0.2,
						stagger = cfg.Stagger / 2,
						gain = cfg.Gain / 2,
					})
					if result == "hit" or result == "break" then
						carried = hit.model
					end
					break
				end
			end
			RunService.Heartbeat:Wait()
		end
		if not carried then
			return
		end
		-- Carried: kept a step ahead of the Beast at the Beast's own speed, so each bite shoves it on, until the drag
		-- is over, then thrown on. The Beast's client waits a step behind until it sees the carry, and its surges wait
		-- with it (MovementController): the time it stood still is added to the drag here, up to CARRY_WAIT.
		local still = 0
		local stepAt = os.clock()
		while
			os.clock() < untilAt + math.min(still, CARRY_WAIT)
			and live(cast, character)
			and Combatants.isAlive(carried)
		do
			local look = way
			local beastRoot = Combatants.rootOf(character)
			local caughtRoot = Combatants.rootOf(carried)
			if not beastRoot or not caughtRoot then
				break
			end
			local now = os.clock()
			local beastSpeed = math.max(flatVelocity(character):Dot(look), 0)
			if beastSpeed < 5 then
				still += now - stepAt
			end
			stepAt = now
			local gap = (caughtRoot.Position - beastRoot.Position):Dot(look)
			local catchUp = math.clamp((cfg.CarryGap - gap) * cfg.CarryCatchUp, -cfg.Low, cfg.Low)
			-- never slower than the pace between bites: the Beast's client sees it late and waits a step behind where
			-- it saw it, so a catch that stopped for a still Beast stalled the drag in pulses (measured in play
			-- 2026-12-07: 14 studs in 2 s)
			local pace = math.clamp(beastSpeed + catchUp, cfg.Low, cfg.Peak)
			local need = look * pace - flatVelocity(carried)
			if need.Magnitude > 2 then
				knockback:Launch(carried, need.X, need.Z, 0, 0)
			end
			if not hold(cast, character, cfg.CarryEvery) then
				break
			end
		end
		if Combatants.isAlive(carried) and not cast.cancelled then
			local look = way
			strike(cast, character, carried, look, {
				launch = math.max(cfg.Launch - math.max(flatVelocity(carried):Dot(look), 0), 15),
				up = cfg.Lift,
				hitstun = cfg.Hitstun,
				stagger = cfg.Stagger,
				gain = cfg.Gain,
			})
		end
	end

	-- DRAGON R. A cone of fire for a while: a steady shove back on everyone in it.
	run.DragonBreath = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local ticks: { [Model]: number } = {}
		for _ = 1, math.floor(cfg.Seconds / cfg.Every + 0.5) do
			local root = Combatants.rootOf(character)
			if not root or not canAct(character) then
				return
			end
			local look = flatLook(character)
			for _, other in others(character, true) do
				local offset = other.at - root.Position
				local along = offset.X * look.X + offset.Z * look.Z
				local side = math.abs(offset.X * -look.Z + offset.Z * look.X)
				local half = cfg.MouthWidth / 2
					+ (cfg.EndWidth - cfg.MouthWidth) / 2 * math.clamp(along / cfg.Length, 0, 1)
				local taken = ticks[other.model] or 0
				if
					taken < cfg.MaxTicks
					and along >= 0
					and along <= cfg.Length
					and side <= half
					and math.abs(offset.Y) <= cfg.Tall
					and not covered(root.Position, other.at)
				then
					ticks[other.model] = taken + 1
					strike(cast, character, other.model, look, {
						launch = math.max(
							cfg.Push - math.max(flatVelocity(other.model):Dot(look), 0),
							0
						),
						hitstun = cfg.Hitstun,
						stagger = cfg.Stagger,
						gain = cfg.Gain,
					})
				end
			end
			if not hold(cast, character, cfg.Every) then
				return
			end
		end
		-- The last gout: whoever the breath has been pushing is thrown on (each once). The push itself carries them
		-- past the cone's end by now, so the gout reaches LastReach down the same lane (measured in play 2026-12-07:
		-- a fighter pushed from 8 studs was about 29 out when the ticks ended).
		local root = Combatants.rootOf(character)
		if not root or not canAct(character) then
			return
		end
		local look = flatLook(character)
		for _, other in others(character, true) do
			local offset = other.at - root.Position
			local along = offset.X * look.X + offset.Z * look.Z
			local side = math.abs(offset.X * -look.Z + offset.Z * look.X)
			if
				ticks[other.model] ~= nil
				and along >= 0
				and along <= cfg.LastReach
				and side <= cfg.EndWidth
				and math.abs(offset.Y) <= cfg.Tall
				and not covered(root.Position, other.at)
			then
				strike(cast, character, other.model, look, {
					launch = math.max(
						cfg.LastLaunch - math.max(flatVelocity(other.model):Dot(look), 0),
						20
					),
					up = cfg.LastUp,
					hitstun = cfg.LastHitstun,
					stagger = cfg.LastStagger,
					gain = cfg.Gain,
				})
			end
		end
	end

	-- DRAGON T. The forward wingbeat is the client's run; its gust shoves everyone near where it beat, behind or
	-- beside the way it went, away from that spot.
	run.Wingbeat = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local root = Combatants.rootOf(character)
		if not root then
			return
		end
		local from = cast.from or root.Position
		-- the way it went: read off the body once it has moved (this server sees the run late)
		local way = flatLook(character)
		local deadline = os.clock() + MOVE_LATENCY + 0.1
		while os.clock() < deadline do
			RunService.Heartbeat:Wait()
			if not live(cast, character) then
				return
			end
			local moved = Vector3.new(root.Position.X - from.X, 0, root.Position.Z - from.Z)
			if moved.Magnitude > 2 then
				way = moved.Unit
				break
			end
		end
		for _, hit in around(character, from, cfg.Radius, cfg.Tall) do
			if (hit.at - from):Dot(way) <= 1 then
				strike(cast, character, hit.model, hit.out, {
					launch = cfg.Launch,
					hitstun = cfg.Hitstun,
					stagger = cfg.Stagger,
					gain = cfg.Gain,
				})
			end
		end
	end

	-- BRUISER R. A pound: a ring spreads out and throws each fighter it passes; a guard breaks in the middle.
	run.Quake = function(cast, character, _flat, _aim, cfg)
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local root = Combatants.rootOf(character)
		if not root then
			return
		end
		local centre = root.Position
		local thrown: { [Model]: boolean } = {}
		local started = os.clock()
		while not cast.cancelled do
			local share = math.clamp((os.clock() - started) / cfg.Spread, 0, 1)
			local reach = cfg.Radius * share
			for _, other in others(character) do
				local offset = other.at - centre
				local flat = Vector3.new(offset.X, 0, offset.Z)
				if
					not thrown[other.model]
					and flat.Magnitude <= reach
					and offset.Y <= cfg.Tall
					and offset.Y >= -cfg.Tall
				then
					thrown[other.model] = true
					strike(
						cast,
						character,
						other.model,
						if flat.Magnitude > 0.05 then flat.Unit else flatLook(character),
						{
							launch = cfg.Launch,
							up = cfg.Up,
							hitstun = cfg.Hitstun,
							stagger = cfg.Stagger,
							gain = cfg.Gain,
							breaksGuard = flat.Magnitude <= cfg.Centre,
						}
					)
				end
			end
			if share >= 1 then
				return
			end
			RunService.Heartbeat:Wait()
		end
	end

	-- BRUISER T. The charge is the client's; the first fighter met is carried on the shoulder and dumped.
	run.Tackle = function(cast, character, _flat, _aim, cfg)
		-- (its knock-back armour only with ArmoredWindup on: the owner, 2026-12-11)
		if cast.armored then
			Knit.GetService("AbilityService"):GiveArmor(character, cfg.ArmorSeconds, cfg.ArmorShare)
		end
		if not hold(cast, character, cfg.Startup) then
			return
		end
		local startedAt = os.clock()
		local untilAt = startedAt + cfg.Seconds + MOVE_LATENCY
		local carried: Model? = nil
		local last = cast.from or (Combatants.rootOf(character) :: BasePart).Position
		while rushing(character, untilAt, cfg.Speed) and live(cast, character) and not carried do
			local root = Combatants.rootOf(character)
			if not root then
				return
			end
			local look = flatLook(character)
			local here = root.Position
			local path = passed(character, last, here, cfg.Contact, 6)
			local start = last
			last = here
			for _, hit in path do
				if (hit.at - start):Dot(look) > 0 and combat:CanFight(character, hit.model) then
					local result = shove(cast, character, hit.model, look * cfg.Speed, {
						hitstun = cfg.Seconds + 0.2,
						stagger = cfg.Stagger / 2,
						gain = cfg.Gain / 2,
					})
					if result == "hit" or result == "break" then
						carried = hit.model
					end
					break
				end
			end
			RunService.Heartbeat:Wait()
		end
		if not carried then
			return
		end
		-- Carried: pushed along with the Bruiser until the charge is over, then dumped forward.
		while os.clock() < untilAt and live(cast, character) and Combatants.isAlive(carried) do
			local look = flatLook(character)
			local need = look * cfg.Speed - flatVelocity(carried)
			if need.Magnitude > 2 then
				knockback:Launch(carried, need.X, need.Z, 0, 0)
			end
			if not hold(cast, character, cfg.CarryEvery) then
				break
			end
		end
		if Combatants.isAlive(carried) and not cast.cancelled then
			strike(cast, character, carried, flatLook(character), {
				launch = math.max(
					cfg.Launch - math.max(flatVelocity(carried):Dot(flatLook(character)), 0),
					20
				),
				up = cfg.Up,
				hitstun = cfg.Hitstun,
				stagger = cfg.Stagger / 2,
				gain = cfg.Gain / 2,
			})
		end
	end

	self._request.OnServerEvent:Connect(function(player: Player, slot: any, aim: any, ...)
		if select("#", ...) ~= 0 or (slot ~= "attack" and slot ~= "mobility" and slot ~= "air") then
			return
		end
		if aim ~= nil and typeof(aim) ~= "Vector3" then
			return
		end
		local now = os.clock()
		if now - (lastRequest[player] or -math.huge) < MIN_REQUEST_GAP then
			return
		end
		lastRequest[player] = now
		local character = player.Character
		if not character or not Combatants.isAlive(character) then
			return
		end
		-- The skill is whatever the kit this player wears gives that key: the client never names it.
		local kit = book.Kits[Knit.GetService("AbilityService"):KitOf(player)]
		local skill = kit and kit[slot]
		if slot == "air" then
			-- M1 held in the air by a class that shoots: no kit names it, the class does.
			local class = Moves.class(CombatConfig.Classes, player:GetAttribute("HT_Class"))
			local root = Combatants.rootOf(character)
			local airborne = root ~= nil
				and workspace:Raycast(root.Position, Vector3.new(0, -4.5, 0), solidParams())
					== nil
			skill = if class.AirShot and airborne then { id = "AirShot" } else nil
		end
		local cfg = skill and specials[skill.id]
		if not skill or not cfg or not run[skill.id] then
			return
		end
		local id: string = skill.id
		-- R again during a barrage stops it, between beats.
		local running = casts[character]
		if running then
			if running.id == "Barrage" and id == "Barrage" and running.beatsOpen then
				self:Cancel(character, "stopped")
			end
			return
		end
		-- Turned down: their client already started it and its cooldown, so it is told to take both back.
		if
			not canAct(character)
			or character:GetAttribute("HT_Blocking") ~= nil
			or endlag:IsBusy(character, now)
		then
			self._ended:FireClient(player, character, id, "refused")
			return
		end
		local used = lastUse[player]
		if not used then
			used = {}
			lastUse[player] = used
		end
		if
			player:GetAttribute("HT_NoCooldowns") ~= true
			and now - (used[id] or -math.huge)
				< cfg.Cooldown - GameConfig.Punch.CooldownTolerance
		then
			self._ended:FireClient(player, character, id, "refused")
			return
		end
		used[id] = now

		local flat = flatLook(character)
		local aim3 = flat
		if aim then
			local x, y, z = Moves.aim(aim.X, aim.Y, aim.Z)
			if x and y and z then
				aim3 = Vector3.new(x, y, z)
				local level = Vector3.new(x, 0, z)
				if level.Magnitude > 0.05 then
					flat = level.Unit
				end
			end
		end
		local cast: Cast = {
			id = id,
			player = player,
			cancelled = false,
			armored = cfg.ArmoredWindup == true,
			pressedAt = now,
			beatsOpen = false,
			from = (Combatants.rootOf(character) :: BasePart).Position,
		}
		casts[character] = cast
		character:SetAttribute(CAST_ATTRIBUTE, id)
		endlag:Start(character, id, now, CombatConfig.specialLead(id))
		self._started:FireAllClients(character, id, aim3)
		trace(`{player.Name} {id} starts`)
		task.spawn(function()
			local ok, problem = pcall(run[id], cast, character, flat, aim3, cfg)
			if not ok then
				warn(`[Haymaker Tussle] special {id} failed: {problem}`)
			end
			loose[cast] = nil
			-- Stopped by its owner: a short exit recovery before anything else (the guard included).
			if casts[character] == cast then
				casts[character] = nil
			end
			-- (a released projectile or trap may end after its thrower has started another cast: that one's mark stays)
			if character.Parent and casts[character] == nil then
				character:SetAttribute(CAST_ATTRIBUTE, nil)
			end
			if not cast.cancelled then
				self._ended:FireAllClients(character, id, "done")
				trace(`{player.Name} {id} done`)
			end
		end)
	end)

	-- A ROUND'S FILL BOT casts its kit's skill on a player's rules (bot plan section 8): the same kit lookup (its
	-- body's HT_Kit), the same refusals, cooldown, cast record and run. Its body is moved by DummyService.
	self._castAs = function(model: Model, slot: string, aim: Vector3?): (string?, any)
		local now = os.clock()
		if not Combatants.isAlive(model) or casts[model] then
			return nil, nil
		end
		local kit = book.Kits[model:GetAttribute("HT_Kit") or ""]
		local skill = kit and kit[slot]
		local cfg = skill and specials[skill.id]
		if not skill or not cfg or not run[skill.id] then
			return nil, nil
		end
		local id: string = skill.id
		if
			not canAct(model)
			or model:GetAttribute("HT_Blocking") ~= nil
			or endlag:IsBusy(model, now)
		then
			return nil, nil
		end
		local used = botUse[model]
		if not used then
			used = {}
			botUse[model] = used
		end
		if now - (used[id] or -math.huge) < cfg.Cooldown then
			return nil, nil
		end
		used[id] = now
		local flat = flatLook(model)
		local aim3 = flat
		if aim then
			local root = Combatants.rootOf(model)
			local toward = if root then aim - root.Position else aim
			local level = Vector3.new(toward.X, 0, toward.Z)
			if level.Magnitude > 0.05 then
				flat = level.Unit
				aim3 = flat
			end
		end
		local cast: Cast = {
			id = id,
			player = nil,
			cancelled = false,
			armored = cfg.ArmoredWindup == true,
			pressedAt = now,
			beatsOpen = false,
			from = (Combatants.rootOf(model) :: BasePart).Position,
		}
		casts[model] = cast
		model:SetAttribute(CAST_ATTRIBUTE, id)
		endlag:Start(model, id, now, CombatConfig.specialLead(id))
		self._started:FireAllClients(model, id, aim3)
		trace(`{model.Name} {id} starts (bot)`)
		task.spawn(function()
			local ok, problem = pcall(run[id], cast, model, flat, aim3, cfg)
			if not ok then
				warn(`[Haymaker Tussle] special {id} failed: {problem}`)
			end
			loose[cast] = nil
			if casts[model] == cast then
				casts[model] = nil
			end
			if model.Parent and casts[model] == nil then
				model:SetAttribute(CAST_ATTRIBUTE, nil)
			end
			if not cast.cancelled then
				self._ended:FireAllClients(model, id, "done")
			end
		end)
		return id, cfg
	end

	local function onPlayer(player: Player)
		player.CharacterRemoving:Connect(function(character)
			local cast = casts[character]
			if cast then
				cast.cancelled = true
				casts[character] = nil
			end
		end)
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		lastUse[player] = nil
		lastRequest[player] = nil
	end)
end

return SpecialService
