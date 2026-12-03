"""One effect as a table of layers with their drawing ids, sizes after half and nine tenths of their life, and colours.
   layers.py <file> <Service/Path/To/Effect>   (tool for writing a practice piece: everything fx.E needs, one line per layer)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
ORI=["FC","UP","PAR","PERP"]; DIR=["Right","Top","Back","Left","Bottom","Front"]
g=lambda v:("%g"%round(v,2))
def rng(p): return g(p[0]) if p[0]==p[1] else g(p[0])+"~"+g(p[1])
def seq(s):
    v=[k[1] for k in s]; a,b=v[0],v[-1]
    if max(v)-min(v)<.02: return g(a)
    hit=lambda q:next((k[0] for k in s if abs(k[1]-a)>=q*abs(b-a)),1)
    top=max(v,key=abs)
    if abs(top)>max(abs(a),abs(b))*1.15: t=next(k[0] for k in s if k[1]==top); return "%s^%s@%.2f>%s"%(g(a),g(top),t,g(b))
    return "%s>%s[%.2f/%.2f]"%(g(a),g(b),hit(.5),hit(.9))
def col(c):
    o=[]
    for k in c:
        h="%02x%02x%02x"%tuple(min(255,max(0,round(x*255))) for x in k[1:4])
        if not o or o[-1]!=h: o.append(h)
    if len(o)>5: o=[o[0],o[len(o)//3],o[2*len(o)//3],o[-1]]
    return ">".join(o)
def line(x):
    p=x.props; a=rbx.attrs(p["AttributesSerialize"]) if p.get("AttributesSerialize") else {}; f=p["FlipbookLayout"]
    fl={0:"",1:"2",2:"4",3:"8",4:"%sx%s"%(p.get("FlipbookSizeX"),p.get("FlipbookSizeY"))}[f]; fl="" if fl=="1x1" else fl
    e=max(k[2] for k in p["Size"]); sp=p["SpreadAngle"]; ac=p["Acceleration"]
    o=["%-14s"%x.name[:14],p["Texture"].split("/")[-1].split("=")[-1],"L"+rng(p["Lifetime"]),"S"+seq(p["Size"])+("±"+g(e) if e else ""),"c:"+col(p["Color"]),"B"+g(p["Brightness"])]
    def add(c,s):
        if c: o.append(s)
    add(p["LightEmission"],"LE"+g(p["LightEmission"])); add(p["LightInfluence"],"LI"+g(p["LightInfluence"])); t=seq(p["Transparency"]); add(t!="0","t:"+t); s=seq(p["Squash"]); add(s!="0","sq:"+s)
    add(any(p["Speed"]),"v"+rng(p["Speed"])+DIR[p["EmissionDirection"]][:2]); add(any(sp),"sp%s,%s"%(g(sp[0]),g(sp[1]))); add(p["Drag"],"d"+g(p["Drag"])); add(any(ac),"a%s,%s,%s"%tuple(map(g,ac)))
    add(any(p["Rotation"]),"r"+rng(p["Rotation"])); add(any(p["RotSpeed"]),"w"+rng(p["RotSpeed"])); add(p["Orientation"],ORI[p["Orientation"]]); add(p["ZOffset"],"z"+g(p["ZOffset"])); add(fl,"fl"+fl); add(p["LockedToPart"],"lock")
    n=a.get("EmitCount",1); add(n!=1,"n"+g(n)); add(a.get("EmitDelay"),"at"+g(a.get("EmitDelay",0))); add(a.get("EmitDuration"),"for%s@%s"%(g(a.get("EmitDuration",0)),g(p["Rate"])))
    return " ".join(o)
def show(x,d=""):
    for k in x.children:
        if k.cls=="ParticleEmitter": print("  "+line(k))
    for k in x.children:
        if k.cls in("Attachment","Part","Folder","Model"):
            if any(q.cls=="ParticleEmitter" for q in k.walk()): print("#",d+k.name,[round(v,1) for v in k.props["CFrame"][:3]] if "CFrame" in k.props else "",[round(v,1) for v in k.props["size"]] if "size" in k.props else ""); show(k,d+k.name+"/")
if __name__=="__main__":
    rs=rbx.load(os.path.expanduser("~/Downloads/"+sys.argv[1]))[0]
    for path in sys.argv[2:]:
        q=path.split("/"); x=next(r for r in rs if r.cls==q[0])
        for n in q[1:]: x=x.find(n)
        print("=====",path,[round(v,1) for v in x.props["size"]] if "size" in x.props else ""); show(x)
