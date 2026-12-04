"""Cross Burn (plans/02): run through someone, stand still, and a burning X opens behind. From the owner's DoubleFireSlash download."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, posed as B
GO,STOP,SNAP,END=56,66,114,250
X,D=-800.,9.
P_,H_,E_=B.P,B.hands,B.edit; R0=B.rest()
# coiled: forearms crossed and burning, chest over the front knee, the back leg already pushing
COIL=E_(B.mix(P_(177),P_(50)),yaw=12,up=(.02,1,-.2),face=(0,4),tilt=0); COIL=H_(COIL,R=(-.45,.45,-1.85),L=(.5,-.6,-1.75),RE=(1.35,.78,-1.1),LE=(-1.4,-.4,-1.1))
PRESS=E_(COIL,yaw=16,up=(.04,1,-.42),pos=COIL["pos"]+B.A([0,-.3,.15]),face=(0,6))
# the run: nearly flat, the arms open as they pass
DASH=H_(E_(COIL,yaw=6,up=(0,1,-.95),pos=(0,-.7,-.2),face=(0,-4)),R=(2.2,.2,1.35),L=(-2.2,.2,1.35),RE=(1.3,.7,.2),LE=(-1.3,.7,.2)); DASH.update(RH=B.A([.5,-2.7,1.0]),RK=B.A([.5,-.95,0.]),LH=B.A([-.5,-2.2,-.1]),LK=B.A([-.5,-.6,-1.0]))
# the skid: one knee deep in front, the other leg drawn out behind, arms still thrown back, head down
SKID=E_(B.mix(P_(74),P_(183)),yaw=-40,up=(.22,1,-.5),pos=(0,-.8,0),face=(0,22),tilt=-12); SKID=H_(SKID,R=(2.0,-.6,1.3),L=(-2.15,-.45,.9))
UP_=E_(B.mix(B.rest(mirror=True),P_(174)),yaw=-10,up=(0,1,-.07),face=(0,12),tilt=-4)
FIST=E_(UP_,pos=UP_["pos"]+B.A([0,-.12,0]),face=(0,10)); FIST=H_(FIST,R=(1.55,-.55,-.85)); END_=B.rest(mirror=True)
MOVES=[
 dict(at=20,s=1.9,pose=COIL,via=dict(R=(1.6,.1,-1.9),L=(-1.6,-.2,-1.8)),lag=dict(L=3)),dict(at=45,s=1.5,pose=PRESS),
 dict(at=GO+3,s=.55,hard=1.1,pose=DASH,fly=True,via=dict(R=(2.3,.4,-1.5),L=(-2.3,.4,-1.5)),lag=dict(R=1,L=1.6)),
 dict(at=STOP+2,s=.9,pose=SKID,plant=-2,lag=dict(R=3,L=4)),
 # up again, slowly. Nothing has happened yet
 dict(at=97,s=2.2,pose=UP_),dict(at=SNAP-9,s=.42,hard=1.2,pose=FIST,feet=False),dict(at=152,s=2.4,pose=END_),
]
def run(t):
    """how far down the road: nothing, then everything, then a skid"""
    if t<GO: return None
    u=min((t-GO)/(STOP-GO),1.); far=-16.8*(u*u*(3-2*u)*.55+u*.45)
    if t>STOP: far-=2.0*(1-np.exp(-(t-STOP)/7))
    m=np.eye(4); m[0,3]=-2.6*u; m[2,3]=far; return m
THEM=[dict(at=30,s=1.6,pose=dict(yaw=12,up=(0,1,.03),R=(1.2,.2,-1.7),L=(-1.0,.35,-1.9),face=(0,4))),dict(at=GO+5,s=.8,pose=dict(yaw=16,up=(0,1,.1),pos=(0,-.1,.15))),
 dict(at=92,s=2.0,pose=dict(yaw=4,up=(0,1,-.02),pos=(0,-.05,.1),R=(1.5,-.9,-.5),L=(-1.5,-.9,-.6),face=(0,30))),
 dict(at=SNAP+2,s=.5,pose=dict(up=(0,1,.18),R=(2.6,.1,.0),L=(-2.6,.2,.1),face=(0,-24)),lag=dict(R=1.5,L=2))]
def actors():
    a=B.body(R0,MOVES,END,air=(GO,STOP-1),root=run)
    fly=act.thrown(SNAP+2,(2.5,-6),up=13,fall=110,spin=-95); b=B.dummy(THEM,END,fly)
    return a,b,fly.land
CAM=[(0,(9.5,2.0,-25.5),(1.2,2.9,-4),2),(52,(8.8,1.8,-24.8),(1.2,2.7,-4),3),(64,(5.0,1.6,-26.0),(-1.0,3.2,-14),4),(80,(3.6,1.5,-26.0),(-.9,3.9,-13),3),(SNAP-1,(3.2,1.5,-25.2),(-.8,4.0,-13),2),
     (SNAP+6,(4.0,1.6,-27.4),(-.6,5.6,-13),-3),(150,(3.8,1.7,-27.0),(-.8,5.0,-13),-2),(END,(2.4,2.0,-24.8),(-1.8,4.0,-15),0)]
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; gone=(0,1,fx.EVEN); I=S.I
    a,b,land=actors(); S.clips["CrossFighter"],S.clips["CrossOther"]=act.rows(a),act.rows(b); S.clips["CrossCam"]=stage.camera(CAM,END+1,shake=[(STOP,.12,5),(SNAP,.55,9)])
    S.looks["Cross"]=dict(Fov=stage.LOOK((0,24,"Sine InOut"),(54,22,"Quad Out"),(66,54,"Sine Out"),(SNAP-1,50,"Quad Out"),(SNAP+5,66,"Sine InOut"),(160,60,"Sine InOut"),(END,52)),
        Saturation=stage.LOOK((0,0),(66,0,"Sine Out"),(90,-.3),(SNAP-1,-.35,"Quad Out"),(SNAP+2,.1,"Sine Out"),(150,0)),
        Brightness=stage.LOOK((0,0),(66,0,"Sine Out"),(92,-.1),(SNAP-1,-.12,"Quad Out"),(SNAP+2,.14,"Sine Out"),(138,0)),
        Contrast=stage.LOOK((0,0),(66,0,"Sine Out"),(92,.12),(SNAP-1,.14,"Quad Out"),(SNAP+2,.28,"Sine Out"),(150,0)),
        Blur=stage.LOOK((0,0),(GO,0),(GO+4,8,"Sine Out"),(STOP+4,0),(SNAP,0),(SNAP+3,8,"Sine Out"),(SNAP+16,0)))
    cues={"10":["@Fighter/Right Arm/Burn","@Fighter/Left Arm/Burn"],str(GO-1):["Off","@Fighter/Right Arm/Open","@Fighter/Left Arm/Open"],str(GO+1):["Road"],str(STOP-1):["Skid"],str(STOP+4):["@Other/Torso/Mark"],str(SNAP):["Cross","Blast","@Other/Torso/Fly"],str(int(land)):["Land"]}
    s=S.scene("Cross",9,END,cues,CamClip="CrossCam",Look="Cross",BloomSize=40,Bloom=.7); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","CrossFighter",(x,3.,0.)); them=stage.person(S,s,"Other","CrossOther",(x,3.,-D),"toward",grey=True)
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,STAR,RING,SMOKE,DOT,RAY,BLACK="284205403","14221498728","92824085650493","87435985713613","13887114225","14128173698","88067521974782"
    FIRE=("16846880120","16848303531","16860267787"); HOT=["ffb070","ff4a18","a01000"]; ASH=["8a7a74","3a302e"]; on=dict(locked=True,ori="FC")
    # ---- 10: the forearms catch fire
    for side in("Right Arm","Left Arm"):
        arm=me.find(side); g=A(arm,"Burn",(0,-.5,0))
        for tx in FIRE[:2]: E(g,"Flame",tx,(.25,.45),Gr(.4,1.5,.3,.7),HOT,B=4,tr=(0,1,fx.LATE),rot=(0,360),ori="FC",acc=(0,14,0),spd=(0,2),spread=(180,180),flip="4x4",n=0,dur=.75,rate=13,env=.4,z=.3)
        E(g,"Ember",DOT,(.3,.8),[(0,0),(.1,.16),(1,0)],HOT,B=6,LE=.5,ori="FC",acc=(0,10,0),spd=(0,4),spread=(180,180),n=0,dur=.8,rate=26,env=.1)
        o=A(arm,"Open",(0,-.8,0))
        for tx in FIRE: E(o,"Flame",tx,(.18,.34),Gr(1.0,3.0,.25,.6),HOT,B=5,tr=(0,1,fx.LATE),rot=(0,360),ori="FC",flip="4x4",n=0,dur=.2,rate=60,env=.7)
        E(o,"Dark",BLACK,(.3,.5),Gr(.8,2.6,.25,.6),["2a0a06","0a0202"],B=1,tr=(.2,1,fx.EVEN),rot=(0,360),ori="FC",flip="4x4",n=0,dur=.2,rate=40,env=.6,z=-.5); E(o,"Ember",DOT,(.4,1.0),[(0,0),(.1,.26),(1,0)],HOT,B=8,LE=.5,ori="FC",acc=(0,6,0),spd=(2,12),spread=(180,180),drag=3,n=0,dur=.22,rate=120,env=.15)
    # ---- 55: gone
    p=at("Off",(0,.15,.6)); E(p,"Dust",SMOKE,(.5,1.0),Gr(.8,4,.2,.6),ASH,B=1,tr=(.3,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(10,34),spread=(14,180),drag=4,flip="4x4",n=12,env=1); E(p,"Ring",RING,.4,Gr(2,13,.16,.5),["e0c8b8"],B=1,tr=(.3,1,fx.EVEN),rot=(0,360)); E(p,"Pop",GLOW,.18,[(0,2),(.3,7),(1,0)],["ff6a20"],B=2,LE=1,tr=gone,ori="FC")
    # the road: a line of fire where they ran
    p=at("Road",(-1.3,.3,-8.6),(1.6,.4,16))
    for tx in FIRE: E(p,"Flame",tx,(.4,1.0),[(0,0),(.12,2.4),(.5,1.6),(1,0)],HOT,B=4,rot=(-20,20),ori="FC",acc=(0,5,0),spd=(0,3),flip="4x4",n=13,env=.9)
    E(p,"Ember",DOT,(.6,1.6),[(0,0),(.1,.22),(1,0)],HOT,B=7,LE=.5,ori="FC",acc=(0,5,0),spd=(2,12),spread=(40,40),drag=1.5,n=50,env=.12); E(p,"Streak",RAY,(.12,.22),[(0,0),(.3,3.4),(1,0)],["ffe0c0","ff6a20"],B=3,LE=.6,ori="PAR",rot=90,sq=3,dir="Front",spd=(70,110),n=14,env=1,z=.5); E(p,"Smoke",SMOKE,(.7,1.5),Gr(.8,3.4,.2,.6),ASH,B=1,tr=(.5,1,fx.EVEN),rot=(0,360),ori="FC",acc=(0,6,0),spd=(0,3),flip="4x4",n=14,env=1,z=-1)
    p=at("Skid",(-2.6,.15,-17.6)); E(p,"Dust",SMOKE,(.5,1.1),Gr(.6,3.6,.2,.6),ASH,B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(8,30),spread=(12,180),drag=4,flip="4x4",n=14,env=1); E(p,"Ring",RING,.4,Gr(2,11,.16,.5),["e0c8b8"],B=1,tr=(.4,1,fx.EVEN),rot=(0,360))
    # ---- 70: two thin lines on a chest, brighter and brighter
    t=them.find("Torso"); mk=A(t,"Mark",(0,.1,.62)); mb=A(t,"Back",(0,.1,.62))
    for r in(45,-45,135,-135):
        E(mk,"Line",RAY,.74,[(0,0),(.12,1.6),(.7,2.4),(1,3.4)],["ff3a10","ff7a30"],B=8,LE=.4,sq=1.1,rot=r,z=.9,tr=[(0,.6),(.6,.15),(1,0)],**on); E(mk,"Line",RAY,.74,[(0,0),(.12,1.2),(.7,1.9),(1,2.6)],["ffd0a0"],B=5,LE=1,sq=1.9,rot=r,z=.9,tr=[(0,1),(.4,.5),(1,0)],**on)
    E(mk,"Glow",GLOW,.74,[(0,0),(.5,1.2),(1,4.2)],["ff2a08"],B=1.4,LE=.8,z=.5,tr=[(0,.8),(1,.3)],**on)
    # ---- 114: the download's two slashes, crossed
    src=S.rbx.load(os.path.expanduser("~/Downloads/DoubleFireSlashVFXOSBy@Marcid.rbxl"))[0]; w=next(r for r in src if r.cls=="Workspace"); old=(-140.84,2.6,-57.55)
    c=at("Cross",(0,4.4,-D)); red=lambda r,g,b: (max(r,b),g*.7,0. if b>r else b*.6)
    for n,R in(("Up",fx.mul(fx.ry(28),fx.rz(6))),("Down",fx.mul(fx.ry(-24),fx.rz(-8)))): stage.place(S,[k for k in w.find(n).children if k.name!="Floor"],c,old,(x,4.4,-D+1.5),R=R,size=.72,skip=("BeamLaunch",),hue=red,z=-3)
    for k in(1,-1):                                                                        # the X itself: the same file's beams, a black one under two bright ones
        a0,a1=A(c,"a",(-8.5*k,-4.2,0)),A(c,"b",(8.5*k,10.5,0))
        fx.beam(c,"Edge","13821091893",a0,a1,((7.5,1),(5.0,0)),.6,["180402","0a0201"],S.tbeam,B=0,LE=0,z=3.2,texlen=1,speed=4,tr=[(0,1,0),(.12,0,0),(.85,0,0),(1,1,0)],fade=1.6)
        fx.beam(c,"Fire","13821091893",a0,a1,((6.0,.6),(4.2,0)),.52,["ff2a08","ff6a20"],S.tbeam,B=5,LE=.1,z=3.9,texlen=1,speed=6,tr=[(0,1,0),(.15,0,0),(.8,0,0),(1,1,0)],fade=1.5)
        fx.beam(c,"Hot","12991508490",a0,a1,((2.6,0),(1.8,0)),.3,["fff0d0","ffb060"],S.tbeam,B=6,LE=.6,z=4.2,texlen=1,speed=8,tr=[(0,1,0),(.2,0,0),(.75,0,0),(1,1,0)],fade=1.5)
    p=at("Blast",(0,.3,-D+3)); h=A(p,"Heart",(0,3.2,0)); fl=A(p,"Floor")
    E(h,"White",GLOW,.12,Gr(6,20,.2,.6),["fff0e0","ff8a40"],B=3,LE=1,tr=[(0,0),(.4,.3),(1,1)],ori="FC",z=2); E(h,"Halo",GLOW,.5,Gr(10,34,.15,.5),["ff2a08","700800"],delay=.09,B=1.2,LE=.3,tr=(.45,1,fx.EVEN),ori="FC",z=-4)
    for tx in FIRE: E(h,"Fire",tx,(.35,.75),Gr(2,10,.18,.5),HOT,delay=.09,B=5,tr=(0,1,fx.LATE),rot=(0,360),spin=(-60,60),ori="FC",spd=(14,60),spread=(75,75),drag=5,acc=(0,12,0),flip="4x4",n=9,env=2.5)
    E(h,"Black",SMOKE,(.9,1.9),Gr(4,14,.16,.5),["3a1008","140402","060101"],delay=.09,B=1,tr=[(0,0),(.5,.25),(1,1)],rot=(0,360),spin=(-30,30),ori="FC",spd=(10,50),spread=(70,70),drag=3.4,acc=(0,8,0),flip="4x4",n=22,env=4,z=-6); E(h,"Wisp",BLACK,(.6,1.3),Gr(2,9,.16,.5),["5a1408","140402"],delay=.09,B=1,tr=(.05,1,fx.EVEN),rot=(0,360),ori="FC",spd=(20,70),spread=(75,75),drag=3.4,flip="4x4",n=9,env=3,z=-3)
    E(h,"Ember",DOT,(.8,2.4),[(0,0),(.06,.5),(1,0)],HOT,B=8,LE=.5,ori="FC",spd=(20,110),spread=(85,85),drag=2.6,acc=(0,4,0),n=90,env=.3,z=1); E(h,"Streak",RAY,(.2,.45),[(0,0),(.2,1.8),(1,0)],["ffd0a0","ff5a20","a01000"],B=4,LE=.6,ori="PAR",rot=90,sq=3,spd=(80,170),spread=(80,80),drag=3,n=20,env=.7)
    E(fl,"Light",GLOW,.5,Gr(10,44,.15,.5),["ff5a20","a01000"],B=1.4,LE=.8,tr=(.2,1,fx.EVEN)); E(fl,"Ring",RING,.5,Gr(4,46,.14,.5),["ffc8a0","a03010"],B=2,LE=.2,tr=(.1,1,fx.EVEN),rot=(0,360),spin=160,n=2,env=3); E(fl,"Burn",GLOW,2.0,Gr(10,22,.06,.2),["0a0302"],B=1,tr=[(0,.1),(.6,.3),(1,1)])
    E(fl,"Dust",SMOKE,(.6,1.4),Gr(1.4,6,.18,.55),ASH,B=1,tr=(.4,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(30,80),spread=(10,180),drag=4.2,flip="4x4",n=18,env=1.5)
    g=A(t,"Fly"); E(g,"Fire",FIRE[0],(.25,.5),Gr(1,3.4,.25,.6),HOT,B=4,tr=(0,1,fx.LATE),rot=(0,360),ori="FC",flip="4x4",n=0,dur=.6,rate=40,env=.8,z=-.6); E(g,"Smoke",SMOKE,(.6,1.2),Gr(1,4,.2,.6),["3a1008","0a0202"],B=1,tr=(.2,1,fx.EVEN),rot=(0,360),ori="FC",flip="4x4",n=0,dur=.9,rate=36,env=1,z=-1)
    p=at("Land",(2.5,.2,-D-6)); E(p,"Dust",SMOKE,(.5,1.1),Gr(.8,4,.2,.6),ASH,B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(8,28),spread=(14,180),drag=4,flip="4x4",n=12,env=1)
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); act.check(b[:40],"other"); B.wall(a,[0,20,45,54,59,63,67,74,84,98,108,114,140,180])
