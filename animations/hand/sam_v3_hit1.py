"""Samurai M1 string v3, HIT 1: the key poses as stills, for the director's check before any motion.

Blueprint: design/kits/samurai_m1_string_blueprint_v3.md (agreed 2026-11-30). A plain hit, rung 1 on the size
ladder: the weakest, most-used attack. ONE hand on the katana (the director: "one handed is better, probably flows
better"), the left fist a loose counterweight in front of the stomach. Basis: R6 sword M1s, above all The Strongest
Battlegrounds' katana fighter from the game camera (study/refs/r6_fight_anim/gallery/104 and 106): almost no
wind-up, the torso turning about 30 degrees, the arm swinging out so the blade sweeps on a shallow diagonal at
chest height and ends far past the body, upright, small legs.

Poses (one per frame here; timing comes after the poses are agreed):
  READY    the one-handed ready stance: blade low at the right, trailing back; left fist loose at the stomach
  LIFT     the only wind-up: torso 20 degrees further right, the sword hand up to the front of the right shoulder
           (never higher), the blade out to the right with the tip at head height; left fist drifts forward
  SWEEP    the passing frame: the torso turning left, the blade crossing the centre at chest height, a frame behind
           the hand
  END      contact: the arm out across the front to the left, nearly straight; the blade on past the body's
           outline, nearly level, tip a little low; the left fist tucked at the chest
  CARRY    the blade's weight carries it about 10 degrees further and a little lower
  SETTLE   caught and settled back a few degrees (in the string this is hit 2's starting point)

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_v3_hit1.py -- block
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP, STAND  # noqa: E402

ONE = dict(STAND, l_free=1.0)  # the left hand is off the hilt: it goes to l_hand
SLID = (-0.6, 0, 1.35, -5)  # the front foot slid a fifth of a stud forward on the cut

POSES = [
    ("READY", dict(ONE, turn=-25, lean=6, hips=(0, -0.2, 0), hilt=(1.25, 2.3, 0.1), blade=(0.4, -0.45, -0.8),
                   l_hand=(-0.3, 2.65, 1.05), head=(3, 0))),
    ("LIFT", dict(ONE, turn=-45, lean=5, hips=(0.05, -0.2, -0.05), hilt=(1.15, 3.5, 0.45), blade=(0.75, 0.33, -0.55),
                  l_hand=(-0.3, 2.6, 1.6), head=(3, 0))),
    ("SWEEP", dict(ONE, turn=0, lean=7, hips=(0, -0.21, 0.08), hilt=(0.35, 3.25, 1.35), blade=(-0.3, -0.08, 0.95),
                   l_hand=(-0.7, 2.85, 1.2), head=(3, 0))),
    # The follow-through ends OUT TO THE SIDE and a little back toward the camera, as in the TSB reference: a
    # blade left pointing forward hides behind the body from the game camera. The sword arm is slid in across the
    # chest and dropped (R6 cheats) so the forearm shows past the body's outline BELOW the left arm
    # (higher, the blade seemed to come out of the left arm from behind); the left fist tucks in front of the chest, where the torso hides it
    # from behind (by the left hip it hung in front of the camera and covered the sword arm).
    ("END", dict(ONE, turn=40, lean=8, hips=(-0.05, -0.22, 0.15), hilt=(-1.5, 2.45, 0.8), r_from=(-0.55, -0.2, 0.2),
                 blade=(-0.9, -0.08, -0.42), l_hand=(-0.8, 3.35, 0.8), l_foot=SLID, head=(3, 0))),
    ("CARRY", dict(ONE, turn=45, lean=9, hips=(-0.06, -0.23, 0.15), hilt=(-1.6, 2.35, 0.65),
                   r_from=(-0.6, -0.22, 0.15), blade=(-0.8, -0.18, -0.57), l_hand=(-0.85, 3.3, 0.75), l_foot=SLID,
                   head=(3, 0))),
    ("SETTLE", dict(ONE, turn=42, lean=8, hips=(-0.05, -0.22, 0.15), hilt=(-1.55, 2.45, 0.75),
                    r_from=(-0.57, -0.2, 0.18), blade=(-0.87, -0.1, -0.48), l_hand=(-0.8, 3.35, 0.8), l_foot=SLID,
                    head=(3, 0))),
]

if __name__ == "__main__":
    names = sorted({key for _, pose in POSES for key in pose})
    channels = {key: [(i + 1, pose.get(key, kit_clip.DEFAULTS.get(key)), "step") for i, (_, pose) in enumerate(POSES)]
                for key in names}
    beats = [(i + 1, name) for i, (name, _) in enumerate(POSES)]
    kit_clip.make("SamV3Hit1Poses", channels, 1, len(POSES), beats, sheet="sam_v3_hit1", grip=GRIP,
                  views=("zoom", "side", "front"), preview=True)
