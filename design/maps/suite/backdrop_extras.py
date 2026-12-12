"""THE LOWEST-QUALITY EXTRAS (map2s-3, 2026-11-28; the owner picked "Both maps" from work/map2s-3/q1_mock_sheet.jpg):
at quality 1 Roblox draws the map's island BACKDROP (meadow_backdrop.py, quarry_backdrop.py) instead of the far real
pieces, and the backdrop had no waterfalls, and on Map 1 no windmill sails and no catch island. This builds them as ONE
small extra model per map, beside the approved backdrop (which is left as it is), in the same way: flat palette colours,
an anchor triangle so the bounds reach the arena (Roblox then always draws them), and everything set just inside or
behind the real pieces so it stays hidden wherever those draw.

  * every waterfall (the build's landmarks.json "falls", the same arcs as studio_falls.py): a STILL sheet along the
    fall's curve, 60% of the moving sheet's width, 1.5 studs behind it toward the island (the moving body beam is nearly
    opaque in its middle, so at full quality it covers this), near-white with pale aqua edges (v2: aqua stripes showed
    as a grey core through the moving water); it reaches half a stud into the pool. Double-sided. No motion at quality 1 (Beams are dropped there).
  * Map 1 only, its catch island (out/suite/meadow_catch/meadow.blend, the uploaded painted island): each mesh copied
    in its painted average colour, pulled in toward its own middle and dropped under the real surfaces.
  * Map 1 only, the windmill's SAILS (out/suite/meadow_r3/meadow.blend, the build the game's sails came from: same
    centres): copied 1.5% smaller about the hub and 0.4 studs behind (the axis points at the arena), as their own mesh
    Map_Meadow_Backdrop_Sails; the game turns it with the real sails (MapEnvironments meadow spinners), and its anchor
    sits ON the turning axis (above the arena's middle), so turning never moves it.

    blender -b --factory-startup -P backdrop_extras.py -- quarry <out folder>
    blender -b --factory-startup -P backdrop_extras.py -- meadow <out folder>
    blender -b --factory-startup -P backdrop_extras.py -- meadow <out folder> --sails=meadow_r7_art --only=Sails
        -> extras.glb, extras.json (centres, sizes, triangles), extras_palette.png, studio_extras.luau (Edit; the
           upload's id goes in ASSET), extras.blend
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUTS = os.path.normpath(os.path.join(HERE, "..", "out", "suite"))
sys.path.insert(0, HERE)
import studio_falls as SF  # noqa: E402  (the falls' arcs, shared with the game's moving falls)

ARGS = sys.argv[sys.argv.index("--") + 1:]
MAP, OUT = ARGS[0], os.path.abspath(ARGS[1])
os.makedirs(OUT, exist_ok=True)
CFG = {
    "quarry": {"name": "Quarry", "falls": "quarry_game", "horizon": (250, 218, 180)},
    "meadow": {"name": "Meadow", "falls": "meadow_catch", "horizon": (190, 209, 214),
               "catch": os.path.join(OUTS, "meadow_catch", "meadow.blend"),
               "sails": os.path.join(OUTS, "meadow_r3", "meadow.blend"),
               "sail_names": ["Map_Meadow_WindmillSails_Timber_N", "Map_Meadow_WindmillSails_Cream_N"],
               # MapEnvironments meadow spinners (arena-local): the hub and the turning axis
               "hub": (-375.39, 292.69, -797.7), "axis": (0.4258, 0.0, 0.9048)},
}[MAP]
# artpass-2 (2026-11-30): `--sails=<build folder under out/suite>` takes the sails from another build (the art pass's
# mill), `--only=<Falls|Sails>` exports that one mesh alone (a patch: the other backdrop pieces stay as uploaded)
_sails_from = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--sails=")), None)
ONLY_MESH = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--only=")), None)
if _sails_from and "sails" in CFG:
    CFG["sails"] = os.path.join(OUTS, _sails_from, "meadow.blend")
# M3 (2026-12-09): `--falls=<build folder under out/suite>` takes the falls from another build's landmarks.json (the quarry's
# moved islands: quarry_sharp)
_falls_from = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--falls=")), None)
if _falls_from:
    CFG["falls"] = _falls_from
# M4 (2026-12-11): `--catch-step=<x>,<z>` (Roblox studs) moves the catch island's copy with its island (the grass map's
# islands moved in: meadow_places.STEP["Mill"] = 50.3, 290.3; the painted catch island itself was stepped in the place)
_catch_step = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--catch-step=")), None)
CATCH_STEP = tuple(float(c) for c in _catch_step.split(",")) if _catch_step else (0.0, 0.0)
LIFT = 1.12  # as quarry_backdrop.py: the painted average lifted a little to read like the sunlit paint
ANCHOR = [Vector((0.0, 0.0, -300.0)), Vector((0.1, 0.0, -300.0)), Vector((0.0, 0.1, -300.0))]  # Blender: under the arena
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
scene = bpy.context.scene


def B(p):  # arena-local Roblox (x, y, z) -> Blender
    return Vector((p[0], -p[2], p[1]))


COLOURS = []


def cell(rgb):
    rgb = tuple(int(2 * round(v / 2)) for v in rgb)
    if rgb not in COLOURS:
        COLOURS.append(rgb)
    assert len(COLOURS) <= 256
    return COLOURS.index(rgb)


MESHES = {}  # name -> (bmesh, anchor points)


def bm_for(name, anchor):
    if name not in MESHES:
        b = bmesh.new()
        b.faces.layers.int.new("cell")
        MESHES[name] = (b, anchor)
    return MESHES[name][0]


def quad(b, a, bb, c, d, ci, both=True):
    cl = b.faces.layers.int["cell"]
    for order in ((0, 1, 2, 3), (3, 2, 1, 0)) if both else ((0, 1, 2, 3),):
        ps = (a, bb, c, d)
        f = b.faces.new([b.verts.new(ps[i]) for i in order])  # own verts per side: bmesh refuses a twin face
        f[cl] = ci


# --- the still waterfalls ---------------------------------------------------------------------------------------------
WHITE, FOAM = cell((240, 250, 255)), cell((248, 253, 255))
AQUA, PALE = cell((150, 220, 238)), cell((214, 242, 250))
# v2 (map2s-3, seen in the game): aqua stripes read as a greyer core through the moving water at full quality and as
# thin grey strips at quality 1; near-white matches the moving falls as they read from the arena (white columns)
STRIPES = [PALE, WHITE, FOAM, WHITE, PALE]
falls = json.load(open(os.path.join(OUTS, CFG["falls"], "landmarks.json"), encoding="utf-8"))["falls"]
fb = bm_for("Falls", ANCHOR)
for f in falls:
    g = SF.geometry(f)
    top, out, L, arc, wid, bw = g["top"], g["out"], g["L"], g["arc"], g["wid"], g["bw"]
    caught = g["catch"] is not None
    o = Vector((out[0], 0.0, out[2]))
    up = Vector((0.0, 1.0, 0.0))
    side = up.cross(o).normalized()
    p0 = Vector(top) + o * 0.6
    p3 = Vector(top) + o * (arc + 0.6)
    p3.y = top[1] - (L + 0.5 if caught else L * 0.85)
    p1 = p0 + o * (arc * 1.1)
    p2 = p3 + up * (0.32 * L)
    back = -o * 1.5
    rows = 14
    pts = []
    for j in range(rows + 1):
        t = j / rows
        c = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3
        w = 0.6 * (wid + (bw - wid) * t)
        pts.append((c + back, w))
    for j in range(rows):
        (ca, wa), (cb, wb) = pts[j], pts[j + 1]
        tail = j in (0, rows - 1)
        for k in range(len(STRIPES)):
            u0, u1 = k / len(STRIPES) - 0.5, (k + 1) / len(STRIPES) - 0.5
            ci = (WHITE if j == 0 else FOAM) if tail else STRIPES[k]
            quad(fb, B(ca + side * (u0 * wa)), B(ca + side * (u1 * wa)), B(cb + side * (u1 * wb)), B(cb + side * (u0 * wb)), ci)


# --- Map 1: the catch island and the sails, from the painted builds --------------------------------------------------
def avg_colour(ob):
    """The painted texture averaged over the mesh's faces (area-weighted, linear light), as sRGB 0-255 (quarry_backdrop)."""
    img = None
    for m in ob.data.materials:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    img = n.image
    if img is None:
        return (200, 200, 200)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[..., :3]
    if img.colorspace_settings.name.lower().startswith("srgb"):
        px = px ** 2.2
    me = ob.data
    uvl = me.uv_layers.active.data
    tot, acc = 0.0, np.zeros(3)
    for p in me.polygons:
        uv = sum((uvl[li].uv for li in p.loop_indices), Vector((0, 0))) / p.loop_total
        x = min(w - 1, max(0, int(uv.x * w)))
        y = min(h - 1, max(0, int(uv.y * h)))
        acc += px[y, x] * p.area
        tot += p.area
    lin = acc / max(tot, 1e-9) * LIFT
    return tuple(int(round(min(1.0, v) ** (1 / 2.2) * 255)) for v in lin)


def load(path, names=None, key=None):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if (names and n in names) or (key and key in n)]
    got = []
    for ob in dst.objects:
        if ob is not None and ob.type == "MESH":
            scene.collection.objects.link(ob)
            got.append(ob)
    return got


def copy_into(b, ob, xf):
    """ob's faces into b, every vertex through xf (world Blender -> Blender), in ob's average colour."""
    ci = cell(avg_colour(ob))
    cl = b.faces.layers.int["cell"]
    mw = ob.matrix_world
    vs = [b.verts.new(xf(mw @ v.co)) for v in ob.data.vertices]
    n = 0
    for p in ob.data.polygons:
        try:
            f = b.faces.new([vs[i] for i in p.vertices])
        except ValueError:
            continue
        f[cl] = ci
        n += 1
    return n


if MAP == "meadow":
    # the catch island: pulled in toward each mesh's own middle, dropped under the real surfaces
    PULL = {"Island_Deep": (0.95, 0.5), "Island_Rock": (0.95, 0.5), "Island_Land": (0.97, 1.0), "Island_Soil": (0.97, 1.0),
            "Water_Pond": (0.97, 0.4), "Trees_": (0.9, 0.6), "Pond_": (0.95, 0.6)}
    for ob in load(CFG["catch"], key="CatchMill"):
        s, drop = next(v for k, v in PULL.items() if k in ob.name)
        ws = [ob.matrix_world @ v.co for v in ob.data.vertices]
        mid = Vector((sum(p.x for p in ws) / len(ws), sum(p.y for p in ws) / len(ws), 0.0))

        def xf(p, mid=mid, s=s, drop=drop):
            return Vector((mid.x + (p.x - mid.x) * s + CATCH_STEP[0], mid.y + (p.y - mid.y) * s - CATCH_STEP[1], p.z - drop))

        copy_into(fb, ob, xf)
    # the sails: 1.5% smaller about the hub, 0.4 behind along the axis; anchored on the axis above the arena's middle
    hub, axis = B(CFG["hub"]), B(CFG["axis"]).normalized()
    t = -(hub.x * axis.x + hub.y * axis.y)  # the axis (level) passes nearest the arena's middle here: above it
    a0 = hub + axis * t
    sail_anchor = [a0, a0 + Vector((0.1, 0, 0)), a0 + Vector((0, 0, 0.1))]
    sb = bm_for("Sails", sail_anchor)

    def sxf(p, hub=hub, axis=axis):
        d = p - hub
        along = d.dot(axis)
        radial = d - axis * along
        return hub + radial * 0.985 + axis * (along - 0.4)

    for ob in load(CFG["sails"], names=CFG["sail_names"]):
        copy_into(sb, ob, sxf)

if ONLY_MESH:
    assert ONLY_MESH in MESHES, f"no backdrop mesh {ONLY_MESH}: {sorted(MESHES)}"
    MESHES = {ONLY_MESH: MESHES[ONLY_MESH]}

# --- the palette and the objects ---------------------------------------------------------------------------------------
anchor_cell = cell(CFG["horizon"])
size = 128


def cell_uv(i):
    cx, row_from_top = i % 16, i // 16
    return ((cx + 0.5) / 16, (15 - row_from_top + 0.5) / 16)


img = bpy.data.images.new(f"{MAP}_extras_palette", size, size, alpha=False)
px = np.zeros((size, size, 4), dtype=np.float32)
px[..., 3] = 1.0
for i, rgb in enumerate(COLOURS):
    cx, row_b = i % 16, 15 - i // 16
    px[row_b * 8:(row_b + 1) * 8, cx * 8:(cx + 1) * 8, :3] = np.array(rgb) / 255.0
img.pixels.foreach_set(px.ravel())
img.filepath_raw = os.path.join(OUT, "extras_palette.png")
img.file_format = "PNG"
img.save()
mat = bpy.data.materials.new("Extras_Palette")
mat.use_nodes = True
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = img
tex.interpolation = "Closest"
mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95

for o in list(scene.objects):
    bpy.data.objects.remove(o, do_unlink=True)
objs = []
for name, (b, anchor) in sorted(MESHES.items()):
    cl = b.faces.layers.int["cell"]
    nb = bmesh.new()
    uv = nb.loops.layers.uv.new("UVMap")
    vmap = {}
    for f in b.faces:
        for v in f.verts:
            if v not in vmap:
                vmap[v] = nb.verts.new(v.co)
        try:
            nf = nb.faces.new([vmap[v] for v in f.verts])
        except ValueError:
            continue
        for lp in nf.loops:
            lp[uv].uv = cell_uv(f[cl])
    af = nb.faces.new([nb.verts.new(p) for p in anchor])
    for lp in af.loops:
        lp[uv].uv = cell_uv(anchor_cell)
    oname = f"Map_{CFG['name']}_Backdrop_{name}"
    me = bpy.data.meshes.new(oname)
    nb.to_mesh(me)
    nb.free()
    b.free()
    ob = bpy.data.objects.new(oname, me)
    scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    objs.append(ob)

data = {"meshes": {}, "colours": COLOURS}
for ob in objs:
    co = [v.co for v in ob.data.vertices]
    lo = Vector([min(p[i] for p in co) for i in range(3)])
    hi = Vector([max(p[i] for p in co) for i in range(3)])
    mid = (lo + hi) / 2
    assert max(hi - lo) < 2040, f"{ob.name} spans {max(hi - lo):.0f} studs: over Roblox's 2048"
    data["meshes"][ob.name] = {"x": round(mid.x, 3), "y": round(mid.z, 3), "z": round(-mid.y, 3), "tris": len(ob.data.polygons),
                               "sx": round(hi.x - lo.x, 1), "sy": round(hi.z - lo.z, 1), "sz": round(hi.y - lo.y, 1)}
for o in scene.objects:
    o.select_set(o in objs)
glb = os.path.join(OUT, "extras.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                          export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
                          export_image_format="AUTO", export_skins=False, export_animations=False)
json.dump(data, open(os.path.join(OUT, "extras.json"), "w", encoding="utf-8", newline="\n"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "extras.blend"))

# --- the Studio luau (EDIT): insert the upload, fit it on the centres, set it as backdrop -------------------------------
cents = ",".join('["%s"]={%.3f,%.3f,%.3f}' % (k, v["x"], v["y"], v["z"]) for k, v in data["meshes"].items())
lua = f'''-- GENERATED by design/maps/suite/backdrop_extras.py {MAP}: the lowest-quality extras into ServerStorage.HT_Maps.{CFG['name']}
-- (backdrop pieces: drawn at quality 1, hidden inside/behind the real pieces above it). Run in EDIT with the upload's id.
local ASSET = 0 -- the upload's id (asked first)
assert(ASSET ~= 0, "upload first")
local model = game:GetService("ServerStorage").HT_Maps.{CFG['name']}
local CENTER = model:GetPivot().Position
local C = {{{cents}}}
assert(not game:GetService("RunService"):IsRunning(), "playing")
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
assert(#A == {len(data["meshes"])}, "expected {len(data["meshes"])} meshes, got " .. #A)
local ca, ce = Vector3.zero, Vector3.zero
for i = 1, #A do ca += A[i]; ce += E[i] end
ca /= #A; ce /= #A
-- the GLB import comes in turned half a turn about y (every multi-mesh fit of these exports measured 180): a single mesh
-- cannot show its own turn, so it takes that half turn
local yaw = math.pi
if #A > 1 then
	local sd, sc = 0, 0
	for i = 1, #A do local a, e = A[i] - ca, E[i] - ce; sd += a.X * e.X + a.Z * e.Z; sc += a.Z * e.X - a.X * e.Z end
	yaw = math.atan2(sc, sd)
end
imp:PivotTo(CFrame.new(ce) * CFrame.Angles(0, yaw, 0) * CFrame.new(-ca) * imp:GetPivot())
local worst = 0
for _, p in imp:GetDescendants() do
	if p:IsA("MeshPart") and C[p.Name] then
		local e = C[p.Name]
		worst = math.max(worst, (p.Position - (CENTER + Vector3.new(e[1], e[2], e[3]))).Magnitude)
	end
end
assert(worst < 0.05, string.format("fit off: %.3f", worst))
local placed = {{}}
for _, p in imp:GetDescendants() do
	if p:IsA("MeshPart") and C[p.Name] then
		local old = model:FindFirstChild(p.Name)
		if old then old:Destroy() end
		p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
		p.Color = Color3.new(1, 1, 1)
		p:SetAttribute("HT_Backdrop", true)
		p.Parent = model
		table.insert(placed, p.Name .. " " .. tostring(p.Size))
	end
end
res:Destroy()
return string.format("fit: turned %.1f, worst %.4f | %s", math.deg(yaw), worst, table.concat(placed, " ; "))
'''
open(os.path.join(OUT, "studio_extras.luau"), "w", encoding="utf-8", newline="\n").write(lua)
print("EXTRAS", MAP, glb, round(os.path.getsize(glb) / 1e6, 3), "MB", {k: (v["tris"], v["sx"], v["sy"], v["sz"]) for k, v in data["meshes"].items()},
      "colours", len(COLOURS), flush=True)
