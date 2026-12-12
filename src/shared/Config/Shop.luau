--!strict
-- Shop - what the Shop sells (design/ui-style-plan-round2.md section 7, the owner's answers 2026-12-11).
--
-- COIN PACKS: Coins for Robux, as developer products. `product` is the developer product's id; 0 until the product
-- is made on the Creator Dashboard (that leaves the PC, so it waits for the owner's word), and a pack with 0 shows
-- "SOON" and cannot be bought. The owner's pick: "Yes, 4 packs".
--
-- EMOTES: bought with Coins. `clip` names the animation in Config/AnimAssetIds (made in Blender by the emote
-- session, design/emotes.md); `music` is a licensed Creator Store audio id or nil (the owner: "the expesnive emotes
-- like that should have audio like music or something fun"). An emote whose clip is not uploaded yet is sold
-- already but plays nothing until it is.

return {
	Packs = {
		{ id = "coins_1", coins = 500, robux = 49, product = 0, picture = "coins_1" },
		{ id = "coins_2", coins = 1200, robux = 99, product = 0, picture = "coins_2" },
		{ id = "coins_3", coins = 3000, robux = 199, product = 0, picture = "coins_3" },
		{ id = "coins_4", coins = 8000, robux = 449, product = 0, picture = "coins_4" },
	},
	Emotes = {
		{ id = "Wave", name = "Wave", price = 150, clip = "EmoteWave", music = nil :: number? },
		{ id = "Flex", name = "Flex", price = 200, clip = "EmoteFlex", music = nil :: number? },
		{
			id = "Beckon",
			name = "Come On",
			price = 200,
			clip = "EmoteBeckon",
			music = nil :: number?,
		},
		{
			id = "Victory",
			name = "Victory",
			price = 400,
			clip = "EmoteVictory",
			music = 9040293936 :: number?, -- "Bounce" (APM), licensed Creator Store track (design/emotes.md)
		},
		{
			id = "Floss",
			name = "Floss",
			price = 400,
			clip = "EmoteFloss",
			music = 86710632261560 :: number?, -- "DANCE OFF Arcade Machine loop" (Clippsly), licensed Creator Store track
		},
	},
	MaxEquipped = 8,
	-- the wheel's key (the owner: "T is prob good for emotes if its free"; T is free, checked 2026-12-11)
	EmoteKey = "T",
	-- an emote stops when its player moves more than this many studs a second, punches or is hit
	StopSpeed = 2,
}
