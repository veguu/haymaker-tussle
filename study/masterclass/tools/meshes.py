"""every mesh in the owner's downloads: file, name, mesh id, size, material, texture, and what hangs on it.  python tools/meshes.py [word]"""
import sys, os, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
word=(sys.argv[1] if len(sys.argv)>1 else "").lower(); D=os.path.expanduser("~/Downloads/")
for f in sorted(glob.glob(D+"*.rbx[lm]")):
    try: roots=rbx.load(f)[0]
    except Exception as e: print("??",os.path.basename(f),str(e)[:50]); continue
    seen=collections.OrderedDict()
    for r in roots:
        stack=[(r,"")]
        while stack:
            n,path=stack.pop()
            for c in n.children: stack.append((c,path+"/"+str(n.name)))
            g=lambda k: str(n.props.get(k,"") or "")
            m=g("MeshId") or g("MeshID") or g("MeshContent") or g("FileMesh")
            if n.cls in("MeshPart","SpecialMesh","FileMesh") and m:
                kids=collections.Counter(c.cls for c in n.children); key=(m,n.name)
                seen.setdefault(key,[0,n.cls,n.props.get("Size") or n.props.get("size") or n.props.get("Scale"),n.props.get("Material"),(g("TextureID") or g("TextureId"))[-24:],dict(kids),path[-60:]])[0]+=1
    rows=[(k,v) for k,v in seen.items() if word in (k[1]+v[6]).lower()]
    if rows:
        print("==",os.path.basename(f),len(rows))
        for (m,nm),v in rows[:40]: print("  %-22s %s x%d %s size %s mat %s tex %s kids %s | %s"%(str(nm)[:22],m[-22:],v[0],v[1],None if v[2] is None else tuple(round(float(a),1) for a in (v[2] if hasattr(v[2],'__iter__') else [v[2]])),v[3],v[4],v[5],v[6]))
