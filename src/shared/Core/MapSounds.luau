--!strict
-- MapSounds (Core) - the pure rules behind a map's sound (Shared/MapSounds; the medieval map first, map4s-6, 2026-12-05):
-- when a looping clock has passed a cue's frame, and when something circling the map has passed a bearing.
-- Specs: tests/MapSounds.spec.luau.

local MapSounds = {}

--- Whether frame `at` was passed going from `prev` to `now` on a loop of `loop` frames (the step may wrap past the loop's
--- end). A step of half a loop or more is a jump (the clock was reset, the map came back): nothing fires.
function MapSounds.crossed(prev: number, now: number, at: number, loop: number): boolean
	local step = (now - prev) % loop
	if step <= 0 or step >= loop / 2 then
		return false
	end
	local d = (at - prev) % loop
	return d > 0 and d <= step
end

--- Whether the clock, read for the first time at `now`, is on frame `at` or less than one frame past it. `crossed` needs
--- a step, so without this a cue on the very frame the map starts at (frame 0: the opening wing and bell) is missed
--- until the loop comes round again.
function MapSounds.entered(now: number, at: number, loop: number): boolean
	return (now - at) % loop < 1
end

--- A cue's frames: `frames` as given, and with `every` each repeated through the loop (0 <= frame < loop).
function MapSounds.frames(frames: { number }, every: number?, loop: number): { number }
	local out = {}
	for _, f in frames do
		if every and every > 0 then
			local k = f % every
			while k < loop do
				table.insert(out, k)
				k += every
			end
		else
			table.insert(out, f % loop)
		end
	end
	table.sort(out)
	return out
end

--- Whether the map's theme plays in round phase `phase` (Server/RoundService's ReplicatedStorage.HT_RoundState "Phase"):
--- from FIGHT until the round is over. The countdown before it stays quiet, and so do the round's end and the lobby
--- (design/combat-cinematics-plan.md, M9). `when = "always"` (the lobby's music) plays whatever the round is doing.
function MapSounds.musicOn(phase: any, when: any): boolean
	if when == "always" then
		return true
	end
	return phase == "Fighting"
end

local TAU = 2 * math.pi

local function wrap(a: number): number
	return (a + math.pi) % TAU - math.pi
end

--- Whether a bearing (radians) moving from `prev` to `now` passed `az`, either way round; a step of a quarter turn or
--- more is a jump and fires nothing.
function MapSounds.passed(prev: number, now: number, az: number): boolean
	local step = wrap(now - prev)
	if step == 0 or math.abs(step) >= math.pi / 2 then
		return false
	end
	local d = wrap(az - prev)
	if step > 0 then
		return d > 0 and d <= step
	end
	return d < 0 and d >= step
end

--- The bearing (radians) of a point from a middle, in the ground plane (x, z).
function MapSounds.bearing(x: number, z: number): number
	return math.atan2(z, x)
end

return MapSounds
