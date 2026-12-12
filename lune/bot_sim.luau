--!strict
-- The bot simulation: `lune run bot_sim [rounds] [seconds]` (default 300 rounds of 60 s)
--
-- One bot (Core/BotBrain, the same calls DummyService makes) against a target that wanders the arena, on the game's
-- own numbers (GameConfig.TestBot, GameConfig.BotLinks, Config/CombatConfig). It counts how often each link fires on
-- the Normal and the Sharp level, in the round arena (the only place the links are used: the 1v1 test bot and the fill bots fight there). It changes nothing and needs no Studio.
--
-- What it is NOT: the game's physics. Bodies move in straight lines at fixed speeds, a dash is a straight hop of the
-- distance the real dash covers, a knock slides the target its whole slide at once, and the target never fights back,
-- so a bot is never launched (its edge dash after a landing cannot fire here). Read the counts as the brain's habits
-- under fair conditions, to compare levels and spot a link that never or always fires; Studio gives the real ones.

local process = require("@lune/process")
local BotBrain = require("../src/shared/Core/BotBrain")
local CombatConfig = require("../src/shared/Config/CombatConfig")
local GameConfig = require("../src/shared/Config/GameConfig")
local Combat = require("../src/shared/Core/Combat")
local HitRules = require("../src/shared/Core/HitRules")
local Moves = require("../src/shared/Core/Moves")

local C: any = CombatConfig
local G: any = table.clone(GameConfig :: any)
for key, value in GameConfig :: any do
	if type(value) == "table" then
		G[key] = table.clone(value)
	end
end
CombatConfig.applyOverrides(G)

local ROUNDS = tonumber(process.args[1]) or 300
local SECONDS = tonumber(process.args[2]) or 60
local DT = 1 / 30
local BOT: any = G.TestBot
local LINKS: any = G.BotLinks
local RULES: any = C.Punch
local HITS: number = C.Overrides.Punch.ComboHits
local REACH: number = G.Punch.Range
local DECAY: number = C.Movement.KnockbackDecay
local RUN: number = C.Movement.RunSpeed
local DASH_COOLDOWN: number = C.Dash.Cooldown
local JUMP_COOLDOWN: number = G.Jump.Cooldown
local UPPERCUT_COOLDOWN: number = C.Uppercut.Cooldown

-- How far a dash carries the bot from `speed` (MoveService.DashReach, by the same Core/Moves rules).
local function dashReach(speed: number): number
	if speed >= C.Input.MoveSpeed then
		return Moves.burstSpeed(C.Dash, speed) * C.Dash.BurstSeconds
	end
	return (Moves.standingDash(C.Dash))
end

-- Seeded, so two runs give the same counts.
local seed = 12345
local function roll(): number
	seed = (seed * 1103515245 + 12345) % 2147483648
	return seed / 2147483648
end

type Counts = { [string]: number }

local function run(levelName: string, radius: number): Counts
	local links = BotBrain.level(LINKS, levelName) :: any
	local cfg: any = BotBrain.withLinks(BOT, links)
	local counts: Counts = {}
	local function count(name: string)
		counts[name] = (counts[name] or 0) + 1
	end
	for _ = 1, ROUNDS do
		local t = 0
		local bx, bz = -radius * 0.3, 0
		local tx, tz = radius * 0.3, 0
		local tdx, tdz, turnAt = 0, 0, 0
		local mind = BotBrain.newMind(0)
		local lastPunch: number? = nil
		local reachSince: number? = nil
		local lastDash, lastJump, lastUppercut = -99, -99, -99
		local landedAt: number? = nil
		local step, lastStepAt, restUntil = 1, -99, 0
		local busyUntil = 0 -- the bot's own swing or dash in progress
		local thinkAt = 0
		local speed = 0
		while t < SECONDS do
			t += DT
			-- the target wanders: a new heading every second or two, back toward the middle near the edge
			if t >= turnAt then
				local a = roll() * math.pi * 2
				tdx, tdz = math.cos(a), math.sin(a)
				turnAt = t + 1 + roll()
			end
			local tr = math.sqrt(tx * tx + tz * tz)
			if tr > radius - 10 and tr > 0 then
				tdx, tdz = -tx / tr, -tz / tr
			end
			tx += tdx * RUN * 0.6 * DT
			tz += tdz * RUN * 0.6 * DT

			local dx, dz = tx - bx, tz - bz
			local distance = math.sqrt(dx * dx + dz * dz)
			local dirX, dirZ = dx / math.max(distance, 1e-3), dz / math.max(distance, 1e-3)
			if t >= busyUntil then
				-- the run, as DummyService steers it
				local sx, sz = BotBrain.steer(cfg, radius, bx, bz, tx, tz)
				local stick = math.sqrt(sx * sx + sz * sz)
				speed = stick * BOT.TopSpeed
				bx += sx * BOT.TopSpeed * DT
				bz += sz * BOT.TopSpeed * DT
			end
			if distance <= BOT.NoticeDistance then
				reachSince = reachSince or t
			else
				reachSince = nil
			end

			-- the links, at their own rate
			if t >= thinkAt and t >= busyUntil then
				local dtThink = LINKS.ThinkSeconds
				thinkAt = t + dtThink
				local reach = dashReach(speed)
				local near = BotBrain.nearEdge(cfg.EdgeMargin, radius, bx, bz)
				local facts: any = {
					now = t,
					distance = distance,
					reach = REACH,
					dashReach = reach,
					dashSafe = BotBrain.landsInside(
						cfg.EdgeMargin,
						radius,
						bx,
						bz,
						dirX,
						dirZ,
						reach
					),
					grounded = true,
					dashReady = t - lastDash >= DASH_COOLDOWN,
					jumpReady = t - lastJump >= JUMP_COOLDOWN,
					landedAt = landedAt,
					justLanded = false,
					nearEdge = near,
				}
				local wasConfirm = BotBrain.mode(links, mind, facts, cfg.ReactionSeconds)
					== "Confirm"
				local move
				move, mind = BotBrain.think(links, mind, facts, dtThink, cfg.ReactionSeconds, roll)
				if move == "string" then
					count("confirm: string")
					lastPunch = t - cfg.PunchCooldown
				elseif move == "jump" then
					count("confirm: jump")
					lastJump = t
				elseif move == "dash" or move == "dashPunch" then
					count(if wasConfirm then "confirm: dash" else move)
					local hop = math.min(reach, math.max(distance - REACH * 0.5, 0))
					bx += dirX * hop
					bz += dirZ * hop
					lastDash = t
					busyUntil = t + C.Dash.BurstSeconds
					if move == "dashPunch" then
						local after = distance - hop
						if after <= REACH then
							count("dashPunch landed")
						end
					end
				elseif move == "edgeDash" then
					count("edgeDash")
				end
			end

			-- the punch, as DummyService throws it (CombatService:PunchAs: not inside the string rest)
			if
				t >= busyUntil
				and t >= restUntil
				and BotBrain.shouldPunch(cfg, t, reachSince, lastPunch)
			then
				local judged = BotBrain.judgedPunch({ Range = REACH }, cfg.MisjudgeStuds, roll())
				if distance <= judged.Range then
					-- the string's step, by the game's rule: it starts over a whole reset after the last swing ENDED
					step = Combat.comboStep(G.Punch, step, t, lastStepAt)
					local upgraded = BotBrain.upgrade(
						links,
						mind,
						speed < C.Input.MoveSpeed,
						true,
						t - lastUppercut >= UPPERCUT_COOLDOWN and t >= restUntil,
						step >= HITS,
						roll()
					)
					local over = t + G.Punch.Windup + BOT.ExtraWindup + G.Punch.ActiveSeconds
					lastPunch = t
					busyUntil = over
					if upgraded then
						mind.lastUpgrade = "uppercut"
						lastUppercut = t
						count("uppercut")
						step = 1 -- (CombatService:ThrowMove starts the string over)
					else
						mind.lastUpgrade = nil
						count("punch")
						if step >= HITS then
							count("string's last hit thrown")
						end
					end
					local wild = BotBrain.isWildSwing(cfg, roll())
					local hit = not wild and distance <= REACH
					if hit then
						count(if upgraded then "uppercut landed" else "punch landed")
						landedAt = t
						local outcome = HitRules.outcome(RULES, "chain" :: any, step, HITS, speed)
						local launch = if upgraded then 70 else outcome.launch
						if not upgraded and step >= HITS then
							count("string's last hit landed")
						end
						if launch > 0 then
							local slide = launch * launch / (2 * DECAY)
							tx += dirX * slide
							tz += dirZ * slide
							count("launched")
							if math.sqrt(tx * tx + tz * tz) > radius then
								count("ring-out")
								tx, tz = 0, 0
							end
						end
					else
						landedAt = nil
						count(if wild then "wild swing" else "whiff (misjudged reach)")
					end
					-- every swing moves the string on, hit or miss (design/cooldowns-plan.md piece 2), from its end
					if not upgraded then
						if step >= HITS then
							restUntil = Combat.stringRestEnds(
								G.Punch,
								"chain",
								false,
								step,
								over + C.Timing.Finisher.Recovery
							) or over
						end
						step = Combat.comboAfter(G.Punch, step)
						lastStepAt = over
					end
				end
			end
		end
	end
	return counts
end

local ORDER = {
	"punch",
	"punch landed",
	"wild swing",
	"whiff (misjudged reach)",
	"string's last hit thrown",
	"string's last hit landed",
	"uppercut",
	"uppercut landed",
	"dash",
	"dashPunch",
	"dashPunch landed",
	"confirm: string",
	"confirm: dash",
	"confirm: jump",
	"edgeDash",
	"launched",
	"ring-out",
}

print(
	`Bot simulation: {ROUNDS} rounds of {SECONDS} s each, counts per minute of fighting (one bot).`
)
print(
	"Not the game's physics: see the header. Edge dash cannot fire here (the target never launches the bot)."
)
for _, radius in { G.Arena.StartRadius } do
	print()
	print(`Ring radius {radius} studs`)
	local normal, sharp = run("Normal", radius), run("Sharp", radius)
	local perMinute = 60 / (ROUNDS * SECONDS)
	print(string.format("  %-44s %8s %8s", "", "Normal", "Sharp"))
	for _, name in ORDER do
		print(
			string.format(
				"  %-44s %8.1f %8.1f",
				name,
				(normal[name] or 0) * perMinute,
				(sharp[name] or 0) * perMinute
			)
		)
	end
end
