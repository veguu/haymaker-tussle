"""The Samurai's own guard stance, shared by sam_guard.py (the looping stance) and sam_cuts.py (the chain starts in it
and every cut comes home to it). The boxing Guard holds the fist at the chin, and a sword welded along the arm's
front then passes through the head (measured in Studio 2026-11-29: the blade's line 0.31 studs inside the head block).

The owner's animation brief (2026-11-30, "SAMURAI / continuous cutting lines, quiet shoulders, decisive feet"):
"Keep Evening Reed low on the right ... Leave space between blade and thigh." So: the right arm hangs a little
behind the hip, and the blade runs forward and slightly down from the hand, out past the right thigh, its point
low in front. (The weapon stands square to the arm, so a low forward blade needs the arm about straight down.)
The body, the feet and the head are the boxing Guard's. No side effects: this file only holds the pose.
"""
SAM_GUARD = dict(lean=7, bank=0, turn=-16, fwd=0, side=0, fist=(14, -104, 1.0), blade=(16, -16),
                 left=(0.20, -0.50, 0.10), head=(-4.1, 8.25))
GRIP = 0.76  # the hand's point up the katana model (design/kits/weapons.py katana)
