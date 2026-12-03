"""Blind rebuild: keep only each joint's poses at its turning points + when each move peaks. Fill the rest with a rule. Compare speed curves and angles."""
import sys, os, collections, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F, unbake_all as A
R=F.R
def qmul(a,b):
    w,x,y,z=a; W,X,Y,Z=b
    return np.array([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W])
def conj(q): return q*np.array([1,-1,-1,-1])
def qpow(q,t):
    if q[0]<0: q=-q
    th=np.arccos(np.clip(q[0],-1,1)); 
    if th<1e-6: return np.array([1.,0,0,0])
    ax=q[1:]/np.sin(th); return np.concatenate([[np.cos(th*t)],np.sin(th*t)*ax])
def stroke_cum(tt,pk,a,b,k,c,p=1.75):
    g=np.arange(-40,90,.25); L=np.exp(-(np.abs(np.minimum(g,0))/a)**p); r=np.maximum(g,0)
    v=np.where(g<0,L,(1-k)*np.exp(-(r/b)**p)+k*np.exp(-r/c)); C=np.cumsum(v); C/=C[-1]
    return np.interp(tt-pk,g,C)
def landmarks(v,mind=3):
    v=F.smooth(v); m=[0]
    for i in range(1,len(v)-1):
        if v[i]<=v[i-1] and v[i]<=v[i+1] and i-m[-1]>=mind:
            lo=max(v[m[-1]:i].max(),1e-6)
            nxt=v[i:min(len(v),i+12)].max()
            if v[i]<.45*min(lo,nxt) and lo>1.2 and nxt>1.2: m.append(i)
    m.append(len(v)); return m
def rebuild(q,v,mode):
    m=landmarks(v); n=len(q); tt=np.arange(n)
    if mode in("cubic","linear","quadout"):
        out=[]
        for a,b in zip(m,m[1:]):
            for t in range(a,b):
                u=(t-a)/(b-a); u={"linear":u,"cubic":u*u*(3-2*u),"quadout":1-(1-u)**2}[mode]
                out.append(R.slerp(q[a],q[b],u))
        out.append(q[-1]); return np.array(out)[:n],len(m)
    out=np.tile(q[m[0]],(n,1))
    prog=[]
    for a,b in zip(m,m[1:]):
        w=F.smooth(v[a:b]); pk=a+int(np.argmax(w))+.5; L=b-a
        # sharpness follows how much room the move has
        s=np.clip(L/14,.45,1.5)
        A_,B_,K,C=4.0*s,2.5*s,.20,10*s
        d=qmul(conj(q[a]),q[b]); prog.append((d,stroke_cum(tt+0.,pk,A_,B_,K,C)))
    for t in range(n):
        x=q[m[0]]
        for d,c in prog: x=qmul(x,qpow(d,c[t]))
        out[t]=x
    return out,len(m)
def ang(a,b): return 2*np.degrees(np.arccos(np.clip(np.abs((a*b).sum(1)),0,1)))
if __name__=="__main__":
    E=collections.defaultdict(list); seen=set(); nk=[]
    for d in A.sources():
        c=R.Clip(d)
        if c.hash in seen or not c.r6 or c.length<.5 or c.length>3.5: continue
        seen.add(c.hash)
        for p in F.PARTS:
            if p not in c.parts: continue
            q,_=F.U.track(c,p); dd=np.abs((q[1:]*q[:-1]).sum(1)).clip(0,1); v=2*np.degrees(np.arccos(dd))
            if v.max()<6: continue
            for mode in("linear","cubic","quadout","stroke"):
                r,n=rebuild(q,v,mode); dr=np.abs((r[1:]*r[:-1]).sum(1)).clip(0,1); vr=2*np.degrees(np.arccos(dr))
                E[mode].append((ang(q,r).mean(),np.corrcoef(F.smooth(v),F.smooth(vr))[0,1],np.abs(F.smooth(vr)-F.smooth(v)).mean()/F.smooth(v).mean()))
            nk.append(n/len(q)*60)
    for k,v in E.items():
        v=np.array(v); print("%-8s n%d pose error deg %.1f (median %.1f) | speed-curve match %.2f | speed error %.2f"%(k,len(v),v[:,0].mean(),np.median(v[:,0]),np.nanmedian(v[:,1]),np.median(v[:,2])))
    print("poses kept per second",np.median(nk))
