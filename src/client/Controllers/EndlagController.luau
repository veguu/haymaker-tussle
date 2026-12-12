--!strict
-- EndlagController - this player's recovery after every move (Core/Endlag, on GameConfig.Endlag). While
-- it's running, no new move starts: the controllers that own the keys ask IsBusy / BusyUntil first, and
-- tell it when a move of theirs starts (Start), lands (Landed) or was refused by the server (Undo).
-- The server keeps the same lock for the attacks (EndlagService); this is what makes the keys and the
-- HUD agree with it at once.
--
-- It sees one thing for itself: a dash starting (MovementController.Propelled).
-- (The dive kick's end, read from HT_Skill, went with the dive: 2026-11-25.)

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Endlag = require(ReplicatedStorage.Shared.Core.Endlag)

-- GameConfig's numbers, with the kits' skills' laid over them (Config/Abilities.Endlag).
local cfg: any = Endlag.with(GameConfig.Endlag :: any, Abilities.Endlag)
CombatConfig.Copies.Endlag[cfg] = true -- the admin panel's Feel tab can change a recovery

local EndlagController = Knit.CreateController({
	Name = "EndlagController",
})

local busyUntil = -math.huge
local before = -math.huge -- the lock as it was before the last Start, for Undo
local lastMove: string? = nil
local landed = false -- the last move was an attack that landed: the hit-confirm cancel may cut it
-- Which moves a landed punch's recovery lets through (Config/CombatConfig.Input.HitCancels, design/flow-plan.md).
local cancels: { [string]: any } = (CombatConfig.Input :: any).HitCancels or {}

--- When the current endlag ends (os.clock()); a time in the past when there's none.
function EndlagController:BusyUntil(): number
	return if cfg.Enabled then busyUntil else -math.huge
end

--- When the PUNCH this player is recovering from stops locking (os.clock()); a time in the past when the lock in
--- force is not a punch's, or there is none. A jump and a block wait for it (Core/Endlag.punchBusy).
function EndlagController:PunchBusyUntil(): number
	return if cfg.Enabled and Endlag.isPunch(lastMove) then busyUntil else -math.huge
end

--- Is this player still recovering from a move right now?
function EndlagController:IsBusy(): boolean
	return Endlag.busy(cfg, busyUntil, os.clock())
end

--- Does the lock right now let `wanted` ("Dash", "Jump", "Skill") cut it: a landed punch's (Core/Endlag.hitCancels)?
function EndlagController:Cancels(wanted: string): boolean
	return Endlag.hitCancels(lastMove, landed, wanted, cancels)
end

--- When `wanted` may start, as far as the lock goes: now, after a landed punch that lets it through.
function EndlagController:BusyUntilFor(wanted: string): number
	return if self:Cancels(wanted) then -math.huge else self:BusyUntil()
end

function EndlagController:IsBusyFor(wanted: string): boolean
	return not self:Cancels(wanted) and self:IsBusy()
end

--- A move of this player's started now. `lead` is how long until its strike is over (0 or nothing
--- for a dash or blink).
function EndlagController:Start(move: string, lead: number?)
	before = busyUntil
	lastMove = move
	landed = false
	busyUntil = Endlag.started(cfg, move, os.clock(), lead, busyUntil)
end

--- The last attack landed (the server said so): its endlag is cut to the hit's.
function EndlagController:Landed()
	if lastMove then
		busyUntil = Endlag.landed(cfg, lastMove, busyUntil, os.clock())
		landed = true
	end
end

--- The server refused the last move, so it never happened: the lock goes back to what it was. With `move`, only if
--- that is still the last one.
function EndlagController:Undo(move: string?)
	if move and lastMove ~= move then
		return
	end
	busyUntil = before
	lastMove = nil
	landed = false
end

function EndlagController:KnitStart()
	Knit.GetController("MovementController").Propelled:Connect(function()
		self:Start("Dash")
	end)
	-- A new body starts with nothing to recover from.
	Players.LocalPlayer.CharacterAdded:Connect(function()
		busyUntil, before, lastMove = -math.huge, -math.huge, nil
	end)
end

return EndlagController
