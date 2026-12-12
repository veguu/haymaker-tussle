--!strict
-- RingOutSoundController - the knockout sounds (design/sound_ringout_plan.md and design/kill_mark_plan.md, the owner's
-- answers of 2026-12-11).
--
-- THE KO HIT, for everyone: when the server predicts a launch will carry a fighter off the arena (KnockbackService,
-- Core/KoPredict) it fires Net "KoHit", and every client plays SoundBank "ring_out" (crit_hit) flat, on the frame of
-- the hit. The owner: "the crit hit plays on the hit that sends them off", then chose "Predict at the hit".
--
-- YOUR OWN KNOCKOUT, for you alone: when RoundService's RingOut settles an out credited to you (its 7th argument, the
-- knocker's user id), you hear your class's note, one step higher per knockout this round up to a fifth
-- (Core/KillMark). Roles kill_<Class>_<step> in SoundBank; until a class's notes are there, nothing plays.
--
-- The confirmed out has no sound of its own here: the ring-out finisher (design/ringout_vfx_plan.md) carries it,
-- with its own audio (the owner: "this will just be the ring out vfx, which will obviously have audio").
--
-- Client only, no requests to the server. Cosmetic: a failed sound never touches the round.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)
local KillMark = require(ReplicatedStorage.Shared.Core.KillMark)
local Net = require(ReplicatedStorage.Shared.Net)
local Sfx = require(ReplicatedStorage.Shared.Sfx)
local SoundBank = require(ReplicatedStorage.Shared.Config.SoundBank)

local FOLDER = "HT_RoundState"
local REMOTE = "RingOut"

local RingOutSoundController = Knit.CreateController({
	Name = "RingOutSoundController",
})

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

local function onRingOut(_victim: string?, _credited: string?, _cause: string?, ...: any)
	local args = table.pack(...)
	local knockerId: number? = if type(args[4]) == "number" then args[4] else nil -- 7th: the knocker's user id
	local batch: number? = if type(args[7]) == "number" then args[7] else nil -- 10th: the batch number
	local folder = ReplicatedStorage:FindFirstChild(FOLDER)
	local round = folder and folder:GetAttribute("Round")
	local roundNumber: number? = if type(round) == "number" then round else nil
	if KillMark.credit(mine, roundNumber, batch, knockerId, Players.LocalPlayer.UserId) then
		task.defer(playMyNote)
	end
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
	task.spawn(function()
		local koHit = Net.client("KoHit")
		if koHit then
			koHit.OnClientEvent:Connect(function()
				pcall(Sfx.play, "ring_out", nil, 0)
			end)
		end
	end)
end

return RingOutSoundController
