"""THE ART PASS INTO THE PLACE, a patch at a time (artpass-2, 2026-11-30): swaps ONLY the meshes a piece changed, so the
rest of ServerStorage.HT_Maps.<Map> stays exactly as it is.

    python studio_art.py <Map> <build folder under out/suite> <patch name> [<patch name> ...] [--backup=<name>]
        e.g.  python studio_art.py Meadow meadow_r7_art meadow_art_mill meadow_art_pond
        -> out/suite/<build>/studio_art_<patch>.luau, one per patch (art_patch_export.py made <patch>.glb and .json)

Each script, in Studio, in EDIT, with the upload's id in ASSET:
  1. checks the map is where its build says (two meshes this pass never touches, on their centres) and copies the
     map to ServerStorage.HT_MapsArchive.<Map>_before_<patch>_<time> (the old meshes stay there until the owner has
     seen the new ones: the map may be in the rotation). ONE backup a piece: a piece's second patch is given the
     first one's copy with --backup=<its name in HT_MapsArchive> and makes none;
  2. loads the upload, turns and moves it onto the patch's centres (studio_map.py's fit), refuses over 0.05 studs;
  3. puts each mesh in by name. A mesh that REPLACES one takes the old part's settings (anchored, collisions, shadow,
     material, colour, transparency, attributes, tags, and any child the old part carried), so what was tuned in the
     place is kept; a NEW mesh (LIKE below) takes them from the part named there, then its own colour;
  4. removes the import and returns a report (JSON).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.abspath(os.path.join(HERE, "..", "out", "suite"))
MAP, BUILD = sys.argv[1], sys.argv[2]
PATCHES = [a for a in sys.argv[3:] if not a.startswith("--")]
BACKUP = next((a.split("=", 1)[1] for a in sys.argv[3:] if a.startswith("--backup=")), "")
# meshes whose centres prove the map is where its build says: each script uses the first two its own patch leaves alone
PROBES = {"Meadow": {"Map_Meadow_Crag_Deep": (4.01, -136.967, 0.279), "Map_Meadow_Crag_Rock_1": (0.087, -31.809, 0.51),  # artpass-3's slabs (meadow_art_rim.json)
                     "Map_Meadow_Core_Stone": (0.0, -75.15, 0.0), "Map_Meadow_Pond_Reeds": (-2.14, 2.551, -1.95)},
          # artpass-5: the arena's own rim (quarry_game/manifest.json; read the same in the live template 2026-11-30)
          "Quarry": {"Map_Quarry_Rim_Rock": (-0.637, -89.397, 3.722), "Map_Quarry_Rim_Deep": (0.0, -140.227, 0.0)},
          # artpass-8: the arena's own rim (harbour_game/manifest.json)
          "Harbour": {"Map_Harbour_Rim_Deep_Arena": (0.0, -128.716, 0.0), "Map_Harbour_Rim_Granite_Arena": (3.61, -84.766, -1.736)}}[MAP]
out = os.path.join(SUITE, BUILD)
land = json.load(open(os.path.join(out, "landmarks.json"), encoding="utf-8"))
bands = land.get("pond", {}).get("water", {}).get("bands", {})
# new meshes: (the part whose settings they take, their own flat colour)
LIKE = {name: (land["pond"]["water"]["mesh"], rgb) for name, rgb in bands.items()}
# artpass-5: the low-graphics mast is a NEW mesh beside the backdrop: the backdrop boom's settings, no colour of its own
LIKE["Map_Quarry_Backdrop_Mast"] = ("Map_Quarry_Backdrop_Boom", None)
FLAT = set(bands) | ({land["pond"]["water"]["mesh"]} if "pond" in land else set())  # flat colour, no texture
# artpass-7: Map 1's CUT FLOOR (meadow_floor.py): two NEW flat meshes beside the four it replaces; every one is a flat
# colour (its colours, Materials and Textures are set afterwards by meadow_floor.py's floor_setup.luau)
if MAP == "Meadow":
    LIKE["Map_Meadow_Floor_Tramp"] = ("Map_Meadow_Floor_Grass", None)
    LIKE["Map_Meadow_Floor_Lip"] = ("Map_Meadow_Floor_Dirt", None)
    LIKE["Map_Meadow_Floor_Lush"] = ("Map_Meadow_Floor_Grass", None)  # M4: the fuller stands, cut (meadow_floor.py)
    FLAT |= {"Map_Meadow_Floor_" + n for n in ("Grass", "Tramp", "Dirt", "Lip", "Lush", "PondShore", "PondBed")}
# artpass-8: Map 3's CUT FLOOR (harbour_floor_cut.py): Floor_Snow and Floor_Trod are replaced, four are NEW; every one
# is a flat colour (colours, Materials and Textures come afterwards from harbour_floor_cut.py's floor_setup.luau, which
# also takes out the old Floor_Stream, Floor_Patch and Floor_Edge)
if MAP == "Harbour":
    LIKE["Map_Harbour_Floor_Packed"] = ("Map_Harbour_Floor_Trod", None)
    LIKE["Map_Harbour_Floor_Lip"] = ("Map_Harbour_Floor_Trod", None)
    LIKE["Map_Harbour_Floor_Frost"] = ("Map_Harbour_Floor_Snow", None)
    LIKE["Map_Harbour_Floor_Ice"] = ("Map_Harbour_Floor_Stream", None)
    FLAT |= {"Map_Harbour_Floor_" + n for n in ("Snow", "Trod", "Packed", "Lip", "Frost", "Ice")}

for patch in PATCHES:
    info = json.load(open(os.path.join(out, "export_patch", patch + ".json"), encoding="utf-8"))["meshes"]
    cents = ",".join('["%s"]={%.3f,%.3f,%.3f}' % (n, v["x"], v["y"], v["z"]) for n, v in info.items())
    probes = [(n, p) for n, p in PROBES.items() if n not in info][:2]
    assert len(probes) == 2, "no two untouched meshes left to probe by"
    probe = ",".join('["%s"]={%g,%g,%g}' % (n, *p) for n, p in probes)
    like = ",".join(('["%s"]={like="%s",colour={%d,%d,%d}}' % (n, l, *rgb)) if rgb else ('["%s"]={like="%s"}' % (n, l)) for n, (l, rgb) in LIKE.items() if n in info)
    flat = ",".join('["%s"]=true' % n for n in sorted(FLAT) if n in info)
    lua = f'''-- GENERATED by design/maps/suite/studio_art.py ({MAP}, {BUILD}, {patch}): the art pass's patch into
-- ServerStorage.HT_Maps.{MAP}. Run in EDIT with the upload's id. Only these {len(info)} meshes change.
local ASSET = 0 -- the upload's id (asked first)
local BACKUP = "{BACKUP}" -- a copy this piece already made in HT_MapsArchive ("" = make one)
assert(ASSET ~= 0, "upload first")
assert(not game:GetService("RunService"):IsRunning(), "playing")
local SS = game:GetService("ServerStorage")
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")
local model = SS.HT_Maps:FindFirstChild("{MAP}")
assert(model, "no ServerStorage.HT_Maps.{MAP}")
local CENTER = model:GetPivot().Position
local C = {{{cents}}}
local PROBE = {{{probe}}}
local LIKE = {{{like}}}
local FLAT = {{{flat}}}
local report = {{}}
for name, e in PROBE do
	local p = model:FindFirstChild(name)
	assert(p, "missing " .. name)
	local off = (p.Position - (CENTER + Vector3.new(e[1], e[2], e[3]))).Magnitude
	assert(off < 0.05, string.format("%s is %.3f off its build centre: the map moved?", name, off))
end
local res = game:GetService("InsertService"):LoadAsset(ASSET)
local imp = res:FindFirstChildWhichIsA("Model") or res
for _, d in imp:GetDescendants() do
	if d:IsA("PackageLink") then d:Destroy() end
	if d:IsA("BasePart") then d.PivotOffset = CFrame.new() end
end
local A, E = {{}}, {{}}
for _, p in imp:GetDescendants() do
	if p:IsA("MeshPart") and C[p.Name] then
		local e = C[p.Name]
		table.insert(A, p.Position); table.insert(E, CENTER + Vector3.new(e[1], e[2], e[3]))
	end
end
local n = #A
if n ~= {len(info)} then res:Destroy(); error("expected {len(info)} meshes, got " .. n) end
local ca, ce = Vector3.zero, Vector3.zero
for i = 1, n do ca += A[i]; ce += E[i] end
ca /= n; ce /= n
local sd, sc = 0, 0
for i = 1, n do
	local a, e = A[i] - ca, E[i] - ce
	sd += a.X * e.X + a.Z * e.Z; sc += a.Z * e.X - a.X * e.Z
end
local yaw = if n > 1 then math.atan2(sc, sd) else math.pi
imp:PivotTo(CFrame.new(ce) * CFrame.Angles(0, yaw, 0) * CFrame.new(-ca) * imp:GetPivot())
local worst = 0
for _, p in imp:GetDescendants() do
	if p:IsA("MeshPart") and C[p.Name] then
		local e = C[p.Name]
		worst = math.max(worst, (p.Position - (CENTER + Vector3.new(e[1], e[2], e[3]))).Magnitude)
	end
end
report.fit = string.format("%d matched, turned %.2f, worst %.4f", n, math.deg(yaw), worst)
if worst >= 0.05 then res:Destroy(); error("the import does not sit on its centres: " .. report.fit) end
local archive = SS:FindFirstChild("HT_MapsArchive") or Instance.new("Folder")
archive.Name = "HT_MapsArchive"; archive.Parent = SS
local backup = if BACKUP ~= "" then archive:FindFirstChild(BACKUP) else nil
if BACKUP ~= "" then
	assert(backup, "no HT_MapsArchive." .. BACKUP)
else
	backup = model:Clone()
	backup.Name = "{MAP}_before_{patch}_" .. os.date("!%Y%m%d%H%M")
	backup.Parent = archive
end
report.backup = backup.Name
local function settings(p, from)
	p.Anchored = from.Anchored; p.CanCollide = from.CanCollide; p.CanQuery = from.CanQuery; p.CanTouch = from.CanTouch
	p.CastShadow = from.CastShadow; p.Material = from.Material; p.Color = from.Color
	p.Transparency = from.Transparency; p.Reflectance = from.Reflectance
	p.CollisionGroup = from.CollisionGroup
	for k, v in from:GetAttributes() do p:SetAttribute(k, v) end
	for _, t in CS:GetTags(from) do CS:AddTag(p, t) end
end
local swapped, added = {{}}, {{}}
local parts = {{}}
for _, p in imp:GetDescendants() do
	if p:IsA("MeshPart") and C[p.Name] then table.insert(parts, p) end
end
local olds = {{}}
for _, p in parts do olds[p.Name] = model:FindFirstChild(p.Name) end
for _, p in parts do
	local old = olds[p.Name]
	local like = LIKE[p.Name]
	local from = old or (like and (olds[like.like] or model:FindFirstChild(like.like)))
	assert(from, "nothing to take " .. p.Name .. "'s settings from")
	settings(p, from)
	if FLAT[p.Name] then p.TextureID = "" end
	if old then
		for _, ch in old:GetChildren() do ch.Parent = p end
		table.insert(swapped, p.Name)
	else
		if like.colour then p.Color = Color3.fromRGB(like.colour[1], like.colour[2], like.colour[3]) end
		table.insert(added, p.Name)
	end
	p.Parent = model
end
for _, old in olds do old:Destroy() end
res:Destroy()
report.swapped, report.added = swapped, added
return Http:JSONEncode(report)
'''
    path = os.path.join(out, f"studio_art_{patch}.luau")
    open(path, "w", encoding="utf-8", newline="\n").write(lua)
    print("WROTE", path, len(info), "meshes")
