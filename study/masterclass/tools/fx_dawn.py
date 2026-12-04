"""Dawn Cannon (plans/06): light gathered at the hip, and a beam that pushes back. From the owner's excall download."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, dawn_body as DB
HIT,OFF,END=82,130,235
X,Z,D=-160.,500.,16.
def actors():
    fly=act.thrown(HIT+5,(0,105),up=2.2,fall=26,spin=88); return DB.fighter(),DB.victim(HIT,fly),fly.land
CUT=72                                                                                   # cut to both of them before the shot, so it is clear who is being shot
CAM=[(0,(8.6,2.7,-5.0),(.3,2.8,.2),-2),(26,(8.2,2.9,-5.2),(.4,2.7,-.2),-2),(CUT-1,(6.4,3.3,-4.9),(.9,2.3,.2),-5),(CUT,(14.5,1.5,-.6),(0,3.6,-6.8),-2),(HIT-1,(14.2,1.5,-.6),(0,3.6,-6.8),-2),(HIT+6,(15.5,1.8,.6),(0,4.0,-5.6),3),(OFF,(10.6,1.4,2.2),(0,3.4,-1.6),4),(156,(9.6,1.8,3.4),(0,2.9,1.0),1),(END,(9.4,2.3,-2.4),(0,2.8,1.4),0)]
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; gone=(0,1,fx.EVEN); I=S.I
    a,b,land=actors(); S.clips["DawnFighter"],S.clips["DawnOther"]=act.rows(a),act.rows(b); long=[(f,.16,6) for f in range(HIT+6,OFF-6,9)]; S.clips["DawnCam"]=stage.camera(CAM,END+1,shake=[(HIT,.6,8)]+long)
    S.looks["Dawn"]=dict(Fov=stage.LOOK((0,48,"Sine InOut"),(CUT-1,42),(CUT,52),(HIT-1,50,"Quad Out"),(HIT+6,76,"Sine InOut"),(OFF,58,"Sine InOut"),(END,46)),
        Saturation=stage.LOOK((0,0),(14,0,"Sine InOut"),(70,-.35),(HIT-1,-.4,"Quad Out"),(HIT+2,.1,"Sine Out"),(OFF+20,0)),Brightness=stage.LOOK((0,0),(14,0,"Sine InOut"),(70,-.16),(HIT-1,-.18,"Quad Out"),(HIT+2,.1,"Sine Out"),(HIT+20,.05),(OFF,.04,"Sine Out"),(OFF+24,0)),
        Contrast=stage.LOOK((0,0),(14,0,"Sine InOut"),(70,.16),(HIT-1,.18,"Quad Out"),(HIT+2,.16,"Sine Out"),(HIT+24,.06),(OFF+24,0)),Tint=stage.LOOK((0,(1,1,1)),(HIT-1,(1,1,1),"Quad Out"),(HIT+3,(1,.95,.84)),(OFF,(1,.96,.88),"Sine Out"),(OFF+26,(1,1,1))),Blur=stage.LOOK((0,0),(HIT-1,0),(HIT+2,8,"Sine Out"),(HIT+12,0)))
    cues={"10":["Pull"],str(HIT):["@Fighter/Right Arm/Palm","@Fighter/Left Leg/Skid","@Fighter/Right Leg/Skid"],"14":["@Fighter/Right Arm/Orb"],str(HIT+1):["Beam","Muzzle","Trench"],str(HIT+3):["@Other/Torso/Fly"],str(OFF+10):["@Fighter/Right Arm/Smoke","@Fighter/Left Arm/Smoke"]}
    s=S.scene("Dawn",66,END,cues,CamClip="DawnCam",Look="Dawn",BloomSize=36,Bloom=1.1); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","DawnFighter",(x,3.,0.)); them=stage.person(S,s,"Other","DawnOther",(x,3.,-D),"toward",grey=True)
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,STAR,RING,SMOKE,DOT,RAY="284205403","14221498728","92824085650493","15483343964","13887114225","14128173698"; AU=["fff2c8","ffc030","c87000"]; BK="080502"; on=dict(locked=True,ori="FC")
    # ---- 10: everything leans toward the hands
    hp=tuple(float(v) for v in np.mean([(a[t][k]@[0,-1.25,0,1])[:3] for t in(40,55,70) for k in('Right Arm','Left Arm')],axis=0)+[.1,3.3,0]); p=at("Pull",hp,(7,6,7)); e=E(p,"In",RAY,(.28,.42),[(0,0),(.5,1.6),(1,0)],AU,B=4,LE=.5,ori="PAR",rot=90,sq=2.2,spd=(10,15),n=0,dur=1.0,rate=70,env=.5); e.props.update(ShapeInOut=1,ShapeStyle=1,Shape=1)
    e=E(p,"Speck",DOT,(.3,.5),[(0,0),(.4,.3),(1,0)],AU,B=6,LE=.5,ori="FC",spd=(7,11),n=0,dur=1.0,rate=90,env=.15); e.props.update(ShapeInOut=1,ShapeStyle=1,Shape=1)
    mid=lambda t:np.mean([(a[t][k]@[0,-1.2,0,1])[:3] for k in("Right Arm","Left Arm")],axis=0); inarm=np.mean([(np.linalg.inv(a[t]["Right Arm"])@[*mid(t),1])[:3] for t in(45,65,74,82)],axis=0)      # carried between the hands, into the shot
    o=A(me.find("Right Arm"),"Orb",tuple(float(v) for v in inarm)); E(o,"Body",GLOW,1.16,[(0,0),(.5,.8),(.9,1.3),(1,1.6)],["ffb020"],B=1.3,LE=.8,ori="FC",z=.6,locked=True); E(o,"Star",STAR,1.16,[(0,0),(.5,1.0),(.9,1.8),(1,2.4)],["ffd880","fff2c8"],B=2.2,LE=1,ori="FC",z=.8,spin=70,locked=True)
    E(o,"Spin","15314495414",(.3,.4),Gr(3.2,.6,.4,.8),["ffc030"],B=3,LE=.4,tr=[(0,1),(.3,.2),(1,.4)],ori="FC",rot=(0,360),spin=-300,n=0,dur=.95,rate=9,z=.6)
    # ---- 81: the download's beam: a solid gold body, a black shell round it, an orange one round that. Its near end stays in the palms while they are pushed back
    c=at("Beam",(0,0,0)); tip=lambda t:np.mean([(a[t][k]@[0,-1.15,0,1])[:3] for k in("Right Arm","Left Arm")],axis=0); y=3.+float(np.mean([tip(t)[1] for t in range(HIT+2,OFF-4)])); ex=S.rbx.load(os.path.expanduser("~/Downloads/excall.rbxm"))[0]; mesh={n.name:n for r in ex for n in r.walk() if n.cls=="MeshPart"}
    L0,Z0=96.,float(tip(HIT+3)[2]); BACKW,SLIDE=float(tip(OFF+5)[2])-Z0,(.333,0.,.667,1.); print('beam leaves the palms at y %.2f z %.2f and is pushed back %.2f'%(y,Z0,BACKW))
    for nm,w,col in(("Beam insides",3.6,"fff6d8"),):
        for d,life,w0,w1,l1,ease,mv in((0,.1,.5,w*1.16,L0,(.05,.9,.3,1),0.),(.083,.69,w*1.16,w*.94,L0+BACKW,SLIDE,BACKW/2),(.765,.15,w*.94,.05,L0+BACKW,(.5,0,.9,.5),0.)):
            l0=L0+BACKW if d>.7 else L0; z0=Z0-L0/2+(BACKW/2 if d>.7 else 0)
            fx.solid(c,mesh[nm],(x,y,z0)+I,None,(w0,w0,l0),(w1,w1,l1),move=(0,0,mv),life=life,col=col,delay=d,t=(0.,0.),size_ease=ease,fade=fx.PLAIN)
    a0,a1=A(me.find("Right Arm"),"BeamFrom",(-.5,-1.1,0)),A(c,"b",(0,y+.3,-100))
    for tex,w,col,B,LE,z,tl,sp in(("12781750620",17.,["fffdf4"],2.2,.9,.7,.8,7),("12781750620",30.,["ffe070","ffc838"],2.0,1,.1,.6,5),("6578829503",46.,["ffb838"],.8,1,-.8,.5,3)):
        for d,life,k0,k1 in((0,.085,.05,1.12),(.08,.72,1.12,.95),(.79,.15,.95,0.)): fx.beam(c,"Layer",tex,a0,a1,((w*.32*k0,w*.32*k1),(w*k0,w*k1)),life,col,S.tbeam,B=B,LE=LE,z=z,texlen=tl,speed=sp,delay=d,tr=[(0,1,0),(.022,.2,0),(.05,0,0),(1,0,0)])
    R=fx.rx(-90)
    for k in range(5):                                                                       # wind rings round it, sliding away
        q=P(c,"Ring",(x,y,-7.-k*10)+tuple(R),(1,1,1)); E(q,"Wind",RING,(.28,.4),Gr(7,15+k*1.2,.2,.6),["fff2c8","c87000"],B=1.6,LE=.2,tr=(.25,1,fx.EVEN),rot=(0,360),spin=300,n=1,delay=.02*k,dur=.6,rate=5,spd=(30,50),env=2)
    m=at("Muzzle",(0,y,Z0),R=R); E(m,"Flash",GLOW,.1,Gr(2,6.5,.2,.6),["fff8e0","ffb020"],B=1.2,LE=1,tr=gone,ori="FC",z=2)
    for tex,sz,col in(("15315925771",12,AU[1:]),): E(m,"Shock",tex,.26,Gr(2,sz,.18,.55),col,B=3 if col!=[BK] else 0,LE=.3 if col!=[BK] else 0,tr=(.05,1,fx.EVEN),rot=(0,360),n=2,env=2)
    q=A(me.find("Right Arm"),"Palm",(-.5,-1.0,0)); E(q,"Wisp","8099980096",(.2,.4),[(0,1.5),(1,0)],["ffc030","c87000"],B=5,rot=(0,360),spin=(-600,600),ori="FC",spd=(14,40),spread=(180,180),drag=3,n=10,dur=.75,rate=46,env=.7,z=1)
    E(q,"Back",RAY,(.15,.3),[(0,0),(.2,1.8),(1,0)],AU,B=4,LE=.5,ori="PAR",rot=90,sq=2.6,spd=(50,100),spread=(70,70),drag=4,n=12,dur=.75,rate=44,env=.7)
    for side in("Left Leg","Right Leg"): q=A(me.find(side),"Skid",(0,-1.0,0)); E(q,"Dust",SMOKE,(.4,.8),Gr(.6,2.6,.2,.6),["d8c8a8","6a5c48"],B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",spd=(1,6),spread=(90,90),acc=(0,5,-6),drag=2,flip="4x4",n=5,dur=.7,rate=34)
    p=at("Trench",(0,.15,-38),(9,.3,74)); E(p,"Dust",SMOKE,(.5,1.1),Gr(1.4,6,.2,.6),["d8c8a8","6a5c48"],B=1,tr=(.4,1,fx.EVEN),rot=(0,360),ori="FC",dir="Top",spd=(6,30),spread=(50,50),drag=3,flip="4x4",n=16,dur=.7,rate=90,env=1.4); E(p,"Glow",GLOW,(.3,.45),(12,16,fx.EVEN),["ffa020"],B=.9,LE=.8,tr=[(0,1),(.3,.6),(1,1)],n=4,dur=.7,rate=22)
    t=A(them.find("Torso"),"Fly"); E(t,"Light",GLOW,(.2,.4),(4.5,0,fx.EVEN),["ffc030"],B=2,LE=.9,ori="FC",n=0,dur=.8,rate=40,z=-1)
    for side in("Right Arm","Left Arm"): q=A(me.find(side),"Smoke",(0,-1.0,0)); E(q,"Smoke",SMOKE,(.7,1.3),Gr(.3,1.7,.2,.6),["b8b0a4","5a5248"],B=1,tr=[(0,1),(.2,.45),(1,1)],rot=(0,360),ori="FC",acc=(0,6,0),spd=(0,1),flip="4x4",n=0,dur=1.2,rate=14)
    S.shift(s,(0.,0.,Z))
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); act.check(b[:80],"other")
