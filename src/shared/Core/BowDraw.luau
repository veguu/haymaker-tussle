--!strict
-- BowDraw - the timing rules of the Archer's bow on screen (Client/Controllers/WeaponController): when the held
-- arrow shows, how far back it is pulled, the moment it leaves, and the path the flight arrow takes. Pure: no
-- engine types, so the rules are tested headless (tests/BowDraw.spec.luau).
--
-- A bow clip (animations/hand/bow_shots.py) has two moments that matter, in the clip's own seconds:
--   nock   the drawing hand has come to the string
--   drawn  the last frame the hand is on the string at full draw; it lets go on the next one
-- Before `nock` there is no arrow. From `nock` to `drawn` the arrow rides the string as it is pulled. At `drawn`
-- the held arrow goes and the flight arrow takes over from exactly where it was.

local BowDraw = {}

export type Phase = "rest" | "pull" | "loosed"

--- Where a bow clip is: its phase, and how much of the pull is done (0 at the nock, 1 at full draw, eased so the
--- arrow starts and settles gently). `time` is nil when no bow clip is playing.
function BowDraw.phase(time: number?, nock: number, drawn: number): (Phase, number)
	if time == nil or time ~= time or time < nock then
		return "rest", 0
	end
	if time >= drawn or drawn <= nock then
		return "loosed", 1
	end
	local share = (time - nock) / (drawn - nock)
	return "pull", share * share * (3 - 2 * share)
end

--- True on the one frame the clip passes `drawn`: the arrow leaves. `before` is the clip's time on the last frame
--- (nil when it was not playing). A clip first seen already past `drawn` counts only within `grace` seconds of it,
--- so a fast swing that crossed between two frames still looses, and a clip met halfway through does not.
function BowDraw.crossed(before: number?, now: number, drawn: number, grace: number): boolean
	if now ~= now or now < drawn then
		return false
	end
	if before == nil then
		return now - drawn <= grace
	end
	-- A clip that started again (its time went back) is a new shot.
	return before < drawn or now < before
end

--- After a shot: true while the NEXT arrow sits on the string at rest. A quick shot ends with the drawing hand back
--- at the string (the clip's `renock` time) and holds it there until it goes home to the guard (`away`), so the
--- fingers never fire an empty string when the next shot follows on. A clip with no `renock` never re-nocks.
function BowDraw.renocked(time: number?, renock: number?, away: number?): boolean
	if time == nil or time ~= time or renock == nil then
		return false
	end
	return time >= renock and (away == nil or time < away)
end

--- True once a clip has played out and is only fading away. A finished track reads time 0 while it fades
--- (measured 2026-11-30: an arrow blinked onto the string for 0.14 s after the fourth shot, whose clip nocks at
--- time 0). `before` is the clip's time on the last frame, `length` the clip's whole length. A clip thrown again
--- from its end also starts at 0, but then it moves on, and this stops being true.
function BowDraw.ended(before: number?, now: number, length: number): boolean
	return before ~= nil and before >= length - 0.08 and now < 0.02
end

--- How far behind the grip the arrow's nock is, for a pull share from BowDraw.phase.
function BowDraw.pull(share: number, restString: number, draw: number): number
	return restString + (draw - restString) * math.clamp(share, 0, 1)
end

--- The way a `Follow` shot flies (Config/KitWeapons Bow.Clips): the level way the body faces (`aheadX`, `aheadZ`, a
--- flat unit direction), tipped up or down to the held arrow's own pitch (`rise`, the up part of the arrow's unit
--- direction). Never quite straight up or down, so it always keeps going the way the body faces. A unit (x, y, z).
function BowDraw.followPitch(aheadX: number, aheadZ: number, rise: number): (number, number, number)
	local up = math.clamp(if rise == rise then rise else 0, -0.95, 0.95)
	local flat = math.sqrt(1 - up * up)
	local length = math.sqrt(aheadX * aheadX + aheadZ * aheadZ)
	if length < 1e-6 then
		return 0, up, -flat
	end
	return aheadX / length * flat, up, aheadZ / length * flat
end

--- A flight arrow `seconds` after release: how far it has gone along its aim, and how far it has dropped. The
--- same motion as the server's arrow (SpecialService PowerArrow: a constant speed along the aim and a steady
--- downward acceleration).
function BowDraw.flight(seconds: number, speed: number, drop: number): (number, number)
	local t = math.max(seconds, 0)
	return speed * t, 0.5 * drop * t * t
end

return BowDraw
