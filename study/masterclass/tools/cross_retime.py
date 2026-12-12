"""Cross Burn retime (2026-12-12): one piecewise-linear frame map, old -> new, applied to everything timed.

Owner: "the thing plays wayyy too slow, like the windup and the delayed impact are so slow". The crouch hold (56-169) goes
from 1.9 s to 0.6 s, the stillness before the burst (212-336) from 2.1 s to 0.8 s, the tail after the break is shortened;
the dash, pass, skid and burst keep their own speed. Run modes:
  python cross_retime.py text      -> remaps r6_recipe.json and r6_post_edits.txt (frames only, never the source "at")
  blender -b crossburn.blend --python cross_retime.py -- blend   -> remaps camera/aim/props keys, markers, frame_end, saves
The rigs (Fighter, Target) and the Loose break parts are rebuilt by cross_src / q_edit / cross_break after this.
"""
import json, re, sys, os

MAP = [(0, 0), (56, 24), (169, 60), (212, 103), (250, 127), (322, 137), (336, 151), (442, 257), (570, 297)]
SKIP = {"Fighter", "Target", "Target_Body"}  # rebuilt from the recipe / cross_break


def fmap(f):
    for (a, A), (b, B) in zip(MAP, MAP[1:]):
        if a <= f <= b:
            return A + (f - a) * (B - A) / (b - a)
    return f - MAP[-1][0] + MAP[-1][1] if f > MAP[-1][0] else f


def imap(f):
    return int(round(fmap(f)))


HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out", "crossburn")


def do_text():
    p = os.path.join(OUT, "r6_recipe.json")
    r = json.load(open(p))
    for name, rig in r["rigs"].items():
        keys = []
        for k in rig["keys"]:
            if name == "Fighter" and k["f"] in (478, 482, 490):
                continue  # the blood-shake flick: a sword gesture, removed (owner)
            k["f"] = imap(k["f"])
            if "same" in k:
                k["same"] = imap(k["same"])
            keys.append(k)
        fs = [k["f"] for k in keys]
        assert len(fs) == len(set(fs)), (name, fs)
        rig["keys"] = keys
        rig["sharp"] = [imap(f) for f in rig.get("sharp", []) if not (name == "Fighter" and f == 482)]
        rig["plant"] = {s: [[imap(a), imap(b)] for a, b in v] for s, v in rig["plant"].items()}
    json.dump(r, open(p, "w"), indent=1)
    t = open(os.path.join(OUT, "r6_post_edits.txt")).read()
    t = re.sub(r"\bframe (\d+)", lambda m: "frame %d" % imap(int(m.group(1))), t)
    t = re.sub(r"(\bcopy (?:all|'[^']+'|\S+) )(\d+)", lambda m: m.group(1) + str(imap(int(m.group(2)))), t)
    open(os.path.join(OUT, "r6_post_edits.txt"), "w").write(t)
    print("cross_retime text: done", [(k["f"]) for k in r["rigs"]["Fighter"]["keys"]])


def do_blend():
    import bpy
    s = bpy.context.scene

    def fcurves_of(ad):
        a = ad.action
        out = list(getattr(a, "fcurves", []) or [])
        if not out and hasattr(a, "layers"):
            for l in a.layers:
                for st in l.strips:
                    for cb in st.channelbags:
                        out += list(cb.fcurves)
        return out

    seen = set()
    for idb in list(bpy.data.objects) + list(bpy.data.cameras):
        if getattr(idb, "name", "") in SKIP:
            continue
        ad = getattr(idb, "animation_data", None)
        if not ad or not ad.action or ad.action.name in seen:
            continue
        seen.add(ad.action.name)
        for fc in fcurves_of(ad):
            for k in fc.keyframe_points:
                x = k.co.x
                nx = float(imap(x))
                dl, dr = x - k.handle_left.x, k.handle_right.x - x
                sc = (fmap(x + 1) - fmap(x - 1)) / 2.0 or 1.0
                k.co.x = nx
                k.handle_left.x = nx - dl * sc
                k.handle_right.x = nx + dr * sc
            fc.update()
    for m in list(s.timeline_markers):
        if m.name == "flick":
            s.timeline_markers.remove(m)
        else:
            m.frame = imap(m.frame)
    s.frame_end = imap(s.frame_end)
    bpy.ops.wm.save_mainfile()
    print("cross_retime blend: markers", sorted((m.frame, m.name) for m in s.timeline_markers), "end", s.frame_end)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    do_blend() if argv and argv[0] == "blend" else do_text()
