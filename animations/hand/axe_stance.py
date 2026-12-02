"""The Greataxe's own guard stance, shared by axe_guard.py (the looping stance) and axe_cuts.py (the chain starts in
it and every swing comes home to it).

The owner's animation brief (2026-11-30, "GREATAXE WITH BREAKWATER / feet redirect the mass and the hands catch up
with it"): "Keep the two hands separated along the haft with a small triangular space between arms and torso. Carry
the head to one side". So: the right arm reaches forward and a little down on the right, the haft stands up out of
the hand leaning forward, the axe's head beside and above the right shoulder, well clear of the fighter's own head;
the left hand comes across low toward the butt of the haft, which leaves the triangle between the arms and the chest.
(The weapon stands square to the arm, so an upright haft needs the arm about level.)
The body, the feet and the head are the boxing Guard's. No side effects: this file only holds the pose.
"""
AXE_GUARD = dict(lean=6, bank=0, turn=-20, fwd=0, side=0, fist=(40, -30, 1.0), blade=(40, 60),
                 left=("aim", -30, -38, 1.0), head=(-4.1, 12))
GRIP = 1.7  # the hand's point up the axe model (design/kits/weapons.py greataxe)
