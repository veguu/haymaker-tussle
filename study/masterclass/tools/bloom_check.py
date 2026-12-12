"""Bloom's two clips as a clips.json, so the leg and flow checkers can read them."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bloom_act as B
out = []
for name, c in zip(("BloomFighter", "BloomOther"), B.make()):
    n = len(c["Torso"])
    keys = [{"t": i / 60, "poses": {p: {"cf": c[p][i], "style": "Linear", "dir": "In"} for p in c}} for i in range(n)]
    out.append(dict(id=name, name=name, uploaded="", priority="Action", loop=False, keys=keys))
json.dump(out, open("out/bloom_clips.json", "w"))
