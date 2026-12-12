--!strict
-- FeelLog - the feel recorder's numbers (design/combat-feel-plan.md. Rules: Core/FeelLog).
--
-- While someone with the admin panel plays, the game keeps the last few seconds of the fight in memory. A tap of
-- BadKey ("that felt bad") or GoodKey ("that felt good") keeps the moments around the tap as a numbered mark, so the
-- fault can be read from what was pressed and what the game did with it, instead of described in words.

local FeelLog = {
	BadKey = "X", -- an Enum.KeyCode name: "that felt bad"
	GoodKey = "C", -- an Enum.KeyCode name: "that felt good"
	StudioAuto = true, -- in Studio it records by itself for whoever has the panel; elsewhere it is switched on there

	KeepSeconds = 6, -- how much of the fight the client remembers
	BeforeSeconds = 4, -- a mark keeps this long before the tap (people tap late, and the cause is earlier still)
	AfterSeconds = 1, -- and this long after it
	MaxEntries = 6000, -- the most the client remembers at once, whatever the frame rate
	MaxMarks = 60, -- marks kept in one play session
	MarkGapSeconds = 0.5, -- two taps closer than this are one mark

	ServerKeepSeconds = 8, -- how much the server remembers (longer than the client: its answer leaves late)
	ServerMaxEntries = 3000,
	ServerSlackSeconds = 0.5, -- added to both ends of what the server sends back, for the lag between the clocks

	SlowFrameSeconds = 1 / 30, -- a frame longer than this is the PC stuttering, not the game
	NearStuds = 80, -- the other fighter is only followed inside this distance
	ToastSeconds = 1, -- how long "marked 3" shows
	ChunkChars = 50000, -- a mark is read out of the game in pieces this long
	-- In Studio every finished mark is also printed to the Output, which Studio keeps in a log file on disk
	-- (%LOCALAPPDATA%/Roblox/logs): the marks outlive pressing Stop, and `lune run feel_pull` collects them.
	StudioPrint = true,
	-- in lines this long: the log cuts every line at 1022 characters, its own 70 of date and source included
	-- (measured 2026-12-05 with a 3000-character line)
	PrintChars = 800,
	ServerWaitSeconds = 2.5, -- how long after the tap a mark waits for the server's side before it is printed without
}

return FeelLog
