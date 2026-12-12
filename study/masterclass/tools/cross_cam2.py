"""Cross Burn plan 2b, shot 2 reversed (the owner, 2026-12-12: "Reverse shot 2"): from the jump on 180 the camera sits on the
side the fighter came from, so the frozen target is big in the foreground with the X on its chest toward the lens and the
fighter small behind it, back turned. Re-keys CrossCam's location and its Track To aim on the existing key frames from 180
(the creep, the burst's kick back and the last push are kept as before); lens 38, 36 by the end. Run on the master, saves it.
  blender -b out/crossburn/crossburn.blend --python-exit-code 1 --python tools/cross_cam2.py"""
import os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "animations", "hand"))
import r6_rig  # noqa: E402
M = r6_rig.M
cam = bpy.data.objects["CrossCam"]
aim = cam.constraints[0].target
C0, A0 = Vector((9.0, 3.4, 2.5)), Vector((2.6, 3.0, -13.0))
d = (A0 - C0).normalized()
KEYS = {180: 0.0, 212: 0.0, 322: 0.4, 336: 0.4, 342: 0.0, 490: 0.6, 570: 1.0}   # studs pushed toward the aim
for f, push in KEYS.items():
    cam.location = M @ (C0 + d * push)
    cam.keyframe_insert("location", frame=f)
    if aim is not None:
        aim.location = M @ A0
        aim.keyframe_insert("location", frame=f)
for ob in (cam, aim):
    if ob is None or not ob.animation_data:
        continue
    for l in ob.animation_data.action.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:
                        if int(k.co.x) in (179, 180) and fc.data_path in ("location", "rotation_euler", "lens"):
                            k.interpolation = "CONSTANT"
for f, lens in ((180, 38.0), (490, 38.0), (570, 36.0)):
    cam.data.lens = lens
    cam.data.keyframe_insert("lens", frame=f)
print("cross_cam2: aim", aim.name if aim else None, "camera keys", sorted(KEYS))
bpy.ops.wm.save_mainfile()
