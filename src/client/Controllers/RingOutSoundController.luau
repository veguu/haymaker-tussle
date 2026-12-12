--!strict
-- RingOutSoundController - the ring-out call: when a player is counted out of the round, everyone hears one
-- flat sound over the fight (design/sound_ringout_plan.md, agreed by the owner 2026-12-11).
--
-- It listens to RoundService's RingOut remote (in ReplicatedStorage.HT_RoundState, which exists only while
-- rounds are on) and asks Core/RingOutCall whether this out plays: "knocked" and "fell" do, "left" doesn't,
-- and the outs of one batch play once. The sound is SoundBank's "ring_out" role, played 2D.
--
-- Client only, no requests to the server. Cosmetic: a failed sound never touches the round.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local RingOutCall = require(ReplicatedStorage.Shared.Core.RingOutCall)
local Sfx = require(ReplicatedStorage.Shared.Sfx)

local FOLDER = "HT_RoundState"
local REMOTE = "RingOut"
local GAP: number = (GameConfig :: any).Arena.EliminationBatchSeconds -- one call per settled batch

local RingOutSoundController = Knit.CreateController({
	Name = "RingOutSoundController",
})

local lastAt: number? = nil
local hooked: RemoteEvent? = nil

local function onRingOut(_victim: string?, _credited: string?, cause: string?)
	local now = os.clock()
	if not RingOutCall.shouldPlay(cause, now, lastAt, GAP) then
		return
	end
	lastAt = now
	pcall(Sfx.play, "ring_out", nil, 0)
end

local function hook(folder: Instance)
	local remote = folder:FindFirstChild(REMOTE)
	if remote and remote:IsA("RemoteEvent") and remote ~= hooked then
		hooked = remote
		remote.OnClientEvent:Connect(onRingOut)
	end
end

function RingOutSoundController:KnitStart()
	local folder = ReplicatedStorage:FindFirstChild(FOLDER)
	if folder then
		hook(folder)
	end
	ReplicatedStorage.ChildAdded:Connect(function(child)
		if child.Name == FOLDER then
			hook(child)
		end
	end)
end

return RingOutSoundController
