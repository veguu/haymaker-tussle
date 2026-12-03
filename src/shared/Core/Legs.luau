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
	step: number, -- how far the knee leads it: 0 planted or stepping back, 1 in the middle of a long step forward
	fromX: number,
	fromZ: number,
	seconds: number,
	out: number, -- where a punch's step lands, from where the punch ends
}
export type Walker = { right: Foot, left: Foot, still: number, goal: { number }? }

Legs.WIDTH = 0.5 -- each foot's distance from the middle
Legs.STANCE = 0.5 -- standing, the right foot is this far back and the left this far forward (the boxing stance)
Legs.REACH = 0.95 -- a step lands this far ahead of the hips
-- A punch is one walking step: the leg on the punching side lifts, comes through and lands with the hit. (It was three quick
-- shuffles. The owner: "it only goes forward, but to take a step you need to go UP and forward".)
Legs.LEAD = 1.25 -- where that foot lands, from the spot the punch carries him to
Legs.BACK = -0.7 -- and where the other one is drawn up to after it
Legs.WIDE = 0.5 -- how far each is to the side
Legs.STRIDE = 1.6 -- a foot never lands further ahead of the hips than this
Legs.STEP = 0.165 -- seconds the step takes: a light punch lands at 10 frames
Legs.CLOSE = 1.25 -- the other foot pushes off once it is this far behind, and comes along
Legs.HIGH = 0.85 -- how far a long step lifts the foot (the bank's walks: 0.4 to 0.6, over three times as long)
Legs.BEHIND = 0.5 -- walking, the foot further behind than this is the next to step
Legs.MOVING = 3 -- studs/s: slower than this is standing
Legs.SETTLE = 0.35 -- seconds of standing before the feet tidy up into the stance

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
		step = 0,
		side = side,
		fromX = 0,
		fromZ = 0,
		seconds = 0.15,
		out = 0,
	}
end

--- Both feet in the stance under a body at x, z.
function Legs.new(x: number, z: number, heading: number): Walker
	return { right = foot(1, x, z, heading), left = foot(-1, x, z, heading), still = 1 }
end

local function lift(f: Foot, seconds: number)
	f.swing, f.fromX, f.fromZ, f.seconds = 0, f.x, f.z, seconds
end

--- A punch was thrown that will carry the body to x, z, with the right hand (side 1) or the left (-1): that leg steps in.
function Legs.punch(w: Walker, x: number, z: number, side: number, heading: number)
	local f, other = w.right, w.left
	if side < 0 then
		f, other = other, f
	end
	if other.swing then -- never both in the air: it lands where it is
		other.swing, other.up, other.step = nil, 0, 0
	end
	lift(f, Legs.STEP)
	w.goal = { x, z }
	-- the body ends up between its feet, so with the other foot still in front this one steps on the spot
	local fx, fz = turned(0, -1, heading)
	f.out = if (other.x - x) * fx + (other.z - z) * fz < -0.1 then Legs.LEAD else Legs.BACK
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
	local pace = math.clamp(2.2 * Legs.REACH / math.max(speed, 0.1), 0.1, 0.34) -- a walking step, at this speed
	for _, f in { right, left } do
		if f.swing then
			if moving and not w.goal then
				f.seconds = math.min(f.seconds, pace)
			end
		elseif (moving or w.goal) and behind(f) > Legs.CLOSE then -- as far back as the leg goes: it pushes off and comes along
			lift(f, if w.goal then 0.16 else pace)
			f.out = Legs.BACK
		end
	end
	if not right.swing and not left.swing then
		if moving and not w.goal then
			local last = if behind(right) > behind(left) then right else left
			if behind(last) > Legs.BEHIND then
				lift(last, pace)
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
				local sx, sz = turned(f.side * Legs.WIDE, 0, heading)
				-- how far ahead of the hips that spot will be as the foot lands
				local ox, oz = w.goal[1] - x - vx * left_, w.goal[2] - z - vz * left_
				local out = math.min(f.out + ox * fx + oz * fz, Legs.STRIDE)
				tx, tz = x + sx + vx * left_ + fx * out, z + sz + vz * left_ + fz * out
			end
			local k = u * u * (3 - 2 * u)
			f.x, f.z = f.fromX + (tx - f.fromX) * k, f.fromZ + (tz - f.fromZ) * k
			local far = math.sqrt((tx - f.fromX) ^ 2 + (tz - f.fromZ) ^ 2)
			-- up first, then forward and down
			f.up = math.sin(math.pi * u ^ 0.8) * math.clamp(0.4 + far * 0.15, 0.45, Legs.HIGH)
			local onward = -(
				(tx - f.fromX) * math.sin(heading) + (tz - f.fromZ) * math.cos(heading)
			)
			f.step = math.sin(math.pi * u) * math.clamp(onward, 0, 1)
			f.swing = u
			if u >= 1 then
				f.swing, f.up, f.step = nil, 0, 0
			end
		end
	end
end

-- The shapes below are measured off the R6 walks in the reference bank (2026-12-03): the toes point straight ahead (0 to 3
-- degrees), no lean to the side, and the top of a stepping leg slides up to 1.3 studs in front of the body. The owner: "why are
-- the legs bending outwards to the sides instead of just going straight forward? also, i dont think the legs move forward enough
-- (not rotationally, i mean POSIITON wise) to read as a step".
Legs.BEND = 0.35 -- studs a standing foot stays behind its knee
Legs.LIFTED = 1 -- and this much more in the middle of a step
Legs.KNEE = 0.55 -- how far in front of the body a knee may go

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

-- The furthest forward a knee may go: a body turned side-on reaches further forward itself.
local function kneeLimit(torso: any): number
	return Legs.KNEE + math.abs(torso.RightVector.Z) + math.abs(torso.LookVector.Z) / 2
end

-- A leg that points straight ahead, its knee `behind` studs in front of its foot, with its middle at the origin.
local function straight(behind: number): any
	local sine = behind / 2
	local cosine = math.sqrt(1 - sine * sine)
	return CFrame.fromMatrix(
		Vector3.new(0, 0, 0),
		Vector3.new(1, 0, 0),
		Vector3.new(0, cosine, -sine),
		Vector3.new(0, sine, cosine)
	)
end

--- A leg under a foot that is flat at x, z (the root's space) and `up` studs off the floor; `step` is 0 planted to 1 in the
--- middle of a step. The whole leg goes forward and the foot bends back behind the knee.
function Legs.pose(torso: any, side: number, x: number, z: number, up: number, step: number): any
	local middle = torso * Vector3.new(0, -1, 0)
	local hip = torso * Vector3.new(0.5 * side, -1, 0)
	local ahead = middle.Z - z
	local home = (middle.Z - hip.Z) * 0.5
	local knee = math.min(
		softMax(ahead + Legs.BEND + Legs.LIFTED * step, home),
		softMax(ahead + 0.15, kneeLimit(torso))
	)
	local leg = straight(math.clamp(knee - ahead, 0.12, 1.75))
	-- the toes hold the floor, and the heel comes up as the leg bends
	return leg + Vector3.new(x, up - 3, z - 0.5) + leg.ZVector * 0.5 + leg.UpVector
end

--- An animation's leg pointed straight ahead with its foot behind its knee. The foot stays where it was keyed and the knee
--- goes forward over it. A leg that is kicking, or under a body that is bent over, lying down or spinning, is left alone.
function Legs.bend(torso: any, leg: any): any
	local axis, look = leg.UpVector, leg.LookVector
	local low = leg.Position.Y - drop(leg) + 3
	local much = share(torso.UpVector.Y, 0.6, 0.85)
		* share(axis.Y, 0.3, 0.6)
		* (1 - share(low, 0.5, 1.2))
		* share(-look.Z / math.max(math.sqrt(look.X ^ 2 + look.Z ^ 2), 0.1), -0.9, 0.3)
	if much <= 0 then
		return leg
	end
	local behind = math.min(softMax(-axis.Z * 2, Legs.BEND), 1.75)
	local sole = leg.Position - axis
	-- the foot comes back only as far as the knee would leave the body
	local over = (torso * Vector3.new(0, -1, 0)).Z - kneeLimit(torso) - (sole.Z - behind)
	local stood = straight(behind)
	stood += Vector3.new(leg.Position.X, sole.Y, sole.Z + math.max(over, 0)) + stood.UpVector
	local bent = leg:Lerp(stood, much)
	return bent + Vector3.new(0, leg.Position.Y - drop(leg) - bent.Position.Y + drop(bent), 0)
end

return Legs
