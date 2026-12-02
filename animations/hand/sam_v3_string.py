"""PREVIEW (never exported): the v3 Samurai M1 string, all four hits thrown at the game's fastest chain pace, for
reviewing the string as a whole (one fighter's plain string, the last hit a little more).

Each plain hit lets the next start 21 frames after its strike (its frame 34, the CHAMBER the next hit starts from),
so the hits sit 33 frames apart: strikes on frames 13, 46, 79 and 122, then the finisher's held end and home.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_v3_string.py -- video
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
import sam_v3_cut1  # noqa: E402
import sam_v3_cut2  # noqa: E402
import sam_v3_cut3  # noqa: E402
import sam_v3_cut4  # noqa: E402
from sam_poses import GRIP  # noqa: E402

GAP = 33
beats, strikes = [], []
for index, module in enumerate((sam_v3_cut1, sam_v3_cut2, sam_v3_cut3, sam_v3_cut4)):
    offset = index * GAP
    last = index == 3
    for n, (frame, pose, how, label) in enumerate(module.BEATS):
        if index and n == 0:
            continue  # the same pose as the last hit's CHAMBER, already keyed
        if not last and frame > 34:
            break  # the next hit takes over on frame 34
        beats.append((frame + offset, pose, how, label))
    strikes.append(module.STRIKE + offset)

if __name__ == "__main__":
    print("STRING strikes on frames", strikes, "length", beats[-1][0])
    names = [(1, "READY")] + [(s, f"HIT {i + 1}") for i, s in enumerate(strikes)] + [(beats[-1][0], "HOME")]
    kit_clip.make("SamV3String", sam_v3_cut1.channels(beats), 1, beats[-1][0], names, sheet="sam_v3_string",
                  strike=strikes[-1], grip=GRIP, preview=True)
