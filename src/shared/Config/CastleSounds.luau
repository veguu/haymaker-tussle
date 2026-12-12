--!strict
-- CastleSounds - the medieval map's sound (map4s-6, 2026-12-05; his pick "Sound for this map now", the list offered as
-- "all of these, each quiet, you cut what you don't like"). Played by Shared/MapSounds on the life's own clock
-- (Config/CastleLife: 24 frames a second, a 576-frame loop; the dragon's beat and glide repeat every 192 frames, its roar
-- on frames 140 to 182 of each). Every id is a free Creator Store sound used by id (no upload), proven to load in the
-- game with its length measured (work/map4s-6/sfx/report6.txt). Positions are the map's own (Roblox axes, studs from the
-- map's pivot): every source stands 470 to 850 studs from the middle, so the roll-off is long and soft (InverseTapered,
-- full volume within `near`, silent past `far`) and every volume is low: a fight on the floor stays clear.
-- MUSIC: allowed since 2026-12-11 ("honestly i dont mind music on maps, i think its typical for fighting games"; this
-- replaces the 2026-12-05 no-music ruling). `music` is the map's theme: not placed in the world, it starts on FIGHT and rises
-- over `rise` seconds, fades out over `fall` when the round ends, and loops over its first `loopEnd` seconds (the
-- track's own tail is never heard). Picked by measurement, not yet judged by ear (design/combat-cinematics-plan.md M9).
--   beds    loop from the map's start (`start`: seconds into the sound, so copies of one sound are not in step)
--   cues    one-shots at `frames` of the loop (`every`: repeated through it; `cut`: stopped after seconds); `follow = "dragon"`
--           rides with the dragon
--   passes  one-shots when the dragon passes the source's bearing (seen from the middle); `length`: cut after seconds
--   phone   false: left out on phones (fewer voices; phones come at the very end)
return {
	fps = 24,
	loop = 576,
	dragon = { data = "CastleLife", module = "Dragon_1", node = "Dragon" },
	-- "Sword of Fire", Thierry Caroubi (APM, CINEMATIC ODYSSEY), Roblox's licensed library: 115 s, level from its first
	-- second to a 6 s tail. Runners-up: 1845086395 "Crusade", 1840866450 "The Might Of Rome (A)".
	music = {
		name = "SwordOfFire",
		id = 1837222413,
		volume = 0.25,
		loopEnd = 109,
		rise = 2.5,
		fall = 1.5,
	},
	beds = {
		{
			name = "CrowdGreat",
			id = 9119562311,
			length = 51.42,
			volume = 0.16,
			near = 260,
			far = 1150,
			at = { -437, 110, -389 },
		},
		{
			name = "CrowdOld",
			id = 9119562311,
			length = 51.42,
			volume = 0.13,
			near = 260,
			far = 1150,
			at = { 463, 90, 347 },
			start = 17,
		},
		{
			name = "CrowdRoyal",
			id = 9119562311,
			length = 51.42,
			volume = 0.13,
			near = 260,
			far = 1150,
			at = { 440, 110, -453 },
			start = 33,
		},
		{
			name = "FlagsTiltyard",
			id = 9113716663,
			length = 9.5,
			volume = 0.07,
			near = 150,
			far = 900,
			at = { 764, 90, -8 },
			phone = false,
		},
		{
			name = "FlagsKeep",
			id = 9113716663,
			length = 9.5,
			volume = 0.07,
			near = 150,
			far = 900,
			at = { 14, 232, -810 },
			start = 4,
			phone = false,
		},
	},
	cues = {
		{
			name = "Wings",
			id = 9125386815,
			length = 2.56,
			volume = 0.3,
			pitch = 0.55,
			near = 220,
			far = 1300,
			follow = "dragon",
			frames = { 0 },
			every = 192,
		},
		-- his note 2026-12-05 ("obnoxious ... kinda loud too, tone it down"): once a lap (was every 8 s), half the volume (was 0.4),
		-- deeper (was 0.85), cut after 2.6 s, fading sooner (near was 260)
		{
			name = "Roar",
			id = 122225901664901,
			length = 3.37,
			volume = 0.2,
			pitch = 0.72,
			near = 180,
			far = 1300,
			follow = "dragon",
			frames = { 140 },
			cut = 2.6,
		},
		-- the knights gallop frames 36 to 144 and canter back 192 to 432; their lances meet as they pass (frames 75 and 345)
		{
			name = "Hooves",
			id = 108771044697744,
			length = 4.44,
			volume = 0.16,
			near = 180,
			far = 1000,
			at = { 689, 30, -9 },
			frames = { 36, 90, 192, 298, 404 },
		},
		{
			name = "Clash",
			id = 9120801590,
			length = 1.48,
			volume = 0.22,
			near = 200,
			far = 1100,
			at = { 689, 40, -9 },
			frames = { 75, 345 },
		},
		{
			name = "Bell",
			id = 87058958593472,
			length = 6.28,
			volume = 0.16,
			near = 250,
			far = 1300,
			at = { 529, 362, -663 },
			frames = { 0, 288 },
		},
		{
			name = "Smithy",
			id = 9113445305,
			length = 1.43,
			volume = 0.12,
			near = 150,
			far = 950,
			at = { -556, 185, 583 },
			frames = { 20, 58, 96, 308, 346, 384 },
			phone = false,
		},
	},
	passes = {
		{
			name = "CheerGreat",
			id = 9120974911,
			length = 4.61,
			volume = 0.22,
			near = 260,
			far = 1200,
			at = { -437, 110, -389 },
		},
		{
			name = "CheerOld",
			id = 9120974911,
			length = 4.61,
			volume = 0.2,
			near = 260,
			far = 1200,
			at = { 463, 90, 347 },
		},
		{
			name = "CheerRoyal",
			id = 9120974911,
			length = 4.61,
			volume = 0.2,
			near = 260,
			far = 1200,
			at = { 440, 110, -453 },
		},
		{
			name = "Gate",
			id = 9120843503,
			length = 6,
			volume = 0.16,
			near = 200,
			far = 1100,
			at = { 0, 77, -698 },
		},
	},
}
