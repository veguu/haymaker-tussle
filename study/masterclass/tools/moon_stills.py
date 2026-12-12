"""Moonburst fourth version: camera stills to pick from BEFORE any camera move is keyed (the camera-training review's route).
Opens out/moon/moonburst.blend (the keyed bodies), and for each shot renders three candidate framings on that shot's key frame, grey
bodies on a floor with marks every 10 studs and a green stand-in for the crescent. The owner picks one per shot; the moves are then keyed
from the picked stills.
  blender.exe -b out/moon/moonburst.blend --python tools/moon_stills.py      (from study/masterclass)
Writes out/moon/stills/<shot>_<A|B|C>.png. Scene space, Roblox studs: the fighter starts at the origin facing -z, the target 26 in front."""
import math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "animations", "hand"))
import r6_rig  # noqa: E402

M = r6_rig.M
OUT = os.path.join(HERE, "..", "out", "moon", "stills")
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene

# (shot, frame, crescent stand-in centre or None, [(label, eye, aim, vertical lens)])
SHOTS = [
    ("1 hold", 80, None, [
        ("A behind the shoulder, the gap ahead", (4.5, 5.2, 10), (0, 3.2, -8), 45),
        ("B low in front, looking up at the coil", (5.0, 2.0, -5.5), (0, 3.6, 0), 48),
        ("C from the side, both in frame", (24, 5, -13), (0, 3, -13), 50)]),
    ("2 flight", 122, (0, 3.3, -15.5), [
        ("A chasing it from behind the fighter", (2.5, 5.0, 4), (0, 3.2, -18), 44),
        ("B over the target's shoulder, coming at us", (-3.5, 5.2, -35), (0, 3.2, -17), 46),
        ("C running beside it", (8, 4.2, -11), (0, 3.2, -16), 52)]),
    ("3 slice", 138, (0, 3.0, -25.9), [
        ("A three-quarter, the fighter's side", (5.5, 4.2, -21.5), (0, 3.2, -26.6), 46),
        ("B from the target's side, behind it", (6, 3.8, -31.5), (0, 3.2, -26.6), 46),
        ("C low in front, looking up", (2.5, 1.6, -22), (0, 3.6, -27), 50)]),
    ("4 leap", 182, (0, 3.0, -29.5), [
        ("A wide from the side, still, the arc across", (24, 6, -14), (0, 6, -16), 52),
        ("B over the target's shoulder, dropping at us", (-2.2, 5.4, -34.5), (0, 6.5, -14), 52),
        ("C low behind the fighter, looking up", (1.5, 2.0, 4), (0, 8, -15), 55)]),
    ("5 crash and sink-in", 214, (0, 3.0, -29.6), [
        ("A close, fist and chest, from the side", (6.5, 4.6, -24.5), (0, 3.2, -28.6), 46),
        ("B low, under the fist, looking up", (3.5, 1.4, -26.2), (0, 3.8, -29), 52),
        ("C over the target's shoulder, at the fighter's face", (-2.2, 5.4, -34), (0, 3.6, -28), 48)]),
    ("6 burst wide", 290, None, [
        ("A wide behind the fighter", (6, 5, -8), (0, 6, -34), 60),
        ("B wide from the side", (28, 6, -26), (0, 6, -36), 58),
        ("C low at the fighter's feet, the sky", (3, 1.5, -12), (0, 9, -35), 64)]),
]

floor = bpy.data.meshes.new("StillFloor"); floor.from_pydata([(-80, -100, 0), (80, -100, 0), (80, 40, 0), (-80, 40, 0)], [], [(0, 1, 2, 3)])
sc.collection.objects.link(bpy.data.objects.new("StillFloor", floor))
for z in range(-70, 1, 10):  # floor marks every 10 studs down the line, to read the gap
    m = bpy.data.meshes.new("SMark"); m.from_pydata([(-3, -z - .12, .02), (3, -z - .12, .02), (3, -z + .12, .02), (-3, -z + .12, .02)], [], [(0, 1, 2, 3)])
    sc.collection.objects.link(bpy.data.objects.new("SMark%d" % z, m))
# the crescent stand-in: a thin upright arc of boxes facing down the line
moon = bpy.data.objects.new("MoonStand", None); sc.collection.objects.link(moon)
for i in range(9):
    a = math.radians(-70 + i * 17.5)
    bpy.ops.mesh.primitive_cube_add(size=1)
    b = bpy.context.active_object; b.name = "MoonPiece%d" % i
    b.scale = (.35, .12, .55 - abs(i - 4) * .08)
    b.location = (math.sin(a) * 1.5, 0, math.cos(a) * 1.5 - 1.0)  # Blender axes, relative to the empty (x across, z up)
    b.rotation_euler = (0, a, 0); b.parent = moon
cam = bpy.data.objects.new("StillCam", bpy.data.cameras.new("StillCam")); sc.collection.objects.link(cam); sc.camera = cam
aim = bpy.data.objects.new("StillAim", None); sc.collection.objects.link(aim)
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24; cam.data.clip_start = .1
t = cam.constraints.new("TRACK_TO"); t.target = aim; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "RANDOM"
sc.world = bpy.data.worlds.new("SW"); sc.world.color = (.5, .55, .66)
for shot, frame, cres, opts in SHOTS:
    sc.frame_set(frame)
    for o in moon.children: o.hide_render = cres is None
    if cres: moon.location = M @ Vector(cres)
    for label, eye, at, fov in opts:
        cam.location = M @ Vector(eye); aim.location = M @ Vector(at)
        cam.data.lens = 12 / math.tan(math.radians(fov) / 2)
        sc.render.filepath = os.path.join(OUT, "%s_%s.png" % (shot.replace(" ", "_"), label[0]))
        bpy.ops.render.render(write_still=True)
print("stills done")
