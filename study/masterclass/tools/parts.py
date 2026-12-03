"""What an effect file is made of, short: every holder with its place, and its layers' delays.  python tools/parts.py <file> [filter]"""
import sys,os,collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
f=sys.argv[1]; want=sys.argv[2] if len(sys.argv)>2 else ""
def go(x,path,d):
    em=[k for k in x.children if k.cls in("ParticleEmitter","Beam","Trail")]; mesh=[k for k in x.children if k.cls in("SpecialMesh",)]
    p=path+"/"+str(x.name)
    if (em or (x.cls=="Model" and {"Start","End"}<={k.name for k in x.children})) and want in p:
        ds=collections.Counter(round(float((rbx.attrs(k.props.get("AttributesSerialize") or b"") or {}).get("EmitDelay",0) or 0),2) for k in em)
        s=x.props.get("size") or x.props.get("Size"); c=x.props.get("CFrame")
        print(p[-95:],x.cls,"at",[round(v,1) for v in c[:3]] if c else "","size",[round(v,1) for v in s] if s and x.cls=="Part" else "","layers",len(em),"delays",dict(ds))
    for k in x.children: go(k,p,d+1)
for r in rbx.load(os.path.join(os.path.expanduser("~/Downloads"),f))[0]:
    if r.cls in("Workspace","ReplicatedStorage","StarterPlayer","ServerStorage","Model","Part","Folder","Attachment","MeshPart","ServerScriptService","StarterGui","StarterPack"): go(r,"",0)
