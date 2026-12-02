"""Dumps every kit M1 clip's weapon path (hilt and tip, every frame) for the M1 VFX blueprint
(design/kits/m1_vfx_blueprint_v1.md): the plane and direction each slash really travels, so its crescent can be
laid along it. Builds nothing and saves no .blend: it runs the clip scripts with kit_clip.make wrapped.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/m1_paths.py

Writes animations/hand/out/m1_paths.json: {clip: {strike, first, last, frames: {f: {hilt, tip}}}} in stage space
(right, up from the floor, forward), studs, the character facing forward. Bow clips also carry the nock and the
arrow's direction (`fwd`) and the drawing hand's pull share.
"""
import json
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], "--", "tips"]
sys.path.insert(0, HERE)

import bpy  # noqa: E402
import kit_clip  # noqa: E402

WANTED = {"SamCut1", "SamCut2", "SamCut3", "SamCut4", "SamCharged", "SamChargedFull", "AxeCut1", "AxeCut2",
          "AxeCut3", "AxeCut4", "BowShot", "BowShot2", "BowShot3", "BowShotFull"}
SCRIPTS = ["sam_v3_cut1.py", "sam_v3_cut2.py", "sam_v3_cut3.py", "sam_v3_cut4.py", "sam_v3_charged.py", "axe_v2.py",
           "bow_v2.py"]

out = {}
_make = kit_clip.make
_solve = kit_clip.solve
_save = bpy.ops.wm.save_as_mainfile
recorded = []


def solve(spec, placers, bow=False):
    pose, facts = _solve(spec, placers, bow)
    recorded.append(facts)
    return pose, facts


def make(clip, channels, first, last, beats, **kw):
    if clip not in WANTED:
        return {}
    recorded.clear()
    tips = _make(clip, channels, first, last, beats, **kw)
    frames = {}
    for index, frame in enumerate(range(first, last + 1)):
        facts = recorded[index]
        entry = {"hilt": [round(v, 3) for v in kit_clip.stage(facts["hilt"])],
                 "tip": [round(v, 3) for v in kit_clip.stage(tips[frame])]}
        if "nock" in facts:
            entry["nock"] = [round(v, 3) for v in kit_clip.stage(facts["nock"])]
            entry["fwd"] = [round(v, 3) for v in kit_clip.way_stage(facts["fwd"])]
            entry["pull"] = round(facts["share"], 3)
            entry["on"] = round(facts["on"], 3)
        frames[frame] = entry
    out[clip] = {"strike": kw.get("strike"), "first": first, "last": last, "frames": frames}
    print("PATH", clip, "frames", len(frames), "strike", kw.get("strike"))
    return tips


kit_clip.make = make
kit_clip.solve = solve
bpy.ops.wm.save_as_mainfile = lambda **_kw: {"FINISHED"}
for script in SCRIPTS:
    runpy.run_path(os.path.join(HERE, script), run_name="__main__")
target = os.path.join(HERE, "out", "m1_paths.json")
with open(target, "w") as handle:
    json.dump(out, handle, indent=1)
print("WROTE", target, sorted(out))
