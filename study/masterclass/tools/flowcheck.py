"""Does this clip move like the pros' clips? python tools/flowcheck.py <file.rbxm | clips.json[:id]> ...
Speed is a share of the fastest frame, at frames before and after it (60 fps). 
Limits are the weakest quarter of 114 pro clips, so one miss is normal. Three or more misses = stiff: 15% of pro clips, 83% of our game clips
(measured 2026-12-02). It measures flow only. It is not taste: it also flags the old jab the owner liked."""
import sys, os, json, warnings; warnings.filterwarnings("ignore")
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F, speedcurve as SC, turns as TT, positions as PO
R=F.R
# value, low, high, what it means when it fails
RULES=[("torso speed 4 frames before the hit",.10,9,"no build-up: the body snaps from still"),
 ("torso speed 2 frames after",.10,9,"dead stop: nothing carries through"),
 ("arm still moving 6 frames after",.08,9,"the arms freeze with the body"),
 ("frames the torso takes to turn",6,99,"the turn is a twitch"),
 ("hand path / straight line",1.25,99,"the hand pokes in a straight line"),
 ("parts peaking on the same frame, %",0,80,"everything moves as one block")]
def check(c):
    r=SC.rows(c)
    if not r: return None
    r=r[0]; W=SC.W; arm=np.nanmax([r[k][W+6] for k in("Right Arm","Left Arm") if k in r] or [np.nan])
    t=TT.study(c); tf=np.median([x["torso_frames"] for x in t]) if t else np.nan
    p=PO.study(c); f=F.fingerprint(c); L=[abs(v)<=1 for k,ls in f["lag"].items() for v in ls]
    return [r["Torso"][W-4],r["Torso"][W+2],arm,tf,p["path"] if p else np.nan,100*np.mean(L) if L else np.nan]
def arms(c):
    """Arms that fold wrong: the elbow end leads the fist. A fist thrown back is fine while it hangs low or the arm is straight."""
    bad=[]; n=int(c.length*60)
    for i in range(n+1):
        P=c.pose(i/60); L=np.linalg.inv(P["Torso"])
        for a in("Right Arm","Left Arm"):
            fist,top=(L@P[a]@[0,-1,0,1])[:3],(L@P[a]@[0,1,0,1])[:3]
            if top[2]<fist[2]-.35 and top[2]<-.3 and fist[1]>.3: bad.append((i,a))
    return bad
def clips(a):

    if a.endswith(".rbxm"): yield from F.fromrbxm(a); return
    path,_,cid=a.partition(".json"); 
    for d in json.load(open(path+".json")):
        if not cid or d["id"]==cid[1:]: yield R.Clip(d)
if __name__=="__main__":
    for a in sys.argv[1:]:
        for c in clips(a):
            e=arms(c); v=check(c); print("==",c.name,"%.2fs"%c.length,"" if v else "no strike found")
            if e: print("  ELBOW FIRST: the elbow end leads the fist on %d frames, %d to %d (%s)"%(len(e),e[0][0],e[-1][0],", ".join(sorted({a for _,a in e}))))
            if not v: continue
            for (n,lo,hi,why),x in zip(RULES,v):
                ok=lo<=x<=hi if x==x else None
                print("  %s %-38s %6.2f  (%s)%s"%("ok  " if ok else "?   " if ok is None else "MISS",n,x,"up to %g"%hi if lo==0 else "%g or more"%lo,"" if ok or ok is None else "  <- "+why))
            bad=sum(not lo<=x<=hi for (_,lo,hi,_),x in zip(RULES,v) if x==x); print("  ->","FLOWS" if bad<3 else "STIFF","(%d missed)"%bad)
