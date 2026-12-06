"""A clip that was baked by Eclipse into a place, as a clips.json the checks can read.  python tools/clip_json.py <place> <rig> <out.json> [first frame] [last frame]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
place, rig, out = sys.argv[1], sys.argv[2], sys.argv[3]; a = int(sys.argv[4]) if len(sys.argv) > 4 else 0; b = int(sys.argv[5]) if len(sys.argv) > 5 else 10 ** 6
for r in rbx.load(place)[0]:
    if r.cls != "Workspace": continue
    m = next(c for c in r.children if c.name == rig); ks = [n for n in m.walk() if n.cls == "KeyframeSequence"][-1]; keys = []
    for k in ks.children:
        if k.cls != "Keyframe": continue
        f = int(round(k.props["Time"] * 60))
        if a <= f <= b: keys.append({"t": (f - a) / 60, "poses": {str(p.name): {"cf": list(p.props["CFrame"]), "style": "Linear", "dir": "In"} for p in k.walk() if p.cls == "Pose" and p.name != "HumanoidRootPart"}})
    keys.sort(key=lambda k: k["t"]); name = "%s_%d_%d" % (rig, a, min(b, a + len(keys) - 1))
    json.dump([{"id": name, "name": name, "file": place, "owner": rig, "priority": 2, "loop": False, "keys": keys}], open(out, "w")); print(name, len(keys), "frames ->", out)
