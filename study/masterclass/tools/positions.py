import sys, os, collections, glob, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F, unbake_all as A, turns as TT
R=F.R
def eul(m): # yaw (about up), pitch (forward lean +), roll of the torso/head in world
    f=-m[:3,2]; u=m[:3,1]; yaw=np.degrees(np.arctan2(-f[0],-f[2])); return yaw
def study(c):
    tp,root,P=TT.tips(c); sp=F.speeds(c); T=F.smooth(sp["Torso"]) if "Torso" in sp else None
    if T is None or len(T)<14 or T.max()<8: return None
    i=int(np.argmax(T)); n=len(P)
    k=max(tp,key=lambda k:np.linalg.norm(np.diff(tp[k],axis=0),axis=1)[max(0,i-5):i+6].max())
    f=np.linalg.norm(np.diff(tp[k],axis=0),axis=1)
    # contact: first frame after peak where hand speed < 35% of peak; coil: last frame before peak where torso speed < 20%
    c1=i
    while c1+1<n-1 and f[min(c1,len(f)-1)]>0.35*f[max(0,i-3):i+4].max(): c1+=1
    c0=i
    while c0>0 and T[c0]>0.2*T[i]: c0-=1
    r={}
    up=lambda m:m[:3,1]
    def lean(m): return np.degrees(np.arccos(np.clip(m[1,1],-1,1)))
    yaw=np.degrees(np.unwrap([np.arctan2(p["Torso"][0,2],p["Torso"][2,2]) for p in P])); hy=np.degrees(np.unwrap([np.arctan2(p["Head"][0,2],p["Head"][2,2]) for p in P]))
    r.update(frames=c1-c0,yaw=abs(yaw[c1]-yaw[c0]),headyaw=abs(hy[c1]-hy[c0]),coilyaw=yaw[c0],hityaw=yaw[c1],lean0=lean(P[c0]["Torso"]),lean1=lean(P[c1]["Torso"]),headlean1=lean(P[c1]["Head"]),
      fwd=-(root[c1]-root[c0])[2],dy=(root[c1]-root[c0])[1],side=abs((root[c1]-root[c0])[0]),y0=root[c0][1],y1=root[c1][1],ymin=root[:,1].min(),ymax=root[:,1].max(),
      limb=k,reach=-(tp[k][c1]-root[c1])[2],reachside=abs((tp[k][c1]-root[c1])[0]),height=(tp[k][c1]-root[c1])[1],travel=f[c0:c1].sum(),path=f[c0:c1].sum()/max(.01,np.linalg.norm(tp[k][c1]-tp[k][c0])))
    for p in F.PARTS:
        if p in c.parts:
            q,pos=F.U.track(c,p); L=np.linalg.norm(pos,axis=1); r["off_"+p]=L.max(); r["offhit_"+p]=L[c1]; r["offspd_"+p]=np.linalg.norm(np.diff(pos,axis=0),axis=1).max()
    # feet: do planted feet slide?
    for leg in("Right Leg","Left Leg"):
        s=np.linalg.norm(np.diff(tp[leg],axis=0),axis=1); r["foot_"+leg]=s[c0:c1].sum(); r["footy_"+leg]=tp[leg][c1][1]+3
    return r
def rep(t,G):
    q=lambda k,s=1:"/".join("%.*f"%(s,x) for x in np.percentile([g[k] for g in G if k in g],[25,50,75]))
    print("==",t,len(G),"coil->hit frames",q("frames",0))
    print("   torso yaw turned",q("yaw",0),"| head yaw turned",q("headyaw",0),"| torso lean coil",q("lean0",0),"hit",q("lean1",0),"| head tilt at hit",q("headlean1",0))
    print("   hips: forward",q("fwd"),"up/down",q("dy"),"side",q("side"),"| height at coil",q("y0"),"hit",q("y1"),"lowest",q("ymin"),"highest",q("ymax"))
    print("   striking limb:",collections.Counter(g["limb"] for g in G).most_common(4),"reach",q("reach"),"side",q("reachside"),"height",q("height"),"path travelled",q("travel"),"curve ratio",q("path",2))
    for p in F.PARTS[1:]: print("   joint slide %-10s max %s  at hit %s  fastest/frame %s"%(p,q("off_"+p,2),q("offhit_"+p,2),q("offspd_"+p,2)))
    print("   feet travel during strike R",q("foot_Right Leg"),"L",q("foot_Left Leg"),"height off floor at hit R",q("footy_Right Leg"),"L",q("footy_Left Leg"))
if __name__=="__main__":
    clean={r["hash"]:r["clean"] for r in json.load(open("out/unbaked.json"))}; seen=set(); G=collections.defaultdict(list)
    for d in A.sources():
        c=R.Clip(d)
        if c.hash in seen or not c.r6 or c.length<0.3 or c.length>12: continue
        seen.add(c.hash); g="toolbox" if d.get("file")=="toolbox" else "downloaded files"
        x=study(c)
        if x: G[g].append(x)
    for k,v in G.items(): rep(k,v)
    o=[x for f in glob.glob("../../animations/export/*.rbxm") for c in F.fromrbxm(f) if c.r6 and c.length>=0.3 for x in [study(c)] if x]
    rep("OURS",o)
