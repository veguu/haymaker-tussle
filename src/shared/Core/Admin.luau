--!strict
-- Admin - the owner's admin panel's rules as plain maths, with no Roblox instances (AdminService on the server and
-- AdminController on the client run them; Config/Admin holds the numbers):
--   allowed    who may have the panel at all (fails closed: a bad config, a missing id or a non-number is "no")
--   check      is a request well formed: a known command with exactly the one argument it takes, of the right
--              kind and range (no NaN, no infinity, no extra arguments)
--   rateOk     one request per player per RateSeconds
--   spots      a map's teleport spots: the centre, its four edges, a spawn, its landmarks and any marked spots
--   ring       points round an oval (the drawn ring-out line and spawn ring)
--   summary    a frame-time sample's median, 95th percentile and frames a second (the "measure" button)
--   walkSpeed  the speed a slider value asks for (0 hands it back to the game)

local Admin = {}

-- Every command the panel can send, and what it takes after its name:
--   "none"    nothing
--   "flag"    a boolean (on or off)
--   "count"   a whole number from 1 to MaxSpawn
--   "length"  whole seconds: 0 (no limit) or FightLimit.Min to FightLimit.Max
--   "text"    a Feel tab set as text, at most MaxText long (Core/Feel reads it and refuses anything it doesn't know)
--   "id"      a short id (a map id or a spot id): letters, digits, _ and -, 1 to 40 long
Admin.COMMANDS = {
	state = "none", -- send me the panel's state
	["round.start"] = "none",
	["round.stop"] = "none",
	["round.pause"] = "flag",
	["round.restart"] = "none",
	["round.next"] = "none",
	["round.length"] = "length",
	["npc.passive"] = "flag",
	["npc.freeze"] = "flag",
	["npc.fill"] = "flag",
	["npc.spawn"] = "count",
	["npc.clear"] = "none",
	["stagger.reset"] = "none",
	["map.switch"] = "id",
	["map.reload"] = "none",
	["map.lock"] = "flag",
	["self.guard"] = "flag",
	["self.ignore"] = "flag",
	["self.teleport"] = "id",
	["feel.set"] = "text",
} :: { [string]: string }

export type Spot = { id: string, name: string, x: number, y: number, z: number }

local function finite(x: any): boolean
	return type(x) == "number" and x == x and x ~= math.huge and x ~= -math.huge
end

--- May this player have the panel? Only with the panel enabled, then anyone in a Studio test (when StudioAnyone),
--- otherwise only a UserId on the list. Anything malformed is a no.
function Admin.allowed(cfg: any, userId: any, isStudio: boolean): boolean
	if type(cfg) ~= "table" or cfg.Enabled ~= true then
		return false
	end
	if isStudio == true and cfg.StudioAnyone == true then
		return true
	end
	if not finite(userId) or userId <= 0 or type(cfg.UserIds) ~= "table" then
		return false
	end
	return table.find(cfg.UserIds, userId) ~= nil
end

--- Is this a well-formed request? `count` is how many values came after the name (select("#", ...)).
--- Returns true and the clean argument (nil for "none"), or false and why.
function Admin.check(cfg: any, name: any, arg: any, count: number): (boolean, any)
	if type(name) ~= "string" then
		return false, "no command"
	end
	local kind = Admin.COMMANDS[name]
	if not kind then
		return false, "unknown command"
	end
	if kind == "none" then
		if count ~= 0 then
			return false, `{name} takes nothing`
		end
		return true, nil
	end
	if count ~= 1 then
		return false, `{name} takes one value`
	end
	if kind == "flag" then
		if type(arg) ~= "boolean" then
			return false, `{name} needs on or off`
		end
		return true, arg
	elseif kind == "count" then
		if not finite(arg) or arg % 1 ~= 0 or arg < 1 or arg > cfg.MaxSpawn then
			return false, `{name} needs 1 to {cfg.MaxSpawn}`
		end
		return true, arg
	elseif kind == "length" then
		local limit = cfg.FightLimit
		if
			not finite(arg)
			or arg % 1 ~= 0
			or (arg ~= 0 and (arg < limit.Min or arg > limit.Max))
		then
			return false, `{name} needs 0 or {limit.Min} to {limit.Max} seconds`
		end
		return true, arg
	elseif kind == "text" then
		if type(arg) ~= "string" or #arg > cfg.MaxText then
			return false, `{name} needs a text of at most {cfg.MaxText}`
		end
		return true, arg
	elseif kind == "id" then
		if
			type(arg) ~= "string"
			or #arg < 1
			or #arg > 40
			or not string.match(arg, "^[%w_%-]+$")
		then
			return false, `{name} needs an id`
		end
		return true, arg
	end
	return false, "unknown command"
end

--- One request per `every` seconds: was the last one (nil: none yet) long enough ago?
function Admin.rateOk(last: number?, now: number, every: number): boolean
	return last == nil or now - last >= every
end

--- A name as an id: lower case, anything but letters and digits a single "-", at most 30 long.
function Admin.slug(name: string): string
	local s = string.gsub(string.lower(name), "[^%w]+", "-")
	s = string.gsub(s, "^%-+", "")
	s = string.gsub(s, "%-+$", "")
	return string.sub(if s == "" then "spot" else s, 1, 30)
end

--- The teleport spots of a map, in studs from the arena's centre on its surface (+Y up, the lobby on +Z): the
--- centre, the four edges a few studs in from the drop, one spawn on the spawn oval, then `landmarks` (a
--- MapEnvironments landmarks list: name, x, y, z) and `marked` (spots read from the map's model: name, x, y, z).
--- `arena` is a Round.ArenaSettings. Ids are unique (a repeated name gets "-2", "-3").
function Admin.spots(arena: any, landmarks: { any }?, marked: { any }?): { Spot }
	local a = arena.SemiX or arena.StartRadius
	local b = arena.SemiZ or arena.StartRadius
	local spawnX = arena.SpawnSemiX or arena.SpawnRadius
	local inset = math.min(8, a / 4, b / 4)
	local list: { Spot } = {
		{ id = "centre", name = "Arena centre", x = 0, y = 0, z = 0 },
		{ id = "edge-east", name = "Edge, east (+X)", x = a - inset, y = 0, z = 0 },
		{ id = "edge-west", name = "Edge, west (-X)", x = -(a - inset), y = 0, z = 0 },
		{ id = "edge-far", name = "Edge, far side (-Z)", x = 0, y = 0, z = -(b - inset) },
		{ id = "edge-lobby", name = "Edge, lobby side (+Z)", x = 0, y = 0, z = b - inset },
		{ id = "spawn", name = "A spawn (east)", x = spawnX, y = 0, z = 0 },
	}
	local used: { [string]: boolean } = {}
	for _, s in list do
		used[s.id] = true
	end
	local function add(prefix: string, entry: any)
		if
			type(entry) ~= "table"
			or type(entry.name) ~= "string"
			or not finite(entry.x)
			or not finite(entry.z)
		then
			return
		end
		local base = prefix .. Admin.slug(entry.name)
		local id, n = base, 1
		while used[id] do
			n += 1
			id = `{base}-{n}`
		end
		used[id] = true
		table.insert(list, {
			id = id,
			name = entry.name,
			x = entry.x,
			y = if finite(entry.y) then entry.y else 0,
			z = entry.z,
		})
	end
	for _, entry in landmarks or {} do
		add("mark-", entry)
	end
	for _, entry in marked or {} do
		add("spot-", entry)
	end
	return list
end

--- `n` points evenly round an oval of semi-axes `a` (along X) and `b` (along Z) about (cx, cz), the first at angle
--- `turn` (radians, 0 = +X).
function Admin.ring(
	cx: number,
	cz: number,
	a: number,
	b: number,
	n: number,
	turn: number?
): { { x: number, z: number } }
	local points = {}
	local count = math.max(math.floor(n), 3)
	for i = 0, count - 1 do
		local angle = (turn or 0) + i / count * math.pi * 2
		table.insert(points, { x = cx + math.cos(angle) * a, z = cz + math.sin(angle) * b })
	end
	return points
end

--- The value at share `p` (0 to 1) of a list of numbers, by nearest rank on a sorted copy; nil when empty.
function Admin.percentile(list: { number }, p: number): number?
	if #list == 0 then
		return nil
	end
	local sorted = table.clone(list)
	table.sort(sorted)
	local rank = math.clamp(math.ceil(p * #sorted), 1, #sorted)
	return sorted[rank]
end

--- A frame sample (each frame's length in seconds) as the "measure" button reports it: how many frames, the median
--- and 95th percentile frame in milliseconds, and the frames a second the median means. Nil for an empty sample.
function Admin.summary(
	frames: { number }
): { frames: number, medianMs: number, p95Ms: number, fps: number }?
	local median = Admin.percentile(frames, 0.5)
	local p95 = Admin.percentile(frames, 0.95)
	if not median or not p95 or median <= 0 then
		return nil
	end
	return {
		frames = #frames,
		medianMs = median * 1000,
		p95Ms = p95 * 1000,
		fps = 1 / median,
	}
end

--- Seconds left on a countdown ending at `endsAt` (nil: no countdown), never below 0.
function Admin.left(endsAt: number?, now: number): number?
	if endsAt == nil then
		return nil
	end
	return math.max(endsAt - now, 0)
end

--- Seconds as m:ss ("-" for nil).
function Admin.clock(seconds: number?): string
	if seconds == nil then
		return "-"
	end
	local whole = math.max(math.ceil(seconds), 0)
	return string.format("%d:%02d", whole // 60, whole % 60)
end

--- The walk speed a slider value asks for: nil (the game's own) at 0 or below, otherwise clamped to the
--- config's range and its step.
function Admin.walkSpeed(cfg: any, value: number): number?
	if not finite(value) or value <= 0 then
		return nil
	end
	local w = cfg.WalkSpeed
	local stepped = math.floor(value / w.Step + 0.5) * w.Step
	return math.clamp(stepped, w.Min, w.Max)
end

return Admin
