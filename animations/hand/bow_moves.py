"""SUPERSEDED 2026-12-02 by bow_v2.py (the Archer remade in kit_clip.py's bow mode; design/kits/archer_blueprint_v2.md). The Archer's other moves. The chain and the T's downward shot are in bow_shots.py; these come out of the guard
(bow_stance.py) and go home to it.

The owner's animation brief (2026-11-30, ARCHER):
  BowSlam   jump then M1: "roll the left shoulder down and outward so both arms frame a triangle ... release one
            arrow just ahead of the archer ... Land on bent legs with the bow clear of the floor. Show an actual
            nock, draw, release. The downward shot is one arrow; T has several."
  BowRise   M1 then Space: "cants the bow upward from close range and shoots on leg extension ... It is visibly an
            arrow release and has no punching gesture."
  BowBlock  F held: "F turns the bow crosswise and tucks the drawing elbow" (loops)
  BowCheck  the counter: "redirects with a short outward bow-hand check, then immediately frees the draw hand"

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/bow_moves.py -- block|spline
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402
from bow_stance import BOW_GUARD  # noqa: E402

bc = punch_clip.bc
GUARD = BOW_GUARD
FAIL = ("fist drift", "lowest corner", "half visible", "hold 8 to 12", "arms on Guard")
BOW_ARM = ("aim", 6, 2, 1.38)
DRAW = (-17, 6, 0.95)
REACH = (-14, 4, 1.05)
FLUNG = (135, 28, 0.85)  # flung back behind the ear (was 120, 22: no snap; 2026-12-01, as bow_shots.py)


def pitched(side, angles, pitch):
    """A world aim (sweep, lift[, reach]) tipped `pitch` degrees down (negative = up) about the level line across
    the shot."""
    x, y, z = bc.aim(side, angles[0], angles[1])
    p = math.radians(pitch)
    up, forward = y * math.cos(p) + z * math.sin(p), -z * math.cos(p) + y * math.sin(p)
    out = (math.degrees(math.atan2(side * x, forward)), math.degrees(math.asin(max(-1.0, min(1.0, up)))))
    return out + tuple(angles[2:])


def tipped(spec, pitch):
    """The whole shot tipped: the body toward the aim (a lean and a bank, because the archer stands side-on) and
    both arms' aims with it, so the hand still meets the string."""
    t = math.radians(spec["turn"])
    out = dict(spec, lean=spec["lean"] + pitch * math.cos(t), bank=spec["bank"] + pitch * math.sin(t))
    out["fist"] = pitched(1, spec["fist"], pitch)
    out["left"] = ("aim",) + pitched(-1, spec["left"][1:], pitch)
    return out


ONLY = os.environ.get("HT_ONLY")  # build just this clip (the string-gap search)


def shot(name, pitch, frames, landing=None, draw=DRAW):
    if ONLY and ONLY != name:
        return
    at_nock, drawn, mid, loose, follow, hold, end = frames
    nock = dict(lean=3, bank=-2, turn=-31, fwd=0.05, side=-0.04, fist=REACH, left=BOW_ARM, head=(-2, 29))
    full = dict(lean=0, bank=-3, turn=-52, fwd=-0.06, side=-0.06, fist=draw, left=BOW_ARM, head=(-2, 47))
    # The release SNAPS (as bow_shots.py, 2026-12-01): the body recoils and the bow arm kicks up, then settles.
    loosed = dict(full, fist=FLUNG, lean=-3.0, left=("aim", BOW_ARM[1], BOW_ARM[2] + 5, BOW_ARM[3]))
    followed = dict(loosed, fist=(FLUNG[0] + 13, FLUNG[1] - 4, FLUNG[2]), lean=-6.0,
                    left=("aim", BOW_ARM[1], BOW_ARM[2] + 3, BOW_ARM[3]))
    last = landing or tipped(loosed, pitch)
    poses = [(1, "GUARD", GUARD), (at_nock, "NOCK", tipped(nock, pitch)), (drawn, "DRAWN", tipped(full, pitch)),
             (loose, "RELEASE", tipped(loosed, pitch)), (follow, "FOLLOW", tipped(followed, pitch)),
             (hold, "HOLD END", last), (end, "GUARD", GUARD)]
    punch_clip.make(name, poses, windup_end=drawn, strike=loose, hold_end=hold,
                    drives=[dict(frame=mid, a=drawn, b=loose, share=0.35, name="LOOSE")], sheet=name.lower(),
                    expect_fail=FAIL)


# The slam: one arrow loosed steeply down ahead of the feet, then the knees take the landing with the bow held
# level out in front, clear of the floor.
LANDED = dict(lean=22, bank=0, turn=-30, fwd=0.10, side=0, fist=(-8, -50, 0.9), left=("aim", 14, -6, 1.2),
              head=(6, 20))
shot("BowSlam", 62, (4, 7, 8, 9, 12, 18, 36), landing=LANDED)

# The rising shot: the bow canted up from close range, loosed as the legs extend.
# The rising shot tips both arms 38 degrees up, and the plain DRAW then left the hand 0.76 studs off the string.
# Searched with bow_check.py (2026-12-01): this aim puts it 0.44 away, the quick shots' own range (Studio: 0.36).
RISE_DRAW = tuple(float(v) for v in os.environ["HT_RISE_DRAW"].split(",")) if os.environ.get("HT_RISE_DRAW") else (-25, -14, 0.7)
shot("BowRise", -38, (5, 8, 9, 10, 13, 18, 34), draw=RISE_DRAW)

# The block: the bow turned crosswise in front of the chest, the drawing elbow tucked.
BLOCK = dict(lean=12, bank=0, turn=-6, fwd=-0.06, side=0, fist=("guard", (-0.10, -0.25, -0.10)),
             left=("aim", -34, 8, 1.0), head=(8, 4))
if not ONLY:
  punch_clip.make("BowBlock",
                [(1, "BLOCK", BLOCK),
                 (25, "BREATH", dict(BLOCK, lean=13.5, fwd=-0.08, left=("aim", -34, 6, 1.0))),
                 (49, "BLOCK", BLOCK)],
                windup_end=None, strike=None, hold_end=None, sheet="bowblock", loop=True, priority="Action")

# The counter: a short outward check with the bow hand, the drawing hand kept free.
SET = dict(lean=10, bank=0, turn=-4, fwd=-0.06, side=0, fist=("guard", (-0.05, -0.20, -0.05)),
           left=("aim", -30, 6, 1.0), head=(4, 2))
OUT = dict(lean=8, bank=-5, turn=-34, fwd=0.14, side=-0.18, fist=("guard", (0.10, -0.30, 0.10)),
           left=("aim", 34, 4, 1.34), head=(-2, 30))
if not ONLY:
  punch_clip.make("BowCheck",
                [(1, "GUARD", GUARD), (4, "ANTICIPATION", dict(SET, lean=9)), (5, "SET", SET), (7, "CONTACT", OUT),
                 (10, "PRESS", dict(OUT, left=("aim", 38, 4, 1.36), turn=-38)), (15, "HOLD END", OUT),
                 (30, "GUARD", GUARD)],
                windup_end=5, strike=7, hold_end=15,
                drives=[dict(frame=6, a=5, b=7, share=0.42, name="CHECK")], sheet="bowcheck", expect_fail=FAIL)
