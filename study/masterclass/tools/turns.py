"""Do body parts take turns? Around every torso peak: each joint's local speed at the peak vs its own best within +-10 frames,
share of its travel done before / during / after the torso's turn, and when the FIST (world) peaks."""
import sys, os, collections, glob, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F, unbake_all as A
R=F.R
def tips(c,fps=60):
    n=int(round(c.length*fps))+1; P=[c.pose(min(i/fps,c.length)) for i in range(n)]
    return {k:np.array([(p[k]@t)[:3] for p in P]) for k,t in R.TIP.items()}, np.array([p["Torso"][:3,3] for p in P]), P
def study(c):
    sp={p:F.smooth(v) for p,v in F.speeds(c).items()}
    if "Torso" not in sp or len(sp["Torso"])<12: return []
    T=sp["Torso"]; pk=[i for i in range(1,len(T)-1) if T[i]>=T[i-1] and T[i]>T[i+1] and T[i]>max(6,0.4*T.max())]
    act=[]
    for i in pk:
        if not act or i-act[-1]>10: act.append(i)
        elif T[i]>T[act[-1]]: act[-1]=i
    tp,root,_=tips(c); out=[]
    for i in act:
        # torso turn window: where it is above 25% of this peak
        a=i
        while a>0 and T[a-1]>0.25*T[i]: a-=1
        b=i
        while b+1<len(T) and T[b+1]>0.25*T[i]: b+=1
        row={"torso_frames":b-a+1,"torso_deg":float(T[a:b+1].sum())}
        for p in F.PARTS[1:]:
            if p not in sp: continue
            v=sp[p]; lo,hi=max(0,i-10),min(len(v),i+11); w=v[lo:hi]
            if w.max()<5: continue
            tot=v[lo:hi].sum()
            row[p]=dict(at=float(v[i]/w.max()),during=float(v[a:b+1].sum()/tot),before=float(v[lo:a].sum()/tot),after=float(v[b+1:hi].sum()/tot),peak=lo+int(np.argmax(w))-i)
        # fastest fist in world
        best=None
        for k,x in tp.items():
            s=F.smooth(np.linalg.norm(np.diff(x,axis=0),axis=1)); lo,hi=max(0,i-10),min(len(s),i+11)
            if best is None or s[lo:hi].max()>best[0]: best=(float(s[lo:hi].max()),k,lo+int(np.argmax(s[lo:hi]))-i)
        row["tip"]=best; 
        r=np.linalg.norm(np.diff(root,axis=0),axis=1); row["rootmove"]=float(r[max(0,i-10):i+11].sum())
        out.append(row)
    return out
def rep(t,rows):
    print("==",t,len(rows),"torso turn frames",np.percentile([r["torso_frames"] for r in rows],[25,50,75]),"deg",np.percentile([r["torso_deg"] for r in rows],[25,50,75]).round(0),"root slide studs",np.percentile([r["rootmove"] for r in rows],[25,50,75]).round(2))
    for p in F.PARTS[1:]:
        g=[r[p] for r in rows if p in r]
        if g: print("   %-10s n%-4d speed at torso peak %.2f of own best | travel before/during/after %.0f/%.0f/%.0f%% | peak lag IQR %s"%(p,len(g),np.median([x["at"] for x in g]),*[100*np.mean([x[k] for x in g]) for k in("before","during","after")],np.percentile([x["peak"] for x in g],[25,50,75])))
    print("   fastest hand/foot (world) peaks after torso by",np.percentile([r["tip"][2] for r in rows],[10,25,50,75,90]),"speed studs/frame",np.percentile([r["tip"][0] for r in rows],[25,50,75]).round(2))
if __name__=="__main__":
    clean={r["hash"]:r["clean"] for r in json.load(open("out/unbaked.json"))}; seen=set(); G=collections.defaultdict(list)
    for d in A.sources():
        c=R.Clip(d)
        if c.hash in seen or not c.r6 or c.length<0.25 or c.length>12: continue
        seen.add(c.hash); g="toolbox" if d.get("file")=="toolbox" else "free-curve" if clean.get(c.hash,1)<0.6 else "keyed"
        G[g]+=study(c)
    for k,v in G.items(): rep(k,v)
    o=[]
    for f in glob.glob("../../animations/export/*.rbxm"):
        for c in F.fromrbxm(f):
            if c.r6 and c.length>=0.25: o+=study(c)
    rep("OURS",o)
