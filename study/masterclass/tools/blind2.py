import sys, os, collections, warnings; warnings.filterwarnings("ignore")
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blind as B, flowprint as F, unbake_all as A
R=F.R
def rebuild(q,v,arc):
    m=B.landmarks(v); n=len(q); tt=np.arange(n); out=np.tile(q[m[0]],(n,1)); segs=[]
    for a,b in zip(m,m[1:]):
        w=F.smooth(v[a:b]); pk=a+int(np.argmax(w))+.5; L=b-a; s=np.clip(L/14,.45,1.5)
        c=B.stroke_cum(tt+0.,pk,4*s,2.5*s,.2,10*s); mid=q[min(n-1,int(round(pk)))]; sm=float(np.interp(round(pk),tt,c))
        segs.append((q[a],mid,q[b],c,sm))
    for t in range(n):
        x=q[m[0]]
        for a,mid,b,c,sm in segs:
            u=c[t]
            pose=R.slerp(a,mid,u/sm) if u<sm else R.slerp(mid,b,(u-sm)/(1-sm)) if arc else 0
            if not arc: pose=R.slerp(a,b,u)
            x=B.qmul(x,B.qmul(B.conj(a),pose))
        out[t]=x
    return out
E=collections.defaultdict(list); seen=set(); ratio=[]
for d in A.sources():
    c=R.Clip(d)
    if c.hash in seen or not c.r6 or c.length<.5 or c.length>3.5: continue
    seen.add(c.hash)
    for p in F.PARTS:
        if p not in c.parts: continue
        q,_=F.U.track(c,p); v=2*np.degrees(np.arccos(np.abs((q[1:]*q[:-1]).sum(1)).clip(0,1)))
        if v.max()<6: continue
        m=B.landmarks(v)
        for a,b in zip(m,m[1:]):
            st=B.ang(q[a:a+1],q[b:b+1])[0]
            if v[a:b].sum()>40: ratio.append(v[a:b].sum()/max(st,1))
        for arc in(False,True):
            r=rebuild(q,v,arc); vr=2*np.degrees(np.arccos(np.abs((r[1:]*r[:-1]).sum(1)).clip(0,1)))
            E[arc].append((B.ang(q,r).mean(),np.corrcoef(F.smooth(v),F.smooth(vr))[0,1]))
for k,v in E.items(): v=np.array(v); print("with in-between pose" if k else "end poses only","error mean %.1f median %.1f match %.2f"%(v[:,0].mean(),np.median(v[:,0]),np.nanmedian(v[:,1])))
print("joint arc: turned / straight-line turn",np.percentile(ratio,[25,50,75]).round(2))
