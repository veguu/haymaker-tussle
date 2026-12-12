--!strict
-- The rework's jump, dash, block, combined moves, Bloodlust and classes (design/combat-rework-prompt.md,
-- sections 3 to 8), checked against the real numbers in Config/CombatConfig.
local Bloodlust = require("../src/shared/Core/Bloodlust")
local Moves = require("../src/shared/Core/Moves")
local HitRules = require("../src/shared/Core/HitRules")
local CombatConfig = require("../src/shared/Config/CombatConfig")

local C = CombatConfig :: any
local BL: Bloodlust.Settings = C.Bloodlust

local function near(a: number, b: number, tolerance: number?): boolean
	return math.abs(a - b) <= (tolerance or 1e-6)
end

return {
	["no move reads how long its key was held (design/no-charge-plan.md)"] = function()
		assert(Moves.charge == nil and Moves.chargedDash == nil, "the charge maths is gone")
		assert(
			C.Dash.BoomCharge == nil,
			'the sonic-boom dash is gone (the owner: "were removing that tp dash")'
		)
		assert(C.Camera.ChargeFovMax == nil, "and the view no longer narrows for a charge")
	end,

	["a standing jump is one height, buffed past the old tap, and a takeoff's strength is recorded"] = function()
		assert(Moves.standingJump(C.Jump) == C.Jump.StandingUp)
		assert(
			C.Jump.StandingUp > 55,
			"higher than the old tap's 55 (the owner: buff the movement)"
		)
		assert(
			near(Moves.takeoffStrength(true, 90, 100, 0.8), 0.9),
			"a running jump by its real speed"
		)
		assert(
			Moves.takeoffStrength(true, 50, 100, 0.8) == 0.8,
			"but never weaker than a standing jump"
		)
		assert(Moves.takeoffStrength(true, 500, 100, 0.8) == 1)
		assert(
			Moves.takeoffStrength(false, 500, 100, C.Jump.StandingStrength)
				== C.Jump.StandingStrength,
			"a standing one at its own fixed strength"
		)
		assert(Moves.takeoffStrength(false, 0, 100, 3) == 1, "never past 1")
	end,

	["the running burst grows with real speed; the standing dash is one length, past the old tap's"] = function()
		assert(Moves.burstSpeed(C.Dash, 0) == C.Dash.BurstBase)
		assert(Moves.burstSpeed(C.Dash, 75) > Moves.burstSpeed(C.Dash, 35))
		assert(Moves.burstSpeed(C.Dash, 9999) == C.Dash.BurstMax)
		local distance, seconds = Moves.standingDash(C.Dash)
		assert(distance == C.Dash.StandingDistance and seconds == C.Dash.StandingSeconds)
		assert(
			distance > 22 and seconds < 0.3,
			"further and quicker than the old tap's 22 studs in 0.3 s"
		)
		assert(distance / seconds <= C.Dash.BurstMax * 1.5, "and not a teleport")
	end,

	["a dash leaves its body boosted past running speed, and never past the scale's top"] = function()
		-- (design/run-and-keys-plan.md, the owner: "pressing shift will sorta boost your speed temporarily")
		local run, top = C.Movement.RunSpeed, C.Movement.MaxSpeed
		local boost = run * C.Dash.BoostExit
		assert(boost > run, "the boost is above running speed")
		assert(Moves.dashExit(C.Dash, run, run, Moves.burstSpeed(C.Dash, run), top) == boost)
		assert(Moves.dashExit(C.Dash, run, 0, 0, top) == boost, "a standing dash too")
		assert(Moves.dashExit(C.Dash, run, 90, 0, top) == 90, "never slower than it was going")
		assert(Moves.dashExit(C.Dash, run, 9999, 9999, top) == top, "and never past the top")
		assert(Moves.dashExit(C.Dash, run, 0 / 0, 0 / 0, top) == boost, "nonsense is a plain boost")
		-- it fades: back to running speed within about a second and a half
		local fade = (boost - run) / C.Movement.OverspeedDeceleration
		assert(fade > 0.5 and fade <= 1.5, `the boost lasts {fade} s`)
	end,

	["a wall stops a dash short of it, and never sends it backwards"] = function()
		assert(Moves.clipDash(60, nil, 2.5) == 60)
		assert(Moves.clipDash(60, 20, 2.5) == 17.5)
		assert(Moves.clipDash(60, 1, 2.5) == 0)
		assert(Moves.clipDash(60, 500, 2.5) == 60)
	end,

	["a dash's path catches who it passes, however fast"] = function()
		-- One step of a full dash covers the whole stretch from x = 0 to x = 85.
		assert(Moves.pathGap(0, 0, 85, 0, 40, 2) == 2, "someone beside the middle of the path")
		assert(near(Moves.pathGap(0, 0, 85, 0, 90, 0), 5), "past the end counts from the end")
		assert(near(Moves.pathGap(0, 0, 85, 0, -3, 4), 5), "behind the start counts from the start")
		assert(Moves.pathGap(5, 5, 5, 5, 8, 9) == 5, "a path with no length is a point")
	end,

	["the dash punch carries the dash's speed, and nothing for how long M1 was held"] = function()
		local slow = Moves.dashPunch(C.DashPunch, 60)
		local fast = Moves.dashPunch(C.DashPunch, 180)
		assert(fast.launch > slow.launch)
		assert(fast.stagger == C.DashPunch.Stagger, "its stagger is its own")
		assert(C.DashPunch.ChargeLaunch == nil and C.DashPunch.ChargeStagger == nil)
		assert(
			Moves.dashPunch(C.DashPunch, 99999).launch
				== Moves.dashPunch(C.DashPunch, C.DashPunch.SpeedCredit).launch
		)
	end,

	["an aim is a unit vector, lifted off the floor for a propulsion, and nonsense is refused"] = function()
		local x, y, z = Moves.aim(0, 0, -5)
		assert(x == 0 and y == 0 and z == -1)
		local lx, ly, lz = Moves.aim(0, -1, -1, true, 0.12)
		assert(
			ly == 0.12 and lx == 0 and near((lz :: number) ^ 2 + 0.12 ^ 2, 1),
			"aimed at the floor, it still leaves it"
		)
		local ux, uy = Moves.aim(0, 1, 0, true, 0.12)
		assert(ux == 0 and uy == 1, "straight up is left alone")
		assert(
			Moves.aim(0, 0, 0) == nil
				and Moves.aim(0 / 0, 1, 0) == nil
				and Moves.aim(math.huge, 0, 0) == nil
		)
	end,

	["free flight is an arc: the brief's worked example"] = function()
		-- Gravity 200, upward takeoff 60, forward 30: top after 0.30 s, 9 studs up and 9 forward; down at
		-- 0.60 s, 18 studs forward.
		local seconds, peak, carry = Moves.jumpArc(60, 30, 200)
		assert(
			near(seconds, 0.6) and near(peak, 9) and near(carry, 18),
			`got {seconds}, {peak}, {carry}`
		)
		assert(near(Moves.fallTime(0, 60, 200), 0.6), "from the floor, back to the floor")
		assert(
			near(Moves.fallTime(9, 0, 200), 0.3),
			"from the top, the same time down as it took up"
		)
		-- The same height on the way up and on the way down, moving opposite ways.
		local up = 60 * 0.15 - 0.5 * 200 * 0.15 ^ 2
		local down = 60 * 0.45 - 0.5 * 200 * 0.45 ^ 2
		assert(near(up, down), "the arc is the same shape both sides of its top")
		assert((60 - 200 * 0.15) == -(60 - 200 * 0.45), "equal and opposite vertical speeds")
	end,

	["the falling rule is real gravity both ways, with no speed cap inside the arena"] = function()
		local air = C.Overrides.AirRecovery
		assert(air.FallGravityScale == 1, "a fall is not heavier than the rise")
		assert(air.MaxFallSpeed >= 400, "and it does not stop speeding up part way down")
	end,

	["a dash is front-loaded, leaves at its exit speed, and still covers its length in its time"] = function()
		local mean, exit, taper = 300, 40, C.Dash.Taper
		assert(Moves.dashSpeedAt(mean, exit, taper, 0) > mean, "most of the push is at the start")
		assert(near(Moves.dashSpeedAt(mean, exit, taper, 1), exit), "it eases into the exit speed")
		assert(
			Moves.dashSpeedAt(mean, exit, taper, 0.2) > Moves.dashSpeedAt(mean, exit, taper, 0.6)
		)
		local total, steps = 0, 2000
		for step = 1, steps do
			total += Moves.dashSpeedAt(mean, exit, taper, (step - 0.5) / steps) / steps
		end
		assert(near(total, mean, 0.5), `its mean speed is its length over its time, got {total}`)
		assert(near(Moves.dashSpeedAt(mean, exit, 0, 0.5), mean), "no taper is one even speed")
		assert(
			Moves.dashSpeedAt(50, 400, taper, 0.5) == 50,
			"an exit speed above the mean is just the mean"
		)
	end,

	["a dash's share of its length adds up to its speed curve"] = function()
		local mean, exit, taper = 83, 26, C.Dash.Taper
		assert(
			Moves.dashShareAt(mean, exit, taper, 0) == 0
				and near(Moves.dashShareAt(mean, exit, taper, 1), 1)
		)
		assert(
			Moves.dashShareAt(mean, exit, taper, 0.5) > 0.6,
			"front-loaded: past half way at half time"
		)
		-- the curve's speed, added up in small steps, is the same thing
		local total, steps = 0, 4000
		for step = 1, steps do
			total += Moves.dashSpeedAt(mean, exit, taper, (step - 0.5) / steps) / steps
			if step == steps * 0.3 then
				assert(near(total / mean, Moves.dashShareAt(mean, exit, taper, 0.3), 0.001))
			end
		end
		assert(near(Moves.dashShareAt(mean, exit, 0, 0.25), 0.25), "no taper: an even pace")
		assert(
			Moves.dashShareAt(mean, exit, taper, -1) == 0
				and Moves.dashShareAt(mean, exit, taper, 9) == 1
		)
	end,

	["an on-the-clock dash takes its own time at any frame rate, and stays on its curve"] = function()
		-- The flight loop of MovementController, with a body that moves exactly as fast as it is told.
		local function fly(
			mean: number,
			exit: number,
			distance: number,
			frame: (number) -> number
		): (number, number)
			local taper = C.Dash.Taper
			local seconds = distance / mean
			local t, travelled, worst, step = 0, 0, 0, 0
			while travelled < distance - 0.5 and t < seconds + 0.08 do
				step += 1
				local dt = frame(step)
				local asked = Moves.dashPace(mean, exit, taper, seconds, distance, t, travelled, dt)
				local pace = math.min(asked, math.max((distance - travelled) / dt, exit))
				travelled += pace * dt
				t += dt
				local meant = distance * Moves.dashShareAt(mean, exit, taper, t / seconds)
				worst = math.max(worst, math.abs(travelled - meant))
			end
			return t, worst
		end
		for _, dash in { { 83, 26, 18.3 }, { 73.3, 22, 22 }, { 190, 57, 41.8 } } do
			local mean, exit, distance = dash[1], dash[2], dash[3]
			local seconds = distance / mean
			for _, fps in { 13, 20, 30, 60, 144 } do
				local took, worst = fly(mean, exit, distance, function()
					return 1 / fps
				end)
				-- it may arrive within the last half stud, so up to a frame early; never more than a frame late
				assert(
					math.abs(took - seconds) <= 1 / fps + 0.02,
					`{distance} studs at {fps} fps took {took}, meant {seconds}`
				)
				assert(
					worst <= distance * 0.12,
					`{distance} studs at {fps} fps ran {worst} off its curve`
				)
			end
			-- an uneven screen: every third frame takes three times as long
			local took = fly(mean, exit, distance, function(step: number)
				return if step % 3 == 0 then 3 / 60 else 1 / 60
			end)
			assert(math.abs(took - seconds) <= 0.07, `uneven frames took {took}, meant {seconds}`)
		end
	end,

	["an on-the-clock dash is never slower than it leaves, never faster than its curve's top, and catches up"] = function()
		local mean, exit, taper, distance = 83, 26, C.Dash.Taper, 18.3
		local seconds = distance / mean
		local peak = Moves.dashSpeedAt(mean, exit, taper, 0)
		-- the first frame is below the curve's very first instant: it is that frame's average
		local first = Moves.dashPace(mean, exit, taper, seconds, distance, 0, 0, 1 / 60)
		assert(first < peak and first > mean, tostring(first))
		-- held back by something (it has gone nowhere): it asks for no more than the curve's top speed
		assert(Moves.dashPace(mean, exit, taper, seconds, distance, 0.15, 0, 1 / 60) == peak)
		-- already past where it should be: it still leaves at its exit speed, not slower
		assert(Moves.dashPace(mean, exit, taper, seconds, distance, 0.05, distance, 1 / 60) == exit)
		-- behind by a little after a long frame: faster than the curve alone would ask, to make it up
		local onCurve = distance * Moves.dashShareAt(mean, exit, taper, 0.1 / seconds)
		local level = Moves.dashPace(mean, exit, taper, seconds, distance, 0.1, onCurve, 1 / 60)
		local behind =
			Moves.dashPace(mean, exit, taper, seconds, distance, 0.1, onCurve - 0.5, 1 / 60)
		assert(behind > level)
		-- a step of no length is treated as a very short one, not divided by
		local zero = Moves.dashPace(mean, exit, taper, seconds, distance, 0, 0, 0)
		assert(zero == zero and zero <= peak and zero >= exit)
	end,

	["the dash's on-the-clock rule stays off until the owner picks it"] = function()
		assert(
			C.Dash.OnTheClock == 0,
			"it changes how long a dash takes: the owner picks it in play"
		)
	end,

	["a knocked fighter is locked until the knock has faded to the free speed"] = function()
		local knock, decay = C.Knock, C.Movement.KnockbackDecay
		-- the string's last hit: locked well past its 0.3 s of hitstun, free before the slide is over
		local finisher = C.Punch.FinisherLaunch
		local wait = Moves.knockWait(knock, finisher, decay)
		assert(near(wait, (finisher - knock.FreeSpeed) / decay), tostring(wait))
		assert(wait > C.Punch.FinisherHitstun, "the lock adds nothing to the hitstun")
		assert(wait < finisher / decay, "the lock outlasts the slide itself")
		-- it runs down as the knock fades, and is over at the free speed
		assert(Moves.knockWait(knock, finisher - 20, decay) < wait)
		assert(Moves.knockWait(knock, knock.FreeSpeed, decay) == 0)
		assert(
			Moves.knockWait(knock, knock.FreeSpeed - 1, decay) == 0
				and Moves.knockWait(knock, 0, decay) == 0
		)
		assert(Moves.knockWait(knock, knock.FreeSpeed + 0.5, decay) > 0)
		-- a string's ordinary hit only nudges: it never locks
		assert(
			Moves.knockWait(knock, C.Overrides.Punch.Push, decay) == 0,
			"an ordinary string hit locked the fighter"
		)
		-- a free speed of 0 is the whole slide
		assert(near(Moves.knockWait({ FreeSpeed = 0 }, 60, decay), 60 / decay))
		-- nonsense in is "free", never a lock that cannot end
		assert(Moves.knockWait(knock, 0 / 0, decay) == 0)
		assert(Moves.knockWait(knock, 80, 0) < math.huge)
	end,

	["the server's knock lock is never longer than a fair client's"] = function()
		local knock, move = C.Knock, C.Movement
		local fastest = move.KnockbackDecay + move.KnockbackResist * move.Acceleration
		for _, launch in { 10, knock.FreeSpeed, 35, 70, 120, 250 } do
			local server = Moves.knockLockShortest(knock, launch, fastest)
			-- a client holding against the knock from the first instant: the soonest anyone can be free
			local t, left = 0, launch
			while Moves.knockWait(knock, left, move.KnockbackDecay) > 0 do
				left -= fastest / 240
				t += 1 / 240
			end
			assert(
				server <= t + 1e-6,
				`a {launch} launch: the server holds {server} s, a fair client is free at {t}`
			)
			-- and it is not so short as to be nothing, for a hit that really sends someone
			if launch >= 120 then
				assert(server > 0.3, `a {launch} launch is not held at all`)
			end
		end
		assert(Moves.knockLockShortest(knock, knock.FreeSpeed, fastest) == 0)
		assert(Moves.knockLockShortest(knock, 0 / 0, fastest) == 0)
	end,

	["the propulsion is one push, past the old tap's"] = function()
		local speed, strength = Moves.propulsion(C.Propulsion)
		assert(speed == C.Propulsion.LaunchSpeed and strength == C.Propulsion.Strength)
		assert(speed > 85 and strength > 0.45, "stronger than the old tap (85, 0.45)")
		assert(strength <= 1)
	end,

	["a slam's reach is one jump for a weak takeoff and two for the strongest, capped by the arena"] = function()
		local slam = C.Slam
		assert(Moves.slamAllowance(slam, 0) == math.min(slam.JumpDistance, slam.MaxRange))
		assert(Moves.slamAllowance(slam, 1) == math.min(2 * slam.JumpDistance, slam.MaxRange))
		assert(Moves.slamAllowance(slam, 0.5) > Moves.slamAllowance(slam, 0))
		assert(
			Moves.slamAllowance(slam, 99) == Moves.slamAllowance(slam, 1),
			"the takeoff's strength is capped"
		)
		local tight = table.clone(slam)
		tight.MaxRange = 20
		assert(Moves.slamAllowance(tight, 1) == 20, "the arena's cap wins")
	end,

	["a slam lands inside its allowance from the TAKEOFF: spent travel buys nothing back"] = function()
		-- Took off at the origin with 30 studs of allowance.
		local x, z = Moves.slamTarget(0, 0, 0, 0, 100, 0, 30, 4)
		assert(
			near(x, 30) and near(z, 0),
			`aimed far out, it lands at the edge of its reach, got {x}, {z}`
		)
		x, z = Moves.slamTarget(0, 0, 0, 0, 12, 0, 30, 4)
		assert(near(x, 12), "aimed inside its reach, it lands on the aim")
		-- 20 studs already travelled: only 10 are left that way.
		x, z = Moves.slamTarget(0, 0, 20, 0, 100, 0, 30, 4)
		assert(near(x, 30), `a late click gets what is left, got {x}`)
		-- Already past the allowance: a local dive, a few studs at most.
		x, z = Moves.slamTarget(0, 0, 40, 0, 100, 0, 30, 4)
		assert(near(x, 44), `past its reach it only dives where it is, got {x}`)
		-- Turning the aim round in the air can't buy more: straight back is allowed, never past the far edge.
		x, z = Moves.slamTarget(0, 0, 20, 0, -100, 0, 30, 4)
		assert(near(x, -30), `aimed back through the takeoff it stops at the far edge, got {x}`)
		x, z = Moves.slamTarget(0, 0, 20, 0, 20, 0, 30, 4)
		assert(x == 20 and z == 0, "no aim at all is where it is")
	end,

	["a dive's steering is bounded, eases off in time, and a flick can't swing it round"] = function()
		local accel, top = C.Slam.SteerAccel, C.Slam.MaxSteerSpeed
		-- Flying +X at 60, asked to land 40 studs BEHIND in half a second: one frame changes little.
		local vx, vz = Moves.diveSteer(60, 0, -40, 0, 0.5, accel, top, 1 / 60)
		assert(
			vx > 60 - accel / 60 - 0.001 and vx < 60 and vz == 0,
			`one frame of steering, got {vx}`
		)
		-- Close to the spot it wants little speed: the square-root braking curve.
		local wantX = Moves.diveSteer(0, 0, 2, 0, 0.01, accel, top, 10)
		assert(near(wantX, math.sqrt(2 * accel * 2), 0.001), `braking distance rule, got {wantX}`)
		-- Far away with plenty of time it never asks for more than the top steering speed.
		local farX = Moves.diveSteer(0, 0, 5000, 0, 1, accel, top, 10)
		assert(near(farX, top), "capped")
		-- On the spot it wants to stop.
		local stopX, stopZ = Moves.diveSteer(3, 0, 0, 0, 0.2, accel, top, 1)
		assert(stopX == 0 and stopZ == 0)
	end,

	["impact tiers: the heavy slam needs a strong takeoff AND a hard landing"] = function()
		local slam = C.Slam
		local hard = slam.HardLandingSpeed
		local hop = Moves.slamImpact(slam, 0, hard)
		assert(
			hop.tier == "light",
			"a standing hop is light however hard it lands (every kit, the greataxe too)"
		)
		assert(
			Moves.slamImpact(slam, 1, hard * 0.2).tier == "light",
			"a full charge landed softly is light"
		)
		assert(
			Moves.slamImpact(slam, 0, 99999).tier == "light",
			"a long fall alone never unlocks more"
		)
		local running = Moves.slamImpact(slam, 0.5, hard)
		assert(running.tier == "medium", "a running takeoff with a solid landing is medium")
		local earned = Moves.slamImpact(slam, 1, hard)
		assert(
			earned.tier == "heavy" and earned.slamDown,
			"an earned launch and a hard contact is heavy"
		)
		assert(not running.slamDown and not hop.slamDown, "only the heavy tier can open a finisher")
		assert(
			earned.radius > running.radius and running.radius > hop.radius,
			"the area grows by tier"
		)
		assert(hop.radius <= 5, "a light slam is a direct, weapon-sized contact, not an area")
		assert(Moves.slamImpact(slam, 0 / 0, 0 / 0).tier == "light", "nonsense is the weakest")
	end,

	["a slam hits each victim once: full at the centre, fading to the edge, nothing outside"] = function()
		local heavy = Moves.slamImpact(C.Slam, 1, C.Slam.HardLandingSpeed)
		local stun, stagger, centre = Moves.slamHit(heavy, 0)
		assert(stun == heavy.stun and stagger == heavy.stagger and centre == true)
		local edgeStun, edgeStagger, edgeCentre = Moves.slamHit(heavy, heavy.radius)
		assert(edgeCentre == false and near(edgeStagger :: number, heavy.stagger * heavy.edgeShare))
		assert((edgeStun :: number) < (stun :: number), "weaker at the edge")
		local midStun = Moves.slamHit(heavy, (heavy.centre + heavy.radius) / 2)
		assert(
			(midStun :: number) < (stun :: number) and (midStun :: number) > (edgeStun :: number)
		)
		assert(
			Moves.slamHit(heavy, heavy.radius + 0.01) == nil,
			"just outside the visible area: nothing"
		)
		assert((heavy :: any).launch == nil, "a slam has no sideways launch at all")
	end,

	["an ordinary block stops a blockable hit outright"] = function()
		local light = Moves.defend(C.Block, true, nil, 10, 70, 25, 0.3)
		assert(
			light.result == "block"
				and light.launch == 0
				and light.stagger == 0
				and light.hitstun == 0
		)
		local heavy = Moves.defend(C.Block, true, nil, 10, 180, 60, 0.5)
		assert(
			heavy.result == "block" and heavy.launch == 0 and heavy.stagger == 0,
			"strength alone never breaks a guard"
		)
		local open = Moves.defend(C.Block, false, nil, 10, 70, 25, 0.3)
		assert(open.result == "none" and open.launch == 70 and open.stagger == 25)
	end,

	["a counter pressed in time isn't lost to its trip to the server"] = function()
		local startup = C.Block.CounterStartup
		-- The press got here 0.02 s before the hit; it left its player 0.1 s earlier.
		local late = Moves.defend(C.Block, true, 10 - 0.02, 10, 90, 40, 0.2, false, nil, 0)
		assert(late.result == "block", "without the trip it has not started up yet")
		local credited = Moves.defend(C.Block, true, 10 - 0.02, 10, 90, 40, 0.2, false, nil, 0.1)
		assert(credited.result == "counter", "with it, the startup is already behind it")
		local early = 10 - (C.Block.CounterWindow + 0.02)
		assert(
			Moves.defend(C.Block, true, early, 10, 90, 40, 0.2, false, nil, 0.15).result == "block",
			"it never makes the window longer at its end"
		)
		assert(
			Moves.defend(C.Block, true, nil, 10, 90, 40, 0.2, false, nil, 0.15).result == "block",
			"and no press is no counter"
		)
		assert(startup > 0.02)
	end,

	["a guard-breaking hit beats a held block: it lands, with a break stagger on top"] = function()
		local broken = Moves.defend(C.Block, true, nil, 10, 90, 40, 0.2, true)
		assert(
			broken.result == "break" and broken.launch == 90,
			"the causing hit resolves in full, once"
		)
		assert(
			broken.stagger == 40 + C.Block.BreakStagger and broken.hitstun >= C.Block.BreakHitstun
		)
		local unguarded = Moves.defend(C.Block, false, nil, 10, 90, 40, 0.2, true)
		assert(unguarded.result == "none", "with no guard up there is nothing to break")
	end,

	["a timed counter wins over everything, and gives ONE small shove of its own strength"] = function()
		local window = C.Block.CounterWindow
		local timed = Moves.defend(C.Block, true, 10 - window / 2, 10, 100, 30, 0.4)
		assert(
			timed.result == "counter"
				and timed.launch == 0
				and timed.stagger == 0
				and timed.hitstun == 0
		)
		assert(timed.shove == C.Block.CounterShove, "the shove is the counter's own")
		local huge = Moves.defend(C.Block, true, 10 - window / 2, 10, 9999, 30, 0.4)
		assert(
			huge.shove == timed.shove,
			"the incoming force does not change it (no full-force reflect)"
		)
		local setup = Moves.defend(C.Block, true, 10 - window / 2, 10, 0, 8, 0.2)
		assert(setup.shove == timed.shove, "nor does a hit with no launch at all")
		assert(
			timed.shove ^ 2 / (2 * C.Movement.KnockbackDecay) <= 8,
			"a body width or two of room, not a launch"
		)
		local chop = Moves.defend(C.Block, true, 10 - window / 2, 10, 90, 40, 0.2, true)
		assert(chop.result == "counter", "a timed counter beats even a guard-breaking hit")
		local early = Moves.defend(C.Block, true, 10 - window - 0.1, 10, 100, 30, 0.4)
		assert(early.result == "block", "too early is only a block")
		local tooLate =
			Moves.defend(C.Block, true, 10 - C.Block.CounterStartup / 2, 10, 100, 30, 0.4)
		assert(
			tooLate.result == "block",
			"pressed inside its own startup before the impact is too late"
		)
		local late = Moves.defend(C.Block, true, 10.05, 10, 100, 30, 0.4)
		assert(late.result == "block", "pressed after the impact is not a counter")
		local shove = Moves.defend(C.Block, true, 9.9, 10, timed.shove, 0, 0, false, true)
		assert(shove.result == "none", "the shove can't itself be countered: no chain")
	end,

	["the uppercut is one strength, and the delayed strike is gone"] = function()
		assert(Moves.uppercutPower(C.Uppercut) == C.Uppercut.Power and C.Uppercut.Power > 0.55)
		assert(C.DelayedStrike == nil, "the delayed strike was removed (design/flow-plan.md)")
		assert((Moves :: any).delayedStagger == nil)
	end,

	["Bloodlust: only a hit on that fighter fills the meter toward them"] = function()
		local towardA: Bloodlust.Meter? = nil
		local towardB: Bloodlust.Meter? = nil
		towardA = Bloodlust.gain(BL, towardA, 30, 0)
		assert(Bloodlust.value(BL, towardA, 0) == 30 and Bloodlust.value(BL, towardB, 0) == 0)
		towardA = Bloodlust.gain(BL, towardA, 9999, 1)
		assert(Bloodlust.value(BL, towardA, 1) == BL.Max and Bloodlust.ready(BL, towardA, 1))
		assert(not Bloodlust.ready(BL, towardB, 1))
	end,

	["Bloodlust holds for ten seconds without a hit, then fades; a fresh hit restarts the wait"] = function()
		assert(BL.DecayDelay == 10, "DESIGN: the decay delay is ten seconds")
		local meter = Bloodlust.gain(BL, nil, 60, 0)
		assert(Bloodlust.value(BL, meter, 10) == 60, "ten seconds on, nothing has faded")
		assert(Bloodlust.value(BL, meter, 11) == 60 - BL.DecayPerSecond)
		assert(Bloodlust.value(BL, meter, 1000) == 0)
		local again = Bloodlust.gain(BL, meter, 10, 11)
		assert(near(again.value, 60 - BL.DecayPerSecond + 10), "the hit adds to what was left")
		assert(Bloodlust.value(BL, again, 20.9) == again.value, "and the wait starts over")
	end,

	["of several finisher targets, the one aimed at is taken"] = function()
		local targets = { { x = 10, z = 0 }, { x = 0, z = 10 }, { x = -10, z = 0 } }
		assert(Bloodlust.aimed(0, 1, targets) == 2)
		assert(Bloodlust.aimed(-1, 0.1, targets) == 3)
		assert(Bloodlust.aimed(1, 0, {}) == nil)
	end,

	["the four classes: Slayer faster and lighter, Berserker slower and heavier, Sniper longer and softer"] = function()
		local classes = C.Classes
		local base = HitRules.outcome(C.Punch, "chain", 4, 4, 0)
		local brawler = Moves.classOutcome(Moves.class(classes, "Brawler"), base)
		assert(
			brawler.launch == base.launch and brawler.stagger == base.stagger,
			"the Brawler is the reference"
		)
		local slayer, berserker, sniper = classes.Slayer, classes.Berserker, classes.Sniper
		assert(slayer.Windup < 1 and slayer.Cooldown < 1, "Slayer swings come out faster")
		assert(
			Moves.classOutcome(slayer, base).launch < base.launch
				and Moves.classOutcome(slayer, base).stagger < base.stagger
		)
		assert(berserker.Windup > 1 and berserker.Cooldown > 1, "Berserker attacks are slower")
		assert(
			Moves.classOutcome(berserker, base).launch > base.launch
				and Moves.classOutcome(berserker, base).stagger > base.stagger
		)
		assert(
			Moves.classOutcome(sniper, base).reach > 1,
			"the Sniper's basic reaches past fist range"
		)
		assert(Moves.classOutcome(sniper, base).launch < base.launch, "and needs speed for force")
		local running = HitRules.outcome(C.Punch, "momentum", 4, 4, 80)
		assert(
			Moves.classOutcome(sniper, running).reach == running.reach * sniper.Reach,
			"a running punch reaches as far as the class does, no further"
		)
		for _, name in classes.Order do
			assert(type(classes[name]) == "table", `class {name} has a profile`)
		end
		assert(
			Moves.class(classes, "Wizard") == classes.Brawler
				and Moves.class(classes, nil) == classes.Brawler
		)
		assert(Moves.class(classes, "Order") == classes.Brawler, "a settings key is not a class")
	end,

	["the guard-break clip lasts the real stun: the chop's and a heavy slam's centre"] = function()
		local B = C.Block
		local function lasts(stun: number): number
			return B.BreakClipSeconds / Moves.breakClipSpeed(B, stun)
		end
		-- The chop's stun (its own hitstun beats BreakHitstun) and a heavy slam's centre, unscaled.
		local chop = math.max(C.Specials.Chop.Hitstun, B.BreakHitstun)
		assert(
			near(lasts(chop), chop, 1e-6),
			`the chop's break lasts {lasts(chop)}, its stun {chop}`
		)
		local slam = math.max(C.Slam.Heavy.Stun, B.BreakHitstun)
		assert(
			near(lasts(slam), slam, 1e-6),
			`a heavy slam's break lasts {lasts(slam)}, its stun {slam}`
		)
		assert(lasts(slam) > lasts(chop), "the longer stun hangs open longer")
		-- The least a break stuns: still inside the clip's speed range.
		assert(
			near(lasts(B.BreakHitstun), B.BreakHitstun, 1e-6),
			"the shortest break is fitted too"
		)
		-- Out of range: held to the speed limits; nonsense plays the clip as keyed.
		assert(
			Moves.breakClipSpeed(B, 10) == B.BreakClipSpeedMin,
			"a very long stun is not crawled through"
		)
		assert(
			Moves.breakClipSpeed(B, 0.05) == B.BreakClipSpeedMax,
			"a very short one is not blinked through"
		)
		assert(Moves.breakClipSpeed(B, nil) == 1 and Moves.breakClipSpeed(B, 0 / 0) == 1)
		assert(Moves.breakClipSpeed(B, -1) == 1 and Moves.breakClipSpeed(B, "x") == 1)
	end,

	["the push dash: added to the run up to a top, heavier drag the faster, and a third shorter at 100"] = function()
		local D, run = C.Dash, C.Movement.RunSpeed
		assert(Moves.pushSpeed(D, run, false) == math.min(run + D.Push, D.PushMax))
		assert(Moves.pushSpeed(D, 100, false) == D.PushMax, "at speed it tops out")
		assert(Moves.pushSpeed(D, 500, false) == 500, "but never slows a faster body")
		assert(Moves.pushSpeed(D, 0, true) == D.StandingPush, "from rest, the standing push")
		assert(Moves.pushSpeed(D, 0 / 0, false) == D.Push, "nonsense is a push from rest")
		assert(
			Moves.pushDrag(D, D.PushMax, run) > 4 * Moves.pushDrag(D, run + 1, run),
			"heavy at the top"
		)
		-- the closed forms agree with a stepped simulation
		local v, x, t, dt = D.PushMax, 0, 0, 1 / 2000
		while v > run + 1 do
			v -= Moves.pushDrag(D, v, run) * dt
			x += v * dt
			t += dt
		end
		assert(math.abs(Moves.pushSeconds(D, D.PushMax, run + 1, run) - t) < 0.01)
		assert(math.abs(Moves.pushDistance(D, D.PushMax, run + 1, run) - x) < 0.5)
		-- the owner's "a third shorter at 100" (yes, 2026-12-07): over the old 2.2 s, a push at 100 goes well
		-- under the old dash's 185 studs
		local from100 = Moves.pushSpeed(D, 100, false)
		local back = Moves.pushSeconds(D, from100, run + 0.01, run)
		local total = Moves.pushDistance(D, from100, run + 0.01, run) + run * (2.2 - back)
		assert(total < 150 and total > 110, `{total} studs in 2.2 s from 100`)
		assert(Moves.pushSeconds(D, 50, 60, run) == 0, "no time to speed up")
	end,

	["the wall push-off: only with the keys pointing away from the wall, at the push's top, never from nonsense"] = function()
		local D = C.Dash
		-- a wall facing +X (the body came from +X into it); keys pointing back out and along it
		local dx, dz, speed = Moves.wallPushOff(D, 120, 130, 1, 0, 1, 1)
		assert(dx and dz and speed, "keys pointing out of the wall push off it")
		assert(
			math.abs(dx - math.sqrt(0.5)) < 1e-6 and math.abs(dz - math.sqrt(0.5)) < 1e-6,
			"the way the keys point"
		)
		assert(
			math.abs(speed - 130 * D.WallPushKeep) < 1e-6,
			"at the push's top speed, a little less"
		)
		assert(Moves.wallPushOff(D, 120, 130, 1, 0, 0, 1) == nil, "along the wall: it just stops")
		assert(Moves.wallPushOff(D, 120, 130, 1, 0, -1, 0) == nil, "into the wall: it just stops")
		assert(Moves.wallPushOff(D, 120, 130, 1, 0, 0, 0) == nil, "no keys: it just stops")
		assert(
			Moves.wallPushOff(D, 0 / 0, 0 / 0, 1, 0, 1, 0) ~= nil,
			"a nonsense speed is no speed, still a push-off"
		)
		assert(Moves.wallPushOff(D, 120, 130, 0 / 0, 0, 1, 0) == nil, "a nonsense wall is no wall")
	end,

	["the wall stick: a fast knock straight into a wall sticks, a slow or glancing one doesn't"] = function()
		local K = C.Knock
		assert(Moves.wallSticks(K, -80, 0, 1, 0), "fast and head-on")
		assert(not Moves.wallSticks(K, -(K.WallStickSpeed - 1), 0, 1, 0), "too slow")
		assert(not Moves.wallSticks(K, -20, 80, 1, 0), "glancing along it")
		assert(not Moves.wallSticks(K, 80, 0, 1, 0), "going away from it")
		assert(not Moves.wallSticks(K, 0 / 0, 0, 1, 0), "nonsense never sticks")
	end,

	["a hard landing keeps half its running speed; an ordinary one keeps it all"] = function()
		local M = C.Movement
		assert(Moves.landingKeep(M, M.HardLandFallSpeed + 1) == M.HardLandKeep)
		assert(Moves.landingKeep(M, M.HardLandFallSpeed - 1) == 1)
		assert(Moves.landingKeep(M, 0 / 0) == 1)
	end,
}
