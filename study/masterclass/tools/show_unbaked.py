import json,sys
R=json.load(open("out/unbaked.json"))
for w in sys.argv[1:]:
    f,n=w.split("|")[:2]; k=int(w.split("|")[2]) if w.count("|")>1 else 0
    m=[r for r in R if f in str(r["file"]) and r["name"]==n]
    if not m: print("none",w); continue
    r=m[min(k,len(m)-1)]
    print("###",r["file"],r["name"],"len",round(r["length"],2),"clean",round(r["clean"],2))
    for p,s in r["segs"].items():
        print("  %-10s"%p," ".join("%d-%d %s%s"%(a,b,e,"(%g)"%round(g) if g else "") for a,b,e,g,_ in s))
