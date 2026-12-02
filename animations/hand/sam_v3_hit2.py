"""Samurai M1 string v3, HIT 2: the key poses as stills, for the director's check before any motion.

Blueprint: design/kits/samurai_m1_string_blueprint_v3.md, section 5. The rightward "\" BACKHAND, one hand, a plain
hit (rung 1). It starts where hit 1's endlag leaves the sword (sam_v3_cut1.CHAMBER: out on the left, near level), so
it needs almost no lift. It is hit 1 mirrored but NOT identical: a touch quicker (the blade is already moving), it
finishes a little higher, the carry is shorter. The left fist, tucked at the chest on hit 1, swings out to the left
as the counterweight while the sword goes right. The back foot adjusts a fifth of a stud.

Poses (one per frame here):
  START    hit 1's chamber: the sword out on the left, the arm drawn in a little
  LIFT     the sword hand rises in front of the left shoulder (no higher), the blade up and out to the left
  SWEEP    the passing frame: the torso turning right, the blade crossing the centre at chest height
  END      contact: the arm out to the front-right, the blade past the body's outline on the right, a little back
           toward the camera, a touch higher than hit 1's end; the left fist thrown out to the left
  CARRY    a shorter carry than hit 1
  SETTLE   caught (in the string, hit 3 starts from here)

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_v3_hit2.py -- block
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP  # noqa: E402
from sam_v3_cut1 import CHAMBER  # noqa: E402

BACK_IN = (0.8, 0, -0.85, 35)  # the back foot drawn up a fifth of a stud

POSES = [
    ("START", CHAMBER),
    ("LIFT", dict(CHAMBER, turn=44, lean=6, hips=(-0.05, -0.21, 0.12), hilt=(-1.1, 3.4, 0.85),
                  r_from=(-0.45, -0.1, 0.2), blade=(-0.75, 0.33, -0.55), l_hand=(-0.8, 3.3, 0.85), head=(3, 0))),
    ("SWEEP", dict(CHAMBER, turn=0, lean=7, hips=(0, -0.21, 0.12), hilt=(-0.1, 3.25, 1.45), r_from=(0, 0, 0),
                   blade=(0.3, -0.04, 0.95), l_hand=(-1.3, 2.95, 1.25), head=(3, 0))),
    ("END", dict(CHAMBER, turn=-30, lean=8, hips=(0.05, -0.22, 0.15), hilt=(1.6, 2.65, 0.6), r_from=(0, 0, 0),
                 blade=(0.9, -0.03, -0.42), l_hand=(-1.65, 2.4, 0.6), r_foot=BACK_IN, head=(3, 0))),
    ("CARRY", dict(CHAMBER, turn=-34, lean=9, hips=(0.06, -0.23, 0.15), hilt=(1.7, 2.58, 0.5), r_from=(0, 0, 0),
                   blade=(0.88, -0.1, -0.47), l_hand=(-1.7, 2.35, 0.5), r_foot=BACK_IN, head=(3, 0))),
    ("SETTLE", dict(CHAMBER, turn=-31, lean=8, hips=(0.05, -0.22, 0.15), hilt=(1.62, 2.65, 0.57), r_from=(0, 0, 0),
                    blade=(0.9, -0.05, -0.43), l_hand=(-1.6, 2.42, 0.62), r_foot=BACK_IN, head=(3, 0))),
]

if __name__ == "__main__":
    names = sorted({key for _, pose in POSES for key in pose})
    channels = {key: [(i + 1, pose.get(key, kit_clip.DEFAULTS.get(key)), "step") for i, (_, pose) in enumerate(POSES)]
                for key in names}
    beats = [(i + 1, name) for i, (name, _) in enumerate(POSES)]
    kit_clip.make("SamV3Hit2Poses", channels, 1, len(POSES), beats, sheet="sam_v3_hit2", grip=GRIP,
                  views=("zoom", "side", "front"), preview=True)
