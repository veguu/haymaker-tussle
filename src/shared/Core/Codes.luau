--!strict
-- Codes - the rules for redeeming a typed code (design/ui-style-plan-round2.md section 6; method from the vault's
-- "24 Worked Builds/Codes Redemption System End to End"). Pure Luau, no instances: CodesService asks these and
-- saves the answer in the player's profile.
--
-- WHY THESE RULES: players type on phones, so case and spaces never matter ("welcome " = "WELCOME"); the code list
-- lives only on the server, so a wrong code says nothing about the real ones; each code pays a player once, and
-- the "used" mark and the Coins are saved in ONE profile change, so a double press pays once.

local Codes = {}

Codes.MAX_LENGTH = 20
Codes.MAX_REWARD = 100000 -- a typo in the list can never print a fortune
Codes.MAX_KEPT = 200 -- redeemed codes remembered per profile, at most

export type Def = {
	code: string, -- uppercase letters and digits
	coins: number,
	expiresAt: number?, -- unix seconds (UTC); nil = never
}

export type Answer = "ok" | "unknown" | "used" | "expired" | "bad"

--- The code as it is compared: spaces gone, uppercase, letters and digits only, at most MAX_LENGTH. Nil for
--- anything that cannot be a code (not a string, empty, too long, other characters).
function Codes.normalise(raw: any): string?
	if typeof(raw) ~= "string" or #raw > Codes.MAX_LENGTH * 4 then
		return nil
	end
	local code = string.upper((string.gsub(raw, "%s", "")))
	if code == "" or #code > Codes.MAX_LENGTH or string.find(code, "[^%w]") then
		return nil
	end
	return code
end

--- The server's list, checked: each entry's code normalised, the reward a whole number in range, an expiry a
--- number. Bad entries are dropped and named in `problems`.
function Codes.book(list: { any }): ({ [string]: Def }, { string })
	local out: { [string]: Def } = {}
	local problems = {}
	for index, entry in list do
		local code = if typeof(entry) == "table" then Codes.normalise(entry.code) else nil
		local coins = if typeof(entry) == "table" then entry.coins else nil
		if not code then
			table.insert(problems, `entry {index}: not a code`)
		elseif out[code] then
			table.insert(problems, `{code}: listed twice`)
		elseif
			typeof(coins) ~= "number"
			or coins ~= coins
			or coins <= 0
			or coins > Codes.MAX_REWARD
			or coins % 1 ~= 0
		then
			table.insert(problems, `{code}: reward must be 1 to {Codes.MAX_REWARD} whole Coins`)
		elseif entry.expiresAt ~= nil and typeof(entry.expiresAt) ~= "number" then
			table.insert(problems, `{code}: expiresAt must be unix seconds`)
		else
			out[code] = { code = code, coins = coins, expiresAt = entry.expiresAt }
		end
	end
	return out, problems
end

--- The redeemed list kept in a profile, checked: a set of plain codes, at most MAX_KEPT.
function Codes.sanitize(raw: any): { [string]: boolean }
	local out: { [string]: boolean } = {}
	if typeof(raw) ~= "table" then
		return out
	end
	local n = 0
	for code, used in raw do
		if used == true and Codes.normalise(code) == code and n < Codes.MAX_KEPT then
			out[code] = true
			n += 1
		end
	end
	return out
end

--- What happens when `raw` is typed by a player who has `redeemed` these codes, at `now` (unix seconds, UTC).
--- On "ok" also hands back the Coins and the new redeemed set (the old one is never changed).
function Codes.redeem(
	book: { [string]: Def },
	redeemed: { [string]: boolean },
	raw: any,
	now: number
): (Answer, number, { [string]: boolean }?)
	local code = Codes.normalise(raw)
	if not code then
		return "bad", 0, nil
	end
	local def = book[code]
	if not def then
		return "unknown", 0, nil
	end
	if redeemed[code] then
		return "used", 0, nil
	end
	if def.expiresAt and now >= def.expiresAt then
		return "expired", 0, nil
	end
	local nextSet = table.clone(redeemed)
	nextSet[code] = true
	return "ok", def.coins, nextSet
end

--- The line the player sees for an answer.
function Codes.words(answer: Answer, coins: number): string
	if answer == "ok" then
		return `+{coins} Coins!`
	elseif answer == "used" then
		return "You already used that code"
	elseif answer == "expired" then
		return "That code has run out"
	elseif answer == "bad" then
		return "Codes are letters and numbers only"
	end
	return "That code isn't real"
end

return Codes
