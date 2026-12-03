--!strict
-- FirstSessionService - tells Roblox's Analytics how players get into the game: the onboarding funnel and three
-- numbers (the rules, and what each one means, are in Core/FirstSession). It only WATCHES what RoundService and
-- RewardService already publish, changes nothing, and every send is in a pcall, so it can never touch a round.
--
-- Roblox takes these events from the server of a PUBLISHED game only; Studio sends nothing. To see what would be
-- sent in a play test, set workspace's attribute HaymakerFunnelDebug to true.
--
-- WHAT IT READS: HT_RoundState's Phase and Round, the player attributes HT_InRound, HT_Eliminated and HT_AFK, and
-- RewardService.Landed (a hit between two fighters in the round). Nothing comes from a client.

local AnalyticsService = game:GetService("AnalyticsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Config = require(ReplicatedStorage.Shared.Config.FirstSession)
local FirstSession = require(ReplicatedStorage.Shared.Core.FirstSession)
local Combatants = require(script.Parent.Parent.Combatants)

local IN_ROUND = "HT_InRound"
local ELIMINATED = "HT_Eliminated"
local AFK = "HT_AFK"
local FIELD = Enum.AnalyticsCustomFieldKeys.CustomField01.Name

local FirstSessionService = Knit.CreateService({
	Name = "FirstSessionService",
})

local states: { [Player]: FirstSession.State } = {}
local roundState: Instance? = nil

local function trace(message: string)
	if workspace:GetAttribute("HaymakerFunnelDebug") then
		print(`[FirstSession] {message}`)
	end
end

local function send(player: Player, log: FirstSession.Log)
	if log.kind == "step" then
		trace(`{player.Name} step {log.step} {log.name}`)
	else
		trace(`{player.Name} {log.name} = {log.value} ({log.field})`)
	end
	if RunService:IsStudio() then
		return
	end
	local ok, err = pcall(function()
		if log.kind == "step" then
			AnalyticsService:LogOnboardingFunnelStepEvent(player, log.step :: number, log.name)
		else
			AnalyticsService:LogCustomEvent(
				player,
				log.name,
				log.value :: number,
				{ [FIELD] = log.field or "None" }
			)
		end
	end)
	if not ok then
		warn(`[FirstSession] {log.name} not sent: {err}`)
	end
end

local function tell(player: Player, event: FirstSession.Event)
	local state = states[player]
	if not state then
		return
	end
	local nextState, logs = FirstSession.handle(state, Config.Steps, event)
	states[player] = nextState
	for _, log in logs do
		send(player, log)
	end
end

local function phaseNow(): string
	local phase = roundState and roundState:GetAttribute("Phase")
	return if typeof(phase) == "string" then phase else "None"
end

local function roundNow(): number
	local round = roundState and roundState:GetAttribute("Round")
	return if typeof(round) == "number" then round else 0
end

local function added(player: Player)
	if states[player] then
		return
	end
	local state, logs = FirstSession.new(Config.Steps, os.clock(), phaseNow())
	states[player] = state
	for _, log in logs do
		send(player, log)
	end
	player:GetAttributeChangedSignal(IN_ROUND):Connect(function()
		if player:GetAttribute(IN_ROUND) then
			tell(player, { kind = "picked" })
			return
		end
		-- RoundService clears HT_InRound just BEFORE it marks someone eliminated: look once it has done both
		task.defer(function()
			tell(player, { kind = "roundDone", out = player:GetAttribute(ELIMINATED) == true })
		end)
	end)
	player:GetAttributeChangedSignal(AFK):Connect(function()
		if player:GetAttribute(AFK) then
			tell(player, { kind = "afk" })
		end
	end)
	player.CharacterAdded:Connect(function()
		tell(player, { kind = "lobby" })
	end)
	if player.Character then
		tell(player, { kind = "lobby" })
	end
end

function FirstSessionService:KnitStart()
	if not Config.Enabled then
		return
	end
	Players.PlayerRemoving:Connect(function(player)
		tell(player, { kind = "left", now = os.clock() })
		states[player] = nil
	end)
	-- (an older RewardService without the signal only costs us the hit count)
	local landed = Knit.GetService("RewardService").Landed
	if landed then
		landed.Event:Connect(function(by: Model)
			local player = Combatants.playerOf(by)
			if player then
				tell(player, { kind = "hit" })
			end
		end)
	end
	-- The folder goes in when RoundService starts (never, with rounds switched off).
	task.spawn(function()
		local found = ReplicatedStorage:WaitForChild("HT_RoundState", 10)
		roundState = found
		if found then
			found:GetAttributeChangedSignal("Phase"):Connect(function()
				if phaseNow() ~= "Fighting" then
					return
				end
				for _, player in Players:GetPlayers() do
					if player:GetAttribute(IN_ROUND) then
						tell(player, { kind = "fight", now = os.clock(), round = roundNow() })
					end
				end
			end)
		end
		Players.PlayerAdded:Connect(added)
		for _, player in Players:GetPlayers() do
			added(player)
		end
	end)
end

return FirstSessionService
