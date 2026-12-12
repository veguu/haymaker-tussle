"""The poses professionals stop in, as a library.  python tools/poses.py   ->  out/poses.npz
A pose counts when the whole body slows down to a third of its usual speed, or turns round: that is what a viewer reads. Near-copies are thrown away.
Every pose is 6 part matrices in the space of the ground under the hips, facing -z (the body's own heading removed)."""
import sys,os,json,gzip,warnings; warnings.filterwarnings("ignore"); import numpy as np
sys.path.insert(0,"../../gold/tools"); import r6_clips as R
P=["Torso","Head","Right Arm","Left Arm","Right Leg","Left Leg"]
def ends(p):
    """hands, shoulders, feet, hips, crown: the points that make the outline"""
    g=lambda k,y: (p[k]@[0,y,0,1])[:3]
    return np.array([g("Right Arm",-1),g("Left Arm",-1),g("Right Arm",1),g("Left Arm",1),g("Right Leg",-1),g("Left Leg",-1),g("Torso",1),g("Torso",-1),g("Head",.6)])
def level(p):
    """the same pose standing at 0,0 and facing -z. Heading = the way between chest and hips' facing"""
    f=-p["Torso"][:3,2]; u=p["Torso"][:3,1]; d=f if abs(f[1])<.8 else u*np.sign(-f[1]); a=np.arctan2(-d[0],-d[2]); c,s=np.cos(-a),np.sin(-a)
    M=np.eye(4); M[:3,:3]=[[c,0,s],[0,1,0],[-s,0,c]]; t=np.eye(4); t[0,3],t[2,3]=-p["Torso"][0,3],-p["Torso"][2,3]
    return {k:M@t@v for k,v in p.items()}
def shape(p): return (ends(level(p))*np.array([1.2,1.2,.7,.7,1,1,1,.6,.6])[:,None]).ravel()
def stops(c):
    n=int(c.length*60)+1; Q=[c.pose(min(i/60,c.length)) for i in range(n)]; E=np.array([ends(q) for q in Q])
    if n<4: return [(0,Q[0],1)]
    v=np.linalg.norm(np.diff(E,axis=0),axis=2).mean(1)*60; v=np.convolve(np.pad(v,1,mode="edge"),[.25,.5,.25],"valid"); out=[]; top=np.percentile(v,95); i=0
    while i<len(v):
        if v[i]<max(.35*top,.5) if top>1 else i==0:
            j=i
            while j<len(v) and v[j]<max(.35*top,.5): j+=1
            k=i+int(v[i:j].argmin()) if j>i else i; out.append((k,Q[k],j-i)); i=max(j,i+1)
        else: i+=1
    return out
def clips():
    S=[("dl",json.load(open("out/clips.json"))),("tb",json.load(gzip.open("../toolbox_anims/anims.json.gz")))]+[(f[:2],json.load(open("../toolbox_anims/%s_anims.json"%f))) for f in("os","moon","old")]
    for s,D in S:
        for d in D:
            if not set(P)-{"Head"}<={p for k in d["keys"] for p in k["poses"]}: continue
            try: yield s,d,R.Clip(d)
            except Exception: pass
if __name__=="__main__":
    poses,labels,X,hold=[],[],[],[]; stand=None; n=0
    for s,d,c in clips():
        n+=1
        try: st=stops(c)
        except Exception as e: continue
        for f,p,h in st:
            p=level({k:p[k] for k in P}); x=shape(p)
            if not np.isfinite(x).all(): continue
            if X and np.linalg.norm((np.array(X)-x).reshape(len(X),9,3),axis=2).mean(1).min()<.42: continue
            X.append(x); poses.append(np.array([p[k] for k in P])); labels.append("%s %s f%d"%(s,(d.get("name") or d["id"])[:26],f)); hold.append(h)
    np.savez("out/poses.npz",m=np.array(poses),l=np.array(labels),x=np.array(X),h=np.array(hold)); print(n,"clips",len(poses),"different poses")
