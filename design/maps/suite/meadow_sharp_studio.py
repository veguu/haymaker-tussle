"""THE GRASS MAP's SHARP ISLANDS INTO THE PLACE (M4, 2026-12-11): writes the Luau that swaps ServerStorage.HT_Maps.Meadow's islands for
meadow_sharp_game.py's, from its build (out/suite/meadow_sharp) and upload_ids.json. quarry_sharp_studio.py's way.

    python meadow_sharp_studio.py      # -> out/suite/meadow_sharp/studio_imports.luau, studio_swap.luau, studio_check.luau,
                                       #    out/suite/meadow_sharp_falls/landmarks.json (the mill's fall at its new place)

Run in EDIT from disk (py work/map4s-1/ed.py <file>): check (read only), imports, swap, check again. Then the fall
(python studio_falls.py meadow_sharp_falls Meadow -> out/suite/meadow_sharp_falls/studio_falls.luau, run it too: it replaces
HT_Waterfalls only).

WHAT STAYS where it is: the fighting floor (Floor_*, FloorFlowers_*, Lip_Grass, Soil_Earth, the arena's Pond_*), HT_Collision, the
attributes, the floor's life (butterflies, bees, vines, puffs, petals, the swallows and gulls).
WHAT STAYS AS IT IS BUT MOVES with its island (meadow_places.STEP, arena-local x and z):
  * the mill (Map_Meadow_Windmill_*, Map_Meadow_WindmillSails_*, Map_Meadow_Backdrop_Sails: its approved art-pass meshes): about its
    old foot (-400, -850), turned 6.8 degrees (meadow.py turns the mill to face the arena from its new place), to its new foot;
  * the catch island under the mill's fall (the 12 meshes named *_CatchMill) and the fall's still copy for graphics 1
    (Map_Meadow_Backdrop_Falls): the mill island's step. They keep their OLD paint (not in meadow.py; meadow_catch's build);
  * Map_Meadow_Path_Soil (the village's path): the village's step;
  * HT_Life: the 14 cows and sheep (the pasture's and the hamlet's step), Static.Life_Stream (the mill's), the 38 chimney smokes
    (attachments Smoke_<n> on HT_Life.Fx: each its own island's step, told by the island's outline), the two balloons to new spots
    above the two groves (their old spots are inside the mill's island and the village now).
WHAT GOES: the old rock under the arena (Crag_*, Core_Stone: the new Crag meshes carry the sharp paint), every old island, tree,
hedge, crop, house, farm and village mesh, and the four low-graphics island copies (Map_Meadow_Backdrop_1..4: the new meshes carry
anchor triangles and draw at graphics 1 themselves; the mill's tower has its own new copy, Map_Meadow_Backdrop_Mill).
HT_Dressing is laid again from the --next build's placements.json (81 pieces; each a copy of a piece of the same kind already in
the map, studio_map.py's seating): the trees and flowers do NOT all take a plain step (the build scatters some again).
The swap first puts a copy of the whole map into ServerStorage.HT_MapsArchive ("Meadow_before_sharp_<time>"). It runs once
(attribute HT_SharpIsles): a second run only lays the pictures and settings again.
The scripts' side (Config/MapEnvironments meadow: the sails' hub and axis, the second gull flock) is its own step.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.normpath(os.path.join(HERE, "..", "out", "suite"))
G = os.path.join(S, "meadow_sharp")
N1 = os.path.join(S, "meadow_n1_dry")

_argv = sys.argv
sys.argv = [_argv[0]]  # meadow_places reads argv when it is run: hide ours round the import
import meadow_places as MP  # noqa: E402

sys.argv = _argv
OLD_FOOT = (-400.0, -850.0)  # the mill's foot today (meadow.py MILL = the Mill island's middle)
OLD_HUB = (-375.39, 292.69, -797.7)  # Config/MapEnvironments meadow spinners, today
OLD_AXIS = (0.4258, 0.9048)
OLD_FALL = {"kind": "edge", "top": [-350.77, 70.93, -758.47], "out": [0.4198, 0.9076], "length": 150.0, "width": 12.0, "stream": None,
            "island": "Mill", "catch": -49.07}  # out/suite/meadow_catch/landmarks.json
# the balloons' new starts (arena-local; they drift round a loop 120 studs across): above the two groves, clear of the kites, the
# stones, the maypole and the sails by 100 studs and more
BALLOONS = {"Balloon_1": (490.0, 150.0, -300.0), "Balloon_2": (-498.0, 200.0, -278.0)}
# each chimney smoke's island (the old outline that holds it: work/m4/read_map7.luau + meadow_places.outline, 2026-12-11) and where
# it is today, so the swap can refuse a place that has changed
SMOKE_TODAY = os.path.join(HERE, "..", "..", "..", "work", "m4", "fx_today.txt")


def num(v):
    s = f"{v:.5f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def turn(th, x, z):
    """Roblox's CFrame.Angles(0, th, 0) on (x, z)."""
    c, s = math.cos(th), math.sin(th)
    return x * c + z * s, -x * s + z * c


def mill_move():
    marks = json.load(open(os.path.join(N1, "landmarks.json")))["windmill"]
    bx, bz = marks["axis"][0], marks["axis"][2]
    ax, az = OLD_AXIS
    th = math.atan2(bx * az - bz * ax, bx * ax + bz * az)
    dx, dz = MP.STEP["Mill"]
    foot = (OLD_FOOT[0] + dx, OLD_FOOT[1] + dz)
    hx, hz = turn(th, OLD_HUB[0] - OLD_FOOT[0], OLD_HUB[2] - OLD_FOOT[1])
    hub = (foot[0] + hx, OLD_HUB[1], foot[1] + hz)
    axis = turn(th, ax, az)
    assert math.hypot(hub[0] - marks["hub"][0], hub[2] - marks["hub"][2]) < 1.0, (hub, marks["hub"])  # the build's own hub
    assert math.hypot(axis[0] - bx, axis[1] - bz) < 0.002, (axis, bx, bz)
    return th, foot, hub, axis


def main():
    ids = json.load(open(os.path.join(G, "upload_ids.json")))
    man = json.load(open(os.path.join(G, "manifest.json")))
    tex = json.load(open(os.path.join(G, "textures.json")))
    place = json.load(open(os.path.join(N1, "placements.json")))
    assert not ids["pending"] and len(man["files"]) == 3 and len(man["meshes"]) == 99 and set(tex) == set(man["meshes"])
    assert all(n.startswith("Map_Meadow_") for n in man["meshes"]) and len(place) == 81
    th, foot, hub, axis = mill_move()
    P = len("Map_Meadow_")
    rows = ",\n".join('\t["%s"] = { %s, %s, %s, "%s" }' % (n[P:], num(m["x"]), num(m["y"]), num(m["z"]), tex[n]) for n, m in sorted(man["meshes"].items()))
    sheets = ",\n".join('\t["%s"] = "rbxassetid://%s"' % (k[6:], v) for k, v in sorted(ids.items()) if k.startswith("sheet_"))
    assert set(tex.values()) <= {k[6:] for k in ids if k.startswith("sheet_")}, set(tex.values())
    steps = ",\n".join('\t%s = { %s, %s }' % (k, num(v[0]), num(v[1])) for k, v in sorted(MP.STEP.items()))
    polys = {i[0]: MP.outline(i[0], i[1], i[2], i[3], i[4]) for i in MP.ISLANDS}
    smoke = []
    for line in open(SMOKE_TODAY):
        q = line.split()
        if len(q) == 4 and q[0].startswith(("Smoke_", "Mist_")):
            x, y, z = float(q[1]), float(q[2]), float(q[3])
            isl = [n for n, poly in polys.items() if MP.inside((x, z), poly)]
            assert len(isl) == 1, (q[0], isl)
            smoke.append('\t%s = { "%s", %s, %s, %s }' % (q[0], isl[0], num(x), num(y), num(z)))
    assert len(smoke) == 38, len(smoke)
    dress = ",\n".join('\t{ "%s", %s, %s, %s, %s, %s }' % (p["asset"], num(p["x"]), num(p["y"]), num(p["z"]), num(p["yaw"]), num(p["scale"])) for p in place)
    balloons = ",\n".join("\t%s = Vector3.new(%s, %s, %s)" % (k, *(num(c) for c in v)) for k, v in sorted(BALLOONS.items()))
    # the fall, for studio_falls.py
    fall = dict(OLD_FALL, top=[round(OLD_FALL["top"][0] + MP.STEP["Mill"][0], 2), OLD_FALL["top"][1], round(OLD_FALL["top"][2] + MP.STEP["Mill"][1], 2)])
    FO = os.path.join(S, "meadow_sharp_falls")
    os.makedirs(FO, exist_ok=True)
    json.dump({"falls": [fall]}, open(os.path.join(FO, "landmarks.json"), "w", newline="\n"), indent=1)
    head = '''-- GENERATED by design/maps/suite/meadow_sharp_studio.py: do not edit by hand. Run in EDIT.
assert(not game:GetService("RunService"):IsRunning(), "playing")
local SS = game:GetService("ServerStorage")
'''
    open(os.path.join(G, "studio_imports.luau"), "w", newline="\n").write(head + '''local out = {}
for name, id in { MeadowSharpImport_1 = @M1@, MeadowSharpImport_2 = @M2@, MeadowSharpImport_3 = @M3@ } do
	local old = SS:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	local res = game:GetService("InsertService"):LoadAsset(id)
	res.Name = name
	local n = 0
	for _, d in res:GetDescendants() do
		if d:IsA("MeshPart") then
			n += 1
		end
	end
	res.Parent = SS
	table.insert(out, name .. " " .. n .. " meshes")
	task.wait()
end
table.sort(out)
return table.concat(out, " ; ")
'''.replace("@M1@", ids["meadow_1"]).replace("@M2@", ids["meadow_2"]).replace("@M3@", ids["meadow_3"]))
    tables = '''local MAP = SS.HT_Maps.Meadow
local CENTER = MAP:GetPivot().Position
assert((CENTER - Vector3.new(3000, 100, 0)).Magnitude < 0.01, "the grass map is not where its build says")
-- mesh (its name after Map_Meadow_): its centre (arena-local) and its picture
local C = {
@ROWS@,
}
local SHEET = {
@SHEETS@,
}
-- each island's step (arena-local x, z)
local STEP = {
@STEPS@,
}
local function bare(n)
	return (string.gsub(n, "%.%d%d%d$", ""))
end
local AT = CFrame.new(CENTER)
local function shift(name)
	local s = assert(STEP[name], "no island " .. name)
	return CFrame.new(s[1], 0, s[2])
end
-- the mill's move, arena-local: about its old foot, turned, to its new foot
local MILL = CFrame.new(@NEWFOOT@) * CFrame.Angles(0, @TURN@, 0) * CFrame.new(@OLDFOOT@):Inverse()
local OLD_HUB, NEW_HUB = Vector3.new(@OLDHUB@), Vector3.new(@NEWHUB@)
assert(((MILL * OLD_HUB) - NEW_HUB).Magnitude < 0.05, "the mill's turn goes the wrong way")
local function kind(p)
	local n = p.Name
	if string.find(n, "CatchMill", 1, true) or n == "Map_Meadow_Backdrop_Falls" then
		return "catch"
	elseif string.find(n, "^Map_Meadow_Windmill") or n == "Map_Meadow_Backdrop_Sails" then
		return "mill"
	elseif n == "Map_Meadow_Path_Soil" then
		return "path"
	elseif string.find(n, "^Map_Meadow_Floor") or n == "Map_Meadow_Lip_Grass" or n == "Map_Meadow_Soil_Earth" or string.find(n, "^Map_Meadow_Pond_") then
		return "floor"
	end
	return "old"
end
'''
    tables = (tables.replace("@ROWS@", rows).replace("@SHEETS@", sheets).replace("@STEPS@", steps)
              .replace("@NEWFOOT@", "%s, 0, %s" % (num(foot[0]), num(foot[1]))).replace("@OLDFOOT@", "%s, 0, %s" % (num(OLD_FOOT[0]), num(OLD_FOOT[1])))
              .replace("@TURN@", "%.7f" % th).replace("@OLDHUB@", ", ".join(num(v) for v in OLD_HUB)).replace("@NEWHUB@", ", ".join(num(v) for v in hub)))
    assert "@" not in tables.replace("rbxassetid", ""), "a placeholder is left"
    swap = head + tables + '''-- each chimney smoke: its island, and where it is today
local SMOKE = {
@SMOKE@,
}
-- the kit's pieces at the new build's places: kind, x, y, z, yaw, scale
local P = {
@DRESS@,
}
local BALLOON = {
@BALLOONS@,
}
local report = { made = 0, removed = 0, floor = 0, mill = 0, catch = 0, path = 0, life = {}, missing = {} }
if not MAP:GetAttribute("HT_SharpIsles") then
	-- EVERYTHING IS CHECKED BEFORE ANYTHING IN THE MAP IS TOUCHED
	local imports = {}
	for i = 1, 3 do
		table.insert(imports, (assert(SS:FindFirstChild("MeadowSharpImport_" .. i), "run studio_imports.luau first")))
	end
	local found, seen = 0, {}
	for _, imp in imports do
		local A, E = {}, {}
		for _, d in imp:GetDescendants() do
			if d:IsA("PackageLink") then
				d:Destroy()
			end
		end
		for _, p in imp:GetDescendants() do
			if p:IsA("BasePart") then
				p.Name = bare(p.Name)
				p.PivotOffset = CFrame.identity
				local k = string.sub(p.Name, 12)
				local e = assert(C[k], "not in the build: " .. p.Name)
				assert(not seen[k], "twice: " .. p.Name)
				seen[k] = true
				table.insert(A, p.Position)
				table.insert(E, CENTER + Vector3.new(e[1], e[2], e[3]))
				found += 1
			end
		end
		local ca, ce = Vector3.zero, Vector3.zero
		for i = 1, #A do
			ca += A[i]
			ce += E[i]
		end
		ca /= #A
		ce /= #E
		local sd, sc = 0, 0
		for i = 1, #A do
			local a, e = A[i] - ca, E[i] - ce
			sd += a.X * e.X + a.Z * e.Z
			sc += a.Z * e.X - a.X * e.Z
		end
		imp:PivotTo(CFrame.new(ce) * CFrame.Angles(0, math.atan2(sc, sd), 0) * CFrame.new(-ca) * imp:GetPivot())
		local worst = 0
		for _, p in imp:GetDescendants() do
			if p:IsA("BasePart") then
				local e = C[string.sub(p.Name, 12)]
				worst = math.max(worst, (p.Position - (CENTER + Vector3.new(e[1], e[2], e[3]))).Magnitude)
			end
		end
		assert(worst < 0.05, imp.Name .. " does not fit: " .. worst)
		report[imp.Name] = ("turned %.1f, worst %.4f"):format(math.deg(math.atan2(sc, sd)), worst)
	end
	local all = 0
	for _ in C do
		all += 1
	end
	assert(found == all, ("%d meshes of %d"):format(found, all))
	-- the place's own pieces
	local sets = { floor = {}, mill = {}, catch = {}, path = {}, old = {} }
	for _, p in MAP:GetChildren() do
		if p:IsA("MeshPart") then
			table.insert(sets[kind(p)], p)
		end
	end
	assert(#sets.floor == 21, "floor meshes: " .. #sets.floor)
	assert(#sets.mill == 10, "mill meshes: " .. #sets.mill)
	assert(#sets.catch == 13, "catch island meshes: " .. #sets.catch)
	assert(#sets.path == 1, "path meshes: " .. #sets.path)
	assert(#sets.old == 121, "old island meshes: " .. #sets.old)
	for _, p in sets.old do
		assert(not C[string.sub(p.Name, 12)], "an old mesh has a new mesh's name: " .. p.Name)
	end
	-- the life that stands on moved islands
	local life = MAP.HT_Life
	local moves = {}
	local animals = 0
	for _, f in life.Animals:GetChildren() do
		local isl = if string.find(f.Name, "^Cow_Hamlet_") then "Hamlet" elseif string.find(f.Name, "^Cow_%d") or string.find(f.Name, "^Sheep_%d") then "Pasture" else nil
		assert(isl, "an animal without its island: " .. f.Name)
		for _, p in f:GetDescendants() do
			if p:IsA("BasePart") then
				table.insert(moves, { p = p, step = shift(isl) })
			end
		end
		animals += 1
	end
	assert(animals == 14, "animals: " .. animals)
	local stream = assert(life.Static:FindFirstChild("Life_Stream"), "no stream")
	table.insert(moves, { p = stream, step = shift("Mill") })
	local fx = life.Fx
	local smokes = {}
	for _, a in fx:GetChildren() do
		if a:IsA("Attachment") and (string.find(a.Name, "^Smoke_") or string.find(a.Name, "^Mist_")) then
			local e = assert(SMOKE[a.Name], "a chimney the build does not know: " .. a.Name)
			local v = AT:PointToObjectSpace(a.WorldPosition)
			assert((v - Vector3.new(e[2], e[3], e[4])).Magnitude < 0.5, a.Name .. " is not where it was read")
			table.insert(smokes, { a = a, step = STEP[e[1]] })
		end
	end
	assert(#smokes == 38, "chimney smokes: " .. #smokes)
	local balloons = {}
	for name, at in BALLOON do
		balloons[name] = assert(life.Balloons:FindFirstChild(name), "no " .. name)
	end
	-- the kit's pieces: one of each kind already in the map to copy from
	local dressing = MAP.HT_Dressing
	local source = {}
	for _, m in dressing:GetChildren() do
		local a = string.match(m.Name, "^(.-)_%d%d%d$")
		if a and not source[a] then
			source[a] = m
		end
	end
	for _, r in P do
		assert(source[r[1]], "no piece of this kind in the map: " .. r[1])
	end
	-- THE COPY TO GO BACK TO
	local arch = SS:FindFirstChild("HT_MapsArchive") or Instance.new("Folder")
	arch.Name = "HT_MapsArchive"
	arch.Parent = SS
	local copy = MAP:Clone()
	copy.Name = "Meadow_before_sharp_" .. os.date("!%Y%m%d%H%M")
	copy.Parent = arch
	report.copy = copy.Name
	task.wait()
	-- out: the old rock under the arena, the islands and all on them, the four low copies
	for _, p in sets.old do
		p:Destroy()
		report.removed += 1
	end
	-- the mill, as it is, to its new place; the catch island and the fall's still copy; the village's path
	for _, p in sets.mill do
		p.CFrame = AT * MILL * AT:Inverse() * p.CFrame
		report.mill += 1
	end
	for _, p in sets.catch do
		p.CFrame = AT * shift("Mill") * AT:Inverse() * p.CFrame
		report.catch += 1
	end
	for _, p in sets.path do
		p.CFrame = AT * shift("Village") * AT:Inverse() * p.CFrame
		report.path += 1
	end
	report.floor = #sets.floor
	-- in: the new meshes
	for _, imp in imports do
		for _, p in imp:GetDescendants() do
			if p:IsA("MeshPart") then
				p.Parent = MAP
				report.made += 1
				if report.made % 30 == 0 then
					task.wait()
				end
			end
		end
		imp:Destroy()
	end
	-- the life, each piece by its island's step
	for _, e in moves do
		e.p.CFrame = AT * e.step * AT:Inverse() * e.p.CFrame
	end
	report.life.animals = animals
	report.life.stream = 1
	for _, e in smokes do
		e.a.WorldPosition += Vector3.new(e.step[1], 0, e.step[2])
	end
	report.life.smokes = #smokes
	for name, at in BALLOON do
		local b = balloons[name]
		b.CFrame = b.CFrame.Rotation + (CENTER + at)
	end
	report.life.balloons = 2
	-- the trees, bushes and flowers at the new build's places (studio_map.py's seating)
	local folder = Instance.new("Folder")
	folder.Name = "HT_Dressing"
	for i, r in P do
		local m = source[r[1]]:Clone()
		m.Name = string.format("%s_%03d", r[1], i)
		m:ScaleTo(r[6])
		m:PivotTo(CFrame.new(CENTER + Vector3.new(r[2], r[3], r[4])) * CFrame.Angles(0, r[5], 0))
		local box, size = m:GetBoundingBox()
		local bottom = box.Position.Y - size.Y / 2
		m:PivotTo(m:GetPivot() + Vector3.new(0, CENTER.Y + r[3] - 0.15 * r[6] - bottom, 0))
		m.Parent = folder
		if i % 30 == 0 then
			task.wait()
		end
	end
	report.dressing = ("%d pieces (were %d)"):format(#folder:GetChildren(), #dressing:GetChildren())
	dressing:Destroy()
	folder.Parent = MAP
	MAP:SetAttribute("HT_SharpIsles", true)
	MAP:SetAttribute("Source", "design/maps/out/suite/meadow_sharp (design/maps/suite/meadow.py --next, meadow_tex.py, meadow_sharp_game.py, meadow_sharp_studio.py); the floor, pond and mill: as before")
end
-- the settings and pictures (laid again on every run)
local painted = 0
for n, e in C do
	local p = MAP:FindFirstChild("Map_Meadow_" .. n)
	if not p then
		table.insert(report.missing, n)
		continue
	end
	local far = string.find(n, "_Far", 1, true) ~= nil
	local low = string.find(n, "^Backdrop_") ~= nil
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.RenderFidelity = Enum.RenderFidelity.Precise
	p.CollisionFidelity = Enum.CollisionFidelity.Box
	p.CastShadow = not far and not low -- as he saw it in the play test (preview_m.py); the mill's low copy sits inside the mill
	p:SetAttribute("HT_Far", if string.find(n, "^Crag_") then nil else true)
	p:SetAttribute("HT_Backdrop", if low then true else nil)
	p.TextureID = assert(SHEET[e[4]], "no picture " .. e[4])
	p.Material = Enum.Material.Plastic
	p.Color = Color3.new(1, 1, 1)
	painted += 1
	if painted % 30 == 0 then
		task.wait()
	end
end
report.painted = painted
return game:GetService("HttpService"):JSONEncode(report)
'''
    swap = swap.replace("@SMOKE@", ",\n".join(smoke)).replace("@DRESS@", dress).replace("@BALLOONS@", balloons)
    assert "@" not in swap.replace("rbxassetid", ""), "a placeholder is left"
    open(os.path.join(G, "studio_swap.luau"), "w", newline="\n").write(swap)
    check = head + tables + '''-- READ ONLY: what the swap would find, or what it left
local n = { floor = 0, mill = 0, catch = 0, path = 0, old = 0, new = 0 }
local shadow, names = 0, {}
for _, p in MAP:GetChildren() do
	if p:IsA("MeshPart") then
		if C[string.sub(p.Name, 12)] and p.RenderFidelity == Enum.RenderFidelity.Precise and p.TextureID ~= "" then
			n.new += 1
			shadow += if p.CastShadow then 1 else 0
		else
			local k = kind(p)
			n[k] += 1
			if k == "old" and #names < 6 then
				table.insert(names, p.Name)
			end
		end
	end
end
local function loc(v)
	v = AT:PointToObjectSpace(v)
	return ("%.1f, %.1f, %.1f"):format(v.X, v.Y, v.Z)
end
local life = MAP.HT_Life
local function at(name)
	local p = MAP:FindFirstChild(name)
	return if p then loc(p.Position) else "?"
end
local imp = {}
for _, c in SS:GetChildren() do
	if string.find(c.Name, "^MeadowSharpImport_") then
		table.insert(imp, c.Name)
	end
end
local wf = MAP:FindFirstChild("HT_Waterfalls")
local lip = wf and wf:FindFirstChild("Fall_1_Lip")
return ("sharp isles %s | floor %d | mill %d (tower at %s, sails %s) | catch %d (pond at %s) | path %d at %s | new build's meshes here %d of 99 (casting shadows %d) | old meshes %d %s | dressing %d | cow 0 %s | hamlet cow 0 %s | stream %s | balloons %s ; %s | smoke 1 %s, 23 %s | fall's lip %s | imports waiting: %s"):format(
	tostring(MAP:GetAttribute("HT_SharpIsles")), n.floor, n.mill, at("Map_Meadow_Windmill_Plaster_N"), at("Map_Meadow_WindmillSails_Timber_N"), n.catch,
	at("Map_Meadow_Water_Pond_CatchMill"), n.path, at("Map_Meadow_Path_Soil"), n.new, shadow, n.old, table.concat(names, " "), #MAP.HT_Dressing:GetChildren(),
	loc(life.Animals.Cow_0.Body.Position), loc(life.Animals.Cow_Hamlet_0.Body.Position), loc(life.Static.Life_Stream.Position),
	loc(life.Balloons.Balloon_1.Position), loc(life.Balloons.Balloon_2.Position), loc(life.Fx.Smoke_01.WorldPosition), loc(life.Fx.Smoke_23.WorldPosition),
	if lip then loc(lip.Position) else "?", table.concat(imp, " "))
'''
    open(os.path.join(G, "studio_check.luau"), "w", newline="\n").write(check)
    print("written:", len(man["meshes"]), "meshes,", sum(k.startswith("sheet_") for k in ids), "pictures, 81 kit pieces, 38 smokes")
    print("the mill: turn %.3f deg, foot %s, hub %s, axis %s" % (math.degrees(th), [round(v, 2) for v in foot], [round(v, 2) for v in hub], [round(v, 4) for v in axis]))
    print("the fall's lip:", fall["top"])


if __name__ == "__main__":
    main()
