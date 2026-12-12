"""Tidal Heel (plans/04): a flipping axe kick that brings a wheel of water down. From the owner's water wheel download."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, bodies as BD
UP,HIT,END=26,60,235
X,D=-960.,9.0
def path(t):
    if t<UP: return None
    u=min((t-UP)/(HIT-UP),1.); y=8.2*4*u*(1-u)*(1-.12*u); z=-6.6*(u**.92); a=-2*np.pi*(.28*u+.72*act.smooth(u)**1.15)
    c,s=np.cos(a),np.sin(a); R=np.eye(4); R[1:3,1:3]=[[c,-s],[s,c]]; m=np.eye(4); m[1,3],m[2,3]=y,z; return m@R if u<1 else m
def actors():
    fly=act.thrown(HIT+9,(9,8),up=7,fall=100,spin=92)
    a=BD.put(BD.tidal(END),path); b=BD.victim("crush",HIT,END,fly,30,26)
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
    GLOW,RING,RING2,SMOKE,DOT,RAY="284205403","92824085650493","122484551759506","16924846577","13887114225","14128173698"; SEA=["ffffff","6ba4ff","2a5ad8"]; FOAM=["ffffff","c8dcff"]
    src=next(r for r in S.rbx.load(os.path.expanduser("~/Downloads/water wheel os.rbxm"))[0]); cool=lambda r,g_,b_: (b_,g_*.85+.1*b_,r) if r>b_+.05 else (r,g_,b_)      # its orange sparks become water too
    # ---- 5: water runs in over the floor
    p=at("Pull",(0,.15,0),(13,.2,13)); e=E(p,"In",RAY,(.3,.5),[(0,0),(.5,1.8),(1,0)],SEA,B=3,LE=.3,ori="PAR",rot=90,sq=2.4,spd=(12,18),n=0,dur=.3,rate=80,env=.6); e.props.update(ShapeInOut=1,ShapeStyle=1,Shape=2)
    E(p,"Wet",GLOW,1.4,Gr(2,9,.3,.7),["0c1c38"],B=1,tr=[(0,1),(.2,.35),(.8,.5),(1,1)])
    p=at("Leap",(0,.12,0)); E(p,"Splash",DOT,(.4,.8),[(0,0),(.1,.4),(1,0)],FOAM,B=2,ori="FC",disc=True,dir="Top",spd=(18,44),spread=(40,40),acc=(0,-90,0),drag=1,n=50,env=.2); E(p,"Ring",RING,.45,Gr(2,15,.16,.5),FOAM,B=1.3,tr=(.15,1,fx.EVEN),rot=(0,360),n=2)
    # ---- 30: the wheel turns with the body. The torso carries it, so it flips exactly as they do
    t=me.find("Torso"); w=A(t,"Wheel"); leg=me.find("Right Leg")
    for y0,y1,tex,col,B,LE,life,n_ in((-6.2,.6,"10302438478",["ffffff","8cc0ff","1c48c8"],2.2,.1,.30,1.),(-6.8,-.4,"94971612927662",["6ba4ff","2a5ad8","081232"],3.,0,.36,1.),(-5.4,-1.4,"102335728934763",["ffffff","c8dcff"],2.6,.3,.22,2.)):
        stage.ribbon(S,leg,(0,y0,0),(0,y1,0),tex,col,life,(UP+6,HIT+1),B=B,LE=LE,tr=[(0,.05),(.6,.15),(1,1)],width=[(0,1),(1,.35)],length=n_,mode=0,face=False)
    E(w,"Drop",DOT,(.4,.9),[(0,0),(.1,.4),(1,0)],FOAM,B=2,ori="FC",spd=(14,40),spread=(180,180),acc=(0,-60,0),drag=1.5,n=0,dur=.46,rate=110,env=.22)
    # ---- 59: the heel
    p=at("Slam",(.4,3.2,-1.2)); stage.take(S,src,("Wind Impact","Impact","Smoke"),p,dur=.16,size=1.25,hue=cool,rate=2.2,life=1.5)
    for q in p.children: c=q.props["CFrame"]; q.props["CFrame"]=(0.,-2.9,-6.9)+tuple(c[3:])
    p=at("Crown",(.4,.15,-8.2)); h=A(p,"Up",(0,1.2,0))
    for tx,life,size,n in(("76109550912270",.5,14,2),(RING2,.55,30,2),(RING,.75,44,2)): E(p,"Ring",tx,life,Gr(3,size,.14,.5),FOAM,B=1.8,tr=(.05,1,fx.EVEN),rot=(0,360),spin=(-160,160),n=n,env=2)
    for k,(v,n,sz) in enumerate((((55,95),46,1.5),((30,70),60,1.0))):                        # a ring of water that stands up and falls back
        E(p,"Crown",RAY,(.5,1.0),[(0,0),(.12,sz*2.2),(.7,sz*1.4),(1,0)],SEA,B=2.6,LE=.1,ori="PAR",rot=90,sq=1.7,disc=True,dir="Top",spd=v,spread=(24+14*k,24+14*k),acc=(0,-125,0),drag=.8,n=n,env=.6,z=.4)
    for dx,dz,size,d in((0,-2.5,15.5,0),(-6,-1.,8.5,.05),(6.2,-2.,8,.09)):                         # real splash drawings (VFX Studio): a column with its own base, navy behind, blue, white on top
        u=A(p,"Column",(dx,size*.40,dz))
        for nm,k,col,B,z in(("Edge",1.1,["0c2c6a","081a44"],1,-1.6),("Blue",1.03,["4a9cff","2060d8"],1.2,-1),("White",.74,["f4faff","b8dcff"],1.0,-.4)): E(u,nm,"17612099597",.72,[(0,size*k*.8),(.15,size*k),(1,size*k*1.04)],col,B=B,tr=[(0,0),(.75,0),(1,1)],ori="FC",flip="2x2",delay=d,z=z)
    u=A(p,"Bowl",(0,2.6,0)); E(u,"Bowl","74130415768897",.5,Gr(7,15,.2,.6),["ffffff","a8d0ff"],B=1,tr=(0,.5,fx.EVEN),ori="FC",flip="4x4",n=1,z=2)
    E(h,"Mist",SMOKE,(.5,1.0),Gr(2,8,.18,.5),["ffffff","9cc4ff"],B=1,tr=(.5,1,fx.EVEN),rot=(0,360),ori="FC",dir="Top",spd=(10,44),spread=(60,60),acc=(0,-30,0),drag=3,flip="4x4",n=6,env=2,z=-2)
    E(h,"Drop",DOT,(.7,1.6),[(0,0),(.05,.6),(1,.1)],FOAM,B=2.4,ori="FC",dir="Top",spd=(30,95),spread=(62,62),acc=(0,-85,0),drag=.9,n=150,env=.35,z=.6); E(p,"Wet",GLOW,2.6,Gr(8,30,.08,.3),["0a1830"],B=1,tr=[(0,.15),(.7,.4),(1,1)]); E(h,"Flash",GLOW,.1,Gr(3,12,.2,.6),["ffffff","8ab8ff"],B=1.5,LE=.8,tr=gone,ori="FC",z=2)
    # ---- 74: it all comes back down
    p=at("Rain",(0,19,-7),(34,1,34)); E(p,"Rain",RAY,(.5,.6),[(0,2.4),(1,2.4)],["ffffff","c0dcff"],B=3,LE=.5,tr=.1,ori="PAR",rot=90,sq=2.6,dir="Bottom",spd=(36,42),n=0,dur=1.7,rate=330,env=.4)
    p=at("Rain",(0,.12,-7),(30,.1,30)); p.name="RainFloor"; p.props["Name"]="RainFloor"; E(p,"Tick",RING,(.2,.32),Gr(.2,1.8,.2,.6),FOAM,B=2,tr=(.2,1,fx.EVEN),n=0,dur=1.7,rate=120,env=.3)
    p=at("Land",(-9,.2,-D-8)); E(p,"Splash",DOT,(.4,.8),[(0,0),(.1,.4),(1,0)],FOAM,B=2,ori="FC",disc=True,dir="Top",spd=(16,40),spread=(50,50),acc=(0,-90,0),n=36,env=.2); E(p,"Ring",RING,.5,Gr(2,12,.16,.5),FOAM,B=1.2,tr=(.2,1,fx.EVEN),rot=(0,360))
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); act.check(b[:60],"other")
