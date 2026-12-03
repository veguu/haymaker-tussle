"""Average speed curve of every joint (and fist, root) aligned on the torso's fastest frame. Also direction sign: reversal before, continuation after."""
import sys, os, collections, glob, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F, unbake_all as A, turns as TT
R=F.R; W=16
def rows(c):
    sp={p:v for p,v in F.speeds(c).items()}
    if "Torso" not in sp or len(sp["Torso"])<14: return []
    T=F.smooth(sp["Torso"]); i=int(np.argmax(T))
    if T[i]<8: return []
    tp,root,P=TT.tips(c)
    yaw=np.unwrap([np.arctan2(p["Torso"][0,2],p["Torso"][2,2]) for p in P]); vy=np.degrees(np.diff(yaw)); s=np.sign(vy[i]) or 1
    out={}
    for p,v in sp.items(): out[p]=(v,v[max(0,i-3):i+4].max())
    k=max(tp,key=lambda k:np.linalg.norm(np.diff(tp[k],axis=0),axis=1)[max(0,i-5):i+6].max())
    f=np.linalg.norm(np.diff(tp[k],axis=0),axis=1); out["fist"]=(f,f[max(0,i-3):i+4].max())
    out["yawdir"]=(vy*s,abs(vy[i])+1e-6)
    res={}
    for kk,(v,m) in out.items():
        w=np.full(2*W+1,np.nan)
        for j in range(-W,W+1):
            if 0<=i+j<len(v): w[j+W]=v[i+j]/max(m,1e-6)
        res[kk]=w
    return [res]
def rep(t,L):
    print("==",t,len(L)); print("   frame     "+" ".join("%5d"%j for j in range(-W,W+1,2)))
    for k in["Torso","fist","Right Arm","Left Arm","Head","Right Leg","Left Leg","yawdir"]:
        M=np.array([r[k] for r in L if k in r])
        if len(M): print("   %-10s"%k+" ".join("%5.2f"%np.nanmedian(M[:,j+W]) if np.isfinite(M[:,j+W]).any() else "  -  " for j in range(-W,W+1,2)))
if __name__=="__main__":
    clean={r["hash"]:r["clean"] for r in json.load(open("out/unbaked.json"))}; seen=set(); G=collections.defaultdict(list)
    for d in A.sources():
        c=R.Clip(d)
        if c.hash in seen or not c.r6 or c.length<0.3 or c.length>12: continue
        seen.add(c.hash); g="toolbox" if d.get("file")=="toolbox" else "free-curve" if clean.get(c.hash,1)<0.6 else "keyed"
        G[g]+=rows(c)
    for k,v in G.items(): rep(k,v)
    o=[]
    for f in glob.glob("../../animations/export/*.rbxm"):
        for c in F.fromrbxm(f):
            if c.r6 and c.length>=0.3: o+=rows(c)
    rep("OURS",o)
