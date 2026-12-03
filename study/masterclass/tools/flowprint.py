"""Flow fingerprint: how joints start, peak and stop relative to each other, how much never stops, curvature of paths."""
import json, os, sys, math, collections, gzip, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unbake as U, unbake_all as A, rbx
R=U.R
PARTS=["Torso","Head","Right Arm","Left Arm","Right Leg","Left Leg"]
def speeds(c,fps=60):
    out={}
    for p in PARTS:
        if p not in c.parts: continue
        q,pos=U.track(c,p,fps)
        d=np.abs((q[1:]*q[:-1]).sum(1)).clip(0,1); out[p]=2*np.degrees(np.arccos(d))  # deg/frame
    return out
def smooth(v): 
    k=np.array([.25,.5,.25]); return np.convolve(np.pad(v,1,mode="edge"),k,"valid") if len(v)>2 else v
def fingerprint(c):
    sp=speeds(c)
    if "Torso" not in sp or len(sp["Torso"])<8: return None
    T=smooth(sp["Torso"])
    # actions: torso peaks above 5 deg/frame and 35% of the max
    pk=[i for i in range(1,len(T)-1) if T[i]>=T[i-1] and T[i]>T[i+1] and T[i]>max(5,0.35*T.max())]
    act=[]
    for i in pk:
        if not act or i-act[-1]>8: act.append(i)
        elif T[i]>T[act[-1]]: act[-1]=i
    lag=collections.defaultdict(list)
    for i in act:
        for p,v in sp.items():
            if p=="Torso": continue
            v=smooth(v); a,b=max(0,i-8),min(len(v),i+9); w=v[a:b]
            if w.max()<4: continue
            lag[p].append(a+int(np.argmax(w))-i)
    # stop layers: share of active clip where each joint is near-still, and where ALL joints are near still together
    still={p:smooth(v)<0.6 for p,v in sp.items()}
    allstill=np.all(np.array(list(still.values())),0)
    # simultaneous direction changes: how many joints have a speed minimum in the same frame (+-1)
    mins=np.zeros(len(T)); n=0
    for p,v in sp.items():
        v=smooth(v); 
        if v.max()<3: continue
        n+=1
        for i in range(1,len(v)-1):
            if v[i]<=v[i-1] and v[i]<v[i+1] and v[i]<0.35*v.max(): mins[max(0,i-1):i+2]+=1
    sync=(mins.max()/n) if n else 0
    peaky=T.max()/max(1e-6,np.median(T[T>0.3])) if (T>0.3).any() else 0
    # jerk-ish: biggest frame-to-frame change of speed relative to peak (strike hardness)
    hard=np.abs(np.diff(sp["Torso"])).max()/max(1e-6,sp["Torso"].max())
    return dict(len=c.length,lag=lag,still=float(np.mean(list(still.values()))),allstill=float(allstill.mean()),sync=float(sync),peaky=float(peaky),hard=float(hard),top=float(sp["Torso"].max()))
def fromrbxm(f):
    r,i=rbx.load(f)
    for x in i.values():
        if x.cls!="KeyframeSequence": continue
        keys=[]
        for k in x.children:
            if k.cls!="Keyframe": continue
            keys.append({"t":k.props["Time"],"poses":{str(p.name):{"cf":list(p.props["CFrame"]),"style":["Linear","Constant","Elastic","Cubic","Bounce","CubicV2"][p.props.get("EasingStyle",0)],"dir":["In","Out","InOut"][p.props.get("EasingDirection",0)]} for p in k.walk() if p.cls=="Pose" and p.props.get("Weight",1)>0}})
        keys.sort(key=lambda k:k["t"])
        yield R.Clip({"id":os.path.basename(f),"name":os.path.basename(f)[:-5],"keys":keys})
def report(title,F):
    q=lambda v:" ".join("%.2f"%x for x in np.percentile(v,[25,50,75]))
    print("==",title,len(F))
    for k in("top","still","allstill","sync","hard"): print("   %-9s"%k,q([f[k] for f in F]))
    for p in PARTS[1:]:
        L=[l for f in F for l in f["lag"].get(p,[])]
        if L: print("   lag %-10s n%-4d med %+.1f mean %+.2f spread(IQR) %s  same-frame%% %.0f"%(p,len(L),np.median(L),np.mean(L),np.percentile(L,[25,75]),100*np.mean([abs(x)<=1 for x in L])))
if __name__=="__main__":
    seen=set(); G=collections.defaultdict(list)
    clean={r["hash"]:r["clean"] for r in json.load(open("out/unbaked.json"))}
    for d in A.sources():
        c=R.Clip(d)
        if c.hash in seen or not c.r6 or c.length<0.25 or c.length>12: continue
        seen.add(c.hash); f=fingerprint(c)
        if not f or f["top"]<6: continue
        f["name"]=c.name
        g="toolbox" if d.get("file")=="toolbox" else "free-curve" if clean.get(c.hash,1)<0.6 else "keyed"
        G[g].append(f)
    for k,v in G.items(): report(k,v)
    ours=[]
    for f in glob.glob("../../animations/export/*.rbxm"):
        for c in fromrbxm(f):
            if c.length<0.25 or not c.r6: continue
            x=fingerprint(c)
            if x and x["top"]>=6: x["name"]=c.name; ours.append(x)
    report("OUR GAME CLIPS",ours)
    print("free-curve:",[f["name"] for f in G["free-curve"]])
