"""Reads bodies keyed in Blender and baked by a scene's Blender script (e.g. tools/moon_blender.py -> out/moon/bodies.json).
clip("out/moon/bodies.json", "Fighter") -> every frame's placed parts, the same as eclipse.clip gives for an Eclipse place."""
import json, os
import numpy as np

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def clip(path, rig):
    d = json.load(open(os.path.join(HERE, path), encoding="utf-8"))
    return [{p: np.array(v, float).reshape(4, 4) for p, v in w.items()} for w in d[rig]]


def events(path):
    return json.load(open(os.path.join(HERE, path), encoding="utf-8"))["events"]
