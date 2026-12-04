"""Thunder Fall (plans/03): catch a bolt in the air, come down as the next one. From the owner's lightningblasts download."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage
UP,ZAP,DROP,HIT,END=27,66,84,90,240
X,D,TOP=-460.,9.6,15.
G=dict(yaw=0,up=(0,1,0),pos=(0,-.03,0),face=(0,2))
MOVES=[
 dict(at=16,s=1.35,pose=dict(up=(0,1,-.34),pos=(0,-.95,.1),R=(1.95,-1.5,1.35),L=(-1.95,-1.5,1.35),face=(0,-14))),
 dict(at=UP+1,s=.7,pose=dict(up=(0,1,.04),pos=(0,.05,0),R=(1.15,2.5,-.35),L=(-1.75,-.9,-.55),face=(0,-28)),via=dict(R=(1.7,.4,-1.5)),lag=dict(R=-1.5,L=2)),
 dict(at=52,s=2.1,pose=dict(up=(.05,1,.1),R=(.95,2.55,-.25),L=(-2.25,.05,.3),face=(0,-26))),
 dict(at=ZAP+1,s=.42,pose=dict(up=(.05,1,.26),L=(-2.5,.5,.55),face=(0,-34))),
 # curls the other way: this is the still moment
 dict(at=76,s=1.2,pose=dict(yaw=-34,up=(0,1,-.12),R=(1.5,2.1,1.35),L=(-.75,.1,-2.25),face=(0,26)),via=dict(R=(1.6,2.5,.4),L=(-2.3,.0,-1.2))),
 dict(at=DROP+2,s=.5,pose=dict(yaw=20,up=(0,1,-.75),R=(.7,-1.0,-2.6),L=(-2.2,.9,.9),face=(0,10)),via=dict(R=(1.5,1.6,-1.6))),
 dict(at=HIT+1,s=.5,hard=1.2,pose=dict(yaw=38,up=(0,1,-.42),pos=(0,-1.45,-.1),R=(.35,-2.85,-1.65),L=(-2.05,.0,1.35),face=(8,26)),lag=dict(R=-1,L=2.5,face=2)),
 dict(at=122,s=1.8,pose=dict(up=(0,1,-.36),L=(-2.1,-.45,1.1))),
 dict(at=166,s=2.6,pose=dict(yaw=6,up=(0,1,0),pos=(0,-.05,0),R=(1.62,-1.2,-.1),L=(-1.65,-1.2,0),face=(-6,2)),lag=dict(R=5)),
]
FALLS={1:[(.5,.15,0),(.85,1.25,HIT,UP),(.55,.3,172,154)],-1:[(-.5,-.1,0),(-.75,-1.05,HIT,UP),(-.5,-.35,186,170)]}
def path(t):
    if t<UP: return None
    m=np.eye(4)
    if t<DROP: u=min((t-UP)/30.,1.); y=TOP*(1-(1-u)**2.7)+.35*np.sin((t-57)*.09)*(t>57); z=-3.4*act.smooth((t-UP)/42.)
    else: u=min((t-DROP)/(HIT-DROP),1.); y=(TOP+.3)*(1-u**1.7); z=-3.4-2.4*u
    m[1,3]=y; m[2,3]=z; return m
THEM=[dict(at=34,s=1.6,pose=dict(up=(0,1,.06),face=(0,-34),R=(1.75,-1.0,-.3),L=(-1.75,-1.0,-.35))),dict(at=72,s=1.6,pose=dict(up=(0,1,.1),pos=(0,-.1,.15),face=(0,-42))),
 dict(at=HIT-1,s=.7,pose=dict(up=(0,1,-.05),pos=(0,-.3,.1),R=(1.3,1.0,-1.5),L=(-1.2,1.1,-1.5),face=(0,6))),dict(at=HIT+5,s=.6,pose=dict(up=(0,1,.2),pos=(0,0,0),R=(2.5,.6,-.2),L=(-2.5,.4,0),face=(0,-24)),lag=dict(R=2,L=2.5))]
def actors():
    a=act.body(G,MOVES,END,FALLS,turn=.35,air={1:(UP+1,HIT),-1:(UP+1,HIT)},root=path)
    fly=act.thrown(HIT+2,(3,17),up=8,fall=105,spin=90); b=act.body({},THEM,END,{1:[(.55,.35,0)],-1:[(-.55,0,0)]},root=fly)
    return a,b,fly.land
CAM=[(0,(9.0,1.6,-4.6),(0,3.1,-3.6),-2),(22,(8.4,1.4,-4.6),(0,2.8,-3.0),-3),(42,(7.6,5.0,-8.0),(.1,11.6,-2.4),-5),(58,(6.6,12.6,-9.2),(.2,17.9,-3.5),-8),(ZAP,(6.3,13.0,-8.8),(.3,18.6,-3.7),-9),(DROP,(5.2,13.4,-7.8),(.3,18.2,-3.6),-11),
     (DROP+1,(6.4,1.7,-17.0),(0,4.4,-6.6),4),(HIT,(6.3,1.6,-16.8),(0,3.4,-6.6),4),(HIT+7,(8.2,2.0,-20.6),(-.2,5.0,-6.4),-5),(128,(5.8,1.5,-16.4),(0,3.6,-6.6),-3),(END,(4.0,1.8,-13.6),(0,3.0,-6.4),0)]
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; gone=(0,1,fx.EVEN); I=S.I
    a,b,land=actors(); S.clips["ThunderFighter"],S.clips["ThunderOther"]=act.rows(a),act.rows(b); S.clips["ThunderCam"]=stage.camera(CAM,END+1,shake=[(ZAP,.18,5),(HIT,.75,9)])
    S.looks["Thunder"]=dict(Fov=stage.LOOK((0,52,"Sine InOut"),(48,60,"Sine InOut"),(DROP,50),(DROP+1,50),(HIT,48,"Quad Out"),(HIT+6,76,"Sine InOut"),(150,64,"Sine InOut"),(END,52)),
        Saturation=stage.LOOK((0,0),(34,0,"Sine InOut"),(62,-.25),(HIT-1,-.3,"Quad Out"),(HIT+2,.1,"Sine Out"),(150,0)),
        Brightness=stage.LOOK((0,0),(34,0,"Sine InOut"),(62,-.13),(ZAP,-.13),(ZAP+1,.12,"Sine Out"),(ZAP+10,-.13),(HIT-1,-.13),(HIT+1,.06,"Sine Out"),(HIT+26,-.02),(170,0)),
        Contrast=stage.LOOK((0,0),(34,0,"Sine InOut"),(62,.14),(HIT-1,.16,"Quad Out"),(HIT+2,.32,"Sine Out"),(150,0)),
        Tint=stage.LOOK((0,(1,1,1)),(34,(1,1,1),"Sine InOut"),(62,(.9,.9,1)),(HIT+2,(.94,.88,1),"Sine Out"),(160,(1,1,1))),
        Blur=stage.LOOK((0,0),(HIT,0),(HIT+2,9,"Sine Out"),(HIT+14,0)))
    cues={str(UP):["Leap"],"34":["Cloud"],str(ZAP):["Bolt","@Fighter/Right Arm/Shock","@Fighter/Torso/Crawl"],str(HIT-1):["Fall"],str(HIT):["Smash"],str(int(land)):["Land"]}
    s=S.scene("Thunder",0,END,cues,CamClip="ThunderCam",Look="Thunder",BloomSize=40,Bloom=.8); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","ThunderFighter",(x,3.,0.)); stage.person(S,s,"Other","ThunderOther",(x,3.,-D),"toward",grey=True)
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,STAR,RING,SMOKE,DOT,RAY="284205403","14221498728","92824085650493","106849384492572","13887114225","14128173698"; VI=["e8d8ff","9a5cff","3a10b0"]; ASH=["8c8896","4a4656"]
    violet=lambda r,g,b:(min(1.,.25*r+.5*b),.38*g+.05*b,b); on=dict(locked=True,ori="FC")
    src=next(r for r in S.rbx.load(os.path.expanduser("~/Downloads/lightningblasts.rbxm"))[0] if r.name=="Thunder"); shock=src.find("ShockImpact"); elec=lambda d,e:"ightning" in e.name or e.name in("Charge1","Electric")
    p=at("Leap",(0,.12,0)); E(p,"Dust",SMOKE,(.5,1.1),Gr(.8,4.5,.2,.6),ASH,B=1,tr=(.3,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(12,42),spread=(12,180),drag=4,flip="4x4",n=16,env=1); E(p,"Ring",RING,.45,Gr(2,18,.16,.5),["d0ccdc"],B=1,tr=(.25,1,fx.EVEN),rot=(0,360),n=2)
    # ---- 34: a dark lid over them
    p=at("Cloud",(0,31,-4)); E(p,"Storm","11355845008",(1.6,2.4),Gr(6,20,.3,.75),["9a96b4","5c587c"],B=1,tr=[(0,1),(.2,.05),(.7,.2),(1,1)],rot=(0,360),spin=(-10,10),ori="FC",disc=True,dir="Front",spd=(6,34),spread=(8,180),drag=2,flip="8x8",n=26,env=5,dur=.35,rate=30)
    E(p,"Inside","11381706270",(.18,.4),(13,17,fx.EVEN),["d8b8ff","8a40ff"],B=2.4,LE=1,tr=[(0,.1),(1,.9)],rot=(0,360),ori="FC",disc=True,dir="Front",spd=(4,26),spread=(8,180),flip="4x4",n=3,dur=.95,rate=15,env=4,z=2)
    stage.adapt(S,[q for q in stage.layers(S,src.find("Clouds")) if q[2].name.startswith("Lightning")],p,size=1.3,hue=violet); 
    for q in p.children[-2:]: q.props["AttributesSerialize"]=S.rbxw.attrs(EmitCount=1,EmitDelay=.1,EmitDuration=.8); q.props["Rate"]=6.
    def bolt(c,a,b_,w,life,k=1.):
        a0,a1=A(c,"a",a),A(c,"b",b_)
        fx.beam(c,"Dark","6578829503",a0,a1,((w*2.6,w),(w*2.2,w*.6)),life,["0c0618"],S.tbeam,B=0,LE=0,z=-.5,texlen=1.2,speed=3,tr=[(0,0,0),(1,0,0)],fade=2.); fx.beam(c,"Violet","12385355989",a0,a1,((w*1.5,w*.4),(w*1.2,w*.2)),life,VI[1:],S.tbeam,B=8*k,LE=.2,z=.2,texlen=.5,speed=7,tr=[(0,0,0),(1,0,0)],fade=2.)
        fx.beam(c,"White","10362243977",a0,a1,((w,.1),(w*.8,.1)),life*.8,["ffffff","d8c0ff"],S.tbeam,B=9*k,LE=.7,z=.5,texlen=1.4,speed=9,tr=[(0,0,0),(1,0,0)],fade=2.); fx.beam(c,"Glow","6578829503",a0,a1,((w*5,w*2),(w*4,w)),life,["6a20ff"],S.tbeam,B=1.4,LE=1,z=-.2,texlen=.6,speed=5,tr=[(0,.45,0),(1,.45,0)],fade=2.)
    # ---- 66: the first bolt, onto the fist
    c=at("Bolt",(0,0,0)); bolt(c,(-7,33,-1),(1.0,20.9,-3.5),2.6,.26,1.2); h=A(c,"Fist",(1.0,20.9,-3.5)); E(h,"Flash",GLOW,.16,[(0,3),(.3,13),(1,2)],["f0e4ff","7a30ff"],B=3,LE=1,tr=gone,ori="FC",z=1); E(h,"Star",STAR,.2,[(0,4),(.3,11),(1,0)],["e8d8ff"],B=4,LE=1,ori="FC",rot=20,z=1.4)
    arm=me.find("Right Arm"); g=A(arm,"Shock",(0,-1,0)); stage.adapt(S,stage.layers(S,shock,elec),g,size=.28,hue=violet,count=.7)
    for q in g.children: q.props["LockedToPart"]=True
    E(g,"Arc","13780092154",(.1,.2),(1.6,2.2,fx.EVEN),VI,B=8,LE=.4,rot=(0,360),flip="4x4",n=2,dur=.4,rate=26,env=.5,z=.6,**on); E(g,"Core",GLOW,.42,[(0,1.2),(.2,2.0),(1,1.2)],["8a40ff"],B=2,LE=1,z=.3,**on)
    t=A(me.find("Torso"),"Crawl"); E(t,"Arc","13780092154",(.1,.22),(2.2,3.6,fx.EVEN),VI,B=7,LE=.3,rot=(0,360),flip="4x4",n=1,dur=.4,rate=16,env=.8,z=1.2,**on); E(t,"Speck",DOT,(.3,.6),[(0,0),(.1,.22),(1,0)],VI,B=8,LE=.5,ori="FC",spd=(4,16),spread=(180,180),drag=3,n=10,dur=.35,rate=40,env=.1)
    # ---- 89: the second bolt is the fighter
    c=at("Fall",(0,0,0)); bolt(c,(-2.5,31,-5),(.3,.1,-7.3),3.2,.26,1.1)
    p=at("Smash",(.3,.2,-7.3)); q=A(p,"Shock"); stage.adapt(S,[l for l in stage.layers(S,shock) if l[2].name not in("Smoke2","Ground3","Specs1","Specs2","Specs")],q,size=.95,hue=lambda r,g_,b_:violet(r,g_,b_) if b_>r+.05 else (r,g_,b_))
    u=A(p,"Up",(0,2.4,0)); E(u,"White",GLOW,.1,Gr(4,14,.2,.6),["f4ecff","8a40ff"],B=1.6,LE=1,tr=[(0,0),(.4,.35),(1,1)],ori="FC",z=2)
    E(q,"Light",GLOW,.5,Gr(12,44,.15,.5),["8040ff","2a0890"],B=1,LE=.5,tr=(.45,1,fx.EVEN)); E(q,"Ring",RING,.5,Gr(4,56,.14,.5),["e8d8ff","7a30ff"],B=2,LE=.3,tr=(.1,1,fx.EVEN),rot=(0,360),spin=170,n=2,env=3)
    for tx,sz,li in(("13782885260",34,.5),("11492870634",24,.4),("13393405731",28,.45)): E(q,"Floor",tx,li,Gr(sz*.3,sz,.14,.5),VI[1:],B=2.6,LE=0,tr=[(0,0),(.6,.1),(1,1)],rot=(0,360),flip="4x4",n=1,env=3,z=.3)
    E(q,"Ground","109477912447315",2.4,Gr(9,27,.07,.2),["8a86a0","4a4658"],B=1,tr=[(0,0),(.8,.1),(1,1)],rot=(0,360),z=.1); E(q,"Branches","332491482",(.22,.42),Gr(14,46,.12,.4),["f0e4ff","a060ff"],B=1.6,LE=.6,tr=(.1,1,fx.EVEN),rot=(0,360),n=2,env=5,z=.4); E(u,"Storm","11355845008",(.9,1.5),Gr(4,13,.16,.5),["8a84ac","4c4668"],B=1,tr=[(0,.1),(.5,.35),(1,1)],rot=(0,360),ori="FC",spd=(14,50),spread=(80,80),drag=3.6,flip="8x8",n=7,env=3,z=-8); E(u,"Streak",RAY,(.15,.35),[(0,0),(.2,1.8),(1,0)],VI,B=6,LE=.6,ori="PAR",rot=90,sq=3,spd=(90,190),spread=(80,80),drag=3,n=26,env=.7)
    E(q,"Dust",SMOKE,(.6,1.4),Gr(1.4,7,.18,.55),ASH,B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(36,96),spread=(10,180),drag=4.2,flip="4x4",n=24,env=1.6)
    rng=np.random.RandomState(7)
    for j in range(16):
        e=rng.uniform(0,6.28); r0,r1,h_,z_=rng.uniform(1,2.5),rng.uniform(5,10),rng.uniform(6,14),float(rng.uniform(.4,1.2)); w=lambda r,y:(float(np.cos(e))*r,y,float(np.sin(e))*r)
        l=fx.ribbon(p,"Lump",[w(r0,0),w(r0+1,h_),w(r1-2,h_),w(r1,-1.5)],[],float(rng.uniform(.7,1.1)),.2,S.ttrail,A,P); k=l.find("Piece"); k.props.update(Transparency=0.,Color3uint8=(.31,.3,.34),Material=816); k.props["size"]=(z_,z_*.7,z_*.85)
    E(q,"After","13780092154",(.1,.25),(2,4,fx.EVEN),VI,B=7,LE=.3,ori="FC",rot=(0,360),flip="4x4",n=0,dur=1.1,rate=13,env=1,spd=(6,26),spread=(90,90),disc=True,z=.4)
    p=at("Land",(3,.2,-D-17)); E(p,"Dust",SMOKE,(.5,1.1),Gr(.8,4.5,.2,.6),ASH,B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(8,30),spread=(14,180),drag=4,flip="4x4",n=12,env=1)
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); act.check(b,"other"); print("lands",round(land)); print((a[94]["Right Arm"]@[0,-1,0,1])[:3].round(2))
