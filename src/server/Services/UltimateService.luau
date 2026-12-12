--!strict
-- UltimateService - BLOODLUST and the finisher (the rework, 2026-11-29; design/combat-rework-prompt.md
-- section 7). The rules are Core/Bloodlust, the numbers Config/CombatConfig.Bloodlust, the cutscene's
-- choreography Core/Ultimates (kept from the old ultimate).
--
-- BLOODLUST, per attacker AND target: my hits on fighter A fill MY meter toward A and nothing else
-- (CombatService calls Gain with both). After DecayDelay seconds (10, a design rule) without a hit on A,
-- only that meter fades; a fresh hit starts the wait over. The owner's client is sent the whole list
-- (BloodlustState) for the placeholder display; the highest is also published as HT_Ult / HT_UltReady on
-- the Player, which the existing badge already reads.
--
-- THE OPENING. A strong launch, knockback or slam-down of MINE on a fighter I have full Bloodlust toward
-- opens the finisher on them for OpeningSeconds (UltimateWindow to me: who, how long). Standing next to
-- them with a full meter opens nothing. G inside it (UltimateRequest: the fighter aimed at, or nothing)
-- is checked again in full when it arrives, then starts the finisher on that fighter.
--
-- THE FINISHER. Both are marked HT_Ultimate ("attacker" / "target"): nobody else can hit or bump either of
-- them (CombatService:CanFight), so two people can never finish the same target. Everyone is told
-- UltimateStarted(attacker, target, kit, anchor CFrame, attacker's start in the anchor's space, start time on
-- the shared server clock, flight end). From there every body is SET to the kit's timeline by whoever owns
-- it (a player's own client; DummyService for a bot), and the cinematic camera runs on both players'
-- screens; bystanders keep playing. At the timeline's end the target flies, on a scripted path, past the
-- edge and under the elimination line: the ring-out is certain, resolved once by the round's own flow, and
-- credited to the attacker. Then both are let go.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local ActiveArena = require(ReplicatedStorage.Shared.ActiveArena)
local Net = require(ReplicatedStorage.Shared.Net)
local Bloodlust = require(ReplicatedStorage.Shared.Core.Bloodlust)
local Ultimates = require(ReplicatedStorage.Shared.Core.Ultimates)
local Combatants = require(script.Parent.Parent.Combatants)
local BotStyles = require(ReplicatedStorage.Shared.Config.BotStyles)

local cfg = GameConfig.Ultimate
local lust: Bloodlust.Settings = CombatConfig.Bloodlust
local lustCfg: any = CombatConfig.Bloodlust
local ROLE_ATTRIBUTE = "HT_Ultimate"
local FIGHTER_TAG = "HT_Fighter"
local FILL_ATTRIBUTE = "HT_FillBot" -- a round's fill bot (DummyService): it holds Bloodlust of its own, by its body
local PUBLISH_SECONDS = 0.25

local UltimateService = Knit.CreateService({
	Name = "UltimateService",
})

-- My Bloodlust toward each fighter, and the finisher openings I hold (until when), both by the target's body:
-- a new body is a new fighter, so nothing stale survives a respawn.
-- The owner is the Player, or a round's fill bot's own body (bot plan section 8: the same rules for a bot).
type Owner = Instance
local meters: { [Owner]: { [Model]: Bloodlust.Meter } } = setmetatable({}, { __mode = "k" }) :: any
local windows: { [Owner]: { [Model]: number } } = setmetatable({}, { __mode = "k" }) :: any
local sent: { [Player]: string } = {}
local stateRemote: RemoteEvent? = nil
-- A bot or dummy being carried through an ultimate: DummyService asks for its pose here.
export type Carried = {
	line: Ultimates.Timeline,
	anchor: CFrame,
	startedAt: number, -- on the shared server clock
	flightFrom: Vector3?,
	flightEnd: Vector3,
	role: string?, -- "attacker" for a bot throwing the ultimate (posed to attackerFree); nil for its target
	attackerStart: Vector3?,
}
local carried: { [Model]: Carried } = setmetatable({}, { __mode = "k" }) :: any

local function weak(): any
	return setmetatable({}, { __mode = "k" })
end

-- Who holds Bloodlust for this body: its player, or itself when it is a round's fill bot.
local function ownerOf(model: Model): Owner?
	local player = Combatants.playerOf(model)
	if player then
		return player
	end
	return if model:GetAttribute(FILL_ATTRIBUTE) ~= nil then model else nil
end

local function isPlayer(owner: Owner): boolean
	return owner:IsA("Player")
end

-- The kit an owner wears: a player's, or the bot body's own HT_Kit.
local function kitOf(owner: Owner): string?
	if isPlayer(owner) then
		return Knit.GetService("AbilityService"):KitOf(owner :: Player)
	end
	local kit = owner:GetAttribute("HT_Kit")
	return if typeof(kit) == "string" then kit else nil
end

-- Free practice on the training grounds: every meter counts as full.
local function valueToward(player: Owner, target: Model, now: number): number
	if isPlayer(player) and player:GetAttribute("HT_TrainingFree") == true then
		return lust.Max
	end
	local mine = meters[player]
	return Bloodlust.value(lust, mine and mine[target], now)
end

-- Tells the owner where every meter stands, and keeps the badge's two attributes on the highest.
local function publish(player: Owner)
	if not isPlayer(player) then
		return -- a bot has no screen to tell
	end
	local now = os.clock()
	local list = {}
	local best = 0
	local signature = {}
	local mine = meters[player]
	local open = windows[player]
	for target, meter in mine or {} do
		local value = Bloodlust.value(lust, meter, now)
		if value <= 0 or not target.Parent then
			(mine :: any)[target] = nil
			continue
		end
		local untilAt = open and open[target]
		local left = if untilAt and untilAt > now then untilAt - now else 0
		best = math.max(best, value)
		table.insert(list, { target = target, value = math.floor(value + 0.5), open = left })
		table.insert(signature, `{target.Name}:{math.floor(value + 0.5)}:{left > 0}`)
	end
	if player:GetAttribute("HT_TrainingFree") == true then
		best = lust.Max
	end
	player:SetAttribute("HT_Ult", math.floor(best / lust.Max * (cfg :: any).Max + 0.5))
	player:SetAttribute("HT_UltReady", if best >= lust.Max then true else nil)
	table.sort(signature)
	local key = table.concat(signature, "|")
	if sent[player] ~= key and stateRemote then
		sent[player] = key
		stateRemote:FireClient(player :: Player, list)
	end
end

local function busy(model: Model): boolean
	return model:GetAttribute(ROLE_ATTRIBUTE) ~= nil
end

--- A hit by `attacker` on `target` worth `amount` Bloodlust (CombatConfig.Bloodlust.SetupGain, LaunchGain or
--- HeavyGain). It fills the attacker's meter toward that target, and no other. Players and a round's fill bots
--- have meters.
function UltimateService:Gain(attacker: Model, target: Model, amount: number)
	local player = ownerOf(attacker)
	if not player or busy(attacker) or target == attacker then
		return
	end
	local mine = meters[player]
	if not mine then
		mine = weak()
		meters[player] = mine
	end
	mine[target] = Bloodlust.gain(lust, mine[target], amount, os.clock())
	publish(player)
end

--- This attacker's Bloodlust toward this target right now, 0 to Max.
function UltimateService:Toward(attacker: Model, target: Model): number
	local player = ownerOf(attacker)
	return if player then valueToward(player, target, os.clock()) else 0
end

--- `attacker` just launched `target` this hard (studs/s; math.huge for a slam-down). A launch of at least
--- OpeningLaunch, with full Bloodlust toward that target, opens the finisher on them.
function UltimateService:OpenWindow(attacker: Model, target: Model, launch: number)
	local player = ownerOf(attacker)
	if not player or launch ~= launch or launch < lustCfg.OpeningLaunch then
		return
	end
	local now = os.clock()
	if valueToward(player, target, now) < lust.Max then
		return
	end
	if busy(attacker) or busy(target) or not Combatants.isAlive(target) then
		return
	end
	if not Ultimates.timeline(kitOf(player)) then
		return
	end
	local open = windows[player]
	if not open then
		open = weak()
		windows[player] = open
	end
	open[target] = now + lustCfg.OpeningSeconds
	if isPlayer(player) then
		self._window:FireClient(player :: Player, target, lustCfg.OpeningSeconds)
		publish(player)
	else
		-- A bot always takes its finisher (the owner: "always"), a person's reaction time after the opening.
		task.delay(BotStyles.Level.ReactionSeconds, function()
			if self._tryStart then
				self._tryStart(player, attacker, target)
			end
		end)
	end
end

--- Is this fighter in an ultimate (either side of it)?
function UltimateService:IsBusy(model: Model): boolean
	return busy(model)
end

--- A bot or dummy being carried through an ultimate, for DummyService to pose; nil otherwise.
function UltimateService:CarriedPose(model: Model): Carried?
	return carried[model]
end

local function release(model: Model)
	carried[model] = nil
	if model.Parent then
		model:SetAttribute(ROLE_ATTRIBUTE, nil)
	end
end

local function start(self: any, player: Owner, attacker: Model, target: Model)
	local attackerRoot = Combatants.rootOf(attacker)
	local targetRoot = Combatants.rootOf(target)
	if not attackerRoot or not targetRoot then
		return
	end
	local kitId = kitOf(player)
	local line = Ultimates.timeline(kitId)
	if not line then
		return
	end
	-- Facing outward from the arena's middle when the target is in the round; otherwise away from the
	-- attacker.
	local arena = if CollectionService:HasTag(target, FIGHTER_TAG) and ActiveArena.hasArena()
		then ActiveArena.get()
		else nil
	local centre = if arena then Vector3.new(arena.CenterX, arena.CenterY, arena.CenterZ) else nil
	local anchor = Ultimates.anchor(targetRoot.Position, attackerRoot.Position, centre)
	local attackerStart = anchor:PointToObjectSpace(attackerRoot.Position)
	local _, lastTarget = Ultimates.pose(line, line.cinematic, attackerStart)
	local flightFrom = anchor:PointToWorldSpace(lastTarget)
	local flightEnd = Ultimates.flightEnd(cfg, arena, flightFrom, anchor.LookVector)
	local startedAt = workspace:GetServerTimeNow()

	-- The finisher spends the Bloodlust toward THIS fighter only, and every opening the attacker had.
	if meters[player] then
		meters[player][target] = nil
	end
	windows[player] = nil
	publish(player)
	attacker:SetAttribute(ROLE_ATTRIBUTE, "attacker")
	target:SetAttribute(ROLE_ATTRIBUTE, "target")
	-- Whatever the string left on them ends; the timeline holds them now.
	Knit.GetService("StatusService"):Release(target)
	-- A bot throwing it is posed by DummyService on the same timeline, as a player's own client poses them.
	if not Combatants.playerOf(attacker) then
		carried[attacker] = {
			line = line,
			anchor = anchor,
			startedAt = startedAt,
			flightEnd = flightEnd,
			role = "attacker",
			attackerStart = attackerStart,
		}
	end
	if not Combatants.playerOf(target) then
		carried[target] = {
			line = line,
			anchor = anchor,
			startedAt = startedAt,
			flightFrom = flightFrom,
			flightEnd = flightEnd,
		}
	end
	self._started:FireAllClients(
		attacker,
		target,
		kitId,
		anchor,
		attackerStart,
		startedAt,
		flightEnd
	)

	-- The throw: the ring-out is credited to the attacker however the target's body gets there. (kits-8i: in real
	-- seconds, the timeline's pauses added in)
	task.delay(Ultimates.realAt(line, line.cinematic), function()
		if target.Parent and attacker.Parent then
			Knit.GetService("RoundService"):NoteHit(target, attacker)
			Knit.GetService("StaggerService"):AddHit(target)
		end
	end)
	task.delay(Ultimates.realAt(line, line.attackerFree), function()
		release(attacker)
	end)
	task.delay(Ultimates.realAt(line, line.cinematic) + cfg.FlightSeconds, function()
		release(target)
		self._ended:FireAllClients(attacker, target)
	end)
end

function UltimateService:KnitInit()
	self._window = Net.server("UltimateWindow")
	self._request = Net.server("UltimateRequest")
	self._started = Net.server("UltimateStarted")
	self._ended = Net.server("UltimateEnded")
	stateRemote = Net.server("BloodlustState")
end

function UltimateService:KnitStart()
	-- G. The request may name the fighter aimed at; it is only ever a hint. Everything is checked again here.
	-- Taking an opening: everything checked again. `wanted` is only a hint (a player's aim, or a bot's target).
	local function tryStart(player: Owner, attacker: Model?, wanted: any)
		local attackerRoot = attacker and Combatants.rootOf(attacker)
		local open = windows[player]
		if
			not open
			or not attacker
			or not attackerRoot
			or not Combatants.isAlive(attacker)
			or busy(attacker)
			or attacker:GetAttribute("HT_Stunned") ~= nil
		then
			return
		end
		local now = os.clock()
		local combat = Knit.GetService("CombatService")
		local eligible: { Model } = {}
		local offsets: { { x: number, z: number } } = {}
		for target, untilAt in open do
			local root = Combatants.rootOf(target)
			if
				now <= untilAt
				and root
				and Combatants.isAlive(target)
				and not busy(target)
				and valueToward(player, target, now) >= lust.Max
				and combat:CanFight(attacker, target)
			then
				local offset = root.Position - attackerRoot.Position
				table.insert(eligible, target)
				table.insert(offsets, { x = offset.X, z = offset.Z })
			end
		end
		if #eligible == 0 then
			return
		end
		-- The one the client says it is aiming at, if that one is really eligible; else the one the body faces.
		local chosen: Model? = nil
		if typeof(wanted) == "Instance" and table.find(eligible, wanted) then
			chosen = wanted :: Model
		else
			local look = attackerRoot.CFrame.LookVector
			local index = Bloodlust.aimed(look.X, look.Z, offsets)
			chosen = if index then eligible[index] else nil
		end
		if chosen then
			start(self, player, attacker, chosen)
		end
	end
	self._tryStart = tryStart
	self._request.OnServerEvent:Connect(function(player: Player, wanted: any, ...)
		if select("#", ...) ~= 0 then
			return
		end
		tryStart(player, player.Character, wanted)
	end)

	-- Fading meters and closing openings are told to their owner a few times a second.
	local acc = 0
	RunService.Heartbeat:Connect(function(dt: number)
		acc += dt
		if acc < PUBLISH_SECONDS then
			return
		end
		acc = 0
		for _, player in Players:GetPlayers() do
			if meters[player] or sent[player] or player:GetAttribute("HT_TrainingFree") == true then
				publish(player)
			end
		end
	end)

	-- Nothing stale: a body that is gone takes every meter and opening about it, both ways.
	local function forget(player: Player, character: Model?)
		meters[player] = nil
		windows[player] = nil
		if character then
			for _, mine in meters do
				mine[character] = nil
			end
			for _, open in windows do
				open[character] = nil
			end
		end
		if player.Parent then
			publish(player)
		end
	end
	local function onPlayer(player: Player)
		player.CharacterRemoving:Connect(function(character)
			forget(player, character)
		end)
	end
	Players.PlayerAdded:Connect(onPlayer)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		forget(player, player.Character)
		sent[player] = nil
	end)
end

return UltimateService
