"""Thunder Fall attempt 3: the camera, planned from the approved Thor reference and checked against attempt 3's body before keying.
Thor (izr3EWAsShg 0:51-0:54): the hang is seen from ABOVE and behind, looking down at him with the floor under him, and the camera does NOT
follow the dive: he falls away from it, shrinking against the floor. Attempt 2's camera sank with him and hid the fall.
Shots: 0..33 low, in front and to his right, so the squat reads (attempt 2's was behind his shoulder and the raised arm hid the bend);
cut at 34 to above and behind, rising a little with the launch, a slow push through the hang, STILL from 128 to 166 so the dive reads
against the floor with the landing spot and the target in the picture; from 172 it eases lower and closer for the stand.
Prints, every second frame: each subject's angle off the aim against the lens, and how far the fighter's torso and fist move ACROSS THE
SCREEN per frame through the dive (the check attempt 2 lacked). Writes out/ladder/thunder_cam_keys3.luau.
  python tools/thunder_cam3.py   (Blender's python, from study/masterclass)"""
import contextlib, io, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import thunder_keys3 as K
ROOT = np.array([0., 3., 0.])      # the rig's root in the world: rig space + (0,3,0)
TARGET = np.array([0., 3., -17.])

def body(f):
    if f in (147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157):   # not keyed: Eclipse's curve between 146 and 158, approximated here by a straight blend
        a, b = body(146), body(158); u = (f - 146) / 12; return [p + (q - p) * u for p, q in zip(a, b)]
    w = K.pose(f)
    return [w["Torso"][:3, 3] + ROOT, K.fist(w) + ROOT, np.array([0, K.feet_y(w), w["Torso"][2, 3]]) + ROOT]

KEYS = [  # frame, eye, aim, fov, cut-after
    (0,   (8.5, 2.0, -10.5), (0, 2.6, -0.5), 55, False),
    (30,  (8.0, 1.9, -9.8),  (0, 2.4, -0.5), 55, False),
    (31,  (8.0, 1.9, -9.8),  (0, 2.9, -0.5), 55, True),
    (32,  (6.0, 26.0, 13.0), (0, 12.0, -3.0), 68, False),
    (44,  (6.0, 28.0, 13.0), (0, 15.0, -3.5), 68, False),
    (128, (5.0, 27.0, 11.0), (0, 14.0, -4.0), 64, False),
    (166, (5.0, 27.0, 11.0), (0, 14.0, -4.0), 64, False),
    (204, (9.0, 11.0, 0.0),  (0, 2.5, -9.5), 60, False),
]

def look(eye, aim):
    fwd = np.array(aim, float) - eye; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right); up = np.cross(right, fwd); return fwd, right, up
def off(eye, fr, p):
    fwd, right, up = fr; d = np.array(p, float) - eye; z = d @ fwd
    return math.degrees(math.atan2(d @ right, z)), math.degrees(math.atan2(d @ up, z))
def cam(f):
    for i, k in enumerate(KEYS):
        n = KEYS[i + 1] if i + 1 < len(KEYS) else None
        if n and k[0] <= f < n[0]:
            if k[4]: return np.array(k[1], float), np.array(k[2], float), k[3]
            u = (f - k[0]) / (n[0] - k[0]); u = u * u * (3 - 2 * u)
            return np.array(k[1]) * (1 - u) + np.array(n[1]) * u, np.array(k[2]) * (1 - u) + np.array(n[2]) * u, k[3] * (1 - u) + n[3] * u
    k = KEYS[-1]; return np.array(k[1], float), np.array(k[2], float), k[3]

bad = 0; prev = None
print("frame | torso h,v | fist h,v | feet h,v | target h,v | torso/fist move on screen (deg/frame)")
for f in range(0, 205):
    eye, aim, fov = cam(f); fr = look(eye, aim); vh = fov / 2; hh = math.degrees(math.atan(math.tan(math.radians(vh)) * 1584 / 560))
    subs = body(f) + ([TARGET] if 128 <= f <= 163 else [])
    o = [off(eye, fr, p) for p in subs]
    out = [abs(h) > hh * .92 or abs(v) > vh * .92 for h, v in o]
    mv = "" if prev is None or f in (34,) else "%5.2f %5.2f" % tuple(math.dist(a, b) for a, b in zip(o[:2], prev[:2]))
    prev = o
    if any(out) or f % 4 == 0 or 144 <= f <= 160:
        print(f"{f:4d} | " + " | ".join(f"{h:6.1f},{v:6.1f}" for h, v in o) + f" | {mv}" + ("  OUT" if any(out) else ""))
    bad += any(out)
print("frames with a subject outside 92 % of the lens (1584x560 capture):", bad)
src = "-- Thunder Fall attempt 3: the camera for Eclipse (written by tools/thunder_cam3.py, checked against thunder_keys3's body)\nlocal V3 = Vector3.new\nreturn {\n" + "\n".join(
    f"\t{{ f = {f}, eye = V3({e[0]}, {e[1]}, {e[2]}), aim = V3({a[0]}, {a[1]}, {a[2]}), fov = {fov}{', cut = true' if c else ''} }}," for f, e, a, fov, c in KEYS) + "\n}\n"
open(os.path.join("out", "ladder", "thunder_cam_keys3.luau"), "w", encoding="utf-8").write(src)
print("wrote out/ladder/thunder_cam_keys3.luau")
