--!strict
-- RootCarry - root motion for a clip that travels: how far the character's root is carried forward along its facing
-- while the clip plays, so the clip itself can stay over the root.
--
-- WHY. A clip that ends a step ahead of the root (the landing crouch, HardLand: its rise stands the body up 1.45 studs
-- forward) slides the body back to the root when it fades out. Its keying script takes that travel out of the clip and
-- writes it as `carry` (studs forward at each frame, 60 a second; animations/hand/hard_land_blender.py), and the game
-- moves the root by the same amount as the clip plays (Controllers/AnimController), so root plus clip shows exactly
-- what was keyed and nothing slides back. Forward only: the root is never carried backward. A wall ahead stops it.
-- Pure numbers: the controller reads the track's time and does the moving and the raycast.

local RootCarry = {}

local FPS = 60

--- How far the root should have been carried by time `t` (seconds into the clip): the curve read between its frames,
--- held at its ends. No curve, an empty one or a time that is not a number: 0.
function RootCarry.at(curve: { number }?, t: number, fps: number?): number
	if not curve or #curve == 0 or t ~= t then
		return 0
	end
	local frame = math.max(t, 0) * (fps or FPS)
	local below = math.floor(frame)
	if below + 1 >= #curve then
		return curve[#curve]
	end
	local a, b = curve[below + 1], curve[below + 2]
	return a + (b - a) * (frame - below)
end

--- How much further to carry the root now, having carried `carried` already: never backward, never past the curve.
function RootCarry.step(curve: { number }?, t: number, carried: number, fps: number?): number
	local due = RootCarry.at(curve, t, fps) - carried
	return if due > 0 then due else 0
end

--- How far the root may move of `wanted`, with a wall `wall` studs ahead of it (nil: none in reach), keeping `reach`
--- studs from it (the body's front and a little skin). The second value is true when the wall cut it short: the
--- carry stops there for the rest of the clip rather than pressing on into the wall.
function RootCarry.clear(wanted: number, wall: number?, reach: number): (number, boolean)
	if wanted <= 0 or wanted ~= wanted then
		return 0, false
	end
	if wall == nil then
		return wanted, false
	end
	local room = wall - reach
	if room >= wanted then
		return wanted, false
	end
	return math.max(room, 0), true
end

--- Whether a clip has root motion to carry.
function RootCarry.has(curve: { number }?): boolean
	return curve ~= nil and #curve > 0 and curve[#curve] > 0
end

return RootCarry
