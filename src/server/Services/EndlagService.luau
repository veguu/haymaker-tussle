--!strict
-- EndlagService - the server's word on who is still recovering from a move (Core/Endlag, on
-- GameConfig.Endlag). While a fighter is in endlag, CombatService refuses a new swing or a new hold,
-- and a dash or blink isn't shown to anyone.
--
-- The services that start moves tell it: CombatService (a punch, the launching kick, the Uppercut,
-- the Cyclone, and when one lands), PropelService (a dash), AbilityService (a blink).
-- (The dive kick's end, read from HT_Skill, went with the dive: 2026-11-25.)
--
-- Every time here is the server's own clock. Nothing comes from a client.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Knit = require(ReplicatedStorage.Packages.Knit)
local Abilities = require(ReplicatedStorage.Shared.Config.Abilities)
local CombatConfig = require(ReplicatedStorage.Shared.Config.CombatConfig)
local GameConfig = require(ReplicatedStorage.Shared.Config.GameConfig)
local Endlag = require(ReplicatedStorage.Shared.Core.Endlag)

-- GameConfig's numbers, with the kits' skills' laid over them (Config/Abilities.Endlag).
local cfg: any = Endlag.with(GameConfig.Endlag :: any, Abilities.Endlag)
CombatConfig.Copies.Endlag[cfg] = true -- the admin panel's Feel tab can change a recovery

type Lock = {
	untilAt: number,
	move: string, -- the move this lock is for, and when it started: only that move's hit can cut it
	startAt: number,
	landed: boolean?, -- its attack landed: the hit-confirm cancel may cut it (Core/Endlag.hitCancels)
	flies: number?, -- a dash's flight seconds: a kit skill may cut its end (Core/Endlag.dashCancelAt)
	before: Lock?, -- the lock it replaced, for a punch upgraded into another move (Undo)
}

-- Which moves a landed punch's recovery lets through (Config/CombatConfig.Input.HitCancels), and which may cut the end
-- of a plain dash, from what share of its flight (Input.DashEndCancels). The same lists the client judges by.
local lists: Endlag.Lists = {
	hit = (CombatConfig.Input :: any).HitCancels or {},
	dashEnd = (CombatConfig.Input :: any).DashEndCancels or {},
}

local EndlagService = Knit.CreateService({
	Name = "EndlagService",
})

local locks: { [Model]: Lock } = setmetatable({}, { __mode = "k" }) :: any

--- Is this fighter still recovering from a move at `now` (os.clock())? With the server's slack.
function EndlagService:IsBusy(model: Model, now: number): boolean
	local lock = locks[model]
	return lock ~= nil and Endlag.busy(cfg, lock.untilAt, now, cfg.Tolerance)
end

--- Is this fighter too busy at `now` to start `wanted` ("Dash", "Jump" or "Skill")? As IsBusy, except that a landed
--- punch's recovery lets those moves cut it (the hit-confirm cancel, design/flow-plan.md).
function EndlagService:IsBusyFor(model: Model, now: number, wanted: string): boolean
	local lock = locks[model]
	return lock ~= nil
		and Endlag.busyFor(cfg, lock.untilAt, lock, wanted, lists, now, cfg.Tolerance)
end

--- Does this fighter's lock let `wanted` cut it because a punch LANDED (Core/Endlag.hitCancels)? Only that one also
--- waives the punch's cooldown for a kit skill (CombatService).
function EndlagService:CancelsByHit(model: Model, wanted: string): boolean
	local lock = locks[model]
	return lock ~= nil and Endlag.hitCancels(lock.move, lock.landed, wanted, lists.hit)
end

--- Does this fighter's lock right now let `wanted` cut it? A landed punch's (Core/Endlag.hitCancels), or a plain
--- dash's from part way through its flight, for a kit skill (Core/Endlag.dashCancelAt; with the server's slack, as
--- it saw the dash start a moment after its player did).
function EndlagService:Cancels(model: Model, wanted: string, now: number?): boolean
	return Endlag.cuts(locks[model], wanted, lists, now or os.clock(), cfg.Tolerance)
end

--- Is this fighter still inside a PUNCH's lock at `now`? A jump and a block wait for it (Core/Endlag.punchBusy).
--- With `wanted`, a landed punch lets that move through (the hit-confirm cancel: "Jump").
function EndlagService:IsPunchBusy(model: Model, now: number, wanted: string?): boolean
	local lock = locks[model]
	if lock and Endlag.hitCancels(lock.move, lock.landed, wanted, lists.hit) then
		return false
	end
	return lock ~= nil and Endlag.punchBusy(cfg, lock.move, lock.untilAt, now, cfg.Tolerance)
end

--- When this fighter's lock ends (os.clock()), as it stands now; -math.huge for none.
function EndlagService:BusyUntil(model: Model): number
	local lock = locks[model]
	return if lock then lock.untilAt else -math.huge
end

--- A move started at `startAt`. `lead` is how long until its strike is over (0 for a dash or blink). `flies` is a
--- dash's flight seconds (its end may be cut by a kit skill).
function EndlagService:Start(
	model: Model,
	move: string,
	startAt: number,
	lead: number?,
	flies: number?
)
	local lock = locks[model]
	local untilAt = Endlag.started(cfg, move, startAt, lead, lock and lock.untilAt)
	if lock then
		-- A new move uses up a landed punch's cancel, whichever lock ends later: kept or put back by Undo, the old lock
		-- never lets a later move through as a hit-confirm (a skill during a dash punch thrown after the hit skipped its
		-- cooldown that way; found in review 2026-12-06).
		lock.landed = nil
	end
	if not lock or untilAt > lock.untilAt then
		if lock then
			lock.before = nil -- one step back is all an upgrade needs: no chain of old locks kept
		end
		locks[model] =
			{ untilAt = untilAt, move = move, startAt = startAt, flies = flies, before = lock }
	end
end

--- The move started at `startAt` never happened (a punch upgraded into another move in its startup): the lock goes
--- back to the one before it. A lock that has since become another move's is left alone.
function EndlagService:Undo(model: Model, move: string, startAt: number)
	local lock = locks[model]
	if lock and lock.move == move and lock.startAt == startAt then
		local back = lock.before
		if back then
			back.landed = nil -- (its cancel went to the move undone: see Start)
		end
		locks[model] = back
	end
end

--- The attack started at `startAt` landed at `hitAt`: its lock is cut to the move's Hit seconds. A
--- lock that has since become some other move's is left alone.
function EndlagService:Landed(model: Model, move: string, startAt: number, hitAt: number)
	local lock = locks[model]
	if lock and lock.move == move and lock.startAt == startAt then
		lock.untilAt = Endlag.landed(cfg, move, lock.untilAt, hitAt)
		lock.landed = true
	end
end

return EndlagService
