"""The five emotes' key poses as q_edit edits (design/emotes.md). Prints one edit string for a clip:

  python emote_keys.py EmoteFloss     -> the edits; run them with  ./qe.sh EmoteFloss "$(python emote_keys.py EmoteFloss)"

Body references, R6 footage only (owner, 2026-12-11):
  EmoteFloss    Mad City's floss on an R6 body (YouTube bL-U-YNHVTk) for the R6 arm angles; the dance itself for the
                front/behind crossing and the hips swinging against the arms.
  EmoteWave     Roblox's own R6 "/e wave" (YouTube xJQN92BOi6w 0:06-0:10) and The Strongest Battlegrounds' "Wave".
  EmoteFlex     The Strongest Battlegrounds' "Flex" (YouTube TpmO9wBa6J0, about 10:54): the crab, then arms out level.
  EmoteBeckon   The Strongest Battlegrounds' "Come" (YouTube TpmO9wBa6J0, about 15:30): side on, the lead arm reaching
                out and pulling in to the chest.
  EmoteVictory  The Strongest Battlegrounds' "Victory Dance" (YouTube TpmO9wBa6J0, about 3:10): fists in front of the
                chest pumping in turn while the body turns side to side.

Simple and clean (owner, 2026-12-11): every pose is a held key, nothing wobbles between them; feet stay planted. A pose is
written as drg_keys.py writes it: chest lean (+ forward), turn (+ right), roll (+ right side down), the hip centre (root
space: x right, y up, z back), the head's pitch (- down), each arm as (up, way) in the chest's space (up: degrees above
the chest's level plane; way: 0 the chest's front, 90 out to its own side, 180 straight back; below 0 or past 180 it
crosses the body). Every clip loops: its last frame is a copy of frame 0."""
import math
import sys

SHOULDER_Y = 1.5  # the arm's joint above the hip centre, in the body's space
REACH = 4.0


def arm(side, up, way):
    s = 1 if side == "R" else -1
    u, w = math.radians(up), math.radians(way)
    d = (s * math.sin(w) * math.cos(u), math.sin(u), -math.cos(w) * math.cos(u))
    x, y, z = s * 1.5 + REACH * d[0], SHOULDER_Y + REACH * d[1], REACH * d[2]
    name = "'Right Arm'" if side == "R" else "'Left Arm'"
    return "aim %s %.2f %.2f %.2f body" % (name, x, y, z)


def head(pitch, turn=0.0):
    p, t = math.radians(pitch), math.radians(turn)
    return "aim Head %.2f %.2f %.2f body" % (6 * math.cos(p) * math.sin(t), 2.5 + 6 * math.sin(p), -6 * math.cos(p) * math.cos(t))


def pose(f, ar, al, lean=0.0, turn=0.0, roll=0.0, hip=(0.0, 2.0, 0.0), hd=0.0, hturn=0.0, slide=(0.0, 0.0), out=(0.0, 0.0)):
    """slide: (right arm, left arm) joint slide forward (+) or back (-), to carry a crossing arm clear of the torso.
    out: (right, left) slide along the arm away from the shoulder, so a raised arm clears the head."""
    e = ["frame %d" % f, "orient Body %g %g %g" % (turn, lean, roll), "place Body %.3f %.3f %.3f world" % hip]
    e += ["value 'Right Arm' loc x %.2f" % slide[0], "value 'Left Arm' loc x %.2f" % -slide[1]]
    e += ["value 'Right Arm' loc y %.2f" % -out[0], "value 'Left Arm' loc y %.2f" % -out[1]]
    e += [arm("R", *ar), arm("L", *al), head(hd, hturn), "key controls"]
    return e


def loop(end):
    return ["frame %d" % end, "copy controls 0"]


# ------------------------------------------------------------------ the floss: 4 beats of 30 frames (120 a minute)
CROSS_F, SIDE_F, SIDE_B, CROSS_B = (-27, -72), (-55, 80), (-55, 100), (-27, 245)


def floss():
    """Arms swing as a pair, hips the other way. Each arm loops round its own hip: across in front, out at its side,
    across behind, out at its side; the side is where it changes from front to behind. Beat 0 arms right (L across in
    front, R behind at its side), beat 1 left (R across behind, L in front at its side), beat 2 right (L across behind,
    R in front at its side), beat 3 left (R across in front, L behind at its side)."""
    SL = 0.75  # a crossing arm's joint slides this far forward (or back) to pass the torso
    E = []
    E += pose(0, SIDE_B, CROSS_F, turn=6, roll=2.5, hip=(-0.12, 2.0, 0), hd=-2, hturn=-6, slide=(-0.2, SL))
    E += pose(30, CROSS_B, SIDE_F, turn=-6, roll=-2.5, hip=(0.12, 2.0, 0), hd=-2, hturn=6, slide=(-SL, 0.2))
    E += pose(60, SIDE_F, CROSS_B, turn=6, roll=2.5, hip=(-0.12, 2.0, 0), hd=-2, hturn=-6, slide=(0.2, -SL))
    E += pose(90, CROSS_F, SIDE_B, turn=-6, roll=-2.5, hip=(0.12, 2.0, 0), hd=-2, hturn=6, slide=(SL, -0.2))
    E += loop(120)
    # half way between beats a crossing arm is still across the body: its slide holds there until it has cleared
    # the torso (keys on the slide only, the turn as it falls between the beats)
    R = [-0.2, -SL, 0.2, SL, -0.2]
    L = [SL, 0.2, -SL, -0.2, SL]
    for i in range(4):
        E.append("frame %d" % (i * 30 + 15))
        for name, vals, sign in (("'Right Arm'", R, 1), ("'Left Arm'", L, -1)):
            a, b = vals[i], vals[i + 1]
            hold = a if abs(a) > abs(b) else b
            E += ["value %s loc x %.2f" % (name, sign * 0.85 * hold), "key %s" % name]
    return E


def wave():
    """The right arm up beside the head, swinging out and in, 6 strokes of 20 frames; the body leans a little away."""
    E = []
    for i, f in enumerate(range(0, 120, 20)):
        up, way = (30, 88) if i % 2 == 0 else (52, 78)
        E += pose(f, (up, way), (-82, 96), roll=-3, hip=(-0.06, 2.0, 0), hd=2)
    return E + loop(120)


def flex():
    """Arms out level and set (0-50), down into the crab (65-115, chest over, fists together in front of the belly),
    back out (130-180)."""
    out = dict(ar=(18, 86), al=(18, 86), lean=-5, hd=2, out=(0.45, 0.45))
    crab = dict(ar=(-42, -34), al=(-42, -34), lean=14, hd=-2, hip=(0, 1.99, 0.05), slide=(0.7, 0.7))
    E = []
    for f, p in ((0, out), (50, out), (65, crab), (115, crab), (130, out)):
        E += pose(f, **p)
    return E + loop(180)


def beckon():
    """Side on (the chest turned 25 left, the right shoulder leading), the right arm out toward the other fighter and
    pulled in to the chest twice ("come on, come on"), then held out still to the loop."""
    base = dict(turn=-12, lean=-4, hd=2, hturn=10, al=(-76, 118))
    reach = dict(ar=(8, 22), **base)
    pull = dict(ar=(34, -18), slide=(0.3, 0.0), **dict(base, lean=-7))
    E = []
    for f, p in ((0, reach), (12, pull), (24, reach), (36, pull), (48, reach), (90, reach)):
        E += pose(f, **p)
    return E + loop(120)


def victory():
    """8 beats of 30: a fist punched up and forward in turn, the other fist at the chest, the chest turning toward the
    punch; the last two beats both fists up in a V."""
    up, chest = (48, 28), (2, -14)
    E = []
    for i in range(6):
        f = i * 30
        if i % 2 == 0:
            E += pose(f, up, chest, turn=-8, roll=3, hip=(0.08, 2.0, 0), hd=2, hturn=10, slide=(0.0, 0.35))
        else:
            E += pose(f, chest, up, turn=8, roll=-3, hip=(-0.08, 2.0, 0), hd=2, hturn=-10, slide=(0.35, 0.0))
    E += pose(180, (62, 70), (62, 70), lean=-4, hd=4, out=(0.3, 0.3))
    E += pose(210, (70, 62), (70, 62), lean=-5, hd=5, out=(0.3, 0.3))
    return E + loop(240)


CLIPS = {"EmoteFloss": (floss, 120), "EmoteWave": (wave, 120), "EmoteFlex": (flex, 180), "EmoteBeckon": (beckon, 120),
         "EmoteVictory": (victory, 240)}

if __name__ == "__main__":
    print("; ".join(CLIPS[sys.argv[1]][0]()))
