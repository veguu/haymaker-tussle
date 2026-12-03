"""Tidal Heel (plans/04): a flipping axe kick that brings a wheel of water down. From the owner's water wheel download."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage
UP,HIT,END=26,60,235
X,D=-960.,9.0
G=dict(yaw=-8,up=(0,1,0),pos=(0,-.04,0),face=(0,3))
MOVES=[
 dict(at=16,s=1.3,pose=dict(yaw=-14,up=(0,1,-.36),pos=(0,-.9,.15),R=(1.95,-1.35,1.4),L=(-1.95,-1.35,1.4),face=(0,-10))),
 dict(at=UP+1,s=.7,pose=dict(yaw=0,up=(0,1,.1),pos=(0,.05,0),R=(1.9,1.9,-.9),L=(-1.9,1.9,-.9),face=(0,-10)),via=dict(R=(2.4,.2,-1.2),L=(-2.4,.2,-1.2))),
 dict(at=44,s=1.2,pose=dict(up=(0,1,-.22),R=(2.55,-.35,.7),L=(-2.55,-.35,.7),face=(0,24)),lag=dict(R=3,L=4)),
 dict(at=HIT+1,s=.55,hard=1.2,pose=dict(yaw=16,up=(0,1,-.2),pos=(0,-.95,.0),R=(2.5,.25,1.0),L=(-2.45,-.05,1.2),face=(4,14)),lag=dict(R=2.5,L=3.5,pos=1)),
 dict(at=96,s=1.8,pose=dict(up=(0,1,-.14),pos=(0,-.8,0),R=(2.15,-.75,.6),L=(-2.15,-.85,.7))),
 dict(at=150,s=2.7,pose=dict(yaw=4,up=(0,1,0),pos=(0,-.04,0),R=(1.65,-1.2,0),L=(-1.65,-1.2,.05),face=(0,-10)),lag=dict(R=5)),
]
FALLS={1:[(.5,.1,0),(.45,-1.15,HIT,UP),(.5,-.2,164,146)],-1:[(-.5,-.2,0),(-.6,1.15,HIT,UP),(-.5,.25,146,128)]}
def path(t):
    if t<UP: return None
    u=min((t-UP)/(HIT-UP),1.); y=8.2*4*u*(1-u)*(1-.12*u); z=-6.6*(u**.92); a=-2*np.pi*(.28*u+.72*act.smooth(u)**1.15)
    c,s=np.cos(a),np.sin(a); R=np.eye(4); R[1:3,1:3]=[[c,-s],[s,c]]; m=np.eye(4); m[1,3],m[2,3]=y,z; return m@R if u<1 else m
THEM=[dict(at=24,s=1.5,pose=dict(up=(0,1,.04),face=(0,-12),R=(1.5,-.2,-1.4),L=(-1.4,.0,-1.6))),dict(at=48,s=1.2,pose=dict(up=(0,1,.1),pos=(0,-.15,.1),R=(1.0,1.5,-1.1),L=(-1.0,1.6,-1.0),face=(0,-30))),
 dict(at=HIT,s=.4,hard=1.3,pose=dict(up=(0,1,-.5),pos=(0,-1.3,-.2),R=(1.9,-.9,-1.4),L=(-1.9,-.9,-1.4),face=(0,40))),dict(at=HIT+10,s=.7,pose=dict(up=(0,1,.1),pos=(0,0,0),R=(2.4,.6,.2),L=(-2.4,.4,.2),face=(0,-20)))]
def actors():
    a=act.body(G,MOVES,END,FALLS,turn=.3,air={1:(UP+1,HIT),-1:(UP+1,HIT)},root=path)
    for t in range(UP,HIT+1):                                                              # the kicking leg is held out straight, the other one is tucked
        q=act.smooth((t-UP)/8)*(1-act.smooth((t-HIT+3)/4)); w=a[t]; T=w["Torso"]
        for part,side,way,lift in(("Right Leg",1,(.05,-1,-.34),.1),("Left Leg",-1,(-.05,-.55,.6),.55)):
            up=-np.array(way,float); up/=np.linalg.norm(up); xx=np.array([1.,0,0]); xx=xx-up*(up@xx); xx/=np.linalg.norm(xx); m=np.eye(4); m[:3,0],m[:3,1],m[:3,2]=xx,up,np.cross(xx,up); m[:3,3]=np.array([side*.5,-1+lift,-.1 if side==1 else -.35])-up
            g=T@m; o=w[part]; M=o*(1-q)+g*q; u_=M[:3,1]/np.linalg.norm(M[:3,1]); x_=M[:3,0]-u_*(u_@M[:3,0]); x_/=np.linalg.norm(x_); M[:3,0],M[:3,1],M[:3,2]=x_,u_,np.cross(x_,u_); w[part]=M
    fly=act.thrown(HIT+9,(9,8),up=7,fall=100,spin=92); b=act.body({},THEM,END,{1:[(.55,.35,0)],-1:[(-.55,0,0)]},root=fly)
    return a,b,fly.land
CAM=[(0,(11.0,1.8,-3.4),(0,3.1,-3.8),-2),(22,(10.4,1.5,-3.2),(0,2.9,-3.4),-3),(44,(11.6,4.4,-4.6),(0,7.4,-4.4),-5),(HIT-2,(11.0,1.6,-7.0),(0,4.4,-7.0),-3),
     (HIT+6,(14.6,1.0,-9.2),(0,5.4,-7.6),5),(110,(10.4,1.2,-9.0),(0,4.0,-7.2),3),(END,(7.0,1.7,-9.4),(0,3.3,-6.6),0)]
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; gone=(0,1,fx.EVEN); I=S.I
    a,b,land=actors(); S.clips["TidalFighter"],S.clips["TidalOther"]=act.rows(a),act.rows(b); S.clips["TidalCam"]=stage.camera(CAM,END+1,shake=[(HIT,.6,9)])
    S.looks["Tidal"]=dict(Fov=stage.LOOK((0,48,"Sine InOut"),(44,56,"Sine In"),(HIT-1,50,"Quad Out"),(HIT+6,72,"Sine InOut"),(120,62,"Sine InOut"),(END,50)),
        Saturation=stage.LOOK((0,0),(HIT-1,0,"Quad Out"),(HIT+2,.15,"Sine Out"),(100,-.12),(END,-.1)),Brightness=stage.LOOK((0,0),(HIT-1,-.03,"Quad Out"),(HIT+2,.14,"Sine Out"),(HIT+22,-.04),(END,-.03)),
        Contrast=stage.LOOK((0,0),(HIT-1,.05,"Quad Out"),(HIT+2,.24,"Sine Out"),(HIT+26,.08),(END,.05)),Tint=stage.LOOK((0,(1,1,1)),(HIT,(1,1,1),"Sine Out"),(HIT+10,(.9,.95,1)),(END,(.93,.97,1))),Blur=stage.LOOK((0,0),(HIT,0),(HIT+2,8,"Sine Out"),(HIT+13,0)))
    cues={"5":["Pull"],str(UP):["Leap"],"30":["@Fighter/Torso/Wheel"],str(HIT-1):["Slam","Crown"],"74":["Rain","RainFloor"],str(int(land)):["Land"]}
    s=S.scene("Tidal",65,END,cues,CamClip="TidalCam",Look="Tidal",BloomSize=36,Bloom=.6); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","TidalFighter",(x,3.,0.)); them=stage.person(S,s,"Other","TidalOther",(x,3.,-D),"toward",grey=True)
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,RING,RING2,SMOKE,DOT,RAY="284205403","92824085650493","122484551759506","87435985713613","13887114225","14128173698"; SEA=["ffffff","6ba4ff","2a5ad8"]; FOAM=["ffffff","c8dcff"]
    src=next(r for r in S.rbx.load(os.path.expanduser("~/Downloads/water wheel os.rbxm"))[0]); cool=lambda r,g_,b_: (b_,g_*.85+.1*b_,r) if r>b_+.05 else (r,g_,b_)      # its orange sparks become water too
    # ---- 5: water runs in over the floor
    p=at("Pull",(0,.15,0),(13,.2,13)); e=E(p,"In",RAY,(.3,.5),[(0,0),(.5,1.8),(1,0)],SEA,B=3,LE=.3,ori="PAR",rot=90,sq=2.4,spd=(12,18),n=0,dur=.3,rate=80,env=.6); e.props.update(ShapeInOut=1,ShapeStyle=1,Shape=2)
    E(p,"Wet",GLOW,1.4,Gr(2,9,.3,.7),["0c1c38"],B=1,tr=[(0,1),(.2,.35),(.8,.5),(1,1)])
    p=at("Leap",(0,.12,0)); E(p,"Splash",DOT,(.4,.8),[(0,0),(.1,.4),(1,0)],FOAM,B=2,ori="FC",disc=True,dir="Top",spd=(18,44),spread=(40,40),acc=(0,-90,0),drag=1,n=50,env=.2); E(p,"Ring",RING,.45,Gr(2,15,.16,.5),FOAM,B=1.3,tr=(.15,1,fx.EVEN),rot=(0,360),n=2)
    # ---- 30: the wheel turns with the body. The torso carries it, so it flips exactly as they do
    t=me.find("Torso"); w=A(t,"Wheel"); leg=me.find("Right Leg")
    for y0,y1,tex,col,B,LE,life,n_ in((-6.2,.6,"10302438478",["ffffff","8cc0ff","1c48c8"],2.2,.1,.30,1.),(-6.8,-.4,"94971612927662",["6ba4ff","2a5ad8","081232"],3.,0,.36,1.),(-5.4,-1.4,"102335728934763",["ffffff","c8dcff"],2.6,.3,.22,2.)):
        fx.trail(leg,A(leg,"H0",(0,y0,0)),A(leg,"H1",(0,y1,0)),tex,col,life,S.ttrail,B=B,LE=LE,tr=[(0,.05),(.6,.15),(1,1)],width=[(0,1),(1,.35)],length=n_,mode=0,face=False)
    E(w,"Drop",DOT,(.4,.9),[(0,0),(.1,.4),(1,0)],FOAM,B=2,ori="FC",spd=(14,40),spread=(180,180),acc=(0,-60,0),drag=1.5,n=0,dur=.46,rate=110,env=.22)
    # ---- 59: the heel
    p=at("Slam",(.4,3.2,-1.2)); stage.take(S,src,("Wind Impact","Impact","Smoke"),p,dur=.16,size=1.25,hue=cool,rate=2.2,life=1.5)
    for q in p.children: c=q.props["CFrame"]; q.props["CFrame"]=(0.,-2.9,-6.9)+tuple(c[3:])
    p=at("Crown",(.4,.15,-8.2)); h=A(p,"Up",(0,1.2,0))
    for tx,life,size,n in(("76109550912270",.5,14,2),(RING2,.55,30,2),(RING,.75,44,2)): E(p,"Ring",tx,life,Gr(3,size,.14,.5),FOAM,B=1.8,tr=(.05,1,fx.EVEN),rot=(0,360),spin=(-160,160),n=n,env=2)
    for k,(v,n,sz) in enumerate((((55,95),46,1.5),((30,70),60,1.0))):                        # a ring of water that stands up and falls back
        E(p,"Crown",RAY,(.5,1.0),[(0,0),(.12,sz*2.2),(.7,sz*1.4),(1,0)],SEA,B=2.6,LE=.1,ori="PAR",rot=90,sq=1.7,disc=True,dir="Top",spd=v,spread=(24+14*k,24+14*k),acc=(0,-125,0),drag=.8,n=n,env=.6,z=.4)
    UPS=("14944433028","11794599322","15484052560")                                        # drawn water shooting up, from VFX Studio's library: dark copy, blue, white on top
    for k,tex in enumerate(UPS):
        E(h,"Edge",tex,(.55,.8),Gr(9,21-2*k,.2,.55),["0a2050","081232"],B=1,tr=0,ori="FC",flip="4x4",n=1,env=3,z=-1.5,spd=(2,8),spread=(50,50),rot=(-14,14)); E(h,"Blue",tex,(.5,.75),Gr(8,18-2*k,.2,.55),["6ba4ff","2a5ad8"],B=2.2,tr=0,ori="FC",flip="4x4",n=2,env=3,z=.2,spd=(2,12),spread=(60,60),rot=(-18,18)); E(h,"White",tex,(.45,.7),Gr(6,14-2*k,.2,.55),["ffffff","c8e0ff"],B=1.8,tr=0,ori="FC",flip="4x4",n=2,env=3,z=1,spd=(2,12),spread=(60,60),rot=(-22,22))
    E(h,"Mist",SMOKE,(.5,1.0),Gr(2,8,.18,.5),["ffffff","9cc4ff"],B=1,tr=(.6,1,fx.EVEN),rot=(0,360),ori="FC",dir="Top",spd=(10,44),spread=(60,60),acc=(0,-30,0),drag=3,flip="4x4",n=9,env=2,z=-2)
    E(h,"Drop",DOT,(.7,1.6),[(0,0),(.05,.6),(1,.1)],FOAM,B=2.4,ori="FC",dir="Top",spd=(30,95),spread=(62,62),acc=(0,-85,0),drag=.9,n=150,env=.35,z=.6); E(p,"Wet",GLOW,2.6,Gr(8,30,.08,.3),["0a1830"],B=1,tr=[(0,.15),(.7,.4),(1,1)]); E(h,"Flash",GLOW,.1,Gr(3,12,.2,.6),["ffffff","8ab8ff"],B=1.5,LE=.8,tr=gone,ori="FC",z=2)
    # ---- 74: it all comes back down
    p=at("Rain",(0,19,-7),(34,1,34)); E(p,"Rain",RAY,(.5,.6),[(0,2.4),(1,2.4)],["ffffff","c0dcff"],B=3,LE=.5,tr=.1,ori="PAR",rot=90,sq=2.6,dir="Bottom",spd=(36,42),n=0,dur=1.7,rate=330,env=.4)
    p=at("Rain",(0,.12,-7),(30,.1,30)); p.name="RainFloor"; p.props["Name"]="RainFloor"; E(p,"Tick",RING,(.2,.32),Gr(.2,1.8,.2,.6),FOAM,B=2,tr=(.2,1,fx.EVEN),n=0,dur=1.7,rate=120,env=.3)
    p=at("Land",(-9,.2,-D-8)); E(p,"Splash",DOT,(.4,.8),[(0,0),(.1,.4),(1,0)],FOAM,B=2,ori="FC",disc=True,dir="Top",spd=(16,40),spread=(50,50),acc=(0,-90,0),n=36,env=.2); E(p,"Ring",RING,.5,Gr(2,12,.16,.5),FOAM,B=1.2,tr=(.2,1,fx.EVEN),rot=(0,360))
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); print("lands",round(land)); print([(t,(a[t]["Head"][:3,3]).round(1).tolist(),(a[t]["Right Leg"]@[0,-1,0,1])[:3].round(1).tolist()) for t in(30,38,46,52,56,60,62)])
