"""Thunder Fall, rebuild attempt 2: the camera keys, checked before they are keyed in Eclipse.
The plan ("Rebuild, attempt 2" in plans/03 Thunder Fall - retime.md): a wider low side shot for the crouch that keeps the floor in frame
until frame 33; below and in front through the hang; ONE wide side shot for the whole dive from 132 that closes in on the landing point,
so his whole body and the target are in frame from the tuck to the hit.
World frame of "Thunder in Eclipse.rbxl": the Fighter's root at (0,3,0) facing -Z, floor at y 0, the Target's root at (0,3,-17).
The body positions are thunder_keys.py's printed path (torso and right fist, +3 in y for the root's height).
For every camera key this prints how far off the aim each subject is, against the half-lens (16:9), and the camera's speed, so a key that
loses a subject is fixed here, not found on a film (lesson from Cube Spike's camera, Session Review 2026-12-06).
The same keys are written to out/ladder/thunder_cam_keys.luau for the keying call in Studio.
  python tools/thunder_cam_check.py   (Blender's python, from study/masterclass)"""
import math, os
import numpy as np

# frame: (torso, right fist, feet) in world, from thunder_keys.py's print (rig y + 3)
BODY = {0: ((0, 3, 0), (1.4, 2.2, -.8), (0, .1, 0)), 26: ((0, 2.05, 0), (1.4, 2.2, -.8), (0, .15, 0)), 30: ((0, 2.02, 0), (1.4, 2.2, -.8), (0, .15, 0)),
        34: ((0, 11.42, 0), (2.8, 11.4, 1), (0, 9, 0)), 44: ((0, 18.2, 0), (2.3, 20.1, .2), (0, 15.8, 0)), 120: ((0, 18.48, 0), (1.2, 20.8, 1.2), (0, 16.6, 0)),
        132: ((0, 18.5, 0), (1.2, 20.8, 1.3), (0, 16.7, 0)), 140: ((0, 16.93, -1.4), (1.1, 15.7, -1.4), (0, 15.3, -1.4)), 146: ((0, 13.69, -3.24), (1.2, 13.6, -1.9), (0, 16.1, -3.2)),
        152: ((0, 8.68, -5.53), (1.3, 9.5, -3.2), (0, 7.2, -5.5)), 154: ((0, 6.62, -6.38), (1.5, 8.2, -4.7), (0, 4.4, -6.4)), 156: ((0, 4.36, -7.27), (1.5, 6.2, -5.9), (0, 1.9, -7.3)),
        158: ((0, 1.9, -8.2), (.6, .2, -9.8), (0, .1, -8.2)), 175: ((0, 2.18, -8.2), (.6, .5, -9.8), (0, .1, -8.2)), 204: ((0, 3, -8.2), (.6, 2, -9.8), (0, .1, -8.2))}
TARGET = (0, 3, -17)  # it leaves the floor at 163 (computed flight, act.thrown): checked to 163 only

def lerp_body(f):
    ks = sorted(BODY)
    a = max(k for k in ks if k <= f); b = min(k for k in ks if k >= f)
    if a == b: return [np.array(v, float) for v in BODY[a]]
    u = (f - a) / (b - a)
    return [np.array(p, float) * (1 - u) + np.array(q, float) * u for p, q in zip(BODY[a], BODY[b])]

# (frame, eye, aim, fov, cut-after). A cut-after key holds until the next key (Constant), which is a cut.
KEYS = [
    # 1. the crouch: low side shot, wide, the floor across the bottom third; a slow drift in while he sinks
    (0,   (15.0, 1.8, 3.0),  (0, 3.4, -1.2), 55, False),
    (30,  (13.6, 1.7, 2.6),  (0, 3.2, -1.0), 55, False),
    (33,  (13.5, 1.8, 2.6),  (0, 4.0, -1.0), 55, True),
    # 2. the launch and the hang: below and in front, looking up at him; he rises into the shot, then a slow push to the full ball
    (34,  (4.0, 8.0, -11.0), (0.6, 14.0, 0), 62, False),
    (44,  (4.0, 8.6, -10.6), (0.8, 18.6, 0.2), 62, False),
    (118, (3.4, 9.6, -9.0),  (0.8, 19.2, 0.4), 56, False),
    (131, (3.4, 9.6, -9.0),  (0.8, 19.2, 0.4), 56, True),
    # 3. the dive: ONE wide side shot, his whole fall and the target in it, closing on the landing point
    (132, (24.0, 10.5, -7.5), (0, 10.5, -8.0), 58, False),
    (146, (22.0, 8.5, -8.5),  (0, 8.0, -9.0),  58, False),
    (158, (17.0, 4.2, -10.0), (0, 3.6, -11.0), 58, False),
    # 4. the slam and the hold: in a little more while the shock spreads, then a slow pull as he stands
    (175, (15.0, 3.8, -10.5), (0, 3.2, -11.5), 56, False),
    (204, (16.5, 4.2, -10.0), (0, 3.4, -11.0), 58, False),
]

def look(eye, aim):
    fwd = np.array(aim, float) - eye; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    return fwd, right, up

def off(eye, fwd, right, up, p):
    d = np.array(p, float) - eye; z = d @ fwd
    return math.degrees(math.atan2(d @ right, z)), math.degrees(math.atan2(d @ up, z))

def frame_cam(f):
    for i, k in enumerate(KEYS):
        n = KEYS[i + 1] if i + 1 < len(KEYS) else None
        if n and k[0] <= f < n[0]:
            if k[4]: return np.array(k[1], float), np.array(k[2], float), k[3]
            u = (f - k[0]) / (n[0] - k[0]); u = u * u * (3 - 2 * u)
            return np.array(k[1]) * (1 - u) + np.array(n[1]) * u, np.array(k[2]) * (1 - u) + np.array(n[2]) * u, k[3] * (1 - u) + n[3] * u
    k = KEYS[-1]; return np.array(k[1], float), np.array(k[2], float), k[3]

bad = 0
print("frame | half-lens v/h | torso off h,v | fist | feet | target | eye speed")
prev = None
for f in list(range(0, 205, 2)):
    eye, aim, fov = frame_cam(f)
    fwd, right, up = look(eye, aim)
    vh = fov / 2; hh = math.degrees(math.atan(math.tan(math.radians(vh)) * 16 / 9))
    torso, fist, feet = lerp_body(f)
    subs = [torso, fist, feet] + ([np.array(TARGET, float)] if 132 <= f <= 163 else [])
    offs = [off(eye, fwd, right, up, p) for p in subs]
    out = [abs(h) > hh * .92 or abs(v) > vh * .92 for h, v in offs]
    spd = 0 if prev is None else np.linalg.norm(eye - prev); prev = eye
    if any(out) or f in (0, 30, 34, 44, 118, 132, 140, 146, 152, 156, 158, 175, 204):
        flag = "  OUT " + ",".join(n for n, o in zip(["torso", "fist", "feet", "target"], out) if o) if any(out) else ""
        print(f"{f:4d} | {vh:4.1f}/{hh:4.1f} | " + " | ".join(f"{h:6.1f},{v:6.1f}" for h, v in offs) + f" | {spd / 2:5.2f}{flag}")
    bad += any(out)
print("frames with a subject outside 92 % of the lens:", bad)

def lua():
    rows = []
    for f, e, a, fov, cut in KEYS:
        rows.append(f"\t{{ f = {f}, eye = V3({e[0]}, {e[1]}, {e[2]}), aim = V3({a[0]}, {a[1]}, {a[2]}), fov = {fov}{', cut = true' if cut else ''} }},")
    return "\n".join(rows)
src = f"""-- Thunder Fall, rebuild attempt 2: the camera, for Eclipse Animator ("Thunder in Eclipse.rbxl", project "Thunder Fall Fighter").
-- Written by tools/thunder_cam_check.py, which checked every frame against the body's path before this was keyed. Run with the Studio MCP's
-- execute_luau after loading eclipse_camera.luau as Cam and adding a camera rig; T holds the rig's CFRAME and FOV track ids (animation.tracks).
local V3 = Vector3.new
return {{
{lua()}
}}
"""
open(os.path.join("out", "ladder", "thunder_cam_keys.luau"), "w", encoding="utf-8").write(src)
print("wrote out/ladder/thunder_cam_keys.luau")
