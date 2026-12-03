"""One pose of several clips side by side, from the front, from behind and in profile: a STUDY picture for stances
and blocks (a ghost trail of a held pose says nothing). A clip with no legs is drawn on the legs of the clip named after
a "+"; "@frame" picks another frame than the first.

  blender.exe -b --factory-startup --python animations/hand/pose_lineup.py -- <clips.json> <out.png> <clip[+under][@frame]> ...
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onion  # noqa: E402
import r6_rig  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1 :]
with open(os.path.abspath(args[0]), encoding="utf-8") as f:
    clips = json.load(f)
scene = onion.reset()
rig, body = r6_rig.build_rig()
body.hide_render = True
names, gap = args[2:], 5.2
for k, name in enumerate(names):
    name, _, at = name.partition("@")
    top, _, under = name.partition("+")
    index = int(at) if at else 0
    pose = dict(clips[under]["frames"][0]["pose"]) if under else {}
    pose.update(clips[top]["frames"][index]["pose"])
    g = onion.ghost(scene, rig, body, pose, (0.95, 0.75, 0.5), 1.0)
    g.location.x += (k - (len(names) - 1) / 2) * gap
    print("FEET", name, ["%.2f" % v for v in onion.feet(rig)])
scene.render.resolution_x, scene.render.resolution_y = 2000, 400
wide = len(names) * gap
for view, at in (("front", (-9.0, -22.0, 5.0)), ("behind", (9.0, 22.0, 7.0))):
    cam = onion.camera(scene, view, at, (0, 0, 2.6), ortho=wide)
    onion.render(scene, cam, os.path.abspath(args[1])[:-4] + "_" + view + ".png")
# the true side: the same figures one behind the other, so the camera sees every one in profile, facing right
for g in [o for o in scene.collection.objects if o.name.startswith("ghost")]:
    g.location.y, g.location.x = g.location.x * 1.15, 0
cam = onion.camera(scene, "side", (-40.0, 0, 2.6), (0, 0, 2.6), ortho=wide * 1.15)
onion.render(scene, cam, os.path.abspath(args[1])[:-4] + "_side.png")
