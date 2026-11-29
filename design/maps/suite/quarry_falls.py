"""Map 2's waterfalls, ANIMATED, in the owner's live Blender (map2-7, 2026-11-26). Run inside his Blender on an open
Quarry build (execute_blender_code: exec this file; set FALLS_FROM to a build folder whose landmarks.json has the
falls, else the open file's folder):

  owner: "make waterfall better, make it have actual animations", then "also make the animations vivid, and it
  should be clear. like you should clearly see the waterfall in the distance once its built in roblox studios".

Every fall in DATA["falls"] (quarry.py fall_data: lip, outward direction, length, width, stream) becomes:
  - two sheets of water arcing off the lip and fanning out as they drop (a bright body and a faster, whiter front
    layer), their streaks running down without a jump when the loop restarts (the Wave texture's phase is keyed by
    whole turns over the scene's loop), near-white with a little glow so it reads far away, nearly opaque until the
    last stretch where it breaks into mist;
  - churning foam where it tips over, spray kicked out from the lip, and a big mist cloud billowing at the bottom
    (every cycle a whole number of times per loop, so nothing pops when the loop restarts);
  - the stream over the rim, flowing to the lip.
The build's static fall meshes (Water_Fall / Water_Mist / Water_Stream, if any) are hidden, not deleted.
Never saves the file. Safe to run again (it rebuilds its own collection).
"""
import json
import math
import os
import random

import bpy
import bmesh
from mathutils import Vector

SRC = globals().get("FALLS_FROM") or os.path.dirname(bpy.data.filepath)
FALLS = json.load(open(os.path.join(SRC, "landmarks.json"), encoding="utf-8"))["falls"]
sc = bpy.context.scene
F0, F1 = sc.frame_start, sc.frame_end
LOOP = F1 - F0 + 1  # frames in the scene's loop (the derrick's swing: 16 s at 24 fps)
FPS = sc.render.fps
rng = random.Random(7)


def lin(c):
    return tuple((v / 255.0) ** 2.2 for v in c) + (1.0,)


def B(p):  # arena-local Roblox (x, y, z) -> Blender
    return Vector((p[0], -p[2], p[1]))


def coll(name):
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    c = bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c


def fcurves_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if getattr(act, "layers", None):
        return [c for lay in act.layers for st in lay.strips for cb in st.channelbags for c in cb.fcurves]
    return list(act.fcurves)


def finish(idb, interp="LINEAR", cyclic=True):
    for fc in fcurves_of(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
        if cyclic and not fc.modifiers:
            fc.modifiers.new("CYCLES")


# --- materials ------------------------------------------------------------------------------------------------------
def water_mat(name, turns, body_rgb, light_rgb, alpha_lo, glow, fade_from, streak_scale=9.0, band_scale=5.0):
    """Running water: bright streaks along the flow (a Noise stretched down the sheet) times bands that run down it
    (a Wave whose phase turns `turns` whole times per loop: no jump at the restart), aqua to near-white, a little
    glow, nearly opaque down to `fade_from` of its length, then thinning to nothing."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.25
    N = nt.nodes.new
    tc, sep = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    st_map = N("ShaderNodeMapping")
    st_map.inputs["Scale"].default_value = (streak_scale, 0.35, 1.0)
    nt.links.new(tc.outputs["UV"], st_map.inputs["Vector"])
    noise = N("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.0
    noise.inputs["Detail"].default_value = 3.0
    nt.links.new(st_map.outputs["Vector"], noise.inputs["Vector"])
    streak = N("ShaderNodeMapRange")
    streak.inputs["From Min"].default_value, streak.inputs["From Max"].default_value = 0.38, 0.66
    streak.inputs["To Min"].default_value, streak.inputs["To Max"].default_value = 0.35, 1.0
    nt.links.new(noise.outputs["Fac"], streak.inputs["Value"])
    wave = N("ShaderNodeTexWave")
    wave.name = "Flow"
    wave.wave_type, wave.bands_direction = "BANDS", "Y"
    wave.inputs["Scale"].default_value = band_scale
    wave.inputs["Distortion"].default_value = 5.0
    wave.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["UV"], wave.inputs["Vector"])
    pulse = N("ShaderNodeMapRange")
    pulse.inputs["From Min"].default_value, pulse.inputs["From Max"].default_value = 0.2, 0.9
    pulse.inputs["To Min"].default_value, pulse.inputs["To Max"].default_value = 0.55, 1.0
    nt.links.new(wave.outputs["Fac"], pulse.inputs["Value"])
    body = N("ShaderNodeMath")
    body.operation = "MULTIPLY"
    nt.links.new(streak.outputs[0], body.inputs[0])
    nt.links.new(pulse.outputs[0], body.inputs[1])
    col = N("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs["A"].default_value, col.inputs["B"].default_value = lin(body_rgb), lin(light_rgb)
    nt.links.new(body.outputs[0], col.inputs["Factor"])
    nt.links.new(col.outputs["Result"], p.inputs["Base Color"])
    nt.links.new(col.outputs["Result"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = glow
    a_mix = N("ShaderNodeMapRange")  # alpha from the body: alpha_lo .. 1
    a_mix.inputs["To Min"].default_value, a_mix.inputs["To Max"].default_value = alpha_lo, 1.0
    nt.links.new(body.outputs[0], a_mix.inputs["Value"])
    fade = N("ShaderNodeMapRange")  # v runs 0 at the lip to 1 at the bottom (the sheets' UVs)
    fade.inputs["From Min"].default_value, fade.inputs["From Max"].default_value = fade_from, 1.0
    fade.inputs["To Min"].default_value, fade.inputs["To Max"].default_value = 1.0, 0.0
    nt.links.new(sep.outputs["Y"], fade.inputs["Value"])
    alpha = N("ShaderNodeMath")
    alpha.operation = "MULTIPLY"
    nt.links.new(a_mix.outputs[0], alpha.inputs[0])
    nt.links.new(fade.outputs[0], alpha.inputs[1])
    nt.links.new(alpha.outputs[0], p.inputs["Alpha"])
    try:
        m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        m.blend_method = "BLEND"
    # the flow: the bands' phase turns down the sheet a whole number of times per loop
    ph = wave.inputs["Phase Offset"]
    ph.default_value = 0.0
    ph.keyframe_insert("default_value", frame=F0)
    ph.default_value = -turns * math.tau
    ph.keyframe_insert("default_value", frame=F0 + LOOP)
    finish(nt)
    return m


def puff_mat(name, rgb, glow):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = lin(rgb)
    p.inputs["Emission Color"].default_value = lin(rgb)
    p.inputs["Emission Strength"].default_value = glow
    p.inputs["Roughness"].default_value = 0.9
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(oi.outputs["Alpha"], p.inputs["Alpha"])
    try:
        m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError):
        m.blend_method = "BLEND"
    return m


SEC = FPS
BODY = water_mat("Falls_Body", 24, (96, 196, 222), (236, 250, 255), 0.62, 0.55, 0.72)
FRONT = water_mat("Falls_Front", 36, (170, 228, 242), (255, 255, 255), 0.0, 0.8, 0.6, streak_scale=14.0, band_scale=7.0)
STREAM = water_mat("Falls_Stream", 20, (80, 184, 206), (214, 244, 250), 0.7, 0.35, 2.0)
# falls that land in a catch island's pool (map2-9, owner: "i don't like how the waterfall is just disappearing in thin
# air ... make an island capturing the waterfall"): opaque all the way down into the water
BODY_C = water_mat("Falls_Body_Caught", 24, (96, 196, 222), (236, 250, 255), 0.62, 0.55, 0.97)
FRONT_C = water_mat("Falls_Front_Caught", 36, (170, 228, 242), (255, 255, 255), 0.0, 0.8, 0.95, streak_scale=14.0, band_scale=7.0)
MIST = puff_mat("Falls_Mist", (246, 252, 255), 0.6)
FOAM = puff_mat("Falls_Foam", (255, 255, 255), 0.7)


# --- geometry ---------------------------------------------------------------------------------------------------------
def sheet(name, lip, out, side, length, width, arc, fan, col, mat, push=0.0, rows=30, cols=7, seed=0):
    """A sheet of water leaving the lip: it arcs out (the square root of the drop) and fans wider as it falls; its
    edges ripple a little row to row. UV u across, v 0 at the lip to 1 at the bottom."""
    r = random.Random(seed)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    prev = None
    for j in range(rows + 1):
        s = j / rows
        c = lip + out * (arc * math.sqrt(s) + 0.6 + push) + Vector((0, 0, -length * s))
        w = width * (1.0 + fan * s)
        row = []
        for k in range(cols):
            t = k / (cols - 1) - 0.5
            edge = abs(t) * 2
            rag = (r.uniform(-0.8, 0.8) * edge * w * 0.05) if 0 < j < rows else 0.0
            row.append(bm.verts.new(c + side * (t * w + rag) + out * (-1.2 * edge * edge * s)))
        if prev:
            for k in range(cols - 1):
                f = bm.faces.new((prev[k], prev[k + 1], row[k + 1], row[k]))
                for lp, (u, v) in zip(f.loops, ((k / (cols - 1), (j - 1) / rows), ((k + 1) / (cols - 1), (j - 1) / rows), ((k + 1) / (cols - 1), s), (k / (cols - 1), s))):
                    lp[uvl].uv = (u, v)
        prev = row
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.visible_shadow = False
    return o


def strip(name, a, b, width, col, mat, lift=0.35):
    """The stream over the rim: a flat strip from a to b, v along the flow."""
    d = (b - a)
    side = Vector((-d.y, d.x, 0.0)).normalized()
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    n = 8
    prev = None
    for j in range(n + 1):
        p = a + d * (j / n) + Vector((0, 0, lift))
        row = [bm.verts.new(p - side * width / 2), bm.verts.new(p + side * width / 2)]
        if prev:
            f = bm.faces.new((prev[0], prev[1], row[1], row[0]))
            for lp, uv in zip(f.loops, ((0, (j - 1) / n * 0.5), (1, (j - 1) / n * 0.5), (1, j / n * 0.5), (0, j / n * 0.5))):
                lp[uvl].uv = uv
        prev = row
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.visible_shadow = False
    return o


def ball(name, col, mat, subdiv=2):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.visible_shadow = False
    return o


def ripple(name, col, mat):
    """A flat ring on the pool (scaled and faded by its keys)."""
    bm = bmesh.new()
    n = 24
    o_ = [bm.verts.new((math.cos(i / n * math.tau), math.sin(i / n * math.tau), 0.0)) for i in range(n)]
    i_ = [bm.verts.new((math.cos(i / n * math.tau) * 0.8, math.sin(i / n * math.tau) * 0.8, 0.0)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((o_[i], o_[j], i_[j], i_[i]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.visible_shadow = False
    return o


def cycling_puffs(prefix, col, mat, count, period_frames, start, travel, s0, s1, peak_alpha, jitter, side):
    """`count` puffs taking turns: each born at `start`, travelling `travel`, growing s0 -> s1, fading in then out;
    the period divides the loop exactly, so the cycle never pops."""
    for k in range(count):
        o = ball(f"{prefix}_{k}", col, mat, subdiv=1)
        off = side * rng.uniform(-jitter, jitter) + Vector((0, 0, rng.uniform(-jitter, jitter) * 0.4))
        t0 = F0 + int(k * period_frames / count)
        a, b = start + off, start + off + travel * rng.uniform(0.8, 1.2)
        o.location, o.scale = a, (s0, s0, s0 * 0.8)
        o.color = (1, 1, 1, 0.0)
        # keyed over one period, cycled; the phase spread by the start frame
        for f, loc, sc_, al in ((t0, a, s0, 0.0), (t0 + period_frames * 0.25, a.lerp(b, 0.25), s0 + (s1 - s0) * 0.3, peak_alpha),
                                (t0 + period_frames - 1, b, s1, 0.0)):
            o.location, o.scale, o.color = loc, (sc_, sc_, sc_ * 0.8), (1, 1, 1, al)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("color", index=3, frame=f)
        for fc in fcurves_of(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
            fc.modifiers.new("CYCLES")


# --- hide the build's static falls, build the moving ones ------------------------------------------------------------
hidden = 0
for o in bpy.data.objects:
    if any(t in o.name for t in ("_Water_Fall", "_Water_Mist", "_Water_Stream")):
        o.hide_viewport = o.hide_render = True
        hidden += 1
C = coll("Falls_Preview")
made = 0
for i, f in enumerate(FALLS):
    lip = B(f["top"])
    out = Vector((f["out"][0], -f["out"][1], 0.0)).normalized()
    side = Vector((-out.y, out.x, 0.0))
    L, w = f["length"], f["width"]
    kind = f["kind"]
    catch = f.get("catch")
    if catch is not None:
        L = lip.z - catch  # all the way down to the pool's surface
    if kind == "edge":  # vivid and wide: reads from across the map
        arc, fan, wid = 7.0 + w * 0.5, 1.4, w * 1.6
    elif kind == "crack":
        arc, fan, wid = 2.0, 0.8, w * 1.3
    else:  # trickle down a step
        arc, fan, wid = 1.5, 0.5, w * 1.3
    sheet(f"Fall_{i}_Body", lip, out, side, L, wid, arc, fan, C, BODY_C if catch is not None else BODY, seed=i)
    sheet(f"Fall_{i}_Front", lip, out, side, L * (0.99 if catch is not None else 0.92), wid * 0.72, arc, fan * 0.9, C, FRONT_C if catch is not None else FRONT, push=0.9, seed=100 + i)
    if f.get("stream"):
        a, b = B(f["stream"][0]), B(f["stream"][1])
        strip(f"Fall_{i}_Stream", a, b + out * 0.8, 7.5, C, STREAM)
    n_foam = 8 if kind == "edge" else 3
    for k in range(n_foam):  # foam churning where it tips over
        o = ball(f"Fall_{i}_Foam{k}", C, FOAM, subdiv=1)
        t = (k / max(1, n_foam - 1) - 0.5) * wid * 0.9
        base = lip + side * t + out * 0.9 + Vector((0, 0, 0.2))
        s = rng.uniform(1.1, 1.9) * (1.0 if kind == "edge" else 0.6)
        o.color = (1, 1, 1, 1.0)
        ph = rng.uniform(0, math.tau)
        cycles = rng.choice((8, 10, 12))
        for fr in range(F0, F0 + LOOP + 1, 3):
            q = (fr - F0) / LOOP * cycles * math.tau + ph
            o.location = base + Vector((0, 0, 0.55 * math.sin(q)))
            o.scale = (s * (1 + 0.25 * math.sin(q * 2)),) * 2 + (s * 0.7,)
            o.keyframe_insert("location", index=2, frame=fr)
            o.keyframe_insert("scale", frame=fr)
        finish(o)
    if catch is not None:
        # where it plunges into the pool: spray at the lip, a ring of churning foam, mist boiling up, ripples spreading
        cycling_puffs(f"Fall_{i}_Spray", C, MIST, 6, LOOP // 10, lip + out * 2.0 - Vector((0, 0, 3.0)), out * 10.0 - Vector((0, 0, 14.0)), 1.2, 4.0, 0.9, wid * 0.4, side)
        hit = lip + out * (arc + 0.6) + Vector((0, 0, -L))
        bw = wid * (1.0 + fan)  # the fall's width where it lands
        for k in range(12):
            o = ball(f"Fall_{i}_Splash{k}", C, FOAM, subdiv=1)
            a = k / 12 * math.tau
            base = hit + side * math.cos(a) * bw * 0.55 + out * math.sin(a) * bw * 0.3 + Vector((0, 0, 0.6))
            s = rng.uniform(1.6, 2.8)
            o.color = (1, 1, 1, 1.0)
            ph = rng.uniform(0, math.tau)
            cycles = rng.choice((16, 20, 24))
            for fr in range(F0, F0 + LOOP + 1, 2):
                q = (fr - F0) / LOOP * cycles * math.tau + ph
                o.location = base + Vector((0, 0, 0.9 * abs(math.sin(q))))
                o.scale = (s * (1 + 0.3 * math.sin(q * 2)),) * 2 + (s * 0.75,)
                o.keyframe_insert("location", index=2, frame=fr)
                o.keyframe_insert("scale", frame=fr)
            finish(o)
        cycling_puffs(f"Fall_{i}_Boil", C, MIST, 10, LOOP // 6, hit + Vector((0, 0, 1.0)), Vector((0, 0, 30.0)) + out * 8.0, bw * 0.25, bw * 0.8, 0.8, bw * 0.45, side)
        for k in range(3):
            o = ripple(f"Fall_{i}_Ripple{k}", C, MIST)
            per = LOOP // 8
            t0 = F0 + k * per // 3
            for fr, sc_, al in ((t0, bw * 0.45, 0.75), (t0 + per - 1, bw * 1.5, 0.0)):
                o.location = hit + Vector((0, 0, 0.25))
                o.scale = (sc_, sc_ * 0.8, 1.0)
                o.color = (1, 1, 1, al)
                o.keyframe_insert("location", frame=fr)
                o.keyframe_insert("scale", frame=fr)
                o.keyframe_insert("color", index=3, frame=fr)
            for fc in fcurves_of(o):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
                fc.modifiers.new("CYCLES")
    elif kind == "edge":
        # spray kicked out from the lip, and the mist cloud billowing where the fall breaks up
        cycling_puffs(f"Fall_{i}_Spray", C, MIST, 6, LOOP // 10, lip + out * 2.0 - Vector((0, 0, 3.0)), out * 10.0 - Vector((0, 0, 14.0)), 1.2, 4.0, 0.9, wid * 0.4, side)
        bottom = lip + out * (arc + 4.0) - Vector((0, 0, L * 0.82))
        cycling_puffs(f"Fall_{i}_Mist", C, MIST, 10, LOOP // 5, bottom, out * 14.0 - Vector((0, 0, 26.0)), wid * 0.45, wid * 1.25, 0.85, wid * 0.8, side)
    else:
        cycling_puffs(f"Fall_{i}_Mist", C, MIST, 4, LOOP // 8, lip + out * (arc + 1.0) - Vector((0, 0, L * 0.9)), out * 4.0 - Vector((0, 0, 8.0)), 1.5, 5.0, 0.7, wid * 0.4, side)
    made += 1

# a camera on the falls from the arena's north edge (the flooded pit's three)
cd = bpy.data.cameras.get("Look_Falls") or bpy.data.cameras.new("Look_Falls")
cd.lens, cd.clip_end = 28, 20000
cam = bpy.data.objects.get("Look_Falls") or bpy.data.objects.new("Look_Falls", cd)
if cam.name not in sc.collection.objects:
    sc.collection.objects.link(cam)
cam.location = Vector((-20.0, 160.0, 8.0))
cam.rotation_euler = (B((-150.0, 60.0, -1180.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
result = {"falls": made, "hidden_static": hidden, "loop_frames": LOOP, "from": SRC}
