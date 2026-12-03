import sys, os, json, collections, gzip
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unbake as U
R=U.R
def sources():
    out=json.load(open("out/clips.json"))
    for fn in ["../toolbox_anims/anims.json.gz"]:
        for d in json.load(gzip.open(fn,"rt",encoding="utf-8")):
            d=dict(d); d["file"]="toolbox"; out.append(d)
    return out
def work(d):
    c=R.Clip(d)
    if not c.r6 or c.length<0.1 or c.length>12: return None
    res={}; 
    for part in R.JOINTS:
        if part in c.parts:
            q,p=U.track(c,part); res[part]=U.segments(q,p)
    tot=good=0
    for s in res.values():
        for a,b,n,g,e in s:
            if g>0: tot+=b-a; good+=(b-a) if b-a>=4 else 0
    return dict(id=c.id,name=c.name,file=d.get("file"),hash=c.hash,length=c.length,segs=res,clean=good/max(1,tot),tot=tot,nkeys=len(c.keys))
if __name__=="__main__":
    src=sources(); seen=set(); todo=[]
    for d in src:
        try: h=R.Clip(d).hash
        except Exception: continue
        if h in seen: continue
        seen.add(h); todo.append(d)
    print(len(src),"->",len(todo))
    with ProcessPoolExecutor(max_workers=10) as ex: out=[r for r in ex.map(work,todo) if r]
    json.dump(out,open("out/unbaked.json","w"))
    out.sort(key=lambda r:-r["clean"])
    for r in out:
        if r["file"]!="toolbox": print("%.2f %-28s %-24s len%.2f moved%d"%(r["clean"],str(r["file"])[:28],r["name"][:24],r["length"],r["tot"]))
    tb=[r for r in out if r["file"]=="toolbox"]; print("toolbox",len(tb),"clean>0.8:",sum(r["clean"]>0.8 for r in tb))
