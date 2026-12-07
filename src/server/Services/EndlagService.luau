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

--- Is this fighter still inside a PUNCH's lock at `now`? A jump and a block wait for it (Core/Endlag.punchBusy).
function EndlagService:IsPunchBusy(model: Model, now: number): boolean
	local lock = locks[model]
	return lock ~= nil and Endlag.punchBusy(cfg, lock.move, lock.untilAt, now, cfg.Tolerance)
end

--- When this fighter's lock ends (os.clock()), as it stands now; -math.huge for none.
function EndlagService:BusyUntil(model: Model): number
	local lock = locks[model]
	return if lock then lock.untilAt else -math.huge
end

--- A move started at `startAt`. `lead` is how long until its strike is over (0 for a dash or blink).
function EndlagService:Start(model: Model, move: string, startAt: number, lead: number?)
	local lock = locks[model]
	local untilAt = Endlag.started(cfg, move, startAt, lead, lock and lock.untilAt)
	if not lock or untilAt > lock.untilAt then
		locks[model] = { untilAt = untilAt, move = move, startAt = startAt }
	end
end

--- The attack started at `startAt` landed at `hitAt`: its lock is cut to the move's Hit seconds. A
--- lock that has since become some other move's is left alone.
function EndlagService:Landed(model: Model, move: string, startAt: number, hitAt: number)
	local lock = locks[model]
	if lock and lock.move == move and lock.startAt == startAt then
		lock.untilAt = Endlag.landed(cfg, move, lock.untilAt, hitAt)
	end
end

return EndlagService
