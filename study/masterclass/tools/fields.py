"""Print a clip's landmark poses as world-space fields: yaw, up (torso lean), hips, fists R/L, feet RF/LF, head yaw."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F, unbake_all as A, turns as TT, blind as B
R=F.R
def fld(P):
    T=P["Torso"]; e=lambda p,y:(P[p]@np.array([0,y,0,1.]))[:3]; f=lambda v:"("+",".join("%.1f"%x for x in v)+")"
    h=P["Head"]
    return "yaw%+4.0f up%s hips%s R%s L%s RF%s LF%s face%+3.0f/%+3.0f"%(np.degrees(np.arctan2(T[0,2],T[2,2])),f(T[:3,1]),f(T[:3,3]),f(e("Right Arm",-1)),f(e("Left Arm",-1)),f(e("Right Leg",-1)),f(e("Left Leg",-1)),np.degrees(np.arctan2(h[0,2],h[2,2])),np.degrees(np.arcsin(np.clip(h[1,2],-1,1))))
def show(c):
    sp=F.speeds(c); E=F.smooth(F.smooth(sum(F.smooth(v) for p,v in sp.items())/len(sp)))
    m=B.landmarks(E); n=int(round(c.length*60)); marks=sorted(set([0]+[min(n,x) for x in m]+[a+int(np.argmax(E[a:b])) for a,b in zip(m,m[1:]) if b-a>2]))
    print("###",c.name,c.id,"%.2fs"%c.length)
    for t in marks: print("  f%3d %s %s"%(t,"HOLD" if t in m else "fast",fld(c.pose(min(t/60,c.length)))))
if __name__=="__main__":
    seen=set()
    for d in A.sources():
        c=R.Clip(d)
        if c.hash in seen or not c.r6: continue
        seen.add(c.hash)
        for w in sys.argv[1:]:
            if w==c.name or w in str(c.id): show(c)
