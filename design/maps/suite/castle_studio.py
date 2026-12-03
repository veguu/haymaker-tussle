"""MAP 4 INTO THE PLACE (map4s-1, 2026-12-02): writes the Luau that builds ServerStorage.HT_Maps.Castle, from castle_game.py's build and its
upload_ids.json. Run each in EDIT from disk (create-roblox-game's studio_mcp.py luau --file), in this order:

    python castle_studio.py            # -> out/suite/castle_game/studio_imports.luau, studio_castle.luau (studio_map.py), studio_paint.luau

  1 studio_imports  the 4 uploaded models as ServerStorage.CastleImport_<n>
  2 studio_castle   studio_map.py's: turned and placed, the floor's collider, the studs
  3 studio_paint    the shared sheets on the meshes (TextureID: the GLBs carry no pictures, so 35 pictures serve 482 meshes), the floor's
                    picture and grain under the studs, RenderFidelity (castle_game.py's cut edges and anchors: see FIDELITY below)
Safe to run again: 3 alone after a new picture; 1 to 3 after new meshes (the older model goes to HT_MapsArchive), THEN
castle_life_luau.py's studio_life.luau (the life: it moves the Life parts into HT_Life; the dragon needs its import again).
"""
import json
import os

import studio_map

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, "..", "out", "suite", "castle_game")
FLAT = {  # each floor piece's own colour: what shows where its picture does not (and the joints' real colour), chosen on the floor
    "StoneA": (144, 122, 91), "StoneB": (129, 113, 88), "StoneC": (147, 118, 80), "StoneWorn": (155, 137, 108), "Joint": (112, 90, 66),
    "BrickA": (124, 64, 49), "BrickB": (109, 54, 44), "Kerb": (95, 85, 75), "Gold": (166, 126, 64), "Blue": (64, 80, 112), "Steel": (134, 139, 143),
}
TINT = (208, 206, 202)  # the floor picture's tint: a step darker than a fighter's skin in this light (measured: luma about 145)
GRAIN = 0.45
FIDELITY = "Precise"  # no LOD: Automatic's simplified far meshes would pull the sheets' cut edges (a triangle must stay inside one sheet)


def main():
    ids = json.load(open(os.path.join(G, "upload_ids.json")))
    tex = json.load(open(os.path.join(G, "textures.json")))
    man = json.load(open(os.path.join(G, "manifest.json")))
    n = len(man["files"])
    lm_path = os.path.join(G, "landmarks.json")
    lm = json.load(open(lm_path))
    lm["near"] = ["Floor", "Rim"]
    lm["floor"] = {"colour": list(FLAT["StoneA"]), "material": "Limestone"}
    lm["floor_studs"] = {"image": "design/maps/suite/patterns/stud_overlay.png", "tile": 4, "transparency": 0.2, "colours": {"Map_Castle_Floor_" + k: list(v) for k, v in FLAT.items() if "Map_Castle_Floor_" + k in man["meshes"]}}
    json.dump(lm, open(lm_path, "w", newline="\n"), indent=1)
    ids["floor_studs"] = "138641708728811"  # Map 1's stud overlay, reused
    json.dump(ids, open(os.path.join(G, "upload_ids.json"), "w", newline="\n"), indent=1)
    models = ", ".join(ids["castle_%d" % i] for i in range(1, n + 1))
    imports = '''-- castle_studio.py: the uploaded models into ServerStorage as CastleImport_<n>. Run in EDIT.
assert(not game:GetService("RunService"):IsRunning(), "playing")
local IDS = { %s }
local SS = game:GetService("ServerStorage")
local out = {}
for i, id in IDS do
	local name = "CastleImport_" .. i
	local old = SS:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	local res = game:GetService("InsertService"):LoadAsset(id)
	res.Name = name
	local n, turn = 0, {}
	for _, d in res:GetDescendants() do
		if d:IsA("MeshPart") then
			n += 1
		end
	end
	res.Parent = SS
	table.insert(out, name .. " " .. n .. " meshes")
	task.wait()
end
return table.concat(out, " ; ")
''' % models
    open(os.path.join(G, "studio_imports.luau"), "w", newline="\n").write(imports)
    studio_map.main("castle", "castle_game")
    sheets = ",".join('["%s"]="rbxassetid://%s"' % (k[6:], v) for k, v in ids.items() if k.startswith("sheet_"))
    by = {}
    for k, s in tex.items():
        if s:
            by.setdefault(s, []).append(k[len("Map_Castle_"):])
    rows = ",\n".join('\t["%s"] = "%s"' % (s, " ".join(v)) for s, v in sorted(by.items()))
    paint = '''-- castle_studio.py: the sheets on the meshes, the floor's picture and grain. Run in EDIT (safe to run again).
assert(not game:GetService("RunService"):IsRunning(), "playing")
local MAP = game:GetService("ServerStorage").HT_Maps.Castle
local C = Vector3.new(3000, 100, 0)
local SHEET = { %s }
local ON = {
%s,
}
local report = { painted = 0, missing = {}, floor = 0 }
for sheet, names in ON do
	local id = assert(SHEET[sheet], "no id for " .. sheet)
	for _, n in string.split(names, " ") do
		local p = MAP:FindFirstChild("Map_Castle_" .. n, true) -- (the moving ones are in HT_Life: castle_life_luau.py)
		if p then
			p.TextureID = id
			p.Color = Color3.new(1, 1, 1)
			p.Material = Enum.Material.SmoothPlastic
			p.RenderFidelity = Enum.RenderFidelity.%s
			p.CollisionFidelity = Enum.CollisionFidelity.Box
			report.painted += 1
		else
			table.insert(report.missing, n)
		end
	end
	task.wait()
end
local function lay(p, name, image, tile, transparency, z, tint)
	local old = p:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	local tx = Instance.new("Texture")
	tx.Name = name
	tx.Face = Enum.NormalId.Top
	tx.Texture = image
	tx.StudsPerTileU, tx.StudsPerTileV = tile, tile
	-- (part centre - arena centre), the big picture's middle on the arena centre (studio_map.py's measured rule)
	local half = if tile > 300 then tile / 2 else 0
	tx.OffsetStudsU = ((p.Position - C):Dot(-p.CFrame.RightVector) - half) %% tile
	tx.OffsetStudsV = ((p.Position - C):Dot(p.CFrame.LookVector) - half) %% tile
	tx.Transparency = transparency
	tx.ZIndex = z
	tx.Color3 = tint or Color3.new(1, 1, 1)
	tx.Parent = p
end
for _, p in MAP:GetChildren() do
	local key = string.match(p.Name, "^Map_Castle_Floor_(%%a+)")
	if key then
		p.RenderFidelity = Enum.RenderFidelity.Precise
		p.CastShadow = false
		-- the joints are cut sand of one colour: their edge is the cut itself, never a line of the picture (castle_ground.py)
		if key ~= "Joint" then
			lay(p, "HT_GroundMap", "rbxassetid://%s", 368, 0, 1, Color3.fromRGB(%d, %d, %d))
		end
		lay(p, "HT_StoneGrain", "rbxassetid://%s", 16, %s, 2)
		p.HT_FloorStuds.ZIndex = 3
		report.floor += 1
	end
end
return game:GetService("HttpService"):JSONEncode(report)
''' % (sheets, rows, FIDELITY, ids["ground_map"], *TINT, ids["stone_grain"], GRAIN)
    open(os.path.join(G, "studio_paint.luau"), "w", newline="\n").write(paint)
    print("written:", n, "models,", len(by), "sheets on", sum(map(len, by.values())), "meshes")


if __name__ == "__main__":
    main()
