--!strict
-- QClip - which part of a Q move's own clip shows when its run ends, pure Luau
-- (design/kits/ringout_mobility_anims_v1.md, section 6; agreed by the owner 2026-12-07).
--
-- WHY: each Q clip is keyed to its run's shape (Core/QShape), so when the run goes its whole way the clip simply
-- plays at real speed. A run can also end early: a wall, a landing, a stun. Then the body has stopped while the clip
-- would still show it flying. The clip jumps to its `free` frame instead, where the arrival starts, so the arrival
-- and recovery begin when the body really stops. A clip whose frames after `free` run on into the Sprint (the Jet
-- Dash, `early = "stop"`) has no arrival to jump to: cut short, it fades out instead (no one-frame jump of the
-- limbs). A stun or a knock takes the body away from the clip altogether.

local QClip = {}

export type Clip = { strike: number?, free: number?, seconds: number, early: string? }

-- How long a clip with `early = "stop"` takes to fade out when its run is cut short (seconds).
QClip.EarlyStopFade = 0.15

--- What the clip does when its run ends for `reason` (MovementController's flight: "arrived", "landed", "contact",
--- "blocked", "stunned", "knocked") while it is at `at` seconds. Returns "keep" (play on), "jump" with the time to
--- jump to, or "stop" with the fade time (nil: the controller's own quick fade).
function QClip.onRunEnd(clip: Clip, reason: string, at: number): (string, number?)
	if reason == "stunned" or reason == "knocked" then
		return "stop", nil
	end
	if reason == "arrived" or clip.free == nil then
		return "keep", nil
	end
	local free = clip.free :: number
	if at < free then
		if clip.early == "stop" then
			return "stop", QClip.EarlyStopFade
		end
		return "jump", free
	end
	return "keep", nil
end

-- How long a Q run outlasts its shape (SpecialController.runT): a little time at the end speed.
QClip.FlightExtra = 0.05

--- The frame (60 a second) a build-shaped run ends on, from the clip's strike and the shape's length: where the
--- clip's travel must end and its arrival begin. `extra` is how long the flight outlasts its shape.
function QClip.travelEnd(strike: number, shapeSeconds: number, extra: number?): number
	return (strike + shapeSeconds + (extra or QClip.FlightExtra)) * 60
end

return QClip
