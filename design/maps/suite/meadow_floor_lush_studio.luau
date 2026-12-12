-- M4 (2026-12-11), the grass map's floor, his pick A: THE FULLER STANDS CUT. Run in EDIT (py work/map4s-1/ed.py <this file>),
-- then out/suite/meadow_r11_floor/floor_setup.luau (python meadow_floor.py studio ...: colours, Materials, Textures).
-- The upload (id in out/suite/meadow_r11_floor/upload_ids.json) holds three meshes of design/maps/suite/meadow_floor.py's cut:
--   Map_Meadow_Floor_Grass   the turf, cut once more round the stands: takes the old part's place, settings and Textures
--   Map_Meadow_Floor_Lush    NEW: the stands, flat; the old Floor_Grass's settings (floor_setup gives it its colour and Textures)
--   Map_Meadow_Floor_Tramp   unchanged, only for the fit (the grass ring alone looks the same at every turn): not kept
-- The import is placed by one rigid fit to the build's own centres and stops if it is off by 0.05 studs or turned against
-- the place's trampled piece. The old Floor_Grass goes to ServerStorage.HT_MapsArchive (the way back), never deleted.
-- Safe to run twice: a second run swaps the new meshes for themselves and archives nothing more.
local RunService = game:GetService("RunService")
local InsertService = game:GetService("InsertService")
local ServerStorage = game:GetService("ServerStorage")
assert(not RunService:IsRunning(), "playing")
local ASSET = 106103761970595
local model = ServerStorage.HT_Maps.Meadow
local CENTER = model:GetPivot().Position
-- the build's centres (out/suite/meadow_r11_floor/export_patch/meadow_floor_lush.json), arena-local, Roblox axes
local MESHES = {
	Map_Meadow_Floor_Grass = { 0.0, 0.0, 0.0 },
	Map_Meadow_Floor_Lush = { 11.643, 0.0, 1.365 },
	Map_Meadow_Floor_Tramp = { -3.837, 0.0, 6.286 },
}
local res = InsertService:LoadAsset(ASSET)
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
	local e = p:IsA("MeshPart") and MESHES[p.Name]
	if e then
		table.insert(A, p.Position)
		table.insert(E, CENTER + Vector3.new(e[1], e[2], e[3]))
		parts[p.Name] = p
	end
end
assert(#A == 3, "expected 3 meshes, got " .. #A)
local ca, ce = Vector3.zero, Vector3.zero
for i = 1, #A do
	ca += A[i]
	ce += E[i]
end
ca /= #A
ce /= #A
local sd, sc = 0, 0
for i = 1, #A do
	local a, e = A[i] - ca, E[i] - ce
	sd += a.X * e.X + a.Z * e.Z
	sc += a.Z * e.X - a.X * e.Z
end
local yaw = math.atan2(sc, sd)
imp:PivotTo(CFrame.new(ce) * CFrame.Angles(0, yaw, 0) * CFrame.new(-ca) * imp:GetPivot())
local worst = 0
for name, e in MESHES do
	worst =
		math.max(worst, (parts[name].Position - (CENTER + Vector3.new(e[1], e[2], e[3]))).Magnitude)
end
assert(worst < 0.05, string.format("the fit is off: %.3f", worst))
local out = { string.format("asset %d: turned %.1f, worst %.4f", ASSET, math.deg(yaw), worst) }
-- the proof of the turn: the import's trampled piece lies on the place's own
local trampOld = assert(model:FindFirstChild("Map_Meadow_Floor_Tramp", true), "no Floor_Tramp")
local trampNew = parts.Map_Meadow_Floor_Tramp
local off = (trampNew.Position - trampOld.Position).Magnitude
local turn = math.deg(select(2, trampOld.CFrame:ToObjectSpace(trampNew.CFrame):ToAxisAngle()))
assert(
	off < 0.05 and turn < 0.1,
	string.format("the trampled piece: off %.3f, turned %.2f", off, turn)
)
assert((trampNew.Size - trampOld.Size).Magnitude < 0.05, "the trampled piece's size differs")
table.insert(out, string.format("Floor_Tramp check: off %.4f, turned %.3f", off, turn))

local old = assert(model:FindFirstChild("Map_Meadow_Floor_Grass", true), "no Floor_Grass")
local function like(p, src)
	p.TextureID = ""
	p.Material = src.Material
	p.Color = src.Color
	p.Transparency = src.Transparency
	p.Reflectance = src.Reflectance
	p.DoubleSided = src.DoubleSided
	p.CastShadow = src.CastShadow
	p.Anchored = true
	p.CanCollide = src.CanCollide
	p.CanQuery = src.CanQuery
	p.CanTouch = src.CanTouch
	p.CollisionGroup = src.CollisionGroup
	for k, v in src:GetAttributes() do
		p:SetAttribute(k, v)
	end
	for _, t in src:GetTags() do
		p:AddTag(t)
	end
end
-- the stands: new (or the last run's, replaced)
local lush = parts.Map_Meadow_Floor_Lush
like(lush, old)
local lushOld = model:FindFirstChild("Map_Meadow_Floor_Lush", true)
if lushOld then
	lushOld:Destroy()
end
lush.Parent = old.Parent
table.insert(
	out,
	string.format(
		"Floor_Lush: size %s, was there %s",
		tostring(lush.Size),
		tostring(lushOld ~= nil)
	)
)
-- the turf
local grass = parts.Map_Meadow_Floor_Grass
local gTurn = math.deg(select(2, old.CFrame:ToObjectSpace(grass.CFrame):ToAxisAngle()))
assert(
	gTurn < 0.1 and (grass.Position - old.Position).Magnitude < 0.05,
	string.format("Floor_Grass turned %.2f", gTurn)
)
assert((grass.Size - old.Size).Magnitude < 0.05, "Floor_Grass's size differs")
like(grass, old)
for _, ch in old:GetChildren() do
	ch:Clone().Parent = grass
end
local same = old.MeshId == grass.MeshId
grass.Parent = old.Parent
if same then
	old:Destroy()
else
	local arch = ServerStorage:FindFirstChild("HT_MapsArchive") or Instance.new("Folder")
	arch.Name = "HT_MapsArchive"
	arch.Parent = ServerStorage
	local f = Instance.new("Folder")
	f.Name = "Meadow_floor_before_lush_" .. os.date("%Y%m%d%H%M")
	f.Parent = arch
	old.Parent = f
	table.insert(
		out,
		"way back: HT_MapsArchive." .. f.Name .. " (the old Floor_Grass, mesh " .. old.MeshId .. ")"
	)
end
table.insert(
	out,
	string.format(
		"Floor_Grass: mesh %s, children %d, the same mesh as before %s",
		grass.MeshId,
		#grass:GetChildren(),
		tostring(same)
	)
)
res:Destroy()
return table.concat(out, "\n")
