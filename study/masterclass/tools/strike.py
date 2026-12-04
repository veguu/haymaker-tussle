"""A body made the pros' way: the chest throws the arms (joint turns, one continuous curve each), the legs come from footprints.  python tools/strike.py  -> a punch made only from the measured recipe"""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fk,flowcopy as F,steps
def make(tr,prints,end,look=None,air=()):
    """tr = {Torso, Head, Right Arm, Left Arm: [(frame, numbers)]}; prints = {1: [(from, to, x, z, heading in degrees)], -1: ...}
    look = [(frame, (turn, nod, tilt))] the face in the world. air = [(left the ground, lands)]: between them the legs follow their own joint turns, tr["Right Leg"] and tr["Left Leg"]"""
    J={p:F.joint([(f,v,p) for f,v in tr[p]],end) for p in fk.PARTS[:4]}; W=[]; lk=[F.curve([f for f,_ in look],np.array([v for _,v in look],float),t) for t in range(end+1)] if look else None
    for t in range(end+1):
        w={}
        for p in fk.PARTS[:4]:
            M=fk.R.to_matrix(J[p][t][0],(0,0,0))[:3,:3]
            if p=="Head" and look:                                                              # the face keeps to where it looks while the chest turns under it: a neck goes 80 degrees
                C=w["Torso"][:3,:3]; y,n,k=[float(v) for v in lk[t]]; c=np.degrees(np.arctan2(-(-C[0,2]),-(-C[2,2]))); c=np.degrees(np.arctan2(C[0,2],C[2,2])); d=(y-c+180)%360-180; M=C.T@fk.turn("Head",c+80*np.tanh(d/80) if abs(d)>60 else y,n,k)
            a,b=fk.PIV[p]; m=np.eye(4); m[:3,:3]=M; m[:3,3]=np.array(a,float)+J[p][t][1]-M@np.array(b,float); w[p]=m if p=="Torso" else w["Torso"]@m
        W.append(w)
    P={s:[(a,b,x,z,np.radians(h)) for a,b,x,z,h in v] for s,v in prints.items()}
    fly=np.zeros(end+1)
    for a,b in air: n=max(2.,min(7.,(b-a)/3)); t=np.arange(end+1.); fly=np.maximum(fly,steps.SM((t-a)/n)*(1-steps.SM((t-b+n)/n)))
    for _ in range(2):                                                                         # the hips drop until both legs reach them
        L=steps.legs([w["Torso"] for w in W],P); gap=np.array([max(max((w["Torso"]@[s*.5,-1,0,1])[1]-(L[n][i]@[0,1,0,1])[1] for s,n in((1,"Right Leg"),(-1,"Left Leg"))),0) for i,w in enumerate(W)])*(1-fly); g=np.exp(-((np.arange(-8,9)/3.)**2)); g/=g.sum(); gap=np.convolve(np.pad(gap,8,mode="edge"),g,"valid")
        for i,w in enumerate(W): d=np.eye(4); d[1,3]=-min(gap[i],.5); W[i]={p:d@m for p,m in w.items()}
    L=steps.legs([w["Torso"] for w in W],P)
    K={p:F.joint([(f,v,p) for f,v in tr[p]],end) for p in("Right Leg","Left Leg")} if air else {}
    for i,w in enumerate(W):
        for p in("Right Leg","Left Leg"):
            w[p]=L[p][i]
            if fly[i]>0:
                M=fk.R.to_matrix(K[p][i][0],(0,0,0))[:3,:3]; a,b=fk.PIV[p]; m=np.eye(4); m[:3,:3]=M; m[:3,3]=np.array(a,float)+K[p][i][1]-M@np.array(b,float); m=w["Torso"]@m; q=fk.R.slerp(fk.R.to_quat(w[p][:3,:3]),fk.R.to_quat(m[:3,:3]),fly[i]); w[p]=fk.R.to_matrix(q,w[p][:3,3]*(1-fly[i])+m[:3,3]*fly[i])
    return W
def punch(h=34):
    """median pro straight, hit on frame h"""
    T=[(0,(-15,4,0,0,-.05,0)),(h-13,(-103,4,0,.05,-.2,.15)),(h-5,(-76,6,0,0,-.22,-.15)),(h,(4,16,0,-.05,-.2,-.85)),(h+7,(44,18,0,0,-.22,-1.2)),(h+20,(22,12,0,0,-.15,-1.2)),(h+50,(-10,4,0,0,-.05,-1.15))]
    H=[(0,(10,3,0)),(h-12,(58,4,0)),(h-5,(40,3,0)),(h,(-14,-6,0)),(h+7,(-42,-8,0)),(h+20,(-20,-4,0)),(h+50,(8,2,0))]
    R=[(0,(45,12,0,0,-.1,0)),(h-13,(80,37,20,0,0,.3)),(h-5,(106,26,10,0,0,.1)),(h,(94,15,0,-.1,0,-.45)),(h+7,(80,6,-10,-.2,0,-.5)),(h+20,(66,4,0,0,0,-.2)),(h+50,(45,12,0,0,-.1,0))]
    L=[(0,(60,12,0)),(h-13,(82,14,0,0,0,-.2)),(h-5,(62,17,0)),(h+1,(38,14,0,0,0,.3)),(h+7,(40,22,0,0,0,.3)),(h+20,(55,20,0)),(h+50,(60,12,0))]
    return make({"Torso":T,"Head":H,"Right Arm":R,"Left Arm":L},{1:[(0,h-9,.55,.6,-25),(h+1,h+34,.5,-1.65,0),(h+46,999,.55,-.75,-20)],-1:[(0,h+36,-.5,-.65,0),(h+999,h+999,-.5,-.65,0)]},h+55)
if __name__=="__main__":
    import act; W=punch(); act.check(W,"punch"); fk.save(W,"out/pair_recipe_b.npz")
    D=__import__("json").load(open("out/clips.json")); c=fk.find("TSBG","Imported Animation Clip") if 0 else fk.find("barrages","Meteor Crash Start"); n=len(W); A=[c.pose(min(i/60,c.length)) for i in range(n)]; fk.save(A,"out/pair_recipe_a.npz"); fk.save([fk.still(W[f]) for f in(0,10,18,24,29,32,34,36,41,48,60,84)],"out/w.npz")
