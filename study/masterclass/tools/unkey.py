"""Delete keys on a saved master: the one edit animations/hand/q_edit.py's `delete` cannot make on Blender 5.3 today (it
removes keys through a list taken before the first removal, so the second key of a curve fails with "Keyframe not in
F-Curve"). Same meaning as q_edit's `delete` (re-keying a beat: the old keys go first), nothing else.

  blender -b <master.blend> --python-exit-code 1 --python tools/unkey.py -- "<spec>; <spec>; ..."

  obj NAME F0 F1          every key from F0 to F1 on the object and on its data (a camera's lens), custom channels included
  bone RIG BONE F0 F1     every key from F0 to F1 on one control of a rig

Saves the master in place after a checkpoint copy in versions/ (named unkey_<time>.blend), as q_edit does."""
import datetime
import os
import shutil
import sys

import bpy
from bpy_extras import anim_utils

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def bag_curves(idb):
    ad = getattr(idb, "animation_data", None)
    if idb is None or ad is None or ad.action is None:
        return []
    bag = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return list(bag.fcurves) if bag else []


def drop(curves, f0, f1):
    n = 0
    for fc in curves:
        for i in range(len(fc.keyframe_points) - 1, -1, -1):  # fresh index each time, from the end
            if f0 - 1e-6 <= fc.keyframe_points[i].co[0] <= f1 + 1e-6:
                fc.keyframe_points.remove(fc.keyframe_points[i])
                n += 1
        fc.update()
    return n


path = bpy.data.filepath
vdir = os.path.join(os.path.dirname(path), "versions")
os.makedirs(vdir, exist_ok=True)
shutil.copy2(path, os.path.join(vdir, "unkey_%s.blend" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S")))

for spec in [s.strip() for s in (ARGS[0] if ARGS else "").split(";") if s.strip()]:
    w = spec.split()
    if w[0] == "obj":
        ob = bpy.data.objects[w[1]]
        n = drop(bag_curves(ob) + bag_curves(getattr(ob, "data", None)), int(w[2]), int(w[3]))
    elif w[0] == "bone":
        rig = bpy.data.objects[w[1]]
        prefix = 'pose.bones["%s"]' % w[2]
        n = drop([fc for fc in bag_curves(rig) if fc.data_path.startswith(prefix)], int(w[3]), int(w[4]))
    else:
        raise SystemExit("unkey: unknown spec %r" % spec)
    print("unkey: %s -> %d keys deleted" % (spec, n))

bpy.ops.wm.save_mainfile(filepath=path)
print("unkey: saved", path)
