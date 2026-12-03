import sys, os, json, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rbx, rbxw, fx, combo, flow
D=__import__("os").path.expanduser(r"~\Downloads"); I=(1.,0,0,0,1.,0,0,0,1.)
base,_=rbx.load(D+r"\DoubleFireSlashVFXOSBy@Marcid.rbxl")
ws=next(x for x in base if x.cls=="Workspace"); get=lambda n:next(x for x in base if x.cls==n)
up=ws.find("Up"); down=ws.find("Down")
jim=next(x for x in rbx.load(D+r"\AnimationOS.rbxl")[0] if x.cls=="Workspace").find("Jim")
ink=next(x for x in rbx.load(D+r"\InkSwingOSByMarcid.rbxl")[0] if x.cls=="Workspace")
inkmesh=[m.find("Start") for m in ink.find("InkSlash").find("SlashMesh").children]
cos=rbx.load(D+r"\JaxelosCosmoOS.rbxl")[0]; cosmo=next(x for r in cos for x in r.walk() if x.name=="Cosmo" and x.cls=="Part")
sb=rbx.load(D+r"\SlashboomOSjax.rbxl")[0]; boom=next(x for r in sb for x in r.walk() if x.name=="Impact" and x.cls!="ParticleEmitter" and x.find("Floor"))
tpart=ws.find("Baseplate"); fx.TEMPLATE=next(x for x in up.walk() if x.cls=="ParticleEmitter"); tatt=next(x for x in up.walk() if x.cls=="Attachment")
P=lambda par,n,cf,size=(1,1,1),t=1.: fx.part(par,n,cf,size,t,tpart)
A=lambda par,n,pos=(0,0,0),rot=I: fx.att(par,n,tuple(pos)+tuple(rot),tatt)
sekiro=ws.find("SekiroGuy")
ws.children=[x for x in ws.children if x.name in("Camera","Baseplate","Terrain")]
for s in("StarterPlayer","ReplicatedStorage","ServerScriptService","StarterGui","ServerStorage"):
    g=next((x for x in base if x.cls==s),None)
    if g and s!="StarterPlayer": g.children=[]
ws.props["StreamingEnabled"]=False
print("streaming prop known:",("Workspace","StreamingEnabled") in rbx.TYPES)
stage=rbxw.new("Folder","Stage",ws)
def cam(i,eye,at):
    f=[at[k]-eye[k] for k in range(3)]; L=math.sqrt(sum(v*v for v in f)); b=[-v/L for v in f]
    r=[b[2],0,-b[0]]; L=math.hypot(r[0],r[2]); r=[v/L for v in r]; u=[b[1]*r[2]-b[2]*r[1],b[2]*r[0]-b[0]*r[2],b[0]*r[1]-b[1]*r[0]]
    P(stage,"Cam%d"%i,tuple(eye)+(r[0],u[0],b[0],r[1],u[1],b[1],r[2],u[2],b[2]))
def label(text,pos):
    p=P(stage,"Label",tuple(pos)+I); p.props["AttributesSerialize"]=rbxw.attrs(Label=text)
# ---------- 1: the same poses, old timing and learned timing
LOOK={"Head":(.96,.80,.62),"Torso":(.20,.23,.32),"Right Arm":(.90,.30,.22),"Right Leg":(.62,.18,.16),"Left Arm":(.30,.55,.95),"Left Leg":(.17,.33,.66),"HumanoidRootPart":(.5,.5,.5)}
def rig(clip,x,z,turn=-90):
    r=rbxw.clone(jim,stage); r.name="Rig"; r.props["Name"]="Rig"; r.children=[c for c in r.children if c.cls in("Part","Humanoid")]
    r.props["AttributesSerialize"]=rbxw.attrs(Clip=clip)
    for p in r.children:
        if p.cls=="Part":
            p.props["Color3uint8"]=LOOK[p.name]; p.props["Material"]=272
            p.children=[k for k in p.children if k.cls not in("SpecialMesh",)+(("Decal",) if p.name=="Torso" else ())]
            if p.name=="Head": p.props["size"]=(1.25,1.25,1.25)
    h=r.find("HumanoidRootPart"); fx.move(r,h.props["CFrame"],(x,3.,z)+fx.ry(turn)); return r
rig("ComboOld",-8.5,0,-90+21.8); rig("Combo",1.5,0,-90-21.8)
label("OLD TIMING",(-7.5,7.4,0)); label("LEARNED TIMING",(2.5,7.4,0)); cam(1,(-2.5,4.6,12.5),(-2.5,3.3,0))
# ---------- 2: slash, on Marcid's own character, sword and animation
def holder(name,every):
    h=rbxw.new("Folder",name,stage); h.props["AttributesSerialize"]=rbxw.attrs(Every=every); return h
def effect(h,name):
    m=rbxw.new("Model",name,h); m.props["AttributesSerialize"]=rbxw.attrs(Effect=True); return m
import importlib, fx_slash, fx_impact
HOME=tuple(sekiro.find("HumanoidRootPart").props["CFrame"])
def swordsman(x,z,turn,name):
    """Marcid's fighter at a place, and a folder for the two effects his cuts set off"""
    r=rbxw.clone(sekiro,stage); r.name="Rig"; r.props["Name"]="Rig"; r.children=[c for c in r.children if c.name!="AnimSaves"]
    r.props["AttributesSerialize"]=rbxw.attrs(Clip="Ashina",Effects=name,Cues="39:First,52:Second")
    at=(x,3.,z)+fx.ry(turn); fx.move(r,HOME,at); r.find("HumanoidRootPart").props["Transparency"]=1.
    return at, rbxw.new("Folder",name,stage)
def behind(i,at,off=(3.2,3.6,12.5),look=(0.6,.6,-6)):
    w=lambda v:[at[k]+sum(at[3+3*k+q]*v[q] for q in range(3)) for k in range(3)]; cam(i,w(off),w(look))
at,f=swordsman(89.,0.,-24.,"FxOriginal")
for n,src in(("First",up),("Second",down)):
    q=rbxw.clone(src,f); q.name=n; q.props["Name"]=n; fx.move(q,HOME,at)
behind(5,at)
at,f=swordsman(111.,0.,24.,"FxMine")
for n,src in(("First",up),("Second",down)):
    q=rbxw.clone(src,f); q.name=n; q.props["Name"]=n; fx.move(q,HOME,at)   # the sword's path: where things sit. Every layer is taken off
    def strip(x):
        x.children=[k for k in x.children if k.cls in("Part","Attachment")]
        for k in x.children: strip(k)
    strip(q); fx_slash.build(fx,q,next(x for x in up.walk() if x.cls=="Beam"))
behind(6,at)
label("ORIGINAL (Marcid)",(89,13.5,0)); label("MY PRACTICE",(111,13.5,0)); cam(2,(100,8.5,25),(100,3.6,0))
# ---------- 3: impact
h=holder("Impact",2.2); o=effect(h,"Original"); b=rbxw.clone(boom,o)
if b.cls=="Attachment":
    hp=P(o,"Host",(191.,3.6,0)+I); o.children.remove(b); b.parent=hp; hp.children.append(b); b.props["CFrame"]=(0.,0.,0.)+I
else: fx.move(b,b.props["CFrame"],(191.,3.6,0)+I)
m=effect(h,"Mine"); fx_impact.build(fx,P,A,m,(221.,3.6,0),inkmesh)
label("ORIGINAL (Jaxelos)",(191,17,0)); label("MY PRACTICE",(221,17,0)); cam(3,(206,9,36),(206,4.5,0))
# ---------- 4: a pro clip, and the same clip rebuilt from its key poses
import rebuild
pc=rebuild.get("InkSwing"); made,kept,total,err=rebuild.clip(pc,"InkRebuilt"); orig=rebuild.original(pc,"InkOriginal")
rig("InkOriginal",294.5,0,-60+19.8); rig("InkRebuilt",303.5,0,-60-19.8)
label("ORIGINAL (Marcid)",(294.5,8.6,0)); label("REBUILT FROM %d POSES"%kept,(303.5,8.6,0)); cam(4,(299,5.2,12.5),(299,3.2,0))
# ---------- 7: pillar of fire
import fx_pillar
fl=rbx.load(D+r"\flame spell os.rbxm")[0]; spell=next(x for r in fl for x in r.walk() if x.name=="FlameSpell"); ttrail=next(x for x in spell.walk() if x.cls=="Trail")
def shape(mesh): return next(x for x in spell.walk() if x.name=="Start" and (str(x.props.get("MeshId")).endswith(mesh) or any(str(c.props.get("MeshId")).endswith(mesh) for c in x.children)))
shapes={"roll":shape("81705790953891"),"ring":shape("89770980224583"),"spikes":shape("4316118084"),"cracks":shape("5518998253"),"flare":shape("5139788115")}
h=holder("Pillar",3.4); o=effect(h,"Original"); b=rbxw.clone(spell,o); fx.move(b,b.props["CFrame"],(400.,.6,0)+I)
m=effect(h,"Mine"); fx_pillar.build(fx,P,A,m,(446.,0.,0.),shapes,ttrail)
label("ORIGINAL",(400,43,0)); label("MY PRACTICE",(446,43,0)); cam(7,(423,18,54),(423,16,0))
# ---------- 8: my own piece from the rules
lights=[x for f in ("SlashboomOSjax.rbxl","redcube.rbxl","day2.rbxm","VFX Water.rbxl","JaxelosCosmoOS.rbxl") for r in rbx.load(D+"\\"+f)[0] for x in r.walk() if x.cls=="PointLight"]
def lamp(m,pos,full,rng,col,delay,life,flicker=False):
    q=P(m,"Lamp",tuple(pos)+I); l=rbxw.new("PointLight","Light",q,**lights[0].props)
    l.props.update(Name="Light",Brightness=0.,Range=float(min(rng,60)),Color=col,Enabled=True,Shadows=False,AttributesSerialize=rbxw.attrs(Full=full,EmitDelay=delay,EffectDuration=(life,life),Flicker=flicker))
h=holder("March",4.2); m=effect(h,"Mine"); fx_pillar.march(fx,P,A,m,(560.,0.,0.),shapes,ttrail,lamp,rbxw)
label("MY OWN, FROM THE RULES",(574,43,0)); cam(8,(573,15,58),(573,15,0))
# ---------- scripts
rs=get("ReplicatedStorage"); sp=get("StarterPlayer")
tls=next(x for r in sb for x in r.walk() if x.cls=="LocalScript"); tms=next(x for r in sb for x in r.walk() if x.cls=="ModuleScript")
def script(cls,name,parent,src):
    t=tls if cls=="LocalScript" else tms
    x=rbxw.new(cls,name,parent,**t.props); x.props.update(Source=src,Name=name); x.props["ScriptGuid"]="{%08X-0000-4000-8000-000000000000}"%x.ref; return x
script("ModuleScript","Player",rs,open("show/Player.luau",encoding="utf-8").read())
def track(c):
    out={p:[] for p in flow.R.JOINTS}
    for k in c["keys"]:
        for p,v in k["poses"].items(): out[p].append([round(x,4) for x in v["cf"]])
    return out
def ashina():
    d=next(c for c in json.load(open("out/clips.json")) if "AshinaCross" in c["id"]); out={}
    last={}
    for k in d["keys"]:
        last.update({p:v["cf"] for p,v in k["poses"].items()})
        for p,v in last.items():
            if p!="HumanoidRootPart": out.setdefault(p,[]).append([round(x,4) for x in v])
    return out
script("ModuleScript","Clips",rs,"return [==["+json.dumps({"Combo":track(combo.make()),"ComboOld":track(combo.make("ComboOld",True)),"InkOriginal":track(orig),"InkRebuilt":track(made),"Ashina":ashina()},separators=(",",":"))+"]==]")
sps=sp.find("StarterPlayerScripts") or rbxw.new("StarterPlayerScripts","StarterPlayerScripts",sp); sps.children=[]
script("LocalScript","Show",sps,open("show/Show.client.luau",encoding="utf-8").read())
# the artists leave effect parts loose: in a running game they fall out of the world and take their emitters with them
loose=0
def anchor(x):
    global loose
    if x.name=="Rig": return
    if x.cls in("Part","MeshPart"):
        loose+=not x.props.get("Anchored"); x.props.update(Anchored=True,CanCollide=False,CanQuery=False,CanTouch=False)
    for k in x.children: anchor(k)
anchor(stage)
print("loose effect parts anchored:",loose)
rbxw.save(sys.argv[1] if len(sys.argv)>1 else "Practice.rbxl",base)
print("saved",sum(1 for r in base for x in r.walk()))
