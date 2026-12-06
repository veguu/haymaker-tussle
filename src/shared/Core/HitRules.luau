--!strict
-- HitRules - what an M1 is and what it does when it lands, as plain maths with no Roblox instances.
-- (design/combat-rework-prompt.md, section 2. Numbers: Config/CombatConfig.Punch.)
--
-- M1 goes on RELEASE. What comes out depends on two things the SERVER measures: how long the button was
-- held, and how fast the attacker is really travelling.
--   "chain"     a tap at rest or at low speed: the four-hit chain. Hits 1 to 3 are setup punches (hitstun
--               and a little stagger, no launch); the last one knocks the opponent away.
--   "momentum"  a tap at MomentumSpeed or faster: ONE punch that launches, harder the faster the attacker
--               is going. It never advances the chain.
--   "charged"   a hold: one punch that launches harder and reaches further the longer it was held. At a
--               full charge it is a short shockwave in front of the attacker.
--
-- Hitstun, stagger and knockback are three separate results of a hit (Outcome): a hit can stun and stagger
-- without launching.

local HitRules = {}

export type Kind = "chain" | "momentum" | "charged"

export type Settings = {
	MomentumSpeed: number,
	SpeedTrustCap: number,
	TapSeconds: number,
	ChargeSeconds: number,
	ChainHitstun: number,
	ChainStagger: number,
	FinisherLaunch: number,
	FinisherHitstun: number,
	FinisherStagger: number,
	MomentumLaunchBase: number,
	MomentumLaunchPerSpeed: number,
	MomentumHitstun: number,
	MomentumStaggerBase: number,
	MomentumStaggerPerSpeed: number,
	ChargedLaunchMin: number,
	ChargedLaunchMax: number,
	ChargedLaunchPerSpeed: number,
	ChargedHitstunMin: number,
	ChargedHitstunMax: number,
	ChargedStaggerMin: number,
	ChargedStaggerMax: number,
	ChargedReachMax: number,
	WaveReach: number,
	WaveWidth: number,
}

export type Outcome = {
	launch: number, -- knockback speed along the hit, studs/s; 0 for a hit that does not launch
	hitstun: number, -- seconds the victim's actions are locked
	stagger: number, -- stagger added (the slowdown afterwards)
	reach: number, -- the hit area's length, as a multiple of a normal punch's
	width: number, -- and its width
	wave: boolean, -- a full charge: the hit is a shockwave
	arc: number?, -- the class's own swing arc, degrees, centred on the facing (none: the punch's leaning arc)
}

local function isFinite(n: number): boolean
	return n == n and n ~= math.huge and n ~= -math.huge
end

local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

--- How charged a punch is after holding M1 this long: 0 for a tap, up to 1 at a full charge.
function HitRules.charge(cfg: Settings, heldSeconds: number?): number
	if heldSeconds == nil or not isFinite(heldSeconds) or heldSeconds <= cfg.TapSeconds then
		return 0
	end
	if cfg.ChargeSeconds <= 0 then
		return 1
	end
	return math.clamp((heldSeconds - cfg.TapSeconds) / cfg.ChargeSeconds, 0, 1)
end

-- An M1 let go: how long it had been held, and when that was (the server's clock).
export type Released = { held: number, at: number }

--- How long the M1 behind a punch request was held, and whether it was that release's (so a newer press, still
--- down, keeps its own hold). `holdAt` is when M1 last went down and `released` its last release. A punch let go a
--- moment early waits in the queue before it is asked for, and that wait is not part of the hold: counted in, a quick
--- tap came out as a charged punch. A release older than `keep` seconds is some other punch's.
function HitRules.held(
	holdAt: number?,
	released: Released?,
	now: number,
	keep: number
): (number?, boolean)
	if released and now - released.at <= keep then
		return released.held, true
	end
	return if holdAt then now - holdAt else nil, false
end

--- The attacker speed a hit is credited with: what the server measured, never above the trust cap.
function HitRules.creditedSpeed(cfg: Settings, measured: number): number
	if not isFinite(measured) then
		return 0
	end
	return math.clamp(measured, 0, cfg.SpeedTrustCap)
end

--- Which punch comes out of this release.
function HitRules.kind(cfg: Settings, speed: number, charge: number): Kind
	if charge > 0 then
		return "charged"
	elseif speed >= cfg.MomentumSpeed then
		return "momentum"
	end
	return "chain"
end

--- What this punch does to whoever it lands on. `step` is its place in the chain (1 to `comboHits`), only
--- read for a chain punch. `speed` is the attacker's credited speed.
function HitRules.outcome(
	cfg: Settings,
	kind: Kind,
	step: number,
	comboHits: number,
	charge: number,
	speed: number
): Outcome
	if kind == "charged" then
		local share = math.clamp(charge, 0, 1)
		local wave = share >= 1
		return {
			launch = lerp(cfg.ChargedLaunchMin, cfg.ChargedLaunchMax, share)
				+ cfg.ChargedLaunchPerSpeed * speed,
			hitstun = lerp(cfg.ChargedHitstunMin, cfg.ChargedHitstunMax, share),
			stagger = lerp(cfg.ChargedStaggerMin, cfg.ChargedStaggerMax, share),
			reach = if wave then cfg.WaveReach else lerp(1, cfg.ChargedReachMax, share),
			width = if wave then cfg.WaveWidth else lerp(1, cfg.ChargedReachMax, share),
			wave = wave,
		}
	elseif kind == "momentum" then
		return {
			launch = cfg.MomentumLaunchBase + cfg.MomentumLaunchPerSpeed * speed,
			hitstun = cfg.MomentumHitstun,
			stagger = cfg.MomentumStaggerBase + cfg.MomentumStaggerPerSpeed * speed,
			reach = 1,
			width = 1,
			wave = false,
		}
	elseif step >= comboHits then
		return {
			launch = cfg.FinisherLaunch,
			hitstun = cfg.FinisherHitstun,
			stagger = cfg.FinisherStagger,
			reach = 1,
			width = 1,
			wave = false,
		}
	end
	return {
		launch = 0,
		hitstun = cfg.ChainHitstun,
		stagger = cfg.ChainStagger,
		reach = 1,
		width = 1,
		wave = false,
	}
end

export type Timing = {
	name: string, -- the endlag name its recovery is kept under (Config/CombatConfig.applyOverrides)
	startup: number, -- seconds from the commitment to the first moment it can hit
	active: number, -- seconds it can hit
	recovery: number, -- seconds after that before normal actions resume (on a hit)
	extra: number, -- recovery added on top for this throw (a charged punch's, by its charge)
}

--- An M1's startup, active time and recovery (`timings` is Config/CombatConfig.Timing). The chain's first
--- punches are Light and its last the Finisher; a running hit is Momentum; a hold is Charged, recovering
--- longer the more it was charged.
function HitRules.timing(
	timings: any,
	kind: Kind,
	step: number,
	comboHits: number,
	charge: number
): Timing
	if kind == "charged" then
		local t = timings.Charged
		return {
			name = "PunchCharged",
			startup = t.Startup,
			active = t.Active,
			recovery = t.Recovery,
			extra = (t.RecoveryFull - t.Recovery) * math.clamp(charge, 0, 1),
		}
	elseif kind == "momentum" then
		local t = timings.Momentum
		return {
			name = "PunchMomentum",
			startup = t.Startup,
			active = t.Active,
			recovery = t.Recovery,
			extra = 0,
		}
	elseif step >= comboHits then
		local t = timings.Finisher
		return {
			name = "PunchFinisher",
			startup = t.Startup,
			active = t.Active,
			recovery = t.Recovery,
			extra = 0,
		}
	end
	local t = timings.Light
	return {
		name = "PunchLight",
		startup = t.Startup,
		active = t.Active,
		recovery = t.Recovery,
		extra = 0,
	}
end

--- A class's pace for one throw: what its startup and its recovery are multiplied by. A class may pace its
--- M1 CHAIN on its own (ChainWindup, ChainCooldown) apart from its other attacks (Windup, Cooldown): the
--- Samurai's string has a startup and an endlag long enough to see, while its charged and running cuts keep
--- the class's quick pace. An air punch is not a chain hit for this. `StepWindup` gives single hits of the chain (by `step`)
--- a startup of their own: a kick needs longer to land than a jab.
function HitRules.pace(class: any, kind: Kind, air: boolean?, step: number?): (number, number)
	if kind == "chain" and not air then
		local own = if step and class.StepWindup then class.StepWindup[step] else nil
		return own or class.ChainWindup or class.Windup, class.ChainCooldown or class.Cooldown
	end
	-- The running punch goes at the class's string pace (2026-12-06 balance pass): a class whose string is slow
	-- had a running punch that was not, so the way to play it was never to use the string.
	if kind == "momentum" and not air then
		return class.ChainWindup or class.Windup, class.ChainCooldown or class.Cooldown
	end
	return class.Windup, class.Cooldown
end

--- How long a throw locks its thrower before its recovery starts counting: startup (at the class's pace),
--- active time, any extra, and the class's share of the recovery (a slower class recovers longer).
function HitRules.lead(timing: Timing, windupScale: number, recoveryScale: number): number
	return math.max(
		timing.startup * windupScale
			+ timing.active
			+ timing.extra
			+ timing.recovery * (recoveryScale - 1),
		0
	)
end

--- A punch's hit area settings for this outcome: the normal ones, with every length the reach and every
--- width the width. The normal settings are returned untouched for a normal-sized hit.
function HitRules.hitArea(base: { [string]: any }, outcome: Outcome): { [string]: any }
	if outcome.reach == 1 and outcome.width == 1 and outcome.arc == nil then
		return base
	end
	local area = table.clone(base)
	-- A class with its own arc swings evenly either side of its facing, whichever hand the swing is named for:
	-- Combat.swingArc reads these two, so equal halves make the arc centred.
	if outcome.arc then
		area.HookOuterDegrees = outcome.arc / 2
		area.HookInnerDegrees = outcome.arc / 2
	end
	for _, name in { "Range", "CloseRange", "AirReach" } do
		if type(area[name]) == "number" then
			area[name] *= outcome.reach
		end
	end
	for _, name in { "TargetRadius", "OverlapRadius", "LockBodyRadius" } do
		if type(area[name]) == "number" then
			area[name] *= outcome.width
		end
	end
	return area
end

--- THE BEAT BEFORE A LAUNCH (Config/CombatConfig.Punch.LaunchHoldSeconds): how long the fighter who was hit holds
--- their place before they fly, and how long they are stunned for in all. The hitstun still counts from the moment
--- they fly, so the beat is added to it. A setting that is missing, negative or not a number is no beat; it is never
--- longer than half a second, whatever is typed.
function HitRules.launchHold(cfg: { [string]: any }, hitstun: number): (number, number)
	local asked = cfg.LaunchHoldSeconds
	local hold = if type(asked) == "number" and asked == asked then math.clamp(asked, 0, 0.5) else 0
	local stun = if type(hitstun) == "number" and hitstun == hitstun
		then math.max(hitstun, 0)
		else 0
	return hold, hold + stun
end

return HitRules
