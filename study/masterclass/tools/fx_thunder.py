"""Thunder Fall (plans/03): catch a bolt in the air, come down as the next one. From the owner's lightningblasts download."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, eclipse
UP,ZAP,FULL,FLASH,DROP,HIT,END=30,46,110,150,152,158,292      # reworked 2026-12-06 on the Thor reference (plans/03 Thunder Fall - retime.md): the bolt catches him as he arrives, he hangs from it and charges to FULL, holds the charged fist, FLASH, falls
CLOUD=6                                    # the cloud gathers during the wind-up, so the bolt can hit the moment he is up there
FORKS=[52,58,64,70,76,82,88,94,100,106,114,119,124,129,134,139,144,148]
STRIKES=[56,65,74,83,92,101]                    # the cloud strikes the raised fist again and again while he hangs (take 1: one thin standing bolt faded in half a second and the hang was bare)      # forks leave the fist sideways, more often once it is fully charged
X,D,TOP=-460.,15.,15.      # the target stood 9.6 studs off and he landed 3.8 from it: "tooo close to the target so that it feels less impactful" (the owner, as on Cube Spike). 15 now, and he dives 9 of them
PLACE="Thunder in Eclipse.rbxl"            # both bodies and the camera are keyed in Eclipse Animator there; this file only reads them
FOOT=np.array([0,3.,0])
def actors():
    a,b=eclipse.clip(PLACE,"Fighter")[:END+1],eclipse.clip(PLACE,"Target")[:END+1]; b=b+[b[-1]]*(END+1-len(b)); fly=act.thrown(HIT+2,(3,17),up=8,fall=105,spin=90)
    b=[w if fly(t) is None else {p:fly(t)@m for p,m in w.items()} for t,w in enumerate(b)]; return a,b,fly.land
def camera(shake=()):
    """the camera as it was keyed in Eclipse (a StringValue the keying session wrote from Cam.read: x,y,z and the nine turn numbers, then the lens), plus the hit's shake"""
    import rbx
    ws=next(r for r in rbx.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..",PLACE))[0] if r.cls=="Workspace"); v=next(c for c in ws.children if c.name=="ThunderCam").props["Value"]
    v=v.decode() if isinstance(v,bytes) else v; rows=[[float(q) for q in r.split(",")] for r in v.split(";")]; out=[]; fov=[]
    for i,r in enumerate(rows[:END+1]):
        e=np.array(r[:3])
        for f0,size,half in shake:
            if i>=f0: e=e+np.array([np.sin(i*1.9),np.sin(i*2.7+1),np.sin(i*2.3+2)])*size*.5**((i-f0)/half)
        out.append([round(float(q),4) for q in [*e,*r[3:12]]]); fov.append(r[12])
    return {"CamPart":out},fov
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; gone=(0,1,fx.EVEN); I=S.I
    a,b,land=actors(); S.clips["ThunderFighter"],S.clips["ThunderOther"]=act.rows(a),act.rows(b); S.clips["ThunderCam"],fov=camera(shake=[(UP,.1,4),(ZAP,.22,6),(FULL,.14,5),(HIT,.8,9)]); fist=lambda t: tuple(float(q) for q in FOOT+(a[t]["Right Arm"]@[0,-1.,0,1])[:3]); FZ,FF,FL,FH=fist(ZAP),fist(FULL),fist(FLASH),fist(HIT+1)
    S.looks["Thunder"]=dict(Fov=stage.LOOK(*[(t,fov[t]) for t in range(END+1)]),
        Saturation=stage.LOOK((0,0),(CLOUD,0,"Sine InOut"),(CLOUD+30,-.25),(HIT-1,-.3,"Quad Out"),(HIT+2,.1,"Sine Out"),(HIT+60,0)),
        Brightness=stage.LOOK((0,0),(CLOUD,0,"Sine InOut"),(CLOUD+30,-.1),(ZAP,-.1),(ZAP+1,.12,"Sine Out"),(ZAP+10,.02),(FULL,.02),(FULL+1,.1,"Sine Out"),(FULL+8,.02),(FLASH-1,.02),(FLASH,.16,"Sine Out"),(HIT-1,.04),(HIT+1,.06,"Sine Out"),(HIT+26,-.02),(HIT+80,0)),
        Contrast=stage.LOOK((0,0),(CLOUD,0,"Sine InOut"),(CLOUD+30,.14),(HIT-1,.16,"Quad Out"),(HIT+2,.32,"Sine Out"),(HIT+60,0)),
        Tint=stage.LOOK((0,(1,1,1)),(CLOUD,(1,1,1),"Sine InOut"),(CLOUD+30,(.9,.9,1)),(HIT+2,(.94,.88,1),"Sine Out"),(HIT+70,(1,1,1))),
        Blur=stage.LOOK((0,0),(HIT,0),(HIT+2,9,"Sine Out"),(HIT+14,0)))
    cues={"12":["Gather"],str(UP):["Leap"],str(CLOUD):["Cloud"],str(ZAP):["Bolt","@Fighter/Right Arm/Shock","@Fighter/Torso/Crawl"],str(FULL):["Pulse","@Fighter/Right Arm/Shock2","@Fighter/Torso/Crawl2"],str(FLASH):["Flash"],str(DROP):["@Fighter/Torso/Ball"],str(HIT-1):["Fall"],str(HIT):["Smash"],str(int(land)):["Land"]}
    for j,t_ in enumerate(FORKS): cues.setdefault(str(t_),[]).append("Fork%d"%j)
    for j,t_ in enumerate(STRIKES): cues.setdefault(str(t_),[]).append("Strike%d"%j)
    s=S.scene("Thunder",0,END,cues,CamClip="ThunderCam",Look="Thunder",BloomSize=40,Bloom=.8); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","ThunderFighter",(x,3.,0.)); stage.person(S,s,"Other","ThunderOther",(x,3.,-D),"toward",grey=True)
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,STAR,RING,SMOKE,DOT,RAY="284205403","14221498728","92824085650493","106849384492572","13887114225","14128173698"; VI=["e8d8ff","9a5cff","3a10b0"]; ASH=["8c8896","4a4656"]
    violet=lambda r,g,b:(min(1.,.25*r+.5*b),.38*g+.05*b,b); on=dict(locked=True,ori="FC")
    src=next(r for r in S.rbx.load(os.path.expanduser("~/Downloads/lightningblasts.rbxm"))[0] if r.name=="Thunder"); shock=src.find("ShockImpact"); elec=lambda d,e:"ightning" in e.name or e.name in("Charge1","Electric")
    p=at("Gather",(0,.15,-1.6),(12,.2,12)); e=E(p,"In",RAY,(.3,.5),[(0,0),(.5,1.6),(1,0)],ASH,B=1,tr=(.35,1,fx.EVEN),ori="PAR",rot=90,sq=2.4,spd=(12,18),n=0,dur=.25,rate=60,env=.6); e.props.update(ShapeInOut=1,ShapeStyle=1,Shape=2)      # the wind-up pulls the dust in (the pull from Tidal Heel, in ash)
    p=at("Leap",(0,.12,-2.2)); E(p,"Dust",SMOKE,(.5,1.1),Gr(.8,4.5,.2,.6),ASH,B=1,tr=(.3,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(14,50),spread=(12,180),drag=4,flip="4x4",n=22,env=1); E(p,"Ring",RING,.45,Gr(2,23,.16,.5),["d0ccdc"],B=1,tr=(.25,1,fx.EVEN),rot=(0,360),n=2)
    # ---- 34: a dark lid over them
    p=at("Cloud",(0,31,-4)); E(p,"Storm","11355845008",(1.6,2.4),Gr(6,20,.3,.75),["9a96b4","5c587c"],B=1,tr=[(0,1),(.2,.05),(.7,.2),(1,1)],rot=(0,360),spin=(-10,10),ori="FC",disc=True,dir="Front",spd=(6,34),spread=(8,180),drag=2,flip="8x8",n=26,env=5,dur=2.2,rate=9)
    E(p,"Inside","11381706270",(.18,.4),(13,17,fx.EVEN),["d8b8ff","8a40ff"],B=2.4,LE=1,tr=[(0,.1),(1,.9)],rot=(0,360),ori="FC",disc=True,dir="Front",spd=(4,26),spread=(8,180),flip="4x4",n=3,dur=2.5,rate=15,env=4,z=2)
    stage.adapt(S,[q for q in stage.layers(S,src.find("Clouds")) if q[2].name.startswith("Lightning")],p,size=1.3,hue=violet); 
    for q in p.children[-2:]: q.props["AttributesSerialize"]=S.rbxw.attrs(EmitCount=1,EmitDelay=.1,EmitDuration=2.5); q.props["Rate"]=6.
    def bolt(c,a,b_,w,life,k=1.,a1=None,dark=True):
        a0=A(c,"a",a); a1=a1 or A(c,"b",b_)
        if not dark:      # a fork: only the bright layers, and the white one does not thin to a hair (with the dark layer they read as thin black lines)
            fx.beam(c,"Violet","12385355989",a0,a1,((w*1.6,w*.8),(w*1.2,w*.5)),life,VI[1:],S.tbeam,B=8*k,LE=.4,z=.2,texlen=.5,speed=7,tr=[(0,0,0),(1,0,0)],fade=2.); fx.beam(c,"White","10362243977",a0,a1,((w,w*.5),(w*.8,w*.4)),life,["ffffff","d8c0ff"],S.tbeam,B=9*k,LE=.8,z=.5,texlen=1.4,speed=9,tr=[(0,0,0),(1,0,0)],fade=2.); fx.beam(c,"Glow","6578829503",a0,a1,((w*4,w*2),(w*3,w)),life,["8a40ff"],S.tbeam,B=1.6,LE=1,z=-.2,texlen=.6,speed=5,tr=[(0,.4,0),(1,.4,0)],fade=2.); return
        fx.beam(c,"Dark","6578829503",a0,a1,((w*2.6,w),(w*2.2,w*.6)),life,["0c0618"],S.tbeam,B=0,LE=0,z=-.5,texlen=1.2,speed=3,tr=[(0,0,0),(1,0,0)],fade=2.); fx.beam(c,"Violet","12385355989",a0,a1,((w*1.5,w*.4),(w*1.2,w*.2)),life,VI[1:],S.tbeam,B=8*k,LE=.2,z=.2,texlen=.5,speed=7,tr=[(0,0,0),(1,0,0)],fade=2.)
        fx.beam(c,"White","10362243977",a0,a1,((w,.1),(w*.8,.1)),life*.8,["ffffff","d8c0ff"],S.tbeam,B=9*k,LE=.7,z=.5,texlen=1.4,speed=9,tr=[(0,0,0),(1,0,0)],fade=2.); fx.beam(c,"Glow","6578829503",a0,a1,((w*5,w*2),(w*4,w)),life,["6a20ff"],S.tbeam,B=1.4,LE=1,z=-.2,texlen=.6,speed=5,tr=[(0,.45,0),(1,.45,0)],fade=2.)
    # ---- 66: the first bolt, onto the fist
    # ---- ZAP: the bolt catches the raised fist and STAYS on it until FULL: he hangs from it (Thor's ultimate: bolts into the raised weapon)
    arm=me.find("Right Arm"); hold=(FULL-ZAP)/60; heavy=(FLASH-FULL)/60
    c=at("Bolt",(0,0,0)); bolt(c,(-7,33,-1),FZ,2.8,.22,1.2); end=A(arm,"BoltEnd",(0,-1.1,0)); bolt(c,(-3,31,-3),None,1.6,.5,1.,a1=end)
    srng=np.random.RandomState(5)
    for j,t_ in enumerate(STRIKES): bolt(at("Strike%d"%j,(0,0,0)),(float(srng.uniform(-8,8)),float(srng.uniform(30,33)),float(srng.uniform(-9,1))),None,float(srng.uniform(1.7,2.4)),.2,1.1,a1=end)
    h=A(c,"Fist",FZ); E(h,"Flash",GLOW,.16,[(0,3),(.3,13),(1,2)],["f0e4ff","7a30ff"],B=3,LE=1,tr=gone,ori="FC",z=1); E(h,"Star",STAR,.2,[(0,4),(.3,11),(1,0)],["e8d8ff"],B=4,LE=1,ori="FC",rot=20,z=1.4)
    # the charge on the fist, small while it builds
    g=A(arm,"Shock",(0,-1,0)); stage.adapt(S,stage.layers(S,shock,elec),g,size=.28,hue=violet,count=.7)
    for q in g.children: q.props["LockedToPart"]=True
    E(g,"Arc","13780092154",(.1,.2),(1.4,2.0,fx.EVEN),VI,B=8,LE=.4,rot=(0,360),flip="4x4",n=2,dur=hold,rate=18,env=.5,z=.6,**on); E(g,"Core",GLOW,.42,[(0,2.6),(.2,4.0),(1,2.6)],["8a40ff"],B=2,LE=1,z=.3,n=1,dur=hold,rate=3.,**on); E(g,"Halo",GLOW,.5,[(0,4.5),(.5,6.),(1,4.5)],["6a30e0"],B=1,LE=1,tr=[(0,1),(.2,.55),(.8,.55),(1,1)],z=-.3,n=1,dur=hold,rate=2.4,**on); E(g,"Hot",GLOW,.3,[(0,.6),(.3,1.1),(1,.6)],["ffffff"],B=4,LE=1,z=.5,n=1,dur=hold,rate=4,**on)
    t=A(me.find("Torso"),"Crawl"); E(t,"Arc","13780092154",(.1,.22),(2.2,3.6,fx.EVEN),VI,B=7,LE=.3,rot=(0,360),flip="4x4",n=1,dur=hold,rate=8,env=.8,z=1.2,**on); E(t,"Speck",DOT,(.3,.6),[(0,0),(.1,.22),(1,0)],VI,B=8,LE=.5,ori="FC",spd=(4,16),spread=(180,180),drag=3,n=10,dur=.35,rate=40,env=.1)
    # ---- FULL: fully charged. A pulse in the air, then the fist and the whole body crackle harder until the flash
    p=at("Pulse",FF); E(p,"Flash",GLOW,.18,[(0,3),(.3,15),(1,2)],["f0e4ff","7a30ff"],B=3,LE=1,tr=gone,ori="FC",z=1); E(p,"Star",STAR,.22,[(0,4),(.3,13),(1,0)],["e8d8ff"],B=4,LE=1,ori="FC",rot=20,z=1.4); E(p,"Ring",RING,.4,Gr(2,20,.16,.5),["e8d8ff","7a30ff"],B=2,LE=.3,tr=(.1,1,fx.EVEN),rot=(0,360),ori="FC")
    stage.adapt(S,[l for l in stage.layers(S,shock) if l[2].name in("Crescent","Wind","Flash")],A(p,"K"),size=.5,hue=violet)
    g2=A(arm,"Shock2",(0,-1,0)); stage.adapt(S,stage.layers(S,shock,elec),g2,size=.46,hue=violet)
    for q in g2.children: q.props["LockedToPart"]=True
    E(g2,"Arc","13780092154",(.1,.2),(2.4,3.4,fx.EVEN),VI,B=8,LE=.4,rot=(0,360),flip="4x4",n=3,dur=heavy,rate=34,env=.5,z=.6,**on); E(g2,"Core",GLOW,.42,[(0,2.0),(.2,3.4),(1,2.0)],["8a40ff"],B=2,LE=1,z=.3,n=1,dur=heavy,rate=3,**on); E(g2,"Hot",GLOW,.3,[(0,.9),(.3,1.5),(1,.9)],["ffffff"],B=4,LE=1,z=.5,n=1,dur=heavy,rate=4,**on)
    t2=A(me.find("Torso"),"Crawl2"); E(t2,"Arc","13780092154",(.1,.22),(2.6,4.2,fx.EVEN),VI,B=7,LE=.3,rot=(0,360),flip="4x4",n=2,dur=heavy,rate=30,env=.8,z=1.2,**on); E(t2,"Speck",DOT,(.3,.6),[(0,0),(.1,.22),(1,0)],VI,B=8,LE=.5,ori="FC",spd=(4,16),spread=(180,180),drag=3,n=10,dur=heavy,rate=40,env=.1)
    # forks: short bolts from where the fist is to a point a few studs off, each in its own direction
    frng=np.random.RandomState(11)
    for j,t_ in enumerate(FORKS):
        big=t_>=FULL; ang,el=frng.uniform(0,6.28),frng.uniform(-.6,.25); R_=frng.uniform(8,13) if big else frng.uniform(6,10); p0=np.array(fist(t_)); p1=p0+R_*np.array([np.cos(ang)*np.cos(el),np.sin(el),np.sin(ang)*np.cos(el)])
        bolt(at("Fork%d"%j,(0,0,0)),tuple(p0),tuple(float(v) for v in p1),1.3 if big else 1.0,.16,1.3,dark=False)
    # ---- FLASH: one flash before he lets go (the reference's screen-wide rays), and a ball of glow round the falling body
    p=at("Flash",FL); E(p,"Flash",GLOW,.14,[(0,3),(.3,11),(1,2)],["ffffff","b890ff"],B=2,LE=1,tr=[(0,.3),(1,1)],ori="FC",z=1); E(p,"Star",STAR,.2,[(0,5),(.3,18),(1,0)],["f4ecff"],B=4,LE=1,ori="FC",rot=20,z=1.4); E(p,"Streak",RAY,(.12,.26),[(0,0),(.2,2.2),(1,0)],VI,B=6,LE=.6,ori="PAR",rot=90,sq=3,spd=(70,150),spread=(180,180),drag=3,n=20,env=.6)
    tb=A(me.find("Torso"),"Ball"); E(tb,"Glow",GLOW,.16,[(0,6),(.5,9),(1,5)],["f0e4ff","8a40ff"],B=2,LE=1,tr=[(0,.2),(1,1)],z=-1,**on)
    # ---- 89: the second bolt is the fighter
    c=at("Fall",(0,0,0)); bolt(c,(-2.5,31,-5),(FH[0],.1,FH[2]),3.2,.26,1.1)
    p=at("Smash",(FH[0],.2,FH[2])); q=A(p,"Shock"); stage.adapt(S,[l for l in stage.layers(S,shock) if l[2].name not in("Smoke2","Ground3","Specs1","Specs2","Specs")],q,size=1.5,hue=lambda r,g_,b_:violet(r,g_,b_) if b_>r+.05 else (r,g_,b_))
    u=A(p,"Up",(0,2.4,0)); E(u,"White",GLOW,.1,Gr(4,14,.2,.6),["f4ecff","8a40ff"],B=1.6,LE=1,tr=[(0,0),(.4,.35),(1,1)],ori="FC",z=2)
    E(q,"Light",GLOW,.5,Gr(18,70,.15,.5),["8040ff","2a0890"],B=1,LE=.5,tr=(.45,1,fx.EVEN)); E(q,"Ring",RING,.5,Gr(6,88,.14,.5),["e8d8ff","7a30ff"],B=2,LE=.3,tr=(.1,1,fx.EVEN),rot=(0,360),spin=170,n=2,env=3)
    for tx,sz,li in(("13782885260",34,.5),("11492870634",24,.4),("13393405731",28,.45)): E(q,"Floor",tx,li,Gr(sz*.48,sz*1.6,.14,.5),VI[1:],B=2.6,LE=0,tr=[(0,0),(.6,.1),(1,1)],rot=(0,360),flip="4x4",n=1,env=3,z=.3)
    E(q,"Ground","109477912447315",2.4,Gr(14,42,.07,.2),["8a86a0","4a4658"],B=1,tr=[(0,0),(.8,.1),(1,1)],rot=(0,360),z=.1); E(q,"Branches","332491482",(.22,.42),Gr(22,72,.12,.4),["f0e4ff","a060ff"],B=1.6,LE=.6,tr=(.1,1,fx.EVEN),rot=(0,360),n=2,env=5,z=.4); E(u,"Storm","11355845008",(.9,1.5),Gr(4,13,.16,.5),["8a84ac","4c4668"],B=1,tr=[(0,.1),(.5,.35),(1,1)],rot=(0,360),ori="FC",spd=(14,50),spread=(80,80),drag=3.6,flip="8x8",n=7,env=3,z=-8); E(u,"Streak",RAY,(.15,.35),[(0,0),(.2,1.8),(1,0)],VI,B=6,LE=.6,ori="PAR",rot=90,sq=3,spd=(90,190),spread=(80,80),drag=3,n=26,env=.7)
    E(q,"Dust",SMOKE,(.6,1.4),Gr(1.4,7,.18,.55),ASH,B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(50,140),spread=(10,180),drag=4.2,flip="4x4",n=24,env=1.6)
    rng=np.random.RandomState(7)
    for j in range(16):
        e=rng.uniform(0,6.28); r0,r1,h_,z_=rng.uniform(1,2.5),rng.uniform(8,16),rng.uniform(8,18),float(rng.uniform(.4,1.2)); w=lambda r,y:(float(np.cos(e))*r,y,float(np.sin(e))*r)
        l=fx.ribbon(p,"Lump",[w(r0,0),w(r0+1,h_),w(r1-2,h_),w(r1,-1.5)],[],float(rng.uniform(.7,1.1)),.2,S.ttrail,A,P); k=l.find("Piece"); k.props.update(Transparency=0.,Color3uint8=(.31,.3,.34),Material=816); k.props["size"]=(z_,z_*.7,z_*.85)
    E(q,"After","13780092154",(.1,.25),(2,4,fx.EVEN),VI,B=7,LE=.3,ori="FC",rot=(0,360),flip="4x4",n=0,dur=1.1,rate=13,env=1,spd=(6,26),spread=(90,90),disc=True,z=.4)
    p=at("Land",(3,.2,-D-17)); E(p,"Dust",SMOKE,(.5,1.1),Gr(.8,4.5,.2,.6),ASH,B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(8,30),spread=(14,180),drag=4,flip="4x4",n=12,env=1)
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); act.check(b[:60],"other")
