"""Thunder Fall (plans/03 Thunder Fall - retime.md, "Thrown away; rebuild plan", 2026-12-06): a planted crouch and a launch the floor answers, a level hang
with ONE steady ball of energy growing on the raised fist, a front flip that throws him down with a boom of its own, the fist into the floor.
Bodies and camera are keyed in Eclipse Animator ("Thunder in Eclipse.rbxl"); this file only reads them and places effects from the owner's lightningblasts download.
The versions before this one are out/fx_thunder_before_retime.py and out/fx_thunder_before_rework.py (both dropped, not built on)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, eclipse
CLOUD,GATHER,UP,TOPF,FULL,GO,HIT,END=6,12,30,44,118,132,158,204      # attempt 2 of the rebuild: the flip and the fall are one dive from GO to HIT
X,D=-460.,15.
PLACE="Thunder in Eclipse.rbxl"
FOOT=np.array([0,3.,0])
def actors():
    a,b=eclipse.clip(PLACE,"Fighter")[:END+1],eclipse.clip(PLACE,"Target")[:END+1]; a=a+[a[-1]]*(END+1-len(a)); b=b+[b[-1]]*(END+1-len(b)); fly=act.thrown(HIT+5,(3,17),up=8,fall=105,spin=90)      # the blow sinks in for five frames before the target leaves the floor
    b=[w if fly(t) is None else {p:fly(t)@m for p,m in w.items()} for t,w in enumerate(b)]; return a,b,fly.land
def camera(shake=()):
    """the camera as it was keyed in Eclipse (a StringValue the keying session wrote from Cam.read: x,y,z and the nine turn numbers, then the lens), plus the shakes"""
    import rbx
    ws=next(r for r in rbx.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..",PLACE))[0] if r.cls=="Workspace"); v=next(c for c in ws.children if c.name=="ThunderCam").props["Value"]
    v=v.decode() if isinstance(v,bytes) else v; rows=[[float(q) for q in r.split(",")] for r in v.split(";")]; rows=rows+[rows[-1]]*(END+1-len(rows)); out=[]; fov=[]
    for i,r in enumerate(rows[:END+1]):
        e=np.array(r[:3])
        for f0,size,half in shake:
            if i>=f0: e=e+np.array([np.sin(i*1.9),np.sin(i*2.7+1),np.sin(i*2.3+2)])*size*.5**((i-f0)/half)
        out.append([round(float(q),4) for q in [*e,*r[3:12]]]); fov.append(r[12])
    return {"CamPart":out},fov
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; gone=(0,1,fx.EVEN); I=S.I
    a,b,land=actors(); S.clips["ThunderFighter"],S.clips["ThunderOther"]=act.rows(a),act.rows(b); S.clips["ThunderCam"],fov=camera(shake=[(UP,.28,6),(GO,.3,6),(HIT,.85,9)])
    fist=lambda t: tuple(float(q) for q in FOOT+(a[t]["Right Arm"]@[0,-1.,0,1])[:3]); chest=lambda t: tuple(float(q) for q in FOOT+a[t]["Torso"][:3,3]); FH=fist(HIT+1)
    S.looks["Thunder"]=dict(Fov=stage.LOOK(*[(t,fov[t]) for t in range(END+1)]),
        Saturation=stage.LOOK((0,0),(CLOUD,0,"Sine InOut"),(CLOUD+30,-.25),(HIT-1,-.3,"Quad Out"),(HIT+2,.1,"Sine Out"),(END,0)),
        Brightness=stage.LOOK((0,0),(CLOUD,0,"Sine InOut"),(CLOUD+30,-.03),(GO-1,-.02),(GO,.06,"Sine Out"),(GO+8,0),(HIT-1,.02),(HIT+1,.05,"Sine Out"),(HIT+40,.03),(END,0)),
        Contrast=stage.LOOK((0,0),(CLOUD,0,"Sine InOut"),(CLOUD+30,.14),(HIT-1,.16,"Quad Out"),(HIT+2,.32,"Sine Out"),(END,0)),
        Tint=stage.LOOK((0,(1,1,1)),(CLOUD,(1,1,1),"Sine InOut"),(CLOUD+30,(.9,.9,1)),(HIT+2,(.94,.88,1),"Sine Out"),(END,(1,1,1))),
        Blur=stage.LOOK((0,0),(HIT,0),(HIT+2,9,"Sine Out"),(HIT+14,0)))
    cues={str(CLOUD):["Cloud"],str(GATHER):["Gather"],str(UP):["Leap"],str(TOPF):["Stream","@Fighter/Right Arm/Ball"],str(GO):["Release"],str(HIT-1):["Fall"],str(HIT):["Smash"],str(int(land)):["Land"]}
    s=S.scene("Thunder",0,END,cues,CamClip="ThunderCam",Look="Thunder",BloomSize=40,Bloom=.8); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","ThunderFighter",(x,3.,0.)); stage.person(S,s,"Other","ThunderOther",(x,3.,-D),"toward",grey=True)
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,STAR,RING,SMOKE,DOT,RAY="284205403","14221498728","92824085650493","106849384492572","13887114225","14128173698"; VI=["e8d8ff","9a5cff","3a10b0"]; ASH=["8c8896","4a4656"]
    violet=lambda r,g,b:(min(1.,.25*r+.5*b),.38*g+.05*b,b); on=dict(locked=True,ori="FC")
    src=next(r for r in S.rbx.load(os.path.expanduser("~/Downloads/lightningblasts.rbxm"))[0] if r.name=="Thunder"); shock=src.find("ShockImpact")
    named=lambda *names: [l for l in stage.layers(S,shock) if l[2].name in names]
    arm=me.find("Right Arm")
    # ---- the wind-up pulls the dust in; the launch: the floor answers (dust burst, ring, the pack's rocks and wind at his feet)
    p=at("Gather",(0,.15,0),(12,.2,12)); e=E(p,"In",RAY,(.3,.5),[(0,0),(.5,1.6),(1,0)],ASH,B=1,tr=(.35,1,fx.EVEN),ori="PAR",rot=90,sq=2.4,spd=(12,18),n=0,dur=.28,rate=60,env=.6); e.props.update(ShapeInOut=1,ShapeStyle=1,Shape=2)
    p=at("Leap",(0,.12,0)); E(p,"Dust",SMOKE,(.5,1.2),Gr(1.,6.,.2,.6),ASH,B=1,tr=(.3,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(20,64),spread=(12,180),drag=4,flip="4x4",n=28,env=1); E(p,"Ring",RING,.45,Gr(2,30,.16,.5),["e4e0f0"],B=1,tr=(.2,1,fx.EVEN),rot=(0,360),n=2)
    E(p,"Ground","109477912447315",2.0,Gr(5,13,.07,.2),["8a86a0","4a4658"],B=1,tr=[(0,0),(.8,.1),(1,1)],rot=(0,360),z=.1); stage.adapt(S,named("Rocks","Wind","SparkDebris"),A(p,"K"),size=.5)
    # ---- the cloud gathers while he winds up and stays until he has landed
    p=at("Cloud",(0,31,-5)); E(p,"Storm","11355845008",(1.6,2.4),Gr(6,20,.3,.75),["9a96b4","5c587c"],B=1,tr=[(0,1),(.2,.05),(.7,.2),(1,1)],rot=(0,360),spin=(-10,10),ori="FC",disc=True,dir="Front",spd=(6,34),spread=(8,180),drag=2,flip="8x8",n=26,env=5,dur=2.2,rate=9)
    E(p,"Inside","11381706270",(.18,.4),(13,17,fx.EVEN),["d8b8ff","8a40ff"],B=2.4,LE=1,tr=[(0,.1),(1,.9)],rot=(0,360),ori="FC",disc=True,dir="Front",spd=(4,26),spread=(8,180),flip="4x4",n=1,dur=2.5,rate=5,env=4,z=2)
    def line(c,a0,a1,w,life,k=1.,glow=4.):
        """one unbroken line of lightning between two attachments that keeps its width for its whole life"""
        fx.beam(c,"Violet","12385355989",a0,a1,((w*1.6,w*1.6),(w*1.2,w*1.2)),life,VI[1:],S.tbeam,B=8*k,LE=.4,z=.2,texlen=.5,speed=7,tr=[(0,.1,0),(1,.1,0)],fade=2.)
        fx.beam(c,"White","10362243977",a0,a1,((w,w),(w*.8,w*.8)),life,["ffffff","d8c0ff"],S.tbeam,B=9*k,LE=.8,z=.5,texlen=1.4,speed=9,tr=[(0,0,0),(1,0,0)],fade=2.)
        fx.beam(c,"Glow","6578829503",a0,a1,((w*glow,w*glow),(w*glow*.8,w*glow*.8)),life,["8a40ff"],S.tbeam,B=1.6,LE=1,z=-.2,texlen=.6,speed=5,tr=[(0,.45,0),(1,.45,0)],fade=2.)
    # ---- TOPF: one thin stream from the cloud to the raised fist feeds the ball until he throws himself down. No strikes, no forks, no pulsing.
    c=at("Stream",(0,0,0)); end=A(arm,"StreamEnd",(0,-1.3,0)); line(c,A(c,"a",(-2,31,-6)),end,.55,(GO-TOPF)/60)
    # ---- the ball: ONE particle per layer that lives from the catch to the landing, so it cannot flicker. It grows smoothly until FULL, then holds its size.
    life=(HIT-TOPF)/60; full=(FULL-TOPF)/(HIT-TOPF); g=A(arm,"Ball",(0,-1.3,0)); sw=next(e for _,_,e in stage.layers(S,shock) if e.name=="Charge1"); swirl="".join(ch for ch in str(sw.props["Texture"]) if ch.isdigit())
    ball=lambda size,t0=.04: dict(tr=[(0,1),(t0,size),(.96,size),(1,1)])
    # attempt 1 was a white spiky blob bigger than his chest: now a violet sphere about his torso's size with a small white heart, a slow turn you can see, and a steady flow of specks drawn in
    E(g,"Shell",GLOW,life,[(0,.8),(full,3.6),(1,3.8)],["8a4cff","4a18c8"],B=1.,LE=.8,z=-.2,n=1,**ball(.3),**on)
    E(g,"Swirl",swirl,life,[(0,.5),(full,2.6),(1,2.8)],["c8a8ff","7a3cf0"],B=1.4,LE=.4,spin=110,z=.1,n=1,**ball(.35),**on)
    E(g,"Core",GLOW,life,[(0,.25),(full,1.1),(1,1.2)],["ffffff","e0d0ff"],B=2.4,LE=1,z=.4,n=1,**ball(.1),**on)
    E(g,"In",DOT,(.35,.5),[(0,.22),(1,0)],VI,B=5,LE=.6,ori="FC",spd=(-9,-6),spread=(180,180),n=0,dur=life*.86,rate=38,env=3.2,z=.2,locked=True)
    # ---- GO: the release has a boom of its own: a ring of pressure and wind in the air where he was
    p=at("Release",chest(GO)); E(p,"Ring",RING,.4,Gr(2,26,.16,.5),["ffffff","c8b0ff"],B=2,LE=.3,tr=(.1,1,fx.EVEN),rot=(0,360),ori="FC",n=2,env=2); E(p,"Streak",RAY,(.12,.26),[(0,0),(.2,2.2),(1,0)],["ffffff","c8b0ff"],B=5,LE=.6,ori="PAR",rot=90,sq=3,spd=(70,150),spread=(180,180),drag=3,n=18,env=.6)
    stage.adapt(S,named("Wind","Crescent"),A(p,"K"),size=.6)
    # ---- the fall is a bolt from the cloud to where the fist lands
    c=at("Fall",(0,0,0)); line(c,A(c,"a",(-2.5,31,-7)),A(c,"b",(FH[0],.1,FH[2])),1.5,.2,1.,glow=2.5)
    # ---- HIT: the fist goes into the floor. The pack's whole shock, wide, with lumps of ground
    p=at("Smash",(FH[0],.2,FH[2])); q=A(p,"Shock"); stage.adapt(S,[l for l in stage.layers(S,shock) if l[2].name not in("Smoke2","Ground3","Specs1","Specs2","Specs")],q,size=1.5,hue=lambda r,g_,b_:violet(r,g_,b_) if b_>r+.05 else (r,g_,b_))
    u=A(p,"Up",(0,2.4,0)); E(u,"White",GLOW,.1,Gr(3,8,.2,.6),["f4ecff","8a40ff"],B=1.2,LE=1,tr=[(0,.35),(.4,.6),(1,1)],ori="FC",z=-1)
    E(q,"Light",GLOW,.5,Gr(18,70,.15,.5),["8040ff","2a0890"],B=1,LE=.5,tr=(.45,1,fx.EVEN)); E(q,"Ring",RING,.5,Gr(6,88,.14,.5),["ffffff","d8c8ff"],B=2,LE=.3,tr=(.1,1,fx.EVEN),rot=(0,360),spin=170,n=2,env=3)
    for tx,sz,li in(("13782885260",34,.5),("11492870634",24,.4),("13393405731",28,.45)): E(q,"Floor",tx,li,Gr(sz*.48,sz*1.6,.14,.5),VI[1:],B=2.6,LE=0,tr=[(0,0),(.6,.1),(1,1)],rot=(0,360),flip="4x4",n=1,env=3,z=.3)
    E(q,"Ground","109477912447315",2.4,Gr(14,42,.07,.2),["8a86a0","4a4658"],B=1,tr=[(0,0),(.8,.1),(1,1)],rot=(0,360),z=.1); E(q,"Branches","332491482",(.22,.42),Gr(22,72,.12,.4),["f0e4ff","a060ff"],B=1.6,LE=.6,tr=(.1,1,fx.EVEN),rot=(0,360),n=2,env=5,z=.4); E(u,"Storm","11355845008",(.9,1.5),Gr(4,13,.16,.5),["8a84ac","4c4668"],B=1,tr=[(0,.1),(.5,.35),(1,1)],rot=(0,360),ori="FC",spd=(14,50),spread=(80,80),drag=3.6,flip="8x8",n=4,env=3,z=-8); E(u,"Streak",RAY,(.15,.35),[(0,0),(.2,1.8),(1,0)],VI,B=6,LE=.6,ori="PAR",rot=90,sq=3,spd=(90,190),spread=(80,80),drag=3,n=26,env=.7)
    E(q,"Dust",SMOKE,(.6,1.4),Gr(1.4,7,.18,.55),ASH,B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(50,140),spread=(10,180),drag=4.2,flip="4x4",n=24,env=1.6)
    rng=np.random.RandomState(7)
    for j in range(16):
        e=rng.uniform(0,6.28); r0,r1,h_,z_=rng.uniform(1,2.5),rng.uniform(8,16),rng.uniform(8,18),float(rng.uniform(.4,1.2)); w=lambda r,y:(float(np.cos(e))*r,y,float(np.sin(e))*r)
        l=fx.ribbon(p,"Lump",[w(r0,0),w(r0+1,h_),w(r1-2,h_),w(r1,-1.5)],[],float(rng.uniform(.7,1.1)),.2,S.ttrail,A,P); k=l.find("Piece"); k.props.update(Transparency=0.,Color3uint8=(.31,.3,.34),Material=816); k.props["size"]=(z_,z_*.7,z_*.85)
    E(q,"After","13780092154",(.1,.25),(2,4,fx.EVEN),VI,B=7,LE=.3,ori="FC",rot=(0,360),flip="4x4",n=0,dur=1.1,rate=13,env=1,spd=(6,26),spread=(90,90),disc=True,z=.4)
    p=at("Land",(3,.2,-D-17)); E(p,"Dust",SMOKE,(.5,1.1),Gr(.8,4.5,.2,.6),ASH,B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(8,30),spread=(14,180),drag=4,flip="4x4",n=12,env=1)
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); act.check(b[:60],"other")
