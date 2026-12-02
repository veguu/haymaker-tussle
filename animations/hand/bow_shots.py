"""SUPERSEDED 2026-12-02 by bow_v2.py (the Archer remade in kit_clip.py's bow mode; design/kits/archer_blueprint_v2.md). The Archer's chain: four bow shots that FLOW, and the downward shot of its T. The LEFT hand holds the bow out,
the right hand comes to the string, draws back past the cheek and lets go: the release is the clip's "contact"
(the right hand's fastest frame is the snap back off the string), so the arrow leaves on the strike.

The owner's animation brief (2026-11-30), for these four:
  1 BowShot      "Snap shot: nock low, push the bow hand out as the other hand draws back"
  2 BowShot2     "Recover the draw hand off the cheek, re-nock visibly, release from a slightly canted bow"
  3 BowShot3     "Step slightly to the other side while keeping the arrow aimed and release a shoulder-height shot"
  4 BowShotFull  "Seat both feet, draw visibly farther, open the chest and release a strong fourth shot. The string
                 returns to neutral and the right hand recoils along the jaw."
"Wrap quick re-nocks into the preceding recovery so fingers never appear to fire an empty string."

So each quick shot ENDS with the drawing hand back at the string (RENOCK, held a moment) while the bow arm stays out,
and the next shot's first key is that pose: thrown in rhythm the archer never lowers the bow between shots. Thrown
alone, the shot settles home to the guard (bow_stance.py). The game shows the arrow on the string from each clip's
re-nock (Config/KitWeapons Bow.Clips; the frames here are where those times come from).

No stand-in bow in the sheets (the maker's stand-in is for the right hand). The body stands side-on like an archer:
`turn` negative brings the left shoulder forward.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/bow_shots.py -- block|spline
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
BOW_ARM = ("aim", 6, 2, 1.38)  # the left arm: nearly straight ahead, level, locked out
# the right hand: ON THE STRING at full draw (measured with the drawn bow in the bow hand: the arm aimed 17 degrees
# across the body, 6 up, its end 2.2 studs from the shoulder; in Studio the hand is 0.36 studs from the nock)
DRAW = (-17, 6, 0.95)
REACH = (-14, 4, 1.05)  # as near the string at rest as a rigid arm gets


def pitched(side, angles, pitch):
    """A world aim (sweep, lift[, reach]) tipped `pitch` degrees down about the level line across the shot."""
    x, y, z = bc.aim(side, angles[0], angles[1])
    p = math.radians(pitch)
    up, forward = y * math.cos(p) + z * math.sin(p), -z * math.cos(p) + y * math.sin(p)
    out = (math.degrees(math.atan2(side * x, forward)), math.degrees(math.asin(max(-1.0, min(1.0, up)))))
    return out + tuple(angles[2:])


def renocked(turn, lean=2, bank=-2, side=-0.04):
    """A quick shot's last picture: the bow still out, the drawing hand back at the string with the next arrow."""
    return dict(lean=lean, bank=bank, turn=turn * 0.7, fwd=0.02, side=side, fist=REACH, left=BOW_ARM,
                head=(-2, -turn * 0.62))


def shot(name, start, nock, full, release, frames, finish=None, pitch=0):
    """start: the pose the shot is entered from (the guard, or the re-nock of the shot before). nock: the hand come
    to the string. full: full draw. release: where the freed hand is flung. finish: the re-nock this shot ends in
    (None = it goes home to the guard). `pitch`: the whole shot tipped that many degrees DOWN (the T)."""
    def tip(spec):
        if not pitch:
            return spec
        t = math.radians(spec["turn"])
        out = dict(spec, lean=spec["lean"] + pitch * math.cos(t), bank=spec["bank"] + pitch * math.sin(t))
        out["fist"] = pitched(1, spec["fist"], pitch)
        out["left"] = ("aim",) + pitched(-1, spec["left"][1:], pitch)
        return out

    at_nock, drawn, mid, loose, follow, back, hold, end = frames
    # THE RELEASE SNAPS (2026-12-01, blueprint design/kits/archer_string_blueprint_v1.md): the body recoils back and
    # the bow arm kicks up a little on the loose, then settles; the full-draw pose itself is untouched (its arm
    # angles were measured against the real bow in Studio).
    kick = lambda arm, up: (arm[0], arm[1], arm[2] + up, arm[3]) if arm and arm[0] == "aim" else arm  # noqa: E731
    loosed = dict(full, fist=release, lean=full["lean"] - 3.0, left=kick(full.get("left"), 5))
    followed = dict(loosed, fist=(release[0] + 13, release[1] - 4, release[2]), lean=full["lean"] - 6.0,
                    left=kick(full.get("left"), 3))
    poses = [(1, "FROM", start), (at_nock, "NOCK", tip(nock)), (drawn, "DRAWN", tip(full)),
             (loose, "RELEASE", tip(loosed)), (follow, "FOLLOW", tip(followed))]
    if finish:
        # A LIVE hold: the chest rises and settles while the next arrow waits (never frozen for 20 frames).
        breath = (back + hold) // 2
        poses += [(back, "RENOCK", finish), (breath, "BREATH", dict(finish, lean=finish["lean"] + 2.2, bank=finish["bank"] - 1)),
                  (hold, "RENOCK HELD", dict(finish, lean=finish["lean"] + 0.8))]
    else:
        poses += [(back, "SETTLE", tip(dict(loosed, fist=(release[0] - 30, release[1] - 10, release[2])))),
                  (hold, "HOLD END", tip(dict(loosed, fist=(release[0] - 34, release[1] - 12, release[2]))))]
    poses.append((end, "GUARD", GUARD))
    drives = [dict(frame=mid, a=drawn, b=loose, share=0.35, name="LOOSE")]
    punch_clip.make(name, poses, windup_end=drawn, strike=loose, hold_end=hold, drives=drives, sheet=name.lower(),
                    expect_fail=FAIL)


QUICK = (5, 8, 9, 10, 13, 19, 40, 56)  # nock, drawn, drive, loose, follow, re-nock, re-nock held, guard
FLUNG = (135, 28, 0.85)  # the freed hand, flung back behind the ear (was 120, 22: no snap)

# 1: the snap shot. The bow comes up out of the guard as the hand comes to the string: nocked low, pushed out.
N1 = dict(lean=5, bank=-2, turn=-32, fwd=0.05, side=-0.04, fist=(-12, -18, 1.05), left=("aim", 10, -12, 1.30),
          head=(-2, 26))
D1 = dict(lean=0, bank=-3, turn=-52, fwd=-0.06, side=-0.06, fist=DRAW, left=BOW_ARM, head=(-2, 47))
R1 = renocked(-52)
shot("BowShot", GUARD, N1, D1, FLUNG, QUICK, finish=R1)

# 2: straight on from the re-nock, the bow canted (the whole upper body banks, and the bow with it).
N2 = dict(R1, bank=5, lean=3)
D2 = dict(lean=1, bank=11, turn=-56, fwd=-0.04, side=-0.02, fist=(-17, 9, 0.95), left=("aim", 6, 5, 1.38),
          head=(-4, 50))
R2 = renocked(-50, bank=4, side=0.04)
shot("BowShot2", R1, N2, D2, (138, 30, 0.85), (3, 8, 9, 10, 13, 19, 40, 56), finish=R2)

# 3: a small step to the other side, the arrow still on its line: a shoulder-height shot.
N3 = dict(R2, side=0.12, bank=0)
D3 = dict(lean=-2, bank=-4, turn=-46, fwd=-0.02, side=0.20, fist=(-19, 7, 0.95), left=("aim", 4, 3, 1.38),
          head=(-2, 42))
R3 = renocked(-58, lean=0, bank=-3, side=0.10)
shot("BowShot3", R2, N3, D3, (132, 26, 0.85), (3, 8, 9, 10, 13, 19, 40, 56), finish=R3)

# 4: the strong shot. Both feet seated, drawn visibly farther, the chest opened; the hand recoils along the jaw
# and the archer goes home.
N4 = dict(R3, lean=-2, turn=-50, side=0.02, fwd=-0.04)
D4 = dict(lean=-5, bank=-3, turn=-64, fwd=-0.10, side=-0.06, fist=(-17, 6, 1.20), left=BOW_ARM, head=(-2, 58))
shot("BowShotFull", R3, N4, D4, (150, 24, 1.0), (5, 14, 15, 16, 20, 26, 31, 50))

# The Archer's T (Arrow Rain): the snap shot tipped 55 degrees down, loosed under the vault. Out of the guard and
# home to it: it is thrown on its own beats, not in the chain.
NR = dict(lean=3, bank=-2, turn=-31, fwd=0.05, side=-0.04, fist=REACH, left=BOW_ARM, head=(-2, 29))
shot("BowRain", GUARD, NR, D1, FLUNG, (5, 8, 9, 10, 13, 17, 21, 32), pitch=55)
