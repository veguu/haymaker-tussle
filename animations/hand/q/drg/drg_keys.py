"""The Wingbeat's key poses as q_edit edits (design/kits/plans_v2/wingbeat_plan.md, sections 4.9 and 5.6, cut down to the
owner's 2026-12-11 rule: the best result the simplest way, holds held still). Prints one edit string for a clip:

  python drg_keys.py DrgT            -> the edits; run them with  ./qd.sh DrgT "$(python drg_keys.py DrgT)"

A pose is written the way the plan writes it: chest lean (+ forward) and turn (+ right), the hip centre (world, root
space: x right, y up, z back), the head's pitch on the chest (- down), each arm as (up, way) in the chest's own space
(up: degrees above the chest's level plane; way: 0 the chest's front, 90 straight out to its side, 180 straight back),
and each free leg as its tilt from vertical in the root's space (+ the foot behind its top). Arms are aimed in the
body's own space (aim ... body), so an arm pose holds whatever the lean. Planted feet are never placed: their pins hold.
Travel (the root's path, root space) is keyed only on the landing clips, so a planted sole stays put in the world."""
import math
import sys

SHOULDER_Y = 1.5  # the arm's joint above the hip centre, in the body's space (torso 2 tall, arm pivot 0.5 below its top)
REACH = 4.0


def arm(side, up, way):
    s = 1 if side == "R" else -1
    u, w = math.radians(up), math.radians(way)
    d = (s * math.sin(w) * math.cos(u), math.sin(u), -math.cos(w) * math.cos(u))
    x, y, z = s * 1.5 + REACH * d[0], SHOULDER_Y + REACH * d[1], REACH * d[2]
    name = "'Right Arm'" if side == "R" else "'Left Arm'"
    return "aim %s %.2f %.2f %.2f body" % (name, x, y, z)


def head(pitch):
    p = math.radians(pitch)
    return "aim Head 0 %.2f %.2f body" % (2.5 + 6 * math.sin(p), -6 * math.cos(p))


def foot(side, hip, tilt, ahead=0.0, out=0.5):
    """A free leg's sole: 2 studs from its top, tilted `tilt` back from vertical (negative: knee up, foot forward)."""
    s = 1 if side == "R" else -1
    t = math.radians(tilt)
    x, y, z = s * out, hip[1] - 2 * math.cos(t), hip[2] + 2 * math.sin(t) - ahead
    return "place Foot.%s %.2f %.2f %.2f world" % ("R" if side == "R" else "L", x, y, z)


def pose(f, lean, turn, hip, hd, ar, al, legs=None, travel=None, extra=(), arms_home=False, slide=None):
    e = ["frame %d" % f]
    if travel is not None:
        e.append("place Travel 0 %.3f %.3f world" % travel)
    hw = (hip[0], hip[1] + travel_y(travel), hip[2] + travel_z(travel))
    e += ["orient Body %g %g 0" % (turn, lean), "place Body %.2f %.2f %.2f world" % hw]
    if arms_home:
        for n in ("'Right Arm'", "'Left Arm'"):
            e += ["value %s loc x 0" % n, "value %s loc y 0" % n, "value %s loc z 0" % n]
    if slide is not None:
        e += ["value 'Right Arm' loc x %.2f" % slide, "value 'Left Arm' loc x %.2f" % -slide]
    e += [arm("R", *ar), arm("L", *al), head(hd)]
    for side, tilt in (legs or {}).items():
        if isinstance(tilt, tuple):
            e.append(foot(side, (hip[0] + travel_x(travel), hip[1] + travel_y(travel), hip[2] + travel_z(travel)), *tilt))
        else:
            e.append(foot(side, (hip[0] + travel_x(travel), hip[1] + travel_y(travel), hip[2] + travel_z(travel)), tilt))
    e += list(extra)
    e.append("key all")
    return e


def travel_x(t):
    return 0.0


def travel_y(t):
    return t[0] if t else 0.0


def travel_z(t):
    return t[1] if t else 0.0


def v(up, way):
    return (up, way)


def drgt():
    """DrgT, frames 0-116: load 0-4, stroke 4-10 (set-off 6), glide to the top V 31, fold 41, flare 47, the fall 56
    held still to 96 (the loop), padding to 116. Frame 0 is the stance as imported."""
    E = []
    # 4: the load, the tell: arms up and out in the V, body dropping and falling forward over the toes
    E += pose(4, 20, 4, (0, 1.92, -0.25), -15, v(57, 100), v(57, 100), arms_home=True, extra=["seat L", "ground R", "lift L"])
    # 6: the set-off; the stroke is half way down; L toe off, R's last planted frame
    E += pose(6, 34, 2, (0, 1.84, -0.45), -19, v(18, 88), v(18, 88), legs={"L": 40}, extra=["ground R", "lift R"])
    # 9: the throw: chest thrown past its travel pose, arms past the T, legs flown back in line with the body
    E += pose(9, 52, 0, (0, 2.10, 0), -22, v(-18, 88), v(-18, 88), legs={"L": 50, "R": 62}, slide=0.0)
    # 16: the bottom of the stroke: the low wide A beside the hips, legs sinking from the line
    E += pose(16, 42, 0, (0, 2.03, 0), -20, v(-32, 92), v(-32, 92), legs={"L": 42, "R": 50}, slide=0.0)
    # 31: the top V at the top of the arc
    E += pose(31, 25, 0, (0, 1.98, 0), -6, v(30, 98), v(30, 98), legs={"L": 38, "R": 44}, slide=0.0)
    # 41: the fold into the dive, arms down and back
    E += pose(41, 38, 0, (0, 1.98, 0), 8, v(-25, 112), v(-25, 112), legs={"L": 45, "R": 55}, slide=0.0)
    # 47: the flare: chest up, arms forward and up into the U, lead knee up
    E += pose(47, 6, 0, (0, 2.06, 0), 0, v(66, 40), v(66, 40), legs={"L": -3, "R": 25})
    # 56: the fall pose (loop start), held still to 96 and padded to 116
    E += pose(56, 15, 0, (0, 1.98, 0), 0, v(-6, 78), v(-6, 78), legs={"L": 20, "R": 35}, slide=0.0)
    E += ["frame 96", "copy controls 56", "frame 116", "copy controls 56"]
    return E


def drgt_run():
    """DrgTRun frames 0-6: the same load unplanted (a gathering skip: knees up under the hips, soles off the floor from
    frame 1), then DrgT from frame 7 (copied in before this runs). Frame 0 = the stance pose with both feet freed."""
    E = ["delete controls 0 6", "frame -1", "copy controls 0", "lift L", "lift R",
         "frame 0", "copy controls -1", "place Foot.L -0.55 0.3 -0.45 world", "place Foot.R 0.6 0.3 0.45 world", "key all"]
    E += pose(2, 10, 10, (0, 1.95, -0.3), -8, v(25, 60), v(25, 60), legs={"L": -20, "R": -10}, arms_home=True)
    E += pose(4, 20, 4, (0, 1.95, -0.55), -15, v(57, 100), v(57, 100), legs={"L": -30, "R": -25})
    E += pose(6, 34, 2, (0, 1.95, -0.75), -19, v(18, 88), v(18, 88), legs={"L": 20, "R": 10})
    return E


# landing travel (root space): (height above standing, forward z, negative = ahead). Held: 25 rising toward 50 at 45/s^2.
def held(f, y):
    t = f / 60
    return (y, -(25 * t + 0.5 * 45 * t * t))


def coast(f, y):
    t = min(f / 60, 25 / 40)
    return (y, -(25 * t - 20 * t * t))


def stop(f, y):
    t = min(f / 60, 8 / 40)
    return (y, -(8 * t - 20 * t * t))


LAND_Y = {0: 0.78, 1: 0.69, 3: 0.34, 4: 0.0}


def landing(curve, start_arms, start_lean, fall=False):
    """The touchdown shared by DrgTLand / DrgTLandFall / DrgTLandCoast, frames 0-8: reach, contact at 4 (L on its toe
    edge, planted 4-7), the slam into the A and the catch at 8 (lowest, no foot down)."""
    E = ["frame -1", "lift L", "lift R"]
    if fall:
        E += pose(0, 15, 0, (0, 1.98, 0), 0, v(-6, 78), v(-6, 78), legs={"L": 20, "R": 35}, travel=curve(0, 0.78),
                  arms_home=True)
        E += pose(3, 21, 0, (0, 1.98, 0), -2, v(3, 72), v(3, 72), legs={"L": (-8, 0.0), "R": 20}, travel=curve(3, 0.34))
    else:
        E += pose(0, 10, 0, (0, 2.06, 0), 0, v(60, 45), v(60, 45), legs={"L": -25, "R": 25}, travel=curve(0, 0.78),
                  arms_home=True)
        E += pose(3, 20, 0, (0, 1.98, 0), -2, v(50, 55), v(50, 55), legs={"L": (-8, 0.0), "R": 20}, travel=curve(3, 0.34))
    up4 = (6, 70) if fall else (45, 60)
    E += pose(4, 24, 0, (0, 1.98, 0), -4, v(*up4), v(*up4), legs={"R": 25}, travel=curve(4, 0.0))
    E += ["land L floor", "ground L"]
    E += pose(6, 29, 2, (0, 1.86, 0.1), -5, v(-25, 85), v(-25, 85), legs={"R": 15}, travel=curve(6, 0), extra=["lift L"])
    return E


def drgt_land(fall=False):
    E = landing(held, None, None, fall)
    # 8: the catch, lowest, the arms slammed into the A; L toe just off, R knee coming through
    E += pose(8, 33, 3, (0, 1.80, 0.25), -6, v(-30, 92), v(-30, 92), legs={"L": 50, "R": (-40, 0.0)}, travel=held(8, 0))
    # 10: R plants about 3 ahead (window 10-13)
    E += pose(10, 31, 5, (0, 1.86, 0.1), -6, v(-25, 70), v(-25, 70), legs={"L": 40, "R": (-22, 0.0)}, travel=held(10, 0))
    E += ["land R floor", "ground R"]
    E += pose(12, 30, 5, (0, 1.90, 0.0), -5, v(-5, 45), v(-5, 45), legs={"L": -5}, travel=held(12, 0), extra=["lift R"])
    # 14 free; 26 end: running on, the guard up (question 9: the guard on the run), in step with the Sprint
    E += pose(14, 30, 6, (0, 1.98, 0), -4, v(12, 22), v(12, 22), legs={"L": -25, "R": 35}, travel=held(14, 0))
    E += pose(20, 30, 6, (0, 1.98, 0), -4, v(12, 18), v(12, 18), legs={"L": 30, "R": -25}, travel=held(20, 0))
    E += pose(26, 30, 8, (0, 1.98, 0), -4, v(12, 22), v(12, 22), legs={"L": -25, "R": 35}, travel=held(26, 0))
    return E


def drgt_coast():
    E = landing(coast, None, None, False)
    E += pose(8, 33, 3, (0, 1.80, 0.25), -6, v(-30, 92), v(-30, 92), legs={"L": 45, "R": (-35, 0.0)}, travel=coast(8, 0))
    E += pose(10, 28, 5, (0, 1.86, 0.1), -6, v(-30, 80), v(-30, 80), legs={"L": 40, "R": (-22, 0.0)}, travel=coast(10, 0))
    E += ["land R floor"]
    E += pose(18, 18, 9, (0, 1.88, 0.25), -2, v(5, 40), v(0, 50), legs={"L": (-10, 0.0)}, travel=coast(18, 0))
    E += ["land L floor", "frame 22", "lift R"]
    E += pose(28, 14, 12, (0, 1.95, 0.15), 0, v(10, 25), v(10, 30), legs={"R": (15, 0.0)}, travel=coast(28, 0))
    E += ["land R floor"]
    E += stance_at(40, coast) + stance_at(50, coast)
    return E


def stance_at(f, curve):
    """The stance as the game shows it (the master's frame -1 copy of frame 0), on the root's path."""
    E = ["frame %d" % f, "place Travel 0 0 %.3f world" % curve(f, 0)[1], "key Travel"]
    for b in ("Body", "Head", "'Right Arm'", "'Left Arm'", "Knee.L", "Knee.R"):
        E.append("copy %s -1" % b)
    return E


def drgt_stop():
    E = ["frame -1", "lift L", "lift R"] + pose(0, 15, 0, (0, 1.98, 0), 0, v(-6, 78), v(-6, 78), legs={"L": 20, "R": 35}, travel=stop(0, 0.5),
             arms_home=True)
    E += pose(4, 20, 0, (0, 1.98, 0), -2, v(6, 70), v(6, 70), legs={"L": (-5, 0.0), "R": 8}, travel=stop(4, 0.0))
    E += ["land L floor"]
    E += pose(8, 30, 2, (0, 1.86, 0.15), -6, v(-30, 92), v(-30, 92), legs={"R": (2, 0.0)}, travel=stop(8, 0))
    E += ["land R floor"]
    E += pose(20, 12, 10, (0, 1.90, 0.1), -2, v(5, 40), v(5, 45), travel=stop(20, 0))
    E += stance_at(27, stop) + stance_at(36, stop)
    return E


def drgt_wall():
    """Stopped by a wall in the air: from the glide (DrgT 20 copied to frame 0), the hit at 4 (palms forward, knees up),
    the rock back, the fall pose at 24 held still to 64 (the loop)."""
    E = ["frame -1", "lift L", "lift R"] + pose(0, 40, 0, (0, 2.02, 0), -16, v(-30, 92), v(-30, 92), legs={"L": 42, "R": 50}, arms_home=True)
    E += pose(6, 5, 0, (0, 2.0, 0.15), 4, v(20, 25), v(20, 25), legs={"L": -3, "R": 5})
    E += pose(12, 15, 0, (0, 1.98, 0.05), 0, v(10, 50), v(10, 50), legs={"L": 10, "R": 20})
    E += pose(24, 15, 0, (0, 1.98, 0), 0, v(-6, 78), v(-6, 78), legs={"L": 20, "R": 35})
    E += ["frame 64", "copy controls 24"]
    return E


CLIPS = {"DrgT": drgt, "DrgTRun": drgt_run, "DrgTLand": lambda: drgt_land(False), "DrgTLandFall": lambda: drgt_land(True),
         "DrgTLandCoast": drgt_coast, "DrgTStop": drgt_stop, "DrgTWall": drgt_wall}

if __name__ == "__main__":
    print("; ".join(CLIPS[sys.argv[1]]()))
