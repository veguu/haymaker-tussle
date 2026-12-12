--!strict
-- Spec files are required BY the runner, so this path is relative to tests/.
-- Reading a feel recorder mark (design/combat-feel-plan.md): the faults it must find in made-up movement, and
-- that it finds none in movement a pushed body would make.
local FeelLog = require("../src/shared/Core/FeelLog")
local FeelRead = require("../src/shared/Core/FeelRead")

local PLACE: { [string]: number } = {}
for index, name in FeelLog.FRAME do
	PLACE[name] = index
end

-- One frame entry at `t` with the named numbers set and the rest 0.
local function frame(t: number, set: { [string]: any }): FeelRead.Entry
	local d: { any } = table.create(#FeelLog.FRAME, 0)
	d[PLACE.dt] = 1 / 60
	d[PLACE.mode] = "run"
	d[PLACE.floor] = 1
	for name, value in set do
		assert(PLACE[name], `no frame place called {name}`)
		d[PLACE[name]] = value
	end
	return { t = t, k = "f", d = d }
end

-- A body pushed along +x at `speed`, slowing by `slowing` each second, for `steps` steps.
local function slide(speed: number, slowing: number, steps: number): { FeelRead.Entry }
	local entries = {}
	local x = 0
	for i = 1, steps do
		local v = math.max(speed - slowing * (i - 1) / 60, 0)
		x += v / 60
		entries[i] = frame(i / 60, { x = x, vx = v, mode = "knock" })
	end
	return entries
end

return {
	["frames come back with their names, events apart"] = function()
		local entries: { FeelRead.Entry } = {
			frame(1, { x = 3, vy = -2, mode = "air", floor = 0 }),
			{ t = 1.5, k = "key", d = { key = "Q", down = true } },
			frame(2, { x = 4 }),
		}
		local frames = FeelRead.frames(entries)
		assert(#frames == 2 and frames[1].x == 3 and frames[1].vy == -2 and frames[1].mode == "air")
		assert(frames[1].t == 1 and frames[2].floor == 1)
		local events = FeelRead.events(entries)
		assert(#events == 1 and events[1].k == "key")
	end,

	["a steady slide has no seam, no snap, fades, and runs straight"] = function()
		local frames = FeelRead.frames(slide(60, 60, 50))
		assert(#FeelRead.seams(frames, 15) == 0)
		assert(#FeelRead.snaps(frames, 0.5) == 0)
		local path = FeelRead.path(frames, 1, #frames)
		assert(path.shape == "fades", path.shape)
		assert(path.bend < 0.001 and math.abs(path.length - path.chord) < 0.01)
		assert(path.startSpeed == 60 and path.endSpeed < 12)
	end,

	["a speed written in one step is a seam"] = function()
		local entries = slide(40, 0, 20)
		for i = 11, 20 do
			entries[i].d[PLACE.vx] = 6 -- cut to 15 % in one step
		end
		local seams = FeelRead.seams(FeelRead.frames(entries), 15)
		assert(#seams == 1 and seams[1].from == 40 and seams[1].to == 6, tostring(#seams))
		assert(math.abs(seams[1].t - 11 / 60) < 1e-9)
	end,

	["a body that was placed is a snap, one that only moved fast is not"] = function()
		local entries = slide(120, 0, 10) -- 2 studs a step, all explained by its speed
		assert(#FeelRead.snaps(FeelRead.frames(entries), 0.5) == 0)
		entries[6].d[PLACE.x] += 4 -- set down 4 studs further on
		for i = 7, 10 do
			entries[i].d[PLACE.x] += 4
		end
		local snaps = FeelRead.snaps(FeelRead.frames(entries), 0.5)
		assert(#snaps == 1, tostring(#snaps))
		assert(math.abs(snaps[1].moved - 6) < 0.01 and math.abs(snaps[1].explained - 2) < 0.01)
	end,

	["a pose that jumps against its neighbours is a pop, a fast swing is not"] = function()
		local entries = {}
		for i = 1, 30 do
			entries[i] = frame(i / 60, { pose = 20, part = 4 }) -- a quick punch: every step turns a lot
		end
		assert(#FeelRead.pops(FeelRead.frames(entries), 25, 2.5) == 0)
		assert(
			#FeelRead.pops(FeelRead.frames(entries), 15, 2.5) == 0,
			"a steady fast swing is not a pop"
		)
		for i = 1, 30 do
			entries[i].d[PLACE.pose] = 3
		end
		entries[15].d[PLACE.pose] = 70
		local pops = FeelRead.pops(FeelRead.frames(entries), 25, 2.5)
		assert(#pops == 1 and pops[1].turned == 70 and pops[1].usual == 3 and pops[1].part == 4)
	end,

	["a falling body does not hang, a gliding one does"] = function()
		local gravity = 196.2
		local fall, glide = {}, {}
		for i = 1, 31 do
			fall[i] = frame(i / 60, { floor = 0, mode = "air", vy = -gravity * (i - 1) / 60 })
			glide[i] = frame(i / 60, { floor = 0, mode = "glide", vy = 0, vx = 90 })
		end
		local a = FeelRead.air(FeelRead.frames(fall), gravity)
		assert(math.abs(a.air - 0.5) < 1e-6 and a.hung == 0 and a.level == 0)
		local b = FeelRead.air(FeelRead.frames(glide), gravity)
		assert(math.abs(b.hung - 0.5) < 1e-6 and math.abs(b.level - 0.5) < 1e-6)
		local floor = FeelRead.air(FeelRead.frames(slide(30, 0, 20)), gravity)
		assert(floor.air == 0)
	end,

	["a curved path has bend and turn, and its speed shape is named"] = function()
		local entries = {}
		for i = 0, 30 do
			local angle = math.rad(i * 3) -- a quarter turn
			entries[i + 1] = frame(i / 60, {
				x = 20 * math.sin(angle),
				z = 20 * (1 - math.cos(angle)),
				vx = 30 * math.cos(angle),
				vz = 30 * math.sin(angle),
				yaw = i * 3,
			})
		end
		local path = FeelRead.path(FeelRead.frames(entries), 1, 31)
		assert(path.shape == "steady", path.shape)
		assert(path.bend > 0.15 and path.length > path.chord * 1.05, tostring(path.bend))
		assert(math.abs(path.turned - 90) < 0.01)
		local builds = {}
		for i = 1, 20 do
			builds[i] = frame(i / 60, { x = i * i / 100, vx = i * 4 })
		end
		assert(FeelRead.path(FeelRead.frames(builds), 1, 20).shape == "builds")
	end,

	["stretches follow the movement mode"] = function()
		local entries = {
			frame(1, { mode = "run" }),
			frame(2, { mode = "run" }),
			frame(3, { mode = "flight" }),
			frame(4, { mode = "run" }),
		}
		local got = FeelRead.stretches(FeelRead.frames(entries))
		assert(#got == 3 and got[1].mode == "run" and got[1].last == 2)
		assert(got[2].mode == "flight" and got[2].first == 3 and got[2].last == 3)
		assert(#FeelRead.stretches({}) == 0)
	end,

	["every way an input is turned down is listed with its reason"] = function()
		local entries: { FeelRead.Entry } = {
			{ t = 1, k = "rule", d = { key = "Q", down = true, locked = "HT_Stunned" } },
			{ t = 2, k = "rule", d = { key = "Q", down = false } },
			{ t = 3, k = "rule", d = { key = "Q", down = false, made = "dash" } },
			{ t = 4, k = "rule", d = { key = "M1", down = false, spent = true } },
			{ t = 5, k = "refuse", d = { move = "dash", why = "cooldown 0.40" } },
			{
				t = 6,
				k = "punch",
				d = { act = "release refused", why = "not ready", readyIn = 0.2 },
			},
			{ t = 7, k = "punch", d = { act = "buffer lost", why = "ran out" } },
			{ t = 8, k = "punch", d = { act = "thrown" } },
			{ t = 9, k = "recv", d = { remote = "PunchResult", kind = "refused" } },
			{ t = 10, k = "recv", d = { remote = "PunchResult", kind = "hit" } },
		}
		local got = FeelRead.refused(entries)
		assert(#got == 6, tostring(#got))
		assert(got[1].why == "locked by HT_Stunned" and got[1].what == "Q press")
		assert(got[2].t == 2 and got[3].why == "cooldown 0.40")
		assert(got[4].why == "not ready (ready in 0.20 s)", got[4].why)
		assert(got[5].what == "punch held in the buffer" and got[6].why == "the server refused it")
	end,

	["a punch's trip to the server and back is followed by its number"] = function()
		local entries: { FeelRead.Entry } = {
			{ t = 1.00, k = "send", d = { remote = "PunchRequest", serial = 7 } },
			{ t = 1.04, k = "heard", d = { remote = "PunchRequest", serial = 7 }, s = "s" },
			{ t = 1.10, k = "send", d = { remote = "PunchRequest", serial = 8 } },
			{ t = 1.30, k = "recv", d = { remote = "PunchResult", serial = 7, kind = "hit" } },
			{
				t = 1.31,
				k = "recv",
				d = { remote = "PunchResult", serial = 7, kind = "hit", old = true },
			},
			{ t = 1.50, k = "send", d = { remote = "MoveInput", kind = "down" } },
		}
		local trips = FeelRead.trips(entries)
		assert(#trips == 2 and trips[1].serial == 7 and trips[2].serial == 8)
		assert(
			trips[1].sent == 1
				and trips[1].heard == 1.04
				and trips[1].answered == 1.3
				and trips[1].kind == "hit"
		)
		assert(trips[2].heard == nil and trips[2].answered == nil)
	end,

	["the body's first answer to a key is timed from the key"] = function()
		local entries = {}
		for i = 1, 30 do
			entries[i] = frame(i / 60, {
				vx = if i >= 16 then 60 else 10,
				pose = if i == 14 then 30 else 1,
			})
		end
		local got = FeelRead.answer(FeelRead.frames(entries), 10 / 60, 5, 12)
		assert(got.moved and math.abs(got.moved - 6 / 60) < 1e-9, tostring(got.moved))
		assert(got.posed and math.abs(got.posed - 4 / 60) < 1e-9)
		local never = FeelRead.answer(FeelRead.frames(entries), 20 / 60, 5, 12)
		assert(never.moved == nil and never.posed == nil)
	end,

	["a timeline is plain lines from the tap, and clips that blink are counted, not listed"] = function()
		local entries: { FeelRead.Entry } = {
			{ t = 9.0, k = "key", d = { key = "Q", down = true } },
			{ t = 9.1, k = "clip", d = { who = "me", clip = "RunAnim" } },
			{ t = 9.11, k = "clipEnd", d = { clip = "RunAnim" } },
			{ t = 9.2, k = "clip", d = { who = "me", clip = "JabRight" } },
			{ t = 9.6, k = "clipEnd", d = { clip = "JabRight" } },
			{ t = 9.7, k = "trace", d = "someone dash: charge 0%", s = "s" },
			frame(9.8, {}),
		}
		local lines = FeelRead.timeline(entries, 10)
		assert(#lines == 5, tostring(#lines))
		assert(lines[1] == "-1.000 c key      down=true key=Q", lines[1])
		assert(lines[2]:find("JabRight") and lines[3]:find("clipEnd"))
		assert(lines[4] == "-0.300 s trace    someone dash: charge 0%", lines[4])
		assert(lines[5]:find("1 clip"))
	end,
}
