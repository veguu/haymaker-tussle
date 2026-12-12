"""VFX Studio's own mesh library: number|mesh id|size|texture|name -> out/vsmeshes.txt"""
import sys,os,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rbx
f=os.path.expandvars("%LOCALAPPDATA%/Roblox/Plugins/VFX Studio StudioMCP.rbxm"); out={}
def w(n,p,on):
    on=on or (n.name=="Meshes" and "Defaults" in p)
    if on and n.cls in("MeshPart","SpecialMesh") and "Hashira" not in p:
        m=re.sub(r"\D","",str(n.props.get("MeshId") or n.props.get("MeshContent") or "")); t=re.sub(r"\D","",str(n.props.get("TextureID") or n.props.get("TextureId") or ""))
        if m and m not in out: s=n.props.get("Size") or n.props.get("Scale") or (1,1,1); out[m]=(tuple(round(float(v),2) for v in s),t,n.name)
    for k in n.children: w(k,p+"/"+str(n.name),on)
for r in rbx.load(f)[0]: w(r,"",False)
open("out/vsmeshes.txt","w",encoding="utf-8").write("\n".join("%d|%s|%s|%s|%s"%(i+1,m,"x".join(map(str,s)),t,n) for i,(m,(s,t,n)) in enumerate(out.items())))
if __name__=="__main__": print(len(out)); print("{"+",".join(out)+"}")
