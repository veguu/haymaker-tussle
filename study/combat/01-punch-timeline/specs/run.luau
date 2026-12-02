--!strict
-- Lune specs for the punch timeline study. Run from the repo root:
--   lune run "study/combat/01-punch-timeline/specs/run"
-- Each check prints PASS or FAIL with its numbers; the process exits 1 on any failure.

local roblox = require("@lune/roblox")
local process = require("@lune/process")

local Config = require("../src/shared/Config")
local Timeline = require("../src/shared/Timeline")
local Hitbox = require("../src/shared/Hitbox")
local Knockback = require("../src/shared/Knockback")
local RateLimit = require("../src/shared/RateLimit")
local Clip = require("../src/shared/JabRight")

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
		Timeline.struck(cfg, s, 0.1, "hazard") == "cancelled" and s.phase == "idle"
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

print("== knockback (placeholder)")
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
	local running = Knockback.strength(kb, 16, 1)
	check(
		"the puncher's speed decides most of it (walk speed 16 vs standing)",
		running >= 2 * standing,
		`standing {standing}, walking {running}`
	)
	check("capped at MaxSpeed", near(Knockback.strength(kb, 1000, 1), kb.MaxSpeed))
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

print(`\n{passed} passed, {failed} failed`)
if failed > 0 then
	process.exit(1)
end
