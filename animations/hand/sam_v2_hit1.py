"""Samurai M1 string v2, HIT 1: the key poses as stills, for the director's check before any motion.

Blueprint: design/kits/samurai_m1_string_blueprint_v2.md (agreed 2026-11-30). The actor: a lean, trained swordsman,
focused and pressing forward, everything acted out like an anime ("make every emotion out in your face"). Hit 1 is
the clean, confident one: a shallow descending diagonal "/" seen from behind (about 25 degrees below level),
raised to the upper right, down through the chest, finishing low on the left. The body starts the cut, the
heavy blade lags and carries well past (about 45 degrees), he brakes it in a locked pose, then settles.

Poses (one per frame here; the timing comes after the poses are agreed):
  READY    the stance the string starts from
  LOAD     the exaggerated wind-up: hips and chest twisted far right, shoulders hunched (hands high by the ear),
           head tucked and locked on the target, the blade up and back above the right shoulder, front foot light
  DRIVE    the hips and chest have already fired toward the target; the hands and blade lag behind on the right
  STRIKE   the blade crossing the centre at mid-chest, arms reaching for the target, the front foot stamped
           forward with the body dropping onto it, the exhale
  CARRY    the blade overshot low to the left and back, the torso yanked after it, the head a beat behind
  BRACE    he has stopped it: a locked, tense pose, blade low left, back foot dragged up, chest pushed forward
  SETTLE   the tension lets go a little: the blade rises slightly, the breath comes back in

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_v2_hit1.py -- block
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP, KNEE, P  # noqa: E402

READY = P["READY"]
FRONT_FOOT = (-0.6, 0, 1.15, -5)
STAMPED = (-0.6, 0, 1.8, -5)  # the front foot stamped two thirds of a stud forward
BACK_FOOT = (0.8, 0, -1.05, 35)
DRAGGED = (0.75, 0, -0.55, 30)  # the back foot dragged up after the stamp

POSES = [
    ("READY", READY),
    ("LOAD", dict(READY, turn=-68, lean=4, bank=6, hips=(0.15, -0.38, -0.2),
                  hilt=(1.4, 4.0, -0.2), blade=(0.45, 0.7, -0.55), l_beside=0.4,
                  r_from=(0.0, 0.25, 0.0), l_from=(0.1, 0.25, 0.1),
                  l_foot=(-0.6, 0.12, 1.2, -5), l_knee=(0, 0.25, 0.7), r_foot=BACK_FOOT,
                  head=(10, 12), head_off=(0.05, -0.18, 0.08))),
    ("DRIVE", dict(READY, turn=-20, lean=12, bank=2, hips=(0.08, -0.42, 0.25),
                   hilt=(1.7, 3.8, 0.6), blade=(0.75, 0.42, -0.35),
                   l_foot=(-0.6, 0.15, 1.5, -5), l_knee=(0, 0.25, 0.8), r_foot=BACK_FOOT,
                   head=(8, 4), head_off=(0, -0.1, 0.12))),
    ("STRIKE", dict(READY, turn=14, lean=17, bank=-3, hips=(0.0, -0.5, 0.65),
                    hilt=(0.1, 3.4, 2.4), blade=(-0.12, -0.05, 1), l_beside=0.5,
                    l_foot=STAMPED, l_knee=(0, 0.3, 0.9), r_foot=BACK_FOOT,
                    head=(6, -2), head_off=(0, -0.12, 0.2))),
    ("CARRY", dict(READY, turn=45, lean=19, bank=-8, hips=(-0.12, -0.52, 0.72),
                   hilt=(-1.0, 2.7, 1.5), blade=(-0.7, -0.32, -0.55), l_beside=0.2,
                   l_foot=STAMPED, l_knee=(0, 0.3, 0.9), r_foot=BACK_FOOT,
                   head=(6, -8), head_off=(0, -0.12, 0.15))),
    ("BRACE", dict(READY, turn=42, lean=15, bank=-6, hips=(-0.1, -0.45, 0.85),
                   hilt=(-0.95, 2.8, 1.5), blade=(-0.82, -0.28, -0.42), l_beside=0.15,
                   l_foot=STAMPED, l_knee=(0, 0.25, 0.85), r_foot=DRAGGED,
                   head=(5, -14), head_off=(0, -0.06, 0.18))),
    ("SETTLE", dict(READY, turn=38, lean=12, bank=-4, hips=(-0.08, -0.38, 0.82),
                    hilt=(-0.9, 2.95, 1.45), blade=(-0.85, -0.2, -0.4), l_beside=0.15,
                    l_foot=STAMPED, l_knee=(0, 0.2, 0.8), r_foot=DRAGGED,
                    head=(4, -12), head_off=(0, -0.02, 0.15))),
]

if __name__ == "__main__":
    names = sorted({key for _, pose in POSES for key in pose})
    channels = {key: [(i + 1, pose.get(key, kit_clip.DEFAULTS.get(key)), "step") for i, (_, pose) in enumerate(POSES)]
                for key in names}
    beats = [(i + 1, name) for i, (name, _) in enumerate(POSES)]
    kit_clip.make("SamV2Hit1Poses", channels, 1, len(POSES), beats, sheet="sam_v2_hit1", grip=GRIP,
                  views=("zoom", "side", "front"), preview=True)
