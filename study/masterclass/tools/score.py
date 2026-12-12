"""Print an effect as a score: every layer in time order with its real curves.
python score.py <file> [path filter]  (env DEDUP=1 default)"""
import os, sys, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx, curves
D=__import__("os").path.expanduser(r"~\Downloads")
def n(v,d=2):
    s="%.*f"%(d,v); s=s.rstrip("0").rstrip(".") if "." in s else s; return "0" if s in("-0","") else s
def rng(v): return n(v[0]) if abs(v[0]-v[1])<1e-4 else n(v[0])+"~"+n(v[1])
def sv(s,t):
    for a,b in zip(s,s[1:]):
        if a[0]<=t<=b[0]: return a[1]+(b[1]-a[1])*((t-a[0])/(b[0]-a[0]) if b[0]>a[0] else 1)
    return s[-1][1]
def reach(s,frac):
    """time at which the curve has covered frac of the way from first value to its extreme"""
    v0=s[0][1]; ext=max(s,key=lambda k:abs(k[1]-v0)); d=ext[1]-v0
    if abs(d)<1e-3: return None
    for k in range(501):
        t=k/500
        if (sv(s,t)-v0)/d>=frac: return t
def seq(s):
    v=[k[1] for k in s]
    if max(v)-min(v)<0.01*max(1e-6,max(abs(a) for a in v)) or max(v)-min(v)<0.004: return n(v[0])
    v0,v1=s[0][1],s[-1][1]; i=max(range(len(s)),key=lambda k:abs(s[k][1]-v0)); e=s[i]
    out="%s>%s"%(n(v0),n(e[1]))
    if abs(e[1]-v1)>0.03*abs(e[1]-v0): out+="@%d%%>%s"%(round(e[0]*100),n(v1))
    a,b=reach(s,.5),reach(s,.9)
    out+="[%s/%s]"%tuple("-" if q is None else round(q*100) for q in (a,b))
    return out
def col(s):
    h=[]
    for k in s:
        c="%02x%02x%02x"%tuple(max(0,min(255,round(x*255))) for x in k[1:4])
        if not h or h[-1]!=c: h.append(c)
    if len(h)>4: h=[h[0],h[len(h)//3],h[2*len(h)//3],h[-1]]
    return ">".join(h)
ORI=["FacingCam","FacingCamWorldUp","VelPar","VelPerp"]
DIRN=["Right","Top","Back","Left","Bottom","Front"]
SHAPE=["Box","Sphere","Cyl","Disc"]
IO=["Out","In","InOut"]
def nid(v): 
    import re
    if not v: return "-"
    if isinstance(v,bytes): v=v.decode("latin-1")
    m=re.findall(r"\d{6,}",v); return m[-1] if m else v[-20:]
def emitter(x):
    p=x.props; a=x.attrs
    L=[]
    cnt=a.get("EmitCount"); dl=a.get("EmitDelay",0) or 0; du=a.get("EmitDuration",0) or 0
    L.append("n%s"%(n(cnt) if cnt is not None else "?")+(" for%ss@%s/s"%(n(du),n(p["Rate"],0)) if du else ""))
    L.append("life%s"%rng(p["Lifetime"]))
    L.append("size %s"%seq(p["Size"]))
    env=max((k[2] for k in p["Size"]),default=0)
    if env>0.05: L[-1]+="±%s"%n(env)
    L.append("tr %s"%seq(p["Transparency"]))
    sq=seq(p.get("Squash",[(0,0,0)]))
    if sq!="0": L.append("squash %s"%sq)
    if p["Speed"]!=(0,0) and max(map(abs,p["Speed"]))>0.02: L.append("spd%s dir%s spread%s,%s"%(rng(p["Speed"]),DIRN[p["EmissionDirection"]],n(p["SpreadAngle"][0],0),n(p["SpreadAngle"][1],0)))
    if p["Drag"]: L.append("drag%s"%n(p["Drag"]))
    ac=p["Acceleration"]
    if any(abs(c)>0.01 for c in ac): L.append("acc(%s)"%",".join(n(c,1) for c in ac))
    if p["Rotation"]!=(0,0): L.append("rot%s"%rng(p["Rotation"]))
    if p["RotSpeed"]!=(0,0): L.append("spin%s"%rng(p["RotSpeed"]))
    L.append(ORI[p["Orientation"]] if p["Orientation"]<4 else str(p["Orientation"]))
    if p["LockedToPart"]: L.append("locked")
    L.append("B%s LE%s LI%s"%(n(p["Brightness"]),n(p["LightEmission"]),n(p["LightInfluence"])))
    if p["ZOffset"]: L.append("z%s"%n(p["ZOffset"]))
    if p.get("TimeScale",1)!=1: L.append("ts%s"%n(p["TimeScale"]))
    fx,fy=p.get("FlipbookSizeX",1) or 1,p.get("FlipbookSizeY",1) or 1
    if p.get("FlipbookLayout",0): L.append("flip%s mode%s fr%s%s"%({1:"2x2",2:"4x4",3:"8x8"}.get(p["FlipbookLayout"],"%sx%s"%(fx,fy)),["Loop","OneShot","PingPong","Random"][p["FlipbookMode"]],rng(p["FlipbookFramerate"])," rndstart" if p["FlipbookStartRandom"] else ""))
    if x.parent.cls!="Attachment": L.append("shape%s%s%s"%(SHAPE[p["Shape"]],IO[p["ShapeInOut"]],"Surf" if p["ShapeStyle"] else ""))
    L.append("#%s"%col(p["Color"]))
    L.append("tex%s"%nid(p.get("TextureContent") or p.get("Texture")))
    return dl," ".join(L)
def effdelay(x):
    d=0; y=x
    return d
def cfrel(x):
    """position of attachment in its part"""
    c=x.props.get("CFrame"); return "(%s)"%",".join(n(v,1) for v in c[:3]) if c else ""
def main():
    f=sys.argv[1]; flt=sys.argv[2] if len(sys.argv)>2 else ""
    r,i=rbx.load(os.path.join(D,f))
    groups=collections.OrderedDict(); seen=collections.Counter()
    for root in r:
        for x in root.walk():
            if flt and flt not in x.path(): continue
            line=None
            if x.cls=="ParticleEmitter":
                dl,t=emitter(x); line=(dl,"  P %-20s %s"%(str(x.name)[:20],t))
            elif x.cls=="Beam":
                p=x.props;a=x.attrs
                t="w %s>%s tr %s seg%s curve%s,%s texlen%s spd%s B%s LE%s z%s #%s tex%s"%(n(p["Width0"]),n(p["Width1"]),seq(p["Transparency"]),p["Segments"],n(p["CurveSize0"]),n(p["CurveSize1"]),n(p["TextureLength"]),n(p["TextureSpeed"]),n(p["Brightness"]),n(p["LightEmission"]),n(p["ZOffset"]),col(p["Color"]),nid(p.get("TextureContent") or p.get("Texture")))
                at={k:(n(v) if isinstance(v,float) else v) for k,v in a.items() if not k.endswith("Curve") and k!="PestoId"}
                cv={k:[[round(q,2) for q in nd] for nd in curves.nodes(v)][0] for k,v in a.items() if k.endswith("Curve") and not curves.is_default(curves.nodes(v))}
                line=(a.get("EmitDelay",0) or 0,"  B %-20s %s %s %s"%(str(x.name)[:20],t,at,cv))
            elif x.cls=="Trail":
                p=x.props; line=(0,"  T %-20s life%s tr %s width %s B%s LE%s minlen%s #%s tex%s"%(str(x.name)[:20],n(p["Lifetime"]),seq(p["Transparency"]),seq(p["WidthScale"]),n(p["Brightness"]),n(p["LightEmission"]),n(p["MinLength"]),col(p["Color"]),nid(p.get("TextureContent") or p.get("Texture"))))
            elif x.cls=="Model" and x.find("Start") and x.find("End"):
                s,e=x.find("Start"),x.find("End"); ps,pe=s.props,e.props; a=x.attrs
                sz=lambda p:"x".join(n(c,1) for c in (p.get("size") or p.get("Size") or (0,0,0)))
                import itertools
                def rel(c1,c2):
                    R1=[c1[3:6],c1[6:9],c1[9:12]];R2=[c2[3:6],c2[6:9],c2[9:12]]
                    d=[c2[k]-c1[k] for k in range(3)]
                    loc=[sum(R1[k][j]*d[k] for k in range(3)) for j in range(3)]
                    tr=sum(R1[k][j]*R2[k][j] for k in range(3) for j in range(3))
                    return "move(%s) turn%sdeg"%(",".join(n(v,1) for v in loc),n(math.degrees(math.acos(max(-1,min(1,(tr-1)/2)))),0))
                at={k:(n(v) if isinstance(v,float) else v) for k,v in a.items() if not k.endswith("Curve") and v not in (0,0.0,False,1.0,("V3",0.0,0.0,0.0),(0.0,0.0))}
                cv={k:[[round(q,2) for q in nd] for nd in curves.nodes(v)][0] for k,v in a.items() if k.endswith("Curve") and not curves.is_default(curves.nodes(v))}
                c=ps.get("Color3uint8") or (0,0,0)
                extra=[k.cls+":"+str(k.name)+("{"+",".join("%s=%s"%(q,n(w) if isinstance(w,float) else w) for q,w in k.attrs.items() if "Curve" not in q and "Flipbook" not in q)+"}" if k.attrs else "") for k in s.children if k.cls in("SpecialMesh","Decal","Highlight","Texture")][:3]
                sm=[k for k in s.children if k.cls=="SpecialMesh"]; em=[k for k in e.children if k.cls=="SpecialMesh"]
                if sm and em: extra.append("meshscale %s>%s"%(tuple(round(q,1) for q in sm[0].props["Scale"]),tuple(round(q,1) for q in em[0].props["Scale"])))
                line=(a.get("EmitDelay",0) or 0,"  M %-20s %s > %s %s tr%s>%s mat%s #%s %s %s mesh%s %s"%(str(x.name)[:20],sz(ps),sz(pe),rel(ps["CFrame"],pe["CFrame"]),n(ps["Transparency"]),n(pe["Transparency"]),ps.get("Material"),"%02x%02x%02x"%tuple(round(q*255) for q in c),at,cv,nid(ps.get("MeshContent") or ps.get("MeshId") or (sm and sm[0].props.get("MeshId"))),extra))
            elif x.cls=="PointLight":
                p=x.props; line=(0,"  L %s B%s range%s #%s"%(x.name,n(p["Brightness"]),n(p["Range"]),col([(0,)+tuple(p["Color"])]))) 
            if line:
                g=x.parent.path(); 
                if line[1] in seen and os.environ.get("DEDUP","1")=="1": seen[line[1]]+=1; continue
                seen[line[1]]+=1
                groups.setdefault(g,[x.parent,[]])[1].append(line)
    for g,(par,ls) in groups.items():
        a={k:(round(v,2) if isinstance(v,float) else v) for k,v in par.attrs.items() if not isinstance(v,(bytes,list)) and "Curve" not in k}
        psz=par.props.get("size"); 
        print("==",g[-90:],cfrel(par) if par.cls=="Attachment" else ("size"+"x".join(n(c,1) for c in psz) if psz else ""),a or "")
        for dl,t in sorted(ls,key=lambda k:k[0]):
            m=seen[t]
            print("%5s"%n(dl),t,("x%d"%m if m>1 else ""))
main()
