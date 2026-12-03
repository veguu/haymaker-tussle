--!strict
-- Legs - how an R6 fighter stands and steps, as plain maths. Two jobs, both played live (client/LiveLegs) on top of the
-- animations, so every kit's clips follow them:
--
-- bend: the top of an R6 leg is the KNEE, and the foot is never in front of it (the owner, 2026-12-03: "it looks like the
-- character is standing on their HEELS ... please NEVER have the foot in front of the knee"). 113 clips broke it.
--
-- punch, update and pose: a puncher's feet take real steps. A planted foot never moves in the world; the other one lifts,
-- swings past and lands ahead of where the body will be. The game moves a puncher anything from 0 to 10 studs a punch, so no
-- keyed legs can fit: they slid (the owner: "it looks as if the player is just sliding").
--
-- Feet are in studs on the floor plane: x and z in world directions. `heading` is the way the body faces, in radians: 0 looks
-- along -z. Legs and torsos are CFrames in the HumanoidRootPart's space, whose floor is 3 studs down.

-- Roblox's own in the game; Lune's copies when the tests run outside it.
local Vector3: any = Vector3
local CFrame: any = CFrame
if Vector3 == nil then
	local outside = "@lune/roblox"
	local roblox = (require :: any)(outside)
	Vector3, CFrame = roblox.Vector3, roblox.CFrame
end

local Legs = {}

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

Legs.WIDTH = 0.5 -- each foot's distance from the middle
Legs.STANCE = 0.5 -- standing, the right foot is this far back and the left this far forward (the boxing stance)
Legs.REACH = 1.1 -- a step lands this far ahead of the hips
-- A punch is a boxer's shuffle: the back (right) foot comes up first, then the lead (left) foot steps out and lands with the hit.
Legs.BACK = -0.7 -- where the two end up round the spot the punch carries him to
Legs.LEAD = 0.5
Legs.WIDE = 0.6 -- and how far to each side, so the legs stay apart under a turned body
Legs.STRIDE = 1.05 -- but never further ahead of the hips than a leg reaches
Legs.QUICK = 0.105 -- seconds the lead foot takes; the back one is quicker
Legs.CLOSE = 1.05 -- then a back foot left further behind than this is drawn up under him
Legs.BEHIND = 1.4 -- a foot left further behind than this has to come along
Legs.MOVING = 3 -- studs/s: slower than this is standing
Legs.SETTLE = 0.4 -- seconds of standing before the feet tidy up into the stance

local function turned(x: number, z: number, heading: number): (number, number)
	local c, s = math.cos(heading), math.sin(heading)
	return x * c + z * s, -x * s + z * c
end

local function foot(side: number, x: number, z: number, heading: number): Foot
	local hx, hz = turned(side * Legs.WIDTH, side * Legs.STANCE, heading)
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
function Legs.new(x: number, z: number, heading: number): Walker
	return { right = foot(1, x, z, heading), left = foot(-1, x, z, heading), still = 1 }
end

local function lift(f: Foot, seconds: number)
	f.swing, f.fromX, f.fromZ, f.seconds = 0, f.x, f.z, seconds
end

--- A punch was thrown that will carry the body this far (x, z): the feet shuffle in under it.
function Legs.punch(w: Walker, x: number, z: number)
	local back, lead = w.right, w.left
	if lead.swing then -- never both in the air: it lands where it is
		lead.swing, lead.up = nil, 0
	end
	lift(back, Legs.QUICK * 0.8)
	w.follow, w.goal = lead, { x, z }
end

--- One frame. The body is at x, z, moving at vx, vz.
function Legs.update(
	w: Walker,
	dt: number,
	x: number,
	z: number,
	vx: number,
	vz: number,
	heading: number
)
	local speed = math.sqrt(vx * vx + vz * vz)
	local moving = speed >= Legs.MOVING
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
			lift(w.follow, Legs.QUICK)
			w.follow = nil
		elseif w.goal and math.max(behind(right), behind(left)) > Legs.CLOSE then
			lift(if behind(right) > behind(left) then right else left, 0.13)
		elseif moving and not w.goal then
			local last = if behind(right) > behind(left) then right else left
			if behind(last) > Legs.BEHIND then
				lift(last, math.clamp(3 / speed, 0.12, 0.2))
			end
		elseif w.still > Legs.SETTLE then
			w.goal = nil
			for _, f in { right, left } do
				local hx, hz = turned(f.side * Legs.WIDTH, f.side * Legs.STANCE, heading)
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
			local ahead = if moving then Legs.REACH else 0
			local side, back = f.side * Legs.WIDTH, if moving then 0 else f.side * Legs.STANCE
			local hx, hz = turned(side, back, heading)
			local left_ = (1 - u) * f.seconds
			local tx, tz = x + hx + dx * ahead + vx * left_, z + hz + dz * ahead + vz * left_
			if w.goal then
				local fx, fz = turned(0, -1, heading)
				local out = if f.side > 0 then Legs.BACK else Legs.LEAD
				local sx, sz = turned(f.side * Legs.WIDE, 0, heading)
				-- how far ahead of the hips that spot will be as the foot lands
				local ox, oz = w.goal[1] - x - vx * left_, w.goal[2] - z - vz * left_
				out = math.min(out + ox * fx + oz * fz, Legs.STRIDE)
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

Legs.BEND = 0.3 -- studs a standing foot stays behind its knee
Legs.LIFTED = 0.55 -- and this much more in the middle of a step
Legs.KNEE = 0.9 -- how far in front of the middle of the torso a knee may go

local function softMax(a: number, b: number): number
	return (a + b + math.sqrt((a - b) ^ 2 + 0.0225)) / 2
end

local function share(x: number, from: number, to: number): number
	local t = math.clamp((x - from) / (to - from), 0, 1)
	return t * t * (3 - 2 * t)
end

-- How far the lowest corner of a leg is below its middle.
local function drop(leg: any): number
	return math.abs(leg.RightVector.Y) / 2
		+ math.abs(leg.UpVector.Y)
		+ math.abs(leg.LookVector.Y) / 2
end

--- A leg under a foot that is flat at x, z (the root's space) and `up` studs off the floor; `step` is 0 planted to 1 in the
--- middle of a step. The whole leg goes forward and the foot bends back behind the knee, standing on its toes.
function Legs.pose(torso: any, side: number, x: number, z: number, up: number, step: number): any
	local look = torso.LookVector
	local turn = math.clamp(math.atan2(-look.X, -look.Z) * 0.3, -0.45, 0.45) -- the toes turn a little with the hips
	local way = Vector3.new(-math.sin(turn), 0, -math.cos(turn))
	local middle = torso * Vector3.new(0, -1, 0)
	local hip = torso * Vector3.new(0.5 * side, -1, 0)
	local sole = Vector3.new(x, up - 3, z)
	local ahead = (sole - middle):Dot(way)
	local home = (hip - middle):Dot(way) * 0.5
	local knee = math.min(
		softMax(ahead + Legs.BEND + Legs.LIFTED * step, home),
		softMax(ahead + 0.15, Legs.KNEE)
	)
	local tilt = math.asin(math.clamp(knee - ahead, 0.12, 1.75) / 2)
	local axis = way * math.sin(tilt) + Vector3.new(0, math.cos(tilt), 0) -- up the leg
	local front = way * math.cos(tilt) - Vector3.new(0, math.sin(tilt), 0)
	local middleOfLeg = sole + way * 0.5 - front * 0.5 + axis -- the toes hold the floor, and the heel comes up
	return CFrame.fromMatrix(middleOfLeg, front:Cross(axis), axis, -front)
end

--- An animation's leg with its foot brought back behind its knee, if it is standing on its heel. The leg turns about its own
--- middle, so the knee goes forward as far as the foot comes back, and it stays on the floor. A leg that is kicking, or under
--- a body that is bent over or lying down, is left alone.
function Legs.bend(torso: any, leg: any): any
	local axis = leg.UpVector
	local way = Vector3.new(leg.LookVector.X, 0, leg.LookVector.Z)
	if way.Magnitude < 0.1 then
		return leg
	end
	way = way.Unit
	local behind = axis:Dot(way) * 2 -- the foot, behind the knee
	local low = leg.Position.Y - drop(leg) + 3
	local much = share(torso.UpVector.Y, 0.6, 0.85)
		* share(axis.Y, 0.3, 0.6)
		* (1 - share(low, 0.5, 1.2))
	local wanted = softMax(behind, Legs.BEND)
	if much <= 0 or wanted - behind < 0.01 then
		return leg
	end
	local sine = (behind + (wanted - behind) * much) / 2
	local rest = axis - way * axis:Dot(way)
	local leaned = way * sine + rest.Unit * math.sqrt(1 - sine * sine)
	local about = axis:Cross(leaned)
	if about.Magnitude < 1e-5 then
		return leg
	end
	local spin = CFrame.fromAxisAngle(about.Unit, math.asin(math.min(about.Magnitude, 1)))
	local bent = spin * (leg - leg.Position)
	return bent + leg.Position + Vector3.new(0, drop(bent) - drop(leg), 0)
end

return Legs
