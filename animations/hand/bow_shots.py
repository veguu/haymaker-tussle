"""The Archer's chain: bow shots. The bow arm (the LEFT) is thrown out level at the target and stays there; the
right hand comes to the string in front, draws back past the cheek and lets go: the release is the clip's
"contact" (the right hand's fastest frame is the snap back off the string), so the arrow leaves on the strike.

  BowShot       the snap shot (chain hits 1 to 3): a half draw, quick
  BowShotFull   the finisher: a full draw with the body leaning back into it, then a long follow-through

No stand-in bow here (the maker's stand-in is for the right hand). The body stands side-on like an archer:
the left shoulder leads.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/bow_shots.py -- block|spline
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402

bc = punch_clip.bc
GUARD = punch_clip.GUARD
FAIL = ("fist drift", "lowest corner", "half visible", "hold 8 to 12")
BOW_ARM = ("aim", 6, 2, 1.38)  # the left arm: nearly straight ahead, level, locked out


def pitched(side, angles, pitch):
    """A world aim (sweep, lift[, reach]) tipped `pitch` degrees down about the level line across the shot."""
    x, y, z = bc.aim(side, angles[0], angles[1])
    p = math.radians(pitch)
    up, forward = y * math.cos(p) + z * math.sin(p), -z * math.cos(p) + y * math.sin(p)
    out = (math.degrees(math.atan2(side * x, forward)), math.degrees(math.asin(max(-1.0, min(1.0, up)))))
    return out + tuple(angles[2:])


def shot(name, turn, draw, release, frames, lean=0, pitch=0):
    """`pitch`: the whole shot tipped that many degrees DOWN (the Archer's T looses under the vault): the body is
    tipped toward the aim (a lean and a bank, because the archer stands side-on) and both arms' aims with it, so
    the hand still meets the string."""
    ant, drawn, mid, loose, follow, hold, end = frames

    def tip(spec):
        if not pitch:
            return spec
        t = math.radians(spec["turn"])
        out = dict(spec, lean=spec["lean"] + pitch * math.cos(t), bank=spec["bank"] + pitch * math.sin(t))
        out["fist"] = pitched(1, spec["fist"], pitch)
        out["left"] = ("aim",) + pitched(-1, spec["left"][1:], pitch)
        return out

    nock = dict(lean=lean + 3, bank=-2, turn=turn * 0.6, fwd=0.05, side=-0.04, fist=(-14, 4, 1.05), left=BOW_ARM,
                head=(-2, -turn * 0.55))
    full = dict(lean=lean, bank=-3, turn=turn, fwd=-0.06, side=-0.06, fist=draw, left=BOW_ARM, head=(-2, -turn * 0.9))
    loosed = dict(full, fist=release, lean=lean - 1.5)
    followed = dict(loosed, fist=(release[0] + 13, release[1] - 4, release[2]), lean=lean - 3.5)
    poses = [(1, "GUARD", GUARD), (ant, "NOCK", tip(nock)), (drawn, "DRAWN", tip(full)), (loose, "RELEASE", tip(loosed)),
             (follow, "FOLLOW", tip(followed)), (hold, "HOLD END", tip(loosed)), (end, "GUARD", GUARD)]
    drives = [dict(frame=mid, a=drawn, b=loose, share=0.35, name="LOOSE")]
    punch_clip.make(name, poses, windup_end=drawn, strike=loose, hold_end=hold, drives=drives, sheet=name.lower(),
                    expect_fail=FAIL)


# the right hand: drawn = ON THE STRING (measured with the drawn bow in the bow hand, animations/hand/weapon_proofs.py:
# the arm aimed 17 degrees across the body, 6 up, its end 2.2 studs from the shoulder); released = flung back behind the ear
shot("BowShot", turn=-52, draw=(-17, 6, 0.95), release=(120, 22, 0.80), frames=(5, 8, 9, 10, 13, 17, 32))
shot("BowShotFull", turn=-64, draw=(-17, 6, 1.20), release=(138, 18, 0.95), frames=(7, 14, 15, 16, 20, 25, 46),
     lean=-5)
# The Archer's T (Arrow Rain): the snap shot tipped 55 degrees down, loosed under the vault.
shot("BowRain", turn=-52, draw=(-17, 6, 0.95), release=(120, 22, 0.80), frames=(5, 8, 9, 10, 13, 17, 32), pitch=55)
