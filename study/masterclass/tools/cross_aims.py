# Cross Burn: prints the q_edit command that aims the fighter's arms (right/left, up, forward from the measured torso). Run on the master after cross_src.
import bpy, sys
sys.path.insert(0, r"C:/Users/spicy/OneDrive/Documents/Haymaker Tussle/animations/hand")
import q_rig, r6_rig
from mathutils import Vector
Mi = r6_rig.M.inverted()
r = bpy.data.objects["Fighter"]; s = bpy.context.scene
s.frame_set(20); a = q_rig.part_world(r, "Torso").translation.copy()
s.frame_set(75); b = q_rig.part_world(r, "Torso").translation.copy()
fw = Vector((b.x - a.x, b.y - a.y, 0)).normalized(); up = Vector((0, 0, 1)); rt = fw.cross(up)
W = {20: (3, 0.6, 1.0), 67: (3.2, 0.4, 1.4), 69: (3.6, -0.6, 0.4), 75: (3.6, -0.6, 0.4)}  # Carolina Smash arms (ABA H0-TvCiYbK0): out, rip out at the cut, swept down and out
cmd = ["rig Fighter"]
for f, (rr, u, ff) in W.items():
    s.frame_set(f); t = q_rig.part_world(r, "Torso").translation
    R = Mi @ (t + rt * rr + up * u + fw * ff); L = Mi @ (t - rt * rr + up * u + fw * ff)
    cmd.append("frame %d; aim 'Right Arm' %.2f %.2f %.2f world; aim 'Left Arm' %.2f %.2f %.2f world; key 'Right Arm'; key 'Left Arm'" % ((f,) + tuple(R) + tuple(L)))
cmd.append("frame 266; copy all 75; frame 297; copy all 75")
print("AIMCMD; " + "; ".join(cmd))
