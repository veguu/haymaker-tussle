"""Map 2 (the Quarry) LOOK OPTIONS, shown in Studio with NO upload (map2-1, 2026-11-26).

The owner (2026-11-26): every map to Map 1's level, but each with its OWN environment, light and style. Before building
anything, his picks: the floor (his flagstones D, studded, with a painted ground under the studs) and the light.

    python quarry_look.py images            # the floor options as PNGs in design/maps/out/suite/quarry_look/
    python quarry_look.py setup             # Studio Edit: a PREVIEW copy of the old Quarry + a Lighting backup
    python quarry_look.py floor A           # lay floor option A on the copy (EditableImages, no upload)
    python quarry_look.py light A           # light option A (Lighting only; restored by teardown)
    python quarry_look.py shot <name> <view>  # a still from Studio's viewport to quarry_look/shots/<name>.png
    python quarry_look.py sheet             # floor_sheet.png and light_sheet.png
    python quarry_look.py teardown          # remove the copy, put Lighting and the Baseplate back exactly

Floors: irregular flags about 8 studs cut on the 2-stud grid (so every joint sits on a stud line), sand joints a little
darker than the stone, as a tile (64 studs); under them nothing; over them a soft painted ground (chalk dust worn in the
middle and at the spawn ring, sun-baked patches) and the stud overlay on top, like Map 1. The real build cuts the flags
as flat meshes (crisp joints, colours retunable without an upload); these images are only for the look.
"""
import base64
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "out", "suite", "quarry_look"))
SHOTS = os.path.join(OUT, "shots")
sys.path.insert(0, os.path.expanduser("~/.claude/skills/create-roblox-game/scripts"))

TILE = 64  # studs a flag tile
PX = 512  # pixels a flag tile (8 px a stud)
GROUND_T = 448  # studs the ground overlay covers (the old oval is 426 wide)
GROUND_PX = 512
STUD_IMAGE = "rbxassetid://138641708728811"  # the stud overlay (floor-1b)
PREVIEW = "PREVIEW Quarry (delete before saving)"
OFFSET = (0, 0, -3000)  # the copy sits 3000 studs north of the real arena's spot

# --- the floor options --------------------------------------------------------------------------------------------
# tones are what the part shows BEFORE the game's light; the light lifts them (LESSONS: measure on screen)
FLOORS = {
    "A": {  # pale limestone: cream-grey flags, chalk dust
        "title": "Limestone",
        "tones": [(170, 163, 147), (162, 156, 141), (178, 170, 153), (156, 151, 139)],
        "accent": None,
        "joint": (146, 138, 122),
        "dust": (232, 228, 216),
    },
    "B": {  # honey sandstone, calmer than the old strata
        "title": "Honey sandstone",
        "tones": [(172, 143, 106), (164, 135, 100), (180, 152, 114), (158, 131, 99)],
        "accent": None,
        "joint": (146, 118, 88),
        "dust": (226, 210, 180),
    },
    "C": {  # limestone with offcuts: one flag in seven rose, honey or umber
        "title": "Limestone with offcuts",
        "tones": [(170, 163, 147), (162, 156, 141), (178, 170, 153), (156, 151, 139)],
        "accent": [(170, 126, 106), (176, 146, 106), (142, 112, 90)],
        "joint": (146, 138, 122),
        "dust": (232, 228, 216),
    },
    "D": {  # blue-grey limestone (cool stone under a warm sun)
        "title": "Blue-grey limestone",
        "tones": [(146, 152, 156), (138, 144, 150), (154, 160, 163), (132, 140, 146)],
        "accent": None,
        "joint": (122, 126, 130),
        "dust": (222, 224, 222),
    },
}

# --- the light options (overrides on the Quarry preset; EnvironmentKit.applyLighting reads the result) --------------
LIGHTS = {
    "A": {  # golden afternoon
        "title": "Golden afternoon",
        "skyPlan": ((88, 146, 212), (252, 212, 166)),
        "sun": {"clockTime": 16.4, "latitude": 40, "colour": [255, 198, 138], "brightness": 3.0},
        "ambient": {"ambient": [104, 94, 108], "outdoor": [150, 134, 138], "bottom": [40, 28, 16], "shadowSoftness": 0.18, "diffuse": 0.7, "specular": 0},
        "exposure": 0.0,
        "grade": {"brightness": 0, "contrast": 0.12, "saturation": 0.14, "tint": [255, 234, 208]},
        "bloom": {"intensity": 0.3, "size": 24, "threshold": 1.5},
        "sunRays": {"intensity": 0.06, "spread": 0.2},
        "atmosphere": {"density": 0.22, "offset": 0.3, "colour": [244, 214, 178], "decay": [206, 150, 110], "glare": 0, "haze": 0},
    },
    "B": {  # white-hot noon
        "title": "White-hot noon",
        "skyPlan": ((66, 136, 222), (222, 233, 242)),
        "sun": {"clockTime": 12.6, "latitude": 30, "colour": [255, 246, 232], "brightness": 2.9},
        "ambient": {"ambient": [108, 114, 128], "outdoor": [148, 158, 178], "bottom": [30, 28, 22], "shadowSoftness": 0.1, "diffuse": 0.8, "specular": 0},
        "exposure": -0.3,
        "grade": {"brightness": 0, "contrast": 0.16, "saturation": -0.06, "tint": [255, 252, 246]},
        "bloom": {"intensity": 0.25, "size": 24, "threshold": 1.6},
        "sunRays": {"intensity": 0.03, "spread": 0.12},
        "atmosphere": {"density": 0.22, "offset": 0.3, "colour": [228, 232, 236], "decay": [180, 196, 214], "glare": 0, "haze": 0},
    },
    "C": {  # rose evening
        "title": "Rose evening",
        "skyPlan": ((104, 124, 198), (246, 188, 178)),
        "sun": {"clockTime": 17.3, "latitude": 40, "colour": [255, 192, 156], "brightness": 2.9},
        "ambient": {"ambient": [108, 100, 120], "outdoor": [152, 134, 150], "bottom": [40, 22, 26], "shadowSoftness": 0.28, "diffuse": 0.7, "specular": 0},
        "exposure": 0.12,
        "grade": {"brightness": 0, "contrast": 0.1, "saturation": 0.08, "tint": [255, 234, 228]},
        "bloom": {"intensity": 0.35, "size": 28, "threshold": 1.4},
        "sunRays": {"intensity": 0.08, "spread": 0.25},
        "atmosphere": {"density": 0.24, "offset": 0.3, "colour": [238, 198, 196], "decay": [190, 132, 150], "glare": 0, "haze": 0},
    },
    "D": {  # cool clear morning
        "title": "Cool morning",
        "skyPlan": ((106, 168, 232), (224, 236, 246)),
        "sun": {"clockTime": 8.6, "latitude": 40, "colour": [255, 238, 216], "brightness": 2.7},
        "ambient": {"ambient": [92, 104, 130], "outdoor": [122, 140, 176], "bottom": [20, 24, 30], "shadowSoftness": 0.2, "diffuse": 0.7, "specular": 0},
        "exposure": -0.05,
        "grade": {"brightness": 0, "contrast": 0.12, "saturation": 0.02, "tint": [246, 250, 255]},
        "bloom": {"intensity": 0.3, "size": 24, "threshold": 1.6},
        "sunRays": {"intensity": 0.03, "spread": 0.12},
        "atmosphere": {"density": 0.22, "offset": 0.3, "colour": [206, 222, 240], "decay": [130, 166, 210], "glare": 0, "haze": 0},
    },
}

# camera views, arena-local (the copy's centre is added): eye, look-at
VIEWS = {
    "fighter": ((-20, 7, 150), (300, 120, -560)),  # a fighter at the south spawn looking at the derrick
    "high": ((-300, 150, 290), (40, -10, -40)),  # three-quarter from high in the south-west
    "close": ((0, 9, 70), (10, 0, 30)),  # the floor at a fighter's feet
    "west": ((60, 7, 20), (-700, 80, -120)),  # the empty arcs: looking west
}


# --- painting ------------------------------------------------------------------------------------------------------
def value_noise(n, cells, rng, wrap=True):
    """Smooth tileable noise in [0, 1], `cells` lattice cells across an n-pixel square."""
    g = rng.random((cells, cells))
    t = np.arange(n) / n * cells
    i0 = np.floor(t).astype(int)
    f = t - i0
    f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cells if wrap else np.minimum(i0 + 1, cells - 1)
    a = g[i0][:, i0] * (1 - f)[None, :] + g[i0][:, i1] * f[None, :]
    b = g[i1][:, i0] * (1 - f)[None, :] + g[i1][:, i1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def fbm(n, base, octaves, rng):
    out, amp, tot = np.zeros((n, n)), 1.0, 0.0
    for o in range(octaves):
        out += amp * value_noise(n, base * 2**o, rng)
        tot += amp
        amp *= 0.5
    return out / tot


def flags_tile(spec, seed=7):
    """One 64-stud tile of irregular flags on the 2-stud grid, tileable."""
    rng = np.random.default_rng(seed)
    cells = TILE // 2  # 32 cells of 2 studs
    k = 8  # 8 x 8 flags a tile: about 8 studs each
    sx, sy, w = [], [], []
    for a in range(k):
        for b in range(k):
            sx.append((a + 0.5 + rng.uniform(-0.35, 0.35)) * cells / k)
            sy.append((b + 0.5 + rng.uniform(-0.35, 0.35)) * cells / k)
            w.append(rng.uniform(0.85, 1.18))
    sx, sy, w = np.array(sx), np.array(sy), np.array(w)
    cc = np.arange(cells) + 0.5
    dx = np.abs(cc[None, :, None] - sx[None, None, :])
    dy = np.abs(cc[:, None, None] - sy[None, None, :])
    dx = np.minimum(dx, cells - dx)
    dy = np.minimum(dy, cells - dy)
    flag = np.argmin(np.sqrt(dx**2 + dy**2) / w[None, None, :], axis=2)  # [row, col] -> flag id
    # tidy the cut: a cell with at most one side on its own flag (a spur, a stray) joins the flag most of its sides touch
    for _ in range(3):
        nb = np.stack([np.roll(flag, 1, 0), np.roll(flag, -1, 0), np.roll(flag, 1, 1), np.roll(flag, -1, 1)])
        same = (nb == flag[None]).sum(0)
        for i, j in zip(*np.nonzero(same <= 1)):
            vals, counts = np.unique(nb[:, i, j], return_counts=True)
            flag[i, j] = vals[np.argmax(counts)]

    tones = np.array(spec["tones"], float)
    n_flags = k * k
    pick = rng.integers(0, len(tones), n_flags)
    col_flag = tones[pick] * rng.uniform(0.95, 1.05, (n_flags, 1))
    if spec["accent"]:
        acc = np.array(spec["accent"], float)
        for f in range(n_flags):
            if rng.random() < 1 / 7:
                col_flag[f] = acc[rng.integers(0, len(acc))]

    cpx = PX // cells  # 16 px a cell
    rows = np.arange(PX) // cpx
    ci, cj = np.meshgrid(rows, rows, indexing="ij")
    oi, oj = np.meshgrid(np.arange(PX) % cpx, np.arange(PX) % cpx, indexing="ij")
    f0 = flag[ci, cj]
    img = col_flag[f0]
    # joints: on a cell edge where the next cell is another flag (2 px each side at 8 px a stud: half a stud of sand)
    J = 2
    up = flag[(ci - 1) % cells, cj] != f0
    dn = flag[(ci + 1) % cells, cj] != f0
    lf = flag[ci, (cj - 1) % cells] != f0
    rt = flag[ci, (cj + 1) % cells] != f0
    joint = ((oi < J) & up) | ((oi >= cpx - J) & dn) | ((oj < J) & lf) | ((oj >= cpx - J) & rt)
    near = ((oi < J + 4) & up) | ((oi >= cpx - J - 4) & dn) | ((oj < J + 4) & lf) | ((oj >= cpx - J - 4) & rt)
    # stone grain and mottling (quantized a little so the push compresses)
    grain = (fbm(PX, 32, 3, rng) - 0.5) * 0.06 + (fbm(PX, 6, 2, rng) - 0.5) * 0.06
    img = img * (1 + grain)[..., None]
    img = np.where(near[..., None] & ~joint[..., None], img * 0.955, img)  # the flag's edge rounds off
    jt = np.array(spec["joint"], float) * (1 + (fbm(PX, 16, 2, rng) - 0.5) * 0.12)[..., None]
    img = np.where(joint[..., None], jt, img)
    return np.clip(np.round(img / 2) * 2, 0, 255).astype(np.uint8)


def ground_overlay(spec, seed=11):
    """Soft painted ground over the flags: chalk dust worn in the middle and at the spawn ring, sun-baked patches.
    RGBA (alpha-over); the image's middle on the arena centre; 448 studs."""
    rng = np.random.default_rng(seed)
    n = GROUND_PX
    t = (np.arange(n) / n - 0.5) * GROUND_T
    Z, X = np.meshgrid(t, t, indexing="ij")
    r = np.sqrt(X**2 + Z**2)
    patches = fbm(n, 5, 4, rng)
    fine = fbm(n, 24, 2, rng)
    # worn in the middle; at the spawn ring only a broken, faint trample (a clean ring reads as a pitch line)
    ring = np.exp(-((r - 162) / 14) ** 2) * 0.3 * np.clip((fbm(n, 12, 2, rng) - 0.45) * 3, 0, 1)
    worn = np.clip(1 - r / 70, 0, 1) ** 1.5 * 0.8 + ring
    dust = np.clip((patches - 0.52) * 2.2, 0, 1) * 0.55 + worn * (0.55 + 0.45 * fine)
    dust = np.clip(dust, 0, 1)
    baked = np.clip((0.42 - patches) * 2.5, 0, 1) * (0.6 + 0.4 * fine)
    rgba = np.zeros((n, n, 4))
    dc = np.array(spec["dust"], float)
    sc = np.array(spec["joint"], float) * 0.9
    use_dust = dust >= baked
    rgba[..., :3] = np.where(use_dust[..., None], dc, sc)
    rgba[..., 3] = np.where(use_dust, dust * 0.42, baked * 0.18) * 255
    return np.clip(np.round(rgba), 0, 255).astype(np.uint8)


def write_png(path, arr):
    from PIL import Image

    Image.fromarray(arr, "RGBA" if arr.shape[2] == 4 else "RGB").save(path, optimize=True)


def cmd_images():
    os.makedirs(OUT, exist_ok=True)
    for k, spec in FLOORS.items():
        write_png(os.path.join(OUT, f"flags_{k}.png"), flags_tile(spec))
        write_png(os.path.join(OUT, f"ground_{k}.png"), ground_overlay(spec))
    print("images in", OUT)


# --- Studio ---------------------------------------------------------------------------------------------------------
class Studio:
    def __init__(self):
        import studio_mcp as sm

        self.c = sm.Client()
        self.sid = sm.studio_id(self.c, None)

    def luau(self, code, dm="Edit"):
        ok, text = self.c.tool("execute_luau", {"code": code, "datamodel_type": dm, "studio_id": self.sid})
        if not ok:
            raise SystemExit("luau failed: " + text[:2000])
        return text

    def shot(self, path, eye, look):
        r = self.c.rpc(
            "tools/call",
            {"name": "screen_capture", "arguments": {"studio_id": self.sid, "capture_id": "QuarryLook", "camera_position": list(eye), "look_at_position": list(look)}},
        )
        res = r.get("result", {})
        for c in res.get("content", []):
            if c.get("type") == "image":
                with open(path, "wb") as f:
                    f.write(base64.b64decode(c["data"]))
                return path
        raise SystemExit("no image: " + json.dumps(r)[:600])

    def push_image(self, key, arr):
        from compression import zstd

        if arr.shape[2] == 3:
            arr = np.concatenate([arr, np.full(arr.shape[:2] + (1,), 255, np.uint8)], axis=2)
        packed = base64.b64encode(zstd.compress(arr.tobytes(), level=19)).decode("ascii")
        size = 48000
        parts = [packed[i : i + size] for i in range(0, len(packed), size)]
        self.luau(f"_G.{key} = {{}} return 'ok'")
        for i, p in enumerate(parts):
            self.luau(f'_G.{key}[{i + 1}] = "{p}" return "ok"')
        h, w = arr.shape[:2]
        return self.luau(
            f"""local ES = game:GetService("EncodingService")
local parts = _G.{key}
assert(#parts == {len(parts)}, "parts " .. #parts)
local raw = ES:DecompressBuffer(ES:Base64Decode(buffer.fromstring(table.concat(parts))), Enum.CompressionAlgorithm.Zstd)
assert(buffer.len(raw) == {w * h * 4}, "pixel count")
local img = game:GetService("AssetService"):CreateEditableImage({{ Size = Vector2.new({w}, {h}) }})
img:WritePixelsBuffer(Vector2.zero, Vector2.new({w}, {h}), raw)
_G.{key} = nil
_G.HT_QuarryLookImgs = _G.HT_QuarryLookImgs or {{}}
_G.HT_QuarryLookImgs["{key}"] = img
return "{key} {w}x{h} in {len(parts)} parts"
"""
        )


SETUP = f"""
local SS = game:GetService("ServerStorage")
local L = game:GetService("Lighting")
assert(not workspace:FindFirstChild("{PREVIEW}"), "a preview copy is already in the workspace: teardown first")
assert(not SS:FindFirstChild("HT_QuarryLook_LightingBackup_TEMP"), "a Lighting backup already exists: teardown first")
-- Lighting: move every child out (restored exactly by teardown) and keep the properties as attributes
local bk = Instance.new("Folder")
bk.Name = "HT_QuarryLook_LightingBackup_TEMP"
for _, name in {{ "ClockTime", "GeographicLatitude", "Brightness", "ColorShift_Top", "ColorShift_Bottom", "Ambient",
	"OutdoorAmbient", "ShadowSoftness", "EnvironmentDiffuseScale", "EnvironmentSpecularScale", "ExposureCompensation",
	"GlobalShadows" }} do
	bk:SetAttribute(name, (L :: any)[name])
end
bk:SetAttribute("GlobalWind", workspace.GlobalWind)
local bp = workspace:FindFirstChild("Baseplate")
if bp then
	bk:SetAttribute("BaseplateTransparency", bp.Transparency)
	bp.Transparency = 1
end
local kids = Instance.new("Folder")
kids.Name = "LightingChildren"
kids.Parent = bk
for _, c in L:GetChildren() do
	c.Parent = kids
end
bk.Parent = SS
-- the copy, 3000 studs north
local q = SS.HT_Maps.Quarry:Clone()
q.Name = "{PREVIEW}"
q:PivotTo(q:GetPivot() + Vector3.new({OFFSET[0]}, {OFFSET[1]}, {OFFSET[2]}))
local n = 0
for _, p in q:GetChildren() do
	if p:IsA("MeshPart") and p.Name:match("^Map_Quarry_Floor_") then
		p.TextureID = ""
		p.Material = Enum.Material.SmoothPlastic
		p.Color = Color3.fromRGB(160, 154, 140)
		n += 1
	end
end
q.Parent = workspace
local c = q:GetPivot().Position
return string.format("copy at %.0f,%.0f,%.0f, %d floor tiles blanked; Lighting backed up (%d children)", c.X, c.Y, c.Z, n, #kids:GetChildren())
"""

TEARDOWN = f"""
local SS = game:GetService("ServerStorage")
local L = game:GetService("Lighting")
local out = {{}}
local q = workspace:FindFirstChild("{PREVIEW}")
if q then q:Destroy() table.insert(out, "copy removed") end
local bk = SS:FindFirstChild("HT_QuarryLook_LightingBackup_TEMP")
if bk then
	for _, c in L:GetChildren() do c:Destroy() end
	for _, c in bk.LightingChildren:GetChildren() do c.Parent = L end
	for name, v in bk:GetAttributes() do
		if name == "GlobalWind" then
			workspace.GlobalWind = v
		elseif name == "BaseplateTransparency" then
			local bp = workspace:FindFirstChild("Baseplate")
			if bp then bp.Transparency = v end
		else
			(L :: any)[name] = v
		end
	end
	bk:Destroy()
	table.insert(out, "Lighting restored (" .. #L:GetChildren() .. " children)")
end
_G.HT_QuarryLookImgs = nil
local kids = {{}}
for _, c in L:GetChildren() do table.insert(kids, c.Name) end
table.insert(out, "Lighting now: " .. table.concat(kids, ", ") .. "; clock " .. L.ClockTime)
return table.concat(out, "; ")
"""


def floor_luau(opt):
    """Lay option `opt`'s pushed images on the copy's floor tiles: flags (ZIndex 1), ground (2), studs (3)."""
    return f"""
local q = workspace:FindFirstChild("{PREVIEW}")
assert(q, "setup first")
local imgs = _G.HT_QuarryLookImgs
local flags, ground = imgs["HT_QL_flags_{opt}"], imgs["HT_QL_ground_{opt}"]
assert(flags and ground, "push option {opt} first")
local C = q:GetPivot().Position
local n = 0
local function lay(p, name, content, image, tile, half, tr, z)
	local t = Instance.new("Texture")
	t.Name = name
	t.Face = Enum.NormalId.Top
	if content then t.TextureContent = content else t.Texture = image end
	t.StudsPerTileU, t.StudsPerTileV = tile, tile
	t.OffsetStudsU = ((p.Position - C):Dot(-p.CFrame.RightVector) - half) % tile
	t.OffsetStudsV = ((p.Position - C):Dot(p.CFrame.LookVector) - half) % tile
	t.Transparency = tr
	t.ZIndex = z
	t.Parent = p
end
for _, p in q:GetChildren() do
	if p:IsA("MeshPart") and p.Name:match("^Map_Quarry_Floor_") then
		for _, c in p:GetChildren() do if c:IsA("Texture") then c:Destroy() end end
		lay(p, "LOOK_Flags", Content.fromObject(flags), nil, {TILE}, 0, 0, 1)
		lay(p, "LOOK_Ground", Content.fromObject(ground), nil, {GROUND_T}, {GROUND_T / 2}, 0, 2)
		lay(p, "LOOK_Studs", nil, "{STUD_IMAGE}", 4, 0, 0.2, 3)
		n += 1
	end
end
return "floor {opt} on " .. n .. " tiles"
"""


def light_luau(opt):
    spec = {k: v for k, v in LIGHTS[opt].items() if k not in ("title", "skyPlan")}
    return f"""
local RS = game:GetService("ReplicatedStorage")
local Kit = require(RS.Shared.EnvironmentKit)
local HttpService = game:GetService("HttpService")
local p = Kit.preset("quarry")
local over = HttpService:JSONDecode([==[{json.dumps(spec)}]==])
for k, v in over do p[k] = v end
Kit.applyLighting(p)
local L = game:GetService("Lighting")
return string.format("light {opt}: clock %.1f brightness %.1f, sky %s", L.ClockTime, L.Brightness, tostring(L:FindFirstChild("HT_Sky") ~= nil))
"""


def centre():
    return (3000 + OFFSET[0], 100 + OFFSET[1], 0 + OFFSET[2])


def view(name):
    c = centre()
    eye, look = VIEWS[name]
    return tuple(c[i] + eye[i] for i in range(3)), tuple(c[i] + look[i] for i in range(3))


def label(img, text, size=34):
    from PIL import ImageDraw, ImageFont

    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arialbd.ttf", size)
    except OSError:
        font = ImageFont.load_default()
    x, y = 18, 14
    for dx, dy in ((2, 2), (-2, 2), (2, -2), (-2, -2), (0, 3)):
        d.text((x + dx, y + dy), text, font=font, fill=(20, 20, 24))
    d.text((x, y), text, font=font, fill=(255, 255, 255))


def sky_swatch(w, h, top, horizon):
    """The planned gradient sky: zenith at the top, the pale horizon band at the bottom."""
    from PIL import Image

    t = np.linspace(0, 1, h)[:, None] ** 1.6
    col = np.array(top, float)[None, :] * (1 - t) + np.array(horizon, float)[None, :] * t
    return Image.fromarray(np.repeat(col[:, None, :], w, axis=1).astype(np.uint8), "RGB")


def sheet(out_name, rows, cols, w=800, skies=None):
    """rows: [(label, [shot names])]; skies: a (zenith, horizon) per row, drawn as a narrow swatch on the right."""
    from PIL import Image, ImageDraw

    h = int(w * 9 / 16)
    gap = 8
    sw = 110 if skies else 0
    S = Image.new("RGB", (cols * w + (cols + 1) * gap + (sw + gap if sw else 0), len(rows) * h + (len(rows) + 1) * gap), (24, 26, 30))
    for r, (text, names) in enumerate(rows):
        if skies:
            sk = sky_swatch(sw, h, *skies[r])
            d = ImageDraw.Draw(sk)
            d.text((10, 10), "its sky", fill=(255, 255, 255))
            S.paste(sk, (gap + cols * (w + gap), gap + r * (h + gap)))
        for c, name in enumerate(names):
            im = Image.open(os.path.join(SHOTS, name + ".png")).convert("RGB")
            iw, ih = im.size
            # crop to 16:9 from the middle, then scale
            tw = min(iw, int(ih * 16 / 9))
            th = int(tw * 9 / 16)
            im = im.crop(((iw - tw) // 2, (ih - th) // 2, (iw - tw) // 2 + tw, (ih - th) // 2 + th)).resize((w, h), Image.LANCZOS)
            if c == 0:
                label(im, text)
            S.paste(im, (gap + c * (w + gap), gap + r * (h + gap)))
    p = os.path.join(OUT, out_name)
    S.save(p, quality=90)
    return p


def main():
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    if a[0] == "images":
        return cmd_images()
    if a[0] == "sheet":
        print(sheet("floor_sheet.jpg", [(f"{k}  {FLOORS[k]['title']}", [f"floor_{k}_close", f"floor_{k}_high"]) for k in FLOORS], 2))
        print(sheet("light_sheet.jpg", [(f"{k}  {LIGHTS[k]['title']}", [f"light_{k}_fighter", f"light_{k}_high"]) for k in LIGHTS], 2, skies=[LIGHTS[k]["skyPlan"] for k in LIGHTS]))
        return
    s = Studio()
    if a[0] == "setup":
        print(s.luau(SETUP))
    elif a[0] == "teardown":
        print(s.luau(TEARDOWN))
    elif a[0] == "floor":
        from PIL import Image

        k = a[1]
        print(s.push_image(f"HT_QL_flags_{k}", np.array(Image.open(os.path.join(OUT, f"flags_{k}.png")).convert("RGBA"))))
        print(s.push_image(f"HT_QL_ground_{k}", np.array(Image.open(os.path.join(OUT, f"ground_{k}.png")).convert("RGBA"))))
        print(s.luau(floor_luau(k)))
    elif a[0] == "light":
        print(s.luau(light_luau(a[1])))
    elif a[0] == "shot":
        os.makedirs(SHOTS, exist_ok=True)
        eye, look = view(a[2])
        print(s.shot(os.path.join(SHOTS, a[1] + ".png"), eye, look))
    elif a[0] == "luau":
        print(s.luau(a[1]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
