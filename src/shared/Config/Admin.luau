--!strict
-- Admin - the owner's admin panel (owner 2026-11-27: "Yes, all of it"): who may open it, and its limits. HAND-WRITTEN.
--
-- AdminService (server) decides everything: it grants the panel (player attribute HT_Admin) only to someone allowed by
-- Core/Admin.allowed with these numbers, checks every request again, refuses anything malformed, rate limits, and logs
-- each command it runs. AdminController (client) only draws the panel for a player the server marked. Nobody else
-- ever sees it. `Enabled = false` is the kill switch: no panel for anyone, every request refused.

local Admin = {
	Enabled = true,
	-- the owner's Roblox UserId (the account signed in to Studio on this place, read 2026-11-27). Never a username.
	-- 210649679 (spicycaik) added 2026-12-03, the owner's word, so the panel opens in private servers too.
	UserIds = { 190554622, 210649679 },
	-- anyone in a Studio play test of the place (RunService:IsStudio() on the server) may open it too
	StudioAnyone = true,
	Key = "P", -- an Enum.KeyCode name: opens and closes the panel (the sound picker's old key, 2026-11-27)
	RateSeconds = 0.08, -- at most one request this often per player; faster ones are dropped
	MaxText = 1000, -- the longest text one request may carry (a Feel tab set)
	MaxSpawn = 25, -- the most NPCs one "Spawn" makes
	MaxBots = 50, -- never more fill bots than this in the server (a spawn is cut to fit)
	-- the fight's time limit the panel can set, in seconds; 0 = no limit (the game's own rule: last one standing)
	FightLimit = { Min = 15, Max = 900, Step = 15 },
	-- the walk speed slider, studs a second; its far left (0) hands the speed back to the game's movement
	WalkSpeed = { Min = 8, Max = 200, Step = 2 },
	Fly = { Speed = 60, Fast = 180 }, -- studs a second; Shift for Fast
	FreeCam = { Speed = 80, Fast = 320, LookPerPixel = 0.25, WheelStep = 1.25 }, -- studs a second; Shift; the wheel scales
	MeasureSeconds = 10, -- the "measure" button's sample
	StatsEvery = 0.25, -- seconds between the stats overlay's updates
	RingSegments = 96, -- pieces in each drawn ring (ring-out line, spawn ring)
	SpotLift = 4, -- studs above the ground a teleport puts your root
	SpotProbe = 400, -- studs above a spot the ground is looked for from
	-- THE PANEL (owner 2026-11-27: "make it a lot bigger"), in pixels at scale 1. It is anchored at the bottom-left
	-- corner (its ADMIN button sits there, the old SOUNDS (P) spot) and scaled to fill the band from Top (a share of
	-- the screen's height kept clear for the fighters' row and the cog) down to the bottom edge, at most MaxScale,
	-- with its right edge inside MaxWidth of the screen (MaxWidthTouch on a phone), so it stays left of the bottom
	-- HUD (at 460 wide it covered the T skill tile, 2026-11-27). Text sizes, row and strip heights; Stats: the stats
	-- box; Open: seconds.
	Panel = {
		Width = 380,
		Height = 560,
		Top = 0.25,
		MaxScale = 1.3,
		MaxWidth = 0.3,
		MaxWidthTouch = 0.22,
		Text = 20,
		Small = 16,
		Row = 42,
		Header = 38,
		Tabs = 32,
		Status = 42,
		Stats = 124,
		Button = { 132, 38 },
		Open = 0.14,
	},
	-- the panel's switches and the drawn marks, { r, g, b }
	Colours = {
		On = { 110, 200, 120 },
		RingOut = { 255, 70, 70 }, -- the ring-out line (the floor's oval grown by Arena.PlayAreaMargin) and the fall line
		Edge = { 255, 210, 80 }, -- the floor's own edge
		Spawn = { 90, 220, 140 }, -- the spawn oval and its points
	},
}

return Admin
