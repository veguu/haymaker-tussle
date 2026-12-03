"""Across all clean clips: what surrounds each strike, per joint. Uses recovered keys."""
import json, os, sys, math, collections, gzip
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unbake as U, unbake_all as A
R=U.R
src={}
for d in A.sources():
    try: src.setdefault(R.Clip(d).hash,d)
    except Exception: pass
un=[r for r in json.load(open("out/unbaked.json")) if r["clean"]>=0.8 and r["length"]<4]
def axis(q,a,b):
    qa,qb=q[a],q[b]; 
    if np.dot(qa,qb)<0: qb=-qb
    w=qb[0]*qa[0]+qb[1:]@qa[1:]; v=-qb[0]*qa[1:]+qa[0]*qb[1:]-np.cross(qb[1:],qa[1:])
    n=np.linalg.norm(v); return v/n if n>1e-6 else v
rows=[]; ez=collections.defaultdict(collections.Counter)
for r in un:
    c=R.Clip(src[r["hash"]])
    for p,s in r["segs"].items():
        mv=[x for x in s]
        if not mv: continue
        rate=[x[3]/(x[1]-x[0]) for x in mv]
        i=int(np.argmax(rate))
        if rate[i]<9 or mv[i][3]<35: continue   # a real strike: 9+ deg/frame
        q,_=U.track(c,p)
        # merge contiguous fast segments = the strike
        a=i
        while a>0 and rate[a-1]>0.45*rate[i] : a-=1
        b=i
        while b+1<len(mv) and rate[b+1]>0.45*rate[i]: b+=1
        S=sum(x[3] for x in mv[a:b+1]); f=mv[b][1]-mv[a][0]
        ax=axis(q,mv[b][0],mv[b][1])
        after=[]
        for x in mv[b+1:b+5]:
            d=float(np.dot(axis(q,x[0],x[1]),ax)) if x[3]>0.5 else 0
            after.append((x[1]-x[0],x[3]/S,x[2],d))
        before=[]
        ax0=axis(q,mv[a][0],mv[a][1])
        for x in mv[max(0,a-3):a][::-1]:
            d=float(np.dot(axis(q,x[0],x[1]),ax0)) if x[3]>0.5 else 0
            before.append((x[1]-x[0],x[3]/S,x[2],d))
        rows.append(dict(name=r["name"],part=p,frames=f,deg=S,nseg=b-a+1,after=after,before=before,start=mv[a][0]))
        for x in mv[a:b+1]: ez["strike"][x[2]]+=1
        for k,x in enumerate(after[:2]): ez["after%d"%(k+1)][x[2]]+=1
        for k,x in enumerate(before[:1]): ez["before"][x[2]]+=1
print("strikes",len(rows),"clips",len(un))
q=lambda v:tuple(round(float(x),2) for x in np.percentile(v,[25,50,75])) if len(v) else None
for p in ["Torso","Head","Right Arm","Left Arm","Right Leg","Left Leg"]:
    g=[r for r in rows if r["part"]==p]
    if not g: continue
    print(p,len(g),"frames",q([r["frames"] for r in g]),"deg",q([r["deg"] for r in g]))
    for k in (0,1,2):
        a=[r["after"][k] for r in g if len(r["after"])>k]
        if a: print("   after%d frames"%(k+1),q([x[0] for x in a]),"share",q([x[1] for x in a]),"same-dir%% %.0f"%(100*np.mean([x[3]>0.3 for x in a])),"back%% %.0f"%(100*np.mean([x[3]<-0.3 for x in a])),"still%% %.0f"%(100*np.mean([x[1]<0.02 for x in a])))
    a=[r["before"][0] for r in g if r["before"]]
    if a: print("   before frames",q([x[0] for x in a]),"share",q([x[1] for x in a]),"opposite%% %.0f"%(100*np.mean([x[3]<-0.3 for x in a])),"same%% %.0f"%(100*np.mean([x[3]>0.3 for x in a])))
for k,v in ez.items(): print(k,v.most_common(8))
