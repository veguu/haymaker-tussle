"""Crimson Rake (plans/07): a low spinning hop that tears three claw marks over the floor and up. From the owner's day3 download."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage
UP,REL,HIT,END=52,65,75,220
X,Z,D=-620.,500.,21.
G=dict(yaw=0,up=(0,1,0),pos=(0,-.04,0),face=(0,3))
MOVES=[
 dict(at=30,s=1.7,pose=dict(yaw=-48,up=(.02,1,-.62),pos=(0,-1.0,.2),R=(2.1,-1.5,1.5),L=(-1.75,-1.7,-1.35),face=(0,22)),lag=dict(R=3,L=-2)),
 dict(at=49,s=2.2,pose=dict(yaw=-62,pos=(.05,-1.16,.35),R=(1.9,-1.5,1.9),face=(0,25))),
 dict(at=60,s=.8,pose=dict(yaw=-34,up=(0,1,-.2),pos=(0,-.55,0),R=(2.6,-1.35,.9),L=(-1.8,-.4,-1.0),face=(20,6))),
 dict(at=REL-1,s=.62,hard=1.15,tail=.12,pose=dict(yaw=44,up=(-.05,1,-.34),pos=(0,-1.05,-.25),R=(-.75,1.55,-2.0),L=(-1.9,-.9,1.35),face=(0,10)),via=dict(R=(2.2,-.6,-2.0)),lag=dict(R=2.5,L=3.5,pos=-1)),
 dict(at=104,s=2.4,pose=dict(yaw=40,pos=(0,-1.0,-.2),R=(-.95,1.3,-1.95),L=(-1.85,-1.05,1.2))),
 dict(at=158,s=2.9,pose=dict(yaw=2,up=(0,1,0),pos=(0,-.04,0),R=(1.75,-1.2,-.3),L=(-1.6,-1.25,-.1),face=(0,4)),via=dict(R=(1.5,.2,-2.2)),lag=dict(R=6,L=3)),
]
FALLS={1:[(.5,.15,0),(.65,1.15,28,12),(.55,-1.5,REL+1,UP),(.5,-.1,166,148)],-1:[(-.5,-.15,0),(-.55,-.85,40,26),(-.6,1.0,REL+1,UP),(-.5,.1,146,128)]}
def path(t):
    if t<UP: return None
    u=min((t-UP)/(REL+1-UP),1.); a=2*np.pi*(.2*u+.8*act.smooth(u)) if u<1 else 0.; c,s=np.cos(a),np.sin(a)
    m=np.eye(4); m[0,0],m[0,2],m[2,0],m[2,2]=c,s,-s,c; m[1,3],m[2,3]=1.5*4*u*(1-u),-4.4*u**.9; return m
THEM=[dict(at=40,s=1.5,pose=dict(up=(0,1,.04),R=(1.6,-.9,-.7),L=(-1.6,-.9,-.7),face=(0,-6))),dict(at=70,s=.9,pose=dict(up=(0,1,.12),pos=(0,-.2,.15),R=(.9,.3,-1.7),L=(-.8,.6,-1.6),face=(0,-14))),dict(at=HIT+7,s=.5,pose=dict(up=(0,1,.55),R=(2.1,1.7,.2),L=(-2.2,1.4,.3),face=(0,30)))]
def actors():
    a=act.body(G,MOVES,END,FALLS,turn=.3,air={1:(UP+1,REL+1),-1:(UP+1,REL+1)},root=path); fly=act.thrown(HIT,(-6,9),up=11,fall=52,spin=88); b=act.body({},THEM,END,{1:[(.55,.35,0)],-1:[(-.55,0,0)]},root=fly); return a,b,fly.land
CAM=[(0,(3.4,1.5,-8.0),(.1,2.3,0),2),(50,(2.6,1.0,-6.4),(.1,1.9,.2),4),(51,(4.4,5.2,6.4),(-.4,1.8,-12),-2),(HIT-1,(4.2,4.8,5.0),(-.4,2.2,-13),-2),(HIT+6,(4.8,4.2,7.2),(-.2,5.0,-16),3),(116,(6.4,3.4,4.6),(-.2,3.4,-12),2),(END,(7.6,2.0,-.6),(-.2,2.9,-5.4),0)]
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; gone=(0,1,fx.EVEN); I=S.I
    a,b,land=actors(); S.clips["ClawFighter"],S.clips["ClawOther"]=act.rows(a),act.rows(b); S.clips["ClawCam"]=stage.camera(CAM,END+1,shake=[(REL,.18,6),(HIT,.8,8)])
    S.looks["Claw"]=dict(Fov=stage.LOOK((0,46,"Sine InOut"),(50,40),(51,50),(HIT-1,48,"Quad Out"),(HIT+6,70,"Sine InOut"),(120,52,"Sine InOut"),(END,44)),
        Saturation=stage.LOOK((0,0),(10,0,"Sine InOut"),(50,-.4),(HIT-1,-.3,"Quad Out"),(HIT+3,.1,"Sine Out"),(HIT+40,0)),Brightness=stage.LOOK((0,0),(10,0,"Sine InOut"),(50,-.07),(HIT-1,-.05),(HIT,-.14),(HIT+2,-.14,"Quad Out"),(HIT+6,0,"Sine Out"),(HIT+50,0)),
        Contrast=stage.LOOK((0,0),(10,0,"Sine InOut"),(50,.1),(HIT-1,.08),(HIT,.4),(HIT+2,.4,"Quad Out"),(HIT+8,.18,"Sine Out"),(HIT+50,0)),Tint=stage.LOOK((0,(1,1,1)),(50,(1,.95,.95)),(HIT,(1,.86,.86),"Sine Out"),(HIT+40,(1,1,1))),Blur=stage.LOOK((0,0),(HIT-1,0),(HIT+1,7,"Sine Out"),(HIT+10,0)))
    cues={str(UP):["Hop"],str(REL):["Claws"],str(HIT-1):["Up"],str(HIT+2):["@Other/Torso/Fly"],str(REL+3):["@Fighter/Right Arm/After"],str(land):["Land"]}
    s=S.scene("Claw",68,END,cues,CamClip="ClawCam",Look="Claw",BloomSize=26,Bloom=.5); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","ClawFighter",(x,3.,0.)); them=stage.person(S,s,"Other","ClawOther",(x,3.,-D),"toward",grey=True)
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,RING,SMOKE,DOT="284205403","92824085650493","87435985713613","13887114225"; RED,HOT,PINK,BK="b00c2c","ff2c50","ffc8d2","0a0204"; WISP="18227093452"
    day=S.rbx.load(os.path.expanduser("~/Downloads/day3.rbxm"))[0]; slash=next(n for r in day for n in r.walk() if n.name=="slash" and n.find("Right")); cut,burst=slash.find("Right"),slash.find("MainBlood")
    # ---- the hand's own streak, only while the body turns
    arm=me.find("Right Arm")
    for w0,tex,col,B,LE,life in((.95,"12251461261",[BK],0,0,.16),(.6,"18227878318",[RED],7,0,.14),(.22,"9035801067",[PINK],5,.6,.1)): stage.ribbon(S,arm,(-w0,-1.1,0),(w0,-1.1,0),tex,col,life,(UP+4,REL+3),B=B,LE=LE,tr=[(0,0),(.6,.1),(1,1)],width=[(0,1),(1,.3)],length=1,mode=0,face=True)
    p=at("Hop",(0,.15,0)); E(p,"Dust",SMOKE,(.3,.6),Gr(.5,2.0,.2,.6),["9a9090","4a4444"],B=1,tr=(.5,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(6,16),spread=(10,180),drag=4,flip="4x4",n=8,env=.5)
    q=A(arm,"After",(0,-1.0,0)); E(q,"Wisp",WISP,(.5,.8),Gr(.6,1.5,.2,.6),["5a0a1a",BK],B=3,tr=(.1,1,fx.EVEN),rot=(0,360),ori="FC",flip="4x4",n=0,dur=.9,rate=13,env=.3,acc=(0,6,0))
    # ---- 64: three claws over the floor, then straight up
    z0,z1=-7.0,-D+.6; p=at("Claws",(0,0,0)); rng=np.random.default_rng(7)
    for i,dx in enumerate((-2.9,0.,2.9)):
        e0=dx*.45; top=13.5 if i==1 else 11.; pts=[(e0,.5,z0),(dx,.2,-13),(dx,.1,z1-5.5),(dx*1.15,top,z1-.8)]
        r=fx.ribbon(p,"Claw%d"%i,pts,[("12251461261",[BK],0,.3),("9035801067",[HOT,PINK],8,.24)],.2,.9,S.ttrail,A,P,delay=.012*i); r.props["AttributesSerialize"]=S.rbxw.attrs(Duration=(.17,.17),EmitDelay=.012*i,EmitCount=1,Easing_Curve=S.rbxw.bez(.35,.1,.6,1))
        a0,a1=A(p,"g%d"%i,(e0,.07,z0+1)),A(p,"h%d"%i,(dx,.07,z1-1.5))
        for tex,w,col,B,LE,life,yy in(("7104844885",2.1,[BK],0,0,2.3,0),("7104844885",1.0,[RED],4,.2,1.5,.2),("7104844885",.45,[HOT,PINK],6,.6,.8,.3)): fx.beam(p,"Groove",tex,a0,a1,((w*.6,w*.5),(w,w*.8)),life,col,S.tbeam,B=B,LE=LE,z=yy,texlen=1,speed=0,tr=[(0,.6,0),(.1,0,0),(1,0,0)],fade=2.,hold=(.8,0,1,.4),delay=.09,face=False)
        for k in range(5):
            u=(k+.6)/5; zz=z0+(z1-z0)*u; sx=dx*(.45+.55*u); z_=float(rng.uniform(.45,1.0)); sd=-1 if rng.random()<.5 else 1; h_=float(rng.uniform(3,7)); o=sd*float(rng.uniform(1.2,3.4))
            l=fx.ribbon(p,"Lump",[(sx,0,zz),(sx+o*.3,h_,zz-.6),(sx+o*.8,h_,zz-1.4),(sx+o,-1.4,zz-2)],[],float(rng.uniform(.6,.95)),.2,S.ttrail,A,P,delay=.03+.1*u); kk=l.find("Piece"); kk.props.update(Transparency=0.,Color3uint8=(.27,.25,.26),Material=816); kk.props["size"]=(z_,z_*.45,z_*.9)
    d=P(p,"Dust",(x,.2,(z0+z1)/2)+I,(6,.3,D-8)); E(d,"Dust",SMOKE,(.4,.9),Gr(.8,3.6,.2,.6),["8a7c7c","3a3030"],B=1,tr=(.55,1,fx.EVEN),rot=(0,360),ori="FC",dir="Top",spd=(4,14),spread=(50,50),drag=4,flip="4x4",n=14,delay=.06,env=1)
    # ---- 74: the download's own slash, three times, standing up
    u_=at("Up",(0,0,0)); up=fx.rz(76)
    for i,dx in enumerate((-3.5,0.,3.5)):
        q=P(u_,"Cut",(x+dx,4.4+.5*(i==1),-D+.4)+tuple(up),(1,1,1)); h=A(q,"Cut"); L=stage.layers(S,cut); stage.adapt(S,L[:3],h,size=1.05,count=.5)
        for k in h.children: k.props['Brightness']=k.props['Brightness']*.36
        if i==1: stage.adapt(S,L[3:],h,size=1.25,count=.8)
    q=P(u_,"Burst",(x,3.4,-D+.6)+I,(1,1,1)); h=A(q,"Burst"); stage.adapt(S,[l for l in stage.layers(S,burst) if l[2].name!="Dotted2"],h,size=1.15,count=.8); E(h,"Dark",GLOW,.26,Gr(5,15,.2,.6),[BK],B=0,tr=(.15,1,fx.EVEN),ori="FC",z=-3); E(h,"Light",GLOW,.22,Gr(4,13,.2,.6),[RED],B=1.5,LE=.9,tr=(.2,1,fx.EVEN),ori="FC",z=-2)
    E(q,"Ring",RING,.4,Gr(3,20,.16,.5),[BK],B=0,tr=(.1,1,fx.EVEN),rot=(0,360),n=2)
    t=A(them.find("Torso"),"Fly"); E(t,"Wisp",WISP,(.5,.9),Gr(1,3,.2,.6),["5a0a1a",BK],B=3,tr=(.05,1,fx.EVEN),rot=(0,360),ori="FC",flip="4x4",n=0,dur=.7,rate=34,env=.6,z=-.6)
    p=at("Land",(6,.15,-D-9)); E(p,"Dust",SMOKE,(.5,1.0),Gr(.8,4,.2,.6),["9a9090","4a4444"],B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(8,26),spread=(14,180),drag=4,flip="4x4",n=14,env=1)
    S.shift(s,(0.,0.,Z))
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); print("lands",land); print([(t,(a[t]["Right Arm"]@[0,-1,0,1])[:3].round(1).tolist()) for t in(30,49,54,58,61,64,66,70)])
