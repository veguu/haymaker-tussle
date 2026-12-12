--!strict
-- BotLooks - the eight regulars a round's bots are (design/bots/plan.md, agreed by the owner 2026-12-03). Each is known
-- by ONE shape on the head; shirts and skins are dealt out apart from it (Core/BotLooks), so no colour reads as a team
-- and no look belongs to one skin tone. They wear the Boxer's gloves: bots fight with the Boxer's moves.
--
-- THE PIECES are the models in ReplicatedStorage.HT_KitModels (made by design/bots/models.py), worn on each player's own
-- screen only (Controllers/WeaponController). `On` is the body part and `At` where the middle of the piece sits on it,
-- in studs: right, up, back (design/bots/out/pieces.json). A model that isn't in the place is skipped.

export type Piece = { Model: string, On: string, At: { number } }

return {
	-- The waistband and the white square on the chest, on every one of them.
	Trim = { Model = "Bot_Trim", On = "Torso", At = { 0, -0.125, -0.003 } } :: Piece,

	Looks = {
		{ Id = "Rook", Pieces = { { Model = "Bot_Rook", On = "Head", At = { 0, 0.175, 0.02 } } } },
		{ Id = "Spike", Pieces = { { Model = "Bot_Spike", On = "Head", At = { 0, 1.043, 0 } } } },
		{ Id = "Dock", Pieces = { { Model = "Bot_Dock", On = "Head", At = { 0, 0.75, 0 } } } },
		{
			Id = "Granite",
			Pieces = { { Model = "Bot_Granite", On = "Head", At = { 0, -0.505, -0.295 } } },
		},
		{ Id = "Hush", Pieces = { { Model = "Bot_Hush", On = "Head", At = { 0, 0.12, 0.077 } } } },
		{
			Id = "Cloud",
			Pieces = { { Model = "Bot_Cloud", On = "Head", At = { 0, 0.965, 0.19 } } },
		},
		{
			Id = "Ace",
			Pieces = { { Model = "Bot_Ace", On = "Head", At = { -0.003, 1.005, 0.112 } } },
		},
		{
			Id = "Champ",
			Pieces = {
				{ Model = "Bot_Champ", On = "Head", At = { 0, 0.86, 0.02 } },
				{ Model = "Bot_Belt", On = "Torso", At = { 0, -0.78, -0.09 } },
			},
		},
	} :: { { Id: string, Pieces: { Piece } } },

	-- A hood is the colour of its shirt: one texture for each (an orange one is already on the model).
	HoodTextures = {
		Crimson = "rbxassetid://112619514536455",
		Cobalt = "rbxassetid://91949481312696",
		Violet = "rbxassetid://137294378594898",
		Pink = "rbxassetid://87587820429141",
		Lemon = "rbxassetid://111697960698411",
		Charcoal = "rbxassetid://77351673521565",
		Turquoise = "rbxassetid://102430919940747",
	} :: { [string]: string },

	-- Every one of these stands out on all four maps' floors (measured: design/bots/cast_board.py).
	Shirts = {
		{ Id = "Crimson", Colour = { 217, 48, 62 } },
		{ Id = "Cobalt", Colour = { 47, 95, 224 } },
		{ Id = "Violet", Colour = { 138, 70, 216 } },
		{ Id = "Pink", Colour = { 240, 72, 154 } },
		{ Id = "Orange", Colour = { 245, 112, 26 } },
		{ Id = "Lemon", Colour = { 255, 217, 26 } },
		{ Id = "Charcoal", Colour = { 43, 46, 58 } },
		{ Id = "Turquoise", Colour = { 18, 181, 192 } },
	} :: { { Id: string, Colour: { number } } },
	ShortsShade = 0.55, -- the shorts are the shirt this much darker

	Skins = {
		{ 242, 201, 160 },
		{ 141, 90, 59 },
		{ 224, 168, 120 },
		{ 92, 58, 40 },
		{ 246, 215, 184 },
		{ 185, 122, 80 },
		{ 201, 143, 99 },
		{ 116, 70, 47 },
	} :: { { number } },

	-- Three bots can share a look, so each has three names. Player-like, with no BOT mark (the owner, 2026-12-11: "i dont
	-- want ppl to know if a bot is a bot actually, pls remove the BOT indivator"; it replaces the old BOT prefix).
	Names = { "%s", "its_%s", "%sPlayz" },
}
