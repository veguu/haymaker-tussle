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


def begin_moves(kit):
    """For a kit's other moves (inferno_moves.py is the example): `body` places hands on the body, `hit` is the stroke that
    lands on a frame, `move` bakes one."""
    os.environ["STANCE"] = f"gold/anim/stance_{kit}.json"
    sys.path[:0] = ["gold/anim", "study/masterclass/tools"]
    import flow
    import numpy as np
    import pose_lab as PL

    flow.PL.STANCE = PL.STANCE  # its own copy of pose_lab starts from the Boxer's
    guard = PL.stance()
    clips = []

    def body(yaw, up, pos, **hands):
        torso = flow.torso(yaw, up, pos)
        return dict(yaw=yaw, up=up, pos=pos, **{k: (torso @ [*v, 1.0])[:3] for k, v in hands.items()})

    def hit(frame, limb, pose, s=0.7, lag=None, **more):
        """Lands on `frame`: feet first, then the hips, the body, and last the limb, which is quicker than all of them."""
        quick = {k: s * 0.8 for k in ((limb, limb + "E") if limb in "RL" else (limb,))}
        free = {"R": "L", "L": "R"}.get(limb, "R")
        late = {"pos": -2.8, "yaw": -1.2, "up": 1.0, "face": -3.0, limb: 0.2, free: 2.8, **(lag or {})}
        return dict(at=frame - 4.6 * s, s={**quick, "*": s}, hard=1.1, tail=0.18, pose=pose, lag=late, **more)

    def floor(clip):
        """A tilted leg's lowest corner never goes through the floor."""
        shown = PL.R.Clip(clip)
        for key in clip["keys"]:
            world = shown.pose(key["t"])
            for part in ("Right Leg", "Left Leg"):
                m = world[part]
                low = m[1, 3] - abs(m[1, 0]) / 2 - abs(m[1, 1]) - abs(m[1, 2]) / 2
                if low < -3.0:
                    parent, c0, c1 = PL.R.JOINTS[part]
                    lifted = m.copy()
                    lifted[1, 3] += -3.0 - low
                    t = np.linalg.inv(world[parent] @ c0) @ lifted @ c1
                    key["poses"][part]["cf"] = [*t[:3, 3].tolist(), *t[:3, :3].flatten().tolist()]
        return clip

    def move(name, strokes, home, end, size=1.2):
        """`home`: the frame he is on his way back to his stance, in no hurry."""
        back = dict(at=home, s=size, pose=dict(guard), lag=dict(R=1.5, L=0.5, RF=2, LF=-1, pos=-1, face=-2))
        pose = dict(guard)
        for stroke in strokes:  # an arm is 2 studs: a hand any closer to its elbow end points nowhere, and the arm flips
            pose.update(stroke["pose"])
            torso = flow.torso(pose["yaw"], pose["up"], pose["pos"])
            for hand in "RL":
                far = np.linalg.norm(np.array(pose[hand]) - (torso @ [*pose[hand + "E"], 1.0])[:3])
                if not 1.25 < far < 3.3:
                    print(f"  {name} frame {stroke['at']:.0f}: hand {hand} is {far:.1f} from its elbow")
        clips.append(floor(flow.clip(name, guard, [*strokes, back], end)))

    def scene(name, start, strokes, end):
        """A clip that starts and ends in its own poses (a cutscene's)."""
        clips.append(flow.clip(name, {**guard, **start}, strokes, end, settle=False))

    def finish():
        PL.save(sys.argv[1], *clips)

    move.scene = scene
    return body, hit, move, finish
