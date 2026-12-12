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

	-- M8a's launch streaks over the screen while your own fighter flies: VFX Studio no. 758 "ring pull 2", a 4x4
	-- flipbook (cell = one frame's pixels, measured in Studio). Opacity from min at the launch speed to max at fullAt
	-- times it; cover = the streak ring's size in screen sizes (stretched to the screen)
	streaks = {
		image = "rbxassetid://14057339637",
		grid = 4,
		cell = 256,
		fps = 24,
		strength = { min = 0.15, max = 0.3 },
		fullAt = 2.5,
		fadeIn = 0.08,
		fadeOut = 0.25,
		cover = 1.15,
		grace = 0.15, -- seconds after a knockback before slowing under the launch speed ends it
	},
}
