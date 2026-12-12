-- M4 (2026-12-11), the grass map. Run in EDIT (py work/map4s-1/ed.py <this file>). Swaps three meshes of
-- ServerStorage.HT_Maps.Meadow for their new uploads (his "Yes, upload both"; ids in out/suite/meadow_movers/upload_ids.json):
--   Map_Meadow_Ribbons, Map_Meadow_Wheel   the turning pieces with their four anchors (design/maps/suite/meadow_movers.py):
--                                          drawn at the lowest graphics from the whole floor
--   Map_Meadow_Backdrop_Falls              the still copy of BOTH falls and the catch island's copy (backdrop_extras.py
--                                          --falls=meadow_sharp_falls2 --only=Falls --catch-step=50.3,290.3)
-- Each new part takes the old part's picture, surface settings, attributes and parent; the old part is removed. Each file is
-- placed by one rigid fit to the build's own centres (arena-local), and stops if any centre is off by 0.05 studs.
-- Also takes the still water ribbon Map_Meadow_WatermillFall out (the real fall replaces it: meadow_falls2.py).
-- Safe to run twice: the second run swaps the same meshes for themselves.
local RunService = game:GetService("RunService")
local InsertService = game:GetService("InsertService")
assert(not RunService:IsRunning(), "playing")
local model = game:GetService("ServerStorage").HT_Maps.Meadow
local CENTER = model:GetPivot().Position
local FILES = {
	{
		id = 127934642495175,
		meshes = {
			Map_Meadow_Ribbons = { 279.221, 139.007, -446.911 },
			Map_Meadow_Wheel = { -360.616, 103.154, 409.491 },
		},
	},
	{
		id = 109631632489945,
		meshes = { Map_Meadow_Backdrop_Falls = { -173.583, -109.755, -63.923 } },
	},
}
local out = {}
for _, file in FILES do
	local res = InsertService:LoadAsset(file.id)
	local imp = res:FindFirstChildWhichIsA("Model") or res
	for _, d in imp:GetDescendants() do
		if d:IsA("PackageLink") then
			d:Destroy()
		end
		if d:IsA("BasePart") then
			d.PivotOffset = CFrame.new()
		end
	end
	local A, E, parts = {}, {}, {}
	for _, p in imp:GetDescendants() do
		local e = p:IsA("MeshPart") and file.meshes[p.Name]
		if e then
			table.insert(A, p.Position)
			table.insert(E, CENTER + Vector3.new(e[1], e[2], e[3]))
			table.insert(parts, p)
		end
	end
	local want = 0
	for _ in file.meshes do
		want += 1
	end
	assert(#parts == want, `asset {file.id}: expected {want} meshes, got {#parts}`)
	local ca, ce = Vector3.zero, Vector3.zero
	for i = 1, #A do
		ca += A[i]
		ce += E[i]
	end
	ca /= #A
	ce /= #A
	-- a GLB import comes in turned half a turn about y (every fit of these exports measured 180); a single mesh cannot
	-- show its own turn, so it takes that half turn
	local yaw = math.pi
	if #A > 1 then
		local sd, sc = 0, 0
		for i = 1, #A do
			local a, e = A[i] - ca, E[i] - ce
			sd += a.X * e.X + a.Z * e.Z
			sc += a.Z * e.X - a.X * e.Z
		end
		yaw = math.atan2(sc, sd)
	end
	imp:PivotTo(CFrame.new(ce) * CFrame.Angles(0, yaw, 0) * CFrame.new(-ca) * imp:GetPivot())
	local worst = 0
	for i, p in parts do
		worst = math.max(worst, (p.Position - E[i]).Magnitude)
	end
	assert(worst < 0.05, string.format("asset %d fit off: %.3f", file.id, worst))
	for _, p in parts do
		local old = model:FindFirstChild(p.Name, true)
		assert(old and old:IsA("MeshPart"), "no old " .. p.Name)
		local turn = math.deg(select(2, old.CFrame:ToObjectSpace(p.CFrame):ToAxisAngle()))
		assert(
			turn < 0.1,
			string.format("%s turned %.2f degrees against the old part", p.Name, turn)
		)
		p.TextureID = old.TextureID
		p.Material = old.Material
		p.Color = old.Color
		p.Transparency = old.Transparency
		p.Reflectance = old.Reflectance
		p.DoubleSided = old.DoubleSided
		p.CastShadow = old.CastShadow
		p.Anchored = true
		p.CanCollide = old.CanCollide
		p.CanQuery = old.CanQuery
		p.CanTouch = old.CanTouch
		p.CollisionGroup = old.CollisionGroup
		for k, v in old:GetAttributes() do
			p:SetAttribute(k, v)
		end
		for _, t in old:GetTags() do
			p:AddTag(t)
		end
		local kids = #old:GetChildren()
		local moved = (p.Position - old.Position).Magnitude
		p.Parent = old.Parent
		old:Destroy()
		table.insert(
			out,
			string.format(
				"%s: size %s, centre moved %.3f, picture %s, old part's children %d",
				p.Name,
				tostring(p.Size),
				moved,
				p.TextureID,
				kids
			)
		)
	end
	res:Destroy()
	table.insert(
		out,
		string.format("asset %d: turned %.1f, worst %.4f", file.id, math.deg(yaw), worst)
	)
end
local ribbon = model:FindFirstChild("Map_Meadow_WatermillFall", true)
if ribbon then
	ribbon:Destroy()
end
table.insert(out, "still ribbon removed: " .. tostring(ribbon ~= nil))
return table.concat(out, "\n")
