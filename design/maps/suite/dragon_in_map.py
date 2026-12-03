"""The king's dragon on a loop over the layout, in the layout's own haze and light, from a fighter across the floor (map4-3,
2026-12-02). Opens the saved layout, saves nothing.

    blender -b ../out/suite/castle_r1/castle_layout.blend -P dragon_in_map.py -- <out> "-60,60,360,342,245,45" 8
    (the loop: centre x, y, the two radii, the height, its rise and fall; then the bank in degrees)
"""
# the new dragon in the layout's own air and light, from the arena floor (headless, opens the saved layout, saves nothing)
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
cx, cy, rx, ry, z, dz = (float(v) for v in args[1].split(","))
bank = math.radians(float(args[2]))
H = r"C:\Users\dumpl\Documents\LihFolk\LihFolk Vault V2\LihFolk Vault V2\Haymaker Tussle\Project\design\maps\suite"
p = os.path.join(H, "dragon_king.py")
ns = {"__name__": "dragon_king", "__file__": p, "SHOWROOM": True}
exec(compile(open(p, encoding="utf-8").read(), p, "exec"), ns)
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.name.startswith("Dr_") or "ragon" in o.name or o.type == "FONT":
        o.hide_render = True
for c in bpy.data.collections:
    if c.name in ("Labels", "Dragon path"):
        c.hide_render = True
root, P = ns["build"](sc.collection)
fog = bpy.data.node_groups.get("HT_Fog")
print("FOG", fog is not None, [(n.name, n.outputs[0].default_value) for n in fog.nodes if n.name == "Density"] if fog else "")
for m in ns["materials"]():
    nt = m.node_tree
    o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    g = nt.nodes.new("ShaderNodeGroup")
    g.node_tree = fog
    nt.links.new(o.inputs["Surface"].links[0].from_socket, g.inputs[0])
    nt.links.new(g.outputs[0], o.inputs["Surface"])


def at(u):
    a = u * math.tau + math.radians(128)
    return Vector((cx + rx * math.cos(a), cy + ry * math.sin(a), z + dz * math.cos(u * math.tau))), math.atan2(ry * math.cos(a), -rx * math.sin(a))


cd = bpy.data.cameras.new("Chk")
cd.sensor_fit, cd.angle_y, cd.clip_end, cd.clip_start = "VERTICAL", math.radians(70), 30000, 0.5
cam = bpy.data.objects.new("Chk", cd)
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
sc.render.image_settings.file_format = "PNG"
fr = {"north": (0.93, 33), "west": (0.18, 46), "east": (0.80, 39), "south": (0.5, 180)}
for nm, (u, f) in fr.items():
    pos, yaw = at(u)
    root.matrix_world = Matrix.Translation(pos) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(bank, 4, "X")
    ns["set_pose"](P, f)
    h = Vector((pos.x, pos.y, 0)).normalized()
    eye = Vector((0, 0, 9.5)) - h * 120  # a fighter standing across the floor from it
    el = math.degrees(math.atan2(pos.z - eye.z, (Vector((pos.x, pos.y, 0)) - Vector((eye.x, eye.y, 0))).length))
    print("VIEW", nm, "distance %.0f" % (pos - eye).length, "up %.0f degrees" % el, flush=True)
    tilt = math.radians(8)
    cam.location = eye
    cam.rotation_euler = (h * math.cos(tilt) + Vector((0, 0, math.sin(tilt)))).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(out, "map_%s.png" % nm)
    bpy.ops.render.render(write_still=True)
