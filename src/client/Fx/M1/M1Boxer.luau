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
-- The hit is NOT slowed through the hit-stop: the bodies freeze, the burst flies (it swelled instead of bursting).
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
	-- THE SWING: a thin white ribbon the fist draws along its own path (M1Play's ribbon), about as long as the last
	-- five frames of travel and gone a tenth of a second after the strike. Plain: this is the starter kit. While this
	-- is set, the `swing` layers below are not played.
	trail = {
		width = 0.4,
		life = 0.09,
		colours = { "white", "hot" },
		bright = 2,
		emit = 1,
		transp = 0.15,
	},
	palette = {
		white = C(255, 255, 255),
		hot = C(255, 244, 205), -- cream
		yellow = C(255, 214, 70), -- the burst's edge: a clear yellow, never orange
		ink = C(36, 30, 26), -- the dark dashes
		dust = C(226, 216, 200), -- pale warm grey: the puff of dust a blow knocks out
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
	-- ELEVENTH VERSION (2026-12-05): the tenth had the pro files' layers but did not BURST. The owner, after playing it:
	-- "the punch vfx dont really BURST or EXPLODE they sorta just get bigger over time slowly ... its not about the size
	-- or the particles but rather how they move". So this version is built from MOTION NUMBERS, measured two ways
	-- (vault: "M1 Hit Effects - Study ...", section "Motion"; tools gold/tools/motion.luau and burst_curve.py):
	--   from the videos: the lit area is 62 to 94 % of its largest on the FIRST lit frame, then it only decays;
	--   from the downloads' settings: the core is at 100 % of its size at birth and shrinks; thrown pieces have covered
	--   44 to 55 % of their whole travel after two frames and about 85 % after six (Speed 20 to 65 into Drag 25 to 35).
	-- What made the tenth swell: the game slowed these particles to 15 % speed through the hit-stop (removed in M1Play),
	-- thrown lines were born at size 0 and used Drag 7 (24 % of travel after two frames), and the glow and ring grew
	-- from a quarter of their size over their whole life.
	-- THE RULES HERE (tests/M1Fx.spec.luau holds them): every layer is born at 40 % or more of its largest size and is
	-- at its largest within the first 30 % of its life; every thrown piece covers 40 % or more of its travel in two
	-- frames. Textures are the pro files' own; brightness is set for this game's light.
	-- THE OWNER'S OWN LIST of where the burst feel comes from (2026-12-05): "flying particles, quickly expanding cores,
	-- bursting smoke/dust, extra flying particles (some shards, some sparks) and fading textures, flying particles
	-- having drag so they dont go too far, flipbooks like wisps, smoke". So: the core EXPANDS in two frames (it was
	-- born full and shrank), a dust burst and shards were added, and pieces fade out, not only shrink.
	-- No ring: the thin ring texture draws as a filled dome and read as a soap bubble from the ninth frame on.
	hit = {
		{
			-- the contact frame's light: full size at once, gone in three frames
			name = "flash",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 1.7 }, { 1, 1.2 } },
			life = { 0.05 },
			count = 1,
			colour = "hot",
			bright = 3,
			emit = 1,
			transp = { { 0, 0.55 }, { 1, 1 } },
			z = 1.9,
		},
		{
			-- a soft glow behind everything: most of its size at once, then it only fades
			name = "glow",
			tex = Lib.MxGlow,
			at = "torso",
			size = { { 0, 1.1 }, { 0.2, 1.6 }, { 1, 1.6 } },
			life = { 0.28 },
			count = 1,
			colour = "yellow",
			bright = 1.2,
			emit = 1,
			transp = { { 0, 0.7 }, { 0.3, 0.85 }, { 1, 1 } },
			z = 0.5,
		},
		{
			-- TSBG "hit": the flipbook burst, four studs, played once in eight frames
			name = "burst",
			tex = Lib.PfHitBurst,
			at = "torso",
			size = { { 0, 0.9 }, { 0.12, 1.9 }, { 1, 1.9 } },
			life = { 0.2 },
			count = 1,
			colour = "white",
			bright = 1.6,
			emit = 0.35,
			transp = { { 0, 0 }, { 0.75, 0 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 2,
		},
		{
			-- the chunky star: a QUICKLY EXPANDING core, under half size to full in two frames, then it fades out
			name = "star",
			tex = Lib.PfChunkStar,
			at = "torso",
			size = { { 0, 0.75 }, { 0.12, 1.7 }, { 1, 1.3 } },
			life = { 0.2 },
			count = 1,
			colour = "hot",
			bright = 2.4,
			emit = 0.45,
			transp = { { 0, 0 }, { 0.35, 0.1 }, { 1, 1 } },
			rot = { -180, 180 },
			z = 2,
			hot = true,
		},
		{
			-- sixteen streaks thrown hard into a heavy drag: a stud out on the first frame, nearly stopped by the sixth
			name = "streaks",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = { { 0, 0.7, 0.08 }, { 0.1, 1.4, 0.15 }, { 0.5, 0.8, 0.1 }, { 1, 0 } },
			life = { 0.2, 0.32 },
			count = 16,
			colour = "white",
			bright = 4,
			emit = 1,
			transp = { { 0, 0 }, { 0.5, 0 }, { 1, 1 } },
			speed = { 14, 20 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.5,
			hot = true,
		},
		{
			-- BURSTING DUST: a few drawn puffs thrown out of the blow into a heavy drag, changing shape as they fade
			name = "dust",
			tex = Lib.VsCartoonSmoke,
			at = "torso",
			size = { { 0, 0.4 }, { 0.15, 0.7, 0.1 }, { 1, 0.72, 0.1 } },
			life = { 0.3, 0.45 },
			count = 5,
			colour = "dust",
			bright = 1,
			emit = 0,
			transp = { { 0, 0.25 }, { 0.5, 0.5 }, { 1, 1 } },
			speed = { 8, 14 },
			drag = 25,
			spread = { 180, 180 },
			rot = { -180, 180 },
			z = 0.8,
		},
		{
			-- SHARDS: a few small solid chips flying with the streaks, a second kind of flying piece
			name = "shards",
			tex = Lib.VsSharpShard,
			at = "torso",
			orient = "along",
			rot = ALONG,
			size = { { 0, 0.2 }, { 0.1, 0.34, 0.06 }, { 0.6, 0.26 }, { 1, 0.2 } },
			life = { 0.25, 0.4 },
			count = 5,
			colour = "hot",
			bright = 2,
			emit = 0.3,
			transp = { { 0, 0 }, { 0.5, 0.1 }, { 1, 1 } },
			speed = { 14, 24 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.4,
		},
		{
			-- MainHit "Sparkles": six small four-point stars thrown hard into a heavy drag
			name = "sparkles",
			tex = Lib.PfSparkle,
			at = "torso",
			size = { { 0, 0.12 }, { 0.093, 0.28, 0.13 }, { 1, 0 } },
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
		-- the last hit, dash and charged punch: more streaks. (MainHit's cracked burst was here until the owner saw "some orange
		-- thing": at this size it flooded the screen with gold. Seen in play 2026-12-05 and removed.)
		{
			name = "more streaks",
			tex = Lib.PfStreak,
			at = "torso",
			orient = "along",
			size = { { 0, 0.8, 0.08 }, { 0.1, 1.6, 0.15 }, { 0.5, 0.9, 0.1 }, { 1, 0 } },
			life = { 0.24, 0.36 },
			count = 10,
			colour = "yellow",
			bright = 4,
			emit = 1,
			transp = { { 0, 0 }, { 1, 0 } },
			speed = { 20, 28 },
			drag = 25,
			spread = { 180, 180 },
			z = 1.5,
			finisher = true,
		},
		{
			name = "more sparkles",
			tex = Lib.PfSparkle,
			at = "torso",
			size = { { 0, 0.15 }, { 0.093, 0.34, 0.14 }, { 1, 0 } },
			life = { 0.25, 0.45 },
			count = 8,
			colour = "hot",
			bright = 5,
			emit = 1,
			speed = { 16, 36 },
			drag = 35,
			spread = { 180, 180 },
			rot = { -90, 90 },
			spin = { -100, 100 },
			z = 1.5,
			finisher = true,
		},
	},
}
