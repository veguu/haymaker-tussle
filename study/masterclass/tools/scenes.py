"""Build Favourites.rbxl: the owner's three favourite effects as whole performances, and my versions of them.
   Body, weapon, camera, screen colours and effects all run on the frames the artists used."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx, rbxw, fx, timeline
D=os.path.expanduser("~/Downloads/"); I=(1.,0,0,0,1.,0,0,0,1.)
files={k:rbx.load(D+v)[0] for k,v in dict(ink="InkSwingOSByMarcid.rbxl",red="redcube.rbxl",blue="slash blue.rbxl").items()}
top=lambda k,c:next(x for x in files[k] if x.cls==c)
ink,red=top("ink","Workspace"),top("red","Workspace"); vfx=top("blue","ReplicatedStorage").find("VFX")
base=rbx.load(D+"DoubleFireSlashVFXOSBy@Marcid.rbxl")[0]; ws=next(x for x in base if x.cls=="Workspace")
tpart=ws.find("Baseplate"); every=[x for x in ws.walk()]
fx.TEMPLATE=next(x for x in every if x.cls=="ParticleEmitter"); tatt=next(x for x in every if x.cls=="Attachment"); tbeam=next(x for x in every if x.cls=="Beam")
ttrail=next(x for x in ink.walk() if x.cls=="Trail")
P=lambda par,n,cf,size=(1,1,1),t=1.: fx.part(par,n,cf,size,t,tpart)
A=lambda par,n,pos=(0,0,0),rot=I: fx.att(par,n,tuple(pos)+tuple(rot),tatt)
ws.children=[x for x in ws.children if x.name in("Camera","Baseplate","Terrain")]; ws.props["StreamingEnabled"]=False
for s in("ReplicatedStorage","ServerScriptService","StarterGui","ServerStorage"): next(x for x in base if x.cls==s).children=[]
rs=next(x for x in base if x.cls=="ReplicatedStorage"); sp=next(x for x in base if x.cls=="StarterPlayer")
scenes=rbxw.new("Folder","Scenes",ws); clips,looks={},{}
allclips=json.load(open("out/clips.json"))
def bake(name,want,n=None):
    """every joint on every frame, whatever keys it has"""
    d=next(c for c in allclips if want in c["id"]); n=n or int(round(d["keys"][-1]["t"]*60))+1; out={}
    for p in {p for k in d["keys"] for p in k["poses"]}-{"HumanoidRootPart","RootPart"}:
        ks=[(k["t"]*60,k["poses"][p]["cf"]) for k in d["keys"] if p in k["poses"]]; row=[]; i=0
        for f in range(n):
            while i+1<len(ks) and ks[i+1][0]<=f: i+=1
            a=ks[i]; b=ks[min(i+1,len(ks)-1)]; k=0 if b[0]<=a[0] or f<=a[0] else min(1,(f-a[0])/(b[0]-a[0]))
            row.append([round(u+(v-u)*k,3) for u,v in zip(a[1],b[1])])     # keys are 1 or 2 frames apart: a straight mix is exact enough
        out[p]=row
    clips[name]=out
def shift(x,d):
    for k in x.walk():
        if k.cls in("Part","MeshPart","WedgePart","UnionOperation") and "CFrame" in k.props:
            c=k.props["CFrame"]; k.props["CFrame"]=tuple(c[i]+d[i] for i in range(3))+tuple(c[3:])
def body(scene,src,d,name="Rig"):
    r=rbxw.clone(src,scene); r.name=name; r.props["Name"]=name; r.children=[c for c in r.children if c.name not in("AnimSaves","IKSaves")]
    for x in r.walk():
        x.children=[c for c in x.children if c.cls not in("Script","LocalScript")]
        if x.cls in("Part","MeshPart"): x.props["Anchored"]=x.parent is not None and x.parent.cls=="Attachment"; x.props["CanCollide"]=False   # flying pieces hang from attachments: loose, they fall out of the world
    h=r.find("HumanoidRootPart"); h.props["Anchored"]=True; h.props["Transparency"]=1.; shift(r,d); return r
def effects(scene,parts,d):
    f=rbxw.new("Folder","Fx",scene)
    for name,src in parts.items():
        q=rbxw.clone(src,f); q.name=name; q.props["Name"]=name; shift(q,d)
        for x in q.walk():
            x.children=[c for c in x.children if c.cls not in("Script","LocalScript")]
            if x.cls in("Part","MeshPart"): x.props.update(Anchored=True,CanCollide=False,CanQuery=False,CanTouch=False)
    return f
def scene(name,key,length,cues,**attrs):
    s=rbxw.new("Folder",name,scenes); s.props["AttributesSerialize"]=rbxw.attrs(Key=key,Length=length,Cues=json.dumps(cues),**attrs); return s
def cam(s,eye,look):
    f=[look[k]-eye[k] for k in range(3)]; L=math.sqrt(sum(v*v for v in f)); b=[-v/L for v in f]
    r=[b[2],0,-b[0]]; L=math.hypot(r[0],r[2]); r=[v/L for v in r]; u=[b[1]*r[2]-b[2]*r[1],b[2]*r[0]-b[0]*r[2],b[0]*r[1]-b[1]*r[0]]
    P(s,"Cam",tuple(eye)+(r[0],u[0],b[0],r[1],u[1],b[1],r[2],u[2],b[2]))
def spot(cf,v): return tuple(cf[i]+sum(cf[3+3*i+k]*v[k] for k in range(3)) for i in range(3))
minus=lambda a,b:[a[i]-b[i] for i in range(3)]
# ---- 1 ink slash. Frame 2: smears on the brush, an aura, ink off the bristles. Frame 40: the slash
bake("Ink","InkSwingOSByMarcid"); src=ink.find("marcidfounddead"); home=src.find("HumanoidRootPart").props["CFrame"]
def inkstage(name,key,x):
    s=scene(name,key,150,{"2":["@Rig/Smears","StartAuraMesh","@Rig/Model/5_-BrushInk_1_0_0"],"40":["InkSlash"]},Clip="Ink",BloomSize=56,Bloom=2)
    d=minus((x,home[1],0.),home); body(s,src,d); cf=(x,home[1],0.)+tuple(home[3:])
    cam(s,spot(cf,(9,6.5,15)),spot(cf,(0,-.3,-2))); return s,d,cf
s,d,_=inkstage("InkOriginal",1,0.); effects(s,{"StartAuraMesh":ink.find("StartAuraMesh"),"InkSlash":ink.find("InkSlash")},d)
# ---- 2 slash blue. Frame 0: slash, hit and a wave that travels 50 studs in a second. 35: everything pulled in. 51: the explosion
T=lambda n,p:timeline.raw("slash blue.rbxl",n,p)
looks["Blue"]={"Blur":T("Blur","Size"),"Contrast":T("ColorCorrection","Contrast"),"Brightness":T("ColorCorrection","Brightness"),"Tint":T("ColorCorrection","TintColor"),"Fov":T("CurrentCamera","FieldOfView")}
dummy=top("blue","Workspace").find("Rig")
looks["Aurora"]={**looks["Blue"],"Tint":[[f,(v[1],v[2],v[0]),e] for f,v,e in looks["Blue"]["Tint"]]}
def bluestage(name,key,x,look="Blue"):
    s=scene(name,key,190,{"0":["slash","impact","slice"],"35":["PreExplosion"],"51":["explosion"]},Look=look); o=(x,3.,0.)
    body(s,red.find("Chewy_Good"),minus(o,red.find("Chewy_Good").find("HumanoidRootPart").props["CFrame"])); cam(s,(x+5,9,17),(x-1,6,-30)); return s,o
def bluefx(s,o,get):
    f=rbxw.new("Folder","Fx",s); back=(-1.,0,0,0,1.,0,0,0,-1.)                     # the artist's script turns every piece to face away from the fighter
    for n,z in(("slash",0),("impact",15),("slice",0),("PreExplosion",60),("explosion",60)):
        q=rbxw.clone(get(n),f); fx.move(q,tuple(q.props["CFrame"]),(o[0],o[1],o[2]-z)+back); q.name=n; q.props["Name"]=n
        for k in q.walk():
            if k.cls in("Part","MeshPart"): k.props.update(Anchored=True,CanCollide=False,CanQuery=False,CanTouch=False)
    t=P(f,"sliceTo",(o[0],o[1],o[2]-50)+back); t.props["AttributesSerialize"]=rbxw.attrs(Seconds=1,Ease="Cubic Out"); return f
s,o=bluestage("BlueOriginal",2,150.); bluefx(s,o,lambda n:vfx.find(n))
# ---- 3 red cube. 14 a step, 34 a rocket jump, 75 the landing, 162 the arm charges, 199 the slash. The camera is an animated part
bake("Red","redcube.rbxl|dafadsf|Chewy_Good",228); bake("RedCam","redcube.rbxl|dafadsf|Cam",227)
R=lambda n,p:timeline.raw("redcube.rbxl",n,p)
looks["Red"]={"Blur":R("Blur","Size"),**{k:R("ColorCorrection",k) for k in("Contrast","Brightness","Saturation")},"Tint":R("ColorCorrection","TintColor"),"Fov":R("CurrentCamera","FieldOfView")}
chewy=red.find("Chewy_Good"); rhome=chewy.find("HumanoidRootPart").props["CFrame"]; boost=R("Boost","CFrame")
def redstage(name,key,x,**more):
    s=scene(name,key,290,{"14":["step"],"34":["Boost","ground0","@Rig/Torso","mfb1","mfb2","!blocks"],"75":["ground","!cubes"],"162":["@Rig/Right Arm/charge"],"199":["slash"]},Clip="Red",CamClip="RedCam",Look="Red",**more)
    d=minus((x,rhome[1],0.),rhome); body(s,chewy,d); P(s,"Cam",(x,rhome[1]-2.5,0.)+tuple(rhome[3:])); return s,d
def boostpath(f,d):
    b=f.find("Boost"); fx.move(b,tuple(b.props["CFrame"]),tuple(boost[1][1][i]+d[i] for i in range(3))+tuple(boost[1][1][3:]))
    t=P(f,"BoostTo",tuple(boost[2][1][i]+d[i] for i in range(3))+tuple(boost[2][1][3:])); t.props["AttributesSerialize"]=rbxw.attrs(Seconds=.3,Ease="Linear")
s,d=redstage("RedOriginal",3,300.); f=effects(s,{n:red.find(n) for n in("step","Boost","ground0","mfb1","mfb2","ground","slash")},d); boostpath(f,d)
props=rbxw.new("Folder","Props",rs)
for n,src_ in(("Cube","cube2"),("Block","template")):
    q=rbxw.clone(red.find(src_),props); q.name=n; q.props["Name"]=n
    for k in q.walk():
        if k.cls in("Part","MeshPart"): k.props.update(Anchored=True,CanCollide=False,CanQuery=False,CanTouch=False,CastShadow=False)
# ---- 4 the owner's DoubleFireSlash: Marcid's Ashina Cross with his own camera. Moon Animator's markers: 21 dash, 41 up, 51 down
fire=rbx.load(D+"DoubleFireSlashVFXOSBy@Marcid.rbxl")[0]; fws=next(x for x in fire if x.cls=="Workspace"); bake("Ashina","AshinaCross",150)
guy=fws.find("SekiroGuy"); gh=guy.find("HumanoidRootPart").props["CFrame"]; d=minus((450.,gh[1],0.),gh); fc=fws.find("Camera").props["CFrame"]
s=scene("AshinaOriginal",4,150,{"21":["Dash"],"41":["Up"],"51":["Down"]},Clip="Ashina"); body(s,guy,d); effects(s,{n:fws.find(n) for n in("Dash","Up","Down")},d)
cam(s,[fc[i]+d[i] for i in range(3)],[fc[i]+d[i]-10*fc[5+3*i] for i in range(3)])
# ---- mine
for m in("fx_ink","fx_prism","fx_cube","fx_bloom","fx_cosmo","fx_cross","fx_thunder3","fx_tidal","fx_inkrise","fx_dawn","fx_claw","fx_moon","fx_spike","fx_crossburn","fx_copies"):
    if os.path.exists("tools/%s.py"%m): __import__(m).add(sys.modules[__name__])
# ---- scripts
boom=rbx.load(D+"SlashboomOSjax.rbxl")[0]; T_={c:next(x for r in boom for x in r.walk() if x.cls==c) for c in("LocalScript","ModuleScript")}
def script(cls,name,parent,src):
    x=rbxw.new(cls,name,parent,**T_[cls].props); x.props.update(Source=src,Name=name); x.props["ScriptGuid"]="{%08X-0000-4000-8000-000000000000}"%x.ref
read=lambda p:open(p,encoding="utf-8").read()
script("ModuleScript","Player",rs,read("show/Player.luau")); script("ModuleScript","Flower",rs,read("show/Flower.luau"))
J=lambda v:"return [==["+json.dumps(v,separators=(",",":"))+"]==]"
script("ModuleScript","Looks",rs,J(looks)); cf=rbxw.new("Folder","Clips",rs)   # one module per clip: a script may not pass 200,000 characters
for n,c in clips.items(): script("ModuleScript",n,cf,J(c)); assert len(J(c))<195000,(n,len(J(c)))
sps=sp.find("StarterPlayerScripts") or rbxw.new("StarterPlayerScripts","StarterPlayerScripts",sp); sps.children=[]
script("LocalScript","Scenes",sps,read("show/Scenes.client.luau"))
rbxw.save(os.environ.get("SCENES_OUT","Favourites.rbxl"),base); print("saved",sum(1 for r in base for x in r.walk()))
