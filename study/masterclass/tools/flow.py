"""Stroke engine: a move is a sum of overlapping strokes with the speed shape measured from pro clips.

clip(name, start, moves, end) -> clip dict (60 fps, linear keys)
A move: dict(at=frame the body is fastest, s=size of the stroke (1 = 4 frames in, 2.5 out, 10 of tail), pose={field: where it ends up},
             via={field: where it is when fastest, so the path bends}, lag={field: frames later (+) or earlier (-)})
Fields are pose_lab's: yaw up pos R L RE LE RF LF face.
"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pose_lab_copy as PL
R=PL.R
G=np.arange(-60,140,.125)
def cum(t,at,s,tail=.20,hard=1.0):
    a,b,c,p=4.0*s,2.5*s/hard,10*s,1.75
    L=np.exp(-(np.abs(np.minimum(G,0))/a)**p); r=np.maximum(G,0)
    v=np.where(G<0,L,(1-tail)*np.exp(-(r/b)**p)+tail*np.exp(-r/c)); C=np.cumsum(v); C/=C[-1]
    return np.interp(t-at,G,C), float(np.interp(0,G,C))
# who moves first, measured: feet set, then hips, then the turn, the striking hand last; the free hand leaves early
LAG={"RF":-2.5,"LF":-2.5,"pos":-1.0,"yaw":0.0,"up":0.5,"face":-1.5,"R":0.8,"L":0.8,"RE":0.0,"LE":0.0}
TAIL={"R":.24,"L":.24,"face":.22,"RF":.08,"LF":.08,"pos":.22}
def torso(yaw,up,pos):
    """the torso's matrix from its fields, as pose_lab builds it"""
    p={f:np.zeros(n) for f,n in PL.FIELDS.items()}; p.update(yaw=np.atleast_1d(yaw),up=np.array(up,float),pos=np.array(pos,float))
    return PL.world(p)[0]["Torso"]
LOCAL=("R","L")              # hands live in the torso's space, so its turn carries them round (that is where pros' arcs come from)
def run(start,moves,end,fields,conv=lambda f,v,st:v):
    """additive strokes for some fields; conv turns a target into the space it is animated in, using the torso of that pose"""
    t=np.arange(end+1,dtype=float); out={}
    for f in fields:
        st={k:np.atleast_1d(np.array(v,float)) for k,v in start.items()}; cur=conv(f,st[f],st); val=np.tile(cur,(end+1,1))
        for m in moves:
            st={**st,**{k:np.atleast_1d(np.array(v,float)) for k,v in m["pose"].items()}}
            if f not in m["pose"]: continue
            goal=conv(f,st[f],st); at=m["at"]+m.get("lag",{}).get(f,LAG[f]); s=m.get("s",1.0)
            if isinstance(s,dict): s=s.get(f,s.get("*",1.0))
            hd=m.get("hard",1.0)
            u,um=cum(t,at,s,m.get("tail",TAIL.get(f,.20)),hd)
            if f in m.get("via",{}):
                V=np.atleast_1d(np.array(m["via"][f],float)); C=(V-(1-um)**2*cur-um**2*goal)/(2*um*(1-um))
                path=((1-u)**2)[:,None]*cur+(2*u*(1-u))[:,None]*C+(u**2)[:,None]*goal
            else: path=cur+(goal-cur)*u[:,None]
            val=val+path-cur; cur=goal
        out[f]=val
    return out
def tolocal(f,v,st): return (np.linalg.inv(torso(st["yaw"],st["up"],st["pos"]))@np.array([*v,1.]))[:3]
def tracks(start,moves,end):
    out=run(start,moves,end,[f for f in PL.FIELDS if f not in LOCAL])
    T=[torso(out["yaw"][i],out["up"][i],out["pos"][i]) for i in range(end+1)]
    loc=run(start,moves,end,LOCAL,tolocal)          # vias for hands are given in torso space
    for f in LOCAL: out[f]=np.array([(T[i]@np.array([*loc[f][i],1.]))[:3] for i in range(end+1)])
    # a foot that leaves the ground to kick is carried by the body too: air={"RF":(from frame, to frame)}
    for m in moves:
        for f,(a,b) in m.get("air",{}).items():
            L=run(start,moves,end,[f],tolocal)[f]; W=np.array([(T[i]@np.array([*L[i],1.]))[:3] for i in range(end+1)])
            t=np.arange(end+1,dtype=float); ease=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
            w=ease((t-a)/6)*(1-ease((t-b)/8)); out[f]=out[f]*(1-w[:,None])+W*w[:,None]
    return out
def clip(name,start,moves,end,settle=True):
    tr=tracks(start,moves,end)
    bodies,limbs=zip(*[PL.world({f:v[i] for f,v in tr.items()}) for i in range(end+1)])
    frames=[dict(b) for b in bodies]
    for part in limbs[0]:
        for i,m in enumerate(PL.carry(part,[tips[part] for tips in limbs])): frames[i][part]=m
    if settle: PL.settle(frames)
    keys=[]
    for i,w in enumerate(frames):
        poses={}
        for part,(parent,c0,c1) in R.JOINTS.items():
            base=w[parent] if parent else np.eye(4); T=np.linalg.inv(base@c0)@w[part]@c1
            poses[part]={"cf":[*T[:3,3].tolist(),*T[:3,:3].flatten().tolist()],"style":"Linear","dir":"In"}
        keys.append({"t":i/60,"poses":poses,"name":"Keyframe"})
    return {"id":name,"name":name,"loop":False,"keys":keys}
def report(c):
    import speedcurve as SC, flowprint as F
    cl=R.Clip(c); SC.rep(cl.name,SC.rows(cl)); f=F.fingerprint(cl)
    print({k:(round(v,2) if isinstance(v,float) else {a:b for a,b in v.items()}) for k,v in f.items()})
