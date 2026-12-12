--!strict
-- SoundBeat - one sound for a run of hits, not one per hit (the owner, 2026-12-11: "an improtant rule is to not
-- match the sfx with the combat [timings]. especially for like barrages that hit multiple times per ssecond, ahving
-- the sfx match that jsut sounds terrible").
--
-- A special that lands many times (the Boxer's Barrage, the Tempest's Cyclone, the Beast's Maul and Claw Drag, the
-- Dragon's Breath) sends one hit confirmation per beat and per fighter reached. The first hit of the run plays its
-- sound and that sound is left to ring; every hit that follows within GAP seconds of the one before it belongs to
-- the same run and plays nothing. A hit after a longer pause starts a new run. Several fighters struck in the same
-- moment are one run too.

local SoundBeat = {}

-- Seconds of quiet that end a run. The fastest multi-hit special beats every 0.1 s and the slowest every 0.15 s;
-- an M1 string never comes through here (it keeps one sound per press).
SoundBeat.GAP = 0.3

--- Whether a hit at `now` starts a new run and so plays its sound. `lastAt` is when the attacker's previous
--- hit landed (nil: none yet), whether or not that one sounded.
function SoundBeat.starts(now: number, lastAt: number?, gap: number?): boolean
	return lastAt == nil or now - lastAt >= (gap or SoundBeat.GAP)
end

return SoundBeat
