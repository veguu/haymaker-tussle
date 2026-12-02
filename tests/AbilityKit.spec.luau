--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- Ability kits (user, 2026-11-12): Q is the kit's mobility skill, R its attack; Base is free and
-- always owned; the rest are bought with Coins. Run on the game's real catalogue.
local Abilities = require("../src/shared/Config/Abilities")
local AbilityKit = require("../src/shared/Core/AbilityKit")

-- The buying and resetting rules are checked on the ARCHIVED book (the old starter and priced kits): the
-- active kit is free, so it has nothing to buy. The active book has its own tests below.
local BOOK: any = Abilities.Archive
local ACTIVE: any = Abilities

local function cheapestPaid(): any
	local best = nil
	for _, kitId in BOOK.Order do
		local kit = BOOK.Kits[kitId]
		if kit.price > 0 and (best == nil or kit.price < best.price) then
			best = kit
		end
	end
	assert(best, "the shop has something to sell")
	return best
end

return {
	["the Boxer and the seven remade elemental kits are active, each with its own class, built"] = function()
		local CombatConfig = require("../src/shared/Config/CombatConfig") :: any
		local classes = CombatConfig.Classes
		assert(#ACTIVE.Order == 8, "the Boxer and seven remade kits")
		assert(#AbilityKit.problems(ACTIVE) == 0, table.concat(AbilityKit.problems(ACTIVE), "; "))
		local wanted = {
			Boxer = "Brawler",
			Tempest = "Tempest",
			Bruiser = "Bruiser",
			Inferno = "Inferno",
			Frost = "Frost",
			Trickster = "Trickster",
			Beast = "Beast",
			Dragon = "Dragon",
		}
		local seen = 0
		local skills: { [string]: boolean } = {}
		for kitId, class in wanted do
			local kit = ACTIVE.Kits[kitId]
			assert(kit and kit.class == class, `{kitId} is the {class}'s kit`)
			assert(type(classes[class]) == "table", `{class} has a class profile`)
			assert(kit.mobility.built and kit.attack.built)
			assert(
				#kit.mobility.name <= 9 and #kit.attack.name <= 9,
				`{kitId}'s skill names fit the HUD`
			)
			for _, skill in { kit.mobility, kit.attack } do
				assert(not skills[skill.id], `{skill.id} is used once`)
				skills[skill.id] = true
				assert(
					type(CombatConfig.Specials[skill.id]) == "table",
					`{skill.id} has its numbers`
				)
			end
			seen += 1
		end
		assert(seen == 8 and ACTIVE.Kits[ACTIVE.DefaultKit] ~= nil)
		assert(ACTIVE.Kits[ACTIVE.DefaultKit].price == 0, "the starter is free")
		local fresh = AbilityKit.newProfile(ACTIVE)
		assert(fresh.owned.Boxer, "everyone has the Boxer")
	end,

	["no archived skill can be reached: the remade kits have all-new skill ids"] = function()
		local activeSkills = {}
		for _, kit in ACTIVE.Kits do
			activeSkills[kit.mobility.id], activeSkills[kit.attack.id] = true, true
		end
		assert(#BOOK.Order == 11, "all eight old kits and the three weapon classes are kept")
		for _, kitId in BOOK.Order do
			local kit = BOOK.Kits[kitId]
			assert(kit ~= nil, `{kitId} is still in the archive, whole`)
			assert(not activeSkills[kit.mobility.id] and not activeSkills[kit.attack.id])
		end
		for _, kitId in { "Base", "Samurai", "Archer", "Greataxe" } do
			assert(ACTIVE.Kits[kitId] == nil, `{kitId} stays archived`)
		end
		assert(
			#AbilityKit.problems(BOOK) == 0,
			"the archive is still a sound book, ready to restore from"
		)
	end,

	["a save with an archived kit loads a playable default and loses nothing"] = function()
		local saved = {
			coins = 420,
			owned = { Base = true, Samurai = true, Archer = true, Frost = true },
			equipped = "Samurai",
			reset = 1,
		}
		local loaded = AbilityKit.sanitize(ACTIVE, saved)
		assert(loaded.equipped == ACTIVE.DefaultKit, "they play the default kit")
		assert(loaded.coins == 420 and loaded.reset == 1)
		assert(loaded.owned.Samurai == nil, "an archived kit is not playable")
		assert(loaded.owned.Frost == true, "a remade kit they owned is theirs again")
		local kept = loaded.archived
		assert(
			kept and kept.owned.Samurai and kept.owned.Archer and kept.owned.Base,
			"what they owned is kept"
		)
		assert(kept.equipped == "Samurai", "and so is what they wore")
		-- Saved and loaded again (and changed in between): still there.
		local same, why = AbilityKit.equip(ACTIVE, loaded, "Boxer")
		assert(same == nil and why == "equipped", "the Boxer is already worn")
		local again = AbilityKit.sanitize(ACTIVE, loaded)
		assert(again.equipped == "Boxer" and again.archived and again.archived.owned.Archer)
		assert(
			again.archived.equipped == "Samurai",
			"the old selection record survives a new choice"
		)
		-- The kit is restored: it comes back owned.
		local restoredBook = table.clone(ACTIVE)
		restoredBook.Kits = table.clone(ACTIVE.Kits)
		restoredBook.Kits.Samurai = BOOK.Kits.Samurai
		local back = AbilityKit.sanitize(restoredBook, again)
		assert(back.owned.Samurai == true, "a restored kit is owned again")
		assert(back.archived and back.archived.owned.Samurai == nil and back.archived.owned.Archer)
		assert(
			back.archived.equipped == nil,
			"and the worn record is settled once that kit is back"
		)
	end,

	["junk in a save's archive is not kept"] = function()
		local loaded = AbilityKit.sanitize(ACTIVE, {
			owned = { [string.rep("x", 200)] = true, [5] = true, Samurai = "yes", Archer = true },
			equipped = 12,
			archived = { owned = "no", equipped = {} },
		})
		assert(loaded.archived and loaded.archived.owned.Archer and loaded.archived.equipped == nil)
		local count = 0
		for _ in loaded.archived.owned do
			count += 1
		end
		assert(count == 1, "only real-looking ids that were truly owned")
		assert(
			AbilityKit.sanitize(ACTIVE, { owned = {} }).archived == nil,
			"nothing to keep is nothing kept"
		)
	end,

	["the one-time class reset keeps the starter and the kept kits, refunds the rest, and runs once"] = function()
		local reset = { Version = 1, Keep = { "Bruiser", "Inferno" } }
		local profile = AbilityKit.newProfile(BOOK)
		profile.coins = 100
		profile.owned = { Base = true, Bruiser = true, Dragon = true, Frost = true }
		profile.equipped = "Dragon"
		local after = AbilityKit.classReset(BOOK, profile, reset)
		assert(after ~= nil, "a profile not yet reset is reset")
		local refund = BOOK.Kits.Dragon.price + BOOK.Kits.Frost.price
		assert(after.coins == 100 + refund, `coins {after.coins}`)
		assert(after.owned.Base and after.owned.Bruiser, "the starter and a kept kit stay")
		assert(not after.owned.Dragon and not after.owned.Frost, "the others go")
		assert(not after.owned.Inferno, "a kept kit that was never owned is not given")
		assert(after.equipped == BOOK.DefaultKit, "a lost kit is unequipped")
		assert(after.reset == 1)
		assert(profile.owned.Dragon and profile.coins == 100, "the old profile is not changed")
		assert(AbilityKit.classReset(BOOK, after, reset) == nil, "it runs once for a version")
		assert(
			AbilityKit.classReset(BOOK, after, { Version = 2, Keep = {} }) ~= nil,
			"a later version runs again"
		)
	end,

	["the class reset does nothing when switched off or malformed, and a save keeps its mark"] = function()
		local profile = AbilityKit.newProfile(BOOK)
		assert(AbilityKit.classReset(BOOK, profile, nil) == nil)
		assert(AbilityKit.classReset(BOOK, profile, { Version = 0, Keep = {} }) == nil)
		assert(AbilityKit.classReset(BOOK, profile, { Version = "1" }) == nil)
		local fresh = AbilityKit.classReset(BOOK, profile, { Version = 1 })
		assert(
			fresh ~= nil and fresh.coins == profile.coins,
			"a new player loses nothing and gains nothing"
		)
		local saved = AbilityKit.sanitize(
			BOOK,
			{ coins = 5, owned = { Base = true }, equipped = "Base", reset = 1 }
		)
		assert(saved.reset == 1, "the mark survives loading")
		assert(AbilityKit.sanitize(BOOK, { coins = 5 }).reset == 0, "an old save has no mark")
		assert(AbilityKit.sanitize(BOOK, { reset = -3 }).reset == 0)
	end,

	["the catalogue is sound"] = function()
		local found = AbilityKit.problems(BOOK)
		assert(#found == 0, table.concat(found, "; "))
	end,

	["a test balance raises Coins to its amount and never lowers them"] = function()
		local profile = AbilityKit.newProfile(BOOK)
		local topped = AbilityKit.topUp(profile, 20000)
		assert(topped and topped.coins == 20000)
		assert(profile.coins == BOOK.StarterCoins, "the old profile is never changed")
		assert(AbilityKit.topUp(topped :: any, 20000) == nil, "already there: nothing to do")
		local rich = AbilityKit.addCoins(topped :: any, 5000)
		assert(rich and AbilityKit.topUp(rich, 20000) == nil, "more than the amount is left alone")
		assert(AbilityKit.topUp(profile, 0 / 0) == nil and AbilityKit.topUp(profile, "lots") == nil)
		local huge = AbilityKit.topUp(profile, 1e30)
		assert(huge and huge.coins == AbilityKit.MAX_COINS)
	end,

	["only listed accounts are on the test balance, and it buys every kit"] = function()
		local grant = ACTIVE.TestCoins
		assert(typeof(grant.Amount) == "number" and #grant.UserIds >= 1)
		for _, userId in grant.UserIds do
			assert(AbilityKit.onTestList(grant, userId))
		end
		assert(not AbilityKit.onTestList(grant, 1))
		assert(not AbilityKit.onTestList(grant, "210649679"), "a string is not a user id")
		assert(not AbilityKit.onTestList(nil, 1) and not AbilityKit.onTestList({}, 1))
		local total = 0
		for _, kitId in BOOK.Order do
			total += BOOK.Kits[kitId].price
		end
		assert(grant.Amount >= total, `every kit together costs {total}`)
	end,

	["Base is the Dash and the Uppercut"] = function()
		local base = BOOK.Kits[BOOK.DefaultKit]
		assert(base.mobility.id == "Dash" and base.mobility.built)
		assert(base.attack.id == "Uppercut" and base.attack.built)
		assert(AbilityKit.skill(BOOK, "Base", "mobility").id == "Dash")
		assert(AbilityKit.skill(BOOK, "Base", "attack").id == "Uppercut")
		assert(AbilityKit.skill(BOOK, "NoSuchKit", "attack").id == "Uppercut", "unknown falls back")
	end,

	["HUD names fit their column"] = function()
		for _, kit in BOOK.Kits do
			for _, skill in { kit.mobility, kit.attack } do
				assert(#skill.name <= 9, `{skill.name} is too long for the HUD`)
			end
		end
	end,

	["a new player owns and wears Base, with the starter Coins"] = function()
		local p = AbilityKit.newProfile(BOOK)
		assert(p.owned.Base and p.equipped == "Base" and p.coins == BOOK.StarterCoins)
		assert(BOOK.StarterCoins >= cheapestPaid().price, "the test balance buys at least one kit")
	end,

	["buying takes the price and owns it, once"] = function()
		local kit = cheapestPaid()
		local p = AbilityKit.newProfile(BOOK)
		local bought, why = AbilityKit.buy(BOOK, p, kit.id)
		assert(bought and why == "ok")
		assert(bought.coins == p.coins - kit.price and bought.owned[kit.id])
		assert(bought.equipped == "Base", "buying doesn't equip")
		assert(
			p.owned[kit.id] == nil and p.coins == BOOK.StarterCoins,
			"the old profile is untouched"
		)
		local again, whyAgain = AbilityKit.buy(BOOK, bought, kit.id)
		assert(again == nil and whyAgain == "owned")
	end,

	["buying is refused without the Coins or for nonsense"] = function()
		local kit = cheapestPaid()
		local p = AbilityKit.newProfile(BOOK)
		p.coins = kit.price - 1
		local none, why = AbilityKit.buy(BOOK, p, kit.id)
		assert(none == nil and why == "coins")
		for _, bad in { "NoSuchKit", 5, nil, {}, "Base" } do
			local result = AbilityKit.buy(BOOK, AbilityKit.newProfile(BOOK), bad)
			assert(result == nil, `bought {tostring(bad)}`)
		end
	end,

	["equipping needs the kit owned"] = function()
		local kit = cheapestPaid()
		local p = AbilityKit.newProfile(BOOK)
		local none, why = AbilityKit.equip(BOOK, p, kit.id)
		assert(none == nil and why == "notOwned")
		local bought = AbilityKit.buy(BOOK, p, kit.id)
		assert(bought)
		local worn, ok = AbilityKit.equip(BOOK, bought, kit.id)
		assert(worn and ok == "ok" and worn.equipped == kit.id)
		local _, same = AbilityKit.equip(BOOK, worn, kit.id)
		assert(same == "equipped")
		local back = AbilityKit.equip(BOOK, worn, "Base")
		assert(back and back.equipped == "Base")
	end,

	["a broken or tampered save comes back valid"] = function()
		local fresh = AbilityKit.sanitize(BOOK, nil)
		assert(fresh.coins == BOOK.StarterCoins and fresh.equipped == "Base")
		local p = AbilityKit.sanitize(BOOK, {
			coins = -50,
			owned = { Tempest = true, Fake = true, Bruiser = "yes" },
			equipped = "Bruiser",
		})
		assert(p.coins == 0)
		assert(p.owned.Base and p.owned.Tempest and not p.owned.Fake and not p.owned.Bruiser)
		assert(p.equipped == "Base", "can't wear a kit you don't own")
		local nan = AbilityKit.sanitize(BOOK, { coins = 0 / 0, owned = "x", equipped = 3 })
		assert(nan.coins == 0 and nan.owned.Base and nan.equipped == "Base")
		local big = AbilityKit.sanitize(BOOK, { coins = math.huge })
		assert(big.coins == 0, "infinity isn't a balance")
		local frac =
			AbilityKit.sanitize(BOOK, { coins = 12.7, owned = { Base = true }, equipped = "Base" })
		assert(frac.coins == 12)
	end,

	["owned kits go through an attribute and back"] = function()
		local owned = { Trickster = true, Base = true, Fake = true }
		local text = AbilityKit.encodeOwned(BOOK, owned)
		assert(text == "Base,Trickster", text)
		local back = AbilityKit.decodeOwned(BOOK, text .. ",Fake")
		assert(back.Base and back.Trickster and not back.Fake)
		assert(next(AbilityKit.decodeOwned(BOOK, nil)) == nil)
	end,
}
