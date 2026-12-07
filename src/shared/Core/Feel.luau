--!strict
-- Feel - the admin panel's Feel tab as plain rules, with no Roblox instances (Config/Feel lists the numbers; the server
-- is AdminService, every client applies what it says in FeelController).
--
-- A SET is only what differs from the game's own numbers: { [path] = value }. As text it is what the owner copies into
-- chat and what the server sends everyone: `feel "name" Timing.Light.Startup=0.08 Dash.BurstBase=75`. An empty text is
-- the game's own numbers.

local Feel = {}

export type Set = { [string]: number }

local function finite(x: any): boolean
	return type(x) == "number" and x == x and x ~= math.huge and x ~= -math.huge
end

local function tidy(value: number): number
	return math.floor(value * 10000 + 0.5) / 10000
end

--- Every number the tab has, in order.
function Feel.items(cfg: any): { any }
	local list = {}
	for _, group in cfg.Groups do
		for _, item in group.items do
			table.insert(list, item)
		end
	end
	return list
end

--- A value as this item allows it: onto its step, inside its range. Nil if it isn't a real number.
function Feel.clamp(item: any, value: any): number?
	if not finite(value) then
		return nil
	end
	local inside = math.clamp(value, item.min, item.max)
	return tidy(math.clamp(math.floor(inside / item.step + 0.5) * item.step, item.min, item.max))
end

--- May this server's numbers be changed at all? They change for everyone in it, so never in a public one: a Studio
--- test, or a private server (one with an owner; `ownerId` is game.PrivateServerOwnerId).
function Feel.placeAllowed(isStudio: boolean, ownerId: any): boolean
	return isStudio == true or (finite(ownerId) and ownerId > 0)
end

--- Reads a set from text. Out-of-range values are brought inside; anything unknown or malformed refuses the whole
--- text. Returns the set and its name ("" for none), or nil and why not. `defaults` (Feel.read): a value equal to the
--- game's own is left out.
function Feel.parse(cfg: any, defaults: Set, text: any): (Set?, string)
	if type(text) ~= "string" then
		return nil, "not a set"
	end
	if #text > cfg.MaxText then
		return nil, "that text is too long"
	end
	local name, rest = string.match(text, '^%s*feel%s+"([%w _%-]*)"(.*)$')
	local body = rest or string.gsub(text, "^%s*feel%s", " ")
	local known: { [string]: any } = {}
	local follows: { [string]: boolean } = {}
	for _, item in Feel.items(cfg) do
		known[item.path] = item
		for _, also in item.also or {} do
			follows[also[1]] = true
		end
	end
	local set: Set = {}
	local seen: { [string]: boolean } = {}
	for word in string.gmatch(body, "%S+") do
		local path, number = string.match(word, "^([%w%.]+)=(%-?[%d%.]+)$")
		if not path then
			return nil, `can't read "{string.sub(word, 1, 40)}"`
		end
		if seen[path] then
			return nil, `{path} is there twice`
		end
		seen[path] = true
		local item = known[path]
		if not item and not follows[path] then
			return nil, `no slider called {path}`
		end
		if item then
			local value = Feel.clamp(item, tonumber(number))
			if value == nil then
				return nil, `{path} needs a number`
			end
			if value ~= tidy(defaults[path]) then
				set[path] = value
			end
		end
	end
	return set, name or ""
end

--- A set as text. With a `name` it is the full line to copy, with the numbers that move along written out too;
--- without one it is the short form the game uses, always the same text for the same set.
function Feel.format(cfg: any, set: Set, name: string?): string
	local words = {}
	for _, item in Feel.items(cfg) do
		local value = set[item.path]
		if value ~= nil then
			table.insert(words, `{item.path}={tidy(value)}`)
			if name then
				for _, also in item.also or {} do
					table.insert(words, `{also[1]}={tidy(value + also[2])}`)
				end
			end
		end
	end
	if name == nil then
		return table.concat(words, " ")
	end
	local clean = string.sub(string.gsub(name, "[^%w _%-]", ""), 1, 30)
	table.insert(words, 1, `feel "{clean}"`)
	return table.concat(words, " ")
end

--- A number's value where it lives in CombatConfig.
function Feel.get(combat: any, path: string): any
	local at = combat
	for part in string.gmatch(path, "[^%.]+") do
		at = if type(at) == "table" then at[part] else nil
	end
	return at
end

--- The game's own numbers (read once, before anything is changed).
function Feel.read(cfg: any, combat: any): Set
	local defaults: Set = {}
	for _, item in Feel.items(cfg) do
		defaults[item.path] = Feel.get(combat, item.path)
		for _, also in item.also or {} do
			defaults[also[1]] = Feel.get(combat, also[1])
		end
	end
	return defaults
end

-- Writes one number everywhere the running game reads it: CombatConfig itself, GameConfig (what Overrides and a
-- recovery are written over at boot), and the tables made from them at boot (CombatConfig.Copies).
local function write(combat: any, game: any, path: string, value: number)
	local parts = string.split(path, ".")
	local at = combat
	for i = 1, #parts - 1 do
		at = at[parts[i]]
	end
	at[parts[#parts]] = value
	if parts[1] == "Overrides" then
		game[parts[2]][parts[3]] = value
		if parts[2] == "Endlag" then
			-- (the endlag tables made from GameConfig.Endlag at boot read it too)
			for copy in combat.Copies.Endlag do
				copy[parts[3]] = value
			end
		end
	elseif parts[1] == "Movement" then
		for copy in combat.Copies.Movement do
			copy[parts[2]] = value
		end
	elseif parts[1] == "Timing" and (parts[3] == "Recovery" or parts[3] == "RecoveryMiss") then
		-- A recovery is the hit's endlag, and the miss's too unless the attack has its own RecoveryMiss.
		local name = combat.EndlagNames[parts[2]]
		local timing = combat.Timing[parts[2]]
		local tables = { game.Endlag }
		for copy in combat.Copies.Endlag do
			table.insert(tables, copy)
		end
		for _, endlag in tables do
			if parts[3] == "Recovery" then
				endlag[name .. "Hit"] = value
				endlag[name .. "Miss"] = timing.RecoveryMiss or value
			else
				endlag[name .. "Miss"] = value
			end
		end
	end
end

--- Makes the running game play by `set`: each number the set has, and the game's own for every other one.
function Feel.apply(cfg: any, combat: any, game: any, defaults: Set, set: Set)
	for _, item in Feel.items(cfg) do
		local value = set[item.path]
		write(combat, game, item.path, if value ~= nil then value else defaults[item.path])
		for _, also in item.also or {} do
			write(
				combat,
				game,
				also[1],
				if value ~= nil then tidy(value + also[2]) else defaults[also[1]]
			)
		end
	end
end

--- Does a four-hit combo still hold together at these numbers, for this class profile? "ok" or "escape" (they are free
--- before the last hit lands), and the seconds to spare before they get free.
function Feel.combo(cfg: any, combat: any, class: any): (string, number)
	local light, finisher = combat.Timing.Light, combat.Timing.Finisher
	local windup = class.ChainWindup or class.Windup
	local cooldown = class.ChainCooldown or class.Cooldown
	local last = light.Active
		+ light.Recovery * cooldown
		+ finisher.Startup * windup
		+ cfg.StringSlack
	local spare = combat.Punch.ChainHitstun * class.Hitstun - last
	return if spare < 0 then "escape" else "ok", spare
end

--- Which saved set is playing, from the text in force: "A", "B" or nil (neither).
function Feel.slotOf(text: string, a: string?, b: string?): string?
	return if a ~= nil and text == a then "A" elseif b ~= nil and text == b then "B" else nil
end

return Feel
