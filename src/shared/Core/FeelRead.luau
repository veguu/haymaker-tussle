--!strict
-- FeelRead - reading what the feel recorder kept, as plain logic with no Roblox instances
-- (design/combat-feel-plan.md. What a mark holds: Core/FeelLog).
--
-- A mark is a list of entries on one clock: the body sampled after every physics step, and everything that happened
-- (keys, what the game made of them, clips, messages to and from the server). This module turns that into things
-- that can be judged: a plain timeline, the inputs that made nothing and why, and the places where the movement did
-- something a pushed body would not: its speed jumped in one step, it was placed instead of moved, it hung in the
-- air, or its pose jumped. The same code runs in the game and, under Lune, on marks saved to disk.
-- Specs: tests/FeelRead.spec.luau.

-- Core/FeelLog, for the order of a frame's numbers (in the game beside this script; under Lune beside this file).
local FeelLog: any
if script then
	FeelLog = require((script :: any).Parent.FeelLog)
else
	local beside = "./FeelLog"
	FeelLog = (require :: any)(beside)
end

local FeelRead = {}

export type Entry = { t: number, k: string, d: any, s: string? }

-- One physics step of the body, with FeelLog.FRAME's names.
export type Frame = {
	t: number,
	dt: number,
	x: number,
	y: number,
	z: number,
	vx: number,
	vy: number,
	vz: number,
	yaw: number,
	floor: number,
	mode: string,
	pose: number,
	part: number,
	ox: number,
	oy: number,
	oz: number,
	ovx: number,
	ovy: number,
	ovz: number,
	draw: number,
}

local function flat(x: number, z: number): number
	return math.sqrt(x * x + z * z)
end

--- The frames among `entries`, in order, each as a table with FeelLog.FRAME's names.
function FeelRead.frames(entries: { Entry }): { Frame }
	local out: { Frame } = {}
	for _, entry in entries do
		if entry.k == "f" and type(entry.d) == "table" then
			local frame: any = { t = entry.t }
			for index, name in FeelLog.FRAME do
				local value = entry.d[index]
				frame[name] = if value == nil then (if name == "mode" then "" else 0) else value
			end
			out[#out + 1] = frame
		end
	end
	return out
end

--- The events among `entries` (everything that is not a frame), in order.
function FeelRead.events(entries: { Entry }): { Entry }
	local out: { Entry } = {}
	for _, entry in entries do
		if entry.k ~= "f" then
			out[#out + 1] = entry
		end
	end
	return out
end

-- A value as short text for a timeline.
local function show(value: any): string
	if type(value) == "number" then
		return if value == math.floor(value) then tostring(value) else string.format("%.2f", value)
	end
	return tostring(value)
end

local function details(data: any): string
	if type(data) ~= "table" then
		return tostring(data)
	end
	local keys = {}
	for key in data do
		keys[#keys + 1] = tostring(key)
	end
	table.sort(keys)
	local parts = {}
	for _, key in keys do
		parts[#parts + 1] = `{key}={show(data[key])}`
	end
	return table.concat(parts, " ")
end

--- What happened, one line each: seconds from `zero` (a mark's tap), which side wrote it, what, and its details.
--- The engine's own walk and fall clips restart many times a second; a clip that starts and stops within `blink`
--- seconds is counted instead of listed, and the count is the last line.
function FeelRead.timeline(entries: { Entry }, zero: number, blink: number?): { string }
	local short = blink or 0.08
	local events = FeelRead.events(entries)
	-- a clip start whose matching end comes at once is a blink
	local skip: { [number]: boolean } = {}
	local blinks = 0
	for index, entry in events do
		if entry.k == "clip" and type(entry.d) == "table" and entry.d.who == "me" then
			for later = index + 1, #events do
				local other = events[later]
				if other.t - entry.t > short then
					break
				end
				if
					other.k == "clipEnd"
					and not skip[later]
					and type(other.d) == "table"
					and other.d.clip == entry.d.clip
				then
					skip[index], skip[later] = true, true
					blinks += 1
					break
				end
			end
		end
	end
	local out = {}
	for index, entry in events do
		if not skip[index] then
			out[#out + 1] = string.format(
				"%+.3f %s %-8s %s",
				entry.t - zero,
				entry.s or "c",
				entry.k,
				details(entry.d)
			)
		end
	end
	if blinks > 0 then
		out[#out + 1] = `({blinks} clip(s) started and stopped again within {short} s: not listed)`
	end
	return out
end

--- Where the flat speed changed by more than `jump` studs a second in ONE step. A real push does that only at a
--- hit, a wall or the floor, so each one found is either one of those or the game writing a new speed.
function FeelRead.seams(
	frames: { Frame },
	jump: number
): { { t: number, from: number, to: number, mode: string, was: string } }
	local out = {}
	for index = 2, #frames do
		local a, b = frames[index - 1], frames[index]
		local from, to = flat(a.vx, a.vz), flat(b.vx, b.vz)
		if math.abs(to - from) > jump then
			out[#out + 1] = { t = b.t, from = from, to = to, mode = b.mode, was = a.mode }
		end
	end
	return out
end

--- Where the body moved further in one step than its speed explains, by more than `slack` studs: it was placed.
function FeelRead.snaps(
	frames: { Frame },
	slack: number
): { { t: number, moved: number, explained: number, mode: string } }
	local out = {}
	for index = 2, #frames do
		local a, b = frames[index - 1], frames[index]
		local moved = math.sqrt((b.x - a.x) ^ 2 + (b.y - a.y) ^ 2 + (b.z - a.z) ^ 2)
		local speed = math.max(
			math.sqrt(a.vx ^ 2 + a.vy ^ 2 + a.vz ^ 2),
			math.sqrt(b.vx ^ 2 + b.vy ^ 2 + b.vz ^ 2)
		)
		local explained = speed * b.dt
		if moved - explained > slack then
			out[#out + 1] = { t = b.t, moved = moved, explained = explained, mode = b.mode }
		end
	end
	return out
end

--- Where a body part turned more than `degrees` in one step AND more than `ratio` times the usual step of the
--- frames round it (the median of up to 6 on each side): a pose that popped instead of blending.
function FeelRead.pops(
	frames: { Frame },
	degrees: number,
	ratio: number
): { { t: number, turned: number, usual: number, part: number } }
	local out = {}
	for index, frame in frames do
		if frame.pose > degrees then
			local near = {}
			for other = math.max(1, index - 6), math.min(#frames, index + 6) do
				if other ~= index then
					near[#near + 1] = frames[other].pose
				end
			end
			table.sort(near)
			local usual = if #near > 0 then near[math.ceil(#near / 2)] else 0
			if frame.pose > usual * ratio then
				out[#out + 1] =
					{ t = frame.t, turned = frame.pose, usual = usual, part = frame.part }
			end
		end
	end
	return out
end

--- Time in the air, and how much of it the body did not behave as a falling thing: `hung` is the seconds its
--- vertical speed changed by less than a fifth of what `gravity` asks, and `level` the seconds of that with almost no
--- vertical speed at all (under 3 studs a second): flying flat.
function FeelRead.air(
	frames: { Frame },
	gravity: number
): { air: number, hung: number, level: number }
	local air, hung, level = 0, 0, 0
	for index = 2, #frames do
		local a, b = frames[index - 1], frames[index]
		if a.floor == 0 and b.floor == 0 and b.dt > 0 then
			air += b.dt
			local pull = (a.vy - b.vy) / b.dt
			if pull < gravity * 0.2 then
				hung += b.dt
				if math.abs(b.vy) < 3 then
					level += b.dt
				end
			end
		end
	end
	return { air = air, hung = hung, level = level }
end

--- One stretch of travel, frames `first` to `last`: how far it went (`length` along the path, `chord` straight
--- from start to end, both flat), how far it bent off that straight line as a share of it (`bend`), its flat speed
--- at the start, its peak and the end, how many degrees the facing turned, and the shape of its speed:
--- "steady" (never more than a tenth off its mean), "fades", "builds" or "mixed".
function FeelRead.path(
	frames: { Frame },
	first: number,
	last: number
): {
	seconds: number,
	length: number,
	chord: number,
	bend: number,
	startSpeed: number,
	peakSpeed: number,
	endSpeed: number,
	turned: number,
	shape: string,
}
	local a, b = frames[first], frames[last]
	local chordX, chordZ = b.x - a.x, b.z - a.z
	local chord = flat(chordX, chordZ)
	local length, off, peak, total, turned = 0, 0, 0, 0, 0
	local rises, falls = 0, 0
	for index = first, last do
		local frame = frames[index]
		local speed = flat(frame.vx, frame.vz)
		peak = math.max(peak, speed)
		total += speed
		if index > first then
			local before = frames[index - 1]
			length += flat(frame.x - before.x, frame.z - before.z)
			local was = flat(before.vx, before.vz)
			if speed > was + 0.5 then
				rises += 1
			elseif speed < was - 0.5 then
				falls += 1
			end
			local swing = (frame.yaw - before.yaw + 540) % 360 - 180
			turned += math.abs(swing)
		end
		if chord > 0.01 then
			-- distance from the straight line start-to-end
			local away = math.abs((frame.x - a.x) * chordZ - (frame.z - a.z) * chordX) / chord
			off = math.max(off, away)
		end
	end
	local count = last - first + 1
	local mean = total / math.max(count, 1)
	local steady = true
	for index = first, last do
		local speed = flat(frames[index].vx, frames[index].vz)
		if math.abs(speed - mean) > math.max(mean * 0.1, 1) then
			steady = false
			break
		end
	end
	local steps = math.max(count - 1, 1)
	local shape = if steady
		then "steady"
		elseif falls >= steps * 0.6 and rises <= steps * 0.15 then "fades"
		elseif rises >= steps * 0.6 and falls <= steps * 0.15 then "builds"
		else "mixed"
	return {
		seconds = b.t - a.t,
		length = length,
		chord = chord,
		bend = if chord > 0.01 then off / chord else 0,
		startSpeed = flat(a.vx, a.vz),
		peakSpeed = peak,
		endSpeed = flat(b.vx, b.vz),
		turned = turned,
		shape = shape,
	}
end

--- The stretches where the movement mode stayed the same: { mode, first, last } in order.
function FeelRead.stretches(frames: { Frame }): { { mode: string, first: number, last: number } }
	local out = {}
	local start = 1
	for index = 2, #frames + 1 do
		if index > #frames or frames[index].mode ~= frames[start].mode then
			if #frames >= start then
				out[#out + 1] = { mode = frames[start].mode, first = start, last = index - 1 }
			end
			start = index
		end
	end
	return out
end

--- Every input that made nothing, or that the game turned down, with the reason it gave:
--- { t, what, why }. `what` is the key edge or the move; `why` the lock, the wait or the rule.
function FeelRead.refused(entries: { Entry }): { { t: number, what: string, why: string } }
	local out = {}
	for _, entry in entries do
		local d = entry.d
		if type(d) ~= "table" then
			continue
		end
		if entry.k == "rule" and d.locked ~= nil then
			out[#out + 1] = {
				t = entry.t,
				what = `{d.key} {if d.down then "press" else "release"}`,
				why = `locked by {d.locked}`,
			}
		elseif
			entry.k == "rule"
			and d.down == false
			and d.made == nil
			and d.spent ~= true
			and d.key ~= "F"
		then
			out[#out + 1] =
				{ t = entry.t, what = `{d.key} release`, why = "the key rules made nothing of it" }
		elseif entry.k == "refuse" then
			out[#out + 1] = { t = entry.t, what = tostring(d.move), why = tostring(d.why) }
		elseif entry.k == "punch" and (d.act == "press refused" or d.act == "release refused") then
			local wait = if type(d.readyIn) == "number"
				then string.format(" (ready in %.2f s)", d.readyIn)
				else ""
			out[#out + 1] =
				{ t = entry.t, what = `punch, {d.act}`, why = `{tostring(d.why)}{wait}` }
		elseif entry.k == "punch" and d.act == "buffer lost" then
			out[#out + 1] =
				{ t = entry.t, what = "punch held in the buffer", why = `lost: {tostring(d.why)}` }
		elseif entry.k == "recv" and d.remote == "PunchResult" and d.kind == "refused" then
			out[#out + 1] =
				{ t = entry.t, what = "punch already shown", why = "the server refused it" }
		end
	end
	return out
end

--- Every punch this player sent, by its number: when it was sent, when the server heard it, when the answer came
--- back, and what the answer was. A time is nil when that step is not in the mark.
function FeelRead.trips(entries: { Entry }): {
	{
		serial: number,
		sent: number?,
		heard: number?,
		answered: number?,
		kind: string?,
	}
}
	local bySerial: { [number]: any } = {}
	local order = {}
	local function at(serial: any): any
		if type(serial) ~= "number" then
			return nil
		end
		local trip = bySerial[serial]
		if not trip then
			trip = { serial = serial }
			bySerial[serial] = trip
			order[#order + 1] = serial
		end
		return trip
	end
	for _, entry in entries do
		local d = entry.d
		if type(d) ~= "table" or d.remote == nil then
			continue
		end
		if entry.k == "send" and d.remote == "PunchRequest" then
			local trip = at(d.serial)
			if trip then
				trip.sent = entry.t
			end
		elseif entry.k == "heard" and d.remote == "PunchRequest" then
			local trip = at(d.serial)
			if trip then
				trip.heard = entry.t
			end
		elseif entry.k == "recv" and d.remote == "PunchResult" and d.old == nil then
			local trip = at(d.serial)
			if trip and trip.answered == nil then
				trip.answered = entry.t
				trip.kind = d.kind
			end
		end
	end
	table.sort(order)
	local out = {}
	for _, serial in order do
		out[#out + 1] = bySerial[serial]
	end
	return out
end

--- After `at`, when did the body first visibly answer? Returns the seconds until its flat or vertical speed had
--- changed by more than `speedChange` from what it was at `at` (`moved`), and until a body part turned more than
--- `poseDegrees` in one step (`posed`). nil for one that never happened in these frames.
function FeelRead.answer(
	frames: { Frame },
	at: number,
	speedChange: number,
	poseDegrees: number
): { moved: number?, posed: number? }
	local base: Frame? = nil
	local moved: number? = nil
	local posed: number? = nil
	for _, frame in frames do
		if frame.t <= at then
			base = frame
		elseif base then
			if
				moved == nil
				and (
					math.abs(flat(frame.vx, frame.vz) - flat(base.vx, base.vz)) > speedChange
					or math.abs(frame.vy - base.vy) > speedChange
				)
			then
				moved = frame.t - at
			end
			if posed == nil and frame.pose > poseDegrees then
				posed = frame.t - at
			end
			if moved and posed then
				break
			end
		end
	end
	return { moved = moved, posed = posed }
end

return FeelRead
