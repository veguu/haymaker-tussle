--!strict
-- FirstSession - settings for measuring a player's first minutes (Core/FirstSession, FirstSessionService).
-- Nothing here changes the game: it only decides what the Creator Hub's Analytics pages are told.

return {
	Enabled = true,
	-- The onboarding funnel, in order. EVERY player who gets further must pass each one: Roblox counts a skipped
	-- step as done once a later one is logged, so nothing optional (landing a hit, opening the shop) goes in here.
	-- Never reorder or rename these once the game is live: start a new funnel instead.
	Steps = {
		"Joined",
		"InLobby",
		"PickedForRound",
		"FirstFight",
		"FirstRoundDone",
		"SecondFight",
	},
}
