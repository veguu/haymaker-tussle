--!strict
-- Emotes.spec - buying and equipping emotes, and which pack a receipt pays.

local ShopConfig = require("../src/shared/Config/Shop")
local Emotes = require("../src/shared/Core/Emotes")

local CFG: any = ShopConfig
local TEST: any = {
	Emotes = {
		{ id = "A", name = "A", price = 100, clip = "x" },
		{ id = "B", name = "B", price = 300, clip = "y" },
		{ id = "C", name = "C", price = 50, clip = "z" },
	},
	Packs = { { id = "p", coins = 500, robux = 49, product = 777, picture = "p" } },
	MaxEquipped = 2,
}

return {
	["the shop settings have no mistakes"] = function()
		local problems = Emotes.problems(CFG)
		assert(#problems == 0, table.concat(problems, "; "))
	end,
	["buying costs the price, once, and equips when there is room"] = function()
		local saved = Emotes.sanitize(TEST, nil)
		local answer, price, after = Emotes.buy(TEST, saved, 150, "A")
		assert(answer == "ok" and price == 100 and after)
		assert(after.owned.A and after.equipped[1] == "A")
		assert((Emotes.buy(TEST, after, 1000, "A")) == "owned")
		assert((Emotes.buy(TEST, after, 10, "B")) == "poor")
		assert((Emotes.buy(TEST, after, 1000, "Nope")) == "unknown")
		assert(saved.owned.A == nil) -- the old table is untouched
	end,
	["the wheel holds at most MaxEquipped owned emotes"] = function()
		local saved = { owned = { A = true, B = true, C = true }, equipped = { "A", "B" } }
		assert(Emotes.toggle(TEST, saved, "C") == nil) -- full
		local off = Emotes.toggle(TEST, saved, "A")
		assert(off and #off.equipped == 1)
		local on = Emotes.toggle(TEST, off :: any, "C")
		assert(on and table.find(on.equipped, "C"))
		assert(Emotes.toggle(TEST, { owned = {}, equipped = {} }, "A") == nil) -- not owned
	end,
	["only an equipped emote plays"] = function()
		local saved = { owned = { A = true, B = true }, equipped = { "A" } }
		assert(Emotes.canPlay(saved, "A"))
		assert(not Emotes.canPlay(saved, "B"))
		assert(not Emotes.canPlay(saved, 5))
	end,
	["a saved table is cleaned"] = function()
		local clean = Emotes.sanitize(TEST, {
			owned = { A = true, Gone = true, B = "yes" },
			equipped = { "A", "A", "B", "Gone" },
		})
		assert(clean.owned.A and not clean.owned.Gone and not clean.owned.B)
		assert(#clean.equipped == 1 and clean.equipped[1] == "A")
	end,
	["a receipt pays only a pack this game sells"] = function()
		assert(Emotes.packFor(TEST, 777).coins == 500)
		assert(Emotes.packFor(TEST, 0) == nil)
		assert(Emotes.packFor(TEST, 5) == nil)
		assert(Emotes.packFor(TEST, "777") == nil)
	end,
	["receipts stay short and keep the newest"] = function()
		local r: { [string]: boolean } = {}
		for i = 1, Emotes.MAX_RECEIPTS + 10 do
			r = Emotes.withReceipt(r, "id" .. i)
		end
		local n = 0
		for _ in r do
			n += 1
		end
		assert(n == Emotes.MAX_RECEIPTS)
		assert(r["id" .. (Emotes.MAX_RECEIPTS + 10)])
		local clean = Emotes.receipts({ good = true, bad = 1, [5] = true })
		assert(clean.good and not clean.bad)
	end,
}
