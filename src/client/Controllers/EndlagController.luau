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
-- The last move's lock as Core/Endlag judges a cancel: which move, whether that attack landed (the hit-confirm cancel
-- may then cut it), when it started and, for a dash, its flight seconds (its end may be cut).
local lock: Endlag.Lock = {}
-- Which moves a landed punch's recovery lets through (Config/CombatConfig.Input.HitCancels, design/flow-plan.md), and
-- which may cut the end of a plain dash, from what share of its flight (Input.DashEndCancels). The server's lists.
local lists: Endlag.Lists = {
	hit = (CombatConfig.Input :: any).HitCancels or {},
	dashEnd = (CombatConfig.Input :: any).DashEndCancels or {},
}

--- When the current endlag ends (os.clock()); a time in the past when there's none.
function EndlagController:BusyUntil(): number
	return if cfg.Enabled then busyUntil else -math.huge
end

--- When the PUNCH this player is recovering from stops locking (os.clock()); a time in the past when the lock in
--- force is not a punch's, or there is none. A jump and a block wait for it (Core/Endlag.punchBusy).
function EndlagController:PunchBusyUntil(): number
	return if cfg.Enabled and Endlag.isPunch(lock.move) then busyUntil else -math.huge
end

--- Is this player still recovering from a move right now?
function EndlagController:IsBusy(): boolean
	return Endlag.busy(cfg, busyUntil, os.clock())
end

--- Does the lock let `wanted` ("Dash", "Jump", "Skill") cut it because a punch LANDED (Core/Endlag.hitCancels)? That
--- one also waives the punch's cooldown for a kit skill (CombatController).
function EndlagController:CancelsByHit(wanted: string): boolean
	return Endlag.hitCancels(lock.move, lock.landed, wanted, lists.hit)
end

--- Does the lock right now let `wanted` cut it: a landed punch's, or a plain dash's end for a kit skill (Core/Endlag.cuts)?
function EndlagController:Cancels(wanted: string): boolean
	return Endlag.cuts(lock, wanted, lists, os.clock())
end

--- When `wanted` may start, as far as the lock goes: now after a landed punch that lets it through, the dash's cut
--- point for a kit skill during a dash, else when the lock ends (Core/Endlag.freeAt).
function EndlagController:BusyUntilFor(wanted: string): number
	return Endlag.freeAt(cfg, busyUntil, lock, wanted, lists)
end

--- Is this player too busy right now to start `wanted` (Core/Endlag.busyFor)?
function EndlagController:IsBusyFor(wanted: string): boolean
	return Endlag.busyFor(cfg, busyUntil, lock, wanted, lists, os.clock())
end

--- Should a press of `wanted` that the lock turns down now be held until the server says whether the punch landed
--- (Core/Endlag.holdsForAnswer)? The keys' owners hold it, and judge it again once Answered or Landed.
function EndlagController:HoldsForAnswer(wanted: string): boolean
	return Endlag.holdsForAnswer(lock, wanted, lists, os.clock())
end

--- A move of this player's started now. `lead` is how long until its strike is over (0 or nothing
--- for a dash or blink). `dashFlies` is a dash's flight seconds (a kit skill may cut its end). A punch's answer
--- (hit or miss) is expected until its strike plus Input.AnswerWaitSeconds.
function EndlagController:Start(move: string, lead: number?, dashFlies: number?)
	local now = os.clock()
	before = busyUntil
	lock = {
		move = move,
		landed = false,
		startAt = now,
		flies = dashFlies,
		answerBy = if Endlag.isPunch(move)
			then now + (lead or 0) + ((CombatConfig.Input :: any).AnswerWaitSeconds or 0)
			else nil,
	}
	busyUntil = Endlag.started(cfg, move, now, lead, busyUntil)
end

--- The last attack landed (the server said so): its endlag is cut to the hit's.
function EndlagController:Landed()
	if lock.move then
		busyUntil = Endlag.landed(cfg, lock.move, busyUntil, os.clock())
		lock.landed = true
		lock.answerBy = nil
	end
end

--- The server answered the last punch (a miss, say): nothing more is expected, so a held press is judged now.
function EndlagController:Answered()
	lock.answerBy = nil
end

--- The server refused the last move, so it never happened: the lock goes back to what it was. With `move`, only if
--- that is still the last one.
function EndlagController:Undo(move: string?)
	if move and lock.move ~= move then
		return
	end
	busyUntil = before
	lock = {}
end

function EndlagController:KnitStart()
	Knit.GetController("MovementController").Propelled:Connect(function()
		-- (MoveController's dash tells this itself, with its flight: that one is kept, not replaced by this echo)
		if lock.move == "Dash" and lock.startAt and os.clock() - lock.startAt < 0.1 then
			return
		end
		self:Start("Dash")
	end)
	-- A new body starts with nothing to recover from.
	Players.LocalPlayer.CharacterAdded:Connect(function()
		busyUntil, before, lock = -math.huge, -math.huge, {}
	end)
end

return EndlagController
