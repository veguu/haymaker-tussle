--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The balance pass of 2026-12-06 (design/balance-plan.md), as rules that hold whatever the numbers are tuned to
-- later: the M1 family (the string, the running punch, the charged punch, the dash punch) has a ceiling for every
-- class; a punch with no cooldown never out-launches the string's last hit by much; a charge has to be held; and
-- a landed running punch cannot be followed at once by another. Run on the game's real numbers.
local Abilities = require("../src/shared/Config/Abilities")
local Combat = require("../src/shared/Core/Combat")
local CombatConfig = require("../src/shared/Config/CombatConfig")
local Endlag = require("../src/shared/Core/Endlag")
local GameConfig = require("../src/shared/Config/GameConfig")
local Momentum = require("../src/shared/Core/Momentum")
local HitRules = require("../src/shared/Core/HitRules")
local Moves = require("../src/shared/Core/Moves")

local C: any = CombatConfig
local RULES: any = C.Punch
local HITS: number = C.Overrides.Punch.ComboHits
local CEILING: number = RULES.LaunchCeiling
local SKILL_CEILING: number = RULES.SkillLaunchCeiling
local SPEEDS = { 0, 20, 36, 45, 59.9, 60, 75, 100, 115, 190, 9999 }

-- GameConfig as the game runs it: with CombatConfig's numbers written over it (its own copy: other specs read
-- GameConfig as it is generated).
local function copyOf(value: any): any
	if type(value) ~= "table" then
		return value
	end
	local made = {}
	for key, held in value do
		made[key] = copyOf(held)
	end
	return made
end
local GAME: any = copyOf(GameConfig)
CombatConfig.applyOverrides(GAME)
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

	-- PASS 2 (design/balance-plan-2.md) -------------------------------------------------------------------

	["the uppercut is under the M1 family's ceiling for every class, and is no free string-ender"] = function()
		local plain = Moves.class(C.Classes, nil)
		local yardstick = RULES.FinisherLaunch * plain.Launch
		each(function(name, class)
			for _, charge in CHARGES do
				local power = Moves.uppercutPower(C.Uppercut, charge) * class.Launch
				local outward, lift = Combat.uppercutArc(GAME.Uppercut, 1, power, CEILING)
				assert(
					outward <= CEILING,
					`{name}: an uppercut charged {charge} launches {outward}`
				)
				assert(lift > 0)
			end
		end)
		-- a quick one is well under the string's last hit: the string is worth landing
		local quick = Combat.uppercutArc(
			GAME.Uppercut,
			1,
			Moves.uppercutPower(C.Uppercut, 0) * plain.Launch,
			CEILING
		)
		assert(
			quick <= yardstick * 0.6,
			`a quick uppercut launches {quick}, the string's last hit {yardstick}`
		)
		-- a full one may pass it a little, for a second of charging and its cooldown
		local full = Combat.uppercutArc(
			GAME.Uppercut,
			1,
			Moves.uppercutPower(C.Uppercut, 1) * plain.Launch,
			CEILING
		)
		assert(full > yardstick and full <= yardstick * 1.2, `a full uppercut launches {full}`)
		-- an uppercut sends someone up more than away
		local out, lift =
			Combat.uppercutArc(GAME.Uppercut, 1, Moves.uppercutPower(C.Uppercut, 1), CEILING)
		assert(lift > out)
		-- it waits and it stuns
		assert(C.Uppercut.Cooldown >= 2 and C.Uppercut.Hitstun > 0)
		-- with no ceiling given the rule is as it was (the old arc, for anything else that uses it)
		assert((Combat.uppercutArc({ ArcBase = 125, Lift = 100 }, 1, 1.2)) == 150)
	end,

	["no hit on a frozen target passes the skills' ceiling, and none is made weaker by the ice"] = function()
		local bonus: number = C.Specials.FrostDash.ShatterBonus
		assert(bonus > 1 and bonus <= 1.3, `a frozen target takes {bonus} times a hit`)
		assert(SKILL_CEILING > CEILING)
		for _, launch in { 0, 37, 70, 80, 95, 105, 110 } do
			local out, lift = Combat.shatter(launch, 50, bonus, SKILL_CEILING)
			assert(out <= SKILL_CEILING, `a {launch} launch on a frozen target became {out}`)
			assert(out >= launch and lift == 50 * bonus)
		end
		-- every skill as it is set today is under the ceiling by itself, so the ceiling changes none of them
		for id, skill in C.Specials do
			if type(skill) == "table" then
				for _, key in { "Launch", "LastLaunch" } do
					local value = skill[key]
					-- (PowerArrow, 115, is worn by no kit today: it would be held to the ceiling if it came back)
					assert(
						value == nil or value <= SKILL_CEILING or id == "PowerArrow",
						`{id}.{key} is {tostring(value)}`
					)
				end
			end
		end
		-- nonsense in is no bonus, never a launch that is not a number
		local out = Combat.shatter(70, 10, 0 / 0, SKILL_CEILING)
		assert(out == 70)
		assert((Combat.shatter(70, 10, 0.5, SKILL_CEILING)) == 70, "ice made a hit weaker")
	end,

	["a body never carries more knock than the stacking limit, however many hits add to it"] = function()
		local move = CombatConfig.movementSettings(GAME.Movement)
		assert(
			move.KnockbackMaxSpeed == C.Movement.KnockbackMaxSpeed,
			"the limit never reached the movement settings"
		)
		assert(
			move.KnockbackMaxSpeed >= SKILL_CEILING,
			"one skill alone is cut short by the stacking limit"
		)
		assert(
			move.KnockbackMaxSpeed <= SKILL_CEILING * 1.2,
			"two hits can still nearly double a launch"
		)
		local state = Momentum.new()
		for _ = 1, 4 do
			state = Momentum.applyKnock(state, move, SKILL_CEILING, 0)
		end
		local size = math.sqrt((state.knockX or 0) ^ 2 + (state.knockZ or 0) ^ 2)
		assert(size <= move.KnockbackMaxSpeed + 1e-6, `four skills landed together: {size}`)
		assert(size > SKILL_CEILING - 1e-6, "a second hit adds nothing at all")
	end,

	["a heavy slam never locks the slammer for less than a light one, under its own names"] = function()
		local endlag: any = Endlag.with(GAME.Endlag, (Abilities :: any).Endlag)
		local light = Endlag.started(endlag, "DiveSlam", 0, 0, nil)
		local heavy = Endlag.started(endlag, "DiveSlamHeavy", 0, 0, nil)
		assert(light == C.Overrides.Endlag.DiveSlam and heavy == C.Overrides.Endlag.DiveSlamHeavy)
		assert(heavy >= light, `a heavy slam locks {heavy} s, a light one {light}`)
		assert(light >= 0.3, "a light slam can be thrown twice a second")
		-- the names collide with nothing: another move's Hit and Miss numbers must not decide a slam's lock
		for _, name in { "DiveSlam", "DiveSlamHeavy" } do
			assert(not Endlag.isAttack(name, endlag), `{name} is read as some other attack`)
		end
		-- (the collision this replaces: an old move's SlamMiss made a light slam lock for 0.75 s)
		assert(Endlag.isAttack("Slam", endlag))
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

	-- design/cooldowns-plan.md (the owner, 2026-12-06: "after 4 m1s u can still keep spamming m1"): after a string's last
	-- punch, no class can start the next string sooner than a second later, and its last punch stays the slowest of the four.
	["a string cannot follow a string at once: the rest holds for every class"] = function()
		local punch: any = GAME.Punch
		assert(
			type(punch.StringRestSeconds) == "number" and punch.StringRestSeconds > 0,
			"a rest is set"
		)
		local T = C.Timing
		each(function(name, class)
			local finisher = HitRules.timing(T, "chain", HITS, HITS, 0)
			local light = HitRules.timing(T, "chain", 1, HITS, 0)
			local windup, recovery = HitRules.pace(class, "chain", false)
			local lockEnds = finisher.startup * windup
				+ HitRules.lead(finisher, 0, recovery)
				+ finisher.recovery
			local restEnds = Combat.stringRestEnds(punch, "chain", false, HITS, lockEnds) :: number
			assert(restEnds ~= nil and restEnds >= 1, `{name}: next string after {restEnds} s`)
			assert(
				finisher.startup + finisher.recovery > light.startup + light.recovery,
				`{name}: the last punch is the slowest`
			)
			for _, kind in { "momentum", "charged" } do
				assert(
					Combat.stringRestEnds(punch, kind, false, HITS, 0) == nil,
					`{name}: a {kind} punch owes no rest`
				)
			end
		end)
	end,
}
