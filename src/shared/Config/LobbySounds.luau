--!strict
-- LobbySounds - the lobby (Cliffside Courtyard)'s music (2026-12-11, owner: "honestly i dont mind music on maps, i think its typical for fighting games";
-- then "ok yeah its fine" to the medieval map's theme and the plan to give every map one). Played by Shared/MapSounds
-- (see Config/CastleSounds for the fields). Picked from Roblox's licensed library (APM) by measurement, not yet judged
-- by ear: design/combat-cinematics-plan.md, M9, says why and lists the runners-up. Volumes are matched by measured
-- loudness to the medieval theme's 0.25.
return {
	music = {
		-- "Not Busy At All A", Sonoton Vanguard (APM, VINYL CHILLHOP): 156 s, relaxed; plays the whole time
		name = "NotBusyAtAll",
		id = 9043991197,
		volume = 0.18,
		loopEnd = 150,
		rise = 2,
		fall = 1.5,
		when = "always",
	},
}
