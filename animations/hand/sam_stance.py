"""The Samurai's own guard stance, shared by sam_guard.py (the looping stance) and sam_cuts.py (every cut starts and
ends in it). The boxing Guard holds the fist at the chin, and a sword welded along the arm's front then passes
through the head (measured in Studio 2026-11-29: the blade's line 0.31 studs inside the head block). Here the
right arm points forward and down, the fist in front of the belt, and the blade rises forward out of it at a right
angle to the arm (the weapon stands square to the arm, so blade lift = fist lift + 90): a middle guard, the point
well in front of the face. The body, the feet and the head are the boxing Guard's, so nothing else changes.
No side effects: this file only holds the pose.
"""
SAM_GUARD = dict(lean=7, bank=0, turn=-12, fwd=0, side=0, fist=(-10, -42, 1.0), blade=(-16, 48),
                 left=(0.10, -0.30, 0.05), head=(-4.1, 8.25))
GRIP = 0.76  # the hand's point up the katana model (design/kits/weapons.py katana)
