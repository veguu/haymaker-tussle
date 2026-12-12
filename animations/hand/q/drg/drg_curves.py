"""One Graph Editor edit on a Wingbeat master (copied from inft_curves.py): a key's interpolation mode and easing (Key > Interpolation Mode), the
way an animator sets a fire to leave its pose at once and settle into the next. Sets no pose.

  blender -b animations/hand/q/inft/InfT.blend --python-exit-code 1 --python animations/hand/q/inft/inft_curves.py -- F:TYPE:EASING [...]

F is the key's frame (the segment that leaves it changes), TYPE a Blender interpolation (BEZIER, SINE, QUAD, CUBIC,
QUART, EXPO, CIRC), EASING AUTO, EASE_IN, EASE_OUT or EASE_IN_OUT. Pins and plant switches stay CONSTANT."""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import q_rig  # noqa: E402

rig = bpy.data.objects["Fighter"]
for spec in sys.argv[sys.argv.index("--") + 1:]:
    f, kind, ease = spec.split(":")
    n = 0
    for fc in q_rig.channelbag(rig).fcurves:
        for k in fc.keyframe_points:
            if abs(k.co[0] - float(f)) < 1e-4:
                k.interpolation, k.easing = kind, ease
                n += 1
        fc.update()
    print("key %s: %s %s on %d channels" % (f, kind, ease, n))
q_rig.constant_switches(rig)
bpy.ops.wm.save_mainfile()
