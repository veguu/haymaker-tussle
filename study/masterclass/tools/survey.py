import os, sys, collections, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
D=__import__("os").path.expanduser(r"~\Downloads")
out=r"out\scripts"; os.makedirs(out,exist_ok=True)
attrn=collections.Counter(); ex={}
for f in sorted(glob.glob(D+r"\*.rbx[ml]")):
    b=os.path.basename(f)
    try: roots,insts=rbx.load(f)
    except Exception as e: print("FAIL",b,repr(e)); continue
    ns=0; loc=collections.Counter()
    for x in insts.values():
        src=x.props.get("Source")
        if src and x.cls in("Script","LocalScript","ModuleScript"):
            p=os.path.join(out,rbx.safe(b)); os.makedirs(p,exist_ok=True)
            fn=os.path.join(p,rbx.safe(x.path().replace("/","."))[-80:]+".%d.luau"%x.ref)
            open(fn,"w",encoding="utf-8").write(src if isinstance(src,str) else src.decode("latin-1")); ns+=1
        for k in x.attrs:
            attrn[(x.cls,k)]+=1; loc[(x.cls,k)]+=1
            ex.setdefault((x.cls,k),str(x.attrs[k])[:100])
    print(b,len(insts),"scripts",ns,"attrs",sum(loc.values()))
for k,v in attrn.most_common(150): print(v,k,ex[k])
