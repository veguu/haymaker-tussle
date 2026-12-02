--!strict
-- Piece 4 specs: the Q dash, the arc jump and the air kick. Required by run.luau, which hands in check and near.
-- Each spec is proved on a mutant (specs/mutants.sh, data/mutants.txt).

local roblox = require("@lune/roblox")

local Config = require("../src/shared/Config")
local Momentum = require("../src/shared/Momentum")
local Hitbox = require("../src/shared/Hitbox")
local Dash = require("../src/shared/Dash")
local Air = require("../src/shared/Air")

local CFrame = roblox.CFrame
local Vector3 = roblox.Vector3
Air.setLib(roblox.CFrame, roblox.Vector3)
Hitbox.setLib(roblox.CFrame, roblox.Vector3)

return function(check: (string, boolean, string?) -> (), near: (number, number) -> boolean)
	Config.apply(Config.defaultChoices())
	local D = Config.Dash :: any
	local J = Config.Jump :: any
	local K = Config.Kick :: any
	local top = Config.Run.MaxSpeed

	print("== piece 4: Q dash")
	do
		local rest, fast = Dash.strength(D, 0), Dash.strength(D, top)
		check(
			"dash scales with the running speed (top speed > rest)",
			fast > rest + 0.5 * top * D.SpeedScale and near(rest, D.Base),
			string.format("rest +%.1f, top speed +%.1f", rest, fast)
		)
		check(
			"dash burst capped at Max",
			near(Dash.strength(D, 10000), D.Max),
			`{Dash.strength(D, 10000)}`
		)

		local s = Dash.new()
		local first = Dash.try(D, s, 10, 30, 0, -1)
		local early = Dash.try(D, s, 10 + D.Cooldown - 0.05, 30, 0, -1)
		local ready = Dash.try(D, s, 10 + D.Cooldown, 30, 0, -1)
		check(
			"dash refuses during the cooldown, works when it's over",
			first == "started" and early == "cooldown" and ready == "started",
			`{first}, {early}, {ready}`
		)
		check(
			"dash refused while knocked or in the air",
			Dash.try(D, Dash.new(), 0, 30, 0, -1, true) == "blocked"
		)
		check(
			"dash goes along the facing given",
			(function()
				local d = Dash.new()
				Dash.try(D, d, 0, 0, 3, 4)
				local bx, bz = Dash.burst(D, d, 0.01)
				return near(bx / bz, 3 / 4) and bx > 0
			end)()
		)

		-- The server rejects early dashes (its own arrival clock, a little slack).
		local srv = Dash.new()
		local a = Dash.serverAccept(D, srv, 100)
		local tooEarly = Dash.serverAccept(D, srv, 100 + D.Cooldown - D.ServerSlack - 0.05)
		local inSlack = Dash.serverAccept(D, srv, 100 + D.Cooldown - D.ServerSlack + 0.01)
		check(
			"server: accepts, rejects an early dash, accepts inside the slack",
			a and not tooEarly and inSlack,
			`{a}, {tooEarly}, {inSlack}`
		)
		local spam = Dash.new()
		local accepted = 0
		for i = 0, 99 do
			if Dash.serverAccept(D, spam, i * 0.1) then
				accepted += 1
			end
		end
		check(
			"server: 100 dashes in 10 s -> at most 10 s / cooldown accepted",
			accepted <= math.ceil(10 / (D.Cooldown - D.ServerSlack)),
			`{accepted} accepted`
		)

		-- The burst hands back to the run with no seam: smooth fade, ends at exactly 0, no jump between frames.
		local b = Dash.new()
		Dash.try(D, b, 0, top, 1, 0)
		local worst, last = 0, Dash.burst(D, b, 0)
		local endT = D.HoldSeconds + D.FadeSeconds
		for i = 1, 1000 do
			local x = Dash.burst(D, b, endT * 1.2 * i / 1000)
			worst = math.max(worst, math.abs(x - last))
			last = x
		end
		local stepLimit = b.strength * 1.5 / 1000 * 1.2 * endT / D.FadeSeconds * 2
		check(
			"burst fades smoothly to 0 (no snap): largest change per 1/1000 of it is small",
			worst < stepLimit and near(Dash.burst(D, b, endT + 0.01), 0),
			string.format("worst step %.3f (limit %.3f)", worst, stepLimit)
		)
		local distRest, distTop = 0, 0
		local r, f = Dash.new(), Dash.new()
		Dash.try(D, r, 0, 0, 1, 0)
		Dash.try(D, f, 0, top, 1, 0)
		for i = 1, 600 do
			local t = i / 600
			distRest += Dash.burst(D, r, t) / 600
			distTop += Dash.burst(D, f, t) / 600
		end
		check(
			"extra distance from the burst grows with speed",
			distTop > distRest * 1.5,
			string.format("rest %.1f studs, top speed %.1f studs", distRest, distTop)
		)

		-- First try (owner): stronger and briefer than the first numbers (+45 / +89, 0.30 s).
		check(
			"dash is stronger and briefer than the first try",
			Dash.strength(D, 0) > 45
				and Dash.strength(D, top) > 89
				and D.HoldSeconds + D.FadeSeconds < 0.3,
			string.format(
				"+%.0f / +%.0f over %.2f s",
				Dash.strength(D, 0),
				Dash.strength(D, top),
				D.HoldSeconds + D.FadeSeconds
			)
		)
		-- "you cannot turn very easily because theres a LOT of friction. dont make it so you cant turn at all though"
		local function dashTurn(cfgD: any): (number, number)
			-- At top speed, dash, then hold a key 90 deg to the right for the whole burst. Returns degrees turned and the
			-- burst strength left.
			local run = Config.Run :: any
			local m = Momentum.new(0, -1)
			for _ = 1, 60 do
				Momentum.step(run, m, 0, -1, 1 / 60)
			end
			local d = Dash.new()
			Dash.try(cfgD, d, 0, m.speed, m.hx, m.hz)
			local turned = 0
			local t = 0
			while t < cfgD.HoldSeconds + cfgD.FadeSeconds do
				t += 1 / 60
				local hx0, hz0 = m.hx, m.hz
				Momentum.step(run, m, 1, 0, 1 / 60, nil, Dash.turnScale(cfgD, d, t))
				local a = math.atan2(hx0 * m.hz - hz0 * m.hx, hx0 * m.hx + hz0 * m.hz)
				turned += a
				if Dash.active(cfgD, d, t) then
					Dash.turned(cfgD, d, a, m.hx, m.hz)
				end
			end
			return math.deg(math.abs(turned)), d.strength
		end
		local free = table.clone(D)
		free.TurnFactor, free.TurnBleed = 1, 0
		local degD, leftD = dashTurn(D)
		local degFree = dashTurn(free)
		check(
			"dash turning: much slower than a free turn, but never locked",
			degD > 1 and degD < degFree * 0.5,
			string.format("turned %.1f deg in the dash vs %.1f free", degD, degFree)
		)
		check(
			"dash turning costs burst (friction); going straight costs nothing",
			leftD < Dash.strength(D, top) * 0.95
				and (function()
					local d = Dash.new()
					Dash.try(D, d, 0, top, 0, -1)
					Dash.turned(D, d, 0, 0, -1)
					return d.strength == Dash.strength(D, top)
				end)(),
			string.format("%.1f of %.1f left after the turn", leftD, Dash.strength(D, top))
		)
		check("the turn limit ends with the burst", Dash.turnScale(
			D,
			(function()
				local d = Dash.new()
				Dash.try(D, d, 0, 0, 0, -1)
				return d
			end)(),
			D.HoldSeconds + D.FadeSeconds + 0.01
		) == 1)
	end

	print("== piece 4: arc jump")
	do
		local _, upRest, fRest = Air.launch(J, 0, 0, -1)
		local _, upTop, fTop = Air.launch(J, top, 0, -1)
		check(
			"jump scales with speed: higher and further at top speed",
			upTop > upRest and -fTop > -fRest,
			string.format("up %.1f -> %.1f, forward %.1f -> %.1f", upRest, upTop, -fRest, -fTop)
		)
		local g = 196.2
		local apexRest, apexTop = upRest * upRest / (2 * g), upTop * upTop / (2 * g)
		check(
			-- First try (owner): "too weak" (apex 4.1 / 7.4). Second try: "too strong ... more like a bounce" (7.7 / 14.0, top
			-- speed leaving at 89). So: between the two, and slower forward than the second try.
			"a bounce: apex between the first try and the second, forward slower than the second",
			apexRest > 4.1 and apexTop < 14.0 and apexTop > 7.4 and -fTop < 34.2,
			string.format("apex %.1f / %.1f studs", apexRest, apexTop)
		)
		check(
			"extra fall only while falling",
			near(Air.extraFall(J, -5), -J.FallExtra) and Air.extraFall(J, 5) == 0
		)
		-- Simulated fall from the apex: with the extra fall the body is moving down faster after 0.2 s.
		local function fallSpeed(extra: boolean): number
			local vy = 0
			for _ = 1, 12 do
				local a = -g + (if extra then Air.extraFall(J, vy - 1e-9) else 0)
				vy += a / 60
			end
			return -vy
		end
		check(
			"the fall gains extra downward velocity",
			J.FallExtra <= 0 or fallSpeed(true) > fallSpeed(false) + 0.1 * J.FallExtra,
			string.format(
				"down %.1f vs plain %.1f studs/s after 0.2 s",
				fallSpeed(true),
				fallSpeed(false)
			)
		)

		local s = Air.new()
		local r1 = Air.tryJump(J, s, 0, true)
		local r2 = Air.tryJump(J, s, 0.1, true)
		Air.land(s, 0.4)
		local r3 = Air.tryJump(J, s, 0.5, true)
		local r4 = Air.tryJump(J, s, J.Cooldown + 0.01, true)
		check(
			"jump: starts, no jump in the air, cooldown after landing, then again",
			r1 == "started"
				and r2 == "air"
				and (J.Cooldown <= 0.5 or r3 == "cooldown")
				and r4 == "started",
			`{r1}, {r2}, {r3}, {r4}`
		)
		-- Second try (owner): "you should be able to control the direction mid air".
		local sx, sz = Air.steer(J, 0, -1, 1, 0, 1 / 60)
		local stepDeg = math.deg(math.atan2(sx, -sz))
		check(
			"air control: the heading turns toward the keys, at most AirTurnRate",
			J.AirTurnRate > 0 and stepDeg > 0 and stepDeg <= J.AirTurnRate / 60 + 1e-6,
			string.format("%.2f deg in one 1/60 s frame (limit %.2f)", stepDeg, J.AirTurnRate / 60)
		)
		local hx, hz = 0, -1
		for _ = 1, 120 do
			hx, hz = Air.steer(J, hx, hz, 1, 0, 1 / 60)
		end
		local nx, nz = Air.steer(J, 0.6, 0.8, 0, 0, 1 / 60)
		check(
			"air control: reaches the keys' direction, and no keys keeps the heading",
			math.abs(hx - 1) < 1e-6 and math.abs(hz) < 1e-6 and nx == 0.6 and nz == 0.8,
			string.format("%.3f %.3f", hx, hz)
		)
		check(
			"no jump off the ground (past coyote time)",
			Air.tryJump(J, Air.new(), 0, false) == "air"
		)
		check(
			"landing can't end the jump in its first MinAirSeconds (sensor still sees the floor)",
			(function()
				local a = Air.new()
				Air.tryJump(J, a, 0, true)
				return not Air.canLand(J, a, J.MinAirSeconds * 0.5)
					and Air.canLand(J, a, J.MinAirSeconds)
			end)()
		)

		local srv = Air.new()
		local ok1 = Air.serverJump(J, srv, 0)
		local ok2 = Air.serverJump(J, srv, J.Cooldown - J.ServerSlack - 0.05)
		check(
			"server rejects an early jump",
			ok1 and (J.Cooldown <= J.ServerSlack + 0.05 or not ok2),
			`{ok1}, {ok2}`
		)
		local sv = Air.new()
		Air.serverJump(J, sv, 0)
		Air.serverSample(sv, 0.05, 0, 0.6, 0.3, 1.2)
		local stillUp1 = sv.airborne
		Air.serverSample(sv, 0.15, 2, 0.6, 0.3, 1.2)
		Air.serverSample(sv, 0.35, 0.1, 0.6, 0.3, 1.2)
		check(
			"server sees the landing only after it saw the body go up",
			stillUp1 and not sv.airborne and near(sv.landedAt, 0.35)
		)

		-- Landing hands back to running at the body's real speed: never dropping, easing down to top speed.
		local run = Config.Run :: any
		local m = Momentum.new(1, 0)
		local _, _, fz = Air.launch(J, top, 1, 0)
		Momentum.moving(run, m, top + math.abs(fz), 0)
		local dropped, lowest = false, math.huge
		for _ = 1, 90 do
			Momentum.step(run, m, 1, 0, 1 / 60)
			lowest = math.min(lowest, m.speed)
			if m.speed < top - 1e-6 then
				dropped = true
			end
		end
		check(
			"landing at top speed + the jump's forward push: running carries on, eases to top (no dead stop)",
			not dropped and near(m.speed, top),
			string.format("lowest %.1f, after 1.5 s %.1f", lowest, m.speed)
		)
	end

	print("== piece 4: air kick")
	do
		local s = Air.new()
		local before = Air.canKick(s)
		Air.tryJump(J, s, 0, true)
		local during = Air.canKick(s)
		Air.land(s, 0.4)
		check(
			"air kick only works airborne",
			not before and during and not Air.canKick(s),
			`{before}, {during}, {Air.canKick(s)}`
		)

		local inside = Air.landingBonus(K, true, K.BonusWindow * 0.5, 60)
		local earlyJump = Air.landingBonus(K, true, K.BonusWindow + 0.2, 60)
		local grounded = Air.landingBonus(K, false, 0, 60)
		check(
			"landing bonus only inside the window before touchdown",
			inside > 0 and earlyJump == 0 and grounded == 0,
			string.format(
				"inside %.1f, early %.1f, on the ground %.1f",
				inside,
				earlyJump,
				grounded
			)
		)
		check(
			"landing bonus grows with the downward speed and is capped",
			Air.landingBonus(K, true, 0, 20) < Air.landingBonus(K, true, 0, 40)
				and near(Air.landingBonus(K, true, 0, 10000), K.BonusCap),
			`{Air.landingBonus(K, true, 0, 10000)} (cap {K.BonusCap})`
		)
		check(
			"time to ground: 4 studs up, still, gravity 196.2 -> 0.2 s",
			math.abs(Air.timeToGround(4, 0, 196.2) - math.sqrt(8 / 196.2)) < 1e-9
				and Air.timeToGround(0, -5, 196.2) == 0
		)

		-- No auto aim (User rule): the box's direction comes from the kicker only. A target straight ahead and down
		-- is hit; a NEARER one off to the side is not. A kick that turned toward the nearest player would hit it.
		local comp = table.clone(Config.Punch) :: any
		local kicker = Hitbox.history(2)
		for i = 0, 10 do
			Hitbox.record(kicker, i / 30, CFrame.new(0, 7, 0)) -- 4 studs up (standing root height 3), facing -Z
		end
		local ahead = Hitbox.history(2)
		local side = Hitbox.history(2)
		for i = 0, 10 do
			Hitbox.record(ahead, i / 30, CFrame.new(0, 3, -4))
			Hitbox.record(side, i / 30, CFrame.new(-4.2, 5, 0))
		end
		local aheadD = (Vector3.new(0, 3, -4) - Vector3.new(0, 7, 0)).Magnitude
		local sideD = (Vector3.new(-4.2, 5, 0) - Vector3.new(0, 7, 0)).Magnitude
		local function sweepOf(targets)
			return Air.sweep(
				K,
				comp,
				Hitbox,
				kicker,
				targets,
				0.1,
				0.2,
				comp.SweepStep,
				0,
				0,
				196.2,
				J.FallExtra,
				3
			)
		end
		local both = sweepOf({ { id = "ahead", history = ahead }, { id = "side", history = side } })
		local hitIds = {}
		for _, c in both do
			hitIds[c.id] = true
		end
		check(
			"no auto aim: the target ahead-and-down is hit, a NEARER one to the side is not",
			hitIds.ahead == true and hitIds.side == nil and sideD < aheadD,
			string.format(
				"ahead %.1f studs, side %.1f studs; hit %s",
				aheadD,
				sideD,
				table.concat(
					(function()
						local l = {}
						for k in hitIds do
							table.insert(l, k)
						end
						return l
					end)(),
					","
				)
			)
		)
		check(
			"no auto aim: the side target alone is never hit",
			#sweepOf({ { id = "side", history = side } }) == 0
		)
		local turned =
			Air.kickFrame(K, CFrame.new(0, 7, 0) * CFrame.Angles(0, math.rad(90), 0), 0, 0)
		local look = turned.LookVector
		check(
			"kick aims along the FACING, pitched down by Pitch",
			math.abs(look.X + math.cos(math.rad(K.Pitch))) < 1e-6
				and math.abs(look.Y + math.sin(math.rad(K.Pitch))) < 1e-6,
			string.format("look %.2f %.2f %.2f", look.X, look.Y, look.Z)
		)
		local travelCfg = table.clone(K)
		travelCfg.Aim = "travel"
		local tl = Air.kickFrame(travelCfg, CFrame.new(0, 7, 0), 30, 0).LookVector
		check("aim 'travel' follows the flat travel instead", tl.X > 0.5 and math.abs(tl.Z) < 1e-6)
		local lunge = Air.lunge(K, Air.kickFrame(K, CFrame.new(0, 7, 0), 0, 0))
		check(
			"the lunge goes down and forward along the kick's line",
			K.Lunge <= 0
				or (lunge.Y < 0 and lunge.Z < 0 and math.abs(lunge.Magnitude - K.Lunge) < 1e-3),
			string.format("%.1f %.1f %.1f", lunge.X, lunge.Y, lunge.Z)
		)

		-- The kick's sweep finds a fast crossing: a target crossing in front of and below the kicker at 140 studs/s,
		-- server samples 1/15 s apart, outside the box at both samples.
		local kicker15 = Hitbox.history(2)
		local cross = Hitbox.history(2)
		for i = 0, 15 do
			local t = i / 15
			Hitbox.record(kicker15, t, CFrame.new(0, 7, 0))
			Hitbox.record(cross, t, CFrame.new(-43 + 140 * t, 3, -5))
		end
		local function at(t: number): number
			local frame = Air.poseAt(K, comp, Hitbox, kicker15, t, 0, 196.2, J.FallExtra, 3)
			return Air.outside(K, frame :: any, (Hitbox.at(cross, t) :: any).Position)
		end
		local perFrame = at(4 / 15) <= 0 or at(5 / 15) <= 0
		local swept = Air.sweep(
			K,
			comp,
			Hitbox,
			kicker15,
			{ { id = "x", history = cross } },
			4 / 15,
			5 / 15,
			comp.SweepStep,
			0,
			0,
			196.2,
			J.FallExtra,
			3
		)
		check(
			"kick sweep: once per frame misses a 140 studs/s crossing, the sweep finds it",
			not perFrame and #swept == 1
		)

		-- The led height: a falling kicker is judged lower, never under the floor.
		local y1 = Air.ledY(7, -30, 0.05, 346.2, 3)
		local y2 = Air.ledY(7, -30, 0.5, 346.2, 3)
		check(
			"led height falls with the body and stops at the floor",
			y1 < 7 and y1 > 3 and y2 == 3,
			`{y1}, {y2}`
		)

		-- The server predicts the kicker's height from the jump and lunge it accepted (its samples arrive too late).
		local g = 196.2
		local up = 40
		local apex = 0
		local landAt = nil
		for i = 1, 600 do
			local h = Air.predict(up, 0, g, J.FallExtra, nil, 0, i / 600)
			apex = math.max(apex, h)
			if not landAt and i > 10 and h == 0 then
				landAt = i / 600
			end
		end
		local tUp = up / g
		local expectLand = tUp + math.sqrt(2 * (up * up / (2 * g)) / (g + J.FallExtra))
		check(
			"predicted jump: apex up^2/2g, touchdown when gravity + the extra fall say",
			math.abs(apex - up * up / (2 * g)) < 0.05
				and landAt ~= nil
				and math.abs(landAt - expectLand) < 0.01,
			string.format("apex %.2f, lands %.3f s (expected %.3f)", apex, landAt or -1, expectLand)
		)
		local lungeVy = -K.Lunge * math.sin(math.rad(K.Pitch))
		local hNo, _ = Air.predict(up, 0, g, J.FallExtra, nil, 0, 0.25)
		local hL, vyL = Air.predict(up, 0, g, J.FallExtra, 0.2, lungeVy, 0.25)
		check(
			"predicted kick: the lunge drops the kicker faster",
			K.Lunge <= 0 or (hL < hNo and vyL < -K.Lunge * 0.5),
			string.format("0.05 s after the lunge: %.2f vs %.2f studs up, vy %.1f", hL, hNo, vyL)
		)
		check(
			"predicted height is 0 before the jump and after touchdown",
			Air.predict(up, 1, g, J.FallExtra, nil, 0, 0.5) == 0
				and Air.predict(up, 0, g, J.FallExtra, nil, 0, 2) == 0
		)

		-- Kick numbers on a page, separate from the punch's.
		check(
			"the kick has its own phases (Config.Kick), and the punch's trade grace",
			K.Startup ~= Config.Punch.Startup and K.TradeGrace == Config.Punch.TradeGrace
		)
	end
end
