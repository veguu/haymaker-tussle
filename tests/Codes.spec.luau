--!strict
-- Codes.spec - the redeem rules: case and spaces never matter, a code pays once, expired and unknown codes pay
-- nothing, and the server's list is checked.

local Codes = require("../src/shared/Core/Codes")

local book = Codes.book({
	{ code = "Welcome", coins = 250 },
	{ code = "OLD1", coins = 50, expiresAt = 1000 },
})

return {
	["case and spaces never matter"] = function()
		assert(Codes.normalise(" welcome ") == "WELCOME")
		assert(Codes.normalise("wel come") == "WELCOME")
		local answer, coins = Codes.redeem(book, {}, "  wElCoMe\n", 0)
		assert(answer == "ok" and coins == 250)
	end,
	["anything that is not a plain code is refused"] = function()
		assert(Codes.normalise(nil) == nil)
		assert(Codes.normalise(42) == nil)
		assert(Codes.normalise("") == nil)
		assert(Codes.normalise("ABC-123") == nil)
		assert(Codes.normalise(string.rep("A", 21)) == nil)
		assert((Codes.redeem(book, {}, {}, 0)) == "bad")
	end,
	["a code pays once"] = function()
		local answer, _, used = Codes.redeem(book, {}, "WELCOME", 0)
		assert(answer == "ok" and used and used.WELCOME)
		local again, coins = Codes.redeem(book, used :: any, "welcome", 0)
		assert(again == "used" and coins == 0)
	end,
	["the old redeemed set is never changed"] = function()
		local before = {}
		Codes.redeem(book, before, "WELCOME", 0)
		assert(next(before) == nil)
	end,
	["unknown and expired codes pay nothing"] = function()
		assert((Codes.redeem(book, {}, "NOPE", 0)) == "unknown")
		assert((Codes.redeem(book, {}, "OLD1", 999)) == "ok")
		local answer, coins = Codes.redeem(book, {}, "OLD1", 1000)
		assert(answer == "expired" and coins == 0)
	end,
	["the list is checked"] = function()
		local out, problems = Codes.book({
			{ code = "A", coins = 10 },
			{ code = "a", coins = 10 },
			{ code = "B", coins = -5 },
			{ code = "C", coins = 1.5 },
			{ code = "D!", coins = 5 },
			{ code = "E", coins = 10 ^ 9 },
		})
		assert(out.A and not out.B and not out.C and not out.E)
		assert(#problems == 5)
	end,
	["a saved redeemed list is cleaned"] = function()
		local clean = Codes.sanitize({ WELCOME = true, bad = true, ["X Y"] = true, OTHER = "yes" })
		assert(clean.WELCOME and not clean.bad and not clean["X Y"] and not clean.OTHER)
		assert(next(Codes.sanitize("nonsense")) == nil)
	end,
	["every answer has words"] = function()
		for _, answer in { "ok", "unknown", "used", "expired", "bad" } do
			assert(#Codes.words(answer :: any, 5) > 0)
		end
	end,
}
