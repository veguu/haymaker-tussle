--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The balance pass of 2026-12-06 (design/balance-plan.md), as rules that hold whatever the numbers are tuned to
-- later: the M1 family (the string, the running punch, the charged punch, the dash punch) has a ceiling for every
-- class; a punch with no cooldown never out-launches the string's last hit by much; a charge has to be held; and
-- a landed running punch cannot be followed at once by another. Run on the game's real numbers.
local CombatConfig = require("../src/shared/Config/CombatConfig")
local HitRules = require("../src/shared/Core/HitRules")
local Moves = require("../src/shared/Core/Moves")

local C: any = CombatConfig
local RULES: any = C.Punch
local HITS: number = C.Overrides.Punch.ComboHits
local CEILING: number = RULES.LaunchCeiling
local SPEEDS = { 0, 20, 36, 45, 59.9, 60, 75, 100, 115, 190, 9999 }
local CHARGES = { 0, 0.01, 0.25, 0.5, 0.99, 1 }

local function each(run: (name: string, class: any) -> ())
	local seen = 0
	for _, name in C.Classes.Order do
		run(name, Moves.class(C.Classes, name))
		seen += 1
	end
	assert(seen >= 8, "the classes were not found")
end

-- A punch's launch as the game works it out: the rule, the class's own strength, then the ceiling.
local function launch(class: any, kind: any, step: number, charge: number, speed: number): number
	local credited = HitRules.creditedSpeed(RULES, speed)
	local outcome = HitRules.outcome(RULES, kind, step, HITS, charge, credited)
	return Moves.classOutcome(class, outcome, kind == "charged", CEILING).launch
end

return {
	["no punch of the M1 family launches above the ceiling, for any class at any speed or charge"] = function()
		assert(type(CEILING) == "number" and CEILING > 0)
		each(function(name, class)
			assert(launch(class, "chain", HITS, 0, 0) <= CEILING, `{name}: the string's last hit`)
			for _, speed in SPEEDS do
				assert(
					launch(class, "momentum", HITS, 0, speed) <= CEILING,
					`{name}: running at {speed}`
				)
				for _, charge in CHARGES do
					assert(
						launch(class, "charged", HITS, charge, speed) <= CEILING,
						`{name}: charged {charge} at {speed}`
					)
					local dash = Moves.classOutcome(
						class,
						Moves.dashPunch(C.DashPunch, speed, charge),
						false,
						CEILING
					)
					assert(dash.launch <= CEILING, `{name}: dash punch at {speed}, charge {charge}`)
				end
			end
		end)
		-- the ceiling is doing something for the heaviest classes, and nothing at all for the plain one
		local plain = Moves.class(C.Classes, nil)
		local top = Moves.dashPunch(C.DashPunch, 9999, 1).launch
		assert(
			top * plain.Launch <= CEILING,
			"the plain class already hits the ceiling: the numbers under it are too high"
		)
	end,

	["no punch without a cooldown out-launches the string's last hit by more than 15 %"] = function()
		local plain = Moves.class(C.Classes, nil)
		local yardstick = launch(plain, "chain", HITS, 0, 0)
		assert(yardstick == RULES.FinisherLaunch * plain.Launch)
		for _, speed in SPEEDS do
			local running = launch(plain, "momentum", HITS, 0, speed)
			assert(
				running <= yardstick * 1.15,
				`a running punch at {speed} launches {running}, the string's last hit {yardstick}`
			)
			for _, charge in CHARGES do
				local charged = launch(plain, "charged", HITS, charge, speed)
				assert(
					charged <= yardstick * 1.15,
					`charged {charge} at {speed} launches {charged}`
				)
			end
		end
		-- and the weakest running punch is weaker than the string's last hit: the string is worth landing
		assert(launch(plain, "momentum", HITS, 0, RULES.MomentumSpeed) < yardstick)
	end,

	["the dash punch, which spends the dash, may go a little higher and no further"] = function()
		local plain = Moves.class(C.Classes, nil)
		local yardstick = RULES.FinisherLaunch * plain.Launch
		local top = Moves.dashPunch(C.DashPunch, 9999, 1).launch
		assert(top <= yardstick * 1.35, `the strongest dash punch launches {top}`)
		assert(
			Moves.dashPunch(C.DashPunch, 60, 0).launch < yardstick,
			"a slow dash punch beats a whole string"
		)
	end,

	["a charge has to be held: a slow click is a string punch"] = function()
		assert(RULES.TapSeconds >= 0.4, "a hold this short is an ordinary click")
		for _, held in { 0, 0.05, 0.18, 0.3, RULES.TapSeconds } do
			local charge = HitRules.charge(RULES, held)
			assert(charge == 0, `a {held} s hold counts as charged`)
			assert(HitRules.kind(RULES, 0, charge) == "chain")
		end
		assert(
			HitRules.kind(RULES, 0, HitRules.charge(RULES, RULES.TapSeconds + 0.05)) == "charged"
		)
		assert(HitRules.charge(RULES, RULES.TapSeconds + RULES.ChargeSeconds) == 1)
		-- running adds nothing to a charge
		local plain = Moves.class(C.Classes, nil)
		assert(launch(plain, "charged", HITS, 1, 100) == launch(plain, "charged", HITS, 1, 0))
	end,

	["a landed running punch cannot be followed at once by another"] = function()
		-- it keeps LandedSpeedKeep of the puncher's speed, and from the fastest anyone runs that is under the line
		local top: number = C.Meter.MaxSpeed
		assert(
			top * RULES.LandedSpeedKeep < RULES.MomentumSpeed,
			"the running punch chains into itself from top speed"
		)
		assert(
			RULES.MomentumSpeed
				> C.Meter.MinSpeed
					+ (C.Meter.MaxSpeed - C.Meter.MinSpeed) * C.Meter.Start / C.Meter.Max,
			"ordinary running, with no Shift held, is fast enough for a running punch"
		)
		-- and missing with it costs more than landing it
		assert(C.Timing.Momentum.RecoveryMiss >= C.Timing.Momentum.Recovery + 0.2)
	end,

	["a slow class is slow with its running punch too"] = function()
		each(function(name, class)
			local chainWindup, chainRecovery = HitRules.pace(class, "chain", false, 1)
			local runWindup, runRecovery = HitRules.pace(class, "momentum", false, HITS)
			local own = class.StepWindup and class.StepWindup[1]
			if not own then
				assert(
					runWindup == chainWindup,
					`{name}: its running punch winds up at {runWindup}, its string at {chainWindup}`
				)
			end
			assert(runRecovery == chainRecovery, name)
		end)
	end,

	["the classes differ in launch by no more than a fifth either way"] = function()
		each(function(name, class)
			assert(
				class.Launch >= 0.8 and class.Launch <= 1.2,
				`{name} launches at {class.Launch} times`
			)
		end)
	end,

	["the knock lock never outlasts its ceiling, however hard the hit"] = function()
		local knock, decay = C.Knock, C.Movement.KnockbackDecay
		assert(Moves.knockWait(knock, 250, decay, 0) == knock.MaxSeconds)
		assert(math.abs(Moves.knockWait(knock, 250, decay, 0.5) - (knock.MaxSeconds - 0.5)) < 1e-9)
		assert(
			Moves.knockWait(knock, 250, decay, knock.MaxSeconds) == 0,
			"still locked after the ceiling"
		)
		assert(Moves.knockWait(knock, 250, decay, 99) == 0)
		-- a hit at the launch ceiling would lock longer by its fade alone: the ceiling is what ends it
		assert((CEILING - knock.FreeSpeed) / decay > knock.MaxSeconds)
		-- an ordinary last hit is still ended by its fade, before the ceiling
		local wait = Moves.knockWait(knock, RULES.FinisherLaunch, decay, 0)
		assert(wait < knock.MaxSeconds and wait > RULES.FinisherHitstun)
		-- the server never holds longer than the client can
		local fastest = decay + C.Movement.KnockbackResist * C.Movement.Acceleration
		assert(
			Moves.knockLockShortest(knock, 250, fastest)
				<= knock.MaxSeconds - knock.ServerSlack + 1e-9
		)
	end,
}
