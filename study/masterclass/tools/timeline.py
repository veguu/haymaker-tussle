"""Print a Moon Animator save as a timeline: every track's keys with their easing, in 60ths of a second.
   timeline.py <file> [joints]      joints = also print the rig's joint keys (frame numbers only)"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
def ease(k):
    e = k.find("Eases")
    if not e or not e.children: return ""
    t = e.children[0].find("Type"); p = e.children[0].find("Params"); d = p and p.find("Direction")
    n = str(t.props["Value"]) if t else "?"
    return n + ((" " + str(d.props["Value"])) if d else "")
def val(v):
    x = v.props.get("Value")
    if isinstance(x, float): return "%g" % round(x, 2)
    if isinstance(x, tuple) and len(x) == 12:
        R = x[3:]; a = math.degrees(math.atan2(-R[5], R[8])); b = math.degrees(math.asin(max(-1, min(1, R[2])))); c = math.degrees(math.atan2(-R[1], R[0]))
        return "p(%.1f,%.1f,%.1f) r(%.0f,%.0f,%.0f)" % (*x[:3], a, b, c)
    if isinstance(x, tuple) and len(x) == 3: return "(" + ",".join("%.2f" % k for k in x) + ")"
    return str(x)[:80]
def keys(f):
    return sorted((k for k in f.children if k.name.lstrip("-").isdigit() and k.find("Values")), key=lambda k: int(k.name))
def tracks(f, path, out):
    ks = keys(f)
    if ks: out.append((path, ks)); return
    for k in f.children: tracks(k, path + [k.name], out)
def saves(file):
    for r in rbx.load(os.path.expanduser("~/Downloads/" + file))[0]:
        for x in r.walk():
            if x.name == "MoonAnimator2Saves": yield from (s for s in x.children if s.cls == "StringValue")
def raw(file, item, prop):
    """[frame, value, ease] for one property of one item, values untouched"""
    s = next(saves(file)); info = json.loads(s.props["Value"])
    i = next(k for k, it in enumerate(info["Items"]) if it["Path"]["InstanceNames"][-1] == item)
    return [[int(k.name), k.find("Values").children[0].props["Value"], ease(k) or "Linear"] for k in keys(s.find(str(i + 1)).find(prop))]
def main(file, joints=False):
    for s in saves(file):
        info = json.loads(s.props["Value"]); print("==", s.name, info["Information"]["Length"], "frames")
        for i, it in enumerate(info["Items"]):
            f = s.find(str(i + 1)); out = []; tracks(f, [], out)
            print("--", it["Path"]["ItemType"], ".".join(it["Path"]["InstanceNames"][1:]))
            for path, ks in out:
                if any(p in ("_keyframes",) for p in path) and not joints: continue
                line = []
                for k in ks:
                    v = k.find("Values"); vs = [val(c) for c in v.children]
                    line.append("%s:%s%s" % (k.name, "/".join(vs[:3]), (" [" + ease(k) + "]") if ease(k) else ""))
                print("  ", "/".join(path), "(%d)" % len(ks), "  ".join(line))
if __name__ == "__main__": main(sys.argv[1], len(sys.argv) > 2)
