"""The Samurai M1 string's KEY POSES as stills, for the director's check before any motion (blueprint agreed
2026-11-30): three plain two-handed side slashes (left, right, left) and the finisher, a rising swing to the right
that knocks the enemy away (reference: study/refs/samurai_anim/finisher_knock_away_swing.webp).

Each pose sits on its own frame; nothing here is a clip. Judge the top row first: it is the game camera's own
line of sight, from closer in.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_poses.py -- block
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402

GRIP = 0.76
# THE LEGS (the R6 study in the vault, and the owner on a pose without it: "didnt we already go over what a bent
# knee should appear like"): a bent knee is the whole leg moved. The front leg stands as a shin with its top
# pushed forward off the hip; the rear leg runs long behind; the feet are well apart front to back.
KNEE = (0, 0.15, 0.6)
STAND = dict(l_foot=(-0.6, 0, 1.15, -5), l_knee=KNEE, r_foot=(0.8, 0, -1.05, 35), r_knee=(0.05, 0, -0.1), l_grip=0.5)
POSES = [
    # The calm ready stance: upright, the sword low on the right, trailing back where the camera sees it.
    ("READY", dict(STAND, turn=-25, lean=6, hips=(0, -0.2, 0), hilt=(1.25, 2.3, 0.1), blade=(0.4, -0.45, -0.8),
                   head=(3, 0))),
    # Hit 1, slash leftwards: a small draw back to the right, hands across the front, the sword out to the left.
    ("1 WIND", dict(STAND, turn=-45, lean=7, hips=(0.1, -0.25, -0.1), hilt=(1.5, 3.3, -0.3),
                    blade=(0.85, 0.05, -0.5), head=(3, -6))),
    ("1 CUT", dict(STAND, turn=0, lean=9, hips=(0, -0.25, 0.1), hilt=(0.1, 3.35, 1.3), blade=(-0.1, 0, 1),
                   head=(3, 0))),
    ("1 END", dict(STAND, turn=40, lean=7, hips=(-0.1, -0.25, 0.15), hilt=(-1.5, 3.3, 0.3),
                   blade=(-0.85, 0, -0.5), head=(3, 6))),
    # Hit 2, slash rightwards: the same move back, ending out on the right.
    ("2 END", dict(STAND, turn=-40, lean=7, hips=(0.1, -0.25, 0.15), hilt=(1.5, 3.3, 0.3), blade=(0.85, 0, -0.5),
                   head=(3, -6))),
    # Hit 3, slash leftwards again, tilted a little downward.
    ("3 END", dict(STAND, turn=42, lean=10, hips=(-0.1, -0.3, 0.2), hilt=(-1.5, 3.2, 0.3),
                   blade=(-0.85, -0.1, -0.45), head=(4, 6))),
    # The finisher (the owner, 2026-11-30: "just make it a bit higher than the other ones ... doesnt need to be too
    # dramatic, just noticeable more than the previous swings so it feels impactful"): a slightly deeper wind on
    # the left, then a slash to the right that rises a little, the arms reaching further out and a short step in.
    ("4 WIND", dict(l_grip=0.5, turn=52, lean=11, hips=(-0.18, -0.38, -0.05), hilt=(-1.6, 3.1, -0.3),
                    blade=(-0.85, -0.15, -0.5), l_foot=(-0.75, 0, 1.05, -10), l_knee=KNEE, r_foot=(0.85, 0, -1.0, 35),
                    head=(4, 8))),
    ("4 END", dict(l_grip=0.5, turn=-55, lean=7, bank=-3, hips=(0.25, -0.32, 0.35), hilt=(1.85, 3.65, 0.45),
                   blade=(0.92, 0.2, -0.15), l_foot=(-0.75, 0, 1.05, -10), l_knee=KNEE, r_foot=(0.95, 0, 0.3, 25),
                   head=(0, -18))),
]
P = dict(POSES)

if __name__ == "__main__":
    names = sorted({key for _, pose in POSES for key in pose})
    channels = {key: [(i + 1, pose.get(key, kit_clip.DEFAULTS.get(key)), "step") for i, (_, pose) in enumerate(POSES)]
                for key in names}
    beats = [(i + 1, name) for i, (name, _) in enumerate(POSES)]
    kit_clip.make("SamPoses", channels, 1, len(POSES), beats, sheet="sam_poses", grip=GRIP,
                  views=("side", "zoom"))
