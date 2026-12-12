"""Cross Burn: the props' channels, the camera's look and the effect markers, keyed from the plan's cue list.

"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b out/crossburn/crossburn.blend --python tools/cross_props.py

Each entry below is one key typed as an animator types it in the graph editor (frame, value, interpolation), from plan 02
sections 4, 5, 6 E/F and 8. Nothing is computed. Re-running replaces these channels' keys with the list. Saves a checkpoint
in versions/ first.
"""
import datetime
import os

import bpy

sc = bpy.context.scene
C, B = "CONSTANT", "BEZIER"

# object -> data path -> [(frame, value, interpolation into the next key)]
KEYS = {
    "CrossCam": {
        '["saturation"]': [(20, 0.0, B), (160, -0.3, C), (335, -0.3, C), (336, -0.1, C)],
        '["vignette"]': [(20, 0.0, B), (160, 0.35, B), (212, 0.4, B), (330, 0.45, C)],
        '["blur"]': [(335, 0.0, C), (336, 12.0, C), (337, 0.0, C)],
    },
    "Wound1": {
        'scale@0': [(183, 0.0, C), (184, 1.0, C)],
        'scale@1': [(336, 1.0, B), (340, 15.0, C)],  # the box's 0.04 width opens to 0.6
        '["stage"]': [(183, 0.0, C), (184, 1.0, C), (336, 2.0, C), (380, 3.0, C)],
    },
    "FloorX1": {
        '["crack"]': [(186, 0.0, B), (205, 1.0, C)],
        '["flood"]': [(350, 0.0, B), (420, 1.0, C)],
        '["ember"]': [(419, 0.0, C), (420, 1.0, B), (510, 1.0, B), (570, 0.0, C)],
    },
}
KEYS["Wound2"] = KEYS["Wound1"]
KEYS["FloorX2"] = KEYS["FloorX1"]
MARKERS = {"pass": 174, "cut": 176, "cracks": 186, "drip1": 268, "fists": 322, "frames": 332, "burst": 336,
           "flood": 350, "break": 384, "burn": 380, "flick": 480}

folder = os.path.dirname(bpy.data.filepath)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "versions", "props_%s.blend" % datetime.datetime.now().strftime("%H%M%S")), copy=True)


def fcurves(ob):
    act = ob.animation_data.action
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out or list(getattr(act, "fcurves", []))


done = []
for name, paths in KEYS.items():
    ob = bpy.data.objects[name]
    for path, keys in paths.items():
        dp, idx = (path.split("@")[0], int(path.split("@")[1])) if "@" in path else (path, -1)
        for fc in [fc for fc in (fcurves(ob) if ob.animation_data and ob.animation_data.action else [])
                   if fc.data_path == dp and (idx < 0 or fc.array_index == idx)]:
            for i in reversed(range(len(fc.keyframe_points))):
                if fc.keyframe_points[i].co[0] > 0:  # keep the setup's frame-0 key
                    fc.keyframe_points.remove(fc.keyframe_points[i])
        for f, v, interp in keys:
            if dp.startswith('["'):
                ob[dp[2:-2]] = v
                ob.keyframe_insert(dp, frame=f)
            else:
                getattr(ob, dp)[idx] = v
                ob.keyframe_insert(dp, index=idx, frame=f)
        for fc in fcurves(ob):
            if fc.data_path == dp and (idx < 0 or fc.array_index == idx):
                for k in fc.keyframe_points:
                    hit = [i for (f, v, i) in keys if abs(f - k.co[0]) < 1e-6]
                    k.interpolation = hit[0] if hit else C
        done.append("%s %s (%d keys)" % (name, path, len(keys)))

for m in list(sc.timeline_markers):
    if m.name in MARKERS:
        sc.timeline_markers.remove(m)
for n, f in MARKERS.items():
    sc.timeline_markers.new(n, frame=f)

bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print("cross_props: " + "; ".join(done))
print("cross_props: markers " + ", ".join("%s %d" % kv for kv in sorted(MARKERS.items(), key=lambda kv: kv[1])))
