"""The Archer's own guard stance, shared by bow_guard.py (the looping stance) and bow_shots.py (the chain starts in it
and every shot comes home to it).

The owner's animation brief (2026-11-30, "ARCHER WITH THE KINGFISHER BOW / the hands separate, the string connects
them, the arrow completes the gesture"): "Left hand owns the bow grip, right hand owns nock and string. Let the bow
lie slightly diagonal in locomotion with the upper tip outside the head silhouette." So: the bow arm reaches forward
and a little down and out to the left, which stands the bow in front of the body leaning forward and outward, its
upper tip ahead of the head; the right hand waits low in front of the belt, on its way to the string.
(The bow stands square to the arm, like every held piece.)
The body, the feet and the head are the boxing Guard's. No side effects: this file only holds the pose.
"""
BOW_GUARD = dict(lean=6, bank=0, turn=-22, fwd=0, side=0, fist=(-10, -64, 1.0), left=("aim", 24, -24, 1.15),
                 head=(-4.1, 14))
