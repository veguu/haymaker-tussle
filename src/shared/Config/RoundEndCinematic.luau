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
	-- the winner's sting: "Herald of Freedom (Sting 1)", APM (BRASS & GLORY), a brass fanfare that rings out by 6 s
	sting = { id = 95493370982599, volume = 0.45 },
	-- the sting starts this long after the winner's shots begin (the cut to the legs lands in silence first)
	stingDelay = 0.5,
	-- "<NAME> WINS": shown from this many seconds into the winner's track (the cut to the wide), held after it ends
	wordsAt = 2.6,
	wordsHold = 1.6,
	wordsFade = 0.35,
	-- letterbox bars: each covers this share of the screen's height, and slides in and out this fast
	barShare = 0.11,
	barSlide = 0.25,
}
