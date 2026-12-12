--!strict
-- The balance sheet: `lune run balance_sheet [out file]` (default study/balance/sheet.md)
--
-- What every punch does, worked out by the game's own rules (Core/HitRules, Core/Moves) from the game's own
-- numbers (Config/CombatConfig, Config/GameConfig), so it can never drift from what is played. For each punch:
-- what it costs to throw (time to set up, time it commits you), what it does to whoever it lands on (how long they
-- are locked, how hard they are thrown, how far that slides them), how big its hit area is, and who can act first
-- afterwards. Then the same for each class, the arena it is thrown in, and the kits' skills as their settings
-- stand. It changes nothing: it only reads and prints.

local fs = require("@lune/fs")
local process = require("@lune/process")
local CombatConfig = require("../src/shared/Config/CombatConfig")
local GameConfig = require("../src/shared/Config/GameConfig")
local Abilities = require("../src/shared/Config/Abilities")
local Combat = require("../src/shared/Core/Combat")
local Endlag = require("../src/shared/Core/Endlag")
local HitRules = require("../src/shared/Core/HitRules")
local Moves = require("../src/shared/Core/Moves")

local out = process.args[1] or "study/balance/sheet.md"
local C: any = CombatConfig
local game_: any = table.clone(GameConfig :: any)
for key, value in GameConfig :: any do
	if type(value) == "table" then
		game_[key] = table.clone(value)
	end
end
CombatConfig.applyOverrides(game_)
local A: any = Abilities
-- which kit wears each class today (a class no kit wears cannot be played)
local kitOfClass: { [string]: string } = {}
for _, kitName in A.Order do
	local kit = A.Kits[kitName]
	if kit and kit.class then
		kitOfClass[kit.class] = kitName
	end
end
local RULES: any = C.Punch
local HITS: number = C.Overrides.Punch.ComboHits
local MOVE: any = C.Movement
local DECAY: number = MOVE.KnockbackDecay
local lines: { string } = {}

local function say(text: string?)
	lines[#lines + 1] = text or ""
end
local function f2(x: number): string
	return string.format("%.2f", x)
end
local function f0(x: number): string
	return string.format("%.0f", x)
end

-- How far a knock of `launch` studs/s slides someone along the floor before it has faded (nobody resisting).
local function slide(launch: number): number
	return launch * launch / (2 * DECAY)
end
-- How long until the knock lock lets a knocked fighter dash or jump (Moves.knockWait), from the hit.
local function knockLock(launch: number): number
	return Moves.knockWait(C.Knock, launch, DECAY, 0)
end

type Row = {
	name: string,
	how: string, -- what it takes to throw it
	setup: number, -- seconds of setting up before the throw (holding, or landing the hits before it)
	kind: string,
	step: number,
	speed: number,
}

local function punchRow(class: any, row: Row): { string }
	local kind: any = row.kind
	local outcome = Moves.classOutcome(
		class,
		HitRules.outcome(RULES, kind, row.step, HITS, row.speed),
		RULES.LaunchCeiling
	)
	local timing = HitRules.timing(C.Timing, kind, row.step, HITS)
	local windupPace, recoveryPace = HitRules.pace(class, kind, false, row.step)
	local startup = timing.startup * windupPace
	local recovery = (timing.recovery + timing.extra) * recoveryPace
	-- From contact (the start of the active time): the attacker is free after the rest of the swing; the victim after
	-- the hitstun. Positive: the attacker acts first by that long.
	local attackerFree = timing.active + recovery
	local advantage = outcome.hitstun - attackerFree
	return {
		row.name,
		row.how,
		f2(row.setup),
		f2(startup),
		f2(startup + timing.active + recovery),
		f2(outcome.hitstun),
		if outcome.launch > 0 then f0(outcome.launch) else "-",
		if outcome.launch > 0 then f0(slide(outcome.launch)) else "-",
		if outcome.launch > 0
			then f2(math.max(knockLock(outcome.launch), outcome.hitstun))
			else f2(outcome.hitstun),
		(if advantage >= 0 then "+" else "") .. f2(advantage),
		`{f2(outcome.reach)} x {f2(outcome.width)}`,
		f0(outcome.stagger),
	}
end

local HEAD = {
	"Punch",
	"What it takes",
	"Set-up s",
	"Startup s",
	"Whole swing s",
	"Victim stunned s",
	"Launch studs/s",
	"Slides studs",
	"Victim can't dash or jump s",
	"Attacker acts first by s",
	"Hit area (reach x width)",
	"Stagger",
}
local function table_(head: { string }, rows: { { string } })
	say("| " .. table.concat(head, " | ") .. " |")
	local rule = {}
	for _ in head do
		rule[#rule + 1] = "---"
	end
	say("| " .. table.concat(rule, " | ") .. " |")
	for _, row in rows do
		say("| " .. table.concat(row, " | ") .. " |")
	end
	say()
end

-- A string's three hits before the last: each can be thrown this soon after the one before.
local function lightCycle(class: any): number
	local t = HitRules.timing(C.Timing, "chain", 1, HITS)
	local w, r = HitRules.pace(class, "chain", false, 1)
	return t.startup * w + t.active + t.recovery * r
end
-- Seconds of holding W from a standstill to reach `speed`. Past the running speed only a dash's boost goes (the gear
-- shift went 2026-12-06, design/run-and-keys-plan.md): that is counted as reaching running speed and dashing.
local function timeToSpeed(speed: number): number
	local run: number = C.Movement.RunSpeed
	local accel: number = MOVE.Acceleration
	return math.min(speed, run) / accel
end

local function rowsFor(class: any): { Row }
	local cycle = lightCycle(class)
	local rows: { Row } = {
		{
			name = "String hit 1 to 3",
			how = "tap M1",
			setup = 0,
			kind = "chain",
			step = 1,
			speed = 0,
		},
		{
			name = "String's last hit",
			how = "land three hits first",
			setup = cycle * (HITS - 1),
			kind = "chain",
			step = HITS,
			speed = 0,
		},
	}
	local speeds = { RULES.MomentumSpeed }
	for _, speed in { 60, 75, 100 } do
		if speed > RULES.MomentumSpeed then
			speeds[#speeds + 1] = speed
		end
	end
	for _, speed in speeds do
		rows[#rows + 1] = {
			name = `Running punch at {speed}`,
			how = "tap M1 while that fast",
			setup = timeToSpeed(speed),
			kind = "momentum",
			step = HITS,
			speed = speed,
		}
	end
	-- (No charged rows: the charged punch was removed 2026-12-06, design/no-charge-plan.md.)
	return rows
end

say("# The balance sheet")
say()
say(
	"Made by `lune run balance_sheet` from the game's own rules and numbers. Do not edit: run it again."
)
say()
say(
	"How to read it. **Set-up** is what you must do before the punch is thrown (hold the button, build speed, or land"
)
say(
	"the hits before it). **Startup** is from the throw to when it can hit. **Whole swing** is how long the throw"
)
say(
	"commits you if it hits. **Slides** is how far the launch carries someone along the floor if they do nothing."
)
say(
	"**Attacker acts first by** is counted from the hit: positive means whoever landed it moves first."
)
say()
say(
	`A string hit can follow the one before after {f2(lightCycle(Moves.class(C.Classes, nil)))} s. Knocks fade by {f0(
		DECAY
	)} studs/s every second.`
)
say(
	`The arena starts {f0(game_.Arena and game_.Arena.StartRadius or 0)} studs in radius and shrinks to {f0(
		game_.Arena and game_.Arena.FinalStageRadius or 0
	)}; a fighter is out {f0(game_.Arena and game_.Arena.PlayAreaMargin or 0)} studs past its edge or on falling off it.`
)
say()

for _, name in C.Classes.Order do
	local class = Moves.class(C.Classes, name)
	say(
		`## {name}{if kitOfClass[name]
			then ` (the {kitOfClass[name]} kit)`
			else " (no kit wears this class today)"}`
	)
	say()
	local rows = {}
	for _, row in rowsFor(class) do
		rows[#rows + 1] = punchRow(class, row)
	end
	-- THE DASH PUNCH (Moves.dashPunch): by the dash's speed. It has no timing of its own.
	for _, spec in
		{
			{ 60, "slowest dash" },
			{ C.DashPunch.SpeedCredit, "fastest dash" },
		}
	do
		local o =
			Moves.classOutcome(class, Moves.dashPunch(C.DashPunch, spec[1]), RULES.LaunchCeiling)
		rows[#rows + 1] = {
			`Dash punch, {spec[2]}`,
			"Shift while a punch winds up (spends the dash), or M1 during a dash",
			"-",
			"-",
			"-",
			f2(o.hitstun),
			f0(o.launch),
			f0(slide(o.launch)),
			f2(math.max(knockLock(o.launch), o.hitstun)),
			"-",
			`{f2(o.reach)} x {f2(o.width)}`,
			f0(o.stagger),
		}
	end
	table_(HEAD, rows)
end

-- THE OTHER MOVES AND THE SKILLS, as their settings stand (not worked through rules: each has its own code).
local function dump(title: string, value: any, keys: { string })
	if type(value) ~= "table" then
		return
	end
	local names = {}
	for name, entry in value do
		if type(entry) == "table" then
			names[#names + 1] = name
		end
	end
	table.sort(names)
	if #names == 0 then
		return
	end
	say(`## {title}`)
	say()
	local head = { "Name" }
	for _, key in keys do
		head[#head + 1] = key
	end
	local rows = {}
	for _, name in names do
		local entry = value[name]
		local row = { name }
		local any = false
		for _, key in keys do
			local v = entry[key]
			if type(v) == "number" then
				row[#row + 1] = if v == math.floor(v) then tostring(v) else f2(v)
				any = true
			else
				row[#row + 1] = "-"
			end
		end
		if any then
			rows[#rows + 1] = row
		end
	end
	table_(head, rows)
end
-- THE UPPERCUT (Space while a standing punch winds up): GameConfig.Uppercut's arc, times its one power, times the class's launch.
-- Worked by Combat.uppercutArc and Moves.uppercutPower, the functions the server uses. Stagger multiplies nothing
-- (Combat.staggerMultiplier is 1 at today's numbers, checked below).
local staggerMost = Combat.staggerMultiplier(game_.Stagger, game_.Stagger.Max or 100)
local frozen: number = C.Specials.FrostDash.ShatterBonus
say("## The uppercut (Space while a standing punch winds up)")
say()
say(
	`Its cooldown is {f2(C.Uppercut.Cooldown or 0)} s and it is held to the M1 family's ceiling of {f0(
		RULES.LaunchCeiling
	)}. A target frozen by the Frost kit takes {f2(frozen)} times the launch and the lift of the next hit, the launch never above {f0(
		RULES.SkillLaunchCeiling
	)}. Stagger multiplies launches by {f2(staggerMost)} at most. A body carries at most {f0(
		C.Movement.KnockbackMaxSpeed
	)} of knock, however many hits add to it.`
)
say()
do
	local rows = {}
	for _, name in C.Classes.Order do
		if kitOfClass[name] then
			local class = Moves.class(C.Classes, name)
			local row = { name }
			local power = Moves.uppercutPower(C.Uppercut) * class.Launch
			local outward, lift = Combat.uppercutArc(game_.Uppercut, 1, power, RULES.LaunchCeiling)
			row[#row + 1] = f0(outward)
			row[#row + 1] = f0(lift)
			row[#row + 1] = f0(slide(outward))
			row[#row + 1] = f0((Combat.shatter(outward, lift, frozen, RULES.SkillLaunchCeiling)))
			row[#row + 1] = f2(C.Timing.Uppercut.Startup * class.Windup)
			rows[#rows + 1] = row
		end
	end
	table_({
		"Class",
		"Launch",
		"Lift",
		"Slides",
		"On a frozen target",
		"Startup s",
	}, rows)
end

-- THE SLAM'S OWN LOCK, as the recovery rule really gives it (Core/Endlag on the merged settings).
do
	local endlag: any = Endlag.with(game_.Endlag, A.Endlag)
	say("## How long a slam locks the slammer")
	say()
	say(
		`A light or medium slam: {f2(Endlag.started(endlag, "DiveSlam", 0, 0, nil))} s. A heavy slam: {f2(
			Endlag.started(endlag, "DiveSlamHeavy", 0, 0, nil)
		)} s. (Config/CombatConfig sets them to {f2(C.Overrides.Endlag.DiveSlam)} and {f2(
			C.Overrides.Endlag.DiveSlamHeavy
		)}.)`
	)
	say()
end

-- THE CANCEL ROUTES (design/flow-plan.md, built 2026-12-06): what the hit-confirm cancel and the dash's end cut give.
-- A landed punch's recovery may be cut by a dash, a jump or a kit skill (Input.HitCancels); a kit skill may cut a
-- plain dash from part way through its flight (Input.DashEndCancels). Worked for the plain class, from the moment of
-- contact. "Knock left" is how fast the victim is still sliding when the follow-up could land at once; a skill landing
-- then adds its launch to that, up to the stacking limit (Movement.KnockbackMaxSpeed, Core/Momentum.applyKnock).
local function skillsWorn(): {
	{
		kit: string,
		key: string,
		id: string,
		cooldown: number,
		launch: number,
	}
}
	local found = {}
	for _, kitName in A.Order do
		local kit = A.Kits[kitName]
		for _, slot in { { "attack", "R" }, { "mobility", "T" } } do
			local id = kit and kit[slot[1]] and kit[slot[1]].id
			local entry = id and C.Specials[id]
			if entry then
				found[#found + 1] = {
					kit = kitName,
					key = slot[2],
					id = id,
					cooldown = entry.Cooldown or 0,
					launch = math.max(entry.Launch or 0, entry.LastLaunch or 0),
				}
			end
		end
	end
	return found
end
do
	local hitCancels: any = C.Input.HitCancels or {}
	local dashEnd: any = C.Input.DashEndCancels or {}
	local plain = Moves.class(C.Classes, nil)
	local cap: number = MOVE.KnockbackMaxSpeed
	local strongest = 0
	for _, skill in skillsWorn() do
		strongest = math.max(strongest, math.min(skill.launch, RULES.SkillLaunchCeiling))
	end
	say("## The cancel routes")
	say()
	say(
		`A landed punch may be cut by: {table.concat(
			(function()
				local names = {}
				for name, on in hitCancels do
					if on == true then
						names[#names + 1] = name
					end
				end
				table.sort(names)
				return names
			end)(),
			", "
		)}. Each still costs that move's own cooldown (dash {f2(C.Dash.Cooldown)} s, jump {f2(
			game_.Jump.Cooldown
		)} s and only from the floor, each kit skill its own), and only a kit skill skips the punch's cooldown.`
	)
	say()
	local rows = {}
	for _, row in rowsFor(plain) do
		local kind: any = row.kind
		local outcome = Moves.classOutcome(
			plain,
			HitRules.outcome(RULES, kind, row.step, HITS, row.speed),
			RULES.LaunchCeiling
		)
		local timing = HitRules.timing(C.Timing, kind, row.step, HITS)
		local _, recoveryPace = HitRules.pace(plain, kind, false, row.step)
		local free = timing.active + (timing.recovery + timing.extra) * recoveryPace
		local knockAt = function(t: number): number
			return math.max(0, outcome.launch - DECAY * t)
		end
		local stacked = function(t: number): number
			return math.min(cap, knockAt(t) + strongest)
		end
		rows[#rows + 1] = {
			row.name,
			f2(outcome.hitstun),
			f2(free),
			"0.00",
			"+" .. f2(free),
			if outcome.launch > 0 then f0(knockAt(free)) else "-",
			if outcome.launch > 0 then f0(knockAt(0)) else "-",
			f0(stacked(free)),
			f0(stacked(0)),
		}
	end
	table_({
		"Punch landed",
		"Victim stunned s",
		"Attacker free after s",
		"With a cancel s",
		"Gained s",
		"Knock left, no cancel",
		"Knock left, cancel",
		"With the strongest skill, no cancel",
		"With the strongest skill, cancel",
	}, rows)
	say(
		`The strongest kit skill worn today launches {f0(strongest)} (the skills' ceiling is {f0(
			RULES.SkillLaunchCeiling
		)}); the stacking limit is {f0(cap)}, so no route carries a body faster than that.`
	)
	say()
	-- The dash's end: a kit skill from `share` of the flight, in place of after the flight and its recovery.
	local share = dashEnd.Skill
	local _, flight = Moves.standingDash(C.Dash)
	if type(share) == "number" then
		local cutAt = flight * share
		local plainAt = flight + Endlag.recovery(Endlag.with(game_.Endlag, A.Endlag), "Dash")
		say(
			`A kit skill may cut a standing dash ({f2(flight)} s of flight) from {f2(cutAt)} s in, where it used to wait {f2(
				plainAt
			)} s for the flight and its recovery: {f2(plainAt - cutAt)} s sooner.`
		)
		say()
	end
	local skillRows = {}
	for _, skill in skillsWorn() do
		skillRows[#skillRows + 1] = {
			skill.kit,
			skill.key,
			skill.id,
			f2(skill.cooldown),
			if skill.launch > 0 then f0(skill.launch) else "-",
		}
	end
	table_({ "Kit", "Key", "Skill", "Its own cooldown s", "Launch" }, skillRows)
end

-- THE KITS' SKILLS: every number each one is set to. (Their strength is not multiplied by the class: SpecialService
-- hands the settings to CombatService:Strike as they are.)
local function numbers(entry: any): string
	local keys = {}
	for key, value in entry do
		if type(value) == "number" then
			keys[#keys + 1] = key
		end
	end
	table.sort(keys)
	local parts = {}
	for _, key in keys do
		local v = entry[key]
		parts[#parts + 1] = `{key} {if v == math.floor(v) then tostring(v) else f2(v)}`
	end
	return table.concat(parts, ", ")
end
say("## The kits' skills, as set")
say()
local used: { [string]: boolean } = {}
do
	local rows = {}
	for _, kitName in A.Order do
		local kit = A.Kits[kitName]
		for _, slot in { { "attack", "R" }, { "mobility", "T" } } do
			local skill = kit and kit[slot[1]]
			local id = skill and skill.id
			local entry = id and C.Specials[id]
			if entry then
				used[id] = true
				rows[#rows + 1] = { kitName, slot[2], id, numbers(entry) }
			end
		end
	end
	table_({ "Kit", "Key", "Skill", "Its numbers" }, rows)
	local idle = {}
	for id in C.Specials do
		if not used[id] then
			idle[#idle + 1] = id
		end
	end
	table.sort(idle)
	say(`Set but worn by no kit today: {table.concat(idle, ", ")}.`)
	say()
end

local folder = out:match("^(.*)/[^/]+$")
if folder and not fs.isDir(folder) then
	fs.writeDir(folder)
end
fs.writeFile(out, table.concat(lines, "\n") .. "\n")
print(`balance sheet written to {out} ({#lines} lines)`)
