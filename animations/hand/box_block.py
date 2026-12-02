"""BlockHold: the block (F held), a looping high guard. Both forearms brought together in front of the face, the
chin tucked, the body hunched and squared behind them, breathing a little so the hold is alive. The game plays
it without its leg tracks, so a blocking fighter can still step.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import punch_clip  # noqa: E402

TIGHT = dict(lean=13, bank=0, turn=-5, fwd=-0.06, side=0, fist=("guard", (-0.34, 0.22, -0.30)),
             left=(0.34, 0.22, -0.30), head=(9, 3))
BREATH = dict(TIGHT, lean=14.5, fwd=-0.08, fist=("guard", (-0.34, 0.26, -0.32)), left=(0.34, 0.26, -0.32),
              head=(10, 3))
POSES = [(1, "TIGHT", TIGHT), (25, "BREATH", BREATH), (49, "TIGHT", TIGHT)]

ONLY = sys.argv[sys.argv.index("--") + 2] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else None
if ONLY in (None, "BlockHold"):
    punch_clip.make("BlockHold", POSES, windup_end=None, strike=None, hold_end=None, sheet="box_block", loop=True,
                    priority="Action")

# BlockRock (2026-12-02, design/kits/block_rock_blueprint_v1.md): a blocked hit on the Boxer's guard. The stacked
# forearms are knocked back toward the face and up AS ONE PIECE, the torso rocks back, the chin tucks behind them; a
# give, a small rebound past the guard, settled by frame 20 (the vault's R6 study, Guide 5: "nothing got through").
IMPACT = dict(TIGHT, lean=4, fwd=-0.18, fist=("guard", (-0.34, 0.4, -0.46)), left=(0.34, 0.4, -0.46), head=(15, 3))
GIVE = dict(IMPACT, lean=3, fwd=-0.2, fist=("guard", (-0.34, 0.42, -0.52)), left=(0.34, 0.42, -0.52), head=(16, 3))
REBOUND = dict(TIGHT, lean=15, fwd=-0.03, fist=("guard", (-0.34, 0.2, -0.24)), left=(0.34, 0.2, -0.24), head=(8, 3))
if ONLY in (None, "BlockRock"):
    punch_clip.make("BlockRock", [(1, "TIGHT", TIGHT), (3, "IMPACT", IMPACT), (7, "GIVE", GIVE), (12, "REBOUND", REBOUND),
                                  (20, "SETTLED", TIGHT)],
                    windup_end=None, strike=None, hold_end=None, sheet="box_blockrock", priority="Action3")
