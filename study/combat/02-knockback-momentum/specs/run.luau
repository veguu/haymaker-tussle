--!strict
-- Lune specs for the punch timeline study. Run from the repo root:
--   lune run "study/combat/02-knockback-momentum/specs/run"
-- Each check prints PASS or FAIL with its numbers; the process exits 1 on any failure.

local roblox = require("@lune/roblox")
local process = require("@lune/process")

local Config = require("../src/shared/Config")
local Timeline = require("../src/shared/Timeline")
local Hitbox = require("../src/shared/Hitbox")
local Knockback = require("../src/shared/Knockback")
local RateLimit = require("../src/shared/RateLimit")
local Clip = require("../src/shared/JabRight")
local Momentum = require("../src/shared/Momentum")
local WallBounce = require("../src/shared/WallBounce")

local CFrame = roblox.CFrame
local Vector3 = roblox.Vector3

local passed, failed = 0, 0
local function check(name: string, ok: boolean, detail: string?)
	if ok then
		passed += 1
		print(`PASS  {name}{if detail then "  (" .. detail .. ")" else ""}`)
	else
		failed += 1
		print(`FAIL  {name}{if detail then "  (" .. detail .. ")" else ""}`)
	end
end
local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

local function cfgWith(overrides: { [string]: any }?): any
	local c = table.clone(Config.Punch)
	for k, v in overrides or {} do
		c[k] = v
	end
	return c
end

-- Steps the timeline at a given frame rate from t0 to t1, collecting events.
local function run(cfg: any, s: any, t0: number, t1: number, fps: number): { any }
	local all = {}
	local t = t0
	while t <= t1 + 1e-9 do
		for _, e in Timeline.advance(cfg, s, t) do
			table.insert(all, e)
		end
		t += 1 / fps
	end
	return all
end

print("== phases")
do
	local cfg = cfgWith()
	local s = Timeline.new()
	check("idle press starts", Timeline.press(cfg, s, 0) == "started" and s.phase == "startup")
	local events = run(cfg, s, 0, 1, 60)
	local kinds = {}
	for _, e in events do
		table.insert(kinds, `{e.kind}@{string.format("%.3f", e.at)}`)
	end
	local joined = table.concat(kinds, " ")
	check(
		"startup->active->miss->ready at scheduled times",
		joined == "active@0.160 miss@0.210 ready@0.410",
		joined
	)
end

print("== frame-rate independence")
do
	local cfg = cfgWith()
	local results = {}
	for _, fps in { 10, 30, 60, 144 } do
		local s = Timeline.new()
		Timeline.press(cfg, s, 0.003)
		local events = run(cfg, s, 0.003, 1, fps)
		local parts = {}
		for _, e in events do
			table.insert(parts, string.format("%s%.4f", e.kind, e.at))
		end
		table.insert(results, table.concat(parts, ","))
	end
	check(
		"same event times at 10/30/60/144 fps",
		results[1] == results[2] and results[2] == results[3] and results[3] == results[4]
	)
end

print("== buffer")
do
	local cfg = cfgWith()
	-- A miss is ready at 0.41. A press at 0.33 (0.08 early) is remembered and thrown at exactly 0.41.
	local s = Timeline.new()
	Timeline.press(cfg, s, 0)
	Timeline.advance(cfg, s, 0.33)
	local r = Timeline.press(cfg, s, 0.33)
	local r2 = Timeline.press(cfg, s, 0.36) -- mashing again: must not double
	local events = Timeline.advance(cfg, s, 0.47) -- a late frame
	local starts = 0
	local startAt = -1
	for _, e in events do
		if e.kind == "start" then
			starts += 1
			startAt = e.at
		end
	end
	check("press 0.08 before ready buffers", r == "buffered" and r2 == "buffered")
	check(
		"buffered punch starts on time despite a late frame",
		near(startAt, 0.41),
		`start at {startAt}`
	)
	check("buffered punch's own schedule is from 0.41", near(s.activeAt, 0.41 + cfg.Startup))
	-- Watch long enough for a second, wrong punch to come out (each takes 0.41 s on a miss).
	for _, e in run(cfg, s, 0.48, 2, 60) do
		if e.kind == "start" then
			starts += 1
		end
	end
	check("buffered press never doubles (watched to 2 s)", starts == 1, `{starts} starts`)

	-- Too early: 0.15 before ready is refused and remembers nothing.
	local s2 = Timeline.new()
	Timeline.press(cfg, s2, 0)
	Timeline.advance(cfg, s2, 0.26)
	check("press 0.15 before ready is refused", Timeline.press(cfg, s2, 0.26) == "refused")
	local ev2 = Timeline.advance(cfg, s2, 1)
	local any = false
	for _, e in ev2 do
		any = any or e.kind == "start"
	end
	check("refused press throws nothing later", not any)

	-- Presses during startup and active are refused, not buffered.
	local s3 = Timeline.new()
	Timeline.press(cfg, s3, 0)
	check("press in startup refused", Timeline.press(cfg, s3, 0.05) == "refused")
	Timeline.advance(cfg, s3, 0.17)
	check("press in active refused", Timeline.press(cfg, s3, 0.17) == "refused")

	-- After a hit, recovery is HitRecovery from the hit: a buffered press comes out then.
	local s4 = Timeline.new()
	Timeline.press(cfg, s4, 0)
	Timeline.advance(cfg, s4, 0.17)
	Timeline.land(cfg, s4, 0.17)
	check("hit recovery ends at hit + 0.1", near(s4.readyAt, 0.27))
	check("press in hit recovery buffers", Timeline.press(cfg, s4, 0.2) == "buffered")
	local ev4 = Timeline.advance(cfg, s4, 0.3)
	check(
		"buffered after hit starts at 0.27",
		#ev4 == 2 and ev4[2].kind == "start" and near(ev4[2].at, 0.27)
	)
end

print("== cancel rules")
do
	local cfg = cfgWith({ TradeGrace = 0.05 })
	-- Hazard during startup cancels.
	local s = Timeline.new()
	Timeline.press(cfg, s, 0)
	check(
		"hazard in startup cancels",
		Timeline.struck(cfg, s, 0.1, "hazard") == "cancelled" and s.phase == "recovery"
	)
	-- Hazard during active doesn't.
	local s2 = Timeline.new()
	Timeline.press(cfg, s2, 0)
	Timeline.advance(cfg, s2, 0.17)
	check(
		"hazard in active doesn't cancel",
		Timeline.struck(cfg, s2, 0.17, "hazard") == "throwing" and s2.phase == "active"
	)
	-- Hazard during recovery doesn't.
	Timeline.advance(cfg, s2, 0.3)
	check(
		"hazard in recovery doesn't cancel",
		Timeline.struck(cfg, s2, 0.3, "hazard") == "none" and s2.phase == "recovery"
	)
	-- Hazard right at the end of startup still cancels (no grace for hazards).
	local s3 = Timeline.new()
	Timeline.press(cfg, s3, 0)
	check(
		"hazard 0.01 before throw still cancels",
		Timeline.struck(cfg, s3, 0.15, "hazard") == "cancelled"
	)
	-- Cancel clears a buffered press.
	local s4 = Timeline.new()
	Timeline.press(cfg, s4, 0)
	Timeline.advance(cfg, s4, 0.35)
	Timeline.press(cfg, s4, 0.35)
	Timeline.struck(cfg, s4, 0.36, "hazard") -- in recovery: no cancel, buffer stays
	check("hit in recovery keeps the buffer", s4.bufferedAt ~= nil)

	-- A punch hit in early startup cancels (the owner's rule: a clearly faster punch cancels the windup).
	local s5 = Timeline.new()
	Timeline.press(cfg, s5, 0)
	check(
		"punch hit in early startup cancels",
		Timeline.struck(cfg, s5, 0.05, "punch") == "cancelled"
	)
	-- A punch hit inside TradeGrace of the throw counts as thrown.
	local s6 = Timeline.new()
	Timeline.press(cfg, s6, 0)
	check(
		"punch hit 0.04 before throw (grace 0.05) is a near-tie",
		Timeline.struck(cfg, s6, 0.12, "punch") == "throwing" and s6.phase == "startup"
	)
	local s7 = Timeline.new()
	Timeline.press(cfg, s7, 0)
	check(
		"punch hit 0.06 before throw (grace 0.05) cancels",
		Timeline.struck(cfg, s7, 0.10, "punch") == "cancelled"
	)
	local cfg10 = cfgWith({ TradeGrace = 0.10 })
	local s8 = Timeline.new()
	Timeline.press(cfg10, s8, 0)
	check(
		"same 0.06 with grace 0.10 is a near-tie",
		Timeline.struck(cfg10, s8, 0.10, "punch") == "throwing"
	)
end

print("== contact and trade")
do
	local cfg = cfgWith({ TradeGrace = 0.05 })
	local function pair(bPressAt: number): (any, any)
		local a, b = Timeline.new(), Timeline.new()
		Timeline.press(cfg, a, 0)
		Timeline.press(cfg, b, bPressAt)
		return a, b
	end
	-- Both thrown, B reaches back: trade, both land.
	do
		local a, b = pair(-0.01)
		Timeline.advance(cfg, a, 0.165)
		Timeline.advance(cfg, b, 0.165)
		local r = Timeline.contact(cfg, a, b, 0.165, true)
		check(
			"both active + reach back = trade",
			r == "trade" and a.outcome == "trade" and b.outcome == "trade"
		)
	end
	-- Both thrown, B doesn't reach: A's hit, B keeps throwing.
	do
		local a, b = pair(-0.01)
		Timeline.advance(cfg, a, 0.165)
		Timeline.advance(cfg, b, 0.165)
		local r, st = Timeline.contact(cfg, a, b, 0.165, false)
		check(
			"B active, no reach = hit, B still throwing",
			r == "hit" and st == "throwing" and b.phase == "active"
		)
	end
	-- B is 0.03 behind (inside grace 0.05) and reaches: trade.
	do
		local a, b = pair(0.03)
		Timeline.advance(cfg, a, 0.165)
		Timeline.advance(cfg, b, 0.165)
		local r = Timeline.contact(cfg, a, b, 0.165, true)
		check("B 0.03 behind, grace 0.05 = trade", r == "trade")
	end
	-- B is 0.08 behind (outside grace 0.05): B's windup cancelled.
	do
		local a, b = pair(0.08)
		Timeline.advance(cfg, a, 0.165)
		Timeline.advance(cfg, b, 0.165)
		local r, st = Timeline.contact(cfg, a, b, 0.165, true)
		check(
			"B 0.08 behind, grace 0.05 = B cancelled",
			r == "hit" and st == "cancelled" and b.outcome == "cancelled"
		)
	end
	-- The owner's pick (keys "2 5 7"): the default grace is 0.10, so the same 0.08 near-tie trades.
	do
		local d = cfgWith()
		local a, b = Timeline.new(), Timeline.new()
		Timeline.press(d, a, 0)
		Timeline.press(d, b, 0.08)
		Timeline.advance(d, a, 0.165)
		Timeline.advance(d, b, 0.165)
		local r = Timeline.contact(d, a, b, 0.165, true)
		check(
			"default grace (the owner's 0.10): B 0.08 behind = trade",
			near(d.TradeGrace, 0.10) and r == "trade"
		)
	end
end

print("== hitbox")
do
	local cfg = cfgWith()
	local root = CFrame.new(0, 3, 0) -- facing -Z
	check("target 3 ahead is inside", Hitbox.contains(cfg, root, Vector3.new(0, 3, -3)))
	check(
		"target 6 ahead is inside (edge+radius)",
		Hitbox.contains(cfg, root, Vector3.new(0, 3, -6.4))
	)
	check("target 7 ahead is outside", not Hitbox.contains(cfg, root, Vector3.new(0, 3, -7)))
	check("target behind is outside", not Hitbox.contains(cfg, root, Vector3.new(0, 3, 2)))
	local turned = CFrame.new(0, 3, 0) * CFrame.Angles(0, math.rad(90), 0) -- now facing -X
	check(
		"turned 90: target ahead on -X inside",
		Hitbox.contains(cfg, turned, Vector3.new(-3, 3, 0))
	)
	check(
		"turned 90: target on -Z outside",
		not Hitbox.contains(cfg, turned, Vector3.new(0, 3, -4))
	)

	-- Sweep: two fighters crossing fast between frames are still found.
	local h = Hitbox.history(1)
	Hitbox.record(h, 0, CFrame.new(0, 3, 0))
	Hitbox.record(h, 1 / 30, CFrame.new(0, 3, -2))
	local target = Hitbox.history(1)
	Hitbox.record(target, 0, CFrame.new(-20, 3, -5))
	Hitbox.record(target, 1 / 30, CFrame.new(20, 3, -5)) -- 1200 studs/s crossing
	local foundPerFrame = Hitbox.contains(
		cfg,
		Hitbox.at(h, 1 / 30) :: any,
		(Hitbox.at(target, 1 / 30) :: any).Position
	)
	local foundSwept = false
	for _, t in Hitbox.sweepTimes(0, 1 / 30, cfg.SweepStep) do
		local a = Hitbox.at(h, t) :: any
		local b = Hitbox.at(target, t) :: any
		foundSwept = foundSwept or Hitbox.contains(cfg, a, b.Position)
	end
	check(
		"a fast crossing: once per frame misses, sweep finds it",
		(not foundPerFrame) and foundSwept
	)

	local speed = Hitbox.speed(h, 0.1)
	check("server-measured speed", near(speed, 60), `{speed} studs/s`)
end

print("== knockback (piece 2: moderate default)")
do
	local kb = Config.Knockback
	local hit = Knockback.strength(kb, 30, 1)
	check("hit: Base + 30 x SpeedScale", near(hit, kb.Base + 30 * kb.SpeedScale), `{hit}`)
	local trade = Knockback.strength(kb, 30, Config.Punch.TradeSpeedShare)
	check(
		"trade: Base + other's 30 x SpeedScale x 0.5",
		near(trade, kb.Base + 30 * kb.SpeedScale * 0.5),
		`{trade}`
	)
	local standing = Knockback.strength(kb, 0, 1)
	local running = Knockback.strength(kb, Config.Run.MaxSpeed, 1)
	check(
		"the puncher's speed decides most of it (top speed vs standing)",
		running >= 2 * standing,
		`standing {standing}, top speed {running}`
	)
	check(
		"capped at Cap",
		near(Knockback.strength(kb, 1000, 1), kb.Cap),
		`{Knockback.strength(kb, 1000, 1)}`
	)
	check(
		"stagger multiplies past Cap, never past MaxSpeed",
		near(Knockback.strength(kb, 1000, 1, 2), kb.Cap * 2)
			and near(Knockback.strength(kb, 1000, 1, 100), kb.MaxSpeed)
	)
	local x, y, z = Knockback.velocity(kb, 0, 0, 0, -3, 0, -1, 50)
	check("pushed along puncher -> target", near(x, 0) and near(z, -50) and near(y, kb.Up))
	local fx, _, fz = Knockback.velocity(kb, 0, 0, 0, 0, 1, 0, 50)
	check("on top of each other: falls back to facing", near(fx, 50) and near(fz, 0))
end

print("== steering while sliding")
do
	local accel = Config.Knockback.SteerAccel
	-- Sliding along +X at 50. Input straight sideways (+Z) bends it; input along the slide does nothing.
	local sx, sz = Knockback.steer(50, 0, 0, 1, accel, 1 / 60)
	check("sideways input pushes sideways only", near(sx, 0) and near(sz, accel / 60), `{sx}, {sz}`)
	local ax, az = Knockback.steer(50, 0, 1, 0, accel, 1 / 60)
	check("input along the slide can't speed it up", near(ax, 0) and near(az, 0))
	local bx, bz = Knockback.steer(50, 0, -1, 0, accel, 1 / 60)
	check("input against the slide can't brake it", near(bx, 0) and near(bz, 0))
	local nx, nz = Knockback.steer(0, 0, 0, 1, accel, 1 / 60)
	check("no slide, no steering", near(nx, 0) and near(nz, 0))
	-- A/D are relative to the SLIDE: sliding toward -Z (forward), D pushes to +X (the slide's right), A to -X.
	local rx, rz = Knockback.steerSide(0, -50, 1, accel, 1 / 60)
	check("D pushes to the slide's right", rx > 0 and near(rz, 0), `{rx}, {rz}`)
	local lx = Knockback.steerSide(0, -50, -1, accel, 1 / 60)
	check("A pushes to the slide's left", lx < 0, `{lx}`)
	local zx, zz = Knockback.steerSide(0, -50, 0, accel, 1 / 60)
	check("no key, no steering", near(zx, 0) and near(zz, 0))
	-- A/D follow the SCREEN. Camera looking toward -Z, so the screen's right is +X. Holding D must push toward +X
	-- whether the slide comes back toward the camera (+Z, the usual case after a hit) or goes away from it (-Z).
	for _, case in
		{
			{ name = "sliding back toward the camera", vz = 50 },
			{ name = "sliding away", vz = -50 },
		}
	do
		local sign = Knockback.screenSign(0, case.vz, 1, 0)
		local px = Knockback.steerSide(0, case.vz, 1 * sign, accel, 1 / 60)
		local qx = Knockback.steerSide(0, case.vz, -1 * sign, accel, 1 / 60)
		check(
			`{case.name}: D goes screen-right, A screen-left`,
			px > 0 and qx < 0,
			`sign {sign}, D {px}, A {qx}`
		)
	end
	check(
		"sliding straight across the screen: falls back to the slide's own right",
		Knockback.screenSign(50, 0, 1, 0) == 1
	)
	-- Hold D through a whole slide at 56: a wide arc (the owner wanted much more curve), but no full loop.
	local vx, vz = 56, 0
	local g = 196.2 * Config.Knockback.SlideFriction
	local t = 0
	local heading = 0
	local lastAngle = 0
	while math.sqrt(vx * vx + vz * vz) > Config.Knockback.StopSpeed and t < 3 do
		local dx, dz = Knockback.steerSide(vx, vz, 1, accel, 1 / 60)
		vx += dx
		vz += dz
		local s = math.sqrt(vx * vx + vz * vz)
		local slow = math.max(s - g / 60, 0) / s -- friction
		vx *= slow
		vz *= slow
		local a = math.atan2(vz, vx)
		local d = a - lastAngle
		if d > math.pi then
			d -= 2 * math.pi
		elseif d < -math.pi then
			d += 2 * math.pi
		end
		heading += d
		lastAngle = a
		t += 1 / 60
	end
	local turned = math.abs(math.deg(heading))
	check(
		"full slide at 56 with D held: a wide arc, 45 to 150 degrees",
		turned > 45 and turned < 150,
		string.format("turned %.1f deg over %.2f s", turned, t)
	)
end

print("== rate limit")
do
	local b = RateLimit.new(3, 0)
	local ok = 0
	for i = 0, 99 do
		if RateLimit.take(b, i * 0.01, 8, 3) then -- 100 requests in 1 s
			ok += 1
		end
	end
	check("100 requests in a second: about burst + 8 pass", ok >= 10 and ok <= 12, `{ok} passed`)
end

print("== clip vs phases")
do
	local strike = Clip.strike
	for _, startup in Config.Presets.Startup do
		local speed = strike / startup
		print(
			string.format(
				"  startup %.2f: windup plays at %.2fx so the strike frame (%.3f s) meets the throw",
				startup,
				speed,
				strike
			)
		)
	end
	check(
		"clip strike is inside the 0.16 startup's first active frame",
		math.abs(strike - 0.16) <= Config.Punch.Active,
		`strike {strike}, startup 0.16`
	)
end

-- Piece 2 ------------------------------------------------------------------------------------------------------

print("== cancel lockout (piece 2)")
do
	local cfg = cfgWith({ TradeGrace = 0.05, CancelLockout = 0.2 })
	local s = Timeline.new()
	Timeline.press(cfg, s, 0)
	Timeline.struck(cfg, s, 0.05, "punch")
	check(
		"a cancelled windup is locked out until hit + 0.2",
		s.phase == "recovery" and near(s.readyAt, 0.25),
		`phase {s.phase} ready {s.readyAt}`
	)
	check("press 0.05 after the cancel is refused", Timeline.press(cfg, s, 0.1) == "refused")
	check("press 0.08 before the lockout ends buffers", Timeline.press(cfg, s, 0.17) == "buffered")
	local starts = {}
	for _, e in run(cfg, s, 0.17, 1, 60) do
		if e.kind == "start" then
			table.insert(starts, e.at)
		end
	end
	check(
		"the buffered punch starts exactly when the lockout ends",
		#starts == 1 and near(starts[1], 0.25),
		`starts {table.concat(starts, ",")}`
	)
	-- The faster hit wins the exchange: the cancelled fighter can't throw back before the winner is ready again.
	local a, b = Timeline.new(), Timeline.new()
	Timeline.press(cfg, a, 0)
	Timeline.press(cfg, b, 0.1)
	run(cfg, a, 0, 0.16, 240)
	local r, st = Timeline.contact(cfg, a, b, 0.16, false)
	check(
		"winner ready (hit recovery) no later than the loser's lockout",
		r == "hit" and st == "cancelled" and a.readyAt <= b.readyAt + 1e-9,
		`winner ready {a.readyAt}, loser ready {b.readyAt}`
	)
	local cfg0 = cfgWith({ CancelLockout = 0 })
	local s0 = Timeline.new()
	Timeline.press(cfg0, s0, 0)
	Timeline.struck(cfg0, s0, 0.05, "hazard")
	check("lockout 0 gives the old behaviour (ready at the hit)", near(s0.readyAt, 0.05))
end

print("== running (Momentum)")
local function runCfg(over: { [string]: any }?): any
	local c = table.clone(Config.Run)
	for k, v in over or {} do
		c[k] = v
	end
	return c
end
-- Steps with a fixed world input for `seconds` at `fps`, returning the state and the distance travelled.
local function drive(
	cfg: any,
	s: any,
	ix: number,
	iz: number,
	seconds: number,
	fps: number
): (any, number)
	local dist = 0
	local steps = math.round(seconds * fps)
	for _ = 1, steps do
		Momentum.step(cfg, s, ix, iz, 1 / fps)
		local vx, vz = Momentum.velocity(s)
		dist += math.sqrt(vx * vx + vz * vz) / fps
	end
	return s, dist
end
do
	local cfg = runCfg()
	local s = Momentum.new(1, 0)
	local t, steps = 0, 0
	while s.speed < cfg.MaxSpeed - 1e-9 and steps < 10000 do
		Momentum.step(cfg, s, 1, 0, 1 / 60)
		steps += 1
		t += 1 / 60
	end
	check(
		"time to top speed = MaxSpeed / Acceleration",
		math.abs(t - cfg.MaxSpeed / cfg.Acceleration) <= 1 / 60 + 1e-9,
		string.format("%.3f s (expected %.3f)", t, cfg.MaxSpeed / cfg.Acceleration)
	)
	check("never above top speed with the key held", s.speed <= cfg.MaxSpeed + 1e-9)
	local half = Momentum.new(1, 0)
	drive(cfg, half, 0.5, 0, 3, 60)
	check("half input runs at half top speed", near(half.speed, cfg.MaxSpeed / 2), `{half.speed}`)

	-- Frame rate: the same speed after 0.7 s of accelerating and after 1.5 s of coasting.
	local results = {}
	for _, fps in { 10, 30, 60, 144 } do
		local r = Momentum.new(1, 0)
		drive(cfg, r, 1, 0, 0.5, fps)
		local accel = r.speed
		drive(cfg, r, 1, 0, 1.5, fps)
		drive(cfg, r, 0, 0, 1.5, fps)
		table.insert(results, { accel, r.speed })
	end
	local same = true
	for _, r in results do
		same = same
			and math.abs(r[1] - results[1][1]) < 1e-6
			and math.abs(r[2] - results[1][2]) < 1e-6
	end
	check(
		"same accel (0.5 s) and coast (1.5 s) speeds at 10/30/60/144 fps",
		same,
		string.format("accel %.3f, coast %.3f", results[1][1], results[1][2])
	)

	-- Coast: holds, then falls to zero over the fall time. Distance = top x hold + top x fall x (1 - 1/(1+curve)).
	local c = Momentum.new(1, 0)
	c.speed = cfg.MaxSpeed
	drive(cfg, c, 0, 0, cfg.CoastHoldSeconds - 0.01, 240)
	check("coast holds full speed during the hold", near(c.speed, cfg.MaxSpeed), `{c.speed}`)
	local c2 = Momentum.new(1, 0)
	c2.speed = cfg.MaxSpeed
	local _, coastDist =
		drive(cfg, c2, 0, 0, cfg.CoastHoldSeconds + cfg.CoastFallSeconds + 0.1, 600)
	local expected = cfg.MaxSpeed * cfg.CoastHoldSeconds
		+ cfg.MaxSpeed * cfg.CoastFallSeconds * (1 - 1 / (1 + cfg.CoastFallCurve))
	check("coast stops at hold + fall", c2.speed == 0, `{c2.speed}`)
	check(
		"coast distance from top speed",
		math.abs(coastDist - expected) < 0.5,
		string.format("%.1f studs (expected %.1f)", coastDist, expected)
	)

	-- Brake: the opposite key at top speed stops in v / BrakeDeceleration, then reverses.
	local b = Momentum.new(1, 0)
	b.speed = cfg.MaxSpeed
	local bx, tStop = 0, nil
	for i = 1, 600 do
		Momentum.step(cfg, b, -1, 0, 1 / 600)
		local vx = Momentum.velocity(b)
		bx += vx / 600
		if not tStop and vx <= 0 then
			tStop = i / 600
		end
	end
	check(
		"brake time from top speed",
		tStop ~= nil and math.abs(tStop - cfg.MaxSpeed / cfg.BrakeDeceleration) < 0.02,
		string.format("%.3f s (expected %.3f)", tStop or -1, cfg.MaxSpeed / cfg.BrakeDeceleration)
	)
	check(
		"after the stop it runs the other way",
		b.hx < -0.99 and b.speed > 0,
		string.format("heading %.2f, speed %.1f", b.hx, b.speed)
	)
	local brakeDist = cfg.MaxSpeed ^ 2 / (2 * cfg.BrakeDeceleration)
	local b2 = Momentum.new(1, 0)
	b2.speed = cfg.MaxSpeed
	local furthest, x = 0, 0
	for _ = 1, 1200 do
		Momentum.step(cfg, b2, -1, 0, 1 / 600)
		x += Momentum.velocity(b2) / 600
		furthest = math.max(furthest, x)
	end
	check(
		"brake distance from top speed",
		math.abs(furthest - brakeDist) < 0.5,
		string.format("%.1f studs (expected %.1f)", furthest, brakeDist)
	)

	-- Turning: the rate falls with speed; at top speed a held turn is a circle of radius v / rate.
	check(
		"turn rate: TurnRateLowSpeed slow, TurnRateHighSpeed at top",
		math.abs(math.deg(Momentum.turnRate(cfg, 0)) - cfg.TurnRateLowSpeed) < 1e-6
			and math.abs(math.deg(Momentum.turnRate(cfg, cfg.MaxSpeed)) - cfg.TurnRateHighSpeed) < 1e-6
			and cfg.TurnRateHighSpeed < cfg.TurnRateLowSpeed
	)
	local tr = Momentum.new(1, 0)
	tr.speed = cfg.MaxSpeed
	local turned, path = 0, 0
	for _ = 1, 120 do
		local hx, hz = tr.hx, tr.hz
		Momentum.step(cfg, tr, -tr.hz, tr.hx, 1 / 240)
		turned += math.abs(math.atan2(hx * tr.hz - hz * tr.hx, hx * tr.hx + hz * tr.hz))
		path += tr.speed / 240
	end
	local radius = path / turned
	local want = cfg.MaxSpeed / Momentum.turnRate(cfg, cfg.MaxSpeed)
	check(
		"turn radius at top speed = v / rate",
		math.abs(radius - want) < 0.05,
		string.format("%.2f studs (expected %.2f)", radius, want)
	)
	local u = Momentum.new(1, 0)
	u.speed = cfg.MaxSpeed
	Momentum.step(cfg, u, -1, 0.001, 1 / 60)
	local oneFrame = math.deg(math.acos(math.clamp(u.hx, -1, 1)))
	check(
		"a U-turn at speed turns at most one frame's rate (no instant flip)",
		oneFrame <= 540 / 60 + 1e-6 and u.braking,
		string.format("%.2f deg in one frame, braking %s", oneFrame, tostring(u.braking))
	)
	local sq = Momentum.new(0.6, 0.8)
	sq.speed = cfg.MaxSpeed
	local minSpeed = sq.speed
	for _ = 1, 240 do
		Momentum.step(cfg, sq, -sq.hz, sq.hx, 1 / 240)
		minSpeed = math.min(minSpeed, sq.speed)
	end
	check(
		"a held turn square to the heading never brakes (rounding)",
		minSpeed > cfg.MaxSpeed - 1e-6,
		string.format("lowest speed %.2f", minSpeed)
	)
	local st = Momentum.new(1, 0)
	Momentum.step(cfg, st, 0, 1, 1 / 60)
	check("standing: faces the input at once", near(st.hz, 1))

	-- Handing back from a slide: no key -> keeps sliding the coast's way, never stops dead.
	local h = Momentum.new(1, 0)
	Momentum.moving(cfg, h, 0, 30)
	drive(cfg, h, 0, 0, 0.1, 60)
	check(
		"handed back at 30 with no key: still moving after 0.1 s",
		h.speed > 25 and h.speed < 30 and near(h.hz, 1),
		string.format("%.2f", h.speed)
	)

	-- Recoil: push fades at PushDecay, speed cut at once, top speed recovers over the given time.
	local rc = Momentum.new(1, 0)
	rc.speed = 40
	Momentum.recoil(rc, -1, 0, 12, 0.5, 1, "smooth")
	check("recoil cuts the run speed by the amount", near(rc.speed, 20), `{rc.speed}`)
	check("recoil adds the push", near(rc.px, -12))
	drive(cfg, rc, 1, 0, 0.1, 60)
	check(
		"push fades at PushDecay",
		math.abs(rc.px - (-12 + cfg.PushDecay * 0.1)) < 1e-6,
		string.format("%.2f", rc.px)
	)
	check(
		"top speed is held down while damped",
		Momentum.topShare(rc) < 1 and Momentum.topShare(rc) > 0.5,
		string.format("%.3f", Momentum.topShare(rc))
	)
	drive(cfg, rc, 1, 0, 1, 60)
	check("top speed fully back after the recovery time", Momentum.topShare(rc) == 1)
	-- Curves, checked off-centre (a symmetric curve matches linear at its midpoint and hides mistakes).
	local o, sm, i =
		Momentum.curve("easeOut", 0.3), Momentum.curve("smooth", 0.3), Momentum.curve("easeIn", 0.3)
	check(
		"at 30% of the recovery: easeOut > smooth > easeIn",
		o > sm and sm > i,
		string.format("%.3f / %.3f / %.3f", o, sm, i)
	)
	check(
		"curves start at 0 and end at 1",
		Momentum.curve("easeIn", 0) == 0 and Momentum.curve("easeOut", 1) == 1
	)
end

print("== stagger (piece 2)")
do
	local old =
		{ PerHit = 7.2, Max = 100, MaxMultiplier = 6, RecoverDelay = 3, RecoverPerSecond = 10 }
	local s = Knockback.newStagger()
	local first = Knockback.staggerHit(old, s, 0)
	check(
		"first hit uses the meter before it (x1)",
		near(first, 1) and near(s.value, 7.2),
		`{first}, meter {s.value}`
	)
	local second = Knockback.staggerHit(old, s, 0.5)
	check("second hit: x(1 + 5 x 7.2/100) = 1.36", near(second, 1.36), `{second}`)
	for i = 1, 20 do
		Knockback.staggerHit(old, s, 1 + i * 0.1)
	end
	check("meter stops at Max", near(s.value, 100), `{s.value}`)
	check("full meter: x6", near(Knockback.staggerMultiplier(old, s.value), 6))
	-- Recovery: nothing for RecoverDelay after the last hit (at 3.0), then 10/s.
	local last = s.lastHit
	local t = last
	for _ = 1, 290 do
		t += 0.01
		Knockback.staggerRecover(old, s, t, 0.01)
	end
	check("no recovery inside the delay", near(s.value, 100), `{s.value} at +2.9 s`)
	for _ = 1, 200 do
		t += 0.01
		Knockback.staggerRecover(old, s, t, 0.01)
	end
	check(
		"then 10/s: about 19 lost by +4.9 s",
		math.abs(s.value - 81) < 0.2,
		string.format("%.2f", s.value)
	)
	local off =
		{ PerHit = 0, Max = 100, MaxMultiplier = 1, RecoverDelay = 3, RecoverPerSecond = 10 }
	local o = Knockback.newStagger()
	local allOne = true
	for i = 1, 10 do
		allOne = allOne and near(Knockback.staggerHit(off, o, i), 1)
	end
	check("stagger off never multiplies (10 hits)", allOne)
end

print("== bumps (piece 2)")
do
	local billiard = { Transfer = 0.8, Keep = 0.2, Rebound = 0, MinClosing = 10 }
	-- Slider at the origin going +X at 50 into a body 3 studs ahead.
	local sx, sz, ox, oz = Knockback.bump(billiard, 0, 0, 50, 0, 3, 0, 0, 0)
	check(
		"billiard head-on: other gets 80%, slider keeps 20%",
		sx ~= nil
			and near(sx :: number, 10)
			and near(ox :: number, 40)
			and near(sz :: number, 0)
			and near(oz :: number, 0),
		`slider {sx}, other {ox}`
	)
	local bounce = { Transfer = 0.6, Keep = 0, Rebound = 0.4, MinClosing = 10 }
	local bx = Knockback.bump(bounce, 0, 0, 50, 0, 3, 0, 0, 0)
	check("bounce: slider comes back at 40%", bx ~= nil and near(bx :: number, -20), `{bx}`)
	-- A glancing hit (body off to the side): only the part along the line between them is shared.
	local gx, gz, gox, goz = Knockback.bump(billiard, 0, 0, 50, 0, 3, 3, 0, 0)
	local along = 50 / math.sqrt(2)
	check(
		"glancing: slider keeps its sideways part",
		gx ~= nil and math.abs((gx :: number) - (50 - along / math.sqrt(2) * 0.8)) < 1e-6,
		string.format(
			"slider (%.1f, %.1f), other (%.1f, %.1f)",
			gx or 0,
			gz or 0,
			gox or 0,
			goz or 0
		)
	)
	check("moving apart: no bump", Knockback.bump(billiard, 0, 0, -50, 0, 3, 0, 0, 0) == nil)
	check("barely closing: no bump", Knockback.bump(billiard, 0, 0, 8, 0, 3, 0, 0, 0) == nil)
	check(
		"both moving the same way at the same speed: no bump",
		Knockback.bump(billiard, 0, 0, 50, 0, 3, 0, 50, 0) == nil
	)
end

print("== wall bounce (piece 2)")
do
	local w = { Scripted = true, Restitution = 1.3, MinRebound = 35, MinImpact = 8 }
	-- Wall facing -X (normal (-1, 0)); body moving +X at 50 straight in.
	local ox, oz = WallBounce.reflect(w, 50, 0, -1, 0)
	check(
		"head-on at 50: leaves at 1.3 x 50 = 65",
		ox ~= nil and near(ox :: number, -65) and near(oz :: number, 0),
		`{ox}`
	)
	local sx = WallBounce.reflect(w, 12, 0, -1, 0)
	check(
		"slow (12) into the wall: still leaves at the minimum 35",
		sx ~= nil and near(sx :: number, -35),
		`{sx}`
	)
	local gx, gz = WallBounce.reflect(w, 30, 40, -1, 0)
	check(
		"glancing: keeps its speed along the wall, bounces the part into it",
		gx ~= nil and near(gx :: number, -39) and near(gz :: number, 40),
		`{gx}, {gz}`
	)
	check("barely touching (5 into it): no bounce", WallBounce.reflect(w, 5, 40, -1, 0) == nil)
	check("moving away from the wall: no bounce", WallBounce.reflect(w, -30, 0, -1, 0) == nil)
end

print("== slide steering fades in (piece 2)")
do
	check(
		"start of the slide (speed = launch, min 0): no steering",
		near(Knockback.steerShare(44, 44, 0, 1), 0)
	)
	check(
		"half faded: half the steering (linear), a quarter (squared)",
		near(Knockback.steerShare(22, 44, 0, 1), 0.5)
			and near(Knockback.steerShare(22, 44, 0, 2), 0.25)
	)
	check("min 10% at the start", near(Knockback.steerShare(44, 44, 0.1, 1), 0.1))
	check("flat (min 1) is full all the way", near(Knockback.steerShare(44, 44, 1, 1), 1))
	-- A whole slide at 44 with D held: the fading steering bends it far less than the flat piece 1 steering.
	local function turned(minShare: number, power: number, accel: number): number
		local vx, vz = 44, 0
		local t = 0
		while math.sqrt(vx * vx + vz * vz) > 12 and t < 3 do
			local speed = math.sqrt(vx * vx + vz * vz)
			local a = accel * Knockback.steerShare(speed, 44, minShare, power)
			local dvx, dvz = Knockback.steerSide(vx, vz, 1, a, 1 / 60)
			vx, vz = vx + dvx, vz + dvz
			local s = math.sqrt(vx * vx + vz * vz)
			local slow = math.max(s - 0.35 * 196.2 / 60, 0)
			vx, vz = vx * slow / s, vz * slow / s
			t += 1 / 60
		end
		return math.deg(math.abs(math.atan2(vz, vx)))
	end
	local flat, fade = turned(1, 1, 60), turned(0, 1, 80)
	check(
		"fading 80 turns a 44 slide less than flat 60 (can't curve straight back)",
		fade < flat,
		string.format("fade %.0f deg, flat %.0f deg", fade, flat)
	)
end

print("== feel-switch pages")
do
	local saved = table.clone(Config.Run)
	local choices = Config.defaultChoices()
	Config.apply(choices)
	check(
		"defaults: the owner's picks (startup 0.16, grace 0.10, fading steering 80, old run, gentle stagger)",
		Config.Punch.Startup == 0.16
			and Config.Punch.TradeGrace == 0.10
			and Config.Knockback.SteerAccel == 80
			and Config.Knockback.SteerMin == 0
			and Config.Run.MaxSpeed == 50
			and Config.Run.CoastFallSeconds == 2
			and Config.Stagger.PerHit == 10
			and Config.Knockback.Base == 20
			and Config.Recoil.Push == 8
	)
	choices[1] = 3
	Config.apply(choices)
	check(
		"Run page option 3 writes its numbers",
		Config.Run.Acceleration == 28 and Config.Run.MaxSpeed == 55
	)
	Config.apply(Config.defaultChoices())
	for k, v in saved do
		(Config.Run :: any)[k] = v
	end
end

print(`\n{passed} passed, {failed} failed`)
if failed > 0 then
	process.exit(1)
end
