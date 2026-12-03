"""Fit the stroke speed shape v(t)= t<0: exp(-(|t|/a)^p) ; t>=0: (1-k)exp(-(t/b)^p)+k exp(-t/c) to every pro strike, per body part."""
import sys, os, collections, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F, unbake_all as A, turns as TT
R=F.R
rng=np.random.default_rng(1); N=6000
a=np.exp(rng.uniform(np.log(.6),np.log(9),N)); b=np.exp(rng.uniform(np.log(.5),np.log(7),N)); k=rng.uniform(0,.45,N); c=np.exp(rng.uniform(np.log(2),np.log(22),N)); p=rng.uniform(1,2.2,N)
W=14; t=np.arange(-W,W+1)[None,:]
def shape(a,b,k,c,p,off=0):
    u=t-off
    L=np.exp(-(np.abs(np.minimum(u,0))/a[:,None])**p[:,None]); r=np.maximum(u,0)
    Rr=(1-k[:,None])*np.exp(-(r/b[:,None])**p[:,None])+k[:,None]*np.exp(-r/c[:,None])
    return np.where(u<0,L,Rr)
BANK=np.concatenate([shape(a,b,k,c,p,o) for o in(-.5,0,.5)]); PAR=np.concatenate([np.stack([a,b,k,c,p],1)]*3)
out=collections.defaultdict(list); seen=set()
clean={r["hash"]:r["clean"] for r in json.load(open("out/unbaked.json"))}
for d in A.sources():
    cl=R.Clip(d)
    if cl.hash in seen or not cl.r6 or cl.length<.4 or cl.length>9: continue
    seen.add(cl.hash); sp=F.speeds(cl); tp,root,_=TT.tips(cl)
    for q,v in tp.items(): sp["tip "+q.split()[1]+q[0]]=np.linalg.norm(np.diff(v,axis=0),axis=1)
    for q,v in sp.items():
        v=F.smooth(v); lim=.35 if q.startswith("tip") else 7
        pk=[i for i in range(1,len(v)-1) if v[i]>=v[i-1] and v[i]>v[i+1] and v[i]>max(lim,.5*v.max())]
        for i in pk:
            w=np.full(2*W+1,np.nan)
            for j in range(-W,W+1):
                if 0<=i+j<len(v): w[j+W]=v[i+j]/v[i]
            # cut where the next movement begins (speed rises again well above the running minimum)
            m=1.
            for j in range(W,2*W+1):
                if np.isnan(w[j]): break
                if w[j]>m+.12: w[j:]=np.nan; break
                m=min(m,w[j])
            m=1.
            for j in range(W,-1,-1):
                if np.isnan(w[j]): break
                if w[j]>m+.12: w[:j+1]=np.nan; break
                m=min(m,w[j])
            ok=~np.isnan(w)
            if ok.sum()<12: continue
            e=((BANK[:,ok]-w[ok])**2).mean(1); z=int(np.argmin(e))
            out[q.replace("Right ","").replace("Left ","")[:8] if not q.startswith("tip") else q[:7]].append((*PAR[z],e[z]**.5))
for q,v in out.items():
    v=np.array(v); g=v[v[:,5]<.13]
    print("%-8s n%-4d fits%-4d a(in) %s b(out) %s tail share %s tail len %s p %.1f"%(q,len(v),len(g),*[np.percentile(g[:,i],[25,50,75]).round(2) for i in range(4)],np.median(g[:,4])))
