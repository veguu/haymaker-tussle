--!strict
-- AbilityKit - the rules for ability kits, pure (no Roblox APIs), on the catalogue in
-- Config/Abilities, passed in as `book`. What a saved profile may hold, buying, equipping, and which
-- skill a slot gives. The server is the only one that changes a profile; the client uses the same
-- rules to draw the menu (what's affordable, what's equipped).

local AbilityKit = {}

export type Skill = { id: string, name: string, blurb: string, built: boolean }
export type Kit = {
	id: string,
	name: string,
	blurb: string,
	price: number,
	mobility: Skill,
	attack: Skill,
}
export type Book = {
	DefaultKit: string,
	StarterCoins: number,
	Order: { string },
	Kits: { [string]: Kit },
}

-- What is saved per player. `version` is the schema, for later migrations.
export type Profile = {
	version: number,
	coins: number,
	owned: { [string]: boolean },
	equipped: string,
	-- the last one-time class reset this profile has been through (Config/Abilities.ClassReset.Version); 0 = none
	reset: number,
	-- the daily quest board (Core/Quests.Board), or nil before the first one is dealt. Kept as it came here;
	-- QuestService checks it with Quests.sanitize when it reads it.
	quests: any?,
	-- What this player had of kits that are not active now (archived ones): which they owned, and the one
	-- they wore. Never played from, never lost: a kit that is restored comes back owned from here.
	archived: Archived?,
	-- the Settings switches this player turned off, or nil for none. Kept as it came here; PlayerDataService checks
	-- it with PlayerSettings.sanitize when it reads it.
	off: { [string]: boolean }?,
	-- round 2 (design/ui-style-plan-round2.md): the codes this player redeemed (Core/Codes.sanitize checks it), the
	-- Robux purchases already granted (PurchaseId -> true, ShopService checks it) and the emotes owned and equipped
	-- (Core/Emotes checks it). Each kept as it came here, checked by its owner when read.
	codes: any?,
	receipts: any?,
	emotes: any?,
}
export type Archived = { owned: { [string]: boolean }, equipped: string? }

local MAX_ARCHIVED = 64 -- kit ids kept from old saves, at most
local MAX_ID_LENGTH = 40

-- An id from a save that could be a kit's: a short plain string.
local function plainId(value: any): boolean
	return typeof(value) == "string" and #value > 0 and #value <= MAX_ID_LENGTH
end

AbilityKit.VERSION = 1
AbilityKit.MAX_COINS = 1e9 -- far past anything earned; keeps a broken save from growing without end

local function isFinite(n: number): boolean
	return n == n and n ~= math.huge and n ~= -math.huge
end

--- A brand new player's profile: the starter kit, owned and equipped, and the starter Coins.
function AbilityKit.newProfile(book: Book): Profile
	return {
		version = AbilityKit.VERSION,
		coins = book.StarterCoins,
		owned = AbilityKit.freeKits(book),
		equipped = book.DefaultKit,
		reset = 0,
	}
end

--- The kits everyone has: the starter, and every kit that costs nothing.
function AbilityKit.freeKits(book: Book): { [string]: boolean }
	local owned: { [string]: boolean } = { [book.DefaultKit] = true }
	for kitId, kit in book.Kits do
		if kit.price == 0 then
			owned[kitId] = true
		end
	end
	return owned
end

--- A kit in the catalogue by id, or nil.
function AbilityKit.kit(book: Book, kitId: any): Kit?
	if typeof(kitId) ~= "string" then
		return nil
	end
	return book.Kits[kitId]
end

--- Whatever came out of storage, made into a valid profile: unknown kits dropped, the starter kit
--- always owned, the equipped kit owned and real, Coins a whole number from 0 to MAX_COINS. Anything
--- that isn't a table at all is a new profile.
function AbilityKit.sanitize(book: Book, raw: any): Profile
	if typeof(raw) ~= "table" then
		return AbilityKit.newProfile(book)
	end
	local coins = if typeof(raw.coins) == "number" and isFinite(raw.coins) then raw.coins else 0
	coins = math.clamp(math.floor(coins), 0, AbilityKit.MAX_COINS)
	local owned: { [string]: boolean } = AbilityKit.freeKits(book)
	-- Kits the save names that are not active now are KEPT, apart (`archived`), never dropped: an archived
	-- kit that is restored comes back owned. Both the save's own list and what was archived before are read.
	local keptOwned: { [string]: boolean } = {}
	local kept = 0
	local before = if typeof(raw.archived) == "table" then raw.archived else nil
	for _, list in { raw.owned, before and before.owned } do
		if typeof(list) == "table" then
			for kitId, has in list do
				if has ~= true or not plainId(kitId) then
					continue
				end
				if AbilityKit.kit(book, kitId) then
					owned[kitId] = true
				elseif not keptOwned[kitId] and kept < MAX_ARCHIVED then
					keptOwned[kitId] = true
					kept += 1
				end
			end
		end
	end
	-- The kit worn: an active one they own; else the default, and what they wore is remembered.
	local keptEquipped: string? = if before and plainId(before.equipped)
		then before.equipped
		else nil
	local equipped = book.DefaultKit
	if typeof(raw.equipped) == "string" and owned[raw.equipped] then
		equipped = raw.equipped
	elseif plainId(raw.equipped) and not AbilityKit.kit(book, raw.equipped) then
		keptEquipped = raw.equipped
	end
	if keptEquipped and AbilityKit.kit(book, keptEquipped) then
		-- The kit they wore is active again: nothing left to remember.
		keptEquipped = nil
	end
	local archived: Archived? = if kept > 0 or keptEquipped
		then { owned = keptOwned, equipped = keptEquipped }
		else nil
	local reset = if typeof(raw.reset) == "number"
			and isFinite(raw.reset)
			and raw.reset >= 0
		then math.floor(raw.reset)
		else 0
	return {
		version = AbilityKit.VERSION,
		coins = coins,
		owned = owned,
		equipped = equipped,
		reset = reset,
		quests = if typeof(raw.quests) == "table" then raw.quests else nil,
		archived = archived,
		off = if typeof(raw.off) == "table" then raw.off else nil,
		codes = if typeof(raw.codes) == "table" then raw.codes else nil,
		receipts = if typeof(raw.receipts) == "table" then raw.receipts else nil,
		emotes = if typeof(raw.emotes) == "table" then raw.emotes else nil,
	}
end

local function copy(profile: Profile): Profile
	return {
		version = profile.version,
		coins = profile.coins,
		owned = table.clone(profile.owned),
		equipped = profile.equipped,
		reset = profile.reset,
		quests = profile.quests,
		archived = profile.archived,
		off = profile.off,
		codes = profile.codes,
		receipts = profile.receipts,
		emotes = profile.emotes,
	}
end

--- The profile with one of round 2's saved fields (`field`: "codes", "receipts" or "emotes") set to `value` and
--- `coins` more Coins (may be negative, for a purchase), in ONE change, so what was paid and what was got are saved
--- together. Nil if the Coins would go below zero. The old profile is never changed.
function AbilityKit.withSaved(profile: Profile, field: string, value: any, coins: number): Profile?
	assert(field == "codes" or field == "receipts" or field == "emotes", "unknown saved field")
	if typeof(coins) ~= "number" or coins ~= coins or coins % 1 ~= 0 then
		return nil
	end
	local total = profile.coins + coins
	if total < 0 then
		return nil
	end
	local nextProfile = copy(profile);
	(nextProfile :: any)[field] = value
	nextProfile.coins = math.min(total, AbilityKit.MAX_COINS)
	return nextProfile
end

--- The profile with a new quest board (`board` is a Core/Quests board, already checked) and `coins` more Coins,
--- in ONE change, so a claimed quest and its pay are saved together. The old profile is never changed.
function AbilityKit.withQuests(profile: Profile, board: any, coins: any): Profile
	local nextProfile = copy(profile)
	nextProfile.quests = board
	if typeof(coins) == "number" and coins == coins and coins > 0 then
		nextProfile.coins = math.min(
			profile.coins + math.floor(math.min(coins, AbilityKit.MAX_COINS)),
			AbilityKit.MAX_COINS
		)
	end
	return nextProfile
end

--- A ONE-TIME CLASS RESET (`reset`: { Version, Keep }, Config/Abilities.ClassReset): a profile that has not
--- been through this version yet keeps the starter kit and whichever of the `Keep` kits it owns, loses every
--- other kit, and gets back the Coins each lost kit costs today. The equipped kit falls back to the starter
--- if it was lost. Returns the new profile, or nil when there is nothing to do: already reset to this
--- version, or `reset` is malformed or switched off (Version 0). The old profile is never changed.
function AbilityKit.classReset(book: Book, profile: Profile, reset: any): Profile?
	if typeof(reset) ~= "table" or typeof(reset.Version) ~= "number" or reset.Version < 1 then
		return nil
	end
	if profile.reset >= reset.Version then
		return nil
	end
	local keep: { [string]: boolean } = { [book.DefaultKit] = true }
	if typeof(reset.Keep) == "table" then
		for _, kitId in reset.Keep do
			if typeof(kitId) == "string" then
				keep[kitId] = true
			end
		end
	end
	local nextProfile = copy(profile)
	local refund = 0
	for kitId in profile.owned do
		if not keep[kitId] then
			nextProfile.owned[kitId] = nil
			local kit = book.Kits[kitId]
			refund += if kit then math.max(kit.price, 0) else 0
		end
	end
	nextProfile.coins = math.min(profile.coins + refund, AbilityKit.MAX_COINS)
	if not nextProfile.owned[nextProfile.equipped] then
		nextProfile.equipped = book.DefaultKit
	end
	nextProfile.reset = math.floor(reset.Version)
	return nextProfile
end

--- Why a kit can't be bought, or "ok": "unknown" (no such kit), "owned", or "coins" (not enough).
function AbilityKit.canBuy(book: Book, profile: Profile, kitId: any): string
	local kit = AbilityKit.kit(book, kitId)
	if not kit then
		return "unknown"
	elseif profile.owned[kit.id] then
		return "owned"
	elseif profile.coins < kit.price then
		return "coins"
	end
	return "ok"
end

--- Buys a kit: a new profile with it owned and its price taken, and "ok"; or nil and why not
--- (see canBuy). The old profile is never changed. Buying doesn't equip it.
function AbilityKit.buy(book: Book, profile: Profile, kitId: any): (Profile?, string)
	local why = AbilityKit.canBuy(book, profile, kitId)
	if why ~= "ok" then
		return nil, why
	end
	local kit = book.Kits[kitId]
	local nextProfile = copy(profile)
	nextProfile.coins -= kit.price
	nextProfile.owned[kit.id] = true
	return nextProfile, "ok"
end

--- Coins earned: a new profile with `amount` more (whole Coins, up to MAX_COINS), or nil when there's
--- nothing to add (zero, negative, not a number). The old profile is never changed.
function AbilityKit.addCoins(profile: Profile, amount: any): Profile?
	if typeof(amount) ~= "number" or amount ~= amount or amount < 1 then
		return nil
	end
	local nextProfile = copy(profile)
	nextProfile.coins = math.min(
		profile.coins + math.floor(math.min(amount, AbilityKit.MAX_COINS)),
		AbilityKit.MAX_COINS
	)
	return nextProfile
end

--- A test balance: a new profile with its Coins raised to `amount` (whole Coins, up to MAX_COINS), or
--- nil when it already has that many or `amount` isn't a real number. It never lowers them. The old
--- profile is never changed.
function AbilityKit.topUp(profile: Profile, amount: any): Profile?
	if typeof(amount) ~= "number" or not isFinite(amount) then
		return nil
	end
	local target = math.min(math.floor(amount), AbilityKit.MAX_COINS)
	if profile.coins >= target then
		return nil
	end
	local nextProfile = copy(profile)
	nextProfile.coins = target
	return nextProfile
end

--- Is this user id on a test balance's list (`grant`: { Amount, UserIds })? False for anything
--- malformed.
function AbilityKit.onTestList(grant: any, userId: any): boolean
	if
		typeof(grant) ~= "table"
		or typeof(grant.UserIds) ~= "table"
		or typeof(userId) ~= "number"
	then
		return false
	end
	return table.find(grant.UserIds, userId) ~= nil
end

--- Equips an owned kit: a new profile and "ok"; or nil and "unknown", "notOwned" or "equipped".
function AbilityKit.equip(book: Book, profile: Profile, kitId: any): (Profile?, string)
	local kit = AbilityKit.kit(book, kitId)
	if not kit then
		return nil, "unknown"
	elseif not profile.owned[kit.id] then
		return nil, "notOwned"
	elseif profile.equipped == kit.id then
		return nil, "equipped"
	end
	local nextProfile = copy(profile)
	nextProfile.equipped = kit.id
	return nextProfile, "ok"
end

--- The skill a slot gives with this kit equipped. An unknown kit gives the starter kit's.
function AbilityKit.skill(book: Book, kitId: any, slot: string): Skill
	local kit = AbilityKit.kit(book, kitId) or book.Kits[book.DefaultKit]
	return if slot == "mobility" then kit.mobility else kit.attack
end

--- The owned kits as one string, in catalogue order ("Base,Tempest"), for a player attribute.
function AbilityKit.encodeOwned(book: Book, owned: { [string]: boolean }): string
	local list = {}
	for _, kitId in book.Order do
		if owned[kitId] then
			table.insert(list, kitId)
		end
	end
	return table.concat(list, ",")
end

--- Reads encodeOwned's string back. Unknown names are left out.
function AbilityKit.decodeOwned(book: Book, text: any): { [string]: boolean }
	local owned: { [string]: boolean } = {}
	if typeof(text) ~= "string" then
		return owned
	end
	for kitId in string.gmatch(text, "[^,]+") do
		if book.Kits[kitId] then
			owned[kitId] = true
		end
	end
	return owned
end

--- Problems with the catalogue itself, as text (empty when it's sound): the starter kit missing or
--- not free, a kit in Order that doesn't exist or one missing from it, ids that don't match their key,
--- a skill id used twice, a bad price.
function AbilityKit.problems(book: Book): { string }
	local found = {}
	local starter = book.Kits[book.DefaultKit]
	if not starter then
		table.insert(found, `DefaultKit {book.DefaultKit} is not a kit`)
	elseif starter.price ~= 0 then
		table.insert(found, "the starter kit must be free")
	end
	local listed = {}
	for _, kitId in book.Order do
		if not book.Kits[kitId] then
			table.insert(found, `Order lists {kitId}, which is not a kit`)
		end
		listed[kitId] = true
	end
	local skillIds = {}
	for kitId, kit in book.Kits do
		if not listed[kitId] then
			table.insert(found, `{kitId} is missing from Order`)
		end
		if kit.id ~= kitId then
			table.insert(found, `{kitId} has id {kit.id}`)
		end
		if typeof(kit.price) ~= "number" or kit.price < 0 or kit.price ~= math.floor(kit.price) then
			table.insert(found, `{kitId} has a bad price`)
		end
		for _, skill in { kit.mobility, kit.attack } do
			if skillIds[skill.id] then
				table.insert(
					found,
					`skill id {skill.id} is used by {skillIds[skill.id]} and {kitId}`
				)
			end
			skillIds[skill.id] = kitId
		end
	end
	return found
end

return AbilityKit
