"""The Inferno's other moves. Kickboxing, the same hands and the same lean as his string (inferno.py).

python gold/anim/inferno_moves.py <out.json>

The uppercut comes out of a dip, the slam is a cross thrown falling, the counter a check hook (he leans out, then pivots in
behind it), the dash a flying cross. Strokes as in the Boxer's (counter.py, dash_punch_flow.py)."""

import sys

sys.path.insert(0, "gold/anim")
from kit import begin_moves  # noqa: E402

body, hit, move, finish = begin_moves("inferno")
CHIN_R, CHIN_L = (0.85, 0.75, -1.4), (-0.85, 0.75, -1.4)
ELBOW_R, ELBOW_L = (1.25, -0.6, -0.45), (-1.25, -0.6, -0.45)
OUT_R, OUT_L = (1.4, 0.6, -0.1), (-1.4, 0.6, -0.1)  # where a straight arm comes from
BACK_R, BACK_L = (1.8, -0.7, 1.5), (-1.8, -0.7, 1.5)  # a hand thrown back past the hip
UP_R = (1.7, 2.1, 1.1)  # behind the ear

# the lead uppercut: he dips off the line with that hand low, and the legs stand him up behind it
move("InfUp", [
    dict(at=3.2, s=0.6, pose=dict(body(30, (-0.26, 1, -0.5), (-0.22, -0.66, -0.05), R=CHIN_R, L=(-1.5, -0.95, -0.95)), RE=ELBOW_R, LE=(-1.4, 0.2, 0.1),
                                  LF=(-0.6, -2.97, -0.75), RF=(0.6, -2.97, 0.85), face=(-2, 6))),
    hit(11, "L", dict(body(-58, (-0.06, 1, -0.02), (0.05, 0.0, -0.5), R=CHIN_R), L=(0.0, 2.3, -2.35), LE=(-1.3, 0.35, -0.35),
                      LF=(-0.55, -2.97, -1.0), RF=(0.55, -2.97, -0.1), face=(-2, -6)), s=0.66, via=dict(L=(-1.2, -0.8, -1.9), RF=(0.6, -2.5, 0.3))),
    dict(at=15, s=1.3, pose=dict(body(-72, (-0.04, 1, 0.3), (0.06, 0.14, -0.55), R=CHIN_R), L=(0.2, 3.05, -1.5), face=(-4, -16))),
], home=37, end=56)

# falls with the fist behind his ear and throws the cross down through the floor
move("InfSlam", [
    dict(at=5, s=0.85, pose=dict(body(-52, (0.1, 1, 0.26), (0, 0.05, 0), R=UP_R), L=(-0.4, 0.4, -2.7), RE=(1.5, 0.55, 0.1), LE=OUT_L,
                                 RF=(0.55, -2.2, 1.5), LF=(-0.5, -1.8, -0.8), face=(-2, 14)),
         via=dict(R=(2.0, 0.6, -0.5))),
    dict(at=20, s=3.0, pose=dict(body(-66, (0.14, 1, 0.42), (0, 0, 0.05), R=(1.7, 2.0, 1.4)), L=(-0.5, 0.1, -2.7), RF=(0.55, -1.95, 1.7), LF=(-0.5, -1.7, -0.95), face=(-2, 20))),
    hit(36.6, "R", dict(body(62, (-0.3, 1, -0.92), (-0.05, -0.78, -0.4), L=BACK_L), R=(0.1, -2.4, -2.95), RE=OUT_R, LE=OUT_L,
                        LF=(-0.7, -2.97, -0.95), RF=(0.65, -2.8, 1.6), face=(2, 18)), s=0.6, via=dict(R=(1.9, 1.9, -1.0))),
    dict(at=43, s=1.3, pose=dict(body(72, (-0.32, 1, -1.0), (-0.05, -0.92, -0.46), L=(-1.9, -0.4, 1.7)), R=(0.05, -2.45, -2.9), face=(2, 10))),
], home=63, end=82)

# leans out of the way with the lead hand ready, then pivots in behind a hook
move("InfCtr", [
    dict(at=4, s=0.62, pose=dict(body(14, (0.12, 1, 0.42), (0.12, -0.28, 0.3), R=(0.6, 0.9, -1.4), L=(-1.45, 0.35, -0.95)), RE=ELBOW_R, LE=(-1.5, 0.1, 0.2),
                                 LF=(-0.5, -2.97, -0.7), RF=(0.6, -2.97, 1.0), face=(0, -4))),
    hit(18, "L", dict(body(-90, (0.3, 1, -0.28), (0.12, -0.2, -0.75), R=CHIN_R), L=(0.75, 0.85, -3.35), LE=(-1.35, 0.8, -0.2), RE=ELBOW_R,
                      LF=(-0.5, -2.97, -1.3), RF=(0.6, -2.97, 0.4), face=(-5, 4)), s=0.68, via=dict(L=(-2.9, 0.7, -0.5), LF=(-0.55, -2.55, -1.0))),
], home=37, end=58)

# runs in low behind his guard, and the cross goes with the back leg still in the air
move("InfDash", [
    dict(at=4.5, s=0.75, pose=dict(body(-48, (0.14, 1, -0.75), (0, -0.4, -0.1), R=BACK_R, L=(-0.7, 0.7, -1.6)), RE=(1.45, 0.5, 0.0), LE=ELBOW_L,
                                   RF=(0.55, -2.0, 2.3), LF=(-0.5, -2.9, 0.0), face=(0, -10)),
         via=dict(R=(2.0, 0.0, -0.5)), lag=dict(RF=1)),
    hit(20, "R", dict(body(80, (-0.4, 1, -0.6), (-0.05, -0.3, -0.7), L=CHIN_L), R=(-0.1, 0.6, -4.2), RE=OUT_R, LE=ELBOW_L,
                      RF=(0.45, -2.97, -0.9), LF=(-0.4, -1.5, 2.3), face=(6, 2)), s=0.72, via=dict(R=(3.0, 0.9, 0.1), RF=(0.55, -2.2, 0.6)), lag=dict(RF=-2.5, LF=-0.5)),
    dict(at=27, s=1.3, pose=dict(body(88, (-0.36, 1, -0.62), (-0.05, -0.4, -0.8), L=CHIN_L), R=(-0.2, 0.2, -4.1), LF=(-0.4, -1.9, 2.1), face=(8, 4))),
    dict(at=38, s=1.1, pose=dict(body(16, (0, 1, -0.34), (0, -0.16, -0.75), L=CHIN_L, R=(1.0, 0.5, -1.4)), RE=ELBOW_R, LF=(-0.4, -2.9, -0.5), face=(0, 6)),
         via=dict(LF=(-0.6, -2.4, 0.6))),
], home=52, end=72)

# R, the Fireball: everything coils behind the rear hand, then the cross that throws it, and he stays leaning into it
move("InfR", [
    dict(at=4.4, s=0.75, pose=dict(body(-70, (0.1, 1, 0.1), (0.05, -0.36, 0.2), R=(1.25, 0.75, -0.95)), L=(-0.2, 0.5, -2.75), RE=(1.55, 0.3, 0.95), LE=OUT_L,
                                   LF=(-0.5, -2.97, -0.8), RF=(0.7, -2.97, 1.1), face=(-4, 4)), via=dict(R=(1.5, 0.6, -0.7))),
    hit(12.4, "R", dict(body(82, (-0.3, 1, -0.4), (-0.05, -0.42, -0.95), L=BACK_L), R=(0.0, 0.45, -4.3), RE=OUT_R, LE=OUT_L,
                      RF=(0.55, -2.97, -1.2), LF=(-0.45, -2.97, 0.9), face=(6, 4)), s=0.78, via=dict(R=(2.1, 0.8, -0.6), RF=(0.65, -2.4, -0.1))),
    dict(at=24, s=1.5, pose=dict(body(92, (-0.28, 1, -0.46), (-0.05, -0.5, -1.05), L=(-1.9, -0.5, 1.7)), R=(-0.1, 0.38, -4.3), face=(8, 4))),
], home=37, end=56)

# T, the Blastoff: a dip, and the knee goes up through them with both hands thrown down behind it
move("InfT", [
    dict(at=1.8, s=0.46, pose=dict(body(-12, (0.06, 1, -0.5), (0, -0.7, -0.05), R=(1.7, -1.2, 1.1), L=(-1.7, -1.2, 1.1)), RE=(1.5, 0.35, 0.2), LE=(-1.5, 0.35, 0.2),
                                   RF=(0.6, -2.97, 0.6), LF=(-0.6, -2.97, -0.5), face=(0, 8))),
    hit(8, "RF", dict(body(26, (0.02, 1, 0.12), (0, 0.08, -0.4), R=(1.75, -1.0, 0.1), L=(-0.75, 0.9, -1.35)), LE=(-1.2, -0.3, -0.6),
                      RF=(-0.1, -0.35, -2.2), LF=(-0.4, -3.0, 0.5), face=(2, -2)), s=0.56, air=dict(RF=(0, 26))),
    dict(at=18, s=1.6, pose=dict(body(16, (0.0, 1, -0.06), (0, 0.04, -0.35), R=(1.8, -0.7, 0.0), L=(-0.8, 0.8, -1.4)), RF=(0.1, -1.0, -2.0), LF=(-0.35, -2.8, 1.1), face=(0, 6))),
], home=31, end=48, size=1.0)

# FLASHOVER, on the cutscene's clock (Core/UltimateFlashover): one punch. He coils, runs in low with the fist left behind, and
# buries it at frame 31; he strains into it while it heats; at 64 it goes off and he is driven through.
move("InfUlt", [
    dict(at=5, s=1.1, pose=dict(body(-66, (0.22, 1, -0.16), (0.05, -0.42, 0.1), R=(1.9, -0.5, 1.6)), L=(-0.1, 0.5, -2.8), RE=(1.5, 0.5, 0.1), LE=OUT_L,
                                RF=(0.7, -2.97, 1.1), LF=(-0.5, -2.97, -0.8), face=(-3, 4)), via=dict(R=(2.2, -0.5, -0.4))),
    dict(at=14, s=1.6, pose=dict(body(-76, (0.24, 1, -0.14), (0.05, -0.52, 0.12), R=(1.9, -0.4, 1.75)), L=(-0.05, 0.45, -2.85))),
    dict(at=20, s=0.66, pose=dict(body(-60, (0.5, 1, -0.5), (0, -0.4, -0.4), R=(1.9, -0.5, 1.7)), L=(0.0, 0.55, -3.2), RF=(0.4, -1.7, 2.2), LF=(-0.35, -2.97, -0.4), face=(-2, -4))),
    hit(30.8, "R", dict(body(66, (-0.26, 1, -0.14), (0, -0.4, -0.75), L=BACK_L), R=(0.02, 0.0, -3.86), RE=(1.12, 0.51, -0.05), LE=(-1.45, 0.46, 0.1),
                      RF=(0.6, -2.97, -1.0), LF=(-0.45, -2.97, 1.0), face=(4, 4)), s=0.62, via=dict(R=(1.6, 0.4, -2.0), RF=(0.5, -2.3, 0.4)), lag=dict(pos=-1.5, yaw=-0.8, up=0.6, RF=-2.0, R=-0.9, RE=-0.9)),
    dict(at=48, s=3.4, pose=dict(body(74, (-0.32, 1, -0.2), (0, -0.44, -0.78), L=(-1.95, -0.4, 1.6)), R=(0.0, 0.02, -3.87), face=(5, 10))),
    hit(69.6, "R", dict(body(92, (-0.4, 1, -0.16), (0, -0.52, -1.15), L=(-1.9, -0.9, 1.4)), R=(0.0, 0.2, -4.3), LF=(-0.35, -2.97, 0.8), face=(7, 2)), s=0.66),
    dict(at=80, s=2.2, pose=dict(body(98, (-0.4, 1, -0.22), (0, -0.56, -1.2), L=(-1.9, -0.8, 1.5)), R=(0.0, 0.18, -4.3))),
], home=97, end=111)

# the one it happens to (his forward is toward the fist). Upright, on straight legs: the chest gives, the rest follows late
HANG_R, HANG_L = (1.6, -1.55, -0.1), (-1.6, -1.55, -0.1)
SHOULDER_R, SHOULDER_L = (1.5, 0.45, -0.05), (-1.5, 0.45, -0.05)
FLOOR = dict(RF=(0.5, -3.0, 0.1), LF=(-0.5, -3.0, -0.1))
move.scene("InfUltHit", dict(body(-4, (0, 1, -0.05), (0, 0, 0), R=HANG_R, L=HANG_L), RE=SHOULDER_R, LE=SHOULDER_L, face=(0, 6), **FLOOR), [
    dict(at=16, s=2.6, pose=dict(body(2, (0, 1, -0.02), (0, 0.02, 0), R=(1.65, -1.5, -0.3), L=(-1.65, -1.5, -0.3)), face=(0, 2))),
    dict(at=31.8, s=0.42, hard=1.2, pose=dict(body(0, (0, 1, -0.22), (0, 0, 0.2), R=(1.5, -0.75, -1.5), L=(-1.5, -0.75, -1.5)), face=(0, 22), **FLOOR),
         lag=dict(pos=0, up=0.4, yaw=0, face=2.6, R=2.4, L=3.2)),
    dict(at=50, s=3.2, pose=dict(body(0, (0, 1, 0.08), (0, 0.02, 0.1), R=(1.9, -0.9, -1.0), L=(-1.9, -0.9, -1.0)), face=(0, -24)), lag=dict(face=3, R=2, L=4)),
    dict(at=65.4, s=0.6, hard=1.2, pose=dict(body(0, (0, 1, -0.5), (0, 0, 0.4), R=(1.7, 0.0, -1.95), L=(-1.7, -0.15, -1.95)), RF=(0.6, -2.85, -0.4), LF=(-0.6, -2.8, -0.75), face=(0, 26)),
         lag=dict(pos=-0.6, up=0, yaw=0, face=2, R=1.6, L=2.2, RF=1.6, LF=2.4)),
    dict(at=84, s=3.6, pose=dict(body(6, (-0.05, 1, -0.58), (0, 0, 0), R=(2.0, 0.6, -1.8), L=(-2.0, 0.4, -1.8)), RF=(0.75, -2.4, -1.3), LF=(-0.7, -2.1, -1.7), face=(0, 8))),
], 111)

if __name__ == "__main__":
    finish()
