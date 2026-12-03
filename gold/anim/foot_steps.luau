--!strict
-- FootSteps - where a puncher's feet are while the game carries him forward, as plain maths (no Roblox instances).
--
-- A planted foot never moves in the world. The other one lifts, swings past and lands ahead of where the body will be. The
-- game moves a puncher anything from 0 to 10 studs a punch (measured 2026-12-03), so no keyed legs can fit: they slid (the
-- owner: "it looks as if the player is just sliding since none of the legs actually take a step").
--
-- Everything is in studs on the floor plane: x to the right and z to the back, in world directions. `heading` is the way the
-- body faces, in radians: 0 looks along -z.

local FootSteps = {}

export type Foot = {
	x: number, -- where the sole is, in the world
	z: number,
	up: number, -- and how far above the floor
	side: number, -- 1 right, -1 left
	swing: number?, -- 0 to 1 through a step, nil while planted
	fromX: number,
	fromZ: number,
	seconds: number,
}
export type Walker = { right: Foot, left: Foot, still: number, follow: Foot?, goal: { number }? }

FootSteps.WIDTH = 0.5 -- each foot's distance from the middle
FootSteps.STANCE = 0.5 -- standing, the right foot is this far back and the left this far forward (the boxing stance)
FootSteps.REACH = 1.1 -- a step lands this far ahead of the hips
-- A punch is a boxer's shuffle: the back (right) foot comes up first, then the lead (left) foot steps out and lands with the hit.
FootSteps.BACK = -0.7 -- where the two end up round the spot the punch carries him to
FootSteps.LEAD = 0.5
FootSteps.WIDE = 0.6 -- and how far to each side, so the legs stay apart under a turned body
FootSteps.STRIDE = 1.05 -- but never further ahead of the hips than a leg reaches
FootSteps.QUICK = 0.105 -- seconds the lead foot takes; the back one is quicker
FootSteps.CLOSE = 1.05 -- then a back foot left further behind than this is drawn up under him
FootSteps.BEHIND = 2 -- a foot left further behind than this has to come along
FootSteps.MOVING = 3 -- studs/s: slower than this is standing
FootSteps.SETTLE = 0.4 -- seconds of standing before the feet tidy up into the stance

local function turned(x: number, z: number, heading: number): (number, number)
	local c, s = math.cos(heading), math.sin(heading)
	return x * c + z * s, -x * s + z * c
end

local function foot(side: number, x: number, z: number, heading: number): Foot
	local hx, hz = turned(side * FootSteps.WIDTH, side * FootSteps.STANCE, heading)
	return {
		x = x + hx,
		z = z + hz,
		up = 0,
		side = side,
		fromX = 0,
		fromZ = 0,
		seconds = 0.15,
	}
end

--- Both feet in the stance under a body at x, z.
function FootSteps.new(x: number, z: number, heading: number): Walker
	return { right = foot(1, x, z, heading), left = foot(-1, x, z, heading), still = 1 }
end

local function lift(f: Foot, seconds: number)
	f.swing, f.fromX, f.fromZ, f.seconds = 0, f.x, f.z, seconds
end

--- A punch was thrown that will carry the body this far (x, z): the feet shuffle in under it.
function FootSteps.punch(w: Walker, x: number, z: number)
	local back, lead = w.right, w.left
	if lead.swing then -- never both in the air: it lands where it is
		lead.swing, lead.up = nil, 0
	end
	lift(back, FootSteps.QUICK * 0.8)
	w.follow, w.goal = lead, { x, z }
end

--- How high a planted foot's heel comes up when it is this far from under its hip: an R6 leg is 2 studs and can't bend, so a
--- back leg pushes off its toes. `hip` is the hip's height above the floor.
function FootSteps.heel(far: number, hip: number): number
	local reach = 2.45 -- the leg, and the little it may slide out of the hip
	local down = math.sqrt(math.max(reach * reach - far * far, 0.25))
	return math.max(hip - down, 0)
end

--- One frame. The body is at x, z, moving at vx, vz.
function FootSteps.update(
	w: Walker,
	dt: number,
	x: number,
	z: number,
	vx: number,
	vz: number,
	heading: number
)
	local speed = math.sqrt(vx * vx + vz * vz)
	local moving = speed >= FootSteps.MOVING
	w.still = if moving then 0 else w.still + dt
	local dx, dz = turned(0, -1, heading)
	if moving then
		dx, dz = vx / speed, vz / speed
	end
	local right, left = w.right, w.left
	-- how far each foot has been left behind, along the way he is going
	local function behind(f: Foot): number
		return -((f.x - x) * dx + (f.z - z) * dz)
	end
	if w.goal and (x - w.goal[1]) * dx + (z - w.goal[2]) * dz > 0.5 then
		w.goal = nil -- carried on past where the punch was taking him: he is walking now
	end
	if not right.swing and not left.swing then
		if w.follow then
			lift(w.follow, FootSteps.QUICK)
			w.follow = nil
		elseif w.goal and math.max(behind(right), behind(left)) > FootSteps.CLOSE then
			lift(if behind(right) > behind(left) then right else left, 0.13)
		elseif moving and not w.goal then
			local last = if behind(right) > behind(left) then right else left
			if behind(last) > FootSteps.BEHIND then
				lift(last, math.clamp(3 / speed, 0.12, 0.2))
			end
		elseif w.still > FootSteps.SETTLE then
			w.goal = nil
			for _, f in { right, left } do
				local hx, hz = turned(f.side * FootSteps.WIDTH, f.side * FootSteps.STANCE, heading)
				if math.abs(x + hx - f.x) + math.abs(z + hz - f.z) > 0.35 then
					lift(f, 0.17)
					break
				end
			end
		end
	end
	for _, f in { right, left } do
		if f.swing then
			local u = math.min(f.swing + dt / f.seconds, 1)
			-- lands ahead of where the body will be by then, or in the stance if it is standing
			local ahead = if moving then FootSteps.REACH else 0
			local side, back =
				f.side * FootSteps.WIDTH, if moving then 0 else f.side * FootSteps.STANCE
			local hx, hz = turned(side, back, heading)
			local left_ = (1 - u) * f.seconds
			local tx, tz = x + hx + dx * ahead + vx * left_, z + hz + dz * ahead + vz * left_
			if w.goal then
				local fx, fz = turned(0, -1, heading)
				local out = if f.side > 0 then FootSteps.BACK else FootSteps.LEAD
				local sx, sz = turned(f.side * FootSteps.WIDE, 0, heading)
				-- how far ahead of the hips that spot will be as the foot lands
				local ox, oz = w.goal[1] - x - vx * left_, w.goal[2] - z - vz * left_
				out = math.min(out + ox * fx + oz * fz, FootSteps.STRIDE)
				tx, tz = x + sx + vx * left_ + fx * out, z + sz + vz * left_ + fz * out
			end
			local k = u * u * (3 - 2 * u)
			f.x, f.z = f.fromX + (tx - f.fromX) * k, f.fromZ + (tz - f.fromZ) * k
			local far = math.sqrt((tx - f.fromX) ^ 2 + (tz - f.fromZ) ^ 2)
			f.up = math.sin(math.pi * u) * math.clamp(0.2 + far * 0.06, 0.25, 0.4)
			f.swing = u
			if u >= 1 then
				f.swing, f.up = nil, 0
			end
		end
	end
end

return FootSteps
