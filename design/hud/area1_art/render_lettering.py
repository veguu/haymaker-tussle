# HUD area 1 lettering and small pictures, rendered in Blender (design/hud-area1-plan.md sections 3 and 9, steps 2-3).
#
# Blender makes every picture here with its own text objects (the real Lilita One file) and curve objects, rendered
# by Workbench with flat colour on a clear background. Nothing is drawn by code: the script only sets up the scene,
# places the objects and reads their bounds for the spacing table.
#
# Run (background, no window):
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P design/hud/area1_art/render_lettering.py
#
# Writes into design/hud/area1_art/out/:
#   letters.png          ONE upright sheet of the 95 printable keyboard characters, white with an ink stroke a tenth
#                        of the letter size, packed into 1024 x 1024 (Roblox's largest image side) at the biggest em
#                        that fits
#   count_3/2/1.png      the leaned (13 degrees) countdown numbers, white with ONE thin ink outline (3 % of the size)
#   tussle.png           TUSSLE!'s six letters (T U S L E !), leaned, white, 4 % ink outline, a green block shadow
#                        down-right (5 % and 6 %) outlined in ink
#   crown.png            the leader's crown: flat gold.400 with an ink outline
#   bot_silhouette.png   the grey stand-in picture for a bot with no portrait
#   compare_faces.png    the fallback-face comparison (step 2): six strings in Lilita One and the candidates on disk
#   sheet.json           every rectangle and offset, read by tools/gen_lilita_sheet (and copied to
#                        src/shared/Config/LilitaSheet.luau by this script)

import bpy, json, math, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
LILITA = os.path.join(ROOT, "design", "hud", "fonts", "LilitaOne-Regular.ttf")

INK = (0x15 / 255, 0x18 / 255, 0x26 / 255)      # CandyLook.Ink #151826
WHITE = (1.0, 1.0, 1.0)
GREEN = (0x2E / 255, 0xC2 / 255, 0x7E / 255)    # go.400 #2EC27E
GOLD = (0xFF / 255, 0xD2 / 255, 0x3F / 255)     # gold.400 #FFD23F
GREY = (0x8A / 255, 0x93 / 255, 0xA6 / 255)
GREY_DARK = (0x5B / 255, 0x63 / 255, 0x75 / 255)
LEAN = math.tan(math.radians(13))               # the arena's lean

# ------------------------------------------------------------------ the font's advances (the same reader as the proof)
def read_advances(path):
    d = open(path, "rb").read()
    n = struct.unpack(">H", d[4:6])[0]
    tab = {}
    for i in range(n):
        tag, _, off, ln = struct.unpack(">4sLLL", d[12 + 16 * i:28 + 16 * i])
        tab[tag.decode()] = (off, ln)
    upm = struct.unpack(">H", d[tab["head"][0] + 18:tab["head"][0] + 20])[0]
    hh = tab["hhea"][0]
    asc, desc = struct.unpack(">hh", d[hh + 4:hh + 8])
    nhm = struct.unpack(">H", d[hh + 34:hh + 36])[0]
    o2 = tab["OS/2"][0]
    cap = struct.unpack(">h", d[o2 + 88:o2 + 90])[0]
    hm = tab["hmtx"][0]
    adv = [struct.unpack(">H", d[hm + 4 * i:hm + 4 * i + 2])[0] for i in range(nhm)]
    cm = tab["cmap"][0]
    nt = struct.unpack(">H", d[cm + 2:cm + 4])[0]
    sub = None
    for i in range(nt):
        pid, eid, off = struct.unpack(">HHL", d[cm + 4 + 8 * i:cm + 12 + 8 * i])
        if struct.unpack(">H", d[cm + off:cm + off + 2])[0] == 4 and (pid, eid) in ((3, 1), (0, 3), (0, 4)):
            sub = cm + off
    segx2 = struct.unpack(">H", d[sub + 6:sub + 8])[0]
    seg = segx2 // 2
    ends = struct.unpack(">%dH" % seg, d[sub + 14:sub + 14 + segx2])
    p = sub + 16 + segx2
    starts = struct.unpack(">%dH" % seg, d[p:p + segx2]); p += segx2
    deltas = struct.unpack(">%dh" % seg, d[p:p + segx2]); p += segx2
    ropos = p
    ros = struct.unpack(">%dH" % seg, d[p:p + segx2])
    def gid(c):
        for i in range(seg):
            if starts[i] <= c <= ends[i]:
                if ros[i] == 0:
                    return (c + deltas[i]) & 0xFFFF
                q = ropos + 2 * i + ros[i] + 2 * (c - starts[i])
                g = struct.unpack(">H", d[q:q + 2])[0]
                return (g + deltas[i]) & 0xFFFF if g else 0
        return 0
    def advance(ch):
        g = gid(ord(ch))
        return adv[g if g < nhm else nhm - 1] / upm
    return advance, asc / upm, -desc / upm, cap / upm

ADVANCE, ASCENT, DESCENT, CAP = read_advances(LILITA)

# ------------------------------------------------------------------ the scene
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    FONTS.clear()  # the reset removes every loaded font
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "FLAT"
    sc.display.shading.color_type = "MATERIAL"
    sc.display.render_aa = "32"
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.resolution_percentage = 100
    return sc

_MATS = {}
def mat(name, rgb):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    # the colours above are sRGB; Blender's material colour is linear (the Standard view turns it back to sRGB)
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    m.diffuse_color = (lin[0], lin[1], lin[2], 1.0)
    return m

FONTS = {}
def font(path):
    if path not in FONTS:
        FONTS[path] = bpy.data.fonts.load(path)
    return FONTS[path]

def text(body, size, rgb, x, y, z, *, path=LILITA, shear=0.0, bevel=0.0, name="t"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = font(path)
    cu.size = size
    cu.shear = shear
    cu.align_x = "LEFT"
    cu.align_y = "TOP_BASELINE" if False else "BOTTOM_BASELINE"
    cu.fill_mode = "BOTH"
    cu.resolution_u = 24
    if bevel > 0:
        cu.bevel_depth = bevel  # in Blender units, not scaled by the text's size
        cu.bevel_resolution = 6
    ob = bpy.data.objects.new(name, cu)
    ob.location = (x, y, z * 1000)  # layers far apart: a bevel is a tube that rises as high as it is wide
    ob.data.materials.append(mat("m%.3f%.3f%.3f" % rgb, rgb))
    bpy.context.scene.collection.objects.link(ob)
    return ob

def bounds(ob):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()  # the real geometry, bevel included (a curve's bound_box leaves the bevel out)
    xs = [v.co[0] for v in me.vertices]
    ys = [v.co[1] for v in me.vertices]
    ev.to_mesh_clear()
    return min(xs), min(ys), max(xs), max(ys)

def camera(w, h):
    """An orthographic camera looking down, 1 Blender unit = 1 pixel, the image's top-left at (0, 0), y up = image up."""
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    cam.ortho_scale = max(w, h)
    ob = bpy.data.objects.new("cam", cam)
    cam.clip_end = 100000
    ob.location = (w / 2, -h / 2, 50000)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.scene.camera = ob
    sc = bpy.context.scene
    sc.render.resolution_x = w
    sc.render.resolution_y = h

def render(name):
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ 1. the upright letter sheet
CHARS = [chr(c) for c in range(32, 127)]

def glyph_cell(ch, em, stroke):
    """Size of one glyph's cell (ink box incl. the stroke) and where the pen origin sits in it, measured from Blender."""
    ob = text(ch, em, WHITE, 0, 0, 0, bevel=stroke, name="probe")
    x0, y0, x1, y1 = bounds(ob)
    bpy.data.objects.remove(ob)
    return x0, y0, x1, y1

def pack(cells, side, pad):
    """Shelf packing, tallest first. Returns {ch: (x, y)} (top-left, y down) or None when it does not fit."""
    order = sorted(cells, key=lambda c: -(cells[c][3] - cells[c][1]))
    x, y, shelf = pad, pad, 0
    at = {}
    for ch in order:
        w = math.ceil(cells[ch][2] - cells[ch][0]) + 2
        h = math.ceil(cells[ch][3] - cells[ch][1]) + 2
        if x + w + pad > side:
            x, y, shelf = pad, y + shelf + pad, 0
        if y + h + pad > side:
            return None
        at[ch] = (x, y, w, h)
        x += w + pad
        shelf = max(shelf, h)
    return at

def letter_sheet():
    fresh()
    side, pad = 1024, 3
    em = 128
    while True:
        stroke = em * 0.10
        cells = {}
        for ch in CHARS:
            if ch == " ":
                continue
            cells[ch] = glyph_cell(ch, em, stroke)
        at = pack(cells, side, pad)
        if at is not None:
            break
        em -= 4
    glyphs = {}
    for ch, (x, y, w, h) in at.items():
        x0, y0, x1, y1 = cells[ch]
        # place the glyph so its ink box's top-left lands on the cell's top-left (+1 px margin)
        ox, oy = x + 1 - x0, -(y + 1) - y1
        text(ch, em, INK, ox, oy, 0.0, bevel=stroke, name="ink_" + ch)
        text(ch, em, WHITE, ox, oy, 0.5, name="fill_" + ch)
        # offsets in em units from the pen origin on the baseline to the cell's top-left (y down)
        glyphs[str(ord(ch))] = {
            "x": x, "y": y, "w": w, "h": h,
            "ox": (x0 - 1) / em, "oy": -(y1 + 1) / em,
            "adv": ADVANCE(ch),
        }
    glyphs[str(ord(" "))] = {"x": 0, "y": 0, "w": 0, "h": 0, "ox": 0, "oy": 0, "adv": ADVANCE(" ")}
    camera(side, side)
    render("letters.png")
    return {"size": side, "em": em, "stroke": 0.10, "ascent": ASCENT, "descent": DESCENT, "cap": CAP,
            "glyphs": glyphs}

# ------------------------------------------------------------------ 2. the leaned countdown numbers
def count_numbers():
    out = {}
    for n in ("3", "2", "1"):
        fresh()
        side = 1024
        em = 880
        outline = 0.03 * em
        probe = text(n, em, WHITE, 0, 0, 0, shear=LEAN, bevel=outline, name="probe")
        x0, y0, x1, y1 = bounds(probe)
        bpy.data.objects.remove(probe)
        w, h = x1 - x0, y1 - y0
        ox, oy = (side - w) / 2 - x0, -(side - h) / 2 - y1
        text(n, em, INK, ox, oy, 0.0, shear=LEAN, bevel=outline, name="ink")
        text(n, em, WHITE, ox, oy, 0.5, shear=LEAN, name="fill")
        camera(side, side)
        render("count_%s.png" % n)
        out[n] = {"size": side, "em": em, "inkW": w, "inkH": h, "cap": CAP}
    return out

# ------------------------------------------------------------------ 3. TUSSLE!'s letters
def tussle():
    fresh()
    side, pad = 1024, 6
    em = 300
    outline = 0.04 * em
    sx, sy = 0.05 * em, -0.06 * em          # the block shadow: right and down
    letters = ["T", "U", "S", "L", "E", "!"]
    cells = {}
    for ch in letters:
        probe = text(ch, em, WHITE, 0, 0, 0, shear=LEAN, bevel=outline, name="probe")
        x0, y0, x1, y1 = bounds(probe)
        bpy.data.objects.remove(probe)
        cells[ch] = (x0, y0 + sy, x1 + sx, y1)  # the shadow widens the cell right and down
    at = pack(cells, side, pad)
    assert at, "TUSSLE! letters do not fit"
    out = {}
    for ch, (x, y, w, h) in at.items():
        x0, y0, x1, y1 = cells[ch]
        ox, oy = x + 1 - x0, -(y + 1) - y1
        text(ch, em, INK, ox + sx, oy + sy, 0.0, shear=LEAN, bevel=outline, name="shadow_ink")
        text(ch, em, GREEN, ox + sx, oy + sy, 0.2, shear=LEAN, name="shadow")
        text(ch, em, INK, ox, oy, 0.4, shear=LEAN, bevel=outline, name="ink")
        text(ch, em, WHITE, ox, oy, 0.6, shear=LEAN, name="fill")
        out[ch] = {"x": x, "y": y, "w": w, "h": h, "ox": (x0 - 1) / em, "oy": -(y1 + 1) / em, "adv": ADVANCE(ch)}
    camera(side, side)
    render("tussle.png")
    return {"size": side, "em": em, "glyphs": out}

# ------------------------------------------------------------------ 4. the crown and the bot silhouette (curves)
def poly(points, rgb, z, bevel=0.0, name="p"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for i, (x, y) in enumerate(points):
        sp.points[i].co = (x, y, 0, 1)
    sp.use_cyclic_u = True
    if bevel > 0:
        cu.bevel_depth = bevel
        cu.bevel_resolution = 6
    ob = bpy.data.objects.new(name, cu)
    ob.location = (0, 0, z * 1000)
    ob.data.materials.append(mat("m%.3f%.3f%.3f" % rgb, rgb))
    bpy.context.scene.collection.objects.link(ob)
    return ob

def circle_pts(cx, cy, r, n=48, a0=0.0, a1=2 * math.pi):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

def crown():
    fresh()
    side = 256
    # a flat three-point crown, the mock's shape: a band with three peaks, the middle one tallest
    pts = [(40, -200), (216, -200), (216, -150), (232, -70), (182, -112), (128, -44), (74, -112), (24, -70), (40, -150)]
    poly(pts, INK, 0.0, bevel=10, name="ink")
    poly(pts, GOLD, 0.5, name="fill")
    camera(side, side)
    render("crown.png")

def silhouette():
    fresh()
    side = 256
    head = circle_pts(128, -98, 50)
    shoulders = [(36, -256)] + circle_pts(128, -256, 92, 32, 0.0, math.pi)[::-1][::-1] + [(220, -256)]
    shoulders = [(36, -256)] + [(128 + 92 * math.cos(a), -250 + 92 * math.sin(a) * 0.9)
                                 for a in [math.pi * i / 32 for i in range(33)]][::-1] + [(220, -256)]
    poly(head, GREY_DARK, 0.0, bevel=6, name="head_ink")
    poly(head, GREY, 0.5, name="head")
    poly(shoulders, GREY_DARK, 0.0, bevel=6, name="body_ink")
    poly(shoulders, GREY, 0.5, name="body")
    camera(side, side)
    render("bot_silhouette.png")

# ------------------------------------------------------------------ 5. the fallback-face comparison (step 2)
def compare():
    fresh()
    roblox_fonts = None
    for base in (os.path.expandvars(r"%LOCALAPPDATA%\Roblox\Versions"),):
        if os.path.isdir(base):
            for v in sorted(os.listdir(base)):
                p = os.path.join(base, v, "content", "fonts")
                if os.path.isfile(os.path.join(p, "FredokaOne-Regular.ttf")):
                    roblox_fonts = p
    faces = [("Lilita One", LILITA)]
    if roblox_fonts:
        faces.append(("Fredoka One", os.path.join(roblox_fonts, "FredokaOne-Regular.ttf")))
        faces.append(("Builder Sans ExtraBold", os.path.join(roblox_fonts, "BuilderSans-ExtraBold.otf")))
    strings = ["BOT Granite Junior 2", "Kairo", "xX_Shadow_Xx", "YOU KO BOT Rook", "18 / 25 STANDING", "NEXT ROUND 0:08"]
    sizes = [15, 20, 27]
    w, h = 1800, 40 + len(faces) * (len(sizes) * 120 + 60)
    bg = poly([(0, 0), (w, 0), (w, -h), (0, -h)], (0.42, 0.55, 0.72), -1.0, name="sky")
    y = -40
    for label, path in faces:
        text(label, 22, INK, 20, y - 22, 0.5, name="label")
        y -= 50
        for s in sizes:
            x = 20
            for st in strings:
                text(st, s, INK, x, y - s, 0.0, path=path, bevel=s / 10, name="ink")
                text(st, s, WHITE, x, y - s, 0.5, path=path, name="fill")
                x += 290
            y -= 120 // 3 + s
        y -= 30
    camera(w, h)
    render("compare_faces.png")

# ------------------------------------------------------------------ run
sheet = letter_sheet()
counts = count_numbers()
tus = tussle()
crown()
silhouette()
compare()
data = {"letters": sheet, "count": counts, "tussle": tus}
with open(os.path.join(OUT, "sheet.json"), "w") as f:
    json.dump(data, f, indent=1)

# The Luau copy the game reads (generated: never edit by hand; asset ids are filled in after the upload).
def lua_num(v):
    return ("%.4f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)

lines = ["--!strict", "-- LilitaSheet - GENERATED by design/hud/area1_art/render_lettering.py (Blender). Do not edit by hand,",
         "-- except the Image ids, which are filled in once the pictures are uploaded (an empty id = not uploaded yet: the",
         "-- game then draws the words in Candy's Roblox face). Rectangles are in sheet pixels; ox/oy are the offset, in em,",
         "-- from the pen on the baseline to the glyph's cell's top-left (y down); adv is the font's own advance, in em.", "",
         "export type Glyph = { x: number, y: number, w: number, h: number, ox: number, oy: number, adv: number }", "",
         "return {"]
L = sheet
lines.append('\tImage = "", -- the upright sheet, %dx%d' % (L["size"], L["size"]))
lines.append("\tSize = %d," % L["size"])
lines.append("\tEm = %d, -- the letter size the sheet was rendered at, in sheet pixels" % L["em"])
lines.append("\tStroke = %s, -- the ink stroke, as a share of the letter size" % lua_num(L["stroke"]))
lines.append("\tAscent = %s," % lua_num(L["ascent"]))
lines.append("\tDescent = %s," % lua_num(L["descent"]))
lines.append("\tCap = %s," % lua_num(L["cap"]))
lines.append("\tGlyphs = {")
for code in sorted(L["glyphs"], key=int):
    g = L["glyphs"][code]
    lines.append("\t\t[%s] = { x = %d, y = %d, w = %d, h = %d, ox = %s, oy = %s, adv = %s }, -- %s" % (
        code, g["x"], g["y"], g["w"], g["h"], lua_num(g["ox"]), lua_num(g["oy"]), lua_num(g["adv"]),
        repr(chr(int(code)))))
lines.append("\t} :: { [number]: Glyph },")
lines.append("\t-- the leaned countdown numbers, one image each (ink box in image pixels, centred in the image)")
lines.append("\tCount = {")
for n in ("3", "2", "1"):
    c = counts[n]
    lines.append('\t\t["%s"] = { Image = "", Size = %d, InkW = %s, InkH = %s },' % (n, c["size"], lua_num(c["inkW"]),
                                                                                    lua_num(c["inkH"])))
lines.append("\t},")
lines.append("\t-- TUSSLE!'s six leaned letters on one sheet, with their green block shadow")
lines.append('\tTussle = {\n\t\tImage = "",\n\t\tSize = %d,\n\t\tEm = %d,\n\t\tGlyphs = {' % (tus["size"], tus["em"]))
for ch, g in tus["glyphs"].items():
    lines.append('\t\t\t["%s"] = { x = %d, y = %d, w = %d, h = %d, ox = %s, oy = %s, adv = %s },' % (
        ch, g["x"], g["y"], g["w"], g["h"], lua_num(g["ox"]), lua_num(g["oy"]), lua_num(g["adv"])))
lines.append("\t\t} :: { [string]: Glyph },\n\t},")
lines.append('\tCrown = "",\n\tBotSilhouette = "",')
lines.append("}")
with open(os.path.join(ROOT, "src", "shared", "Config", "LilitaSheet.luau"), "w", newline="\n") as f:
    f.write("\n".join(lines) + "\n")
print("LETTERING DONE em=%d" % sheet["em"])
