--!strict
-- RingOutSoundController - the ring-out call: when a player is counted out of the round, everyone hears one
-- flat sound over the fight (design/sound_ringout_plan.md, agreed by the owner 2026-12-11).
--
-- It listens to RoundService's RingOut remote (in ReplicatedStorage.HT_RoundState, which exists only while
-- rounds are on) and asks Core/RingOutCall whether this out plays: "knocked" and "fell" do, "left" doesn't,
-- and the outs of one batch play once. The sound is SoundBank's "ring_out" role, played 2D.
--
-- YOUR OWN KNOCKOUT (design/kill_mark_plan.md): when the out is credited to you (the remote's 7th argument, the
-- knocker's user id), you alone also hear your class's note, one step higher per knockout this round up to a fifth
-- (Core/KillMark). Roles kill_<Class>_<step> in SoundBank; until a class's notes are there, nothing plays.
--
-- Client only, no requests to the server. Cosmetic: a failed sound never touches the round.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Players = game:GetService("Players")

local Knit = require(ReplicatedStorage.Packages.Knit)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local KillMark = require(ReplicatedStorage.Shared.Core.KillMark)
local RingOutCall = require(ReplicatedStorage.Shared.Core.RingOutCall)
local Sfx = require(ReplicatedStorage.Shared.Sfx)
local SoundBank = require(ReplicatedStorage.Shared.Config.SoundBank)

local FOLDER = "HT_RoundState"
local REMOTE = "RingOut"
local GAP: number = (GameConfig :: any).Arena.EliminationBatchSeconds -- one call per settled batch

local RingOutSoundController = Knit.CreateController({
	Name = "RingOutSoundController",
})

local lastAt: number? = nil
local hooked: RemoteEvent? = nil
local mine = KillMark.new()

-- My note, once the batch's events are all in (several credits of mine in one batch arrive together).
local function playMyNote()
	local class = Players.LocalPlayer:GetAttribute("HT_Class")
	local role = KillMark.role(if type(class) == "string" then class else nil, KillMark.step(mine))
	if (SoundBank :: any)[role] then
		pcall(Sfx.play, role, nil, 0)
	end
end

local function onRingOut(_victim: string?, _credited: string?, cause: string?, ...: any)
	local args = table.pack(...)
	local knockerId: number? = if type(args[4]) == "number" then args[4] else nil -- 7th: the knocker's user id
	local batch: number? = if type(args[7]) == "number" then args[7] else nil -- 10th: the batch number
	local folder = ReplicatedStorage:FindFirstChild(FOLDER)
	local round = folder and folder:GetAttribute("Round")
	if
		KillMark.credit(
			mine,
			if type(round) == "number" then round else nil,
			batch,
			knockerId,
			Players.LocalPlayer.UserId
		)
	then
		task.defer(playMyNote)
	end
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
