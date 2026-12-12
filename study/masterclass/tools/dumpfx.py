"""every emitter, beam and solid piece of an effect in a downloaded file, as data: where it sits, when it fires, what it draws.
   python tools/dumpfx.py <file> <model> [<model> ...] [--root <model with a HumanoidRootPart>]"""
import sys, os, struct, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rbx
def attrs(n):
    raw=n.props.get("AttributesSerialize",b""); raw=raw if isinstance(raw,(bytes,bytearray)) else raw.encode("latin1") if isinstance(raw,str) else b""
    out={}
    try:
        k,=struct.unpack_from("<I",raw,0); i=4
        for _ in range(k):
            l,=struct.unpack_from("<I",raw,i); i+=4; name=raw[i:i+l].decode("utf-8","replace"); i+=l; t=raw[i]; i+=1
            if t==2: l2,=struct.unpack_from("<I",raw,i); i+=4; out[name]="str%d"%l2; i+=l2
            elif t==3: out[name]=bool(raw[i]); i+=1
            elif t==5: out[name]=round(struct.unpack_from("<f",raw,i)[0],3); i+=4
            elif t==6: out[name]=round(struct.unpack_from("<d",raw,i)[0],3); i+=8
            elif t==0x1B: out[name]=tuple(round(v,2) for v in struct.unpack_from("<ff",raw,i)); i+=8
            elif t==0x11: out[name]="Vector3"; i+=12
            elif t==0x19: c,=struct.unpack_from("<I",raw,i); i+=4+c*20; out[name]="NumSeq"
            elif t==0x1A: c,=struct.unpack_from("<I",raw,i); i+=4+c*20; out[name]="ColSeq"
            elif t==0x0F: out[name]="Color3"; i+=12
            elif t==0x0E: out[name]="UDim2"; i+=16
            else: out[name]="?%d"%t; break
    except Exception: pass
    return out
def seq(v,k=1):
    try: return "/".join("%.1f"%float(p[k]) for p in v)
    except Exception: return str(v)[:30]
if __name__=="__main__":
    f,*names=sys.argv[1:]; R=rbx.load(os.path.expanduser("~/Downloads/")+f)[0]; ws=next(r for r in R if r.cls=="Workspace")
    root=None
    for m in ws.children:
        h=m.find("HumanoidRootPart") if m.cls=="Model" else None
        if h is not None: root=np.array(h.props["CFrame"][:3],float)
    for name in names:
        m=ws.find(name); print("=====",name)
        for n in m.walk():
            if n.cls in("Part","MeshPart") and "CFrame" in n.props:
                p=np.array(n.props["CFrame"][:3],float)-(root if root is not None else 0); print("  PART %-14s at %s size %s %s"%(n.name,np.round(p,1).tolist(),[round(v,1) for v in n.props.get("size",(0,0,0))],attrs(n) or ""))
            if n.cls=="ParticleEmitter":
                a=attrs(n); P=n.props
                print("    EM %-22s tex %-14s life %s size %s n=%s delay=%s dur=%s spd %s B %.1f LE %.1f rate %.0f flip %s ori %s col %s"%(n.name[:22],str(P.get("Texture","")).split("/")[-1].split("=")[-1][:14],P.get("Lifetime"),seq(P.get("Size",[]),1),a.get("EmitCount"),a.get("EmitDelay"),a.get("EmitDuration"),P.get("Speed"),P.get("Brightness",0),P.get("LightEmission",0),P.get("Rate",0),P.get("FlipbookLayout"),P.get("Orientation"),"/".join("%02x%02x%02x"%tuple(int(255*x) for x in c[1:4]) for c in P.get("Color",[])[:3])))
            if n.cls=="Beam": print("    BEAM %s tex %s w %s/%s"%(n.name,str(n.props.get("Texture","")).split("=")[-1][-14:],n.props.get("Width0"),n.props.get("Width1")))
