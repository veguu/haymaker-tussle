"""Animate the way the animators do: turn each part at its own joint, key it, ease it. Nothing can come off the body unless it is slid off on purpose.

A pose is {part: (a, b, c) or (a, b, c, x, y, z)}; x y z = slid off its joint, in studs, in the space of the part it hangs on.
  arms, legs  a = swings forward (0 hangs, 90 points ahead, 180 up, -40 behind), b = swings out to its own side, c = turns round its own length
  Torso       a = turns (+ = its right shoulder comes forward), b = leans forward, c = leans to its right;  x y z = where it goes
  Head        a = turns, b = nods down, c = tips to its right
Clip: animate({part: [(frame, pose, ease), ...]}, end)   ease = how it gets to the NEXT key: "lin" "hold" "in" "out" "both" + a power, e.g. "out3"; "back2" overshoots; "soft" = the pros' stroke
"""
import os,sys,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","..","..","gold","tools")); import r6_clips as R
PARTS=["Torso","Head","Right Arm","Left Arm","Right Leg","Left Leg"]
def rx(d): a=np.radians(d); c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(d): a=np.radians(d); c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(d): a=np.radians(d); c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
PIV={"Torso":((0,0,0),(0,0,0)),"Head":((0,1,0),(0,-.5,0)),"Right Arm":((1,.5,0),(-.5,.5,0)),"Left Arm":((-1,.5,0),(.5,.5,0)),"Right Leg":((1,-1,0),(.5,1,0)),"Left Leg":((-1,-1,0),(-.5,1,0))}
def turn(part,a,b,c):
    if part=="Torso": return ry(a)@rx(-b)@rz(-c)
    if part=="Head": return ry(a)@rx(-b)@rz(-c)
    s=1 if part[0]=="R" else -1; return rx(a)@rz(s*b)@ry(s*c)
def angles(part,M):
    """the three numbers of a rotation, the other way round"""
    deg=np.degrees
    if part in("Torso","Head"):
        b=np.arcsin(np.clip(M[1,2],-1,1)); a=np.arctan2(M[0,2],M[2,2]); c=np.arctan2(M[1,0],M[1,1]); return deg(a),deg(b),-deg(c)
    s=1 if part[0]=="R" else -1; d=-M[:,1]; a=np.arctan2(-d[2],-d[1]); b=np.arcsin(np.clip(d[0]*s,-1,1)); q=(rx(deg(a))@rz(s*deg(b))).T@M; return deg(a),deg(b),s*deg(np.arctan2(q[0,2],q[0,0]))
def place(part,v):
    """the part in the space it hangs on"""
    v=tuple(v)+(0,)*(6-len(v)); p,q=PIV[part]; m=np.eye(4); m[:3,:3]=turn(part,*v[:3]); m[:3,3]=np.array(p,float)+v[3:]-m[:3,:3]@np.array(q,float); return m
def world(pose):
    w={"Torso":place("Torso",pose.get("Torso",(0,0,0)))}
    for p in PARTS[1:]: w[p]=w["Torso"]@place(p,pose.get(p,(0,0,0)))
    return w
def read(w):
    """a body's placed parts -> the numbers"""
    o={}
    for p in PARTS:
        m=w[p] if p=="Torso" else np.linalg.inv(w["Torso"])@w[p]; P,q=PIV[p]; s=m[:3,3]+m[:3,:3]@np.array(q,float)-np.array(P,float); o[p]=tuple(angles(p,m[:3,:3]))+tuple(s)
    return o
def soft(u):
    """pros' stroke: 4 frames in, 2.5 out, a tail"""
    t=np.linspace(-9,24,400); v=np.where(t<0,np.exp(-(np.abs(t)/4)**1.75),.8*np.exp(-(np.abs(t)/2.5)**1.75)+.2*np.exp(-np.abs(t)/10)); c=np.cumsum(v); c=(c-c[0])/(c[-1]-c[0]); return float(np.interp(u,np.linspace(0,1,400),c))
def ease(u,e):
    k=e.rstrip("0123456789."); n=float(e[len(k):] or 2)
    if k=="lin": return u
    if k=="hold": return 0.
    if k=="in": return u**n
    if k=="out": return 1-(1-u)**n
    if k=="both": return .5*(2*u)**n if u<.5 else 1-.5*(2-2*u)**n
    if k=="back": s=n; v=u-1; return 1+(s+1)*v**3+s*v*v
    if k=="soft": return soft(u)
    raise ValueError(e)
def qua(part,v): return R.to_quat(turn(part,*v[:3]))
def track(part,keys,t):
    K=keys
    if t<=K[0][0]: v=K[0][1]; return turn(part,*v[:3]),np.array((tuple(v)+(0,)*(6-len(v)))[3:],float)
    for a,b in zip(K,K[1:]):
        if a[0]<=t<b[0]:
            u=ease((t-a[0])/(b[0]-a[0]),a[2] if len(a)>2 else "both2"); va,vb=[tuple(x[1])+(0,)*(6-len(x[1])) for x in(a,b)]; q0,q1=qua(part,va),qua(part,vb)
            d=float(q0@q1); q1=-q1 if d<0 else q1; th=np.arccos(min(1,abs(d))); q=q0*(1-u)+q1*u if th<1e-4 else (np.sin((1-u)*th)*q0+np.sin(u*th)*q1)/np.sin(th); q/=np.linalg.norm(q)
            return R.to_matrix(q,(0,0,0))[:3,:3],np.array(va[3:],float)*(1-u)+np.array(vb[3:],float)*u
    v=K[-1][1]; return turn(part,*v[:3]),np.array((tuple(v)+(0,)*(6-len(v)))[3:],float)
def animate(tr,end):
    out=[]
    for t in range(end+1):
        w={}
        for p in PARTS:
            M,s=track(p,tr[p],t) if p in tr else (np.eye(3),np.zeros(3)); P,q=PIV[p]; m=np.eye(4); m[:3,:3]=M; m[:3,3]=np.array(P,float)+s-M@np.array(q,float); w[p]=m if p=="Torso" else w["Torso"]@m
        out.append(w)
    return out
def keys(poses):
    """[(frame, {part: numbers}, ease), ...] -> one track for each part. A part left out of a pose keeps going to its next one"""
    tr={}
    for k in poses:
        for p,v in k[1].items(): tr.setdefault(p,[]).append((k[0],v,k[2] if len(k)>2 else "both2"))
    return tr
TIPS={"Torso":(0,1,0),"Head":(0,.6,-.6),"Right Arm":(0,-1,0),"Left Arm":(0,-1,0),"Right Leg":(0,-1,0),"Left Leg":(0,-1,0)}
def apart(a,b):
    """how far two bodies are from each other, per part: studs between the far ends"""
    return {p:float(np.linalg.norm((a[p]@[*TIPS[p],1])[:3]-(b[p]@[*TIPS[p],1])[:3])) for p in PARTS}
def save(ws,out,label=None): np.savez(out,m=np.array([[w[p] for p in PARTS] for w in ws]),l=np.array(label if label is not None else range(len(ws))))
def find(f,n,owner=None):
    D=json.load(open(os.path.join(HERE,"..","out","clips.json"))); return R.Clip(next(d for d in D if f in d["file"] and d["name"]==n and "Cam" not in d["owner"] and (not owner or owner in d["id"])))
def still(w): t=np.eye(4); t[0,3],t[2,3]=-w["Torso"][0,3],-w["Torso"][2,3]; return {p:t@m for p,m in w.items()}

def aim(part,hand,most=.6,twist=0.):
    """the joint turn that brings a hand to a point of the chest's own space, and how far the arm has to slide off its joint for it (at most `most` studs)"""
    P,q=PIV[part]; P=np.array(P,float); h=np.array(hand,float); tip=np.array([0,-1.,0])-np.array(q,float); s=1 if part[0]=="R" else -1; best=None
    for a in range(-90,200,5):
        for b in range(-60,95,5):
            t=P+turn(part,a,b,0)@tip; d=h-t; n=np.linalg.norm(d)
            if best is None or n<best[0]: best=(n,a,b,d)
    n,a,b,d=best; d=d*min(1,most/max(n,1e-6)); return (a,b,twist,*np.round(d,2))
