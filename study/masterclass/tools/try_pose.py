"""try a pose list: python tools/try_pose.py  (edit S) -> out/try.npz"""
import sys; sys.path.insert(0,"tools"); import posed as B,numpy as np
def build(q):
    import pose_lab_copy as PL, act
    fr=B.body(q,[dict(at=30,pose=dict(yaw=q["yaw"]))],40,alive=0); return fr[20]
def save(S,out="out/try.npz"):
    import poses as Q
    np.savez(out,m=np.array([[build(q)[p] for p in B.NAMES] for q in S]),l=np.arange(len(S)))
