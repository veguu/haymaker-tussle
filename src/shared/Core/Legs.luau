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
	drag: number, -- 0 to 1: how much the toes are being pulled along behind him
	fromUp: number, -- how high the foot already was as this step began
	through: number, -- 1 while it walks through after a punch, to its place in the stance; 0 for a walking step
}
export type Walker = {
	right: Foot,
	left: Foot,
	goal: { number }?, -- where a punch is taking the body
	home: boolean, -- the punch is over: back to the stance
	since: number, -- seconds since the last punch
	follow: boolean, -- a punch was thrown, and he has not walked off since
	turn: number, -- how far the torso has turned in it
	lag: { number }, -- what the body still has to travel to the eye, in two soft stages (x, z, x, z)
	bob: number,
	drift: number, -- how far the body has really been moved forward, settling after a string (Legs.settleStep)
	driftTo: number?, -- how far it is to go: set as the settling starts, nil until then
	driftX: number, -- and which way (the heading he settled facing)
	driftZ: number,
}

Legs.WIDTH = 0.5 -- each foot's distance from the middle
Legs.STANCE = 0.5 -- standing, the right foot is this far back and the left this far forward (the boxing stance)
Legs.REACH = 0.95 -- a walking step lands this far ahead of the hips
-- A PUNCH IS ONE MOVE OF BOTH LEGS, in time with the torso: the leg on the punching side comes through while the other is left
-- behind, and both are still together. Measured over 57 punches in the owner's inventory: the legs speed up at the same moment
-- (0.94 of 1), follow the torso's own curve (0.97) and take 13 frames. Taking turns, one leg after the other, was what made it
-- look "like a robot shifting between legs".
Legs.LEAD = 1.1 -- where the foot that comes through lands, from the spot the punch carries him to
Legs.SPOT = 0.75 -- or, with nobody to step to: a short step, which it can stay in
Legs.BACK = -0.7 -- or, stepping on the spot, where it goes back to
Legs.UNDER = 0 -- or the standing foot of a kick
Legs.STEP = 0.2 -- seconds that takes
Legs.STRIDE = 1.5 -- a foot never lands further ahead of the hips than this
Legs.TRAIL = 1.15 -- the other foot is left this far behind him, and from there its toes come along
Legs.HIGH = 0.8 -- how far a long step lifts the foot
Legs.BEHIND = 0.5 -- walking, the foot further behind than this is the next to step
Legs.LOOSE = 0.3 -- standing, a foot this near its place in the stance is left where it is
-- Settling into the stance after a string, a foot already ahead of its place stays planted: only a foot behind its place
-- steps, and only forward (the owner, 2026-12-06: "the legs going back and forward at the end is a little weird, choose
-- one, preferrable just ssticking to the walk forward"). And the body comes with it ("only the leg follows, rest of the body
-- stays"), and it REALLY moves (the owner: "A, really move"): as the settling starts, the body is moved forward by as far as
-- the front foot is ahead of its place (up to this many studs), eased in (Legs.settleStep, which the body's owner applies: a
-- player's own client, the server for a bot), so the foot left behind steps through to the front and the body ends between
-- the feet, like a real step. Nothing moves back: a punch or walking off just ends it. Only straight after a punch.
Legs.SETTLE_BODY = 1.2
Legs.SETTLE_EASE = 7 -- how fast the body follows (per second, exponential)
Legs.SETTLE_WITHIN = 1.2 -- seconds after a punch the settling can still start (not after a walk)
Legs.SETTLE_BOT = 0.9 -- a bot's settling step (the server has no feet to measure: about what a player's comes to)
Legs.SETTLE_BOT_FROM = 0.4 -- seconds after its punch a bot's begins (a player's begins as the torso turns back)
Legs.MOVING = 3 -- studs/s: slower than this is standing
Legs.AIRBORNE = 0.6 -- a foot this far above the floor isn't standing anywhere
-- AFTER A PUNCH he follows whoever he knocked back. The foot that stepped stays, the body carries on over it and the other foot
-- walks through to its place in the stance, in one arc: never a rushed walking step that overshoots and is pulled back (the owner,
-- 2026-12-03: "it would probably be more natural if the rest of the body followed the step forward rather than suddenly bringing
-- the leg back"; then "snaps into place sorta. not smooth like actual step").
Legs.THROUGH = 0.32 -- seconds that takes
Legs.THROUGH_FROM = 0.26 -- it sets off this long after the punch was thrown, once the body moves on past where that took it
Legs.THROUGH_HIGH = 0.55 -- and how far it lifts the foot
Legs.FOLLOW_SECONDS = 1 -- this long after a punch, moving slower than FOLLOW_SPEED (studs/s), he is still following
Legs.FOLLOW_SPEED = 15
Legs.COAST = 0.6 -- he is slowing down: the share of his speed he will keep, on the way to where he stops

local function turned(x: number, z: number, heading: number): (number, number)
	local c, s = math.cos(heading), math.sin(heading)
	return x * c + z * s, -x * s + z * c
end

-- Eases that start and stop with no jolt at all: nothing about a leg may begin or end suddenly.
local function ease(u: number): number
	return u * u * u * (u * (u * 6 - 15) + 10)
end
local function bump(u: number): number
	return math.sin(math.pi * u) ^ 2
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
		drag = 0,
		fromUp = 0,
		through = 0,
	}
end

--- Both feet in the stance under a body at x, z.
function Legs.new(x: number, z: number, heading: number): Walker
	return {
		right = foot(1, x, z, heading),
		left = foot(-1, x, z, heading),
		home = false,
		since = 9,
		follow = false,
		turn = 0,
		lag = { 0, 0, 0, 0 },
		bob = 0,
		drift = 0,
		driftTo = nil,
		driftX = 0,
		driftZ = 0,
	}
end

--- Where a foot starts walking from: the spot the animation has it on. One still in the air (a kick the next punch cuts short)
--- has no spot yet. It comes down to its own place in the stance, not out where the kick reached: planted there, the leg was
--- 2 studs off his hip for a whole punch (the owner, 2026-12-04: "one of the legs goes way too far").
function Legs.startFrom(f: Foot, x: number, z: number, up: number)
	if up < Legs.AIRBORNE then
		f.x, f.z = x, z
	end
end

local function lift(f: Foot, seconds: number)
	f.swing, f.fromX, f.fromZ, f.fromUp, f.seconds, f.through = 0, f.x, f.z, f.up, seconds, 0
end

--- A punch was thrown that will carry the body to x, z, with the right hand (side 1) or the left (-1): that leg comes through.
--- A kick: `side` is the standing leg's, and it steps in right under him.
function Legs.punch(w: Walker, x: number, z: number, side: number, heading: number, kick: boolean?)
	local f, other = w.right, w.left
	if side < 0 then
		f, other = other, f
	end
	other.swing, other.step = nil, 0 -- wherever it was going, it is the one being left behind now
	other.drag = math.max(other.drag, math.min(other.up / 0.3, 1)) -- and comes down softly
	lift(f, Legs.STEP)
	w.goal, w.home, w.since, w.turn, w.follow = { x, z }, false, 0, 0, true
	w.driftTo, w.drift = nil, 0 -- a new punch: whatever settling there was is over, and stays
	-- the body ends up between its feet, so with the other foot still in front this one steps on the spot
	local fx, fz = turned(0, -1, heading)
	f.out = if kick
		then Legs.UNDER
		elseif (other.x - x) * fx + (other.z - z) * fz < -0.1 then Legs.SPOT
			+ (Legs.LEAD - Legs.SPOT)
				* math.clamp((x - f.fromX) * fx + (z - f.fromZ) * fz, 0, 1)
		else Legs.BACK
end

--- The legs go back to the stance as the torso does: call it each frame with the torso's CFrame.
function Legs.watch(w: Walker, dt: number, torso: any)
	local turn = math.abs(math.atan2(-torso.LookVector.X, -torso.LookVector.Z))
	w.since += dt
	w.turn = math.max(w.turn, turn)
	if w.since > 0.34 and turn < w.turn * 0.8 then -- a chain's next punch comes before that
		w.home = true
	end
end

--- Where the body is SEEN, from where the game has it: x, z and how far up. A punch pushes the body at full speed from its first
--- frame and stops it dead on another; to the eye it gathers way and settles, up to a stud behind and there by the hit. (With it
--- the legs and torso of our punches keep time as the owner's animations do: 0.93 and 0.91 of 1, from 0.74 and 0.79.) A walking
--- body rises as its legs pass, a moment after them, as in the bank's walks.
function Legs.ride(w: Walker, dt: number, vx: number, vz: number): (number, number, number)
	local lag = w.lag
	if w.goal then
		lag[1] += vx * dt
		lag[2] += vz * dt
	end
	local soft = 1 - math.exp(-dt * 40)
	for axis = 1, 2 do
		local passed = lag[axis] * soft
		lag[axis] -= passed
		lag[axis + 2] = (lag[axis + 2] + passed) * (1 - soft)
	end
	local lifted = if w.goal then 0 else math.max(w.right.up, w.left.up)
	w.bob += (lifted * 0.2 - w.bob) * (1 - math.exp(-dt * 20))
	return -lag[1] - lag[3], -lag[2] - lag[4], w.bob
end

--- Settling after a string: how far to move the body this frame (x, z), eased in. The body's owner moves it by that (a player's
--- own client, the server for a bot); everyone else just sees it move.
function Legs.settleStep(w: Walker, dt: number): (number, number)
	local to = w.driftTo
	if not to or to <= w.drift then
		return 0, 0
	end
	local delta = (to - w.drift) * (1 - math.exp(-dt * Legs.SETTLE_EASE))
	if to - w.drift - delta < 0.005 then
		delta = to - w.drift
	end
	w.drift += delta
	return w.driftX * delta, w.driftZ * delta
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
	local fx, fz = turned(0, -1, heading)
	local dx, dz = fx, fz
	if moving then
		dx, dz = vx / speed, vz / speed
	end
	local right, left = w.right, w.left
	-- how far each foot has been left behind, along the way he is going
	local function behind(f: Foot): number
		return -((f.x - x) * dx + (f.z - z) * dz)
	end
	local past = if w.goal then (x - w.goal[1]) * dx + (z - w.goal[2]) * dz else 0
	if w.goal and (w.home or past > if w.since > Legs.THROUGH_FROM then 0.1 else 0.5) then
		w.goal = nil -- over, or carried on past where the punch was taking him: he is walking now
	end
	local pace = math.clamp(2.2 * Legs.REACH / math.max(speed, 0.1), 0.1, 0.34) -- a walking step, at this speed
	if speed >= Legs.FOLLOW_SPEED and not w.goal or w.since > Legs.FOLLOW_SECONDS then
		w.follow = false -- he is off somewhere: walking, or running
	end
	if moving and w.driftTo then
		w.driftTo = w.drift -- walking off: the settling stops where it got to
	end
	if moving and not w.goal and w.follow then
		w.home = false
		for _, f in { right, left } do
			local other = if f == right then left else right
			-- how far it is from its place in the stance; the second foot sets off while the first is still on its way
			local short = behind(f) - f.side * Legs.STANCE
			if
				short > 0.4
				and not f.swing
				and (if other.swing then other.swing > 0.5 else behind(f) >= behind(other))
			then
				lift(f, Legs.THROUGH)
				f.through = 1
			end
		end
	elseif moving and not w.goal then
		w.home = false
		local last = if behind(right) > behind(left) then right else left
		for _, f in { right, left } do
			if f.swing then
				f.seconds = math.min(f.seconds, pace)
			elseif
				behind(f) > Legs.TRAIL
				or (f == last and behind(f) > Legs.BEHIND and not right.swing and not left.swing)
			then
				lift(f, pace)
			end
		end
	elseif w.home and not w.goal then
		if w.driftTo == nil and w.since > Legs.SETTLE_WITHIN then
			w.driftTo = 0 -- long after any punch (a walk that stopped): no settling step
		elseif w.driftTo == nil then
			local most = 0
			for _, f in { right, left } do
				local px, pz = turned(f.side * Legs.WIDTH, f.side * Legs.STANCE, heading)
				most = math.max(most, (f.x - x - px) * fx + (f.z - z - pz) * fz)
			end
			w.driftTo, w.driftX, w.driftZ =
				if most > Legs.LOOSE then math.min(most, Legs.SETTLE_BODY) else 0, fx, fz
		end
		-- back to the stance: the second foot sets off while the first is still on its way
		for _, f in { right, left } do
			local hx, hz = turned(f.side * Legs.WIDTH, f.side * Legs.STANCE, heading)
			local other = if f == right then left else right
			local far = math.abs(x + hx - f.x) + math.abs(z + hz - f.z)
			-- how far in front of its place it is, and whether it is still on its own side of him (turned round on the
			-- spot, a foot can be "in front" on the wrong side: that one steps as before, or the legs would cross)
			local ahead = (f.x - x - hx) * fx + (f.z - z - hz) * fz
			local ownSide = f.side * ((f.x - x) * -fz + (f.z - z) * fx) > 0.1
			if
				not f.swing
				and far > Legs.LOOSE
				and (ahead < Legs.LOOSE or not ownSide)
				and (not other.swing or other.swing > 0.45)
			then
				lift(f, 0.26)
			end
		end
	end
	for _, f in { right, left } do
		if f.swing then
			local u = math.min(f.swing + dt / f.seconds, 1)
			local left_ = (1 - u) * f.seconds
			-- lands ahead of where the body will be by then, or in the stance if it is standing
			local ahead = if moving then Legs.REACH else 0
			local hx, hz =
				turned(f.side * Legs.WIDTH, if moving then 0 else f.side * Legs.STANCE, heading)
			local tx, tz = x + hx + dx * ahead + vx * left_, z + hz + dz * ahead + vz * left_
			if not w.follow then
				f.through = math.max(f.through - dt * 6, 0) -- he didn't stop after all: it becomes a walking step
			end
			if f.through > 0 and not w.goal then
				local px, pz = turned(f.side * Legs.WIDTH, f.side * Legs.STANCE, heading)
				local rest = left_ * Legs.COAST
				tx += (x + px + vx * rest - tx) * f.through
				tz += (z + pz + vz * rest - tz) * f.through
			end
			if w.goal then
				local sx, sz = turned(f.side * Legs.WIDTH, 0, heading)
				-- how far ahead of the hips that spot will be as the foot lands
				local ox, oz = w.goal[1] - x - vx * left_, w.goal[2] - z - vz * left_
				-- (a kick's standing foot stays under him, even when someone stops him short)
				local most = if f.out == Legs.UNDER then Legs.UNDER + 0.2 else Legs.STRIDE
				local out = math.min(f.out + ox * fx + oz * fz, most)
				tx, tz = x + sx + vx * left_ + fx * out, z + sz + vz * left_ + fz * out
			end
			-- a walking leg swings evenly (the bank's do); a punch's gathers and settles
			local k = if w.goal
				then ease(u)
				else (0.6 * u * u * (3 - 2 * u) + 0.4 * (1 - math.cos(math.pi * u)) / 2)
			f.x, f.z = f.fromX + (tx - f.fromX) * k, f.fromZ + (tz - f.fromZ) * k
			local far = math.sqrt((tx - f.fromX) ^ 2 + (tz - f.fromZ) ^ 2)
			local onward = (tx - f.fromX) * fx + (tz - f.fromZ) * fz
			-- up first, then forward and down
			f.up = bump(if w.goal then u ^ 0.85 else u)
				* math.clamp(
					0.12 + far * 0.25,
					0.15,
					if f.through > 0 then Legs.THROUGH_HIGH else Legs.HIGH
				)
			f.up += f.fromUp * (1 - ease(u))
			f.step = bump(u) * math.clamp(onward, 0, 1)
			f.swing = u
			if u >= 1 then
				f.swing, f.up, f.step = nil, 0, 0
			end
		elseif w.goal then
			-- left behind: past TRAIL its toes come along, gathering way and losing it softly
			local over = math.max(behind(f) - Legs.TRAIL, 0)
			local pull = over * (1 - math.exp(-dt * 22))
			f.x, f.z = f.x + dx * pull, f.z + dz * pull
			f.drag += (math.min(over * 1.5, 1) - f.drag) * (1 - math.exp(-dt * 16))
			f.up = f.drag * 0.3
		elseif f.drag > 0 then
			f.drag = math.max(f.drag - dt * 6, 0)
			f.up = f.drag * 0.3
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

-- The larger of two, turning from one to the other over about `soft` studs: a corner in here is a snap in the leg.
local function softMax(a: number, b: number, soft: number?): number
	return (a + b + math.sqrt((a - b) ^ 2 + (soft or 0.15) ^ 2)) / 2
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
	local knee = softMax(ahead + Legs.BEND + Legs.LIFTED * step, home, 0.6)
	local limit = softMax(ahead + 0.15, kneeLimit(torso), 0.4)
	knee = -softMax(-knee, -limit, 0.5) -- no further out than the body allows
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
