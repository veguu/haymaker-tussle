--!strict
-- MapLifeTracks - Map 3's (The Frozen Harbour) life on THIS client, piece 3a (map3s-3a, 2026-11-29): the swinging
-- crates, cod and flags, the ice fishers and tip-ups, windows and lamps, roof snow, the dog sled and every creature,
-- played from the owner's approved Blender preview's own keys (Config/HarbourLife, by Core/LifeTracks). Made and
-- stepped by Shared/MapLife inside its loop, its parts in that loop's one BulkMoveTo. Cosmetic only: nothing here
-- collides, is queried or touches anything, nothing is sent anywhere; a missing piece is skipped, never an error.
--
-- What the map's model holds (built by design/maps/suite/studio_harbour_life.py): HT_Life.<Piece>.<node> parts (each
-- piece its own folder, so the admin panel's Map life list has a switch per piece)
-- (HT_PivotOffset: the part from its node's frame; HT_Offset + HT_BaseSize when it changes size) and the map's own
-- Map_Harbour_Life_* swing meshes (HT_PivotOffset from their pivot's rest).
--
-- COST (the vault's rule: about 5 microseconds a part moved): a rig (one creature, one swing) moves only when the
-- camera's cone sees its sphere, and less often the farther it is (`tiers` for rigs that travel: a gull, the sled, a
-- walker; `standTiers` for those that stand: their limbs, a swinging crate; rigs staggered so the work is spread); a
-- STANDING rig past `detail` keeps still (its motion is under a pixel there); a joint whose channels never change is
-- worked out once. PHONES (touch, no keyboard): `phoneTiers`, `phoneStandTiers`, `phoneDetail`, and each piece's
-- `phone` rigs move (travelling ones first); the others keep still where they stand, or are taken off this client's
-- copy when they travel (a gull frozen in the air).
-- Reduced Motion: MapLife's clock runs at a third (Core/MapMotion.REDUCED).

local Core = require(script.Parent.Core.LifeTracks)
local MapLifeCore = require(script.Parent.Core.MapLife)

local MapLifeTracks = {}

export type Step = {
	clock: number,
	frame: number,
	cam: Vector3,
	seen: (Vector3, number) -> boolean,
	parts: { BasePart },
	frames: { CFrame },
}
export type LifeTracks = {
	step: (self: LifeTracks, ctx: Step) -> (),
	destroy: (self: LifeTracks) -> (),
}

type N = {
	nd: Core.Node,
	part: BasePart?,
	off: CFrame,
	pre: CFrame?,
	parent: N?,
	hints: { Core.Hint },
	w: CFrame,
	parked: boolean,
	alpha: number,
	fixed: CFrame?,
	static: boolean, -- its world frame never changes (a window pane, a lamp's glow): moved only to hide or show
	placed: boolean,
	offset: Vector3?,
	rest: CFrame?,
	baseSize: Vector3?,
	scale: Vector3?,
	carried: { { part: BasePart, off: CFrame } }?,
}
type Rig = {
	nodes: { N },
	centre: Vector3,
	radius: number,
	travels: boolean,
	slot: number,
	still: boolean,
}

local function cframe(t: { number }): CFrame
	return CFrame.new(t[1], t[2], t[3], t[4], t[5], t[6], t[7], t[8], t[9], t[10], t[11], t[12])
end

function MapLifeTracks.new(model: Model, entry: any, touch: boolean, root: Instance): LifeTracks?
	local cfg = entry and entry.life and entry.life.tracks
	local config = script.Parent:FindFirstChild("Config")
	local dataModule = cfg and config and config:FindFirstChild(cfg.data)
	if not (cfg and dataModule and dataModule:IsA("ModuleScript")) then
		return nil
	end
	local okIndex, index = pcall(require, dataModule)
	if not okIndex or type(index) ~= "table" then
		return nil
	end
	local pivot = model:GetPivot()
	local park = pivot * CFrame.new(0, -3000, 0)
	local fps, loop = index.fps, index.loop
	local tiers = (if touch then (cfg.phoneTiers or cfg.tiers) else cfg.tiers) or { { 100000, 1 } }
	local standTiers = (if touch then (cfg.phoneStandTiers or cfg.standTiers) else cfg.standTiers)
		or tiers
	local detail = if touch then (cfg.phoneDetail or cfg.detail) else cfg.detail
	detail = detail or math.huge

	-- every part this touches, put back on destroy
	local homes: { [BasePart]: { cf: CFrame, t: number, size: Vector3, parent: Instance? } } = {}
	local function keep(p: BasePart)
		if not homes[p] then
			homes[p] = { cf = p.CFrame, t = p.Transparency, size = p.Size, parent = p.Parent }
		end
	end

	local rigs: { Rig } = {}
	for _, piece in index.pieces do
		local pcfg = (cfg.pieces and cfg.pieces[piece]) or {}
		local folder = root:FindFirstChild(piece)
		if pcfg.off or not folder then
			continue
		end
		local nodes: { Core.Node } = {}
		for _, name in index.modules[piece] or {} do
			local m = dataModule:FindFirstChild(name)
			local ok, list = pcall(require, m :: ModuleScript)
			if ok and type(list) == "table" then
				for _, nd in list do
					table.insert(nodes, nd)
				end
			end
		end
		if #nodes == 0 or #Core.problems(nodes, loop) > 0 then
			continue
		end
		local byName: { [string]: N } = {}
		local byRig: { [string]: { N } } = {}
		local rigOrder: { string } = {}
		for _, nd in Core.ordered(nodes) do
			local part: BasePart? = nil
			if nd.t then
				local p = folder:FindFirstChild(nd.n)
				if not (p and p:IsA("BasePart")) then
					continue -- its part is missing: the node and its children are skipped
				end
				part = p
			end
			local parent = if nd.p then byName[nd.p] else nil
			if nd.p and not parent then
				continue
			end
			local n: N = {
				nd = nd,
				part = part,
				off = CFrame.identity,
				pre = if nd.pre then cframe(nd.pre) else nil,
				parent = parent,
				hints = { { 1 }, { 1 }, { 1 }, { 1 }, { 1 }, { 1 } },
				w = pivot,
				parked = false,
				alpha = -1,
				static = false,
				placed = false,
			}
			-- a joint whose six channels never change (a folded wing, a still leg): its frame from its parent, once
			local still = true
			for _, c in nd.c do
				if type(c) ~= "number" then
					still = false
				end
			end
			if still then
				local x, y, z, ax, ay, az = Core.pose(nd, 0)
				n.fixed = (n.pre or CFrame.identity)
					* CFrame.new(x, y, z)
					* CFrame.fromEulerAngles(ax, ay, az, Enum.RotationOrder.YZX)
			end
			n.static = n.fixed ~= nil and (parent == nil or parent.static)
			if part then
				keep(part)
				local off = part:GetAttribute("HT_PivotOffset")
				n.off = if typeof(off) == "CFrame" then off else CFrame.identity
				if nd.sc then
					local o, s = part:GetAttribute("HT_Offset"), part:GetAttribute("HT_BaseSize")
					if typeof(o) == "Vector3" and typeof(s) == "Vector3" then
						n.offset, n.baseSize, n.rest = o, s, n.off.Rotation
					end
				end
			end
			if nd.sw then -- the map's own swing mesh, carried by this pivot
				local mesh = model:FindFirstChild(nd.sw, true)
				local off = mesh and mesh:GetAttribute("HT_PivotOffset")
				if mesh and mesh:IsA("BasePart") and typeof(off) == "CFrame" then
					keep(mesh)
					n.carried = { { part = mesh, off = off } }
				end
			end
			byName[nd.n] = n
			if not byRig[nd.r] then
				byRig[nd.r] = {}
				table.insert(rigOrder, nd.r)
			end
			table.insert(byRig[nd.r], n)
		end
		-- the rigs of this piece; phones move `phone` of them (travelling ones first)
		local list: { Rig } = {}
		for _, name in rigOrder do
			local s = index.rigs[name]
			if s then
				table.insert(list, {
					nodes = byRig[name],
					centre = (pivot * CFrame.new(s.c[1], s.c[2], s.c[3])).Position,
					radius = s.r,
					travels = s.travels == true,
					slot = #rigs + #list,
					still = false,
				})
				-- a rig whose every node stays put and never fades or hides needs nothing after the first pass
				local r = list[#list]
				local idle = true
				for _, n in r.nodes do
					if not n.static or n.nd.a or n.nd.h then
						idle = false
					end
				end
				r.still = idle
			end
		end
		table.sort(list, function(a: Rig, b: Rig): boolean
			if a.travels ~= b.travels then
				return a.travels
			end
			return a.slot < b.slot
		end)
		local wanted = if touch and pcfg.phone then pcfg.phone else #list
		for i, r in list do
			if not MapLifeCore.kept(i, #list, wanted) then
				if r.travels then
					for _, n in r.nodes do
						if n.part then
							n.part.Parent = nil -- this client's copy only: never replicated back
						end
					end
					continue
				end
				r.still = true
			end
			table.insert(rigs, r)
		end
	end
	if #rigs == 0 then
		return nil
	end

	local self = {} :: any
	local first = true

	local function place(r: Rig, u: number, parts: { BasePart }, frames: { CFrame })
		for _, n in r.nodes do
			local nd = n.nd
			local basis = if n.parent then n.parent.w else pivot
			local w
			if n.fixed then
				w = basis * n.fixed :: CFrame
			else
				local x, y, z, ax, ay, az = Core.pose(nd, u, n.hints)
				if n.pre then
					basis *= n.pre :: CFrame
				end
				w = basis
					* CFrame.new(x, y, z)
					* CFrame.fromEulerAngles(ax, ay, az, Enum.RotationOrder.YZX)
			end
			n.w = w
			local part = n.part
			if part then
				if nd.h and Core.hidden(nd.h, u) then
					if not n.parked then
						n.parked = true
						table.insert(parts, part)
						table.insert(frames, park)
					end
				elseif n.static and n.placed and not n.parked then
					-- where it was: only its fade changes
					if nd.a then
						local t = 1 - math.clamp(Core.value(nd.a, u), 0, 1)
						if math.abs(t - n.alpha) > 0.02 or (t >= 1) ~= (n.alpha >= 1) then
							n.alpha = t
							part.Transparency = t
						end
					end
				else
					n.parked = false
					n.placed = true
					local off = n.off
					if n.baseSize then
						local sx, sy, sz = Core.size(nd, u)
						local s = Vector3.new(sx, sy, sz)
						if not n.scale or (s - n.scale :: Vector3).Magnitude > 0.01 then
							n.scale = s
							part.Size = (n.baseSize :: Vector3) * s
						end
						off = CFrame.new((n.offset :: Vector3) * (n.scale :: Vector3))
							* n.rest :: CFrame
					end
					table.insert(parts, part)
					table.insert(frames, w * off)
					if nd.a then
						local t = 1 - math.clamp(Core.value(nd.a, u), 0, 1)
						if math.abs(t - n.alpha) > 0.02 or (t >= 1) ~= (n.alpha >= 1) then
							n.alpha = t
							part.Transparency = t
						end
					end
				end
			end
			local carried = n.carried
			if carried then
				for _, c in carried do
					table.insert(parts, c.part)
					table.insert(frames, w * c.off)
				end
			end
		end
	end

	function self.step(_self: LifeTracks, ctx: Step)
		local u = Core.frame(ctx.clock, fps, loop)
		if first then
			-- everything once where the loop has it (the still and far ones stay so)
			first = false
			for _, r in rigs do
				place(r, u, ctx.parts, ctx.frames)
			end
			return
		end
		for _, r in rigs do
			if r.still then
				continue
			end
			local d = math.max(0, (r.centre - ctx.cam).Magnitude - r.radius)
			if not r.travels and d > detail then
				continue
			end
			if not ctx.seen(r.centre, r.radius) then
				continue
			end
			if
				(ctx.frame + r.slot) % Core.every(d, if r.travels then tiers else standTiers) ~= 0
			then
				continue
			end
			place(r, u, ctx.parts, ctx.frames)
		end
	end

	function self.destroy(_self: LifeTracks)
		-- put back only what is still in the game: when the round has already destroyed the map, its parts are
		-- locked, and an error here would stop the NEXT map's environment (map3s-3a: Map 2's life never started)
		for p, h in homes do
			pcall(function()
				if p.Parent == nil then
					local home = h.parent
					if not (home and home:IsDescendantOf(game)) then
						return
					end
					p.Parent = home -- a phone's dropped part, its folder still here
				end
				p.CFrame = h.cf
				p.Transparency = h.t
				p.Size = h.size
			end)
		end
		table.clear(homes)
		table.clear(rigs)
	end

	return self :: LifeTracks
end

return MapLifeTracks
