"""Cross Burn plan 2b, shot 1 widened (2026-12-12): the opening side view re-keyed so both bodies fit while the fighter
crouches at the start spot (the old framing was set for plan 02's fighter spot and cut him off at the left edge, and the
pass ran into the lens). Keys CrossCam and its Track To aim on the existing shot-1 frames; lens 30 easing to 28 by 160.
  blender -b out/crossburn/crossburn.blend --python-exit-code 1 --python tools/cross_cam1.py"""
import os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "animations", "hand"))
import r6_rig  # noqa: E402
M = r6_rig.M
cam = bpy.data.objects["CrossCam"]
aim = cam.constraints[0].target
KEYS = {  # frame: (camera, aim, lens), Roblox axes
    0: ((15.0, 3.0, -4.6), (0.0, 2.4, -4.6), 30.0),
    160: ((14.4, 2.9, -4.6), (0.0, 2.4, -4.6), 28.0),
    170: ((14.4, 2.9, -4.6), (0.0, 2.4, -4.6), 28.0),
    175: ((14.4, 2.9, -5.6), (3.0, 2.8, -9.5), 28.0),
    179: ((14.4, 2.9, -5.6), (3.0, 2.8, -9.5), 28.0),
}
for f, (c, a, lens) in KEYS.items():
    cam.location = M @ Vector(c)
    cam.keyframe_insert("location", frame=f)
    aim.location = M @ Vector(a)
    aim.keyframe_insert("location", frame=f)
    cam.data.lens = lens
    cam.data.keyframe_insert("lens", frame=f)
print("cross_cam1: shot 1 keys", sorted(KEYS))
bpy.ops.wm.save_mainfile()
