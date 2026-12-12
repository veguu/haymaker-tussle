--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- The balance pass of 2026-12-06 (design/balance-plan.md), as rules that hold whatever the numbers are tuned to
-- later: the M1 family (the string, the running punch, the charged punch, the dash punch) has a ceiling for every
-- class; a punch with no cooldown never out-launches the string's last hit by much; a charge has to be held; and
-- a landed running punch cannot be followed at once by another. Run on the game's real numbers.
local Abilities = require("../src/shared/Config/Abilities")
local Bloodlust = require("../src/shared/Core/Bloodlust")
local Combat = require("../src/shared/Core/Combat")
local CombatConfig = require("../src/shared/Config/CombatConfig")
local Endlag = require("../src/shared/Core/Endlag")
local GameConfig = require("../src/shared/Config/GameConfig")
local Momentum = require("../src/shared/Core/Momentum")
local HitRules = require("../src/shared/Core/HitRules")
local KitThrow = require("../src/shared/Core/KitThrow")
local Moves = require("../src/shared/Core/Moves")
local QShape = require("../src/shared/Core/QShape")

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
-- How long a key may be held, in seconds: since 2026-12-06 (design/no-charge-plan.md) none of these changes a move.
local HOLDS = { 0, 0.05, 0.18, 0.3, 0.45, 0.5, 1, 1.25, 4 }

-- The classes a kit wears today: the ones that can be played.
local PLAYED: { [string]: boolean } = {}
for _, kitName in (Abilities :: any).Order do
	local kit = (Abilities :: any).Kits[kitName]
	if kit and kit.class then
		PLAYED[kit.class] = true
	end
end

local function each(run: (name: string, class: any) -> ())
	local seen = 0
	for _, name in C.Classes.Order do
		run(name, Moves.class(C.Classes, name))
		seen += 1
	end
	assert(seen >= 8, "the classes were not found")
end

-- A punch's launch as the game works it out: the rule, the class's own strength, then the ceiling.
local function launch(class: any, kind: any, step: number, speed: number): number
	local credited = HitRules.creditedSpeed(RULES, speed)
	local outcome = HitRules.outcome(RULES, kind, step, HITS, credited)
	return Moves.classOutcome(class, outcome, CEILING).launch
end

return {
	["no punch of the M1 family launches above the ceiling, for any class at any speed"] = function()
		assert(type(CEILING) == "number" and CEILING > 0)
		each(function(name, class)
			assert(launch(class, "chain", HITS, 0) <= CEILING, `{name}: the string's last hit`)
			for _, speed in SPEEDS do
				assert(
					launch(class, "momentum", HITS, speed) <= CEILING,
					`{name}: running at {speed}`
				)
				local dash = Moves.classOutcome(class, Moves.dashPunch(C.DashPunch, speed), CEILING)
				assert(dash.launch <= CEILING, `{name}: dash punch at {speed}`)
			end
		end)
		-- the ceiling is doing something for the heaviest classes, and nothing at all for the plain one
		local plain = Moves.class(C.Classes, nil)
		local top = Moves.dashPunch(C.DashPunch, 9999).launch
		assert(
			top * plain.Launch <= CEILING,
			"the plain class already hits the ceiling: the numbers under it are too high"
		)
	end,

	["no punch without a cooldown out-launches the string's last hit by more than 15 %"] = function()
		local plain = Moves.class(C.Classes, nil)
		local yardstick = launch(plain, "chain", HITS, 0)
		assert(yardstick == RULES.FinisherLaunch * plain.Launch)
		for _, speed in SPEEDS do
			local running = launch(plain, "momentum", HITS, speed)
			assert(
				running <= yardstick * 1.15,
				`a running punch at {speed} launches {running}, the string's last hit {yardstick}`
			)
		end
		-- and the weakest running punch is weaker than the string's last hit: the string is worth landing
		assert(launch(plain, "momentum", HITS, RULES.MomentumSpeed) < yardstick)
	end,

	["the dash punch, which spends the dash, may go a little higher and no further"] = function()
		local plain = Moves.class(C.Classes, nil)
		local yardstick = RULES.FinisherLaunch * plain.Launch
		local top = Moves.dashPunch(C.DashPunch, 9999).launch
		assert(top <= yardstick * 1.35, `the strongest dash punch launches {top}`)
		assert(
			Moves.dashPunch(C.DashPunch, 60).launch < yardstick,
			"a slow dash punch beats a whole string"
		)
	end,

	["a hold is never stronger than a tap (design/no-charge-plan.md)"] = function()
		-- the M1: no setting is left that a hold could read, and what comes out is decided by speed alone
		assert(
			RULES.ChargeSeconds == nil and RULES.ChargedLaunchMax == nil,
			"the charged punch is back"
		)
		assert(C.Timing.Charged == nil, "the charged punch's timing is back")
		assert(HitRules.kind(RULES, 0) == "chain" and HitRules.kind(RULES, 100) == "momentum")
		-- the moves take no hold at all: each is one number, whatever the hold was
		for _, section in { C.Jump, C.Dash, C.Uppercut, C.Propulsion, C.DashPunch } do
			for key in section do
				assert(
					not string.find(key, "Charge") and key ~= "TapSeconds",
					`{key} reads a hold again`
				)
			end
		end
		local jump = Moves.standingJump(C.Jump)
		local distance, seconds = Moves.standingDash(C.Dash)
		local push, strength = Moves.propulsion(C.Propulsion)
		for _ in HOLDS do
			assert(Moves.standingJump(C.Jump) == jump)
			local d, t = Moves.standingDash(C.Dash)
			assert(d == distance and t == seconds)
			local p2, s2 = Moves.propulsion(C.Propulsion)
			assert(p2 == push and s2 == strength)
		end
	end,

	["a landed running punch cannot be followed at once by another"] = function()
		-- it keeps LandedSpeedKeep of the puncher's speed, and from the fastest anyone runs (a dash's boost, since the
		-- gear shift went on 2026-12-06) that is under the line
		local run: number = C.Movement.RunSpeed
		local top: number = run * C.Dash.BoostExit
		assert(
			top * RULES.LandedSpeedKeep < RULES.MomentumSpeed,
			"the running punch chains into itself from top speed"
		)
		-- plain running throws it (the owner, 2026-12-06: "plain running will have the running punch")
		assert(RULES.MomentumSpeed <= run, "plain running is too slow for a running punch")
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
			local power = Moves.uppercutPower(C.Uppercut) * class.Launch
			local outward, lift = Combat.uppercutArc(GAME.Uppercut, 1, power, CEILING)
			assert(outward <= CEILING, `{name}: an uppercut launches {outward}`)
			assert(lift > 0)
		end)
		-- One power since the charge went (2026-12-06, design/no-charge-plan.md): a ring-out move with a 2.5 s
		-- cooldown, so it may come near the string's last hit, and pass it by no more than the old full charge did.
		local up = Combat.uppercutArc(
			GAME.Uppercut,
			1,
			Moves.uppercutPower(C.Uppercut) * plain.Launch,
			CEILING
		)
		assert(
			up >= yardstick * 0.6 and up <= yardstick * 1.2,
			`the uppercut launches {up}, the string's last hit {yardstick}`
		)
		-- an uppercut sends someone up more than away
		local out, lift =
			Combat.uppercutArc(GAME.Uppercut, 1, Moves.uppercutPower(C.Uppercut), CEILING)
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
			local finisher = HitRules.timing(T, "chain", HITS, HITS)
			local light = HitRules.timing(T, "chain", 1, HITS)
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
			for _, kind in { "momentum" } do
				assert(
					Combat.stringRestEnds(punch, kind, false, HITS, 0) == nil,
					`{name}: a {kind} punch owes no rest`
				)
			end
		end)
	end,

	-- THE CANCEL ROUTES (design/flow-plan.md, built 2026-12-06): the hit-confirm cancel and the dash's end cut open doors,
	-- and each door still costs the cooldown of the move it opens into.
	["a cancel only ever opens into a dash, a jump or a kit skill, never into another punch"] = function()
		local input: any = C.Input
		for _, list in { input.HitCancels, input.DashEndCancels } do
			for name in list do
				assert(
					name == "Dash" or name == "Jump" or name == "Skill",
					`a cancel opens into {name}`
				)
				assert(not Endlag.isPunch(name), `{name} is a punch`)
			end
		end
	end,

	["every move a cancel opens into keeps a cooldown of its own, a skill's longer than a whole string"] = function()
		assert(C.Dash.Cooldown > 0 and GAME.Jump.Cooldown > 0, "a dash or a jump with no cooldown")
		-- a whole string and its rest, for the plain class: a kit skill, which skips the punch's cooldown when it cuts a
		-- landed punch, still cannot come round twice inside one string
		local T, punch: any = C.Timing, GAME.Punch
		local function whole(step: number): number
			local t = HitRules.timing(T, "chain", step, HITS)
			return t.startup + t.active + t.recovery
		end
		local string_ = whole(1) * (HITS - 1) + whole(HITS) + punch.StringRestSeconds
		local seen = 0
		for _, kitName in Abilities.Order do
			local kit: any = (Abilities :: any).Kits[kitName]
			for _, slot in { "attack", "mobility" } do
				local id = kit and kit[slot] and kit[slot].id
				local skill = id and C.Specials[id]
				if skill then
					seen += 1
					assert(
						type(skill.Cooldown) == "number" and skill.Cooldown > string_,
						`{kitName}'s {id} comes round every {tostring(skill.Cooldown)} s; a string takes {string_}`
					)
				end
			end
		end
		assert(seen >= 8, "the kits' skills were not found")
	end,

	["no cancel route carries a body past the stacking limit: the last hit cut into the strongest skill"] = function()
		local move = CombatConfig.movementSettings(GAME.Movement)
		local strongest = 0
		for _, kitName in Abilities.Order do
			local kit: any = (Abilities :: any).Kits[kitName]
			for _, slot in { "attack", "mobility" } do
				local skill = kit and kit[slot] and C.Specials[kit[slot].id]
				if skill then
					strongest = math.max(strongest, skill.Launch or 0, skill.LastLaunch or 0)
				end
			end
		end
		assert(
			strongest > 0 and strongest <= SKILL_CEILING,
			`the strongest skill launches {strongest}`
		)
		-- at the moment of contact (the cancel), nothing of the punch's knock has faded yet: the worst case
		each(function(name, class)
			local first = launch(class, "chain", HITS, 0)
			local state = Momentum.applyKnock(Momentum.new(), move, first, 0)
			state = Momentum.applyKnock(state, move, strongest, 0)
			local size = math.sqrt((state.knockX or 0) ^ 2 + (state.knockZ or 0) ^ 2)
			assert(size <= move.KnockbackMaxSpeed + 1e-6, `{name}: {size}`)
		end)
	end,
	-- THE RING-OUT REWORK (2026-12-06, design/kits/ringout_rework_plan_v1.md): every kit's R sends people off the map
	-- and every kit's T is mainly movement, so an R throw carries 70 to 100 studs (Breath's last gout a little less,
	-- its pour does the rest) and a T throw at most 55. Carry is Core/KitThrow's estimate, nobody resisting.
	["ring-out rework: each kit's R throw carries 70 to 100 studs, each T throw at most 55"] = function()
		local S = C.Specials
		local airDecay = GameConfig.Movement.KnockbackAirDecay
		local decay = C.Movement.KnockbackDecay
		local function carry(out: number, up: number?): number
			assert(out <= SKILL_CEILING, `a skill launches {out}, over the ceiling {SKILL_CEILING}`)
			return KitThrow.carry(out, up or 0, 196.2, airDecay, decay)
		end
		local attacks = {
			Barrage = carry(S.Barrage.LastLaunch, S.Barrage.LastUp),
			Twister = carry(S.Twister.LastLaunch, S.Twister.LastUp),
			Quake = carry(S.Quake.Launch, S.Quake.Up),
			Fireball = carry(S.Fireball.Launch, S.Fireball.Up),
			IceWall = carry(S.IceWall.Launch, S.IceWall.Up),
			Feint = carry(S.Feint.Launch, S.Feint.Up),
			Maul = carry(S.Maul.LastLaunch, S.Maul.LastUp),
		}
		for id, studs in attacks do
			assert(studs >= 70 and studs <= 100, `{id} carries {math.floor(studs)} studs`)
		end
		local gout = carry(S.DragonBreath.LastLaunch, S.DragonBreath.LastUp)
		assert(gout >= 50 and gout <= 100, `Breath's last gout carries {math.floor(gout)} studs`)
		local moves = {
			GutPunch = carry(S.GutPunch.Launch, 0),
			Tackle = carry(S.Tackle.Launch, S.Tackle.Up),
			Combust = carry(S.Combust.Launch, S.Combust.Lift),
			BeastLeap = carry(S.BeastLeap.Launch, S.BeastLeap.Lift),
			Wingbeat = carry(S.Wingbeat.Launch, 0),
			FlipTrap = carry(S.FlipTrap.LastLaunch, S.FlipTrap.LastUp),
		}
		for id, studs in moves do
			assert(studs <= 55, `{id} (a mobility move) carries {math.floor(studs)} studs`)
		end
	end,
	-- PASS 3 (2026-12-11, after the first hit to land started winning; the owner: "feel free to make any other balancing
	-- changes") ----------------------------------------------------------------------------------------------------

	["a guard wears with each blocked hit's stagger, comes back after a rest, and is full again once broken"] = function()
		local B = C.Block
		assert(type(B.GuardMax) == "number" and B.GuardMax > 0, "no guard is set")
		assert(Moves.guardLeft(B, nil, nil, 5) == B.GuardMax, "a fresh guard is full")
		local left, broken = Moves.guardTake(B, nil, nil, 0, 10)
		assert(left == B.GuardMax - 10 and not broken)
		-- nothing comes back inside the delay, then it comes back at its rate, never past full
		assert(Moves.guardLeft(B, left, 0, B.GuardRegenDelay) == left)
		local later = Moves.guardLeft(B, left, 0, B.GuardRegenDelay + 0.1)
		assert(math.abs(later - (left + 0.1 * B.GuardRegenPerSecond)) < 1e-9)
		assert(Moves.guardLeft(B, left, 0, 999) == B.GuardMax)
		-- the hit that empties it breaks it, and a broken guard is full again
		local full, snapped = Moves.guardTake(B, 1, 0, 0, 1)
		assert(snapped and full == B.GuardMax)
		-- nonsense costs nothing, and a game without a GuardMax keeps the old free block
		assert((Moves.guardTake(B, 20, 0, 0, 0 / 0)) == 20)
		assert((Moves.guardTake(B, 20, 0, 0, -5)) == 20)
		local _, never = Moves.guardTake({}, 0, 0, 0, 1e9)
		assert(not never, "a guard with no GuardMax broke")
	end,

	["holding block is not always right: one string is held, the Brawler's second string in a row breaks it"] = function()
		local B = C.Block
		local T = C.Timing
		local punch: any = GAME.Punch
		-- every blocked hit of `strings` whole strings in a row, as `class` throws them: when each lands and what it costs
		local function strings(class: any, count: number): { { at: number, cost: number } }
			local hits = {}
			local at = 0
			for _ = 1, count do
				for step = 1, HITS do
					local timing = HitRules.timing(T, "chain", step, HITS)
					local windup, recovery = HitRules.pace(class, "chain", false, step)
					at += timing.startup * windup
					local outcome = Moves.classOutcome(
						class,
						HitRules.outcome(RULES, "chain", step, HITS, 0),
						CEILING
					)
					table.insert(hits, { at = at, cost = outcome.stagger })
					at += timing.active + timing.recovery * recovery
				end
				at = Combat.stringRestEnds(punch, "chain", false, HITS, at) :: number
			end
			return hits
		end
		-- which hit (1-based) breaks a fresh guard, or nil
		local function breaksOn(hits: { { at: number, cost: number } }): number?
			local guard, lastAt = nil, nil
			for i, hit in hits do
				local left, broken = Moves.guardTake(B, guard, lastAt, hit.at, hit.cost)
				if broken then
					return i
				end
				guard, lastAt = left, hit.at
			end
			return nil
		end
		local seen = 0
		each(function(name, class)
			if PLAYED[name] then
				seen += 1
				assert(
					breaksOn(strings(class, 1)) == nil,
					`{name}: one blocked string breaks the guard`
				)
			end
		end)
		assert(seen >= 8, "the played classes were not found")
		local plain = Moves.class(C.Classes, nil)
		local on = breaksOn(strings(plain, 2))
		assert(on ~= nil and on > HITS, "two strings in a row never break the Brawler's guard")
	end,

	["with the first hit to land winning, a running punch never comes out before a standing jab"] = function()
		local T = C.Timing
		assert(
			T.Momentum.Startup >= T.Light.Startup + 0.03,
			"the running punch winds up as fast as a jab"
		)
		each(function(name, class)
			local jabWindup = HitRules.pace(class, "chain", false, 1)
			local runWindup = HitRules.pace(class, "momentum", false, HITS)
			assert(
				T.Momentum.Startup * runWindup > T.Light.Startup * jabWindup,
				`{name}: its running punch lands before its own jab`
			)
		end)
	end,

	-- (a narrower punch may reach further: the Beast's short, wide swipe gives up length for width)
	["with the first hit to land winning, no kit's class is faster, longer and as wide as another"] = function()
		local played = {}
		each(function(name, class)
			if PLAYED[name] then
				table.insert(played, {
					name = name,
					windup = (HitRules.pace(class, "chain", false, 1)),
					reach = class.Reach,
					width = class.Width,
				})
			end
		end)
		for _, a in played do
			for _, b in played do
				assert(
					not (a.windup < b.windup and a.reach > b.reach and a.width >= b.width),
					`{a.name} is faster than {b.name}, reaches further and is as wide`
				)
			end
		end
	end,

	["a running punch fills Bloodlust by its launch, never like the string's last hit for one tap"] = function()
		local L: any = C.Bloodlust
		local plain = Moves.class(C.Classes, nil)
		local running = launch(plain, "momentum", HITS, C.Movement.RunSpeed)
		local last = launch(plain, "chain", HITS, 0)
		assert(
			Bloodlust.launchGain(L, false, running) < Bloodlust.launchGain(L, false, last),
			"one running tap fills as much as a whole string's last hit"
		)
		assert(Bloodlust.launchGain(L, false, running) == L.LaunchGain)
		assert(Bloodlust.launchGain(L, false, L.HeavyLaunch) == L.HeavyGain)
		assert(Bloodlust.launchGain(L, true, 0) == L.HeavyGain, "an attack skill's swing is heavy")
		assert(Bloodlust.launchGain(L, false, 0 / 0) == L.LaunchGain)
	end,

	["ring-out rework: the kits' mobility moves travel along the ground, not up"] = function()
		local S = C.Specials
		for _, id in { "Combust", "BeastLeap", "Wingbeat", "FlipTrap" } do
			local cfg = S[id]
			-- Each in its own shape (Core/QShape, design/kits/ringout_q_feel_plan_v1.md): the Roll is the short one
			-- (about 16, agreed 2026-12-07), the rest go 25 or more.
			local studs = QShape.distance(cfg)
			assert(studs >= (if id == "FlipTrap" then 13 else 25), `{id} runs far enough ({studs})`)
			assert(cfg.Up == nil, `{id} has no upward push`)
			-- only the Wingbeat's glide rises, and only a few studs (the owner agreed about 4)
			assert((cfg.Rise or 0) <= (if id == "Wingbeat" then 5 else 0), `{id} stays low`)
		end
	end,
}
