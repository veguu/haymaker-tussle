--!strict
-- ShopService - the Shop (design/ui-style-plan-round2.md section 7): coin packs for Robux and emotes for Coins.
--
-- COIN PACKS. This is the ONLY script in the game that sets MarketplaceService.ProcessReceipt (a second assignment
-- would silently replace it). The method is the vault's "24 Worked Builds/Shop with Game Passes and Developer
-- Products End to End": the receipt's pack and the PurchaseId are saved in ONE profile change and written to the
-- store (PlayerDataService:SaveNow) before PurchaseGranted is answered; a receipt already in the profile is granted
-- without paying again; any doubt (the buyer not here, data not loaded, an unknown product, a failed save, an
-- error) answers NotProcessedYet, and Roblox delivers it again later. Nothing is granted on
-- PromptProductPurchaseFinished.
--
-- EMOTES. ShopBuy(id) buys one with Coins (Core/Emotes.buy: price and owned checked here, saved with the Coins in
-- one change); ShopEquip(id) puts an owned one on the wheel or takes it off; ShopBuy(nil) sends the shop state.
-- EmotePlay(id) plays an equipped emote: the server checks it and tells every client (EmoteShown), which play the
-- clip and its music on that body. Moving, punching or being hit stops it on each client.

local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)
local AbilityKit = require(ReplicatedStorage.Shared.Core.AbilityKit)
local Emotes = require(ReplicatedStorage.Shared.Core.Emotes)
local Net = require(ReplicatedStorage.Shared.Net)
local ShopConfig = require(ReplicatedStorage.Shared.Config.Shop)

local cfg: any = ShopConfig
local PER_SECOND = 4 -- shop and emote requests a player may send a second

local ShopService = Knit.CreateService({ Name = "ShopService" })

function ShopService:KnitStart()
	local data = Knit.GetService("PlayerDataService")
	local state = Net.server("ShopState")
	local shown = Net.server("EmoteShown")
	local granting: { [string]: boolean } = {} -- PurchaseIds being handled in this server right now
	local playing: { [Player]: string } = {}

	local buckets: { [Player]: { at: number, n: number } } = {}
	local function allowed(player: Player): boolean
		local now = os.clock()
		local bucket = buckets[player]
		if not bucket or now - bucket.at >= 1 then
			bucket = { at = now, n = 0 }
			buckets[player] = bucket
		end
		bucket.n += 1
		return bucket.n <= PER_SECOND
	end
	Players.PlayerRemoving:Connect(function(player)
		buckets[player] = nil
		playing[player] = nil
	end)

	local function send(player: Player, said: string?)
		local profile = data:Get(player)
		if not profile then
			return
		end
		local saved = Emotes.sanitize(cfg, profile.emotes)
		state:FireClient(player, { owned = saved.owned, equipped = saved.equipped }, said)
	end

	-- COIN PACKS --------------------------------------------------------------------------------------------------
	local function grant(receipt: any): Enum.ProductPurchaseDecision
		local player = Players:GetPlayerByUserId(receipt.PlayerId)
		if not player or not data:Get(player) then
			return Enum.ProductPurchaseDecision.NotProcessedYet -- delivered again when they are in a server
		end
		local purchaseId = tostring(receipt.PurchaseId)
		if granting[purchaseId] then
			return Enum.ProductPurchaseDecision.NotProcessedYet -- a call already handling it
		end
		local profile = data:Get(player) :: AbilityKit.Profile
		local receipts = Emotes.receipts(profile.receipts)
		if receipts[purchaseId] then
			-- granted before (maybe the answer was lost); make sure it is in the store
			return if data:SaveNow(player)
				then Enum.ProductPurchaseDecision.PurchaseGranted
				else Enum.ProductPurchaseDecision.NotProcessedYet
		end
		local pack = Emotes.packFor(cfg, receipt.ProductId)
		if not pack then
			warn(`[Shop] a receipt for product {receipt.ProductId}, which this game does not sell`)
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end
		granting[purchaseId] = true
		local updated = data:Update(player, function(current: AbilityKit.Profile)
			local now = Emotes.receipts(current.receipts)
			if now[purchaseId] then
				return nil
			end
			return AbilityKit.withSaved(
				current,
				"receipts",
				Emotes.withReceipt(now, purchaseId),
				pack.coins
			)
		end)
		local stored = updated ~= nil and data:SaveNow(player)
		granting[purchaseId] = nil
		if not stored then
			-- the Coins may be in this session's copy, but it is not in the store: Roblox sends it again, and
			-- the saved PurchaseId (once it lands) stops a second payment
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end
		send(player, `+{pack.coins} Coins!`)
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
	MarketplaceService.ProcessReceipt = function(receipt: any)
		local ok, decision = pcall(grant, receipt)
		if not ok then
			warn(`[Shop] receipt failed: {decision}`)
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end
		return decision
	end

	-- EMOTES -------------------------------------------------------------------------------------------------------
	Net.server("ShopBuy").OnServerEvent:Connect(function(player: Player, id: any)
		if not allowed(player) then
			return
		end
		if id == nil then
			send(player, nil)
			return
		end
		if typeof(id) ~= "string" or not Emotes.find(cfg, id) then
			return -- not an emote the shop sells
		end
		local said: string? = nil
		data:Update(player, function(profile: AbilityKit.Profile)
			local saved = Emotes.sanitize(cfg, profile.emotes)
			local answer, price, nextSaved = Emotes.buy(cfg, saved, profile.coins, id)
			if answer == "poor" then
				said = "Not enough Coins"
			elseif answer == "ok" then
				local def = Emotes.find(cfg, id) :: any
				said = `{def.name} is yours! Press {cfg.EmoteKey}`
				return AbilityKit.withSaved(profile, "emotes", nextSaved, -price)
			end
			return nil
		end)
		send(player, said)
	end)

	Net.server("ShopEquip").OnServerEvent:Connect(function(player: Player, id: any)
		if not allowed(player) then
			return
		end
		data:Update(player, function(profile: AbilityKit.Profile)
			local nextSaved = Emotes.toggle(cfg, Emotes.sanitize(cfg, profile.emotes), id)
			return if nextSaved then AbilityKit.withSaved(profile, "emotes", nextSaved, 0) else nil
		end)
		send(player, nil)
	end)

	Net.server("EmotePlay").OnServerEvent:Connect(function(player: Player, id: any)
		if not allowed(player) then
			return
		end
		local profile = data:Get(player)
		if id == nil then
			if playing[player] then
				playing[player] = nil
				shown:FireAllClients(player, nil)
			end
			return
		end
		if not profile or not Emotes.canPlay(Emotes.sanitize(cfg, profile.emotes), id) then
			return
		end
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if not humanoid or humanoid.Health <= 0 then
			return
		end
		playing[player] = id
		shown:FireAllClients(player, id)
	end)
end

return ShopService
