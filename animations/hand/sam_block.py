"""SamBlock, REMADE (2026-11-30): the Samurai's block, held while F is down (it loops; the game fades it in over
0.08 s and plays it without its legs, as SamBlockRun, so a blocker can step).

The owner: "sword should be in front, likely sidewyas so that any incoming hits (to the torso) would clash the
sharp end of the blade ... not completely sideways though". Then, on a version with both hands on the hilt:
"doesnt look right, arms are inside each other" (two R6 arms are a stud thick each, so two hands half a stud
apart on a hilt put one arm through the other).

So the sword is a bar pushed out in front of the chest, nearly sideways and rising a little toward the fighter's
left, edge toward the enemy, held at TWO POINTS a body's width apart: the right hand on the hilt in front of the
right shoulder, the left hand braced behind the blade's back in front of the left shoulder. Each arm reaches
straight forward on its own side, so they never cross. The body braces behind it: sunk a little, the chin tucked.
A slow breath keeps the hold alive.

  blender.exe -b --factory-startup --python-exit-code 1 --python animations/hand/sam_block.py -- block|sheet
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_clip  # noqa: E402
from sam_poses import GRIP, KNEE  # noqa: E402
from sam_string import channels  # noqa: E402

BLOCK = dict(turn=-6, lean=5, hips=(0.0, -0.32, -0.05), hilt=(1.3, 3.0, 1.5), blade=(-0.98, 0.13, 0.1),
             edge=(0, -0.35, 1), l_free=1.0, l_hand=(-1.0, 3.3, 1.42), r_from=(0, 0, 0), l_from=(0, 0, 0),
             l_foot=(-0.65, 0, 1.15, -5), l_knee=(0, 0.2, 1.0), r_foot=(0.8, 0, -1.05, 35), head=(7, 0),
             head_off=(0, -0.04, 0.08))
BREATH = dict(BLOCK, lean=6.3, hips=(0.0, -0.37, -0.07), hilt=(1.3, 2.95, 1.47), l_hand=(-1.0, 3.25, 1.39))

# THE BLOCK ROCK (a blocked hit; design/kits/block_rock_blueprint_v1.md): the sword bar and its bracing hand knocked
# back toward the chest and up as one piece, the shoulders rocking back, the head ducking; a give, a small rebound past
# the block, settled by frame 20. Played over the held block, without its legs.
IMPACT = dict(BLOCK, turn=-9, lean=-3, hips=(0.0, -0.38, -0.12), hilt=(1.3, 3.15, 1.05), blade=(-0.97, 0.2, 0.04),
              l_hand=(-1.0, 3.45, 0.97), head=(13, 0))
GIVE = dict(IMPACT, lean=-4, hips=(0.0, -0.39, -0.14), hilt=(1.3, 3.17, 0.95), l_hand=(-1.0, 3.47, 0.87))
REBOUND = dict(BLOCK, turn=-5, lean=7, hips=(0.0, -0.33, -0.03), hilt=(1.3, 2.98, 1.62), l_hand=(-1.0, 3.28, 1.54))

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 2] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else None
    if only in (None, "SamBlock"):
        chans, first, last = channels([(1, BLOCK, "io"), (25, BREATH, "io"), (49, BLOCK, "io")])
        kit_clip.make("SamBlock", chans, first, last, [(1, "BLOCK"), (25, "BREATH")], sheet="samblock", loop=True,
                      priority="Action", grip=GRIP, views=("zoom", "side", "front"))
    if only in (None, "SamBlockRock"):
        chans, first, last = channels([(1, BLOCK, "io"), (3, IMPACT, "out2"), (7, GIVE, "io"), (12, REBOUND, "io"),
                                       (20, BLOCK, "io")])
        kit_clip.make("SamBlockRock", chans, first, last,
                      [(1, "BLOCK"), (3, "IMPACT"), (7, "GIVE"), (12, "REBOUND"), (20, "SETTLED")],
                      sheet="samblockrock", priority="Action3", grip=GRIP, views=("zoom", "side", "front"))
