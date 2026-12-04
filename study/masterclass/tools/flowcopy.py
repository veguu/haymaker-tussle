"""Rebuild a performance with ONE continuous curve through each joint's poses (no stop, no speed jump at a pose).  python tools/flowcopy.py <name> <file> <clip> [tolerance]
A joint's turn is followed as an unbroken angle path, so it can go past 180 degrees. Each joint has its own poses at its own frames: nothing lands together.  -> copies/<name>.py"""
import sys; sys.path[:0]=["tools"]; import numpy as np,fk,warnings; warnings.filterwarnings("ignore"); P=fk.PARTS; R=fk.R
def qm(a,b): w,x,y,z=a; W,X,Y,Z=b; return np.array([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W])
def lg(q): q=q if q[0]>=0 else -q; n=np.linalg.norm(q[1:]); return q[1:]*0. if n<1e-9 else q[1:]/n*2*np.arctan2(n,q[0])
def ex(v): a=np.linalg.norm(v); return np.array([1.,0,0,0]) if a<1e-9 else np.r_[np.cos(a/2),v/a*np.sin(a/2)]
cj=lambda q:q*[1,-1,-1,-1]
def tang(t,X):
    """speeds at the poses: a smooth curve, flat where the path turns back, so it never swings past a pose"""
    n=len(t); h=np.diff(t)[:,None]; d=np.diff(X,axis=0)/h; m=np.zeros_like(X)
    if n==2: return np.zeros_like(X)
    for i in range(1,n-1):
        w=h[i]/(h[i-1]+h[i]); a,b=d[i-1],d[i]; c=a*w+b*(1-w); na,nb=np.linalg.norm(a),np.linalg.norm(b); k=np.clip((a@b)/(na*nb+1e-9),0,1) if na*nb>1e-12 else 0.; lim=3*min(na,nb); nc=np.linalg.norm(c); m[i]=c*min(1,lim/(nc+1e-9))*(k**.5)
    return m
def curve(t,X,f):
    m=tang(np.array(t,float),X); i=int(np.clip(np.searchsorted(t,f,side="right")-1,0,len(t)-2)); h=t[i+1]-t[i]; s=np.clip((f-t[i])/h,0,1); return (2*s**3-3*s**2+1)*X[i]+(s**3-2*s**2+s)*h*m[i]+(-2*s**3+3*s**2)*X[i+1]+(s**3-s**2)*h*m[i+1]
def joint(keys,n):
    """keys = [(frame, numbers)], the turn between two poses goes the short way. Every frame's matrix"""
    t=[k[0] for k in keys]; p=keys[0][2]; q=[fk.qua(p,k[1]) for k in keys]; S=np.array([(tuple(k[1])+(0,)*(6-len(k[1])))[3:] for k in keys],float); out=[]
    D=[lg(qm(cj(a),b)) for a,b in zip(q,q[1:])]; V=np.zeros((len(q),3))                             # speeds, each in its own pose's space
    h=np.diff(t)
    for i in range(1,len(q)-1):
        a,b=D[i-1]/h[i-1],D[i]/h[i]; w=h[i]/(h[i-1]+h[i]); na,nb=np.linalg.norm(a),np.linalg.norm(b); c=a*w+b*(1-w); k=np.clip((a@b)/(na*nb+1e-9),0,1); V[i]=c*min(1,3*min(na,nb)/(np.linalg.norm(c)+1e-9))*k**.5
    for f in range(n+1):
        i=int(np.clip(np.searchsorted(t,f,side="right")-1,0,len(t)-2)); u=np.clip((f-t[i])/h[i],0,1); H=h[i]
        v=(u**3-2*u**2+u)*H*V[i]+(-2*u**3+3*u**2)*D[i]+(u**3-u**2)*H*V[i+1]; Q=qm(q[i],ex(v)); out.append((Q/np.linalg.norm(Q),curve(t,S,f)))
    return out
def body(tr,n):
    J={p:joint([(f,v,p) for f,v in tr[p]],n) for p in P}; W=[]
    for f in range(n+1):
        w={}
        for p in P:
            M=R.to_matrix(J[p][f][0],(0,0,0))[:3,:3]; a,b=fk.PIV[p]; m=np.eye(4); m[:3,:3]=M; m[:3,3]=np.array(a,float)+J[p][f][1]-M@np.array(b,float); w[p]=m if p=="Torso" else w["Torso"]@m
        W.append(w)
    return W
def rnd(v): return tuple(float(5*round(x/5)) for x in v[:3])+tuple(round(float(x),1) for x in v[3:])
def fit(c,tol):
    n=int(round(c.length*60)); W=[c.pose(min(f/60,c.length)) for f in range(n+1)]; N=[fk.read(w) for w in W]; tr={}; loc=lambda f,p:W[f][p] if p=="Torso" else np.linalg.inv(W[f]["Torso"])@W[f][p]
    for p in P:
        L=[loc(f,p) for f in range(n+1)]; tip=np.array([*fk.TIPS[p],1]); top=np.array([0,1.,0,1]) if p[-3:] in("Arm","Leg") else np.array([.8,.0,0,1]); A=np.array([np.r_[(m@tip)[:3],(m@top)[:3],(m@[0,0,1,1])[:3]] for m in L]); K=[0,n]
        while True:
            J=joint([(f,rnd(N[f][p]),p) for f in K],n); e=np.zeros(n+1)
            for f in range(n+1):
                M=R.to_matrix(J[f][0],(0,0,0))[:3,:3]; a,b=fk.PIV[p]; m=np.eye(4); m[:3,:3]=M; m[:3,3]=np.array(a,float)+J[f][1]-M@np.array(b,float); e[f]=np.linalg.norm((np.r_[(m@tip)[:3],(m@top)[:3],(m@[0,0,1,1])[:3]]-A[f]).reshape(3,3),axis=1).mean()
            if (e.mean()<tol and e.max()<tol*4) or len(K)>n*.5: break
            j=max((i for i in range(len(K)-1) if K[i+1]-K[i]>1),key=lambda i:e[K[i]:K[i+1]].sum()); a,b=K[j],K[j+1]; K=sorted(K+[a+1+int(e[a+1:b].argmax())])
        tr[p]=[(f,rnd(N[f][p])) for f in K]
    return tr,n,W
def jerk(W): x=np.array([[(w[p]@[*fk.TIPS[p],1])[:3] for p in P] for w in W]); return np.linalg.norm(np.diff(x,3,axis=0),axis=2).mean()
if __name__=="__main__":
    name,f,cl=sys.argv[1:4]; tol=float(sys.argv[4]) if len(sys.argv)>4 else .12; c=fk.find(f,cl); tr,n,W=fit(c,tol); G=body(tr,n); e=np.array([np.mean(list(fk.apart(a,b).values())) for a,b in zip(W,G)]); k=sum(len(v) for v in tr.values())/6
    short=lambda v:(lambda u:u[:3] if not any(u[3:]) else u)(tuple(int(x) if float(x).is_integer() else x for x in v))
    L=['"""%s / %s, %.2f s: %.1f poses a joint (%.1f a second), %.2f studs from the original, worst frame %.2f. Roughness %.3f (original %.3f)"""'%(f,cl,c.length,k,k/c.length,e.mean(),e.max(),jerk(G),jerk(W)),"END=%d"%n,"TR={"]+[' "%s":[%s],'%(p,", ".join("(%d,%s)"%(a,short(b)) for a,b in tr[p])) for p in P]+["}"]
    open("copies/%s.py"%name,"w",encoding="utf-8").write("\n".join(L).replace("(0, 0, 0))","(0,0,0))")+"\n"); print(L[0])
