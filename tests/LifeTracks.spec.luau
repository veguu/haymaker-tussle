--!strict
local LifeTracks = require("../src/shared/Core/LifeTracks")
local Index = require("../src/shared/Config/HarbourLife")
local MapEnvironments = require("../src/shared/Config/MapEnvironments")
local MapLife = require("../src/shared/Core/MapLife")

local TAU = 2 * math.pi

local function near(a: number, b: number, eps: number?): boolean
	return math.abs(a - b) <= (eps or 1e-6)
end

-- every node of Map 3's life, by piece (the client loads all of a piece's modules)
local function load(): ({ [string]: { any } }, { any })
	local byPiece, all = {}, {}
	for _, piece in Index.pieces do
		byPiece[piece] = {}
		for _, m in Index.modules[piece] do
			local list = (require :: any)("../src/shared/Config/HarbourLife/" .. m)
			for _, nd in list do
				table.insert(byPiece[piece], nd)
				table.insert(all, nd)
			end
		end
	end
	return byPiece, all
end

-- 3x3 matrices as { {row}, {row}, {row} }
type M3 = { { number } }
local function mul(a: M3, b: M3): M3
	local o = { { 0, 0, 0 }, { 0, 0, 0 }, { 0, 0, 0 } }
	for i = 1, 3 do
		for j = 1, 3 do
			for k = 1, 3 do
				o[i][j] += a[i][k] * b[k][j]
			end
		end
	end
	return o
end
local function rx(a: number): M3
	local c, s = math.cos(a), math.sin(a)
	return { { 1, 0, 0 }, { 0, c, -s }, { 0, s, c } }
end
local function ry(a: number): M3
	local c, s = math.cos(a), math.sin(a)
	return { { c, 0, s }, { 0, 1, 0 }, { -s, 0, c } }
end
local function rz(a: number): M3
	local c, s = math.cos(a), math.sin(a)
	return { { c, -s, 0 }, { s, c, 0 }, { 0, 0, 1 } }
end
local B2R: M3 = { { 1, 0, 0 }, { 0, 0, 1 }, { 0, -1, 0 } } -- Roblox (x, y, z) = Blender (x, z, -y)
local R2B: M3 = { { 1, 0, 0 }, { 0, 0, -1 }, { 0, 1, 0 } }

return {
	["keys play linearly, the hint finds the next pair, the last key closes the loop"] = function()
		local c = { k = { 0, 0, 10, 5, 30, 5, 720, 0 } }
		assert(near(LifeTracks.value(c, 0), 0))
		assert(near(LifeTracks.value(c, 5), 2.5))
		assert(near(LifeTracks.value(c, 20), 5))
		assert(near(LifeTracks.value(c, 375), 2.5))
		assert(near(LifeTracks.value(c, 719.999), 0, 1e-3))
		local hint = { 1 }
		for u = 0, 719.5, 0.5 do -- walking on with a hint gives what a fresh search gives
			assert(near(LifeTracks.value(c, u, hint), LifeTracks.value(c, u)), `frame {u}`)
		end
		hint[1] = 99 -- a stale hint is ignored
		assert(near(LifeTracks.value(c, 5, hint), 2.5))
		assert(LifeTracks.seek(c.k, 600, { 1 }) == 5)
	end,

	["a still middle with sines adds Blender's sine modifiers"] = function()
		local c = { b = 1, s = { { 0.5, TAU / 720, 0 }, { 0.1, TAU / 72, math.pi / 2, 0.2 } } }
		assert(near(LifeTracks.value(c, 0), 1 + 0 + 0.1 + 0.2))
		assert(
			near(LifeTracks.value(c, 180), 1 + 0.5 + 0.1 * math.sin(TAU * 2.5 + math.pi / 2) + 0.2)
		)
		assert(near(LifeTracks.value(3.25, 400), 3.25))
	end,

	["a hide channel switches at its frames"] = function()
		local h = { 1, 100, 200, 500 }
		assert(LifeTracks.hidden(h, 0) and LifeTracks.hidden(h, 99.9))
		assert(not LifeTracks.hidden(h, 100) and not LifeTracks.hidden(h, 199))
		assert(LifeTracks.hidden(h, 300) and not LifeTracks.hidden(h, 719))
		assert(not LifeTracks.hidden(nil, 5))
	end,

	["pose turns Blender's location and XYZ Euler into Roblox axes (YZX order)"] = function()
		for i = 1, 40 do
			local a, b, c = math.sin(i * 1.7) * 3, math.cos(i * 2.3) * 3, math.sin(i * 0.9 + 1) * 6
			local nd = { n = "x", r = "x", c = { 1.5, -2.25, 4, a, b, c } }
			local x, y, z, ex, ey, ez = LifeTracks.pose(nd :: any, 0)
			assert(near(x, 1.5) and near(y, 4) and near(z, 2.25), "position")
			-- Blender's rotation, seen in Roblox's axes
			local want = mul(mul(B2R, mul(rz(c), mul(ry(b), rx(a)))), R2B)
			-- CFrame.fromEulerAngles(ex, ey, ez, YZX) = Ry(ey) Rz(ez) Rx(ex)
			local got = mul(ry(ey), mul(rz(ez), rx(ex)))
			for r = 1, 3 do
				for k = 1, 3 do
					assert(near(got[r][k], want[r][k], 1e-9), `rotation {i} [{r}][{k}]`)
				end
			end
		end
	end,

	["size reads Blender's scale in Roblox's axes"] = function()
		local x, y, z = LifeTracks.size(
			{ n = "p", r = "p", c = { 0, 0, 0, 0, 0, 0 }, sc = { 2, 3, 4 } } :: any,
			0
		)
		assert(x == 2 and y == 4 and z == 3)
		local a, b, c = LifeTracks.size({ n = "p", r = "p", c = { 0, 0, 0, 0, 0, 0 } } :: any, 0)
		assert(a == 1 and b == 1 and c == 1)
	end,

	["far rigs move less often, by the tiers"] = function()
		local tiers = { { 300, 1 }, { 700, 2 }, { 1200, 3 } }
		assert(LifeTracks.every(10, tiers) == 1)
		assert(LifeTracks.every(300, tiers) == 1)
		assert(LifeTracks.every(301, tiers) == 2)
		assert(LifeTracks.every(5000, tiers) == 3)
	end,

	["parents come before their children"] = function()
		local nodes: { any } = {
			{ n = "wing", r = "body", p = "body", c = {} },
			{ n = "tip", r = "body", p = "wing", c = {} },
			{ n = "body", r = "body", c = {} },
			{ n = "other", r = "other", c = {} },
		}
		local out = LifeTracks.ordered(nodes)
		local at = {}
		for i, nd in out do
			at[nd.n] = i
		end
		assert(at.body < at.wing and at.wing < at.tip)
		assert(#out == 4)
	end,

	["problems name a broken node"] = function()
		local ok = { n = "a", r = "a", c = { 0, 0, 0, 0, 0, { k = { 0, 0, 720, 1 } } } }
		assert(#LifeTracks.problems({ ok }, 720) == 0)
		local bad = {
			{ n = "b", r = "b", c = { 0, 0, 0 } },
			{ n = "c", r = "c", p = "nobody", c = { 0, 0, 0, 0, 0, 0 } },
			{ n = "d", r = "d", c = { 0, 0, 0, 0, 0, { k = { 0, 0, 500, 1 } } } },
			{ n = "e", r = "e", c = { 0, 0, 0, 0, 0, 0 }, h = { 0, 300, 200 } },
			{ n = "f", r = "f", c = { 0, 0, 0, 0, 0, 0 }, sw = "Map_X" },
		}
		local p = LifeTracks.problems(bad, 720)
		assert(#p == 5, table.concat(p, "; "))
	end,

	["Map 3's life config: its tracks, tiers and phone pieces make sense"] = function()
		local life = MapEnvironments.Maps.harbour.life
		assert(life and #MapLife.problems(life) == 0, "MapLife refuses the harbour's life")
		local t = life.tracks
		assert(t.data == "HarbourLife")
		for _, key in { "tiers", "standTiers", "phoneTiers", "phoneStandTiers" } do
			local last = 0
			for _, tier in t[key] do
				assert(
					tier[1] > last and tier[2] >= 1 and tier[2] <= 6,
					`{key}: rising distances, every 1 to 6`
				)
				last = tier[1]
			end
		end
		local known = {}
		for _, p in Index.pieces do
			known[p] = true
		end
		for name, p in t.pieces do
			assert(known[name], `{name}: not a piece`)
			assert(p.phone == nil or p.phone >= 0, name)
		end
	end,

	["Map 3's life data: every piece, every node plays"] = function()
		local byPiece, all = load()
		assert(Index.fps == 24 and Index.loop == 720)
		local p = LifeTracks.problems(all, Index.loop)
		assert(#p == 0, table.concat(p, "\n"))
		assert(#all == 374, `{#all} nodes`)
		local want = {
			Gulls = 51,
			Seals = 15,
			Fishers = 43,
			Windows = 22,
			Swings = 30,
			RoofSnow = 16,
			DogSled = 28,
			Penguins = 52,
			Foxes = 16,
			Owls = 5,
			Puffins = 32,
			Reindeer = 9,
			PolarBears = 12,
			Townsfolk = 43,
		}
		for piece, n in want do
			assert(#byPiece[piece] == n, `{piece}: {#byPiece[piece]}`)
		end
		-- a parent is in the same piece (the client loads a piece's modules together), every rig has its sphere
		local carried = 0
		for piece, list in byPiece do
			local names = {}
			for _, nd in list do
				names[nd.n] = true
			end
			for _, nd in list do
				assert(nd.p == nil or names[nd.p], `{nd.n}: parent in another piece`)
				assert(Index.rigs[nd.r], `{nd.r}: no sphere`)
				if nd.sw then
					carried += 1
				end
			end
		end
		assert(carried == 32, `{carried} swing meshes carried`) -- 2 tip-ups, 7 crates, 16 cod pairs, 7 flags
	end,

	["Map 3's life data: smooth, no jumps, and the loop closes (one frame at a time)"] = function()
		local _, all = load()
		local worstMove, worstTurn = 0, 0
		for _, nd in all do
			local hints = { {}, {}, {}, {}, {}, {} } :: { LifeTracks.Hint }
			for _, hnt in hints do
				hnt[1] = 1
			end
			local px, py, pz, pa, pb, pc = LifeTracks.pose(nd, 0, hints)
			for f = 1, Index.loop do
				local u = f % Index.loop
				local x, y, z, a, b, c = LifeTracks.pose(nd, u, hints)
				-- a hidden or faded-out node may jump (a penguin under the ice, a slab before its slide, a spent puff)
				local function gone(q: number): boolean
					return LifeTracks.hidden(nd.h, q)
						or (nd.a ~= nil and LifeTracks.value(nd.a, q) < 0.02)
				end
				local hid = gone(f - 1) or gone(u)
				if not hid then
					local move = math.sqrt((x - px) ^ 2 + (y - py) ^ 2 + (z - pz) ^ 2)
					-- an angle may come back a whole turn on at the loop's end
					local function turn(q: number, p: number): number
						local d = (q - p) % TAU
						return math.min(d, TAU - d)
					end
					local tn = math.max(turn(a, pa), turn(b, pb), turn(c, pc))
					worstMove, worstTurn = math.max(worstMove, move), math.max(worstTurn, tn)
					-- a root (a whole creature) moves smoothly; a limb may flutter (a puffin's wings)
					local maxTurn = if nd.p then 1.5 else 0.9
					assert(move < 3, `{nd.n}: jumps {move} studs at frame {f}`)
					assert(tn < maxTurn, `{nd.n}: turns {tn} rad in a frame at {f}`)
				end
				px, py, pz, pa, pb, pc = x, y, z, a, b, c
			end
		end
		-- (the fastest: a gull wheeling ~46 studs/s = 1.9 a frame; a falling roof slab; a tip-up flag springing up,
		-- 1.75 rad in 3 frames as he approved it)
		print(
			string.format(
				"    worst step %.2f studs, %.2f rad a frame (1/24 s)",
				worstMove,
				worstTurn
			)
		)
	end,
}
