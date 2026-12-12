--!strict
-- Emotes - owning, buying and equipping emotes, and which coin pack a receipt pays (design/ui-style-plan-round2.md
-- section 7). Pure Luau: ShopService asks these and saves the answer in the profile in ONE change with the Coins.
--
-- The saved shape (profile.emotes): { owned = { [id] = true }, equipped = { id, ... } } with at most MaxEquipped
-- equipped, each owned. The receipts set (profile.receipts): { [PurchaseId] = true }, kept short.

local Emotes = {}

Emotes.MAX_RECEIPTS = 100 -- purchase ids remembered per profile (the newest win; Roblox retries only recent ones)

export type Saved = { owned: { [string]: boolean }, equipped: { string } }
export type Def = { id: string, name: string, price: number, clip: string, music: number? }
export type Pack = { id: string, coins: number, robux: number, product: number, picture: string }
export type Settings = { Emotes: { Def }, Packs: { Pack }, MaxEquipped: number }

local function find(cfg: Settings, id: any): Def?
	if typeof(id) ~= "string" then
		return nil
	end
	for _, def in cfg.Emotes do
		if def.id == id then
			return def
		end
	end
	return nil
end
Emotes.find = find

--- The saved emotes, checked: owned ids that are sold; equipped ones owned, no repeats, at most MaxEquipped.
function Emotes.sanitize(cfg: Settings, raw: any): Saved
	local owned: { [string]: boolean } = {}
	local equipped: { string } = {}
	if typeof(raw) ~= "table" then
		return { owned = owned, equipped = equipped }
	end
	if typeof(raw.owned) == "table" then
		for id, has in raw.owned do
			if has == true and find(cfg, id) then
				owned[id] = true
			end
		end
	end
	if typeof(raw.equipped) == "table" then
		local seen = {}
		for _, id in raw.equipped do
			if owned[id] and not seen[id] and #equipped < cfg.MaxEquipped then
				seen[id] = true
				table.insert(equipped, id)
			end
		end
	end
	return { owned = owned, equipped = equipped }
end

local function clone(saved: Saved): Saved
	return { owned = table.clone(saved.owned), equipped = table.clone(saved.equipped) }
end

--- Buying emote `id` with `coins` to spend: "ok" with its price and the new saved emotes (it is also equipped
--- when there is room), else why not. The old saved table is never changed.
function Emotes.buy(cfg: Settings, saved: Saved, coins: number, id: any): (string, number, Saved?)
	local def = find(cfg, id)
	if not def then
		return "unknown", 0, nil
	elseif saved.owned[def.id] then
		return "owned", 0, nil
	elseif coins < def.price then
		return "poor", 0, nil
	end
	local nextSaved = clone(saved)
	nextSaved.owned[def.id] = true
	if #nextSaved.equipped < cfg.MaxEquipped then
		table.insert(nextSaved.equipped, def.id)
	end
	return "ok", def.price, nextSaved
end

--- Putting an owned emote on the wheel, or taking it off when it is on. Nil when nothing changes.
function Emotes.toggle(cfg: Settings, saved: Saved, id: any): Saved?
	local def = find(cfg, id)
	if not def or not saved.owned[def.id] then
		return nil
	end
	local nextSaved = clone(saved)
	local at = table.find(nextSaved.equipped, def.id)
	if at then
		table.remove(nextSaved.equipped, at)
	elseif #nextSaved.equipped < cfg.MaxEquipped then
		table.insert(nextSaved.equipped, def.id)
	else
		return nil
	end
	return nextSaved
end

--- Whether a player with these saved emotes may play `id` (owned and equipped).
function Emotes.canPlay(saved: Saved, id: any): boolean
	return typeof(id) == "string" and table.find(saved.equipped, id) ~= nil
end

--- The coin pack a developer product id pays, or nil (a product this game does not sell).
function Emotes.packFor(cfg: Settings, product: any): Pack?
	if typeof(product) ~= "number" or product <= 0 then
		return nil
	end
	for _, pack in cfg.Packs do
		if pack.product == product then
			return pack
		end
	end
	return nil
end

--- The saved receipts, checked: purchase id strings, at most MAX_RECEIPTS.
function Emotes.receipts(raw: any): { [string]: boolean }
	local out: { [string]: boolean } = {}
	if typeof(raw) ~= "table" then
		return out
	end
	local n = 0
	for id, done in raw do
		if done == true and typeof(id) == "string" and #id <= 64 and n < Emotes.MAX_RECEIPTS then
			out[id] = true
			n += 1
		end
	end
	return out
end

--- The receipts with `purchaseId` added; when full, one old id makes room (the newest always kept).
function Emotes.withReceipt(
	receipts: { [string]: boolean },
	purchaseId: string
): { [string]: boolean }
	local out = table.clone(receipts)
	local n = 0
	for _ in out do
		n += 1
	end
	if n >= Emotes.MAX_RECEIPTS then
		local old = next(out)
		if old then
			out[old] = nil
		end
	end
	out[purchaseId] = true
	return out
end

--- Mistakes in the shop settings, for a test.
function Emotes.problems(cfg: Settings): { string }
	local out = {}
	local seen = {}
	for _, def in cfg.Emotes do
		if seen[def.id] then
			table.insert(out, `{def.id}: listed twice`)
		end
		seen[def.id] = true
		if def.price <= 0 or def.price % 1 ~= 0 then
			table.insert(out, `{def.id}: price must be whole Coins`)
		end
	end
	local products = {}
	for _, pack in cfg.Packs do
		if pack.product ~= 0 and products[pack.product] then
			table.insert(out, `{pack.id}: product used twice`)
		end
		products[pack.product] = true
		if pack.coins <= 0 or pack.robux <= 0 then
			table.insert(out, `{pack.id}: coins and robux must be above 0`)
		end
	end
	return out
end

return Emotes
