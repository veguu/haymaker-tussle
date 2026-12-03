"""Write Inst trees back to a Studio file, keeping every property rbx.py read. save(path, roots)"""
import struct, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
DEF = {  # types for properties we create ourselves
    "Name": 1, "Source": 1, "AttributesSerialize": 1, "Value": 1,
}
def pu32(v): 
    n=len(v); o=bytearray(4*n)
    for i,x in enumerate(v):
        x&=0xFFFFFFFF; o[i]=x>>24; o[n+i]=x>>16&255; o[2*n+i]=x>>8&255; o[3*n+i]=x&255
    return bytes(o)
def pi32(v): return pu32([((x<<1)^(x>>31))&0xFFFFFFFF for x in v])
def pf32(v):
    o=[]
    for x in v:
        u=struct.unpack(">I",struct.pack(">f",x))[0]; o.append(((u<<1)|(u>>31))&0xFFFFFFFF)
    return pu32(o)
def prefs(v):
    o=[];p=0
    for x in v: o.append(x-p); p=x
    return pi32(o)
def pi64(v):
    n=len(v);o=bytearray(8*n)
    for i,x in enumerate(v):
        z=((x<<1)^(x>>63))&0xFFFFFFFFFFFFFFFF
        for b in range(8): o[b*n+i]=z>>(56-8*b)&255
    return bytes(o)
def st(s):
    b=s if isinstance(s,bytes) else str(s).encode("utf-8"); return struct.pack("<I",len(b))+b
def pcf(v):
    o=b"".join(b"\0"+struct.pack("<9f",*c[3:12]) for c in v)
    return o+pf32([c[0] for c in v])+pf32([c[1] for c in v])+pf32([c[2] for c in v])
def enc(t,v,shared):
    if t==1: return b"".join(st(x) for x in v)
    if t==2: return bytes(1 if x else 0 for x in v)
    if t==3: return pi32(v)
    if t==4: return pf32(v)
    if t==5: return struct.pack("<%dd"%len(v),*v)
    if t==6: return pf32([x[0] for x in v])+pi32([x[1] for x in v])
    if t==7: return pf32([x[0] for x in v])+pf32([x[1] for x in v])+pi32([x[2] for x in v])+pi32([x[3] for x in v])
    if t in(9,10): return bytes(v)
    if t in(0x0B,0x12): return pu32(v)
    if t in(0x0C,0x0E): return b"".join(pf32([x[k] for x in v]) for k in range(3))
    if t==0x0D: return b"".join(pf32([x[k] for x in v]) for k in range(2))
    if t==0x10: return pcf(v)
    if t==0x13: return prefs(v)
    if t==0x15: return b"".join(struct.pack("<I",len(s))+b"".join(struct.pack("<3f",*k) for k in s) for s in v)
    if t==0x16: return b"".join(struct.pack("<I",len(s))+b"".join(struct.pack("<5f",*k,0) for k in s) for s in v)
    if t==0x17: return b"".join(struct.pack("<2f",*x) for x in v)
    if t==0x1A: return b"".join(bytes(max(0,min(255,round(x[k]*255))) for x in v) for k in range(3))
    if t==0x1B: return pi64(v)
    if t==0x21: return pi64(v)
    if t==0x1C:
        idx=[]
        for x in v:
            x=x or b""
            if x not in shared: shared.append(x)
            idx.append(shared.index(x))
        return pu32(idx)
    if t==0x22:
        src=[1 if x else 0 for x in v]; u=[x for x in v if x]
        return pi32(src)+struct.pack("<I",len(u))+b"".join(st(x) for x in u)+struct.pack("<I",0)+struct.pack("<I",0)
    return None
DEFAULT={1:"",2:False,3:0,4:0.0,5:0.0,6:(0.0,0),7:(0.0,0.0,0,0),0x0B:194,0x12:0,0x0C:(1.0,1.0,1.0),0x0E:(0.0,0.0,0.0),0x0D:(0.0,0.0),0x10:(0.0,0.0,0.0,1.,0,0,0,1.,0,0,0,1.),0x13:-1,0x15:[(0,0,0),(1,0,0)],0x16:[(0,1,1,1),(1,1,1,1)],0x17:(0.,0.),0x1A:(.6,.6,.6),0x1B:0,0x1C:b"",0x21:0,0x22:None,9:0,10:0}
SERVICES={"Workspace","Lighting","ReplicatedStorage","ServerStorage","ServerScriptService","StarterPlayer","StarterGui","StarterPack","Players","SoundService","ReplicatedFirst","Teams","Chat","TextChatService","MaterialService","StarterPlayerScripts","StarterCharacterScripts"}
SKIP={"UniqueId","HistoryId","SourceAssetId","Tags","SerializedOverrides","EmissiveMaskContent","EmissiveStrength","EmissiveTint","ResampleMode","AutoLocalize"}
def save(path,roots):
    allx=[]; 
    def walk(x):
        allx.append(x)
        for c in x.children: walk(c)
    for r in roots: walk(r)
    ids={id(x):i for i,x in enumerate(allx)}; old={x.ref:i for i,x in enumerate(allx)}
    by={}
    for x in allx: by.setdefault(x.cls,[]).append(x)
    shared=[]; chunks=[]
    def chunk(n,d): return n.ljust(4,b"\0")+struct.pack("<III",0,len(d),0)+d
    inst=[];prop=[]
    for ti,(cls,xs) in enumerate(by.items()):
        svc=cls in SERVICES or getattr(xs[0],"cls","")in SERVICES
        d=struct.pack("<I",ti)+st(cls)+(b"\1" if svc else b"\0")+struct.pack("<I",len(xs))+prefs([ids[id(x)] for x in xs])
        if svc: d+=b"\1"*len(xs)
        inst.append(chunk(b"INST",d))
        names=set(k for x in xs for k in x.props); names.add("Name")
        for pn in sorted(names):
            if pn in SKIP: continue
            t=rbx.TYPES.get((cls,pn)) or DEF.get(pn)
            if t is None: continue
            if t not in DEFAULT: continue
            have=[x.props.get(pn) for x in xs]; dv=DEFAULT[t]
            if pn=="Name": have=[x.name for x in xs]
            # a property missing on some instances takes the value of one that has it only when it is a harmless default
            vals=[dv if v is None else v for v in have]
            if t==0x13: vals=[old.get(v,-1) if not hasattr(v,"cls") else ids.get(id(v),-1) for v in have]
            e=enc(t,vals,shared)
            if e is not None: prop.append(chunk(b"PROP",struct.pack("<I",ti)+st(pn)+bytes([t])+e))
    par=[ids[id(x.parent)] if x.parent is not None and id(x.parent) in ids else -1 for x in allx]
    out=b"<roblox!\x89\xff\r\n\x1a\n\0\0"+struct.pack("<II",len(by),len(allx))+b"\0"*8
    out+=chunk(b"META",struct.pack("<I",1)+st("ExplicitAutoJoints")+st("true"))
    if shared: out+=chunk(b"SSTR",struct.pack("<II",0,len(shared))+b"".join(b"\0"*16+st(s) for s in shared))
    out+=b"".join(inst)+b"".join(prop)
    out+=chunk(b"PRNT",b"\0"+struct.pack("<I",len(allx))+prefs(list(range(len(allx))))+prefs(par))
    out+=chunk(b"END",b"</roblox>")
    open(path,"wb").write(out)
_n=[10**6]
def new(cls,name,parent=None,**props):
    x=rbx.Inst(cls,_n[0]); _n[0]+=1; x.name=name; x.props=dict(props)
    if parent is not None: x.parent=parent; parent.children.append(x)
    return x
def clone(x,parent=None):
    """deep copy with new refs; refs inside the tree follow the copy"""
    m={}
    def go(o,p):
        c=rbx.Inst(o.cls,_n[0]); _n[0]+=1; c.name=o.name; c.props=dict(o.props); c.parent=p; m[o.ref]=c.ref
        for k in o.children: c.children.append(go(k,c))
        return c
    r=go(x,None)
    for o in r.walk():
        for k,v in o.props.items():
            if rbx.TYPES.get((o.cls,k))==0x13 and v in m: o.props[k]=m[v]
    if parent is not None: r.parent=parent; parent.children.append(r)
    return r
def attrs(**k):
    o=struct.pack("<I",len(k))
    for n,v in k.items():
        o+=st(n)
        if isinstance(v,bool): o+=b"\x03"+bytes([v])
        elif isinstance(v,(int,float)): o+=b"\x06"+struct.pack("<d",v)
        elif isinstance(v,(str,bytes)): o+=b"\x02"+st(v)
        elif isinstance(v,tuple) and len(v)==2: o+=b"\x1B"+struct.pack("<2f",*v)
        elif isinstance(v,tuple) and len(v)==3: o+=b"\x11"+struct.pack("<3f",*v)
    return o
def bez(x1,y1,x2,y2): return struct.pack("<12f",0,1,x1,1-y1,x2,1-y2,1,0,0,0,0,0)
