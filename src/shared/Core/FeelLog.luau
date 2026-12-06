--!strict
-- FeelLog - the feel recorder's rules, as plain logic with no Roblox instances (design/combat-feel-plan.md).
--
-- The recorder keeps a short rolling memory of a fight: one entry per physics step (where the body is and how it
-- moves) and one per thing that happened (a key, a refused punch, a clip starting, a message from the server). A
-- tap of the mark key cuts the moments round it out of that memory. This module is the memory, the cut, the join of
-- the client's and the server's entries on one clock, and the checks on a mark. Numbers: Config/FeelLog.
-- Specs: tests/FeelLog.spec.luau.

local FeelLog = {}

export type Entry = {
	t: number, -- when, on the clock the server shares
	k: string, -- what kind of thing: "f" is a frame, anything else an event
	d: any, -- its details: a frame's numbers in FRAME's order, an event's own small table
	s: string?, -- which side wrote it, set by `merge`: "c" the client, "s" the server
}

export type Log = {
	keep: number, -- seconds remembered
	max: number, -- entries remembered at most
	list: { Entry },
	first: number, -- where the oldest entry still kept sits in `list`
}

export type Settings = {
	BeforeSeconds: number,
	AfterSeconds: number,
	MaxMarks: number,
	MarkGapSeconds: number,
	ServerSlackSeconds: number,
	SlowFrameSeconds: number,
}

--- What a frame entry's numbers are, in order. The reader uses the same list, so the two cannot drift apart.
FeelLog.FRAME = table.freeze({
	"dt", -- seconds since the last entry (one physics step: the body is sampled after each)
	"x", -- the body's position
	"y",
	"z",
	"vx", -- its velocity
	"vy",
	"vz",
	"yaw", -- which way it faces, degrees
	"floor", -- 1 on the floor, 0 in the air
	"mode", -- what is moving it (run, air, jump, knock, flight, dive, glide, drag)
	"pose", -- the most any body part turned against the root since the last frame, degrees
	"part", -- which part that was (1 head, 2 torso, 3 left arm, 4 right arm, 5 left leg, 6 right leg; 0 none)
	"ox", -- the other fighter's position as this screen shows it (0 when nobody is near)
	"oy",
	"oz",
	"ovx", -- and velocity
	"ovy",
	"ovz",
	"draw", -- seconds the latest DRAWN frame took (a window that is not in front draws at a quarter of its rate)
})

local function finite(value: any): boolean
	return type(value) == "number" and value == value and math.abs(value) ~= math.huge
end

--- A new rolling memory. A bad `keep` or `max` falls back to something small and safe.
function FeelLog.new(keep: number, max: number): Log
	return {
		keep = if finite(keep) and keep > 0 then keep else 1,
		max = if finite(max) and max >= 1 then math.floor(max) else 1,
		list = {},
		first = 1,
	}
end

--- How many entries are remembered right now.
function FeelLog.count(log: Log): number
	return #log.list - log.first + 1
end

-- Entries dropped from the front are only skipped over; the list is packed down once half of it is dead.
local function pack(log: Log)
	if log.first > 64 and log.first > #log.list / 2 then
		local kept = table.move(log.list, log.first, #log.list, 1, {})
		log.list = kept
		log.first = 1
	end
end

--- Remember one thing. Anything older than `keep` seconds before `t`, or beyond `max` entries, is forgotten.
--- A time that is not a real number is refused (false).
function FeelLog.push(log: Log, t: number, kind: string, data: any): boolean
	if not finite(t) or type(kind) ~= "string" then
		return false
	end
	local list = log.list
	list[#list + 1] = { t = t, k = kind, d = data }
	local oldest = t - log.keep
	while log.first < #list and list[log.first].t < oldest do
		log.first += 1
	end
	while #list - log.first + 1 > log.max do
		log.first += 1
	end
	pack(log)
	return true
end

--- Everything remembered between `from` and `to` (both included), oldest first, as a new list.
function FeelLog.slice(log: Log, from: number, to: number): { Entry }
	local out = {}
	for index = log.first, #log.list do
		local entry = log.list[index]
		if entry.t >= from and entry.t <= to then
			out[#out + 1] = entry
		end
	end
	return out
end

--- Forget everything.
function FeelLog.clear(log: Log)
	log.list = {}
	log.first = 1
end

--- The stretch of time a mark tapped at `at` keeps.
function FeelLog.window(cfg: Settings, at: number): (number, number)
	return at - cfg.BeforeSeconds, at + cfg.AfterSeconds
end

--- The stretch the SERVER sends back for a mark it heard of at `heardAt` (its own clock). It hears late, by the
--- lag, and the two clocks agree only roughly, so it reaches a little further at both ends.
function FeelLog.serverWindow(cfg: Settings, heardAt: number): (number, number)
	return heardAt - cfg.BeforeSeconds - cfg.ServerSlackSeconds,
		heardAt + cfg.AfterSeconds + cfg.ServerSlackSeconds
end

--- May a new mark be made at `now`? `count` marks exist already; `lastAt` is when the last one was made (nil: none).
--- Returns whether, and why not.
function FeelLog.canMark(
	cfg: Settings,
	count: number,
	lastAt: number?,
	now: number
): (boolean, string?)
	if count >= cfg.MaxMarks then
		return false, "full"
	end
	if lastAt ~= nil and now - lastAt < cfg.MarkGapSeconds then
		return false, "too soon"
	end
	return true, nil
end

--- Is this what a client may send as a mark's number? A whole number from 1 to MaxMarks, and nothing else.
function FeelLog.markId(cfg: Settings, value: any): number?
	if not finite(value) or value ~= math.floor(value) then
		return nil
	end
	if value < 1 or value > cfg.MaxMarks then
		return nil
	end
	return value
end

--- The client's and the server's entries as one list in time order, each tagged with its side. Entries at the same
--- time keep the client's first, and each side's own order.
function FeelLog.merge(client: { Entry }, server: { Entry }): { Entry }
	local out: { Entry } = {}
	local i, j = 1, 1
	while i <= #client or j <= #server do
		local a, b = client[i], server[j]
		local takeClient = b == nil or (a ~= nil and a.t <= b.t)
		local from = if takeClient then a else b
		out[#out + 1] = { t = from.t, k = from.k, d = from.d, s = if takeClient then "c" else "s" }
		if takeClient then
			i += 1
		else
			j += 1
		end
	end
	return out
end

--- A number cut to `places` decimals, so a mark is not mostly digits nobody reads. Not a number: 0.
function FeelLog.round(value: any, places: number): number
	if not finite(value) then
		return 0
	end
	local scale = 10 ^ places
	return math.floor(value * scale + 0.5) / scale
end

local DRAW = table.find(FeelLog.FRAME, "draw") :: number

--- What the frames of a mark say about the PC itself: how many frames, the average steps a second, the longest
--- step, how many were slow (longer than SlowFrameSeconds), and the same two for what was DRAWN (`drawFps` is the
--- rate the screen was drawn at, `drawSlow` how many steps fell in a slow drawn frame). A mark full of slow frames is
--- the PC stuttering, or a window that was not in front.
function FeelLog.frameStats(
	cfg: Settings,
	entries: { Entry }
): {
	frames: number,
	fps: number,
	longest: number,
	slow: number,
	drawFps: number,
	drawSlow: number,
}
	local frames, total, longest, slow = 0, 0, 0, 0
	local drawn, drawTotal, drawSlow = 0, 0, 0
	for _, entry in entries do
		if entry.k == "f" and type(entry.d) == "table" then
			local dt = entry.d[1]
			if finite(dt) and dt > 0 then
				frames += 1
				total += dt
				longest = math.max(longest, dt)
				if dt > cfg.SlowFrameSeconds then
					slow += 1
				end
			end
			local draw = entry.d[DRAW]
			if finite(draw) and draw > 0 then
				drawn += 1
				drawTotal += draw
				if draw > cfg.SlowFrameSeconds then
					drawSlow += 1
				end
			end
		end
	end
	return {
		frames = frames,
		fps = if total > 0 then frames / total else 0,
		longest = longest,
		slow = slow,
		-- (each step carries the length of the drawn frame it fell in, so the mean of those is the mean frame length)
		drawFps = if drawTotal > 0 then drawn / drawTotal else 0,
		drawSlow = drawSlow,
	}
end

--- A long text cut into pieces of at most `size` characters, in order.
function FeelLog.chunks(text: string, size: number): { string }
	local step = if finite(size) and size >= 1 then math.floor(size) else 1
	local out = {}
	for from = 1, #text, step do
		out[#out + 1] = string.sub(text, from, from + step - 1)
	end
	return out
end

return FeelLog
