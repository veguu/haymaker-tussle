--!strict
-- LifeTracks - the pure rules that play a map's life from the owner's approved Blender preview's OWN keys (Map 3, The
-- Frozen Harbour, piece 3a, map3s-3a 2026-11-29: the swings, ice fishers, windows and lamps, roof snow, the dog sled
-- and the creatures). Maps 1 and 2 rewrote each kind's motion as a rule (Core/MapLife, Core/MapLifeKinds); Map 3's
-- preview is keyframed on a 30 s loop at 24 fps, so the game build (design/maps/suite/harbour_life_game.py) sends each
-- moving part's channels as data (Config/HarbourLife) and this plays them, exactly as Blender does.
--
-- A NODE (one moving part, or an empty that carries others) has six channels in Blender's terms: location x y z and
-- rotation x y z (XYZ Euler); optionally its scale (sc), its alpha (a) and when it is hidden (h). A CHANNEL is a
-- number, or { b = a still middle, k = { frame, value, ... } (frames 0 to the loop's end, played linearly, as Blender
-- plays its own keys), s = { { amp, per frame, phase, offset? }, ... } (Blender's sine modifiers, added), l = the keys'
-- own shorter loop in frames (Map 4, map4s-2: a pennon's 48 frames repeat inside the map's 576) }.
-- `pose` turns a node's channels into Roblox axes (x, y up, z toward the lobby: Roblox = (x, z, -y) of Blender),
-- relative to its parent (or to the map's pivot): a position and three angles for
-- CFrame.fromEulerAngles(rx, ry, rz, Enum.RotationOrder.YZX). Shared/MapLifeTracks moves the parts.
-- Specs: tests/LifeTracks.spec.luau (the rules, and every node of Config/HarbourLife).

local LifeTracks = {}

export type Channel = number | { b: number?, k: { number }?, s: { { number } }?, l: number? }
export type Node = {
	n: string, -- its name (its part in HT_Life.<Piece>)
	r: string, -- its rig (the root node's name)
	p: string?, -- its moving parent
	t: string?, -- its template (nil: an empty)
	pre: { number }?, -- a still parent's frame: a CFrame's 12 numbers
	c: { Channel }, -- location x y z, rotation x y z (Blender)
	sc: { Channel }?, -- scale x y z (Blender), when it changes size
	a: Channel?, -- alpha 0 (clear) to 1, when it fades
	h: { number }?, -- { 1 if it starts hidden else 0, the frames it switches ... }
	sw: string?, -- the map's own mesh it carries (the swings)
	rest: { number }?, -- where the map has that mesh's pivot (a CFrame's 12 numbers)
	-- its loop ends on the SAME PICTURE, not where it began (m1: the frost fair's wheel turns a third of a turn a loop; each cabin
	-- ends where the cabin four on began): the step from the loop's end back to frame 0 is not a jump on screen
	sym: boolean?,
}
export type Hint = { number }

--- The loop's frame (0 <= u < loop) at `clock` seconds.
function LifeTracks.frame(clock: number, fps: number, loop: number): number
	return (clock * fps) % loop
end

--- Where frame u falls among the keys k (frame, value pairs): the index of the pair at or before it (1, 3, 5 ...).
--- `hint` (a table of one number, per channel) starts the search where the last call ended, so a frame a little on
--- from the last costs a step or two.
function LifeTracks.seek(k: { number }, u: number, hint: Hint?): number
	local n = #k
	local i = if hint then hint[1] else 1
	if i < 1 or i > n - 3 then
		i = 1
	end
	if k[i] <= u and u < k[i + 2] then
		return i
	end
	if i + 4 <= n and k[i + 2] <= u and u < k[i + 4] then
		i += 2
	else
		-- binary search over the pairs
		local lo, hi = 0, n // 2 - 2 -- pair numbers (0-based) of the segment starts
		while lo < hi do
			local mid = (lo + hi + 1) // 2
			if k[2 * mid + 1] <= u then
				lo = mid
			else
				hi = mid - 1
			end
		end
		i = 2 * lo + 1
	end
	if hint then
		hint[1] = i
	end
	return i
end

--- A channel's value at frame u.
function LifeTracks.value(c: Channel, u: number, hint: Hint?): number
	if type(c) == "number" then
		return c
	end
	local v = c.b or 0
	local k = c.k
	if k then
		if #k == 2 then
			v = k[2]
		else
			local w = if c.l then u % c.l else u
			local i = LifeTracks.seek(k, w, hint)
			local f0, f1 = k[i], k[i + 2]
			local q = if f1 > f0 then math.clamp((w - f0) / (f1 - f0), 0, 1) else 0
			v = k[i + 1] + (k[i + 3] - k[i + 1]) * q
		end
	end
	local s = c.s
	if s then
		for _, w in s do
			v += w[1] * math.sin(w[2] * u + w[3]) + (w[4] or 0)
		end
	end
	return v
end

--- Whether a node with hide switches `h` is hidden at frame u (nil: never).
function LifeTracks.hidden(h: { number }?, u: number): boolean
	if not h then
		return false
	end
	local hid = h[1] == 1
	for i = 2, #h do
		if h[i] <= u then
			hid = not hid
		else
			break
		end
	end
	return hid
end

--- A node's pose at frame u, relative to its parent (or its `pre`): the position in Roblox axes and the three angles
--- for CFrame.fromEulerAngles(rx, ry, rz, YZX). Blender's XYZ Euler is Rz(c) Ry(b) Rx(a); with Roblox's axes that is
--- Ry(c) Rz(-b) Rx(a). `hints`: one Hint per channel (optional).
function LifeTracks.pose(
	nd: Node,
	u: number,
	hints: { Hint }?
): (number, number, number, number, number, number)
	local c = nd.c
	local v = LifeTracks.value
	local h = hints or {}
	local lx, ly, lz = v(c[1], u, h[1]), v(c[2], u, h[2]), v(c[3], u, h[3])
	local a, b, cz = v(c[4], u, h[4]), v(c[5], u, h[5]), v(c[6], u, h[6])
	return lx, lz, -ly, a, cz, -b
end

--- Only the three angles of `pose`, for a node whose place in its parent never changes (a hinge).
function LifeTracks.turn(nd: Node, u: number, hints: { Hint }?): (number, number, number)
	local c = nd.c
	local v = LifeTracks.value
	local h = hints or {}
	return v(c[4], u, h[4]), v(c[6], u, h[6]), -v(c[5], u, h[5])
end

--- A node's scale at frame u as a part's Size factors (Roblox axes: x, y up, z), or 1, 1, 1.
function LifeTracks.size(nd: Node, u: number): (number, number, number)
	local sc = nd.sc
	if not sc then
		return 1, 1, 1
	end
	return LifeTracks.value(sc[1], u), LifeTracks.value(sc[3], u), LifeTracks.value(sc[2], u)
end

--- How often a rig at `d` studs from the camera is moved: every Nth frame, from `tiers` ({ { up to d, every }, ... }
--- ascending; past the last, its every).
function LifeTracks.every(d: number, tiers: { { number } }): number
	for _, t in tiers do
		if d <= t[1] then
			return t[2]
		end
	end
	return tiers[#tiers][2]
end

export type Screen = { px: number, most: number, still: number }

-- pixels a stud spans at one stud's distance: a 1080-line screen in the game's 70-degree view
LifeTracks.SCREEN = 771

--- How often a rig at `d` studs from the camera is moved by what the SCREEN shows of it (Map 4: its scenery is big and
--- 290 to 1,500 studs off, so distance alone says little): the fastest corner of it goes `speed` studs a second and
--- gets `range` studs from its middle pose at most. Every Nth frame (60 a second), N as large as keeps a step under
--- `s.px` pixels, at most `s.most`; nil when its whole movement is under `s.still` pixels (it keeps still).
function LifeTracks.pace(d: number, speed: number, range: number, s: Screen): number?
	local px = LifeTracks.SCREEN / math.max(d, 1)
	if range * px < s.still then
		return nil
	end
	return math.clamp(math.floor(s.px * 60 / math.max(speed * px, 1e-3)), 1, s.most)
end

local function isChannel(c: any, loop: number): boolean
	if type(c) == "number" then
		return c == c
	end
	if type(c) ~= "table" then
		return false
	end
	if c.b ~= nil and type(c.b) ~= "number" then
		return false
	end
	if c.k ~= nil then
		local k = c.k
		if type(k) ~= "table" or #k < 2 or #k % 2 ~= 0 then
			return false
		end
		local own = c.l or loop
		if type(own) ~= "number" or own <= 0 or loop % own ~= 0 then
			return false
		end
		if #k > 2 and (k[1] ~= 0 or k[#k - 1] ~= own) then
			return false
		end
		for i = 3, #k, 2 do
			if not (k[i] > k[i - 2]) then
				return false
			end
		end
	end
	if c.s ~= nil then
		for _, w in c.s do
			if not (type(w) == "table" and #w >= 3 and #w <= 4) then
				return false
			end
		end
	end
	return c.b ~= nil or c.k ~= nil or c.s ~= nil
end

--- What is wrong with a map's nodes (all of them, every piece): empty when they can be played. Each node needs a
--- name, a rig, six channels (keys from frame 0 to the loop's end, rising), its moving parent among the nodes, hide
--- switches inside the loop and rising; a carried mesh needs its rest.
function LifeTracks.problems(nodes: { any }, loop: number): { string }
	local out = {}
	local names = {}
	for _, nd in nodes do
		if type(nd.n) ~= "string" then
			table.insert(out, "a node has no name")
			continue
		end
		if names[nd.n] then
			table.insert(out, `{nd.n}: twice`)
		end
		names[nd.n] = nd
	end
	for _, nd in nodes do
		local name = tostring(nd.n)
		if type(nd.r) ~= "string" or not names[nd.r] then
			table.insert(out, `{name}: its rig {tostring(nd.r)} is not a node`)
		end
		if nd.p ~= nil and not names[nd.p] then
			table.insert(out, `{name}: its parent {tostring(nd.p)} is not a node`)
		end
		if type(nd.c) ~= "table" or #nd.c ~= 6 then
			table.insert(out, `{name}: needs six channels`)
		else
			for i, c in nd.c do
				if not isChannel(c, loop) then
					table.insert(out, `{name}: channel {i} is not a channel`)
				end
			end
		end
		for _, key in { "sc" } do
			local sc = nd[key]
			if sc ~= nil and not (type(sc) == "table" and #sc == 3) then
				table.insert(out, `{name}: {key} needs three channels`)
			elseif sc then
				for i, c in sc do
					if not isChannel(c, loop) then
						table.insert(out, `{name}: {key} {i} is not a channel`)
					end
				end
			end
		end
		if nd.a ~= nil and not isChannel(nd.a, loop) then
			table.insert(out, `{name}: its alpha is not a channel`)
		end
		if nd.h ~= nil then
			local h = nd.h
			local ok = type(h) == "table" and (h[1] == 0 or h[1] == 1)
			for i = 2, if ok then #h else 0 do
				if not (h[i] > 0 and h[i] < loop and (i == 2 or h[i] > h[i - 1])) then
					ok = false
				end
			end
			if not ok then
				table.insert(out, `{name}: its hide switches are not rising frames inside the loop`)
			end
		end
		if (nd.sw ~= nil) ~= (nd.rest ~= nil) or (nd.rest ~= nil and #nd.rest ~= 12) then
			table.insert(out, `{name}: a carried mesh needs its rest (12 numbers)`)
		end
		if nd.pre ~= nil and #nd.pre ~= 12 then
			table.insert(out, `{name}: pre needs 12 numbers`)
		end
	end
	-- no loops of parents
	for _, nd in nodes do
		local seen, at = 0, nd
		while at and at.p and seen <= #nodes do
			at = names[at.p]
			seen += 1
		end
		if seen > #nodes then
			table.insert(out, `{tostring(nd.n)}: its parents loop`)
		end
	end
	return out
end

--- The nodes in an order where every parent comes before its children (depth first by rig, the input's order kept
--- among siblings).
function LifeTracks.ordered(nodes: { Node }): { Node }
	local depth: { [string]: number } = {}
	local by: { [string]: Node } = {}
	for _, nd in nodes do
		by[nd.n] = nd
	end
	local function d(nd: Node): number
		local got = depth[nd.n]
		if got then
			return got
		end
		local v = if nd.p and by[nd.p] then d(by[nd.p]) + 1 else 0
		depth[nd.n] = v
		return v
	end
	local out = table.clone(nodes)
	local at: { [string]: number } = {}
	for i, nd in nodes do
		at[nd.n] = i
	end
	table.sort(out, function(x: Node, y: Node): boolean
		local dx, dy = d(x), d(y)
		if dx ~= dy then
			return dx < dy
		end
		return at[x.n] < at[y.n]
	end)
	return out
end

return LifeTracks
