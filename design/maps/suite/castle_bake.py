"""MAP 4's FULL PAINT BAKE, AN ISLAND A PROCESS (map4-4, 2026-12-02). One process for the whole map took about 30 s a mesh (Blender
syncs the whole scene for each of the five bakes a mesh); an island alone takes about 4 to 10.

    python castle_bake.py <out folder> [Name,Name ...]        # bakes them (default: every island but the tiltyard), four at a time
    blender -b --factory-startup -P castle_bake.py -- merge <out folder> <tiltyard's castle.blend> [<sharp folder>]
        (with a sharp folder: castle_sheets.py's repeating sheets laid on by castle_tex.py, written there)

The first writes <out>/parts/<Name>/castle.blend. The second puts every part into one <out>/castle.blend with all the textures in
<out>/textures, joins the parts' life places and island data into <out>/landmarks.json, and writes build_stats.json. The
tiltyard is approved and its paint is not touched, so its own bake (castle_tilt_paint) is reused as it is.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
ALL = "RoyalStand GreatStand OldStand FallenStand Keep Roost Abbey Village Siege Smithy Forest Bridge Far".split()


def bake(out, names):
    def one(n):
        d = os.path.join(out, "parts", n)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "build.log"), "w") as log:
            subprocess.run([BLENDER, "-b", "--factory-startup", "-t", "4", "-P", os.path.join(HERE, "castle.py"), "--", d, "--no-render", "--only", n], stdout=log, stderr=subprocess.STDOUT)
        t = open(os.path.join(d, "build.log"), errors="replace").read()
        print(n, "OK" if "BUILD DONE" in t else "FAILED", flush=True)

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, names))


def merge(out, tilt, sharp=None):
    parts_from = out
    if sharp:  # the sharp paint (castle_tex.py): the same parts, written to another folder
        out = sharp
        os.makedirs(out, exist_ok=True)
    import bpy

    sys.path.insert(0, HERE)
    import castle_push

    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    tex = os.path.join(out, "textures")
    os.makedirs(tex, exist_ok=True)
    srcs = [tilt] + sorted(glob.glob(os.path.join(parts_from, "parts", "*", "castle.blend")))
    data, tris, n, over = {}, 0, 0, []
    for s in srcs:
        with bpy.data.libraries.load(s) as (a, b):
            b.objects = [x for x in a.objects if x.startswith("Map_Castle_")]
        for o in b.objects:
            bpy.context.scene.collection.objects.link(o)
        if sharp:
            import castle_tex

            castle_tex.apply(b.objects, os.path.basename(os.path.dirname(s)), os.path.join(HERE, "..", "out", "suite", "castle_sheets"), castle_tex.records())
        for o in b.objects:
            castle_push.push_object(o)  # the stands stand past every flight (castle_push.py)
            t = sum(len(p.vertices) - 2 for p in o.data.polygons)
            tris += t
            n += 1
            if t > 19999:
                over.append(o.name)
        lm = os.path.join(os.path.dirname(s), "landmarks.json")
        if os.path.exists(lm):
            for k, v in castle_push.push_data(os.path.basename(os.path.dirname(s)), json.load(open(lm, encoding="utf-8"))).items():
                if isinstance(v, dict) and isinstance(data.get(k), dict):
                    for kk, vv in v.items():
                        if isinstance(vv, list) and isinstance(data[k].get(kk), list):
                            data[k][kk] += vv
                        else:
                            data[k][kk] = vv
                elif isinstance(v, list) and isinstance(data.get(k), list):
                    data[k] += [x for x in v if x not in data[k]]
                else:
                    data[k] = v
    for im in bpy.data.images:
        p = bpy.path.abspath(im.filepath)
        if p and os.path.exists(p):
            q = os.path.join(tex, os.path.basename(p))
            if os.path.abspath(p) != os.path.abspath(q):
                shutil.copy2(p, q)
            im.filepath = q
    json.dump(data, open(os.path.join(out, "landmarks.json"), "w", encoding="utf-8"), indent=1)
    json.dump({"map": "Castle", "triangles": tris, "meshes": n, "over_limit": over}, open(os.path.join(out, "build_stats.json"), "w", encoding="utf-8"), indent=1)
    import math

    w = bpy.data.worlds.new("Sky")  # a plain sky and a sun, so the check scripts find them
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(x for x in nt.nodes if x.type == "BACKGROUND")
    tc, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy = 4.2
    so = bpy.data.objects.new("Sun", sd)
    so.rotation_euler = (math.radians(44), 0, math.radians(-30))
    bpy.context.scene.collection.objects.link(so)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "castle.blend"), compress=True)
    print("MERGED", n, "meshes", tris, "triangles", "over", over, "life", {k: len(v) for k, v in data.get("life", {}).items()}, flush=True)


if "--" in sys.argv and sys.argv[sys.argv.index("--") + 1] == "merge":
    q = sys.argv[sys.argv.index("--") + 2:]
    merge(os.path.abspath(q[0]), os.path.abspath(q[1]), os.path.abspath(q[2]) if len(q) > 2 else None)
elif "--" not in sys.argv:
    bake(os.path.abspath(sys.argv[1]), sys.argv[2].split(",") if len(sys.argv) > 2 else ALL)
