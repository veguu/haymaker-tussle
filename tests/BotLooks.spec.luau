--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
local BotLooks = require("../src/shared/Core/BotLooks")
local Config = require("../src/shared/Config/BotLooks")

local ROUND = 24 -- a full round's bots, beside one player

return {
	["a bot dealt after one left never copies a bot still here (Codex review, 2026-12-06)"] = function()
		-- Rook, Spike and Dock were dealt; Rook fell and was removed; one more bot comes
		local alive = { [2] = true, [3] = true }
		local numbers = BotLooks.free(alive, 1)
		local new = BotLooks.deal(Config, numbers[1])
		for n in alive do
			local other = BotLooks.deal(Config, n)
			assert(new.name ~= other.name, `{new.name} twice`)
			assert(
				`{new.id} {new.shirt}` ~= `{other.id} {other.shirt}`,
				`{new.id} {new.shirt} twice`
			)
		end
		assert(new.number == numbers[1], "a bot keeps its number")
		-- a batch never reuses a number, and skips every one that is held
		local held = { [1] = true, [4] = true, [5] = true }
		local batch = BotLooks.free(held, 4)
		assert(table.concat(batch, ",") == "2,3,6,7", table.concat(batch, ","))
	end,

	["no two bots of a full round look the same, or share a name"] = function()
		local pairs_, names = {}, {}
		for n = 1, ROUND do
			local look = BotLooks.deal(Config, n)
			local both = `{look.id} {look.shirt}`
			assert(not pairs_[both], `{both} twice`)
			assert(not names[look.name], `{look.name} twice`)
			pairs_[both], names[look.name] = true, true
			assert(
				not string.find(string.upper(look.name), "BOT", 1, true),
				"no name gives a bot away (the owner, 2026-12-11)"
			)
		end
	end,

	["every colour is worn as often as the others, so none reads as a team"] = function()
		local worn: { [string]: number } = {}
		for n = 1, ROUND do
			local shirt = BotLooks.deal(Config, n).shirt
			worn[shirt] = (worn[shirt] or 0) + 1
		end
		for _, shirt in Config.Shirts do
			assert(worn[shirt.Id] == ROUND / #Config.Shirts, shirt.Id)
		end
	end,

	["no look belongs to one skin tone"] = function()
		local skins: { [string]: { [any]: boolean } } = {}
		for n = 1, ROUND do
			local look = BotLooks.deal(Config, n)
			skins[look.id] = skins[look.id] or {}
			skins[look.id][look.skin] = true
		end
		for id, tones in skins do
			local count = 0
			for _ in tones do
				count += 1
			end
			assert(count >= 2, id)
		end
	end,

	["names never run out, and odd numbers are safe"] = function()
		local names = {}
		for n = 1, 100 do
			local name = BotLooks.deal(Config, n).name
			assert(not names[name], name)
			names[name] = true
		end
		assert(BotLooks.deal(Config, 0).id == "Rook" and BotLooks.deal(Config, 2.7).id == "Spike")
	end,

	["every look wears its own piece and the trim"] = function()
		for _, look in Config.Looks do
			local pieces = BotLooks.pieces(Config, look.Id)
			assert(#pieces == #look.Pieces + 1 and #look.Pieces >= 1, look.Id)
			for _, piece in pieces do
				assert(piece.On == "Head" or piece.On == "Torso")
				assert(#piece.At == 3)
			end
		end
		assert(#BotLooks.pieces(Config, "Nobody") == 0 and #BotLooks.pieces(Config, nil) == 0)
	end,
}
