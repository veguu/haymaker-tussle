"""Recover the original keyframes and easings from a baked clip.
Between two authored keys a joint moves along ONE geodesic with alpha = ease(u). Find the fewest segments that explain every frame."""
import os, sys, json, math, hashlib
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","..","gold","tools"))
import r6_clips as R
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
pi=np.pi
def bounceout(t):
    t=np.asarray(t,float); r=np.empty_like(t)
    a=t<1/2.75; b=(~a)&(t<2/2.75); c=(~a)&(~b)&(t<2.5/2.75); d=~(a|b|c)
    r[a]=7.5625*t[a]**2; r[b]=7.5625*(t[b]-1.5/2.75)**2+.75; r[c]=7.5625*(t[c]-2.25/2.75)**2+.9375; r[d]=7.5625*(t[d]-2.625/2.75)**2+.984375
    return r
INS={"Sine":lambda t:1-np.cos(t*pi/2),"Quad":lambda t:t**2,"Cubic":lambda t:t**3,"Quart":lambda t:t**4,"Quint":lambda t:t**5,
 "Expo":lambda t:np.where(t<=0,0,2.0**(10*(t-1))),"Circ":lambda t:1-np.sqrt(np.maximum(0,1-t*t)),"Back":lambda t:t*t*(2.70158*t-1.70158),
 "Elastic":lambda t:np.where((t<=0)|(t>=1),t,-(2.0**(10*(t-1)))*np.sin((t-1-.075)*2*pi/.3)),"Bounce":lambda t:1-bounceout(1-t)}
E={"Linear":lambda t:t}
for k,f in INS.items():
    E[k+"In"]=f; E[k+"Out"]=(lambda f:lambda t:1-f(1-t))(f)
    E[k+"InOut"]=(lambda f:lambda t:np.where(t<.5,f(np.minimum(2*t,1))/2,1-f(np.clip(2-2*t,0,1))/2))(f)
NAMES=list(E)
GRID={}
def egrid(n):
    if n not in GRID:
        u=np.arange(1,n)/n; GRID[n]=np.array([E[k](u) for k in NAMES])
    return GRID[n]
SIMPLE=np.array([0 if k=="Linear" else 1 for k in NAMES])
def fit(q,p,a,b):
    """best easing for frames a..b or None. returns (name, err_deg)"""
    n=b-a
    qa,qb=q[a],q[b]
    d=float(np.dot(qa,qb)); qb=qb if d>=0 else -qb; d=abs(d)
    th=math.acos(min(1,d))  # half angle
    if n==1: return ("?",0.0,2*math.degrees(th))
    mid=q[a+1:b]; s=np.sign(mid@qa); s[s==0]=1; mid=mid*s[:,None]
    if math.degrees(2*th)<0.35:
        dev=2*np.degrees(np.arccos(np.clip(mid@qa,-1,1))).max()
        pp=p[b]-p[a]; L=np.linalg.norm(pp)
        if dev>0.35: return None
        if L<0.01:
            return ("Hold",dev,0.0) if np.abs(p[a+1:b]-p[a]).max()<0.01 else None
        al=(p[a+1:b]-p[a])@pp/L/L; off=np.linalg.norm(p[a+1:b]-p[a]-al[:,None]*pp,axis=1).max()
        if off>0.02+0.01*L: return None
        e=np.abs(egrid(n)-al).max(1); i=int(np.argmin(e+0.0*SIMPLE))
        return (NAMES[i],0,0.0) if e[i]*L<0.012+0.008*L else None
    e2=qb-d*qa; e2/=np.linalg.norm(e2)
    x=mid@qa; y=mid@e2
    off=2*np.degrees(np.arcsin(np.sqrt(np.clip(1-x*x-y*y,0,1)))).max()
    deg=math.degrees(2*th)
    if off>0.25+0.004*deg: return None
    al=np.arctan2(y,x)/th
    e=np.abs(egrid(n)-al).max(1)*deg
    i=int(np.argmin(e))
    tol=0.25+0.010*deg
    if e[0]<=tol and e[0]<=e[i]*1.5+0.05: i=0
    return (NAMES[i],float(e[i]),deg) if e[i]<=tol else None
def segments(q,p,maxlen=90):
    N=len(q); best=[(0,None)]+[(1e9,None)]*(N-1)
    for b in range(1,N):
        bc=1e9;bi=None
        for a in range(max(0,b-maxlen),b):
            if best[a][0]+1>=bc: continue
            f=fit(q,p,a,b)
            if f is None: continue
            c=best[a][0]+(1 if b-a>1 else 1.02)+f[1]*0.02
            if c<bc: bc=c;bi=(a,f)
        best[b]=(bc,bi)
    out=[];b=N-1
    while b>0:
        a,f=best[b][1]; out.append((a,b,f[0],round(f[2],1),round(f[1],2))); b=a
    return out[::-1]
def track(clip,part,fps=60):
    n=int(round(clip.length*fps))+1
    M=[clip.transform(part,min(i/fps,clip.length)) for i in range(n)]
    q=np.array([R.to_quat(m[:3,:3]) for m in M]); p=np.array([m[:3,3] for m in M])
    for i in range(1,n):
        if np.dot(q[i],q[i-1])<0: q[i]=-q[i]
    return q,p
if __name__=="__main__":
    clips=json.load(open("out/clips.json")); want=sys.argv[1]; 
    for d in clips:
        if want in d["id"]:
            c=R.Clip(d); print("###",d["id"],round(c.length,2),"s")
            for part in ["Torso","Head","Right Arm","Left Arm","Right Leg","Left Leg"]:
                if part not in c.parts: continue
                q,p=track(c,part)
                s=segments(q,p)
                print(part,len(s)," ".join("%d-%d:%s%s"%(a,b,n,"(%g)"%g if g else "") for a,b,n,g,e in s))
            break
