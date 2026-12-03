"""Rebuild a whole clip from each joint's turning-point poses plus one pose at its fastest moment. Everything between comes from the stroke model."""
import sys, os, json, warnings; warnings.filterwarnings("ignore")
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blind as B, flowprint as F
R=F.R
def joint(q,p):
    v=2*np.degrees(np.arccos(np.abs((q[1:]*q[:-1]).sum(1)).clip(0,1)))+np.linalg.norm(np.diff(p,axis=0),axis=1)*25
    m=B.landmarks(v); n=len(q); t=np.arange(n)+0.; Q=np.tile(q[0],(n,1)); P=np.tile(p[0],(n,1)); segs=[]
    for a,b in zip(m,m[1:]):
        w=F.smooth(v[a:b]); pk=a+int(np.argmax(w))+.5; s=np.clip((b-a)/14,.35,2.2); c=B.stroke_cum(t,pk,4*s,2.5*s,.2,10*s)
        # the stroke belongs to its own span: finish the last bit inside it
        ca,cb=np.interp([a,b],t,c); c=np.clip((c-ca)/max(1e-6,cb-ca),0,1)
        k=min(n-1,int(round(pk))); segs.append((a,k,b,c,float(np.interp(k,t,c))))
    for i in range(n):
        x=q[0]; y=p[0].copy()
        for a,k,b,c,sm in segs:
            u=c[i]; sm=min(max(sm,.05),.95)
            if u<=0: continue
            pose=R.slerp(q[a],q[k],u/sm) if u<sm else R.slerp(q[k],q[b],(u-sm)/(1-sm))
            pos=p[a]+(p[k]-p[a])*(u/sm) if u<sm else p[k]+(p[b]-p[k])*((u-sm)/(1-sm))
            x=B.qmul(x,B.qmul(B.conj(q[a]),pose)); y=y+pos-p[a]
        Q[i]=x; P[i]=y
    return Q,P,len(m)+len(m)-1
def clip(c,name):
    out={}; keys=0
    for part in R.JOINTS:
        if part not in c.parts: continue
        q,p=F.U.track(c,part); Q,P,k=joint(q,p); out[part]=(Q,P); keys+=k
    n=len(next(iter(out.values()))[0]); K=[]
    for i in range(n):
        poses={}
        for part,(Q,P) in out.items():
            M=R.to_matrix(Q[i],P[i]); poses[part]={"cf":[*M[:3,3].tolist(),*M[:3,:3].flatten().tolist()],"style":"Linear","dir":"In"}
        K.append({"t":i/60,"poses":poses,"name":"Keyframe"})
    d={"id":name,"name":name,"loop":False,"keys":K}; c2=R.Clip(d)
    err=np.mean([np.linalg.norm(c.pose(i/60)[p][:3,3]-c2.pose(i/60)[p][:3,3]) for i in range(0,n,2) for p in out])
    return d,keys,n*len(out),err
def original(c,name):
    n=int(round(c.length*60))+1; K=[]
    for i in range(n):
        poses={}
        for p in R.JOINTS:
            M=c.transform(p,min(i/60,c.length)); poses[p]={"cf":[*M[:3,3].tolist(),*M[:3,:3].flatten().tolist()],"style":"Linear","dir":"In"}
        K.append({"t":i/60,"poses":poses})
    return {"id":name,"name":name,"keys":K,"loop":False}
def get(w):
    return next(R.Clip(d) for d in json.load(open("out/clips.json")) if w in d["id"])
if __name__=="__main__":
    for w in sys.argv[1:]:
        c=get(w); d,k,n,e=clip(c,"x"); print("%-40s poses kept %d of %d (%.0f%%)  mean distance from the original %.2f studs"%(w,k,n,100*k/n,e))
