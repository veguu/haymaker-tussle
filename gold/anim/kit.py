"""What every kit's string shares. A kit's own script sets its stance, then its poses (bruiser.py and trickster.py are the examples).

    from kit import begin; m1, body, stroke, finish = begin("inferno", gap=19)

`stroke("R", 0.8)`: how big a stroke is (pose_lab / flow): the whole body at that size, the striking limb a little quicker, so it is on
the centre line as it lands. Legs are Core/Legs' in the game, except a kicking one."""

import os
import sys


def begin(kit, gap):
    os.environ["STANCE"] = f"gold/anim/stance_{kit}.json"
    sys.path[:0] = ["gold/anim", "study/masterclass/tools"]
    import m1

    m1.GAP = gap

    def stroke(limb, size, share=0.78):
        parts = {limb: size * share}
        if limb in "RL":
            parts[limb + "E"] = size * share
        return {**parts, "*": size}

    def finish(moves):
        m1.MOVES = moves
        made = m1.make()
        m1.save(sys.argv[1], *made, m1.string(made, [gap] * 3))

    return m1, m1.body, stroke, finish
