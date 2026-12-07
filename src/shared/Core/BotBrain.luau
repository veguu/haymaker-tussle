--!strict
-- BotBrain - what a fighting bot decides, as plain maths with no Roblox instances. It pushes a stick, presses
-- punch and, at a links level (design/bot-links-plan.md, agreed 2026-12-06), picks the links a player has: a dash
-- in, the dash punch, the uppercut, and what to do with a landed punch's opening. Everything after the choice is the
-- normal movement and combat rules, run for the bot on the server (MoveService and CombatService's "As" moves).
--
-- REBUILT 2026-11-05 from the TestBot settings and the code that called it, after the original was
-- deleted. Its behaviour follows what each setting describes, but it isn't the original file.
--
-- THE LINKS follow the vault's advice for a bot's mind (09 Gameplay Systems: "Behaviour Trees Utility AI and State
-- Machines for NPCs", "AI Difficulty Tuning"): a small state machine for what it is doing, with a gap in every
-- distance so it never flickers between two states and a least time in each, and a weighted pick for which move.
-- A reaction time before it answers anything it sees, and one dial (Normal, Sharp) that moves every number together.

local BotBrain = {}

export type Settings = {
	StopDistance: number,
	CloseInput: number,
	EdgeMargin: number,
	ReactionSeconds: number,
	PunchCooldown: number,
	WildSwingChance: number,
}

-- One links level (GameConfig.BotLinks.Normal or .Sharp). The first three are laid over the bot's own settings.
export type Links = {
	ReactionSeconds: number?,
	MisjudgeStuds: number?,
	WildSwingChance: number?,
	DashInPerSecond: number, -- chance, each second it spends in the dash-in gap, that it dashes in
	DashInFrom: number, -- the dash-in gap, in flat studs to its target
	DashInTo: number,
	DashPunchShare: number, -- of the dashes in that would end in reach, the share that are the dash punch
	UppercutChance: number, -- chance a punch is turned into the uppercut (standing, close) ...
	UppercutLastChance: number, -- ... and on the string's last hit
	ConfirmString: number, -- weights for what a landed punch's opening is used for
	ConfirmDash: number,
	ConfirmJump: number,
	ConfirmWait: number,
	EdgeDashChance: number, -- landing near the edge after a launch: chance of a dash back toward the middle
	HoldSeconds: number, -- least time in Approach or Pressure
	Gap: number, -- share of the reach added before Pressure gives way to Approach
}

export type Shape = {
	semiX: number,
	semiZ: number,
	obstacles: { { x: number, z: number, r: number } }?,
}

-- What the bot knows at one moment of thought. Everything here is measured by the server (DummyService).
export type Facts = {
	now: number,
	distance: number?, -- flat studs to where it sees its target; nil with no target
	reach: number, -- its punch's reach, as it judges it
	dashReach: number, -- flat studs a dash would carry it from here
	dashSafe: boolean, -- a dash toward the target ends inside the ring (BotBrain.landsInside)
	grounded: boolean,
	dashReady: boolean,
	jumpReady: boolean,
	landedAt: number?, -- its last punch landed then (nil after a miss)
	justLanded: boolean, -- it touched down this moment after being launched
	nearEdge: boolean,
}

-- What it keeps between moments.
export type Mind = {
	mode: string, -- "Approach", "Pressure", "Confirm" or "Recover"
	since: number,
	confirmed: number?, -- the landing whose opening it already used
	lastUpgrade: string?, -- the last punch's upgrade ("uppercut"), so it never throws two in a row
}

local AVOID_CLEARANCE = 6 -- studs past an obstacle's side where a bot starts to go round it

-- Turns a run direction round any obstacle close ahead: away from its centre, toward whichever side the
-- run already leans, more the closer it is. A target past the obstacle is still reached, the long way.
local function avoid(
	shape: Shape?,
	x: number,
	z: number,
	dirX: number,
	dirZ: number
): (number, number)
	local list = shape and shape.obstacles
	if not list then
		return dirX, dirZ
	end
	for _, o in list do
		local ox, oz = o.x - x, o.z - z
		local d = math.sqrt(ox * ox + oz * oz)
		local reach = o.r + AVOID_CLEARANCE
		if d > 0.001 and d < reach + 2 then
			local toX, toZ = ox / d, oz / d
			local ahead = dirX * toX + dirZ * toZ
			if ahead > 0.2 then
				-- the tangent on the side the run already leans to
				local tx, tz = -toZ, toX
				if tx * dirX + tz * dirZ < 0 then
					tx, tz = -tx, -tz
				end
				local w = math.clamp((reach + 2 - d) / AVOID_CLEARANCE, 0, 1) * ahead
				local nx, nz = dirX * (1 - w) + tx * w, dirZ * (1 - w) + tz * w
				local len = math.sqrt(nx * nx + nz * nz)
				if len > 0.001 then
					dirX, dirZ = nx / len, nz / len
				end
			end
		end
	end
	return dirX, dirZ
end

--- Is this spot (relative to the arena's centre) within `margin` studs of the edge? And the edge's outward
--- direction there. `shape` is the oval (its edge measured along the normal, near enough); without one, the circle.
function BotBrain.nearEdge(
	margin: number,
	radius: number,
	x: number,
	z: number,
	shape: Shape?
): (boolean, number, number)
	if shape then
		local a, b = shape.semiX, shape.semiZ
		local f = math.sqrt((x / a) ^ 2 + (z / b) ^ 2)
		local gx, gz = x / (a * a), z / (b * b)
		local g = math.sqrt(gx * gx + gz * gz)
		if f > 0.001 and g > 0 then
			-- (1 - f) over the gradient of f (g / f): studs in from the edge along the normal
			local inFromEdge = (1 - f) * f / g
			return inFromEdge < margin, gx / g, gz / g
		end
		return false, 0, 0
	end
	local fromCentre = math.sqrt(x * x + z * z)
	if fromCentre > radius - margin and fromCentre > 0.001 then
		return true, x / fromCentre, z / fromCentre
	end
	return false, 0, 0
end

--- The stick, as a world direction of length 0 to 1. Positions are relative to the arena's centre.
--- It runs at the target, eases off when close, and won't keep running out past `EdgeMargin` from the
--- edge, even mid-chase. With no target it stands, unless it's near the edge, when it heads back in.
--- `shape` (optional) is an oval arena and its obstacles: the edge is the oval's (2026-11-10: Gnomon is an
--- oval, the old circle cut its long ends short), and the run bends round obstacles instead of into them.
function BotBrain.steer(
	cfg: Settings,
	radius: number,
	x: number,
	z: number,
	targetX: number?,
	targetZ: number?,
	shape: Shape?
): (number, number)
	local nearEdge, outX, outZ = BotBrain.nearEdge(cfg.EdgeMargin, radius, x, z, shape)
	if not targetX or not targetZ then
		if nearEdge then
			return avoid(shape, x, z, -outX, -outZ)
		end
		return 0, 0
	end
	local dx, dz = targetX - x, targetZ - z
	local distance = math.sqrt(dx * dx + dz * dz)
	if distance < 0.001 then
		return 0, 0
	end
	local dirX, dirZ = dx / distance, dz / distance
	if nearEdge and dirX * outX + dirZ * outZ > 0 then
		return avoid(shape, x, z, -outX, -outZ)
	end
	local amount = if distance <= cfg.StopDistance then cfg.CloseInput else 1
	if distance > cfg.StopDistance then
		dirX, dirZ = avoid(shape, x, z, dirX, dirZ)
	end
	return dirX * amount, dirZ * amount
end

--- Press punch now? Only once the target has been noticed for the reaction time, and the bot's own
--- cooldown has passed.
function BotBrain.shouldPunch(
	cfg: Settings,
	now: number,
	reachSince: number?,
	lastPunch: number?
): boolean
	if not reachSince or now - reachSince < cfg.ReactionSeconds then
		return false
	end
	return lastPunch == nil or now - lastPunch >= cfg.PunchCooldown
end

--- The punch settings the bot believes this swing has: its reach overestimated by up to `misjudge`
--- studs, so it sometimes swings too early. `roll` is a random 0 to 1. The real swing uses the real rules.
function BotBrain.judgedPunch(punch: any, misjudge: number, roll: number): any
	local judged = table.clone(punch)
	judged.Range = punch.Range + misjudge * math.clamp(roll, 0, 1)
	return judged
end

--- Does this swing go wide and hit nobody? `roll` is a random 0 to 1.
function BotBrain.isWildSwing(cfg: Settings, roll: number): boolean
	return roll < cfg.WildSwingChance
end

-- THE LINKS ------------------------------------------------------------------------------------------------------

--- The links level a bot plays at (`name`, "Normal" or "Sharp", from `levels` = GameConfig.BotLinks), or nil for
--- Plain: no links at all, today's bot.
function BotBrain.level(levels: any, name: any): Links?
	if type(levels) ~= "table" or type(name) ~= "string" then
		return nil
	end
	local found = levels[name]
	return if type(found) == "table" then found :: Links else nil
end

--- The bot's settings with its level's reaction time, reach guessing and wild swings laid over them (the one dial:
--- they move together with the links). Plain (nil) leaves them as they are.
function BotBrain.withLinks(cfg: any, links: Links?): any
	if not links then
		return cfg
	end
	local merged = table.clone(cfg)
	merged.ReactionSeconds = links.ReactionSeconds or cfg.ReactionSeconds
	merged.MisjudgeStuds = links.MisjudgeStuds or cfg.MisjudgeStuds
	merged.WildSwingChance = links.WildSwingChance or cfg.WildSwingChance
	return merged
end

--- A chance per second, as the chance in a moment `dt` seconds long (so how often the bot thinks changes nothing).
function BotBrain.chanceIn(perSecond: number, dt: number): number
	if perSecond ~= perSecond or dt ~= dt or dt <= 0 then
		return 0
	end
	local p = math.clamp(perSecond, 0, 1)
	if p >= 1 then
		return 1
	end
	return 1 - (1 - p) ^ dt
end

--- Does a run of `length` studs from (x, z) along (dirX, dirZ) end at least `margin` studs inside the ring? Positions
--- are relative to the arena's centre. A dash that would carry the bot out is never taken.
function BotBrain.landsInside(
	margin: number,
	radius: number,
	x: number,
	z: number,
	dirX: number,
	dirZ: number,
	length: number,
	shape: Shape?
): boolean
	local ex, ez = x + dirX * length, z + dirZ * length
	if shape then
		local f = math.sqrt((ex / shape.semiX) ^ 2 + (ez / shape.semiZ) ^ 2)
		if f >= 1 then
			return false
		end
	elseif math.sqrt(ex * ex + ez * ez) >= radius then
		return false
	end
	local close = BotBrain.nearEdge(margin, radius, ex, ez, shape)
	return not close
end

--- A new mind, approaching.
function BotBrain.newMind(now: number): Mind
	return { mode = "Approach", since = now }
end

-- Weighted pick: `options` is a list of { name, weight }; `roll` 0 to 1. Nil when every weight is 0.
local function pick(options: { { any } }, roll: number): string?
	local total = 0
	for _, option in options do
		total += math.max(option[2] :: number, 0)
	end
	if total <= 0 then
		return nil
	end
	local at = math.clamp(roll, 0, 0.999999) * total
	for _, option in options do
		local weight = math.max(option[2] :: number, 0)
		if at < weight then
			return option[1] :: string
		end
		at -= weight
	end
	return nil
end
BotBrain.pick = pick

--- Which state the bot is in now. Confirm and Recover are moments (a landed punch, a landing near the edge); Approach
--- and Pressure follow the distance, with the gap and the least time so it never flickers between them.
function BotBrain.mode(links: Links, mind: Mind, facts: Facts, reaction: number): string
	local now = facts.now
	if
		facts.landedAt
		and mind.confirmed ~= facts.landedAt
		and now - facts.landedAt <= reaction + 1
	then
		return "Confirm"
	end
	if facts.justLanded and facts.nearEdge then
		return "Recover"
	end
	local distance = facts.distance
	local settled = now - mind.since >= links.HoldSeconds
	local wasClose = mind.mode == "Pressure"
	if distance == nil then
		return "Approach"
	end
	if wasClose then
		if distance > facts.reach * (1 + links.Gap) and settled then
			return "Approach"
		end
		return "Pressure"
	end
	if distance <= facts.reach and (settled or mind.mode ~= "Approach") then
		return "Pressure"
	end
	return "Approach"
end

--- One moment of thought, `dt` seconds after the last. Returns the move to make (nil for none) and the mind after
--- it. Moves: "dash" (toward the target), "dashPunch", "jump", "string" (the punch gap is waived: the next punch
--- goes as soon as it may) and "edgeDash" (toward the middle). `roll` gives a random 0 to 1 each call.
function BotBrain.think(
	links: Links,
	mind: Mind,
	facts: Facts,
	dt: number,
	reaction: number,
	roll: () -> number
): (string?, Mind)
	local now = facts.now
	local mode = BotBrain.mode(links, mind, facts, reaction)
	local after: Mind = if mode == mind.mode
		then table.clone(mind)
		else {
			mode = mode,
			since = now,
			confirmed = mind.confirmed,
			lastUpgrade = mind.lastUpgrade,
		}

	if mode == "Confirm" then
		local landedAt = facts.landedAt :: number
		-- It has to see the hit land first: nothing before its reaction time.
		if now - landedAt < reaction then
			return nil, after
		end
		after.confirmed = landedAt
		after.mode, after.since = "Pressure", now
		local far = facts.distance ~= nil and facts.distance > facts.reach
		local choice = pick({
			{ "string", links.ConfirmString },
			{ "dash", if far and facts.dashReady and facts.dashSafe then links.ConfirmDash else 0 },
			{ "jump", if facts.jumpReady and facts.grounded then links.ConfirmJump else 0 },
			{ "wait", links.ConfirmWait },
		}, roll())
		if choice == "wait" then
			return nil, after
		end
		if choice == "dash" then
			after.mode = "Approach"
		end
		return choice, after
	end

	if mode == "Recover" then
		after.mode, after.since = "Approach", now
		if facts.dashReady and facts.grounded and roll() < links.EdgeDashChance then
			return "edgeDash", after
		end
		return nil, after
	end

	if mode == "Approach" then
		local distance = facts.distance
		if
			distance
			and facts.grounded
			and facts.dashReady
			and facts.dashSafe
			and distance >= links.DashInFrom
			and distance <= links.DashInTo
			and roll() < BotBrain.chanceIn(links.DashInPerSecond, dt)
		then
			if distance <= facts.dashReach + facts.reach and roll() < links.DashPunchShare then
				return "dashPunch", after
			end
			return "dash", after
		end
	end
	return nil, after
end

--- About to punch: is it turned into the uppercut? Only standing still on the floor, close, with the uppercut ready,
--- and never two in a row. `lastHit` is the string's last hit (a better chance there). `roll` is a random 0 to 1.
function BotBrain.upgrade(
	links: Links,
	mind: Mind,
	standing: boolean,
	grounded: boolean,
	ready: boolean,
	lastHit: boolean,
	roll: number
): string?
	if not standing or not grounded or not ready or mind.lastUpgrade == "uppercut" then
		return nil
	end
	local chance = if lastHit then links.UppercutLastChance else links.UppercutChance
	return if roll < chance then "uppercut" else nil
end

return BotBrain
