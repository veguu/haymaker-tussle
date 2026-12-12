--!strict
-- CodesService - redeems a typed code (design/ui-style-plan-round2.md section 6). A client sends only the string it
-- typed (CodeRedeem); the server normalises and checks it with Core/Codes against the server-only list
-- (ServerScriptService.Server.CodesList), and on a good code saves the "used" mark and the Coins in ONE profile
-- change, so a double press pays once. The answer's line goes back on CodeResult. At most 5 tries a minute.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local Knit = require(ReplicatedStorage.Packages.Knit)
local AbilityKit = require(ReplicatedStorage.Shared.Core.AbilityKit)
local Codes = require(ReplicatedStorage.Shared.Core.Codes)
local Net = require(ReplicatedStorage.Shared.Net)
local CodesList = require(script.Parent.Parent.CodesList)

local TRIES = 5 -- per WINDOW seconds
local WINDOW = 60

local CodesService = Knit.CreateService({ Name = "CodesService" })

function CodesService:KnitStart()
	local book, problems = Codes.book(CodesList :: any)
	for _, problem in problems do
		warn(`[Codes] {problem}`)
	end
	local data = Knit.GetService("PlayerDataService")
	local result = Net.server("CodeResult")
	local tries: { [Player]: { number } } = {}
	Players.PlayerRemoving:Connect(function(player)
		tries[player] = nil
	end)

	Net.server("CodeRedeem").OnServerEvent:Connect(function(player: Player, raw: any)
		-- a few tries a minute: guessing codes is slow
		local now = os.clock()
		local list = tries[player] or {}
		local kept = {}
		for _, at in list do
			if now - at < WINDOW then
				table.insert(kept, at)
			end
		end
		if #kept >= TRIES then
			tries[player] = kept
			result:FireClient(player, "Too many tries. Wait a minute", false)
			return
		end
		table.insert(kept, now)
		tries[player] = kept

		if not data:Get(player) then
			result:FireClient(player, "Your data is still loading. Try again", false)
			return
		end
		local answer: Codes.Answer = "unknown"
		local paid = 0
		local saved = data:Update(player, function(profile: AbilityKit.Profile)
			local redeemed = Codes.sanitize(profile.codes)
			local said, coins, nextSet = Codes.redeem(book, redeemed, raw, os.time())
			answer, paid = said, coins
			if said ~= "ok" then
				return nil
			end
			return AbilityKit.withSaved(profile, "codes", nextSet, coins)
		end)
		if answer == "ok" and not saved then
			-- the profile has not loaded yet: nothing was paid or marked
			result:FireClient(player, "Your data is still loading. Try again", false)
			return
		end
		result:FireClient(player, Codes.words(answer, paid), answer == "ok")
	end)
end

return CodesService
