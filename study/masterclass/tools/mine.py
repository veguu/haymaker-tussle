"""Write my seven fighters as clips (out/mine.json) and compare them with the pros.  python tools/mine.py"""
import sys,json,importlib,subprocess; sys.path.insert(0,'tools'); import act
d=json.load(open('out/clips.json'))[0]; out=[]
for m in("cosmo","cross","thunder","tidal","inkrise","dawn","claw"):
    a=importlib.import_module("fx_"+m).actors()[0]; act.check(a,m); r=act.rows(a); n=len(next(iter(r.values())))
    out.append(dict(d,id=m,keys=[dict(t=f/60,poses={p:dict(list(d["keys"][0]["poses"].values())[0],cf=r[p][f]) for p in r}) for f in range(n)]))
json.dump(out,open('out/mine.json','w'))
