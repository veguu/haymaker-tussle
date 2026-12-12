--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
local Momentum = require("../src/shared/Core/Momentum")

local CFG: Momentum.Settings = {
	Acceleration = 28,
	MaxSpeed = 36,
	CoastHoldSeconds = 1.5,
	CoastFallSeconds = 2.9,
	CoastFallCurve = 2,
	CoastDeceleration = 14,
	SideStopDeceleration = 28,
	CoastMaxAngle = 45,
	BrakeDeceleration = 30,
	KnockbackDecay = 60,
	KnockbackAirDecay = 20,
	KnockbackResist = 0.2,
	KnockbackMaxSpeed = 250,
	HitSpeedKeep = 0.3,
	PropelSpeed = 60,
	PropelSeconds = 1.6,
	PropelRampSeconds = 0.15,
	PropelCooldown = 3,
	PropelEaseOutSeconds = 0.3,
	PropelTurnScale = 0.28,
	PropelControlReturnSeconds = 0.25,
	PropelChargeSeconds = 1,
	PropelChargedSpeed = 110,
	PropelChargedTurnScale = 0.08,
	PropelChargeMoveSpeed = 7,
	PropelChargeBrake = 140,
	ReverseDeceleration = 40,
	TurnRateLowSpeed = 540,
	TurnRateHighSpeed = 110,
	TurnBlendLowSpeed = 8,
	AirControl = 0.25,
	InputDeadzone = 0.05,
	RestSnapSpeed = 1,
}

local DT = 1 / 60

local function run(
	state: Momentum.State,
	x: number,
	z: number,
	seconds: number,
	grounded: boolean?
): Momentum.State
	for _ = 1, math.floor(seconds / DT + 0.5) do
		state = Momentum.step(state, CFG, x, z, grounded ~= false, DT)
	end
	return state
end

local function atSpeed(speed: number): Momentum.State
	return {
		speed = speed,
		headingX = 0,
		headingZ = -1,
		turn = 0,
		coastElapsed = 0,
		forwardCoast = true,
	}
end

-- `mayFail` is for propels expected to be refused.
local function propel(
	state: Momentum.State,
	x: number,
	z: number,
	drive: Momentum.Drive?,
	mayFail: boolean?
): any
	local result = Momentum.tryPropel(state, CFG, x, z, drive)
	assert(result ~= nil or mayFail, "expected the propel to be allowed")
	return result
end

local function near(a: number, b: number, tolerance: number): boolean
	return math.abs(a - b) <= tolerance
end

-- Distance travelled sideways while turning 90 degrees, a stand-in for arc width.
local function arcWidth(startSpeed: number): number
	local state = atSpeed(startSpeed)
	local x = 0
	for _ = 1, 600 do
		state = Momentum.step(state, CFG, 1, 0, true, DT)
		x += state.headingX * state.speed * DT
		if state.headingX > 0.999 then
			break
		end
	end
	return x
end

local function runDrive(
	state: Momentum.State,
	x: number,
	z: number,
	seconds: number,
	drive: Momentum.Drive
): Momentum.State
	for _ = 1, math.floor(seconds / DT + 0.5) do
		state = Momentum.step(state, CFG, x, z, true, DT, drive)
	end
	return state
end

return {
	["handing a body back to movement sets it travelling, then normal rules apply"] = function()
		local start = Momentum.new(0, -1)
		local moving = Momentum.moving(start, 3, 4, 46)
		assert(moving.speed == 46, `expected the speed, got {moving.speed}`)
		assert(
			math.abs(moving.headingX - 0.6) < 0.001,
			`expected the heading, got {moving.headingX}`
		)
		assert(moving.forwardCoast, "it should coast like a run if the keys are let go")
		local same = Momentum.moving(start, 0, 0, 46)
		assert(same.speed == 0, "no direction means no travel")
	end,

	["a boost past top speed wears off to top speed, keeping the run going"] = function()
		local state = Momentum.moving(Momentum.new(0, -1), 0, -1, 46)
		for _ = 1, 60 * 3 do
			state = Momentum.step(state, CFG, 0, -1, true, 1 / 60, "forward", 0)
		end
		assert(state.speed <= CFG.MaxSpeed + 0.01, `should be back to top speed, got {state.speed}`)
		assert(state.speed >= CFG.MaxSpeed - 0.01, `should still be running, got {state.speed}`)
	end,

	["turning back from a handoff takes the same time as on the floor"] = function()
		-- This is what a missed jump does: travelling away, then holding the keys back toward the stage.
		local state = Momentum.moving(Momentum.new(1, 0), 1, 0, 18)
		local x = 0
		for _ = 1, 90 do
			state = Momentum.step(state, CFG, -1, 0, true, 1 / 60, "forward", 0)
			local vx = Momentum.velocity(state)
			x += vx / 60
		end
		assert(x < 0, `a second and a half should have it coming back, got {x}`)
		local vx = Momentum.velocity(state)
		assert(vx < -CFG.MaxSpeed * 0.5, `and moving properly by then, got {vx}`)
	end,

	["a speed share scales running, but not knockback or a propel"] = function()
		local running: any = { headingX = 1, headingZ = 0, speed = 30 }
		local x = Momentum.velocity(running, 0.85)
		assert(math.abs(x - 25.5) < 0.001, `expected running to scale, got {x}`)
		local knocked: any = { headingX = 1, headingZ = 0, speed = 0, knockX = 40, knockZ = 0 }
		local kx = Momentum.velocity(knocked, 0.85)
		assert(kx == 40, `a knock must not be scaled, got {kx}`)
		local propelling: any = { headingX = 1, headingZ = 0, speed = 80, propelLeft = 0.3 }
		local px = Momentum.velocity(propelling, 0.85)
		assert(px == 80, `a propel must not be scaled, got {px}`)
		assert(Momentum.velocity(running) == 30, "no share means full speed")
	end,

	["accelerates gradually and reaches max speed without passing it"] = function()
		local half = run(Momentum.new(), 0, -1, 0.5)
		assert(near(half.speed, 14, 0.6), `expected about 14 at 0.5s, got {half.speed}`)
		local full = run(Momentum.new(), 0, -1, 3)
		assert(full.speed == CFG.MaxSpeed, `expected exactly max speed, got {full.speed}`)
	end,

	["coasting in the air decays more slowly"] = function()
		local ground = run(atSpeed(36), 0, 0, 3).speed
		local air = run(atSpeed(36), 0, 0, 3, false).speed
		assert(air > ground + 5, `expected to keep more speed in the air: {air} vs {ground}`)
	end,

	["W still brakes through a reversal, so going forward stays hard to turn around"] = function()
		local running = runDrive(Momentum.new(0, -1), 0, -1, 2, "forward")
		local state = Momentum.step(running, CFG, 0, 1, true, DT, "forward")
		assert(state.speed < running.speed, "W against travel should brake")
	end,

	["A or D works normally once the coast has ended"] = function()
		local stopped = run(atSpeed(36), 0, 0, 5)
		assert(stopped.speed == 0 and not stopped.forwardCoast, "expected the coast over")
		local moving = runDrive(stopped, 1, 0, 0.5, "side")
		assert(moving.speed > 10, `expected A/D to run from a stop, got {moving.speed}`)
	end,

	["S slows you down along the same path, then stops"] = function()
		local running: Momentum.State = {
			speed = 36,
			headingX = 0,
			headingZ = -1,
			turn = 0,
			coastElapsed = 0,
			forwardCoast = true,
		}
		local braking = runDrive(running, 0, 1, 0.5, "back")
		assert(
			near(braking.speed, 21, 1),
			`expected about 21 after 0.5s of braking, got {braking.speed}`
		)
		assert(
			braking.headingZ == -1 and braking.headingX == 0,
			"braking must not turn the character"
		)
		local nearlyStopped = runDrive(running, 0, 1, 1.1, "back")
		assert(
			nearlyStopped.speed < 4,
			`expected almost stopped by 1.1s, got {nearlyStopped.speed}`
		)
		assert(nearlyStopped.headingZ == -1, "still must not have turned")
	end,

	["holding S after stopping walks backward"] = function()
		local running = atSpeed(36)
		local state = runDrive(running, 0, 1, 3, "back")
		assert(state.headingZ > 0.99, `expected to face backward, got {state.headingZ}`)
		assert(state.speed > 15, `expected to be running backward, got {state.speed}`)
	end,

	["S from a standstill builds up to full speed without stuttering"] = function()
		local state = runDrive(Momentum.new(), 0, 1, 2, "back")
		assert(state.speed == 36, `expected full speed, got {state.speed}`)
	end,

	["a long S plus D turn keeps braking instead of speeding up"] = function()
		local state = atSpeed(36)
		state.forwardCoast = false
		local previous = state.speed
		for _ = 1, 60 do
			state = Momentum.step(state, CFG, 0.7, 0.7, true, DT, "back", 0.7)
			assert(state.speed <= previous, `speed rose while braking, at {state.speed}`)
			previous = state.speed
		end
	end,

	["plain S does not turn"] = function()
		local state = atSpeed(36)
		for _ = 1, 30 do
			state = Momentum.step(state, CFG, 0, 1, true, DT, "back", 0)
		end
		assert(state.headingX == 0 and state.headingZ == -1, "plain S must keep the same heading")
	end,

	["a propel kicks up to top speed, then fades back to running speed"] = function()
		local state = propel(atSpeed(36), 0, -1)
		state = run(state, 0, -1, 0.1)
		assert(state.speed > 36, `expected a kick, got {state.speed}`)
		state = run(state, 0, -1, 0.1)
		assert(near(state.speed, 58, 3), `expected about top speed, got {state.speed}`)
		state = run(state, 0, -1, 1.45)
		assert(state.propelLeft == nil, "the propel should be over")
		assert(near(state.speed, 36, 2), `expected running speed, got {state.speed}`)
	end,

	["a propel goes along travel, or toward the input from a standstill"] = function()
		local moving = propel(atSpeed(36), 1, 0, "side")
		assert(moving.headingX == 0 and moving.headingZ == -1, "must not snap away from travel")
		local standing = propel(Momentum.new(), 1, 0, "side")
		assert(standing.headingX == 1 and standing.headingZ == 0, "from still it goes to the input")
	end,

	["a propel can't go backward"] = function()
		local state = atSpeed(36)
		assert(propel(state, 0, 1, "back", true) == nil, "S must be refused")
		assert(state.propelCooldownLeft == nil, "a refused propel must not spend the cooldown")
	end,

	["a burst can be steered, but only at its own small share of the turn rate"] = function()
		local state = run(propel(atSpeed(36), 0, -1), 1, 0, CFG.PropelSeconds - DT)
		assert(state.propelLeft and state.propelLeft > 0, "the burst should still be running")
		local angle = math.deg(math.atan2(state.headingX, -state.headingZ))
		local most = CFG.TurnRateHighSpeed * CFG.PropelTurnScale * CFG.PropelSeconds
		assert(angle > 5, `holding D should bend the burst, got {angle} degrees`)
		assert(angle <= most + 0.5, `expected at most {most} degrees, got {angle}`)
		local running = run(atSpeed(36), 1, 0, CFG.PropelSeconds - DT)
		local runAngle = math.deg(math.atan2(running.headingX, -running.headingZ))
		assert(angle < runAngle, `a burst should turn less than running: {angle} vs {runAngle}`)
	end,

	["with nothing held, a burst goes straight the way you were going"] = function()
		local state = run(propel(atSpeed(36), 0, -1), 0, 0, CFG.PropelSeconds / 2)
		assert(state.headingX == 0 and state.headingZ == -1, "it must keep its heading")
		assert(state.speed > 36, `it should still be bursting, got {state.speed}`)
	end,

	["a dash can't be turned round by holding the other way"] = function()
		local state = run(propel(atSpeed(36), 0, -1), 0, 1, 1)
		assert(state.headingZ < -0.9, `expected it still going forward, got {state.headingZ}`)
	end,

	["a dash's speed never jumps from one frame to the next"] = function()
		local state = propel(atSpeed(36), 0, -1)
		local last = state.speed
		local biggest = 0
		for _ = 1, math.floor(CFG.PropelSeconds / DT) + 2 do
			state = Momentum.step(state, CFG, 0, -1, true, DT)
			biggest = math.max(biggest, math.abs(state.speed - last))
			last = state.speed
		end
		-- The eased ramp's steepest point is 1.5 times the average climb.
		local steepest = 1.5 * (CFG.PropelSpeed - 36) / CFG.PropelRampSeconds * DT
		assert(biggest <= steepest + 0.01, `largest change {biggest}, allowed {steepest}`)
	end,

	["steering comes back gradually after a dash"] = function()
		local state = run(propel(atSpeed(36), 0, -1), 0, -1, CFG.PropelSeconds + DT)
		assert(
			state.controlReturnLeft ~= nil and state.controlReturnLeft > 0,
			"control should still be coming back"
		)
		local afterDash = Momentum.step(state, CFG, 1, 0, true, DT)
		local plain = Momentum.step(atSpeed(state.speed), CFG, 1, 0, true, DT)
		assert(
			afterDash.headingX < plain.headingX,
			`just after a dash the turn should be gentler: {afterDash.headingX} vs {plain.headingX}`
		)
		state = run(state, 1, 0, CFG.PropelControlReturnSeconds + DT)
		assert(state.controlReturnLeft == nil, "control should be fully back")
	end,

	["being hit ends a propel"] = function()
		local state = run(propel(atSpeed(36), 0, -1), 1, 0, 0.3)
		state = Momentum.applyKnock(state, CFG, 20, 0, 0)
		assert(state.propelLeft == nil and state.speed == 0, "propel must stop")
	end,

	["the cooldown blocks a second propel until it runs out"] = function()
		local state = propel(atSpeed(36), 0, -1)
		assert(propel(state, 1, 0, "side", true) == nil, "no propel during a propel")
		state = run(state, 0, -1, 2.9)
		assert(propel(state, 1, 0, "side", true) == nil, "no propel before the cooldown ends")
		state = run(state, 0, -1, 0.2)
		assert(propel(state, 1, 0, "side", true) ~= nil, "propel must work after the cooldown")
	end,

	["a bump stops the runner, so runner and bystander get the same velocity"] = function()
		local runner = Momentum.new(1, 0)
		runner.speed = 36
		runner = Momentum.applyKnock(runner, CFG, -20, 0, 0)
		local bystander = Momentum.applyKnock(Momentum.new(1, 0), CFG, 20, 0, 0)
		local runnerX = Momentum.velocity(runner)
		local bystanderX = Momentum.velocity(bystander)
		assert(runnerX == -bystanderX, `expected equal and opposite: {runnerX} vs {bystanderX}`)
	end,

	["knockback fades out on the ground, slower in the air"] = function()
		local ground = run(Momentum.applyKnock(atSpeed(0), CFG, 60, 0), 0, 0, 1.1)
		assert(ground.knockX == nil, "expected knockback gone after about a second")
		local air = run(Momentum.applyKnock(atSpeed(0), CFG, 60, 0), 0, 0, 1.1, false)
		assert((air.knockX or 0) > 30, `expected to keep flying in the air, got {air.knockX}`)
	end,

	["pushing against knockback helps only a little"] = function()
		local free = run(Momentum.applyKnock(atSpeed(0), CFG, 60, 0), 0, 0, 0.3, false)
		local against = run(Momentum.applyKnock(atSpeed(0), CFG, 60, 0), -1, 0, 0.3, false)
		assert((against.knockX or 0) < (free.knockX or 0), "pushing against it should reduce it")
		assert((against.knockX or 0) > (free.knockX or 0) * 0.7, "but must not cancel it")
	end,

	["steering still works during knockback"] = function()
		local state = run(Momentum.applyKnock(atSpeed(36), CFG, 50, 0), 1, 0, 0.3)
		assert(state.headingX > 0.5, `expected steering to still work, got {state.headingX}`)
	end,

	["knockback has a hard cap and refuses bad numbers"] = function()
		local state = Momentum.applyKnock(atSpeed(0), CFG, 9000, 0)
		assert(state.knockX == 250, `expected the cap, got {state.knockX}`)
		local start = atSpeed(10)
		assert(Momentum.applyKnock(start, CFG, 0 / 0, 0) == start, "NaN must change nothing")
		assert(
			Momentum.applyKnock(start, CFG, math.huge, 0) == start,
			"infinity must change nothing"
		)
	end,

	["a propel keeps knockback running"] = function()
		local state = Momentum.applyKnock(atSpeed(36), CFG, 50, 0)
		state = propel(state, 0, -1)
		assert(state.knockX == 50, "a propel must not erase knockback")
		state = run(state, 0, -1, 0.1)
		assert(
			(state.knockX or 0) > 40,
			`expected it to fade during the propel too, got {state.knockX}`
		)
	end,

	["turns wider at high speed than at low speed"] = function()
		local low, high = arcWidth(8), arcWidth(36)
		assert(high > low * 3, `expected a much wider arc at speed: low {low}, high {high}`)
	end,

	["steering sideways keeps momentum"] = function()
		local state = run(atSpeed(36), 1, 0, 0.5)
		assert(state.speed > 30, `a swerve must not dump speed, got {state.speed}`)
	end,

	["reversing at speed is a turn, not a flip"] = function()
		local oneFrame = Momentum.step(atSpeed(36), CFG, 0, 1, true, DT)
		assert(oneFrame.headingZ < -0.99, "heading must not flip in one frame")
		local later = run(atSpeed(36), 0, 1, 2)
		assert(
			near(later.headingZ, 1, 0.01),
			`expected to finish pointing backward, got {later.headingZ}`
		)
		assert(later.speed > 10, "expected to be moving the new way")
	end,

	["standing still faces the input at once"] = function()
		local state = Momentum.step(Momentum.new(), CFG, 1, 0, true, DT)
		assert(near(state.headingX, 1, 0.0001), "expected an instant turn from rest")
	end,

	["air control is much weaker than ground control"] = function()
		local ground = run(atSpeed(10), 0, -1, 0.5, true)
		local air = run(atSpeed(10), 0, -1, 0.5, false)
		assert(
			air.speed < ground.speed - 5,
			`expected weak air acceleration: {air.speed} vs {ground.speed}`
		)
		local turned = run(atSpeed(36), 1, 0, 0.25, false)
		assert(turned.headingX < 0.2, `expected a slow air turn, got {turned.headingX}`)
	end,

	["a partly pushed stick aims for a lower speed"] = function()
		local state = run(Momentum.new(), 0, -0.5, 4)
		assert(near(state.speed, 18, 0.01), `expected half max speed, got {state.speed}`)
	end,

	["steps add up the same at different frame rates"] = function()
		local fast, slow = atSpeed(20), atSpeed(20)
		for _ = 1, 120 do
			fast = Momentum.step(fast, CFG, 1, -1, true, 1 / 120)
		end
		for _ = 1, 30 do
			slow = Momentum.step(slow, CFG, 1, -1, true, 1 / 30)
		end
		assert(near(fast.speed, slow.speed, 0.01), `speed differs: {fast.speed} vs {slow.speed}`)
		assert(
			near(fast.headingX, slow.headingX, 0.01),
			`heading differs: {fast.headingX} vs {slow.headingX}`
		)
	end,

	["bad numbers cannot poison the state"] = function()
		local start = atSpeed(20)
		local nan = 0 / 0
		for _, state in
			{
				Momentum.step(start, CFG, nan, 1, true, DT),
				Momentum.step(start, CFG, math.huge, 0, true, DT),
			}
		do
			assert(
				state.speed == state.speed and state.headingX == state.headingX,
				"NaN reached the state"
			)
		end
		assert(
			Momentum.step(start, CFG, 1, 0, true, nan) == start,
			"a NaN step must change nothing"
		)
		assert(
			Momentum.step(start, CFG, 1, 0, true, -1) == start,
			"a negative step must change nothing"
		)
	end,

	["a rebound's speed holds through the air with no keys or running forward"] = function()
		local state = Momentum.moving(Momentum.new(0, -1), 0, -1, 84)
		local keep: number? = 84
		for _ = 1, 60 do
			state = Momentum.step(state, CFG, 0, 0, true, DT)
			state, keep = Momentum.airKeep(state, keep :: number, 0, 0)
		end
		assert(state.speed == 84 and keep == 84, `no keys left {state.speed}`)
		for _ = 1, 60 do
			state = Momentum.step(state, CFG, 0, -1, true, DT)
			state, keep = Momentum.airKeep(state, keep :: number, 0, -1)
		end
		assert(state.speed == 84, `W left {state.speed}`)
	end,

	["steering sideways turns a rebound without slowing it"] = function()
		local state = Momentum.moving(Momentum.new(0, -1), 0, -1, 84)
		local keep: number? = 84
		for _ = 1, 30 do
			state = Momentum.step(state, CFG, 1, 0, true, DT)
			state, keep = Momentum.airKeep(state, keep :: number, 1, 0)
		end
		assert(state.headingX > 0.05, `didn't turn: {state.headingX}`)
		assert(state.speed == 84, `slowed to {state.speed}`)
	end,

	["pushing against a rebound slows it, and the loss stays"] = function()
		local state = Momentum.moving(Momentum.new(0, -1), 0, -1, 84)
		local keep: number? = 84
		for _ = 1, 30 do
			state = Momentum.step(state, CFG, 0, 1, true, DT, "back")
			state, keep = Momentum.airKeep(state, keep :: number, 0, 1)
		end
		local slowed = state.speed
		assert(slowed < 84 and keep == slowed, `speed {slowed}, keep {keep}`)
		state = Momentum.step(state, CFG, 0, 0, true, DT)
		state, keep = Momentum.airKeep(state, keep :: number, 0, 0)
		assert(state.speed == slowed, "it didn't come back")
	end,

	["a hit ends a rebound's hold"] = function()
		local state = table.clone(Momentum.moving(Momentum.new(0, -1), 0, -1, 84))
		state.knockX = 30
		local _, keep = Momentum.airKeep(state, 84, 0, 0)
		assert(keep == nil, "should have let go")
	end,

	["landing from a rebound drops to running speed, same way"] = function()
		local state = Momentum.moving(Momentum.new(0, -1), 1, 0, 84)
		local landed = Momentum.landed(state, CFG)
		assert(landed.speed == CFG.MaxSpeed, `speed {landed.speed}`)
		assert(landed.headingX == 1, "direction")
		assert(
			Momentum.landed(Momentum.moving(state, 1, 0, 10), CFG).speed == 10,
			"slow stays slow"
		)
	end,

	["heading stays a unit vector"] = function()
		local state = atSpeed(30)
		for i = 1, 2000 do
			state = Momentum.step(state, CFG, math.cos(i / 40), math.sin(i / 40), true, DT)
		end
		local length = math.sqrt(state.headingX ^ 2 + state.headingZ ^ 2)
		assert(near(length, 1, 0.0001), `heading length drifted to {length}`)
	end,

	["a tap dash is the plain one, and a charged one is faster"] = function()
		local tap = propel(atSpeed(36), 0, -1)
		assert(tap.dashPeak == CFG.PropelSpeed, `tap peak {tap.dashPeak}`)
		assert(tap.dashTurn == CFG.PropelTurnScale, "a tap steers as before")
		local full = Momentum.tryPropel(atSpeed(36), CFG, 0, -1, nil, 1) :: Momentum.State
		assert(full.dashPeak == CFG.PropelChargedSpeed, `full peak {full.dashPeak}`)
		local half = Momentum.tryPropel(atSpeed(36), CFG, 0, -1, nil, 0.5) :: Momentum.State
		assert(half.dashPeak > tap.dashPeak and half.dashPeak < full.dashPeak, "half sits between")
		-- nonsense power is a tap or a full charge, never more
		local over = Momentum.tryPropel(atSpeed(36), CFG, 0, -1, nil, 50) :: Momentum.State
		assert(over.dashPeak == CFG.PropelChargedSpeed, "power went past full")
		local bad = Momentum.tryPropel(atSpeed(36), CFG, 0, -1, nil, 0 / 0) :: Momentum.State
		assert(bad.dashPeak == CFG.PropelSpeed, "a NaN power should be a tap")
	end,

	["holding charges up to one second and no further"] = function()
		assert(Momentum.chargePower(CFG, 0) == 0)
		assert(near(Momentum.chargePower(CFG, CFG.PropelChargeSeconds / 2), 0.5, 1e-6))
		assert(Momentum.chargePower(CFG, CFG.PropelChargeSeconds * 3) == 1)
		assert(Momentum.chargePower(CFG, -1) == 0)
	end,

	["a charged dash is harder to steer"] = function()
		local function bend(power: number): number
			local state = Momentum.tryPropel(atSpeed(36), CFG, 0, -1, nil, power) :: Momentum.State
			for _ = 1, 30 do
				state = Momentum.step(state, CFG, 1, 0, true, DT, "side", 1)
			end
			assert((state.propelLeft or 0) > 0, "the dash ended early")
			return math.abs(math.atan2(state.headingX, -state.headingZ))
		end
		local tap, full = bend(0), bend(1)
		assert(full > 0, "a full charge can't be steered at all")
		assert(full < tap * 0.5, `full bent {full}, tap {tap}`)
	end,

	["charging a dash slows you to a creep, and you can still creep"] = function()
		local state = atSpeed(36)
		for _ = 1, 60 do
			state = Momentum.step(state, CFG, 0, -1, true, DT)
			state = Momentum.chargeSlow(state, CFG, DT)
		end
		assert(state.speed == CFG.PropelChargeMoveSpeed, `still doing {state.speed}`)
		assert(CFG.PropelChargeMoveSpeed < CFG.MaxSpeed / 3, "the creep isn't slow")
		-- already slower: left alone
		local slow = atSpeed(2)
		assert(Momentum.chargeSlow(slow, CFG, DT) == slow)
		-- it's a brake, not a wall: one frame doesn't stop a runner dead
		local once = Momentum.chargeSlow(atSpeed(36), CFG, DT)
		assert(once.speed < 36 and once.speed > CFG.PropelChargeMoveSpeed)
	end,

	["a push dash rises over its onset, is carried and steered, and the drag brings it back to the run"] = function()
		local spec: Momentum.Push =
			{ to = 130, rate = 80 / 0.05, run = 50, drag = 40, perSpeed = 2.5 }
		local s = Momentum.push(Momentum.moving(Momentum.new(), 0, -1, 50), 0, -1, spec)
		assert(s.push ~= nil and s.speed == 50, "nothing moves until the step")
		local dt = 1 / 60
		s = Momentum.step(s, CFG, 0, -1, true, dt, nil, nil, 50)
		assert(s.speed > 50 and s.speed < 130, "it goes in over the onset, not in one frame")
		for _ = 1, 2 do -- 80 studs/s in 0.05 s is three frames at 60
			s = Momentum.step(s, CFG, 0, -1, true, dt, nil, nil, 50)
		end
		assert(s.speed == 130 and s.push and s.push.carried, "risen to its top, now carried")
		local before = s.speed
		s = Momentum.step(s, CFG, 0, -1, true, dt, nil, nil, 50)
		local heavy = before - s.speed
		assert(math.abs(heavy - (40 + 2.5 * 80) * dt) < 1e-6, "the drag is heavy at the top")
		-- steering: holding a key to the right bends the heading, at the running turn rate
		local turned = Momentum.step(s, CFG, 1, 0, true, dt, nil, nil, 50)
		assert(turned.headingX > 0.001 and turned.headingX < 0.2, "it bends, a little at a time")
		-- carried with the key held: back at the run in well under 2 s, and then no longer pushed
		local t = 0
		while s.push and t < 3 do
			s = Momentum.step(s, CFG, 0, -1, true, dt, nil, nil, 50)
			t += dt
		end
		assert(s.push == nil and t < 1.5, "over once the drag has it at the run")
		assert(s.speed <= 50 + 1e-6, "no boost left over")
	end,

	["a push dash brakes harder held against, carries on with no keys, and ends on a hit or a stop"] = function()
		local spec: Momentum.Push =
			{ to = 130, rate = 1e9, run = 50, drag = 40, perSpeed = 2.5, carried = true }
		local s = Momentum.moving(Momentum.new(), 0, -1, 130)
		s = Momentum.push(s, 0, -1, spec)
		s.push = spec
		local dt = 1 / 60
		local held = Momentum.step(s, CFG, 0, -1, true, dt, nil, nil, 50)
		local braked = Momentum.step(s, CFG, 0, 1, true, dt, nil, nil, 50)
		local free = Momentum.step(s, CFG, 0, 0, true, dt, nil, nil, 50)
		assert(braked.speed < held.speed, "holding against it brakes it on top of the drag")
		assert(free.speed == held.speed and free.push ~= nil, "letting go does not stop it")
		assert(Momentum.stopped(s).push == nil, "a stop ends it")
		assert(Momentum.applyKnock(s, CFG, 10, 0).push == nil, "a hit ends it")
		local cut = Momentum.endPush(s)
		assert(cut.push == nil and cut.speed == 50, "a skill cutting it leaves the running speed")
	end,
}
