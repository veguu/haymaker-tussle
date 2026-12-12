--!strict
-- RoundEndCinematic - the round's end on every screen (design/combat-cinematics-plan.md M4 light version + M5).
-- The camera shots are keyed in Blender (animations/camera/round_end_camera.py) and baked into CameraTracksEclipse;
-- these are the times and sounds around them. CinematicController plays it.

return {
	-- the two baked tracks, in order; the first plays only when the round ended on a credited ring-out
	lastBlowTrack = "RoundEndLastBlow",
	winnerTrack = "RoundEndWinner",
	-- the map's music drops out this fast at RoundOver, leaving silence before the sting
	musicOutSeconds = 0.4,
	-- the winner's sting: "Through the Roof (sting)", APM (Juice on Demand), 1.8 s and done within its first second.
	-- Replaced "Herald of Freedom (Sting 1)" (95493370982599), a 4.9 s brass fanfare the owner found too long and
	-- dramatic (2026-12-11). Picked from 51 APM stings of 4 s or less by length and the ear's "punchy victory jingle"
	-- score; level matched to the old one (it is about 4 dB hotter). Close alternatives: "All It Takes Sting 2"
	-- (9047103106, 2.6 s), "Roll With The Punches (Sting)" (115475565309914, 2.7 s)
	sting = { id = 1840076509, volume = 0.29 },
	-- the sting starts this long after the winner's shots begin (the cut to the legs lands in silence first)
	stingDelay = 0.5,
	-- "<NAME> WINS": shown from this many seconds into the winner's track (the cut to the wide), held after it ends
	wordsAt = 2.6,
	wordsHold = 1.6,
	wordsFade = 0.35,
	-- letterbox bars: each covers this share of the screen's height, and slides in and out this fast
	barShare = 0.11,
	barSlide = 0.25,

	-- M3, your ring-out (victim's screen only): the camera stays behind at the edge on this keyed track
	ringOutTrack = "RingOutStay",
	-- M1's opening (design/combat-cinematics-plan.md M1): the two keyed tracks, how long the arena shot is, the least time
	-- left in Starting worth starting it for (a late joiner), and each map's facing for the arena shot in degrees (0 = the
	-- camera looks toward -Z; to be picked per map on film)
	opening = {
		arenaTrack = "OpeningArena",
		fighterTrack = "OpeningFighter",
		arenaSeconds = 1.4,
		skipUnder = 1.2,
		bearings = { default = 0 },
	},
	-- a standing root's height over the arena's floor: the track's anchor height (RoundService's STAND_HEIGHT)
	standHeight = 3,
	-- the picture drains to about half colour, and comes back, this fast
	drainSaturation = -0.5,
	drainSeconds = 0.3,
	-- the world muffled under the drain: an EqualizerSoundEffect on every sound (dB per band)
	muffle = { high = -24, mid = -8, low = 0 },
	-- the knocker's RING OUT word: shown this long (the ring-out call sound already plays for everyone)
	ringOutWordSeconds = 0.6,

	-- M2, the final two: when the round drops to two fighters
	finalTwo = {
		-- the spectators' two-shot (2 s, keyed): the near version up to this many studs apart, the far one up to
		-- farUpTo; further apart than that, no shot
		nearTrack = "FinalTwoNear",
		farTrack = "FinalTwoFar",
		nearUpTo = 18,
		farUpTo = 40,
		-- the entry beat on every screen: the word, a one-frame white wash (only with Flashes on), one sound
		wordSeconds = 0.9,
		washTransparency = 0.87,
		sound = "last_2",
		-- the duel's light, held until the round ends (a ColorCorrectionEffect on each screen). Per map by its id;
		-- `default` until each map's look is picked from pictures
		grades = {
			default = { tint = Color3.fromRGB(255, 238, 218), contrast = 0.08, saturation = 0.06 },
		},
		gradeIn = 1.0,
		gradeOut = 0.5,
		-- the duel track, one for every map, crossfaded in over `crossfade` (plan M9 point 4): "Center Of Terror",
		-- APM (ACTION ADVENTURE/EPIC DRAMA), 101 s, 152 bpm, steady, no intro; looped over its first 60 bars
		duel = {
			name = "CenterOfTerror",
			id = 1848089497,
			volume = 0.16,
			loopEnd = 94.7,
			crossfade = 1.5,
		},
	},

	-- M9's duck under a launch of your own fighter: down this many dB fast, held, then back
	duck = { db = -3.5, downSeconds = 0.05, holdSeconds = 0.15, upSeconds = 0.5 },

	-- M8a's launch streaks while your own fighter flies, each its own needle: VFX Studio no. 1921 (a still: one solid spindle,
	-- needle upright in a square image, so a label is as wide as it is long). Starting values, judged on film:
	-- rate = streaks a second from the launch speed to fullAt times it; life = seconds each; spawnRadius = where one
	-- is born, as a share of the way from the centre to the screen's edge (the middle stays clear); travel = how much
	-- further out it goes; length = its length as a share of the larger half-screen, stretch = how much longer it
	-- grows; opacity = its peak; flash = the share of its life spent coming in; most = streaks at once
	-- M8a's launch wind: APM "Air Rush Megaploder Atom Smasher Blast 1" (Roblox library, 5.4 s), picked by measuring five APM
	-- air rushes (most "rushing air", least "machine"); not yet heard in game. volume = at the launch speed and at
	-- streaks.fullAt times it; fadeOut = seconds to silence once the launch ends; most = seconds it may play at all
	wind = { id = 1841309235, volume = { 0.25, 0.55 }, fadeOut = 0.35, most = 3 },
	streaks = {
		image = "rbxassetid://11192614305", -- was no. 1753 "line": two cones tip to tip, a gap mid-streak (owner)
		rate = { 18, 55 },
		life = { 0.16, 0.28 },
		spawnRadius = { 0.55, 0.95 },
		travel = 0.35,
		length = { 0.1, 0.24 },
		stretch = 0.4,
		thin = 0.45, -- the needle squeezed to this share of its width (1 = as drawn, soft; 0.4 = crisp; checked in Studio)
		opacity = { 0.45, 0.85 },
		flash = 0.15,
		most = 40,
		strength = { min = 0.35, max = 1 },
		fullAt = 2.5,
		fadeIn = 0.08,
		fadeOut = 0.25,
		grace = 0.15, -- seconds after a knockback before slowing under the launch speed ends it
	},
}
