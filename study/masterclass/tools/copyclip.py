"""Rebuild a downloaded performance from as few poses as it takes, in round numbers, the way it could be keyed by hand.
python tools/copyclip.py <name> <file> <clip> [studs off, on average .22]   ->  copies/<name>.py (poses to read and edit)
All parts are keyed together. How each part gets from one pose to the next is one named easing. Numbers are whole 5 degrees and tenths of a stud."""
import sys; sys.path[:0]=["tools"]; import numpy as np,fk,warnings; warnings.filterwarnings("ignore")
E=["lin","both2","both3","in2","in3","out2","out3","out4","soft","back1.2"]; P=fk.PARTS
def rnd(p,v): return tuple(float(5*round(x/5)) for x in v[:3])+tuple(round(float(x),1) for x in v[3:])
def short(v): v=tuple(int(x) if float(x).is_integer() else x for x in v); return v[:3] if not any(v[3:]) else v
def seg(p,a,b,va,vb,T):
    """the easing that follows the original best between frames a and b, and how far off it is"""
    n=b-a; best=None
    if n<2: return "lin",0.
    q0,q1=fk.qua(p,va),fk.qua(p,vb); q1=-q1 if q0@q1<0 else q1; th=np.arccos(min(1,abs(float(q0@q1)))); s0,s1=np.array(va[3:]),np.array(vb[3:]); r=3. if p!="Head" else 1.5
    for e in E:
        d=0
        for f in range(a+1,b):
            u=fk.ease((f-a)/n,e); q=q0*(1-u)+q1*u if th<1e-4 else (np.sin((1-u)*th)*q0+np.sin(u*th)*q1)/np.sin(th); q=q/np.linalg.norm(q); ang=2*np.arccos(min(1,abs(float(q@T[f][p][0])))); d+=ang*1.6+np.linalg.norm(s0*(1-u)+s1*u-T[f][p][1])
        if best is None or d<best[1]: best=(e,d)
    return best[0],best[1]/n
def build(K,V,S,n): return fk.animate({p:[(f,V[f][p],S[p][i] if i<len(S[p]) else "lin") for i,f in enumerate(K)] for p in P},n)
def fit(c,tol=.22):
    n=int(round(c.length*60)); W=[c.pose(min(f/60,c.length)) for f in range(n+1)]; N=[fk.read(w) for w in W]; V=[{p:rnd(p,N[f][p]) for p in P} for f in range(n+1)]; T=[{p:(fk.qua(p,N[f][p]),np.array(N[f][p][3:])) for p in P} for f in range(n+1)]; K=[0,n]; cache={}
    def ez():
        S={}
        for p in P:
            S[p]=[]
            for a,b in zip(K,K[1:]):
                if (p,a,b) not in cache: cache[p,a,b]=seg(p,a,b,V[a][p],V[b][p],T)[0]
                S[p].append(cache[p,a,b])
        return S
    while True:
        S=ez(); G=build(K,V,S,n); e=np.array([np.mean(list(fk.apart(W[f],G[f]).values())) for f in range(n+1)]); 
        if (e.mean()<tol and e.max()<tol*4) or len(K)>n*.6: return K,V,S,n,e,W,G
        # the middle of the worst stretch, weighted towards its worst frame
        j=max(range(len(K)-1),key=lambda i:e[K[i]:K[i+1]].sum()); a,b=K[j],K[j+1]
        if b-a<2: j=max((i for i in range(len(K)-1) if K[i+1]-K[i]>1),key=lambda i:e[K[i]:K[i+1]].sum()); a,b=K[j],K[j+1]
        f=a+1+int(e[a+1:b].argmax()); K=sorted(K+[f])
def prune(K,V,S,n,e,W,tol,T=None):
    return K
if __name__=="__main__":
    name,f,cl=sys.argv[1:4]; tol=float(sys.argv[4]) if len(sys.argv)>4 else .22; c=fk.find(f,cl); K,V,S,n,e,W,G=fit(c,tol)
    L=['"""%s / %s, %.2f s: %d poses (%.1f a second), %.2f studs from the original on average"""'%(f,cl,c.length,len(K),len(K)/c.length,e.mean()),"END=%d"%n,"# frame: how the body stands.  E: how each part leaves it","POSES={"]
    for i,k in enumerate(K): L.append(" %d: {%s},"%(k,", ".join('"%s":%s'%(p,short(V[k][p])) for p in P)))
    L+=["}","E={"]+[' "%s": %s,'%(p,S[p]) for p in P]+["}"]; open("copies/%s.py"%name,"w",encoding="utf-8").write("\n".join(L)+"\n"); print(L[0])
