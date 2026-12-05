--!strict
-- M1Boxer - the Boxer's M1 effects (design/vfx/remake_all_v1.md, the first example of the effect remake).
-- The HIT is the tenth version (2026-12-05) and the first built from a written study instead of a look: vault note
-- "63 VFX Creation/M1 Hit Effects - Study of the Owner's References and Four Opened Pro Files". Nine earlier versions
-- were built from quick looks at references and all were rejected; the owner: "simply watching and skimming is not
-- enough ... compare them to our downloaded vfx that we can open in studio ... only once we know how to create a good
-- vfx do we make one".
-- WHICH REFERENCES, in the owner's words: "use either my vfx references from youtube or battleground games but look at
-- M1S not moves"; newer TSB and Heroes Battlegrounds characters. GPO and old TSB are combat-flow references only.
-- WHAT THE STUDY FOUND (two videos of M1 hits and four opened files agree):
--   the core is a DRAWN impact shape, three to four studs, at full size on the contact frame, gone in under a fifth of
--   a second; thin lines shoot out of the centre and their size goes UP and then down, so they read as flying out; a
--   soft glow and a thin ring open behind; a few sparkles finish it; everything glows; everything rides the victim.
-- SO:
--   WIND-UP  nothing on hits one to three; a small glint on the cocked fist before the last hit only.
--   SWING    two hairlines behind the fist while it travels, gone when the arm is out. Nothing round, nothing radial:
--            those shapes belong to the hit, so a miss looks like a miss.
--   HIT      the layers and textures of two files in the owner's downloads: TSBG HitEffect1 (flipbook burst, sixteen
--            streaks) and battlegroundsFile MainHit (chunky star, glow, thin ring, sparkles). All locked to the torso.
--   LAST HIT the same, a notch bigger (M1Fx scales it), plus MainHit's cracked burst and more streaks in yellow.
-- BRIGHTNESS IS NOT THE FILES'. They run at 10 to 18, fully additive; in this game's light (pale cream floor, bloom)
-- that clips every layer into one white ball. The core shapes here are part-additive at 1.6 to 2.4 so their drawing
-- survives; only the thin streaks and sparkles are bright. Checked layer by layer in a play test, not by guess.
-- No orange, no smoke, no dark copies, no delays.
-- The game holds the hit's particles nearly still through the hit-stop (M1Fx.freeze).
-- Swing sizes are in studs, hit sizes in the victim's torso heights. Textures: Config/VfxLibrary.
--
-- A STREAK MUST BE TURNED A QUARTER TURN (`rot = { 90 }`) to lie along its flight: Lib.LibLight's line runs across the
-- particle, so without the turn every streak slid sideways like a shard (the owner saw it on every M1; measured in
-- Studio 2026-12-04; tests/M1Fx.spec.luau holds it).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Lib = require(ReplicatedStorage.Shared.Config.VfxLibrary)

local C = Color3.fromRGB
local ALONG = { 90 } -- the quarter turn that lays a streak along its flight
local HAIR = { { 0, 2.5 }, { 1, 2 } } -- a hairline: long and thin along the flight

return {
	unitSwing = "palm",
	hitLift = 0.3,
	palette = {
		white = C(255, 255, 255),
		hot = C(255, 244, 205), -- cream
		yellow = C(255, 214, 70), -- the burst's edge: a clear yellow, never orange
		ink = C(36, 30, 26), -- the dark dashes
	},

	-- From the swing's start to its strike, on the punching hand. Only before the last hit of a string.
	windup = {
		{
			name = "fist glint",
			tex = Lib.Star149,
			at = "hand",
			size = { { 0, 0.5 }, { 0.5, 0.3 }, { 1, 0 } },
			life = { 0.08 },
			count = 1,
			colour = "hot",
			bright = 5,
			emit = 0.8,
			z = 1,
			rot = { 20 },
			finisher = true,
		},
	},

	-- At the strike, in the body's space. Lines along the punch only: a miss must look like a miss.
	swing = {
		{
			-- two hairlines behind the fist, gone when the arm is out
			name = "wake",
			tex = Lib.LibLight,
			at = "wake",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.5 }, { 1, 0.4 } },
			life = { 0.07 },
			count = 2,
			colour = "white",
			bright = 5,
			emit = 0.7,
			transp = { { 0, 0.15 }, { 1, 1 } },
			speed = { 3, 4 },
			spread = { 4, 4 },
			squash = HAIR,
			z = 1,
			hot = true,
		},
		-- the last hit, dash and charged punch: one notch up
		{
			name = "more wake",
			tex = Lib.LibLight,
			at = "wake",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.6 }, { 1, 0.45 } },
			life = { 0.08 },
			count = 2,
			colour = "yellow",
			bright = 5,
			emit = 0.8,
			transp = { { 0, 0.15 }, { 1, 1 } },
			speed = { 4, 5 },
			spread = { 7, 7 },
			squash = HAIR,
			z = 1,
			finisher = true,
		},
		{
			-- a thin upright sliver just past the knuckles as the arm reaches full length, square to the punch
			name = "tip sliver",
			tex = Lib.LibLight,
			at = "fist",
			size = { { 0, 0.55 }, { 1, 0.35 } },
			life = { 0.05 },
			count = 1,
			colour = "white",
			bright = 5,
			emit = 0.8,
			transp = { { 0, 0.1 }, { 1, 1 } },
			squash = { { 0, 1.5 }, { 1, 2.5 } },
			z = 1.2,
			finisher = true,
		},
	},

	-- At the contact. Sizes x the torso height (R6: 2 studs, so 1 here is 2 studs); speeds in torso heights a second.
	-- TENTH VERSION (2026-12-05), the first one built from a STUDY instead of a look: vault note "M1 Hit Effects - Study
	-- of the Owner's References and Four Opened Pro Files". The layers and their numbers are the artists' own, read out
	-- of two files in the owner's downloads: `Roblox_TSBG_Combat.rbxl` HitEffect1 (the simplest real M1 hit: a flipbook
	-- burst and sixteen streaks) and `battlegroundsFile.rbxl` MainHit (the chunky star, the glow, the thin ring, the
	-- sparkles). The textures are theirs too.
	-- What every source agrees on, and nine earlier versions did not do: the core is a DRAWN impact shape, 3 to 4 studs
	-- across, shown for under a fifth of a second and shrinking; thin lines shoot out of the centre and their size goes
	-- UP and then down, so they read as flying out; a soft glow and a thin ring open behind; a few sparkles finish it;
	-- no dark layers; everything is locked to the victim. The files are fully additive at brightness 10 to 18; here
	-- that clipped to a white ball, so the core shapes are part-additive and far dimmer (see the header).
	hit = {
		{
			-- MainHit "Flare"/"Bloom": one soft glow opening behind everything
			name = "glow",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 0.4 }, { 1, 1.5 } },
			life = { 0.25 },
			count = 1,
			colour = "yellow",
			bright = 1.2, -- the files run far brighter, but in this game's light and bloom that was one white ball (seen in the game)
			emit = 1,
			transp = { { 0, 0.8 }, { 0.5, 0.9 }, { 1, 1 } },
			z = 0.5,
		},
		{
			-- MainHit "Ring": a thin ring, 0.8 to 2.5 studs over a third of a second
			name = "ring",
			tex = Lib.PfThinRing,
			at = "torso",
			size = { { 0, 0.4 }, { 0.57, 1.22 }, { 1, 1.25 } },
			life = { 0.3 },
			count = 1,
			colour = "yellow",
			bright = 2,
			emit = 1,
			transp = { { 0, 0 }, { 0.5, 0 }, { 1, 1 } },
			z = 1,
		},
		{
			-- TSBG "hit": the flipbook burst, four studs, played once in a fifth of a second
			name = "burst",
			tex = Lib.PfHitBurst,
			at = "torso",
			size = { { 0, 1.9 }, { 1, 1.9 } },
			life = { 0.2 },
			count = 1,
			colour = "white",
			bright = 1.6,
			emit = 0.35, -- fully additive, the burst and the star added up to a white ball on the pale lobby (seen twice in the game)
			transp = { { 0, 0 }, { 0.75, 0 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 2,
		},
		{
			-- MainHit "Smol": the chunky fat-pointed star, three studs shrinking to nothing in a sixth of a second
			name = "star",
			tex = Lib.PfChunkStar,
			at = "torso",
			size = { { 0, 1.55 }, { 1, 0 } },
			life = { 0.17 },
			count = 1,
			colour = "hot",
			bright = 2.4,
			emit = 0.45,
			rot = { -180, 180 },
			z = 2,
			hot = true,
		},
		{
			-- TSBG "Shardes": sixteen thin streaks shooting out; size rises to full at 30 % of life, then falls
			name = "streaks",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = {
				{ 0, 0 },
				{ 0.22, 1.25, 0.14 },
				{ 0.31, 2.1, 0.2 },
				{ 0.47, 1.28, 0.15 },
				{ 1, 0 },
			},
			life = { 0.1, 0.3 },
			count = 16,
			colour = "white",
			bright = 4,
			emit = 1,
			transp = { { 0, 0 }, { 1, 0 } },
			speed = { 15, 20 },
			drag = 7,
			spread = { 180, 180 },
			z = 1.5,
			hot = true,
		},
		{
			-- MainHit "Sparkles": six small four-point stars thrown hard into a heavy drag
			name = "sparkles",
			tex = Lib.PfSparkle,
			at = "torso",
			size = { { 0, 0 }, { 0.093, 0.28, 0.13 }, { 1, 0 } },
			life = { 0.2, 0.4 },
			count = 6,
			colour = "yellow",
			bright = 5,
			emit = 1,
			speed = { 12.5, 32.5 },
			drag = 35,
			spread = { 180, 180 },
			rot = { -90, 90 },
			spin = { -100, 100 },
			z = 1.5,
		},
		-- the last hit, dash and charged punch: MainHit's cracked burst behind the star, and more streaks
		{
			name = "crack",
			tex = Lib.PfCrack,
			at = "torso",
			size = { { 0, 1.1 }, { 1, 2.4 } },
			life = { 0.3 },
			count = 1,
			colour = "yellow",
			bright = 3,
			emit = 1,
			transp = { { 0, 0 }, { 0.5, 0.2 }, { 1, 1 } },
			rot = { 0, 180 },
			z = 1.8,
			finisher = true,
		},
		{
			name = "more streaks",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = {
				{ 0, 0 },
				{ 0.22, 1.4, 0.14 },
				{ 0.31, 2.3, 0.2 },
				{ 0.47, 1.4, 0.15 },
				{ 1, 0 },
			},
			life = { 0.15, 0.35 },
			count = 10,
			colour = "yellow",
			bright = 4,
			emit = 1,
			transp = { { 0, 0 }, { 1, 0 } },
			speed = { 18, 24 },
			drag = 7,
			spread = { 180, 180 },
			z = 1.5,
			finisher = true,
		},
	},
}
