--!strict
-- FeelLogService - the server's half of the feel recorder (design/combat-feel-plan.md. Rules: Core/FeelLog).
--
-- While someone who may have the admin panel is in the server, it remembers the last few seconds of what the server
-- decided: every line the combat services trace (a punch thrown, refused and why, a hit, a miss, a stun), and the
-- launches. When that person taps the mark key, their client asks for the moments round the tap and gets them back,
-- to be joined with what their own screen recorded.
--
-- It only listens (shared/FeelTap). It changes no rule, and with no such person in the server it remembers nothing.
-- The request carries one number, the mark's, and is checked every time: who is asking, how often, and that number.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Knit = require(ReplicatedStorage.Packages.Knit)
local AdminConfig = require(ReplicatedStorage.Shared.Config.Admin)
local FeelLogConfig = require(ReplicatedStorage.Shared.Config.FeelLog)
local Admin = require(ReplicatedStorage.Shared.Core.Admin)
local FeelLog = require(ReplicatedStorage.Shared.Core.FeelLog)
local FeelTap = require(ReplicatedStorage.Shared.FeelTap)
local Net = require(ReplicatedStorage.Shared.Net)

local cfg: any = FeelLogConfig
local adminCfg: any = AdminConfig

local FeelLogService = Knit.CreateService({
	Name = "FeelLogService",
})

local log = FeelLog.new(cfg.ServerKeepSeconds, cfg.ServerMaxEntries)
local listeners: { [Player]: boolean } = {}
local lastMark: { [Player]: number } = {}

local function remember(kind: string, data: any)
	FeelLog.push(log, workspace:GetServerTimeNow(), kind, data)
end

-- Listening costs a little on every punch, so it only happens while someone could ask for it.
local function refresh()
	if next(listeners) ~= nil then
		if not FeelTap.on then
			FeelTap.listen(remember)
		end
	else
		FeelTap.listen(nil)
		FeelLog.clear(log)
	end
end

function FeelLogService:KnitStart()
	local mark = Net.server("FeelMark")
	local data = Net.server("FeelMarkData")
	if adminCfg.Enabled ~= true then
		return -- no admin panel, no recorder: the remotes exist but nobody is listened to
	end

	local function joined(player: Player)
		if Admin.allowed(adminCfg, player.UserId, RunService:IsStudio()) then
			listeners[player] = true
			refresh()
		end
	end
	Players.PlayerAdded:Connect(joined)
	for _, player in Players:GetPlayers() do
		joined(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		listeners[player] = nil
		lastMark[player] = nil
		refresh()
	end)

	mark.OnServerEvent:Connect(function(player: Player, id: any, ...)
		if not listeners[player] or select("#", ...) ~= 0 then
			return
		end
		local number = FeelLog.markId(cfg, id)
		if not number then
			return
		end
		local now = os.clock()
		local last = lastMark[player]
		if last ~= nil and now - last < cfg.MarkGapSeconds then
			return
		end
		lastMark[player] = now
		local heardAt = workspace:GetServerTimeNow()
		-- The mark keeps what happens just after the tap as well, so the answer waits for that.
		task.delay(cfg.AfterSeconds + cfg.ServerSlackSeconds, function()
			if player.Parent == nil or not listeners[player] then
				return
			end
			local from, to = FeelLog.serverWindow(cfg, heardAt)
			data:FireClient(player, number, FeelLog.slice(log, from, to))
		end)
	end)
end

return FeelLogService
