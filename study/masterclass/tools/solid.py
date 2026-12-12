"""solid glowing pieces from VFX Studio's own mesh library (vault: 63 VFX Creation/VFX Studio Mesh Sheets), moved frame by frame by show/Scenes.client.luau"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
# number on the sheets: mesh id, its size when the longest side is 8
LIST=os.path.join(os.path.dirname(os.path.abspath(__file__)),"vsmeshes.txt")
if not os.path.exists(LIST):                                              # the list stays out of git: made again from the plugin
    import vsmeshes, shutil; shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","out","vsmeshes.txt"),LIST)
ID={int(l.split("|")[0]):l.split("|")[1] for l in open(LIST,encoding="utf-8")}
EDGE,BLOCK=9001,9002                                                       # redcube's own cube: its glowing edges and its block
ID.update({EDGE:"94329640711135",BLOCK:"74642019239269"})
_n={}
def node(num):
    if len(_n)<9:
        for r in rbx.load(os.path.expandvars("%LOCALAPPDATA%/Roblox/Plugins/VFX Studio StudioMCP.rbxm"))[0]:
            for n in r.walk():
                if n.cls=="MeshPart": _n.setdefault(str(n.props.get("MeshId","")).split("/")[-1].split("=")[-1],n)
        for r in rbx.load(os.path.expanduser("~/Downloads/redcube.rbxl"))[0]:
            for n in r.walk():
                if n.cls=="MeshPart": _n.setdefault(str(n.props.get("MeshId","")).split("/")[-1].split("=")[-1],n)
    return _n[ID[num]]
def lamp():
    if 0 not in _n: _n[0]=next(x for f in("SlashboomOSjax.rbxl","redcube.rbxl","VFX Water.rbxl") for r in rbx.load(os.path.expanduser("~/Downloads/")+f)[0] for x in r.walk() if x.cls=="PointLight")
    return _n[0]
rot=lambda ax,d: (lambda c,s: np.array({"x":[[1,0,0],[0,c,-s],[0,s,c]],"y":[[c,0,s],[0,1,0],[-s,0,c]],"z":[[c,-s,0],[s,c,0],[0,0,1]]}[ax]))(np.cos(np.radians(d)),np.sin(np.radians(d)))
def slerp(A,B,k):
    D=A.T@B; w=np.arccos(np.clip((np.trace(D)-1)/2,-1,1))
    if w<1e-5: return A
    v=np.array([D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]]); n=np.linalg.norm(v)
    if n<1e-6: v,n=np.array([0,1.,0]),1.
    v/=n; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); a=w*k; return A@(np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K)
class Solids:
    """box=Solids(S,scene,"Moon",(X,0,Z)); box.add("Core",196,20,[(pos,R,scale or (sx,sy,sz),see-through), ...],"ffffff")   scale 1 = longest side 8 studs"""
    def __init__(s,S,scene,name,off): s.S,s.name,s.off,s.box,s.clips=S,name,np.array(off,float),S.rbxw.new("Folder","Solids",scene),[{}]; s.n=0
    def add(s,name,num,frm,rows,col,mat=288,light=None,unseen=False,grow=False,tex=""):
        d=np.array(node(num).props["InitialSize"],float); d*=8/d.max(); out=[]
        for p,R,k,t in rows: out.append([round(float(v),3) for v in [*(np.array(p)+s.off),*np.array(R).flatten(),*np.maximum(d*np.array(k),.02),t]])
        q=s.S.rbxw.clone(node(num),s.box); q.children=[]; q.name=name; c=tuple(int(col[i:i+2],16)/255 for i in(0,2,4))
        q.props.update(Name=name,CFrame=tuple(out[0][:12]),Anchored=True,CanCollide=False,CanQuery=False,CanTouch=False,CastShadow=False,Color3uint8=c,Material=mat,Transparency=1.,TextureID="rbxassetid://"+tex if tex else "",DoubleSided=True,AttributesSerialize=s.S.rbxw.attrs(**({"Unseen":True} if unseen else {}),**({"FullX":float(d[0]),"FullY":float(d[1]),"FullZ":float(d[2])} if grow else {})) if unseen or grow else b""); q.props["size"]=tuple(out[0][12:15])
        n=len(out)*95
        if s.n+n>170000: s.clips.append({}); s.n=0
        s.n+=n; s.clips[-1][name]={"from":frm,"rows":out}
        if light:
            col2,B,R_=light; t=lamp(); l=s.S.rbxw.new("PointLight","Light",q,**t.props); l.props.update(Name="Light",Brightness=float(B),Range=float(R_),Color=tuple(int(col2[i:i+2],16)/255 for i in(0,2,4)),Shadows=False,Enabled=True,AttributesSerialize=b"")
        return q
    def done(s):
        for i,c in enumerate(s.clips): s.S.clips["%sSolids%d"%(s.name,i)]=c
