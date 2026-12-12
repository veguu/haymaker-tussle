--!strict
-- Moves - what the rework's jump, dash, block and combined moves do, as plain maths with no Roblox
-- instances. (design/combat-rework-prompt.md, sections 3 to 6 and 8. Numbers: Config/CombatConfig.)
--
-- Every function takes the section of CombatConfig it reads, so the tests can run them on the real numbers.

-- The same shape as HitRules.Outcome (kept apart so neither module needs the other).
export type Outcome = {
	launch: number,
	hitstun: number,
	stagger: number,
	reach: number,
	width: number,
	wave: boolean,
	arc: number?,
}

local Moves = {}

local function isFinite(n: number): boolean
	return n == n and n ~= math.huge and n ~= -math.huge
end

local function lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

-- No move here grows with how long its key was held (design/no-charge-plan.md, the owner 2026-12-06: "remove the
-- charging boost", "just buff all the movement stuff to accomodate the lack of boosting"). A key may still be held
-- so another key can join it for a combined move (Core/ComboInput).

-- THE JUMP ---------------------------------------------------------------------------------------------

--- A standing jump's upward speed: one height, however long Space was held.
function Moves.standingJump(cfg: any): number
	return cfg.StandingUp
end

--- How strong a takeoff was, 0 to 1, for the slam it may end in: a running jump by its real speed against
--- top speed, a standing one at `standing` (Jump.StandingStrength). A running jump is never weaker than a standing
--- one (2026-12-06: at the one running speed of 50 it read 0.5, under a standing jump's 0.8).
function Moves.takeoffStrength(
	running: boolean,
	speed: number,
	topSpeed: number,
	standing: number
): number
	local least = math.clamp(standing, 0, 1)
	if running then
		if not isFinite(speed) or topSpeed <= 0 then
			return least
		end
		return math.max(math.clamp(speed / topSpeed, 0, 1), least)
	end
	return least
end

-- THE DASH ---------------------------------------------------------------------------------------------

--- A running burst's speed, from the real speed it starts at.
function Moves.burstSpeed(cfg: any, speed: number): number
	local real = if isFinite(speed) then math.max(speed, 0) else 0
	return math.min(cfg.BurstBase + cfg.BurstPerSpeed * real, cfg.BurstMax)
end

--- A standing dash: how far, and how long it takes. One length, however long Q was held.
function Moves.standingDash(cfg: any): (number, number)
	return cfg.StandingDistance, cfg.StandingSeconds
end

--- THE BOOST: the running speed a dash leaves its body at. The larger of the speed it had, the share of the dash's own
--- speed it keeps (`cfg.ExitSpeedShare`), and `cfg.BoostExit` times the running speed; never above `most` (the scale's
--- top). From there Momentum eases it back to the running speed, so the boost always fades.
function Moves.dashExit(
	cfg: any,
	runSpeed: number,
	ownSpeed: number,
	dashSpeed: number,
	most: number
): number
	local own = if isFinite(ownSpeed) then math.max(ownSpeed, 0) else 0
	local kept = if isFinite(dashSpeed) then math.max(dashSpeed, 0) * cfg.ExitSpeedShare else 0
	return math.min(math.max(own, kept, runSpeed * (cfg.BoostExit or 1)), most)
end

-- THE PUSH DASH (design/push-dash-plan.md, 2026-12-07). The owner: "the dash shouldnt be a speed boost, but
-- rather a PUSH in the direction you are going as if you were suddenly propelled. the propulsion must be heavy and
-- also controllable." A dash ADDS speed to the body along its travel; from there the body carries it like any
-- running body (the keys steer and brake it) while a drag that is heavier the faster it goes takes it back to a run.

--- The speed a push takes a body to. Running (`speed` above zero and `standing` false): the push is added to the
--- speed it has, never past `cfg.PushMax` (but a body already faster than that keeps its own speed). From rest:
--- `cfg.StandingPush`.
function Moves.pushSpeed(cfg: any, speed: number, standing: boolean): number
	local real = if isFinite(speed) then math.max(speed, 0) else 0
	if standing then
		return math.max(cfg.StandingPush, real)
	end
	return math.max(math.min(real + cfg.Push, cfg.PushMax), real)
end

--- How fast a pushed body sheds speed, in studs/s per second, going `speed` with a running speed of `run`:
--- `cfg.Drag` plus `cfg.DragPerSpeed` for every stud/s above the run. Heavy at the top, a glide near the run.
function Moves.pushDrag(cfg: any, speed: number, run: number): number
	local over = if isFinite(speed) and isFinite(run) then math.max(speed - run, 0) else 0
	return cfg.Drag + cfg.DragPerSpeed * over
end

--- Seconds for a pushed body (keys held along its travel, so only the drag acts) to fall from `from` to `to`,
--- both above the run. Closed form of dv/dt = -(Drag + DragPerSpeed * (v - run)). 0 when `to` is not below `from`.
function Moves.pushSeconds(cfg: any, from: number, to: number, run: number): number
	if not (isFinite(from) and isFinite(to) and isFinite(run)) or to >= from then
		return 0
	end
	local a, k = cfg.Drag, cfg.DragPerSpeed
	local u0, u1 = math.max(from - run, 0), math.max(to - run, 0)
	if k <= 1e-6 then
		return if a > 0 then (u0 - u1) / a else math.huge
	end
	return math.log((u0 + a / k) / (u1 + a / k)) / k
end

--- How far a pushed body travels while it falls from `from` to `to` (keys held along its travel): what the push
--- adds on top of the run, plus the run itself over that time.
function Moves.pushDistance(cfg: any, from: number, to: number, run: number): number
	local t = Moves.pushSeconds(cfg, from, to, run)
	local a, k = cfg.Drag, cfg.DragPerSpeed
	local u0 = math.max(from - run, 0)
	local over: number
	if k <= 1e-6 then
		over = u0 * t - 0.5 * a * t * t
	else
		-- u(t) = (u0 + a/k) e^(-kt) - a/k
		over = (u0 + a / k) * (1 - math.exp(-k * t)) / k - (a / k) * t
	end
	return run * t + math.max(over, 0)
end

--- THE WALL PUSH-OFF: a pushed body going `speed` (its push's top `pushTo`) has met a wall whose face points along
--- (normalX, normalZ) (out of the wall, toward the body), with the keys held along (inputX, inputZ). It is pushed
--- off the wall the way the keys point if they point away from it by at least `cfg.WallPushMinDot`: returns the
--- new direction and speed. Nil when the keys don't point away (the wall simply stops it).
function Moves.wallPushOff(
	cfg: any,
	speed: number,
	pushTo: number,
	normalX: number,
	normalZ: number,
	inputX: number,
	inputZ: number
): (number?, number?, number?)
	if not (isFinite(inputX) and isFinite(inputZ) and isFinite(normalX) and isFinite(normalZ)) then
		return nil, nil, nil
	end
	local length = math.sqrt(inputX * inputX + inputZ * inputZ)
	local wall = math.sqrt(normalX * normalX + normalZ * normalZ)
	if length < 0.1 or wall < 0.001 then
		return nil, nil, nil
	end
	local dx, dz = inputX / length, inputZ / length
	local away = (dx * normalX + dz * normalZ) / wall
	if away < cfg.WallPushMinDot then
		return nil, nil, nil
	end
	local fast =
		math.max(if isFinite(speed) then speed else 0, if isFinite(pushTo) then pushTo else 0)
	return dx, dz, fast * cfg.WallPushKeep
end

--- THE WALL STICK: does a knocked body going (knockX, knockZ) stay in a wall whose face points along
--- (normalX, normalZ)? Only fast enough (`cfg.WallStickSpeed`) and head-on enough (`cfg.WallStickFacing`).
function Moves.wallSticks(
	cfg: any,
	knockX: number,
	knockZ: number,
	normalX: number,
	normalZ: number
): boolean
	if not (isFinite(knockX) and isFinite(knockZ) and isFinite(normalX) and isFinite(normalZ)) then
		return false
	end
	local speed = math.sqrt(knockX * knockX + knockZ * knockZ)
	local wall = math.sqrt(normalX * normalX + normalZ * normalZ)
	if speed < cfg.WallStickSpeed or wall < 0.001 then
		return false
	end
	local into = -(knockX * normalX + knockZ * normalZ) / (speed * wall)
	return into >= cfg.WallStickFacing
end

--- A HARD LANDING: the share of its running speed a body keeps on landing while falling at `fallSpeed`
--- (studs/s, positive down). `cfg` is CombatConfig.Movement.
function Moves.landingKeep(cfg: any, fallSpeed: number): number
	if not isFinite(fallSpeed) or fallSpeed < cfg.HardLandFallSpeed then
		return 1
	end
	return cfg.HardLandKeep
end

--- A dash's length once a wall `wallDistance` studs along it is counted (nil: nothing in the way). It stops
--- `margin` short of the wall and never goes backwards.
function Moves.clipDash(distance: number, wallDistance: number?, margin: number): number
	if wallDistance == nil then
		return distance
	end
	return math.clamp(wallDistance - margin, 0, distance)
end

--- The aimed propulsion: its launch speed along the aim, and the slam strength its airtime counts as. It is ONE
--- push: gravity has the body from there.
function Moves.propulsion(cfg: any): (number, number)
	return cfg.LaunchSpeed, cfg.Strength
end

--- THE KNOCK LOCK: how long until a knocked fighter may dash or jump again, in seconds; 0 when they may now.
--- `knockSpeed` is how much of the hit's knock is left (studs/s) and `decay` what it loses every second by itself.
--- They are locked while more than `FreeSpeed` of it is left. (Holding against the knock fades it faster than this
--- says, so the real wait can be shorter: ask again each step.)
--- `sinceHit` is how long ago the hit was: the lock never outlasts `MaxSeconds` from the hit, however hard it was.
function Moves.knockWait(
	knock: { FreeSpeed: number, MaxSeconds: number? },
	knockSpeed: number,
	decay: number,
	sinceHit: number?
): number
	if not (knockSpeed > knock.FreeSpeed) then
		return 0 -- (written this way round so a speed that is not a number is "free", never a lock that can't end)
	end
	local wait = (knockSpeed - knock.FreeSpeed) / math.max(decay, 0.001)
	local most = knock.MaxSeconds
	if type(most) == "number" and most == most then
		local gone = if type(sinceHit) == "number" and sinceHit == sinceHit
			then math.max(sinceHit, 0)
			else 0
		wait = math.min(wait, math.max(most - gone, 0))
	end
	return wait
end

--- The SERVER's side of the knock lock: the shortest time after a launch of `launchSpeed` in which a fighter playing
--- fair could be free of it. That is the knock fading as fast as it ever can (`fastestDecay`: its own fade plus what
--- holding against it adds), less a little for lag. The server refuses a dash or jump only inside this time, so it
--- never refuses a client that was right; the client itself keeps the real lock, from its own body's knock.
function Moves.knockLockShortest(
	knock: { FreeSpeed: number, ServerSlack: number, MaxSeconds: number? },
	launchSpeed: number,
	fastestDecay: number
): number
	if not (launchSpeed > knock.FreeSpeed) then
		return 0
	end
	local fair = (launchSpeed - knock.FreeSpeed) / math.max(fastestDecay, 0.001)
	local most = knock.MaxSeconds
	if type(most) == "number" and most == most then
		fair = math.min(fair, most) -- the client's own lock ends there too
	end
	return math.max(fair - knock.ServerSlack, 0)
end

--- How much of its length a dash has covered `u` of the way through its time (0 to 1), as a share from 0 to 1:
--- what `dashSpeedAt`'s curve adds up to. Half way through its time a front-loaded dash is well past half way.
function Moves.dashShareAt(mean: number, exit: number, taper: number, u: number): number
	local done = math.clamp(u, 0, 1)
	if mean <= 0 then
		return done
	end
	local leave = math.min(math.max(exit, 0), mean)
	local power = math.max(taper, 0)
	return (leave * done + (mean - leave) * (1 - (1 - done) ^ (power + 1))) / mean
end

--- The speed a dash should HOLD for the coming `step` seconds so that it is where its curve says when they are
--- over. The body moves at one speed between two movement steps, and those can be far apart on a slow screen;
--- reading the curve at the start of each step (`dashSpeedAt`) is too fast for the whole step, so the dash ran
--- ahead of its curve and arrived early, earlier the slower the screen (measured 2026-12-05: 0.18 s for a 0.22 s
--- dash at 60 frames a second, 0.15 s at 13). This aims at the curve instead, from where the body REALLY is
--- (`travelled`), so an uneven frame is made up on the next one.
--- `seconds` is the dash's whole time, `distance` its whole length, `t` how long it has been going.
--- Never slower than the speed it leaves at, never faster than the curve's own top speed.
function Moves.dashPace(
	mean: number,
	exit: number,
	taper: number,
	seconds: number,
	distance: number,
	t: number,
	travelled: number,
	step: number
): number
	local leave = math.min(math.max(exit, 0), mean)
	local peak = leave + (math.max(taper, 0) + 1) * (mean - leave)
	local ahead = math.max(step, 1 / 240)
	local target = distance
		* Moves.dashShareAt(mean, exit, taper, (t + ahead) / math.max(seconds, 0.001))
	return math.clamp((target - travelled) / ahead, leave, math.max(peak, leave))
end

--- A dash's speed `u` of the way through its time (0 to 1): most of its push at the start, easing down to
--- the speed it leaves at. `mean` is its length over its seconds, and the curve's own mean is exactly that,
--- so the dash covers its length in its time whatever the taper.
function Moves.dashSpeedAt(mean: number, exit: number, taper: number, u: number): number
	local leave = math.min(math.max(exit, 0), mean)
	local power = math.max(taper, 0)
	local peak = leave + (power + 1) * (mean - leave)
	return leave + (peak - leave) * (1 - math.clamp(u, 0, 1)) ^ power
end

-- FREE FLIGHT --------------------------------------------------------------------------------------------
-- Up is positive. A jump is one push off the floor; gravity does the rest, the same going up as coming down.

--- How long a body `height` studs above the floor, moving up at `vyUp` studs/s, takes to reach it under
--- `gravity` (studs/s^2).
function Moves.fallTime(height: number, vyUp: number, gravity: number): number
	if gravity <= 0 then
		return math.huge
	end
	return (vyUp + math.sqrt(vyUp * vyUp + 2 * gravity * math.max(height, 0))) / gravity
end

--- A level-ground jump taken at `up` studs/s upward and `flat` studs/s along the floor: how long it is in
--- the air, how high it peaks, and how far it carries.
function Moves.jumpArc(up: number, flat: number, gravity: number): (number, number, number)
	if gravity <= 0 or up <= 0 then
		return 0, 0, 0
	end
	local seconds = 2 * up / gravity
	return seconds, up * up / (2 * gravity), flat * seconds
end

--- An aim as a unit vector, or nil for nonsense. From the floor (`grounded`) it is lifted to at least
--- `minUp`, so a propulsion always leaves the ground.
function Moves.aim(
	x: number,
	y: number,
	z: number,
	grounded: boolean?,
	minUp: number?
): (number?, number?, number?)
	if not (isFinite(x) and isFinite(y) and isFinite(z)) then
		return nil, nil, nil
	end
	local size = math.sqrt(x * x + y * y + z * z)
	if size < 0.001 then
		return nil, nil, nil
	end
	x, y, z = x / size, y / size, z / size
	if grounded and minUp and y < minUp then
		y = minUp
		local flat = math.sqrt(x * x + z * z)
		local keep = math.sqrt(math.max(1 - y * y, 0))
		if flat < 0.001 then
			return nil, nil, nil
		end
		x, z = x / flat * keep, z / flat * keep
	end
	return x, y, z
end

--- How far the point (px, pz) is from the stretch of floor between (ax, az) and (bx, bz): what a dash
--- that covered that stretch passed within.
function Moves.pathGap(
	ax: number,
	az: number,
	bx: number,
	bz: number,
	px: number,
	pz: number
): number
	local dx, dz = bx - ax, bz - az
	local length = dx * dx + dz * dz
	local t = if length > 1e-6
		then math.clamp(((px - ax) * dx + (pz - az) * dz) / length, 0, 1)
		else 0
	local cx, cz = ax + dx * t, az + dz * t
	return math.sqrt((px - cx) * (px - cx) + (pz - cz) * (pz - cz))
end

-- THE COMBINED MOVES -----------------------------------------------------------------------------------

--- The uppercut's power (a multiple of the kit Uppercut's arc).
function Moves.uppercutPower(cfg: any): number
	return cfg.Power
end

--- What a dash punch does on landing: the dash's speed is carried into it.
function Moves.dashPunch(cfg: any, dashSpeed: number): Outcome
	local speed = if isFinite(dashSpeed) then math.clamp(dashSpeed, 0, cfg.SpeedCredit) else 0
	return {
		launch = cfg.LaunchBase + cfg.LaunchPerSpeed * speed,
		hitstun = cfg.Hitstun,
		stagger = cfg.Stagger,
		reach = 1,
		width = 1,
		wave = false,
	}
end

-- THE SLAM ----------------------------------------------------------------------------------------------

--- How far from its TAKEOFF a voluntary flight may land a slam: one ordinary running jump (JumpDistance, J)
--- for the weakest takeoff, up to twice that for the strongest, never past the arena's cap (MaxRange, A).
--- `commit` is the takeoff's recorded strength, 0 to 1.
function Moves.slamAllowance(cfg: any, commit: number): number
	local share = if isFinite(commit) then math.clamp(commit, 0, 1) else 0
	return math.min(lerp(cfg.JumpDistance, 2 * cfg.JumpDistance, share), cfg.MaxRange)
end

--- Where a slam aimed at (aimX, aimZ) may land, flat. The landing stays inside `allowance` studs of the
--- takeoff point, so travel already spent is spent: a late click, a turn or a new aim buys nothing. A body
--- already at or past its allowance gets a local dive, at most `localDive` studs along the aim (aiming back
--- toward the takeoff is always allowed).
function Moves.slamTarget(
	originX: number,
	originZ: number,
	posX: number,
	posZ: number,
	aimX: number,
	aimZ: number,
	allowance: number,
	localDive: number
): (number, number)
	local dx, dz = aimX - posX, aimZ - posZ
	local distance = math.sqrt(dx * dx + dz * dz)
	if not isFinite(distance) or distance < 0.01 then
		return posX, posZ
	end
	local ux, uz = dx / distance, dz / distance
	local ox, oz = posX - originX, posZ - originZ
	local along = ox * ux + oz * uz
	local outside = ox * ox + oz * oz - allowance * allowance
	local root = along * along - outside
	local reach = localDive
	if outside < 0 then
		reach = -along + math.sqrt(root)
	elseif along < 0 and root >= 0 then
		reach = math.max(-along + math.sqrt(root), localDive)
	end
	local travel = math.min(distance, math.max(reach, 0))
	return posX + ux * travel, posZ + uz * travel
end

--- One step of a dive's sideways steering. (vx, vz) is the flat velocity now; (toX, toZ) the flat offset to
--- the landing point; `timeLeft` the seconds until the floor. The velocity wanted is the one that arrives in
--- that time, never above `maxSpeed` and never above what `accel` can still brake from (speed squared over
--- twice the braking), so it eases off before it overshoots. The change this step is at most `accel` x `dt`:
--- a last-second flick can't swing the dive round.
function Moves.diveSteer(
	vx: number,
	vz: number,
	toX: number,
	toZ: number,
	timeLeft: number,
	accel: number,
	maxSpeed: number,
	dt: number
): (number, number)
	local distance = math.sqrt(toX * toX + toZ * toZ)
	local wantX, wantZ = 0, 0
	if distance > 0.05 then
		local speed =
			math.min(distance / math.max(timeLeft, 0.05), maxSpeed, math.sqrt(2 * accel * distance))
		wantX, wantZ = toX / distance * speed, toZ / distance * speed
	end
	local changeX, changeZ = wantX - vx, wantZ - vz
	local change = math.sqrt(changeX * changeX + changeZ * changeZ)
	local most = accel * math.max(dt, 0)
	if change <= most or change < 1e-6 then
		return wantX, wantZ
	end
	return vx + changeX / change * most, vz + changeZ / change * most
end

export type SlamImpact = {
	tier: string, -- "light", "medium" or "heavy"
	strength: number, -- 0 to 1: the one number the reaction, area, sound, camera and effects all read
	radius: number, -- who it reaches at all
	centre: number, -- inside this it is the full hit
	stun: number,
	stagger: number,
	edgeShare: number, -- share of stun and stagger left at the very edge
	slamDown: boolean, -- a clean heavy centre hit opens a finisher
}

--- A slam's landing. `commit` is the takeoff's recorded strength (real speed, or a standing jump's or propulsion's
--- fixed strength), 0 to 1; `closingSpeed` is how fast the body was going INTO the floor just before contact (studs/s,
--- along the floor's normal). The strength is the LESSER of the two shares, so the heavy tier needs a strong
--- voluntary takeoff AND a hard landing: a long fall alone, or a strong takeoff landed softly, can't reach it.
function Moves.slamImpact(cfg: any, commit: number, closingSpeed: number): SlamImpact
	local setup = if isFinite(commit) then math.clamp(commit, 0, 1) else 0
	local landing = if isFinite(closingSpeed)
		then math.clamp(closingSpeed / cfg.HardLandingSpeed, 0, 1)
		else 0
	local strength = math.min(setup, landing)
	local tier = if strength >= cfg.HeavyAt
		then "heavy"
		elseif strength >= cfg.MediumAt then "medium"
		else "light"
	local numbers = if tier == "heavy"
		then cfg.Heavy
		elseif tier == "medium" then cfg.Medium
		else cfg.Light
	return {
		tier = tier,
		strength = strength,
		radius = numbers.Radius,
		centre = numbers.Centre or numbers.Radius,
		stun = numbers.Stun,
		stagger = numbers.Stagger,
		edgeShare = numbers.EdgeShare or 1,
		slamDown = tier == "heavy",
	}
end

--- What that landing does to someone `distance` studs (flat) from its centre: the stun and stagger they
--- take, and whether it was the centre hit. Nil outside its radius. Strongest at the centre, fading to
--- `edgeShare` at the edge; one result per victim, never a centre hit and an outer hit both.
function Moves.slamHit(impact: SlamImpact, distance: number): (number?, number?, boolean?)
	if not isFinite(distance) or distance > impact.radius then
		return nil, nil, nil
	end
	if distance <= impact.centre then
		return impact.stun, impact.stagger, true
	end
	local out = (distance - impact.centre) / math.max(impact.radius - impact.centre, 0.01)
	local share = lerp(1, impact.edgeShare, math.clamp(out, 0, 1))
	return impact.stun * share, impact.stagger * share, false
end

-- BLOCK AND COUNTER ------------------------------------------------------------------------------------

export type Defence = {
	result: "none" | "block" | "counter" | "break",
	launch: number, -- what still launches the defender
	stagger: number, -- what stagger still reaches them
	hitstun: number,
	shove: number, -- a counter: the one short shove the attacker takes, studs/s
}

--- What ONE incoming contact does to someone who may be guarding, in this order:
---   1. a counter timed just before the impact wins, even against a guard-breaking hit: nothing reaches the
---      defender, and the attacker takes one short shove of its own modest strength (CounterShove, the same
---      whatever the incoming force);
---   2. else a held guard absorbs a blockable hit's launch; a guard-BREAKING hit (`breaksGuard`) beats the
---      guard: it lands in full, with a break stagger on top;
---   3. else the hit lands clean.
--- `counterAt` is when the counter's M1 came (nil: none); the hit lands at `now`. A shove (`fromCounter`) can
--- never itself be blocked or countered, so two counters can't trade it back and forth.
function Moves.defend(
	cfg: any,
	blocking: boolean,
	counterAt: number?,
	now: number,
	launch: number,
	stagger: number,
	hitstun: number,
	breaksGuard: boolean?,
	fromCounter: boolean?,
	credit: number? -- seconds the counter's press spent on its way here: they count toward its startup
): Defence
	if fromCounter or not blocking then
		return { result = "none", launch = launch, stagger = stagger, hitstun = hitstun, shove = 0 }
	end
	-- The counter has its own startup: it catches a hit from CounterStartup after its M1 to CounterWindow.
	local since = if counterAt then now - counterAt else -1
	if
		counterAt
		and since + math.max(credit or 0, 0) >= (cfg.CounterStartup or 0)
		and since <= cfg.CounterWindow
	then
		return { result = "counter", launch = 0, stagger = 0, hitstun = 0, shove = cfg.CounterShove }
	end
	if breaksGuard then
		return {
			result = "break",
			launch = launch,
			stagger = stagger + cfg.BreakStagger,
			hitstun = math.max(hitstun, cfg.BreakHitstun),
			shove = 0,
		}
	end
	return { result = "block", launch = 0, stagger = 0, hitstun = 0, shove = 0 }
end

--- THE GUARD (balance pass 3, 2026-12-11): a held block is not free forever. Every hit it absorbs costs it the hit's
--- stagger (so a heavy class and a heavy hit wear it down faster), and when it runs out the hit that emptied it breaks
--- through as a guard break (Moves.defend's "break": it lands in full and opens the defender). Before this a block
--- absorbed every hit of every kit but the Quake's centre and a heavy slam's, with no cost, so a fighter holding F at
--- the edge could not be rung out at all. `GuardMax` is a full guard; it starts filling again `GuardRegenDelay`
--- seconds after the last hit it took, at `GuardRegenPerSecond`. Without a GuardMax setting a guard never wears.
--- The guard left at `now`, from what it was after its last hit (`guard`, nil: full) at `lastAt`.
function Moves.guardLeft(cfg: any, guard: number?, lastAt: number?, now: number): number
	local most = cfg.GuardMax
	if type(most) ~= "number" or not isFinite(most) or most <= 0 then
		return math.huge
	end
	if guard == nil or lastAt == nil or guard ~= guard then
		return most
	end
	local idle = now - lastAt - (cfg.GuardRegenDelay or 0)
	local regained = if idle > 0 and idle == idle then idle * (cfg.GuardRegenPerSecond or 0) else 0
	return math.clamp(guard + regained, 0, most)
end

--- A blocked hit costing `cost` lands on the guard at `now`. Returns the guard after it and whether it broke. A broken
--- guard is full again afterwards (the break itself is the price). A cost that is negative or not a number is none.
function Moves.guardTake(
	cfg: any,
	guard: number?,
	lastAt: number?,
	now: number,
	cost: number
): (number, boolean)
	local left = Moves.guardLeft(cfg, guard, lastAt, now)
	if left == math.huge then
		return left, false
	end
	local spent = if type(cost) == "number" and isFinite(cost) and cost > 0 then cost else 0
	if left - spent <= 0 then
		return cfg.GuardMax, true
	end
	return left - spent, false
end

--- The speed to play the guard-break clip at so it lasts the defender's real stun (`stun` seconds): the clip's
--- keyed length over the stun, held within the block config's BreakClipSpeedMin..Max. Anything not a positive
--- finite stun plays it at its own pace.
function Moves.breakClipSpeed(cfg: any, stun: any): number
	if type(stun) ~= "number" or not isFinite(stun) or stun <= 0 then
		return 1
	end
	return math.clamp(cfg.BreakClipSeconds / stun, cfg.BreakClipSpeedMin, cfg.BreakClipSpeedMax)
end

-- CLASSES ----------------------------------------------------------------------------------------------

--- The class profile of this name, or the default one for anything else.
function Moves.class(classes: any, name: any): any
	local found = if type(name) == "string"
			and name ~= "Default"
			and name ~= "Order"
		then classes[name]
		else nil
	return if type(found) == "table" then found else classes[classes.Default]
end

--- A punch's outcome as this class throws it. `ceiling` (Config/CombatConfig.Punch.LaunchCeiling) is the hardest any punch of the M1 family may launch, after the
--- class's own strength: left out, there is none.
function Moves.classOutcome(profile: any, outcome: Outcome, ceiling: number?): Outcome
	local launch = outcome.launch * profile.Launch
	if type(ceiling) == "number" and ceiling == ceiling and ceiling >= 0 then
		launch = math.min(launch, ceiling)
	end
	return {
		launch = launch,
		hitstun = outcome.hitstun * profile.Hitstun,
		stagger = outcome.stagger * profile.Stagger,
		reach = outcome.reach * profile.Reach,
		width = outcome.width * profile.Width,
		wave = outcome.wave,
		arc = profile.Arc,
	}
end

return Moves
