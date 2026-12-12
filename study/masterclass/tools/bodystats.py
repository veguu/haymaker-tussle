"""How does a body move, next to the pros?  python tools/bodystats.py [clips.json ...]   each row: the pros' middle half, then every clip of mine (! = outside 10-90%)"""
import sys,os,json,warnings; warnings.filterwarnings("ignore"); import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import flowprint as F; R=F.R
ang=lambda a,b: np.degrees(np.arccos(np.clip((a*b).sum(-1),-1,1)))
def stats(c):
    n=int(c.length*60); P=[c.pose(i/60) for i in range(n+1)]; T=np.array([p["Torso"] for p in P]); g={}
    loc=lambda part,v: np.array([(np.linalg.inv(p["Torso"])@p[part]@[*v,1])[:3] for p in P])
    for s in("Right","Left"):
        q=loc(s+" Leg",(0,1,0)); g[s]=np.linalg.norm(np.maximum(np.abs(q)-[1,1,.5],0),axis=1)
    gap=np.maximum(g["Right"],g["Left"]); up=T[:,:3,1]; fwd=-T[:,:3,2]; y=T[:,1,3]-T[0,1,3]; v=np.linalg.norm(np.diff(T[:,:3,3],axis=0),axis=1)*60; w=ang(fwd[1:],fwd[:-1])*60
    feet={s:np.array([(p[s+" Leg"]@[0,-1,0,1])[:3] for p in P]) for s in("Right","Left")}; wide=np.linalg.norm((feet["Right"]-feet["Left"])[:,[0,2]],axis=1)
    bend=np.array([ang(p["Right Leg"][:3,1],p["Left Leg"][:3,1]) for p in P]); H=np.array([np.linalg.inv(p["Torso"])@p["Head"] for p in P]); arm={s:loc(s+" Arm",(0,-1,0)) for s in("Right","Left")}; sh={s:loc(s+" Arm",(0,1,0)) for s in("Right","Left")}
    reach=max(np.abs(sh[s]-sh[s][0]).max() for s in sh); m=lambda a,k: float(np.percentile(a,k))
    out=[("leg gap, middle",m(gap,50)),("leg gap, worst tenth",m(gap,90)),("torso lean, most (deg)",m(ang(up,np.tile([0,1.,0],(len(up),1))),95)),("torso sinks (studs)",-m(y,5)),("torso rises",m(y,95)),("torso twist range",float(np.ptp(np.unwrap(np.arctan2(fwd[:,0],fwd[:,2])))*57.3)),
      ("feet apart, most",m(wide,95)),("feet apart, middle",m(wide,50)),("legs differ in angle, most",m(bend,95)),("head turns on the neck",m(ang(H[:,:3,2],np.tile(H[0,:3,2],(len(H),1))),95)),
      ("shoulder slides, most",float(reach)),("off hand travel",min(np.linalg.norm(np.diff(arm[s],axis=0),axis=1).sum() for s in arm)/c.length),("lead hand travel",max(np.linalg.norm(np.diff(arm[s],axis=0),axis=1).sum() for s in arm)/c.length),
      ("still share (torso under 1 stud/s, 15 deg/s)",float(((v<1)&(w<15)).mean())),("fastest twist deg/s",m(w,99)),("fastest move studs/s",m(v,99))]
    return out
if __name__=="__main__":
    D=json.load(open("out/clips.json")); pro=[]
    for d in D:
        if not .5<d["keys"][-1]["t"]<6 or len({p for k in d["keys"] for p in k["poses"]}&{"Right Leg","Left Leg","Right Arm","Left Arm","Torso"})<5: continue
        try:
            c=R.Clip(d); s=stats(c)
            if dict(s)["lead hand travel"]>4: pro.append([v for _,v in s])
        except Exception: pass
    pro=np.array(pro); print(len(pro),"pro clips"); mine=[(d["id"],stats(R.Clip(d))) for f in (sys.argv[1:] or ["out/mine.json"]) for d in json.load(open(f))]; names=[n for n,_ in mine[0][1]]
    print("%-44s %22s  "%("","pros 25%  50%  75%")+" ".join("%8s"%n[:8] for n,_ in mine))
    for i,n in enumerate(names):
        a=np.nanpercentile(pro[:,i],[10,25,50,75,90]); print("%-44s %7.2f %6.2f %6.2f  "%(n,a[1],a[2],a[3])+" ".join("%7.2f%s"%(s[i][1],"!" if not a[0]<=s[i][1]<=a[4] else " ") for _,s in mine))
