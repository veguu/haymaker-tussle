--!strict
-- The combat rework's punches and hit reactions (design/combat-rework-prompt.md, section 2), checked
-- against the real numbers in Config/CombatConfig. Spec files are required BY the runner: paths are
-- relative to tests/.
local Combat = require("../src/shared/Core/Combat")
local HitRules = require("../src/shared/Core/HitRules")
local Momentum = require("../src/shared/Core/Momentum")
local GameConfig = require("../src/shared/Config/GameConfig")
local CombatConfig = require("../src/shared/Config/CombatConfig")

local RULES: HitRules.Settings = CombatConfig.Punch
local MOVE = CombatConfig.movementSettings(GameConfig.Movement :: any)
local STEP = 1 / 60
local HITS = CombatConfig.Overrides.Punch.ComboHits

-- GameConfig.Stagger as the game runs it: with the rework's numbers written over it.
local function staggerSettings(): any
	local settings = table.clone(GameConfig.Stagger) :: any
	for key, value in CombatConfig.Overrides.Stagger :: any do
		settings[key] = value
	end
	return settings
end

-- Running at this speed toward -Z.
local function runner(speed: number): Momentum.State
	local state = Momentum.new(0, -1)
	state.speed = speed
	return state
end

local function near(a: number, b: number, tolerance: number): boolean
	return math.abs(a - b) <= tolerance
end

-- How far a launch of this speed slides before it has faded, holding this input from the start.
local function slide(launch: number, inputX: number, inputZ: number): number
	local state = Momentum.applyKnock(runner(0), MOVE, launch, 0)
	local travelled = 0
	for _ = 1, 60 * 20 do
		travelled += (state.knockX or 0) * STEP
		state = Momentum.step(state, MOVE, inputX, inputZ, true, STEP, nil, nil, 0)
		if state.knockX == nil then
			break
		end
	end
	return travelled
end

return {
	["the chain is four hits: three setup punches, then the one that launches"] = function()
		assert(HITS == 4, "DESIGN: the grounded chain is four hits")
		for step = 1, HITS - 1 do
			local hit = HitRules.outcome(RULES, "chain", step, HITS, 0, 0)
			assert(hit.launch == 0, `setup punch {step} must not launch`)
			assert(hit.hitstun > 0 and hit.stagger > 0, "a setup punch still stuns and staggers")
		end
		local last = HitRules.outcome(RULES, "chain", HITS, HITS, 0, 0)
		assert(last.launch > 0, "the last punch knocks them away")
	end,

	["a tap is the chain when slow and one momentum punch when fast, by real speed"] = function()
		assert(HitRules.kind(RULES, 0, 0) == "chain")
		assert(HitRules.kind(RULES, RULES.MomentumSpeed - 0.01, 0) == "chain")
		assert(HitRules.kind(RULES, RULES.MomentumSpeed, 0) == "momentum")
		local slow = HitRules.outcome(RULES, "momentum", HITS, HITS, 0, RULES.MomentumSpeed)
		local fast = HitRules.outcome(RULES, "momentum", HITS, HITS, 0, 100)
		assert(slow.launch > 0, "a momentum punch always launches")
		assert(fast.launch > slow.launch, "and harder the faster the attacker is going")
		assert(fast.stagger > slow.stagger, "a stronger hit staggers more")
	end,

	["a hold is the charged punch: a tap is not, and a full charge is a shockwave"] = function()
		assert(HitRules.charge(RULES, nil) == 0, "no hold seen is a tap")
		assert(HitRules.charge(RULES, RULES.TapSeconds) == 0, "a short tap is not a charge")
		assert(HitRules.charge(RULES, 0 / 0) == 0, "nonsense is a tap")
		local half = HitRules.charge(RULES, RULES.TapSeconds + RULES.ChargeSeconds / 2)
		assert(near(half, 0.5, 0.001), `half the charge time is half a charge, got {half}`)
		assert(HitRules.charge(RULES, 60) == 1, "it stops at a full charge")
		assert(HitRules.kind(RULES, 0, half) == "charged")
		assert(HitRules.kind(RULES, 100, half) == "charged", "a hold is charged at any speed")

		local low = HitRules.outcome(RULES, "charged", HITS, HITS, 0.1, 0)
		local mid = HitRules.outcome(RULES, "charged", HITS, HITS, 0.6, 0)
		local full = HitRules.outcome(RULES, "charged", HITS, HITS, 1, 0)
		assert(mid.launch > low.launch and full.launch > mid.launch, "charge adds knockback")
		assert(mid.reach > low.reach and mid.width > low.width, "charge grows the hit area")
		assert(not mid.wave and full.wave, "only a full charge is the shockwave")
		assert(full.reach == RULES.WaveReach and full.width == RULES.WaveWidth)
		assert(full.reach > mid.reach, "the shockwave reaches further than any lesser charge")
	end,

	["the hit area grows with the outcome and a normal punch's is left alone"] = function()
		local base = { Range = 7, TargetRadius = 2, OverlapRadius = 2.5, Windup = 0.16 }
		local normal = HitRules.outcome(RULES, "chain", 1, HITS, 0, 0)
		assert(HitRules.hitArea(base, normal) == base, "a normal punch uses the normal settings")
		local wave = HitRules.outcome(RULES, "charged", HITS, HITS, 1, 0)
		local area = HitRules.hitArea(base, wave)
		assert(area.Range == 7 * RULES.WaveReach and area.TargetRadius == 2 * RULES.WaveWidth)
		assert(area.Windup == 0.16, "timings are not stretched")
		assert(base.Range == 7, "the normal settings are never changed")
	end,

	["a class with its own arc swings evenly either side of its facing"] = function()
		local Combat = require("../src/shared/Core/Combat")
		local CombatConfig = require("../src/shared/Config/CombatConfig")
		local Moves = require("../src/shared/Core/Moves")
		local base = { Range = 7, TargetRadius = 2, HookOuterDegrees = 55, HookInnerDegrees = 20 }
		local normal = HitRules.outcome(RULES, "chain", 1, HITS, 0, 0)
		-- The Brawler has no arc of its own: the punch leans to the punching hand, as it always has.
		local brawler = Moves.classOutcome(CombatConfig.Classes.Brawler, normal, false)
		assert(brawler.arc == nil and HitRules.hitArea(base, brawler) == base)
		for _, name in { "Slayer", "Berserker", "Sniper" } do
			local profile = (CombatConfig.Classes :: any)[name]
			local area = HitRules.hitArea(base, Moves.classOutcome(profile, normal, false))
			local leftLow, leftHigh = Combat.swingArc(area :: any, "Left")
			local rightLow, rightHigh = Combat.swingArc(area :: any, "Right")
			assert(leftLow == -profile.Arc / 2 and leftHigh == profile.Arc / 2, name)
			assert(
				rightLow == leftLow and rightHigh == leftHigh,
				`{name}: the same arc from either hand`
			)
			assert(profile.Arc > 55 + 20 or name == "Sniper", `{name}: wider than the punch's arc`)
		end
		assert(base.HookOuterDegrees == 55, "the normal settings are never changed")
	end,

	["every basic attack has a startup, an active time and a recovery, inside the brief's bands"] = function()
		local T = CombatConfig.Timing :: any
		local function band(value: number, low: number, high: number, what: string)
			assert(
				value >= low - 1e-9 and value <= high + 1e-9,
				`{what} is {value}, outside {low} to {high}`
			)
		end
		local light = HitRules.timing(T, "chain", 1, HITS, 0)
		band(light.startup, 0.080, 0.125, "light startup")
		band(light.active, 0.055, 0.090, "light active")
		-- (upper bound 0.175 -> 0.2 on 2026-12-06: the owner asked for more endlag, design/cooldowns-plan.md piece 4)
		band(light.recovery, 0.110, 0.2, "light recovery")
		assert(
			HitRules.timing(T, "chain", HITS - 1, HITS, 0).name == light.name,
			"hits 1 to 3 share it"
		)
		local finisher = HitRules.timing(T, "chain", HITS, HITS, 0)
		-- (upper bounds 0.21 -> 0.25 and 0.31 -> 0.4 on 2026-12-06: design/cooldowns-plan.md piece 4)
		band(finisher.startup, 0.150, 0.250, "finisher startup")
		band(finisher.active, 0.070, 0.110, "finisher active")
		band(finisher.recovery, 0.210, 0.400, "finisher recovery")
		assert(T.Light.RecoveryMiss > T.Light.Recovery, "a missed string punch recovers longer")
		assert(finisher.name ~= light.name, "the fourth hit has its own, slower timing")
		local tapCharge = HitRules.timing(T, "charged", HITS, HITS, 0)
		local fullCharge = HitRules.timing(T, "charged", HITS, HITS, 1)
		band(tapCharge.startup, 0.090, 0.160, "charged startup")
		band(tapCharge.active, 0.075, 0.120, "charged active")
		band(tapCharge.recovery + tapCharge.extra, 0.190, 0.340, "charged recovery, least")
		band(fullCharge.recovery + fullCharge.extra, 0.190, 0.340, "charged recovery, most")
		assert(fullCharge.extra > tapCharge.extra, "more force, more recovery")
		local running = HitRules.timing(T, "momentum", HITS, HITS, 0)
		band(running.startup, 0.075, 0.140, "running hit startup")
		band(running.recovery, 0.160, 0.270, "running hit recovery")
		assert(T.Momentum.RecoveryMiss > T.Momentum.Recovery, "a running miss recovers longer")
		band(T.Uppercut.Startup, 0.110, 0.180, "uppercut startup")
		band(T.Uppercut.Active, 0.075, 0.110, "uppercut active")
		band(T.Uppercut.Recovery, 0.170, 0.280, "uppercut recovery")
		band(T.QueueSeconds, 0.100, 0.140, "the input queue")
		local block = CombatConfig.Block :: any
		band(block.CounterStartup, 0.035, 0.065, "counter startup")
		band(block.CounterWindow - block.CounterStartup, 0.100, 0.150, "counter catch")
		band(block.MissLock, 0.200, 0.300, "counter miss recovery")
	end,

	["a class paces the startup and the recovery, never the active time"] = function()
		local T = CombatConfig.Timing :: any
		local light = HitRules.timing(T, "chain", 1, HITS, 0)
		local plain = HitRules.lead(light, 1, 1)
		assert(
			near(plain, light.startup + light.active, 1e-9),
			"the Brawler's lock is startup plus active"
		)
		local slow = HitRules.lead(light, 1.5, 1.45)
		assert(near(slow, light.startup * 1.5 + light.active + light.recovery * 0.45, 1e-9))
		assert(HitRules.lead(light, 0.7, 0.7) < plain, "a quicker class is free sooner")
		assert(HitRules.lead(light, 0, 0) >= 0, "never negative")
	end,

	["the recoveries are written into the endlag table under each attack's own name"] = function()
		local config: any =
			{ Endlag = {}, Uppercut = { Windup = 9 }, Punch = { Cooldown = 9, BufferSeconds = 0 } }
		CombatConfig.applyOverrides(config)
		local T = CombatConfig.Timing :: any
		assert(
			config.Endlag.PunchLightHit == T.Light.Recovery
				and config.Endlag.PunchLightMiss == T.Light.RecoveryMiss
		)
		assert(config.Endlag.PunchFinisherMiss == T.Finisher.Recovery)
		assert(
			config.Endlag.PunchMomentumMiss == T.Momentum.RecoveryMiss,
			"the running miss is the longer one"
		)
		assert(config.Endlag.PunchMomentumHit == T.Momentum.Recovery)
		assert(config.Uppercut.Windup == T.Uppercut.Startup)
		assert(config.Punch.BufferSeconds == T.QueueSeconds, "the queue is the timing table's")
		assert(
			config.Punch.Cooldown < T.Light.Startup + T.Light.Active + T.Light.Recovery,
			"the old cooldown is only a floor under the attacks' own timing"
		)
	end,

	["the server never credits more attacker speed than the trust cap"] = function()
		assert(HitRules.creditedSpeed(RULES, 9999) == RULES.SpeedTrustCap)
		assert(HitRules.creditedSpeed(RULES, -5) == 0)
		assert(HitRules.creditedSpeed(RULES, 0 / 0) == 0)
		assert(HitRules.creditedSpeed(RULES, 60) == 60)
	end,

	["head-on: a light hit only slows a runner, a strong one stops and reverses them"] = function()
		-- Running toward -Z at 50; the hit pushes toward +Z.
		local light = Momentum.applyKnock(runner(50), MOVE, 0, 12)
		local _, lightZ = Momentum.velocity(light)
		assert(near(lightZ, -38, 0.001), `a light jab leaves them still running on, got {lightZ}`)
		local even = Momentum.applyKnock(runner(50), MOVE, 0, 50)
		local _, evenZ = Momentum.velocity(even)
		assert(near(evenZ, 0, 0.001), `a hit as strong as their speed stops them, got {evenZ}`)
		local strong = Momentum.applyKnock(runner(50), MOVE, 0, 130)
		local _, strongZ = Momentum.velocity(strong)
		assert(near(strongZ, 80, 0.001), `a strong hit reverses them, got {strongZ}`)
		assert(strong.speed == 0, "and their own running into it is spent")
	end,

	["from behind: the hit is added on top of the travel it goes with"] = function()
		local light = Momentum.applyKnock(runner(50), MOVE, 0, -12)
		local _, lightZ = Momentum.velocity(light)
		assert(near(lightZ, -62, 0.001), `a light jab adds little, got {lightZ}`)
		-- (100, not 130: since balance pass 2 a body carries at most Movement.KnockbackMaxSpeed, 120, of knock)
		local strong = Momentum.applyKnock(runner(50), MOVE, 0, -100)
		local _, strongZ = Momentum.velocity(strong)
		assert(near(strongZ, -150, 0.001), `a strong hit adds a lot the same way, got {strongZ}`)
		assert(strong.speed == 50, "their own running is untouched")
	end,

	["from the side: travel across the hit is kept, so the path bends"] = function()
		local state = Momentum.applyKnock(runner(50), MOVE, 60, 0)
		local x, z = Momentum.velocity(state)
		assert(near(x, 60, 0.001) and near(z, -50, 0.001), `expected both, got {x}, {z}`)
		-- A hit at an angle into the travel only cancels the part of the travel that runs into it.
		local angled = Momentum.applyKnock(runner(50), MOVE, 30, 30)
		local ax, az = Momentum.velocity(angled)
		assert(near(ax, 30, 0.01) and near(az, -20, 0.01), `expected 30, -20, got {ax}, {az}`)
	end,

	["holding against a launch shortens it; a strong launch still carries far"] = function()
		local free = slide(70, 0, 0)
		local resisted = slide(70, -1, 0)
		assert(resisted < free * 0.6, `resisting a moderate launch: {resisted} against {free}`)
		local sideways = slide(70, 0, 1)
		assert(near(sideways, free, 0.5), "only input AGAINST the launch resists it")
		local strong = slide(175, -1, 0)
		assert(strong > free, `a strong launch outruns a free moderate one even resisted: {strong}`)
	end,

	["stagger slows and never throws further, and is capped"] = function()
		local stagger = staggerSettings()
		assert(
			Combat.staggerMultiplier(stagger, 0) == 1
				and Combat.staggerMultiplier(stagger, 100) == 1
		)
		assert(Combat.staggerSpeedShare(stagger, 0) == 1)
		local half = Combat.staggerSpeedShare(stagger, 50)
		local full = Combat.staggerSpeedShare(stagger, 100)
		assert(half < 1 and full < half, "more stagger, slower")
		assert(near(full, 1 - stagger.SpeedPenaltyMax, 0.001), `full stagger leaves {full}`)
		assert(Combat.staggerSpeedShare(stagger, 100000) == full, "past the cap changes nothing")
	end,

	["one hit of a chain may have a startup of its own"] = function()
		local CombatConfig = require("../src/shared/Config/CombatConfig")
		-- The Tempest's hits 1 to 3 are punches now (the owner, 2026-12-06: "A, punches then kick"): all at the class's pace.
		local tempest = CombatConfig.Classes.Tempest
		for step = 1, 4 do
			assert(
				HitRules.pace(tempest, "chain", false, step) == tempest.Windup,
				`the Tempest's hit {step} keeps the class's`
			)
		end
		assert(
			HitRules.pace(CombatConfig.Classes.Brawler, "chain", false, 1) == 1,
			"and other classes"
		)
		local inferno = CombatConfig.Classes.Inferno
		assert(
			HitRules.pace(inferno, "chain", true, 4) == inferno.Windup,
			"an air punch keeps the class's"
		)
		assert(HitRules.pace(inferno, "charged", false, 4) == inferno.Windup, "and a charged one")
		local finisher = HitRules.timing(CombatConfig.Timing, "chain", 4, 4, 0)
		local kick = HitRules.pace(inferno, "chain", false, 4)
		assert(
			math.abs(finisher.startup * kick - 0.234) < 1e-6,
			"the Inferno's kick lands in 0.234 s"
		)
		for step = 1, 3 do
			assert(
				HitRules.pace(inferno, "chain", false, step) == inferno.Windup,
				`its punch {step} keeps the class's`
			)
		end
	end,

	["a class may pace its chain apart from its other attacks"] = function()
		local CombatConfig = require("../src/shared/Config/CombatConfig")
		local slayer, brawler = CombatConfig.Classes.Slayer, CombatConfig.Classes.Brawler
		local windup, recovery = HitRules.pace(slayer, "chain", false)
		assert(
			windup == slayer.ChainWindup and recovery == slayer.ChainCooldown,
			"the chain's own pace"
		)
		local light = HitRules.timing(CombatConfig.Timing, "chain", 1, 4, 0)
		assert(math.abs(light.startup * windup - 0.2) < 1e-6, "a plain cut starts up in 0.2 s")
		assert(
			math.abs(light.recovery + HitRules.lead(light, 0, recovery) - light.active - 0.28)
				< 1e-6,
			"and recovers in 0.28 s"
		)
		local chargedWindup, chargedRecovery = HitRules.pace(slayer, "charged", false)
		assert(
			chargedWindup == slayer.Windup and chargedRecovery == slayer.Cooldown,
			"a charged punch keeps the class's pace"
		)
		-- The running punch goes at the STRING's pace since the 2026-12-06 balance pass (design/balance-plan.md):
		-- with the class's general pace it was the Slayer's fast way round its own slow string.
		local runWindup, runRecovery = HitRules.pace(slayer, "momentum", false)
		assert(
			runWindup == slayer.ChainWindup and runRecovery == slayer.ChainCooldown,
			"a running punch goes at the string's pace"
		)
		local airWindup, airRecovery = HitRules.pace(slayer, "chain", true)
		assert(
			airWindup == slayer.Windup and airRecovery == slayer.Cooldown,
			"an air punch is not a chain hit"
		)
		local w, r = HitRules.pace(brawler, "chain", false)
		assert(
			w == brawler.Windup and r == brawler.Cooldown,
			"a class without its own chain pace is unchanged"
		)
	end,

	["a tap that waited in the queue is still a tap"] = function()
		local keep = GameConfig.Punch.ReleaseKeepSeconds
		-- Held just short of a charge, let go, thrown 0.12 s later from the queue: the server must see the hold as it
		-- was, not with the wait added. (The numbers follow Punch.TapSeconds, which the 2026-12-06 balance pass moved.)
		local tap = RULES.TapSeconds - 0.05
		local held, fromRelease =
			HitRules.held(nil, { held = tap, at = 10 + tap }, 10 + tap + 0.12, keep)
		assert(held == tap and fromRelease)
		assert(HitRules.charge(RULES, held) == 0, "so it comes out as a tap")
		assert(HitRules.charge(RULES, tap + 0.12) > 0, "(it used to be a charged punch)")
		-- A new press held past an old release is its own hold.
		local charged, old = HitRules.held(10.3, { held = 0.09, at = 10.09 }, 11.3, keep)
		assert(not old and math.abs((charged :: number) - 1) < 1e-9)
		-- Still down (a hold that ran to its longest): timed to now.
		local full = HitRules.held(10, nil, 12, keep)
		assert(full == 2)
		assert((HitRules.held(nil, nil, 12, keep)) == nil, "nothing was held")
	end,

	["the beat before a launch is off until the owner picks it, and is added to the hitstun"] = function()
		assert(
			CombatConfig.Punch.LaunchHoldSeconds == 0,
			"it changes how a launch feels: the owner picks it in play"
		)
		local hold, stun = HitRules.launchHold(RULES :: any, RULES.FinisherHitstun)
		assert(
			hold == 0 and stun == RULES.FinisherHitstun,
			"with no beat set a launch is exactly as it was"
		)
		-- the references' beat: they hold for it, and are still stunned for the whole hitstun after they fly
		hold, stun = HitRules.launchHold({ LaunchHoldSeconds = 0.12 }, 0.3)
		assert(hold == 0.12 and math.abs(stun - 0.42) < 1e-9)
		-- nonsense is no beat, and a beat is never longer than half a second
		for _, bad in { -1, 0 / 0, "0.2", false } :: { any } do
			hold, stun = HitRules.launchHold({ LaunchHoldSeconds = bad }, 0.3)
			assert(hold == 0 and stun == 0.3, `{tostring(bad)} made a beat`)
		end
		hold = HitRules.launchHold({}, 0.3)
		assert(hold == 0)
		hold, stun = HitRules.launchHold({ LaunchHoldSeconds = 9 }, 0.3)
		assert(hold == 0.5 and stun == 0.8)
		hold, stun = HitRules.launchHold({ LaunchHoldSeconds = 0.12 }, 0 / 0)
		assert(hold == 0.12 and stun == 0.12, "a hitstun that is not a number stunned for ever")
	end,

	["the old game's numbers are overridden in place, and the clash is retired"] = function()
		local config: any = { Clash = { Enabled = true, Seconds = 2.5 }, Stagger = { Max = 100 } }
		CombatConfig.applyOverrides(config)
		assert(config.Clash.Enabled == false, "the tap-battle is off")
		assert(config.Clash.Seconds == 2.5, "untouched numbers stay")
		assert(config.Stagger.MaxKnockbackMultiplier == 1)
		assert(config.Punch == nil, "a section the config lacks is not invented")
	end,
}
