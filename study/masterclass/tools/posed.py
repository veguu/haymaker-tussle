"""Bodies made of whole poses. Every key moment starts from a pose a professional stopped in (out/poses.npz, seen with posewall.py), then is changed to fit.

P(142)                       pose 142, looking at the target (-z)
P(142, mirror=True, aim=20)  the other way round, turned 20 degrees to its left
mix(P(192), legs=P(184))     the upper body of one on the legs of the other
low(p, -.2)                  hips lower; lean, hands and head follow
body(start, keys, end)       key = dict(at=frame, pose=..., s=stroke size, go=(x, z) where the body has got to, feet=False keeps the feet where they are)
The owner's leg rule is kept: the top of a leg is never behind its foot, and planted feet don't move.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, flow, pose_lab_copy as PL
HERE=os.path.dirname(os.path.abspath(__file__)); FLOOR=-3.
Z=np.load(os.path.join(HERE,"..","out","poses.npz"),allow_pickle=True); NAMES=["Torso","Head","Right Arm","Left Arm","Right Leg","Left Leg"]
for f,n in dict(RK=-.5,LK=-.5,RH=0,LH=0,tilt=-1.5).items(): flow.LAG.setdefault(f,n)
def ry(a): a=np.radians(a); c,s=np.cos(a),np.sin(a); m=np.eye(4); m[:3,:3]=[[c,0,s],[0,1,0],[-s,0,c]]; return m
def fields(p):
    """a pose as the numbers the stroke engine moves"""
    T=p["Torso"]; i=np.linalg.inv(T); e=lambda k,y:(p[k]@[0,y,0,1])[:3]; on=lambda v:(i@[*v,1])[:3]; B,U=T[:3,2],T[:3,1]; b=B*U[1]-U*B[1]
    H=p["Head"][:3,:3]; turn=np.arctan2(H[0,2],H[2,2]); q=ry(-np.degrees(turn))[:3,:3]@H; chin=np.arctan2(q[1,2],q[2,2]); c,s=np.cos(chin),np.sin(chin); q=np.array([[1,0,0],[0,c,-s],[0,s,c]])@q
    return dict(yaw=np.degrees(np.arctan2(b[0],b[2])),up=U.copy(),pos=T[:3,3].copy(),R=e("Right Arm",-1),L=e("Left Arm",-1),RE=on(e("Right Arm",1)),LE=on(e("Left Arm",1)),face=np.array([np.degrees(turn),np.degrees(chin)]),tilt=np.degrees(np.arctan2(q[1,0],q[0,0])),
      RF=e("Right Leg",-1),LF=e("Left Leg",-1),RK=on(e("Right Leg",1)),LK=on(e("Left Leg",1)),RH=on(e("Right Leg",-1)),LH=on(e("Left Leg",-1)))
def P(k,mirror=False,aim=0.,by="face",ground=True,**edit):
    p=dict(zip(NAMES,Z["m"][k].copy()))
    if mirror: F=np.diag([-1.,1,1,1]); p={a.replace("Right","@").replace("Left","Right").replace("@","Left"):F@m@F for a,m in p.items()}
    f=-(p["Head"] if by=="face" else p["Torso"])[:3,2]; p={a:ry(aim-np.degrees(np.arctan2(-f[0],-f[2])))@m for a,m in p.items()}
    if ground:
        lo=min((p[a]@[x,-1,z,1])[1] for a in("Right Leg","Left Leg") for x in(-.5,.5) for z in(-.5,.5)); t=np.eye(4); t[1,3]=FLOOR-lo; p={a:t@m for a,m in p.items()}
    q=fields(p); q["pos"]=q["pos"]*1.; c=(q["RF"]+q["LF"])/2; s=np.array([q["pos"][0],0,q["pos"][2]])
    for a in("pos","R","L","RF","LF"): q[a]=q[a]-s
    q.update({a:np.atleast_1d(np.array(v,float)) if not np.isscalar(v) else v for a,v in edit.items()}); return q
def moved(q,x=0.,y=0.,z=0.,feet=False):
    q=dict(q); v=np.array([x,y,z])
    for a in("pos","R","L")+(("RF","LF") if feet else ()): q[a]=q[a]+v
    return q
def tor(q): return flow.torso(q["yaw"],np.array(q["up"],float),np.array(q["pos"],float))
def carry(q,**torso):
    """change the chest (yaw, up, pos) and take the arms along. The legs stay where they are under it"""
    a=tor(q); n={**q,**torso}; b=tor(n); g=b@np.linalg.inv(a)
    for k in("R","L"):
        if k not in torso: n[k]=(g@[*q[k],1])[:3]
    for k in("RK","LK","RH","LH"):
        if k not in torso: w=(a@[*q[k],1])[:3]-a[:3,3]; n[k]=b[:3,:3].T@w
    return n
def mix(top,legs):
    """the upper body of one pose on the legs of another: hips at the height of the legs' own pose"""
    q=carry(top,pos=np.array([top["pos"][0],legs["pos"][1],top["pos"][2]])); A,B=tor(q),tor(legs)
    for a in("RF","LF"): q[a]=legs[a]
    for a in("RK","LK","RH","LH"): q[a]=A[:3,:3].T@((B@[*legs[a],1])[:3]-B[:3,3])
    return q
def at(q,x,z): return moved(q,x,0,z,feet=True)
def smooth(x): x=np.clip(x,0,1); return x*x*x*(x*(x*6-15)+10)
def legs(T,head,falls,tops,hang,end,air,first):
    out={}
    for side,K,H in((1,"RK","RH"),(-1,"LK","LH")):
        rows=[]; mine=falls[side]
        for t in range(end+1):
            g,h=T[t],np.radians(head[t]); fwd,rgt=np.array([-np.sin(h),0,-np.cos(h)]),np.array([np.cos(h),0,-np.sin(h)]); want=(first[t]@[*tops[K][t],1])[:3]
            k=max(i for i,f in enumerate(mine) if f[2]<=t); foot=np.array([mine[k][0],0.,mine[k][1]]); w=0.; rise=0.
            if k+1<len(mine):
                x,z,land,lift=mine[k+1]
                if t>=lift: u=(t-lift)/max(land-lift,1); new=np.array([x,0.,z]); far=np.linalg.norm(new-foot); foot=foot+(new-foot)*smooth(u); w=np.sin(np.pi*u)**1.2; rise=min(.75,.22+.16*far)*w
            hip=(g@[side*.5,-1,0,1])[:3]; d=(foot-hip)@fwd; r=(foot-hip)@rgt                        # a leg is held by its own hip: it swings back from there, or the whole leg goes ahead with the knee. Never sideways, never behind
            top=min(max(d+.06,0.),.8)+.45*w; bend=np.clip(top-d,.0,1.5); lat=np.clip(-r,-.8,.8); stand=np.sqrt(4-bend**2-lat**2); up=(fwd*bend+rgt*lat+np.array([0,stand,0]))/2
            sole=np.array([0.,FLOOR+rise+.42*np.sqrt(max(0,1-up[1]**2)),0.])+(hip*[1,0,1])+fwd*(top-bend)+rgt*r
            if air and air[0]-1<=t<=air[1]+1:
                n_=min(7,(air[1]-air[0])/3); q=smooth((t-air[0])/n_)*(1-smooth((t-air[1]+n_)/n_)); a,b=(g@[*hang[H][t],1])[:3],(g@[*tops[K][t],1])[:3]; s2=sole*(1-q)+a*q; u2=(sole+2*up)*(1-q)+b*q-s2; up=u2/np.linalg.norm(u2); sole=s2
            x_=rgt-up*(rgt@up); x_/=np.linalg.norm(x_); m=np.eye(4); m[:3,0],m[:3,1],m[:3,2],m[:3,3]=x_,up,np.cross(x_,up),sole+up; rows.append(m)
        out["Right Leg" if side==1 else "Left Leg"]=rows
    return out
def body(start,keys,end,air=None,root=None,heading=None,turn=.4,alive=1.,steps=None):
    """start = a pose. keys in order. The feet step by themselves when a pose stands somewhere else"""
    X=("RK","LK","RH","LH"); start={"tilt":0.,**start}; moves=[]; prev=start; falls={1:[(start["RF"][0],start["RF"][2],0,0)],-1:[(start["LF"][0],start["LF"][2],0,0)]}
    for m in keys:
        q={**m["pose"]}; gx,gz=m.get("go",(0,0))
        if m.get("go"): q=at(q,gx,gz)
        if "RF" in q:
            v=(q["RF"]-q["LF"])*[1,0,1]; far=np.linalg.norm(v)
            if far>WIDE: q["RF"]=q["RF"]-v*(1-WIDE/far)/2; q["LF"]=q["LF"]+v*(1-WIDE/far)/2
        moves.append({**m,"pose":{k:v for k,v in q.items() if k not in("RF","LF")}})
        if m.get("feet",True) and not m.get("fly"):
            for side,F in((1,"RF"),(-1,"LF")):
                if F not in q: continue
                a=falls[side][-1]; d=np.hypot(q[F][0]-a[0],q[F][2]-a[1])
                if d<.45: continue
                land=int(round(m["at"]+m.get("land",{}).get(F,m.get("plant",0)+(2 if side==(1 if d>0 else -1) else 0)))); dur=int(np.clip(6+2.6*d,7,15)); lift=max(land-dur,a[2]+1); falls[side].append((q[F][0],q[F][2],max(land,lift+4),lift))
    if steps: falls=steps
    tr=flow.tracks(start,moves,end); ex=flow.run(start,moves,end,X); ti=flow.run(start,moves,end,("tilt",))["tilt"]
    if alive:
        old={k:np.array(tr[k],float) for k in("yaw","up","pos","R","L")}; old["yaw"]=old["yaw"].reshape(-1,1); t=np.arange(end+1.); n={k:v.copy() for k,v in old.items()}; on=smooth(t/20)
        n["yaw"][:,0]+=alive*(np.clip(act.carry_on(old["yaw"],.35)[:,0],-9,9)+2.2*np.sin(t*.071+1)*on); n["up"]+=alive*np.clip(act.carry_on(old["up"],.35),-.12,.12)*[1,0,1]; n["pos"]+=alive*np.clip(act.carry_on(old["pos"],.35),-.16,.16); n["pos"][:,1]+=alive*.05*np.sin(t*.118)*on
        was,now=act.torsos(old),act.torsos(n)
        for k,ph in(("R",0.),("L",2.1)): n[k]=np.array([(now[i]@np.linalg.inv(was[i])@[*old[k][i],1])[:3] for i in range(end+1)])+alive*(np.clip(act.carry_on(old[k],.5),-.4,.4)+np.stack([.05*np.sin(t*.083+ph),.08*np.sin(t*.118+ph-.7),.06*np.sin(t*.064+ph)],1)*on[:,None])
        tr.update(n)
    tr={k:np.array(v,float) for k,v in tr.items()}; yaw=tr["yaw"].reshape(-1); k=np.exp(-((np.arange(-6,7)/2.6)**2)); head=np.convolve(np.pad(yaw*turn,6,mode="edge"),k/k.sum(),"valid") if heading is None else np.array(heading,float)
    g9=np.exp(-((np.arange(-9,10)/3.2)**2)); g9/=g9.sum(); even=lambda v:np.convolve(np.pad(v,9,mode="edge"),g9,"valid")
    T0=act.torsos(tr)
    for _ in range(3):                                                                         # the hips go to the legs: forward over the front knee, and down
        T=act.torsos(tr); L=legs(T,head,falls,ex,ex,end,air,T0); sh=np.zeros((end+1,3))
        for i in range(end+1):
            if air and air[0]<=i<=air[1]: continue
            for part,sd in(("Right Leg",1),("Left Leg",-1)):
                q=(np.linalg.inv(T[i])@L[part][i]@[0,1,0,1])[:3]; e=np.sign(q)*np.maximum(np.abs(q)-[.85,.95,.3],0); w=T[i][:3,:3]@e; sh[i]+=w*[.55,.5,.55]
        sh=np.stack([even(sh[:,j]) for j in range(3)],1); sh[:,1]=np.clip(sh[:,1],-.5,.0); tr["pos"]=tr["pos"]+sh
        for k2 in("R","L"): tr[k2]=tr[k2]+sh*.8
    worlds,limbs=zip(*[PL.world({f:np.atleast_1d(v[i]) for f,v in tr.items()}) for i in range(end+1)]); fr=[dict(w) for w in worlds]
    for i,w in enumerate(fr): a=np.radians(float(ti[i][0])); c,s=np.cos(a),np.sin(a); r=np.eye(4); r[:3,:3]=[[c,-s,0],[s,c,0],[0,0,1]]; nk=np.eye(4); nk[1,3]=-.5; w["Head"]=w["Head"]@nk@r@np.linalg.inv(nk)
    for part in("Right Arm","Left Arm"):
        for i,m in enumerate(PL.carry(part,[tips[part] for tips in limbs])): fr[i][part]=m
    for part,rows in legs([w["Torso"] for w in fr],head,falls,ex,ex,end,air,T0).items():
        for i,m in enumerate(rows): fr[i][part]=m
    if root:
        for i in range(end+1):
            g=root(i)
            if g is not None: fr[i]={p:g@m for p,m in fr[i].items()}
    return fr
def film(frames,out="out/move.npz"): np.savez(out,m=np.array([[w[p] for p in NAMES] for w in frames]))
def wall(frames,at_,out="out/w.npz"):
    def still(w): t=np.eye(4); t[0,3],t[2,3]=-w['Torso'][0,3],-w['Torso'][2,3]; return {p:t@m for p,m in w.items()}
    np.savez(out,m=np.array([[still(frames[f])[p] for p in NAMES] for f in at_]),l=np.array([str(f) for f in at_]))
A=np.array; WIDE=2.55
def rest(aim=0,mirror=False):
    """standing loosely, weight on one leg, chest a little turned, arms hanging close: how everybody begins and ends"""
    s=-1 if mirror else 1; q=dict(yaw=14.*s,up=A([-.03*s,1,-.05]),pos=A([.06*s,-.07,0.]),face=A([0.,5.]),tilt=2.*s,RF=A([.52,-3.,.28*s]),LF=A([-.52,-3.,-.28*s])); T=tor(q); g=lambda v:(T@[*v,1])[:3]; i=np.linalg.inv(T); k=lambda v:(i@[*v,1])[:3]
    q.update(R=g((1.5,-1.22,-.42 if s<0 else -.05)),L=g((-1.5,-1.22,-.05 if s<0 else -.42)),RE=A([1.48,.75,0.]),LE=A([-1.48,.75,0.]),RK=k((.52,-1.03,.5*s-.32*(s>0)-.05)),LK=k((-.48,-1.03,-.5*s-.32*(s<0)-.05))); q.update(RH=k(q["RF"]),LH=k(q["LF"])); return q
def hands(q,R=None,L=None,RE=None,LE=None):
    """move the hands, given in the chest's own space"""
    q=dict(q); T=tor(q)
    if R is not None: q["R"]=(T@[*R,1])[:3]
    if L is not None: q["L"]=(T@[*L,1])[:3]
    if RE is not None: q["RE"]=A(RE,float)
    if LE is not None: q["LE"]=A(LE,float)
    return q
def local(q): i=np.linalg.inv(tor(q)); return {k:(i@[*q[k],1])[:3].round(2).tolist() for k in("R","L")}|{k:np.round(q[k],2).tolist() for k in("RE","LE")}
def dummy(moves,end,root=None):
    """the one who is hit"""
    return body(rest(mirror=True),moves,end,root=root)
def edit(q,**k):
    """carry the chest along, then set the rest"""
    t={a:(A(v,float) if not np.isscalar(v) else float(v)) for a,v in k.items() if a in("yaw","up","pos")}; q=carry(q,**t) if t else dict(q)
    for a,v in k.items():
        if a not in t: q[a]=A(v,float) if not np.isscalar(v) else float(v)
    return q
