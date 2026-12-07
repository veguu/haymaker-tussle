--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- Endlag (user, 2026-11-13): every move owes a recovery in which no other move can start, longer on
-- a whiff than on a hit. Run on the game's real numbers.
local GameConfig = require("../src/shared/Config/GameConfig")
local Endlag = require("../src/shared/Core/Endlag")

local CFG: any = GameConfig.Endlag
local OFF: any = table.clone(CFG)
OFF.Enabled = false

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

return {
	["every attack has a Hit and a Miss, and a whiff costs more than a hit"] = function()
		for _, move in { "Punch", "Kick", "Uppercut", "Cyclone" } do
			assert(Endlag.isAttack(move))
			local hit, miss = Endlag.recovery(CFG, move, true), Endlag.recovery(CFG, move, false)
			assert(hit > 0 and miss > hit, `{move}: hit {hit}, miss {miss}`)
		end
	end,

	["the other moves have one number each"] = function()
		for _, move in { "Dash", "Blink" } do
			assert(not Endlag.isAttack(move))
			assert(Endlag.recovery(CFG, move) == CFG[move])
			assert(Endlag.recovery(CFG, move, true) == CFG[move], "hit or not makes no difference")
		end
	end,

	["a move nobody set, or nonsense numbers, owes nothing"] = function()
		assert(Endlag.recovery(CFG, "Teabag") == 0)
		local broken: any =
			{ Enabled = true, Tolerance = 0, Dash = -3, Blink = 0 / 0, PunchMiss = "x" }
		assert(Endlag.recovery(broken, "Dash") == 0)
		assert(Endlag.recovery(broken, "Blink") == 0)
		assert(Endlag.recovery(broken, "Punch", false) == 0)
	end,

	["an attack locks through its strike and then its Miss"] = function()
		local lead = GameConfig.Uppercut.Windup + GameConfig.Punch.ActiveSeconds
		local busyUntil = Endlag.started(CFG, "Uppercut", 100, lead)
		assert(near(busyUntil, 100 + lead + CFG.UppercutMiss))
		assert(Endlag.busy(CFG, busyUntil, 100 + lead))
		assert(Endlag.busy(CFG, busyUntil, busyUntil - 0.01))
		assert(not Endlag.busy(CFG, busyUntil, busyUntil))
	end,

	["landing it cuts the lock to its Hit, and only ever shortens it"] = function()
		local lead = GameConfig.Uppercut.Windup + GameConfig.Punch.ActiveSeconds
		local busyUntil = Endlag.started(CFG, "Uppercut", 100, lead)
		local hitAt = 100 + lead
		local after = Endlag.landed(CFG, "Uppercut", busyUntil, hitAt)
		assert(near(after, hitAt + CFG.UppercutHit))
		assert(after < busyUntil)
		-- a hit confirmed very late can't make the lock longer than the whiff's
		assert(Endlag.landed(CFG, "Uppercut", busyUntil, busyUntil + 5) == busyUntil)
		-- a dash can't be "landed"
		assert(Endlag.landed(CFG, "Dash", 50, 10) == 50)
	end,

	["a dash or blink locks from its start, with no strike to wait for"] = function()
		assert(near(Endlag.started(CFG, "Dash", 20), 20 + CFG.Dash))
		assert(near(Endlag.started(CFG, "Blink", 20, 0), 20 + CFG.Blink))
	end,

	["a new lock never ends before one already running"] = function()
		local long = Endlag.started(CFG, "Cyclone", 10, 0.3)
		assert(Endlag.started(CFG, "Dash", 10.1, 0, long) == long)
		assert(Endlag.started(CFG, "Cyclone", 30, 0.3, long) > long)
	end,

	["punch after punch is no slower than its cooldown already made it"] = function()
		local punch = GameConfig.Punch
		local lead = punch.Windup + punch.ActiveSeconds
		local hit = Endlag.landed(CFG, "Punch", Endlag.started(CFG, "Punch", 0, lead), lead)
		assert(hit <= punch.Cooldown, "a landed punch's endlag is inside the punch cooldown")
		local miss = Endlag.started(CFG, "Punch", 0, lead)
		assert(
			miss <= punch.Cooldown + punch.MissRecovery,
			"and a whiff's inside its miss recovery"
		)
	end,

	["the server's slack lets a press right on time through"] = function()
		local busyUntil = 10
		assert(Endlag.busy(CFG, busyUntil, 9.97))
		assert(not Endlag.busy(CFG, busyUntil, 9.97, CFG.Tolerance))
		assert(Endlag.busy(CFG, busyUntil, 9.5, CFG.Tolerance))
		assert(not Endlag.busy(CFG, nil, 0))
	end,

	["a punch's lock holds back a jump and a block, and no other move's does"] = function()
		for _, punch in
			{ "PunchLight", "PunchFinisher", "PunchMomentum", "PunchCharged", "Punch", "Uppercut" }
		do
			assert(Endlag.isPunch(punch), punch)
			assert(Endlag.punchBusy(CFG, punch, 10, 9.5), `{punch} did not hold`)
			assert(not Endlag.punchBusy(CFG, punch, 10, 10), `{punch} held past its end`)
		end
		-- a dash's own lock, a slam's, a kick's and a kit skill's leave jump and block alone
		for _, other in
			{ "Dash", "Blink", "Slam", "SlamHeavy", "Kick", "Cyclone", "Meteor", "AirShot", "" }
		do
			assert(not Endlag.isPunch(other), other)
			assert(not Endlag.punchBusy(CFG, other, 10, 9.5), `{other} held a jump back`)
		end
		assert(
			not Endlag.isPunch(nil) and not Endlag.punchBusy(CFG, nil, 10, 9.5),
			"no move at all held"
		)
		-- the server's slack lets a press right on time through, as for every lock
		assert(not Endlag.punchBusy(CFG, "PunchLight", 10, 10 - CFG.Tolerance / 2, CFG.Tolerance))
		assert(Endlag.punchBusy(CFG, "PunchLight", 10, 10 - CFG.Tolerance * 2, CFG.Tolerance))
		assert(
			not Endlag.punchBusy(OFF, "PunchLight", 10, 9.5),
			"with endlag switched off nothing holds"
		)
	end,

	["switched off, nothing locks"] = function()
		assert(Endlag.recovery(OFF, "Uppercut", false) == 0)
		assert(Endlag.started(OFF, "Uppercut", 100, 0.35) == -math.huge)
		assert(Endlag.started(OFF, "Uppercut", 100, 0.35, 42) == 42)
		assert(not Endlag.busy(OFF, 1e9, 0))
		assert(Endlag.landed(OFF, "Uppercut", 7, 1) == 7)
	end,

	["a landed punch may be cut by the moves the cancel list names; a miss may not"] = function()
		local cancels = { Dash = true, Jump = true, Skill = true }
		for _, wanted in { "Dash", "Jump", "Skill" } do
			assert(Endlag.hitCancels("PunchLight", true, wanted, cancels), wanted)
			assert(
				not Endlag.hitCancels("PunchLight", false, wanted, cancels),
				"a miss: " .. wanted
			)
		end
		assert(not Endlag.hitCancels("PunchLight", true, "Punch", cancels), "not another punch")
		assert(not Endlag.hitCancels("PunchLight", true, nil, cancels))
	end,

	["only a punch's lock is cut by a hit-confirm cancel, never a dash's or a skill's"] = function()
		local cancels = { Dash = true, Jump = true, Skill = true }
		assert(Endlag.hitCancels("Uppercut", true, "Dash", cancels))
		assert(Endlag.hitCancels("Punch", true, "Jump", cancels), "the dash punch's lock")
		assert(not Endlag.hitCancels("Dash", true, "Jump", cancels))
		assert(not Endlag.hitCancels("Cyclone", true, "Dash", cancels))
	end,

	["a kit skill may cut a dash from halfway through its flight, and nothing else may"] = function()
		local CombatConfig = require("../src/shared/Config/CombatConfig")
		local cancels: any = (CombatConfig.Input :: any).DashEndCancels
		local share = cancels.Skill
		assert(share > 0 and share < 1, "the dash's first part always flies")
		local at = Endlag.dashCancelAt("Dash", 10, 0.22, "Skill", cancels)
		assert(at ~= nil and near(at, 10 + 0.22 * share))
		assert(at < 10 + CFG.Dash, "earlier than the dash's own recovery lets a skill go")
		assert(Endlag.dashCancelAt("Dash", 10, 0.22, "Jump", cancels) == nil, "only a skill")
		assert(Endlag.dashCancelAt("Dash", 10, 0.22, "Punch", cancels) == nil)
		assert(
			Endlag.dashCancelAt("PunchLight", 10, 0.22, "Skill", cancels) == nil,
			"only a dash's lock"
		)
		assert(
			Endlag.dashCancelAt("Dash", 10, nil, "Skill", cancels) == nil,
			"no flight known: no cut"
		)
		assert(Endlag.dashCancelAt("Dash", 10, 0.22, "Skill", nil) == nil)
	end,
}
