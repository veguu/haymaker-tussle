"""The waterfalls IN THE GAME, for every suite map (map2s-3, 2026-11-28: Map 2 "The Old Quarry" piece 2; Map 1 on the
owner's yes). Writes the Luau that builds ServerStorage.HT_Maps.<Name>.HT_Waterfalls in Edit through the Studio MCP:

    python studio_falls.py quarry_game Quarry     -> out/suite/quarry_game/studio_falls.luau
    python studio_falls.py meadow_catch Meadow    -> out/suite/meadow_catch/studio_falls.luau (Map 1: its landmarks.json
                                                     has the fall WITH its catch; meadow_falls/ has it without)

The approved look is quarry_falls.py's Blender preview (owner 2026-11-26: "make the animations vivid, and it should be
clear. like you should clearly see the waterfall in the distance once its built in roblox studios"). From each fall
in the build's landmarks.json "falls" (lip `top`, flat direction `out`, `length`, `width`, `stream`, `catch` = the
pool's height in the catch island below; arena-local, Roblox axes):

  - three camera-facing curved Beams (one Bezier each, Segments 16): the BODY, 1.6x the data width fanning 2.4x as it
    falls, aqua streaks with bright bands running down (fall_body.png, falls_textures.py: drawn TALL, a Beam runs an
    image's Y along its length), and the FRONT, narrower,
    whiter and faster (fall_front.png), drawn a stud nearer the camera (ZOffset) so the two never swap order, and a
    soft additive HALO behind them (what makes them read through the haze from the arena). Nearly
    opaque down to the pool when it has a catch; without one (the cracks) they thin out toward the end;
  - ParticleEmitters on small invisible parts: foam tipping over the lip, spray off it, and where it lands a churning
    foam ring, a mist cloud boiling up, splash drops and ripple rings (FxKit's Smoke / Glow / Circle: no upload);
  - the stream to the lip: a flat Beam lying on the stream mesh, scrolling the body texture slowly.

Names: everything sits in the Folder HT_Waterfalls and starts with "Fall_" or "Mist_" (the owner's admin panel's
waterfall look check finds them by that). PHONE PATH: the parts whose names end "_PhoneOff" (spray, splash drops,
ripples) are in the map's MapEnvironments phoneHide, so phones never draw them; Roblox also draws fewer particles
below graphics quality 4. Particles keep emitting in Play only (rate emission does not run in Edit).

The textures' ids come from out/suite/falls_game/upload_ids.json ("fall_body", "fall_front"; uploaded 2026-11-28 on
the owner's yes: a Beam draws an EditableImage as a plain sheet, so there is no no-upload preview). Re-running
replaces the map's HT_Waterfalls only; nothing else in the map is touched.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUTS = os.path.join(HERE, "..", "out", "suite")
TEX_IDS = os.path.join(OUTS, "falls_game", "upload_ids.json")
FX = {  # FxKit.Tex (src/client/Fx/FxKit.luau): already in the game
    "Smoke": "rbxassetid://97818702295807",  # flipbook 4 x 4, a puff fraying into wisps
    "Glow": "rbxassetid://119052464621710",  # a soft round glow
    "Circle": "rbxassetid://75527705961320",  # a circle outline, a thinner one inside
}

# the look, tuned on screen in the game (map2s-3): lit by the scene (LightInfluence 0.55) the golden sun blew the
# sheets out to flat white; unlit (0) with a little glow and Brightness they show the aqua and the streaks.
# A positive TextureSpeed runs from Attachment0 (the lip) to Attachment1 (the pool): measured, the water falls.
BODY = {"colour": [(0, (214, 244, 252)), (0.12, (120, 206, 230)), (0.82, (150, 222, 240)), (1, (236, 250, 255))],
        "light": 0.4, "influence": 0, "bright": 2.3, "length": 40, "speed": 1.6}
FRONT = {"colour": [(0, (255, 255, 255)), (1, (240, 252, 255))], "light": 0.7, "influence": 0, "bright": 3.0,
         "length": 30, "speed": 3.0}
# the HALO: a soft glow round each fall (FxKit Glow stretched over the whole drop, additive). From the arena's north
# edge at ~1100 studs it lifted the flooded pit's falls from 42 to 56 levels over the rock behind (q10, measured);
# close up it reads as spray mist round the sheet.
HALO = {"colour": (225, 248, 255), "light": 1, "bright": 2, "w0": 2.2, "w1": 1.8, "tr": (0, 0.75, 1, 0.6)}


def v3(p):
    return "V(%.2f, %.2f, %.2f)" % tuple(p)


def add(a, b, k=1.0):
    return [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]


def geometry(f):
    """The arcs and spots of one fall, arena-local (quarry_falls.py's numbers)."""
    top = list(f["top"])
    ox, oz = f["out"]
    n = math.hypot(ox, oz)
    out = [ox / n, 0.0, oz / n]
    w, kind, catch = f["width"], f["kind"], f.get("catch")
    L = (top[1] - catch) if catch is not None else f["length"]
    if kind == "edge":
        arc, fan, wid = 7.0 + w * 0.5, 1.4, w * 1.6
    elif kind == "crack":
        arc, fan, wid = 2.0, 0.8, w * 1.3
    else:
        arc, fan, wid = 1.5, 0.5, w * 1.3
    g = {"top": top, "out": out, "kind": kind, "catch": catch, "L": L, "arc": arc, "fan": fan, "wid": wid}
    g["hit"] = add(top, out, arc + 0.6)
    g["hit"][1] = top[1] - L
    g["bw"] = wid * (1 + fan)  # its width where it lands
    return g


def ns(*k):
    return "NumberSequence.new({" + ", ".join("NumberSequenceKeypoint.new(%g, %g)" % (k[i], k[i + 1]) for i in range(0, len(k), 2)) + "})"


def cs(stops):
    return "ColorSequence.new({" + ", ".join("ColorSequenceKeypoint.new(%g, Color3.fromRGB(%d, %d, %d))" % ((t,) + c) for t, c in stops) + "})"


def fall_lua(i, f):
    g = geometry(f)
    top, out, L, arc, wid, fan, bw = g["top"], g["out"], g["L"], g["arc"], g["wid"], g["fan"], g["bw"]
    caught = g["catch"] is not None
    edge = g["kind"] == "edge"
    seg = 16 if edge else 8
    lines = [f"-- fall {i}: {g['kind']}, {f.get('island') or 'crack'}, drop {L:.1f}, width {wid:.1f} -> {bw:.1f}"]
    # the two sheets: Bezier from just past the lip (leaving flat along `out`) to where it lands (arriving straight down)
    for layer, P in (("Body", BODY), ("Front", FRONT)):
        front = layer == "Front"
        push = 0.9 if front else 0.0
        ln = L * ((0.99 if caught else 0.92) if front else 1.0)
        w0 = wid * (0.72 if front else 1.0)
        w1 = w0 * (1 + fan * (0.9 if front else 1.0))
        a0 = add(top, out, 0.6 + push)
        a1 = add(top, out, arc + 0.6 + push)
        a1[1] = top[1] - ln
        if caught:
            tr = (0, 0.15, 0.8, 0.22, 1, 0.85) if front else (0, 0.04, 0.85, 0.08, 0.96, 0.3, 1, 0.8)
        else:
            tr = (0, 0.2, 0.45, 0.35, 1, 1) if front else (0, 0.08, 0.55, 0.15, 1, 1)
        lines.append(
            f'beam("Fall_{i}_{layer}", {v3(a0)}, {v3(out)}, {v3(a1)}, {arc * 1.1:.2f}, {ln * 0.32:.2f}, {w0:.2f}, {w1:.2f}, '
            f'{seg}, {ns(*tr)}, {cs(P["colour"])}, TEX.{layer}, {P["length"]}, {P["speed"] * (1.0 if edge else 0.8):g}, '
            f'{P["light"]}, {P["influence"]}, {P["bright"]}, {1 if front else 0})'
        )
        if not front:
            lines.append(f'halo("Fall_{i}_Halo", "Fall_{i}_Body", {w0 * HALO["w0"]:.2f}, {w1 * HALO["w1"]:.2f}, {ns(*HALO["tr"])})')
    # the stream to the lip: a flat beam lying on the stream mesh
    if f.get("stream"):
        s0, s1 = f["stream"][0], add(f["stream"][1], out, 0.8)
        s0 = [s0[0], s0[1] + 0.35, s0[2]]
        s1 = [s1[0], s1[1] + 0.35, s1[2]]
        lines.append(f'stream("Fall_{i}_Stream", {v3(s0)}, {v3(s1)}, 7.5)')
    k = 1.0 if edge else 0.5
    # foam tipping over the lip, and (not on phones) spray kicked out from it
    lip = add(top, out, 0.9)
    lip[1] += 0.4
    lines.append(f'local lip = spot("Fall_{i}_Lip", {v3(lip)}, {v3(out)}, Vector3.new({wid * 0.9:.2f}, 0.6, 1.5))')
    lines.append(
        f'emit("LipFoam", lip, {{tex = TEX.Smoke, flip = true, colour = Color3.fromRGB(255, 255, 255), light = 0.35, '
        f"size = {ns(0, 1.6 * k, 1, 3.6 * k)}, transparency = {ns(0, 0.15, 0.7, 0.35, 1, 1)}, life = NumberRange.new(0.8, 1.2), "
        f"rate = {14 if edge else 5}, speed = NumberRange.new(4, 7), spread = Vector2.new(25, 25), dir = Enum.NormalId.Front, "
        f"accel = Vector3.new(0, -30, 0), box = true}})"
    )
    lines.append(f'local spray = spot("Fall_{i}_Spray_PhoneOff", {v3(lip)}, {v3(out)}, Vector3.new({wid * 0.8:.2f}, 0.6, 1.5))')
    lines.append(
        f'emit("Spray", spray, {{tex = TEX.Glow, colour = Color3.fromRGB(236, 250, 255), light = 0.3, emission = 0.4, '
        f"size = {ns(0, 0.5 * k, 1, 0.2 * k)}, transparency = {ns(0, 0.1, 1, 0.8)}, life = NumberRange.new(0.6, 1), "
        f"rate = {16 if edge else 6}, speed = NumberRange.new(9, 14), spread = Vector2.new(35, 35), dir = Enum.NormalId.Front, "
        f"accel = Vector3.new(0, -60, 0), box = true}})"
    )
    if caught:
        # where it plunges into the pool: churning foam, mist boiling up, splash drops, ripples spreading
        hit = add(g["hit"], [0, 0.4, 0])
        s = bw / 38.0
        lines.append(f'local pool = spot("Fall_{i}_Pool", {v3(hit)}, {v3(out)}, Vector3.new({bw * 0.75:.2f}, 0.6, {bw * 0.4:.2f}))')
        lines.append(
            f'emit("Foam", pool, {{tex = TEX.Smoke, flip = true, colour = Color3.fromRGB(255, 255, 255), light = 0.35, '
            f"size = {ns(0, 3.5 * s, 1, 8 * s)}, transparency = {ns(0, 0.1, 0.6, 0.3, 1, 1)}, life = NumberRange.new(0.9, 1.4), "
            f"rate = 16, speed = NumberRange.new(3, 7), spread = Vector2.new(70, 70), accel = Vector3.new(0, -6, 0), box = true}})"
        )
        lines.append(f'local mist = spot("Mist_{i}_Pool", {v3(hit)}, {v3(out)}, Vector3.new({bw * 0.6:.2f}, 0.6, {bw * 0.35:.2f}))')
        lines.append(
            f'emit("Mist", mist, {{tex = TEX.Smoke, flip = true, colour = Color3.fromRGB(246, 252, 255), light = 0.45, emission = 0.25, '
            f"size = {ns(0, 9 * s, 1, 28 * s)}, transparency = {ns(0, 1, 0.12, 0.3, 0.6, 0.55, 1, 1)}, life = NumberRange.new(4, 5.5), "
            f"rate = 4, speed = NumberRange.new(8, 13), spread = Vector2.new(35, 35), drag = 0.5, "
            f"accel = Vector3.new({out[0] * 1.5:.2f}, 1.5, {out[2] * 1.5:.2f}), box = true}})"
        )
        lines.append(f'local splash = spot("Fall_{i}_Splash_PhoneOff", {v3(hit)}, {v3(out)}, Vector3.new({bw * 0.7:.2f}, 0.6, {bw * 0.35:.2f}))')
        lines.append(
            f'emit("Drops", splash, {{tex = TEX.Glow, colour = Color3.fromRGB(230, 248, 255), light = 0.3, emission = 0.3, '
            f"size = {ns(0, 0.9 * s, 1, 0.4 * s)}, transparency = {ns(0, 0.1, 1, 0.7)}, life = NumberRange.new(0.7, 1.1), "
            f"rate = 12, speed = NumberRange.new(14, 22), spread = Vector2.new(30, 30), accel = Vector3.new(0, -70, 0), box = true}})"
        )
        rip = add(g["hit"], [0, 0.25, 0])
        lines.append(f'local rip = spot("Fall_{i}_Ripples_PhoneOff", {v3(rip)}, {v3(out)}, Vector3.new(1, 0.2, 1))')
        lines.append(
            f'emit("Ripples", rip, {{tex = TEX.Circle, colour = Color3.fromRGB(235, 250, 255), light = 0.4, '
            f"size = {ns(0, bw * 0.3, 1, bw * 0.95)}, transparency = {ns(0, 0.3, 1, 1)}, life = NumberRange.new(2.4), rate = 1.3, "
            f"speed = NumberRange.new(0.01), orient = Enum.ParticleOrientation.VelocityPerpendicular, "
            f"rotation = NumberRange.new(0), spin = NumberRange.new(0)}})"
        )
    else:
        # no catch (a crack in a wall): a little mist where it breaks up
        end = add(top, out, arc + 1.0)
        end[1] = top[1] - L * 0.85
        lines.append(f'local mist = spot("Mist_{i}_End", {v3(end)}, {v3(out)}, Vector3.new({wid:.2f}, 1, {wid * 0.5:.2f}))')
        lines.append(
            f'emit("Mist", mist, {{tex = TEX.Smoke, flip = true, colour = Color3.fromRGB(246, 252, 255), light = 0.45, emission = 0.2, '
            f"size = {ns(0, 2.5, 1, 8)}, transparency = {ns(0, 1, 0.2, 0.4, 1, 1)}, life = NumberRange.new(2.5, 3.2), rate = 1.6, "
            f"speed = NumberRange.new(2, 4), spread = Vector2.new(30, 30), dir = Enum.NormalId.Bottom, drag = 0.4, box = true}})"
        )
    return "\n".join(lines)


def main():
    folder, name = sys.argv[1], sys.argv[2]
    src = os.path.join(OUTS, folder, "landmarks.json")
    falls = json.load(open(src, encoding="utf-8"))["falls"]
    ids = json.load(open(TEX_IDS, encoding="utf-8")) if os.path.exists(TEX_IDS) else {}
    body = f"rbxassetid://{ids['fall_body']}" if ids.get("fall_body") else ""
    front = f"rbxassetid://{ids['fall_front']}" if ids.get("fall_front") else ""
    blocks = "\n".join(fall_lua(i, f) for i, f in enumerate(falls, 1))
    lua = f'''-- generated by design/maps/suite/studio_falls.py from out/suite/{folder}/landmarks.json: {len(falls)} falls
-- builds ServerStorage.HT_Maps.{name}.HT_Waterfalls (replaces only that folder). Run in Edit.
local model = game:GetService("ServerStorage").HT_Maps:FindFirstChild("{name}")
assert(model, "no HT_Maps.{name}")
local CENTER = model:GetPivot().Position
local TEX = {{Body = "{body}", Front = "{front}", Smoke = "{FX['Smoke']}", Glow = "{FX['Glow']}", Circle = "{FX['Circle']}"}}
local function V(x, y, z) return Vector3.new(x, y, z) end
local HALO, HALO_LIGHT, HALO_BRIGHT = {{{HALO["colour"][0]}, {HALO["colour"][1]}, {HALO["colour"][2]}}}, {HALO["light"]}, {HALO["bright"]}
local old = model:FindFirstChild("HT_Waterfalls")
if old then old:Destroy() end
local root = Instance.new("Folder"); root.Name = "HT_Waterfalls"
local anchor = Instance.new("Part"); anchor.Name = "Fall_Anchor"
anchor.Anchored = true; anchor.CanCollide = false; anchor.CanQuery = false; anchor.CanTouch = false
anchor.Transparency = 1; anchor.CastShadow = false; anchor.Size = Vector3.one; anchor.CFrame = CFrame.new(CENTER)
anchor.Parent = root
local counts = {{beams = 0, emitters = 0, parts = 1}}
local function att(nm, at, axis, secondary)
	local a = Instance.new("Attachment"); a.Name = nm; a.Position = at
	a.Axis = axis; a.SecondaryAxis = secondary
	a.Parent = anchor
	return a
end
-- a camera-facing Bezier sheet: leaves a0 along `out` (curve0 studs), arrives at a1 from straight above (curve1)
local function beam(nm, a0, out, a1, curve0, curve1, w0, w1, seg, tr, col, tex, len, speed, light, influence, bright, z)
	local side = Vector3.yAxis:Cross(out).Unit
	local b = Instance.new("Beam"); b.Name = nm
	b.Attachment0 = att(nm .. "_A", a0, out, Vector3.yAxis)
	b.Attachment1 = att(nm .. "_B", a1, -Vector3.yAxis, out)
	b.CurveSize0 = curve0; b.CurveSize1 = curve1
	b.Width0 = w0; b.Width1 = w1; b.FaceCamera = true; b.Segments = seg
	b.Transparency = tr; b.Color = col
	b.Texture = tex; b.TextureMode = Enum.TextureMode.Wrap; b.TextureLength = len; b.TextureSpeed = speed
	b.LightEmission = light; b.LightInfluence = influence; b.Brightness = bright; b.ZOffset = z
	b.Parent = anchor
	counts.beams += 1
	return b, side
end
-- the halo: a soft additive glow on the body's own path (FxKit Glow stretched once over the drop)
local function halo(nm, bodyName, w0, w1, tr)
	local body = anchor:FindFirstChild(bodyName)
	local b = Instance.new("Beam"); b.Name = nm
	b.Attachment0 = body.Attachment0; b.Attachment1 = body.Attachment1
	b.CurveSize0 = body.CurveSize0; b.CurveSize1 = body.CurveSize1
	b.Width0 = w0; b.Width1 = w1; b.FaceCamera = true; b.Segments = body.Segments
	b.Transparency = tr; b.Color = ColorSequence.new(Color3.fromRGB(HALO[1], HALO[2], HALO[3]))
	b.Texture = TEX.Glow; b.TextureMode = Enum.TextureMode.Stretch; b.TextureLength = 1; b.TextureSpeed = 0
	b.LightEmission = HALO_LIGHT; b.LightInfluence = 0; b.Brightness = HALO_BRIGHT; b.ZOffset = -1
	b.Parent = anchor
	counts.beams += 1
end
-- the stream: a flat beam lying on the water, width across the flow
local function stream(nm, a0, a1)
	local dir = (a1 - a0).Unit
	local side = Vector3.yAxis:Cross(dir).Unit
	local b = Instance.new("Beam"); b.Name = nm
	b.Attachment0 = att(nm .. "_A", a0, dir, side)
	b.Attachment1 = att(nm .. "_B", a1, dir, side)
	b.Width0 = 7.5; b.Width1 = 7.5; b.FaceCamera = false; b.Segments = 1
	b.Transparency = NumberSequence.new({{NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.2, 0.3), NumberSequenceKeypoint.new(1, 0.25)}})
	b.Color = ColorSequence.new(Color3.fromRGB(120, 206, 228))
	b.Texture = TEX.Body; b.TextureMode = Enum.TextureMode.Wrap; b.TextureLength = 30; b.TextureSpeed = 0.9
	b.LightEmission = 0.2; b.LightInfluence = 0; b.Brightness = 1.4; b.ZOffset = 0.2
	b.Parent = anchor
	counts.beams += 1
end
-- an invisible emitter part (Box shape: particles start anywhere in it), its front along `out`
local function spot(nm, at, out, size)
	local p = Instance.new("Part"); p.Name = nm
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false; p.CastShadow = false
	p.Transparency = 1; p.Size = size; p.CFrame = CFrame.lookAlong(CENTER + at, out)
	p.Parent = root
	counts.parts += 1
	return p
end
-- every property set (LightInfluence explicitly: SYMPTOMS, particles in depth)
local function emit(nm, parent, p)
	local e = Instance.new("ParticleEmitter"); e.Name = nm
	e.Texture = p.tex; e.Color = ColorSequence.new(p.colour); e.LightInfluence = p.light or 0.6
	e.LightEmission = p.emission or 0; e.Brightness = 1
	e.Size = p.size; e.Transparency = p.transparency; e.Lifetime = p.life; e.Rate = p.rate or 0
	e.Speed = p.speed or NumberRange.new(0); e.SpreadAngle = p.spread or Vector2.zero
	e.EmissionDirection = p.dir or Enum.NormalId.Top; e.Acceleration = p.accel or Vector3.zero; e.Drag = p.drag or 0
	e.Rotation = p.rotation or NumberRange.new(0, 360); e.RotSpeed = p.spin or NumberRange.new(-40, 40)
	e.Orientation = p.orient or Enum.ParticleOrientation.FacingCamera; e.LockedToPart = false; e.ZOffset = 0
	if p.flip then e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4; e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot end
	if p.box then e.Shape = Enum.ParticleEmitterShape.Box; e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume end
	e.Parent = parent
	counts.emitters += 1
	return e
end
{blocks}
root.Parent = model
return string.format("{name}.HT_Waterfalls: %d falls, %d beams, %d emitters, %d parts; textures %s / %s", {len(falls)},
	counts.beams, counts.emitters, counts.parts, TEX.Body ~= "" and "uploaded" or "none yet", TEX.Front ~= "" and "uploaded" or "none yet")
'''
    path = os.path.join(OUTS, folder, "studio_falls.luau")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(lua)
    print(path, len(lua), "bytes,", len(falls), "falls")
    for i, f in enumerate(falls, 1):
        g = geometry(f)
        print(f"  {i} {g['kind']:5} drop {g['L']:6.1f} width {g['wid']:5.1f} -> {g['bw']:5.1f} catch {g['catch']}")


if __name__ == "__main__":
    main()
