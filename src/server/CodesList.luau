--!strict
-- CodesList - the redeemable codes (design/ui-style-plan-round2.md section 6). It lives under ServerScriptService
-- and is never sent to a client, so nobody can read the codes out of the game. Core/Codes checks every entry when
-- CodesService starts (a bad one is dropped with a warning).
--
-- An entry: { code = "WORD", coins = 250, expiresAt = <unix seconds UTC, or nil for never> }.
-- Build an expiry from a date with DateTime.fromUniversalTime(2027, 1, 31, 23).UnixTimestamp.

return {
	-- the release code, the owner's pick "One release code, 250 Coins" (2026-12-11); the word is a stand-in
	-- until the owner names it
	{ code = "HAYMAKER", coins = 250 },
}
