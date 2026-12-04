--!strict
-- AdminService - the owner's admin panel on the server (owner 2026-11-27: "Yes, all of it"). Everything the panel
-- changes in the game is done here or by the service that owns it; AdminController only draws the panel.
--
-- WHO: Core/Admin.allowed with Config/Admin - the owner's UserId, or anyone in a Studio play test of the place.
-- Decided here when a player joins (the player attribute HT_Admin, all the client looks at) and checked again on
-- EVERY request. Nobody else is offered the panel, and anyone else's requests are dropped without a reply.
-- WHAT: one remote, AdminCommand: a command name and at most one value. Core/Admin.check refuses unknown commands,
-- wrong kinds, NaN, infinity and extra values; requests faster than Admin.RateSeconds are dropped. Every command
-- that runs is logged to the server's output ([Admin] name, UserId, command, value). There are NO economy
-- commands: nothing here gives Coins, classes or items. Config/Admin.Enabled = false switches it all off.
-- REPLY: AdminState, to that player only: the panel's state and a line saying what happened. Also sent to every
-- admin when the map changes (its teleport spots change with it).
--
-- THE COMMANDS (Core/Admin.COMMANDS):
--   round.*        RoundService's admin calls: start now, stop (no winner), hold the countdown, restart on the same
--                  map, the next round, a fight time limit
--   npc.passive    workspace HT_BotsPassive: every bot picks nobody, so none chases or punches (DummyService)
--   npc.freeze     everyone but the admins anchored where they stand, and HT_BotsFrozen (bots stop thinking);
--                  off lets go of exactly the bodies it anchored
--   npc.fill       bot fill on or off for the next rounds (RoundService)
--   npc.spawn      N fill bots: on the arena's spawn oval (joining a round that's on), or in the lobby between rounds
--   npc.clear      every fill bot removed
--   stagger.reset  everyone's HT_Stagger back to 0 (StaggerService)
--   map.*          MapService's admin calls: switch (everything, behind the fade), reload, lock for the next rounds
--   self.guard     HT_AdminGuard on the asking player: no knockback (KnockbackService) and no ring-out (RoundService)
--   self.ignore    HT_AdminIgnored on the asking player: bots leave them alone (DummyService)
--   self.teleport  to a spot of the live map (Core/Admin.spots: centre, edges, a spawn, the map's landmarks from
--                  MapEnvironments, parts or attachments in the map named HT_Spot_<name>) or "lobby"
--   feel.set       the Feel tab's numbers (Core/Feel, Config/Feel), as one text: what it leaves out is the game's own.
--                  They change for everyone in the server, so only in Studio and in private servers. Clients read
--                  them from workspace HT_Feel (FeelController).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local AdminConfig = require(ReplicatedStorage.Shared.Config.Admin)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local FeelConfig = require(ReplicatedStorage.Shared.Config.Feel)
local Envs = require(ReplicatedStorage.Shared.Config.MapEnvironments)
local Admin = require(ReplicatedStorage.Shared.Core.Admin)
local Feel = require(ReplicatedStorage.Shared.Core.Feel)
local ActiveArena = require(ReplicatedStorage.Shared.ActiveArena)
local Net = require(ReplicatedStorage.Shared.Net)
local Combatants = require(script.Parent.Parent.Combatants)

local cfg: any = AdminConfig
local arena: any = GameConfig.Arena
local CENTER = Vector3.new(arena.CenterX, arena.CenterY, arena.CenterZ)
local ADMIN = "HT_Admin" -- on a player: the server let them have the panel
local GUARD = "HT_AdminGuard"
local IGNORED = "HT_AdminIgnored"
local PASSIVE = "HT_BotsPassive"
local FROZEN = "HT_BotsFrozen"
local FEEL = "HT_Feel" -- on workspace: the Feel tab's set in force, as text; none is the game's own numbers
local feelDefaults = Feel.read(FeelConfig, CombatConfig)
local SPOT_PREFIX = "HT_Spot_" -- a part or attachment in the map's model named this marks a teleport spot

local AdminService = Knit.CreateService({
	Name = "AdminService",
})

local allowed: { [Player]: boolean } = {}
local lastAsk: { [Player]: number } = {}
local anchoredByUs: { [BasePart]: boolean } = {} -- roots npc.freeze anchored: only these are let go
local freezing = false
local botsFrozenBefore = false
local spawning = false
local reply: RemoteEvent
local bodyReset: RemoteEvent

local function service(name: string): any
	return Knit.GetService(name)
end

local function isAdmin(player: Player): boolean
	return allowed[player] == true and Admin.allowed(cfg, player.UserId, RunService:IsStudio())
end

-- The live map's teleport spots (none between rounds: there's no arena up).
local function mapSpots(): { Admin.Spot }
	if not ActiveArena.hasArena() then
		return {}
	end
	local id = ActiveArena.mapId()
	local entry: any = if id then Envs.Maps[id] else nil
	local env = entry and entry.environment
	local landmarks = (env and env.landmarks) or (Envs.Default :: any).landmarks
	local marked = {}
	local model = workspace:FindFirstChild("HT_Map")
	if model then
		for _, d in model:GetDescendants() do
			if string.sub(d.Name, 1, #SPOT_PREFIX) == SPOT_PREFIX then
				local at = if d:IsA("BasePart")
					then d.Position
					elseif d:IsA("Attachment") then d.WorldPosition
					else nil
				if at then
					local rel = at - CENTER
					table.insert(marked, {
						name = string.sub(d.Name, #SPOT_PREFIX + 1),
						x = rel.X,
						y = rel.Y,
						z = rel.Z,
					})
				end
			end
		end
	end
	return Admin.spots(ActiveArena.get(), landmarks, marked)
end

local function stateFor(player: Player): { [string]: any }
	local round = service("RoundService"):AdminState()
	local maps = service("MapService")
	local spots = {}
	for _, s in mapSpots() do
		table.insert(spots, { id = s.id, name = s.name })
	end
	table.insert(spots, { id = "lobby", name = "The lobby" })
	return {
		phase = round.phase,
		paused = round.paused,
		fightLimit = round.fightLimit,
		fill = round.fill,
		passive = workspace:GetAttribute(PASSIVE) == true,
		freeze = freezing,
		bots = #service("DummyService"):FillBots(),
		maps = maps:AdminMaps(),
		map = maps:GetActive(),
		lock = maps:AdminLocked(),
		guard = player:GetAttribute(GUARD) == true,
		ignore = player:GetAttribute(IGNORED) == true,
		spots = spots,
	}
end

-- Moves a player's body onto `spot` with nothing left over from what it was doing (as a round places fighters).
local function moveTo(player: Player, spot: CFrame): boolean
	local character = player.Character
	local root = character and Combatants.rootOf(character)
	if not (character and root and Combatants.isAlive(character)) then
		return false
	end
	service("KickService"):Release(character)
	service("ClashService"):EndFor(character, "fell")
	service("TrainingService"):Release(player)
	service("LobbyService"):Release(player)
	root.AssemblyLinearVelocity = Vector3.zero
	character:PivotTo(spot * root.CFrame:ToObjectSpace(character:GetPivot()))
	bodyReset:FireClient(player, spot.LookVector, "moved")
	return true
end

-- The standing place at a spot: the top of whatever solid is under it (looked for from SpotProbe above), facing
-- the arena's middle.
local function standAt(s: Admin.Spot): CFrame
	local base = CENTER + Vector3.new(s.x, s.y, s.z)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { workspace:FindFirstChild("HT_Map") :: Instance }
	params.RespectCanCollide = true
	local from = base + Vector3.new(0, cfg.SpotProbe, 0)
	local hit = workspace:Raycast(from, Vector3.new(0, -cfg.SpotProbe * 2, 0), params)
	local at = (if hit then hit.Position else base) + Vector3.new(0, cfg.SpotLift, 0)
	local toward = Vector3.new(CENTER.X, at.Y, CENTER.Z)
	if (toward - at).Magnitude < 1 then
		return CFrame.lookAt(at, at - Vector3.zAxis)
	end
	return CFrame.lookAt(at, toward)
end

local function setFreeze(on: boolean): string
	if on == freezing then
		return if on then "everyone is already frozen" else "nobody is frozen"
	end
	freezing = on
	if on then
		botsFrozenBefore = workspace:GetAttribute(FROZEN) == true
		workspace:SetAttribute(FROZEN, true)
		local count = 0
		for _, model in Combatants.all() do
			local root = Combatants.rootOf(model)
			local player = Combatants.playerOf(model)
			if root and not root.Anchored and not (player and allowed[player]) then
				root.AssemblyLinearVelocity = Vector3.zero
				root.Anchored = true
				anchoredByUs[root] = true
				count += 1
			end
		end
		return `froze {count} fighters`
	end
	for root in anchoredByUs do
		if root.Parent then
			root.Anchored = false
			local owner = root.Parent and Players:GetPlayerFromCharacter(root.Parent)
			pcall(root.SetNetworkOwner, root, owner) -- a bot back on the server, a player back on their client
		end
	end
	table.clear(anchoredByUs)
	workspace:SetAttribute(FROZEN, if botsFrozenBefore then true else nil)
	return "everyone moves again"
end

local HANDLERS: { [string]: (Player, any) -> string } = {
	state = function()
		return ""
	end,
	["round.start"] = function()
		return service("RoundService"):AdminStart()
	end,
	["round.stop"] = function()
		return service("RoundService"):AdminStop()
	end,
	["round.pause"] = function(_, on)
		return service("RoundService"):AdminPause(on)
	end,
	["round.restart"] = function()
		return service("RoundService"):AdminRestart(true)
	end,
	["round.next"] = function()
		return service("RoundService"):AdminRestart(false)
	end,
	["round.length"] = function(_, seconds)
		return service("RoundService"):AdminLength(seconds)
	end,
	["npc.passive"] = function(_, on)
		workspace:SetAttribute(PASSIVE, if on then true else nil)
		return if on then "NPCs passive: no chasing, no punching" else "NPCs fight again"
	end,
	["npc.freeze"] = function(_, on)
		return setFreeze(on)
	end,
	["npc.fill"] = function(_, on)
		return service("RoundService"):AdminFill(on)
	end,
	["npc.spawn"] = function(_, count)
		if spawning then
			return "still building the last NPCs"
		end
		local room = cfg.MaxBots - #service("DummyService"):FillBots()
		local n = math.min(count, room)
		if n <= 0 then
			return `already {cfg.MaxBots} NPCs (the most)`
		end
		spawning = true
		local ok, made = pcall(function()
			return service("RoundService"):AdminSpawn(n)
		end)
		spawning = false
		if not ok then
			warn(`[Admin] spawn failed: {made}`)
			return "spawning failed (see the server output)"
		end
		return `spawned {made} NPCs`
	end,
	["npc.clear"] = function()
		local dummies = service("DummyService")
		local count = #dummies:FillBots()
		dummies:ClearFill()
		return `removed {count} NPCs`
	end,
	["stagger.reset"] = function()
		local stagger = service("StaggerService")
		local count = 0
		for _, model in Combatants.all() do
			stagger:Reset(model)
			count += 1
		end
		return `stagger reset on {count} fighters`
	end,
	["map.switch"] = function(_, id)
		return service("MapService"):AdminSwitch(id)
	end,
	["map.reload"] = function()
		return service("MapService"):AdminReload()
	end,
	["map.lock"] = function(_, on)
		return service("MapService"):AdminLock(on)
	end,
	["self.guard"] = function(player, on)
		player:SetAttribute(GUARD, if on then true else nil)
		return if on then "you: no knockback, no ring-out" else "you: knockback and ring-outs again"
	end,
	["self.ignore"] = function(player, on)
		player:SetAttribute(IGNORED, if on then true else nil)
		return if on then "NPCs ignore you" else "NPCs see you again"
	end,
	["self.teleport"] = function(player, id)
		if id == "lobby" then
			service("RoundService"):SendToLobby(player)
			return "sent to the lobby"
		end
		for _, s in mapSpots() do
			if s.id == id then
				return if moveTo(player, standAt(s))
					then `teleported: {s.name}`
					else "no body to move (respawning?)"
			end
		end
		return "that spot isn't on this map (it may have changed)"
	end,
	["feel.set"] = function(_, text)
		if not Feel.placeAllowed(RunService:IsStudio(), game.PrivateServerOwnerId) then
			return "refused: the Feel tab works in Studio and private servers only"
		end
		local set, why = Feel.parse(FeelConfig, feelDefaults, text)
		if not set then
			return `refused: {why}`
		end
		Feel.apply(FeelConfig, CombatConfig, GameConfig, feelDefaults, set)
		local short = Feel.format(FeelConfig, set)
		workspace:SetAttribute(FEEL, if short ~= "" then short else nil)
		return "feel numbers changed: the next punch or dash uses them"
	end,
}

function AdminService:KnitInit()
	reply = Net.server("AdminState")
	bodyReset = Net.server("BodyReset")
end

function AdminService:KnitStart()
	local command = Net.server("AdminCommand")
	if cfg.Enabled ~= true then
		return -- the kill switch: no panel for anyone; the remote exists but nobody is listened to
	end

	local function grant(player: Player)
		if Admin.allowed(cfg, player.UserId, RunService:IsStudio()) then
			allowed[player] = true
			player:SetAttribute(ADMIN, true)
		end
	end
	Players.PlayerAdded:Connect(grant)
	for _, player in Players:GetPlayers() do
		task.spawn(grant, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		allowed[player] = nil
		lastAsk[player] = nil
	end)

	command.OnServerEvent:Connect(function(player: Player, name: any, ...)
		if not isAdmin(player) then
			return
		end
		local now = os.clock()
		if not Admin.rateOk(lastAsk[player], now, cfg.RateSeconds) then
			return
		end
		lastAsk[player] = now
		local ok, value = Admin.check(cfg, name, (...), select("#", ...))
		if not ok then
			reply:FireClient(player, stateFor(player), `refused: {value}`)
			return
		end
		if name ~= "state" then
			print(
				`[Admin] {player.Name} ({player.UserId}): {name}{if value ~= nil
						and name ~= "feel.set" -- a blind test
					then " " .. tostring(value)
					else ""}`
			)
		end
		local ran, message = pcall(HANDLERS[name], player, value)
		if not ran then
			warn(`[Admin] {name} failed: {message}`)
			message = `{name} failed (see the server output)`
		end
		if player.Parent then
			reply:FireClient(player, stateFor(player), message)
		end
	end)

	-- the map changed: every admin's spots (and the map line) change with it
	local mapState = ReplicatedStorage:WaitForChild("HT_MapState")
	mapState:GetAttributeChangedSignal("Seq"):Connect(function()
		task.defer(function()
			for player in allowed do
				if player.Parent then
					reply:FireClient(player, stateFor(player), nil)
				end
			end
		end)
	end)
end

return AdminService
