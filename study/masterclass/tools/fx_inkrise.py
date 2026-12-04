"""Ink Rise (plans/05): a fist dragged through ink, and an uppercut that paints the sky. From the owner's InkSwing download."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, posed as B
HIT,DOWN,END=48,96,215
X,Z,D=-460.,500.,4.6
P_,H_,E_=B.P,B.hands,B.edit; R0=B.rest(); Y=B.A([0,0,0])
# almost sitting: the right hand drags in the ink behind, the left one guards, the chest is turned right away
DIP=H_(E_(B.mix(P_(58),P_(50,mirror=True)),yaw=-70,up=(.42,1,-.3),pos=(.2,-.95,.3),face=(0,10),tilt=-10),L=(-1.0,-.1,-2.2),LE=(-1.35,.7,-.6)); DIP.update(R=B.A([1.55,-2.7,2.1]),RE=B.A([1.45,.3,.3]))
DIP2=E_(DIP,yaw=-80,pos=(.25,-1.1,.35),up=(.5,1,-.32)); DIP2["R"]=B.A([1.5,-2.72,2.3])
RISE=B.moved(E_(P_(92),yaw=62,up=(-.2,1,.1),pos=(0,.0,0),face=(4,-30),tilt=6),0,0,-2.2,feet=True); RISE.update(R=B.A([.35,2.35,-4.1]),RE=act.SR)
for k_,v_ in(("RF",(.5,-3,-1.3)),("LF",(-.5,-3,-2.9))): RISE[k_]=B.A(v_)
# in the air: the fist stays up, the knees come apart, the body turns right round
TURN=dict(yaw=168.,up=B.A([0,1,.06]),R=B.A([-1.2,2.5,-2.45]),L=B.A([1.5,-1.0,-2.5]),face=B.A([130.,-26]),tilt=0.,RH=B.A([.65,-2.45,-.55]),RK=B.A([.6,-.75,-1.25]),LH=B.A([-.6,-2.75,1.0]),LK=B.A([-.5,-1.0,.1]))
def rotated(q,z=-2.2):
    """a pose that faces the other way, counted on from the spin"""
    M=B.ry(180); q=dict(q); g=lambda v: (M@[*v,1])[:3]
    for k in("pos","R","L","RF","LF","up"): q[k]=g(q[k])
    q["yaw"]=q["yaw"]+180.; q["face"]=q["face"]+B.A([180.,0]); return B.moved(q,0,0,z,feet=True)
LAND_=rotated(E_(B.mix(B.rest(mirror=True),P_(50)),up=(0,1,-.4),pos=(0,-.75,0),face=(0,14))); HOME=rotated(B.rest(mirror=True))
MOVES=[
 dict(at=17,s=1.5,pose=DIP,via=dict(R=(2.1,-1.2,1.0),L=(-1.6,-.2,-1.4)),lag=dict(L=2)),dict(at=33,s=1.2,pose=DIP2),
 # the whole body unwinds from the floor: the fist leaves it last
 dict(at=HIT-4,tail=.12,s=dict([("*",.8),("pos",1.1)]),hard=1.1,pose=RISE,via=dict(R=(1.2,-2.5,-.6)),lag=dict(pos=-3,yaw=-1.5,R=1.2,L=1.5)),
 dict(at=66,s=1.9,pose=TURN,fly=True),dict(at=DOWN,s=1.2,pose=LAND_,lag=dict(R=4,L=2)),dict(at=140,s=2.3,pose=HOME),
]
def lift(t):
    if t<HIT: return None
    u=min((t-HIT)/(DOWN-HIT),1.); m=np.eye(4); m[1,3]=5.6*4*u*(1-u)*(1.25-.5*u) if u<1 else 0.; return m
THEM=[dict(at=30,s=1.6,pose=dict(up=(0,1,-.05),face=(0,24),R=(1.6,-.8,-.7),L=(-1.6,-.8,-.7))),dict(at=HIT+1,s=.42,hard=1.3,pose=dict(up=(0,1,.36),pos=(0,.3,.2),R=(1.9,-1.0,.6),L=(-1.9,-1.0,.6),face=(0,-56)),lag=dict(R=2,L=2.5)),dict(at=72,s=1.6,pose=dict(up=(0,1,.1),R=(2.3,.8,.2),L=(-2.3,.6,.3),face=(0,-20)))]
def actors():
    yaw=np.array([0.]*(END+1)); a=B.body(R0,MOVES,END,turn=.0,heading=[-18*act.smooth(t/16)*(1-act.smooth((t-30)/14))+186*act.smooth((t-HIT-2)/34) for t in range(END+1)],air=(HIT+2,DOWN),root=lift)
    fly=act.thrown(HIT+3,(-1.5,9),up=17,fall=95,spin=92); b=B.dummy(THEM,END,fly); return a,b,fly.land
CAM=[(0,(8.6,1.2,1.4),(.6,2.3,-.6),-2),(30,(7.2,.9,1.2),(.6,1.6,0),-4),(44,(7.8,1.1,-.8),(.2,2.6,-2.4),-4),(HIT+2,(8.4,1.2,-2.6),(0,4.8,-3.4),4),(62,(12.4,1.0,-4.2),(0,8.4,-3.2),7),(DOWN,(12.8,1.1,-5.0),(0,6.4,-3.2),4),(END,(8.6,1.8,-8.6),(0,3.6,-2.8),0)]
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; I=S.I
    a,b,land=actors(); S.clips["InkRiseFighter"],S.clips["InkRiseOther"]=act.rows(a),act.rows(b); S.clips["InkRiseCam"]=stage.camera(CAM,END+1,shake=[(HIT,.5,7)])
    S.looks["InkRise"]=dict(Fov=stage.LOOK((0,50,"Sine InOut"),(34,44,"Quad In"),(HIT,52,"Quad Out"),(60,74,"Sine InOut"),(DOWN,68,"Sine InOut"),(END,52)),
        Saturation=stage.LOOK((0,0),(10,0,"Sine InOut"),(36,-.55),(HIT,-.6),(HIT+1,-1),(HIT+5,-1,"Sine Out"),(DOWN,-.6,"Sine InOut"),(170,0)),
        Contrast=stage.LOOK((0,0),(10,0,"Sine InOut"),(36,.1),(HIT,.1),(HIT+1,.95),(HIT+4,.95),(HIT+5,.3,"Sine Out"),(DOWN,.08),(170,0)),Brightness=stage.LOOK((0,0),(10,0,"Sine InOut"),(36,.04),(HIT+1,.1),(HIT+4,.1),(HIT+6,.12,"Sine Out"),(DOWN,.03),(170,0)),Blur=stage.LOOK((0,0),(HIT+4,0),(HIT+6,7,"Sine Out"),(HIT+15,0)))
    cues={"9":["Pool"],"12":["@Fighter/Right Arm/Drip"],str(HIT-2):["Rings"],str(HIT-1):["Stroke"],str(HIT+2):["Column","@Other/Torso/Fly"],"76":["Drips"],str(int(land)):["Land"]}
    s=S.scene("InkRise",53,END,cues,CamClip="InkRiseCam",Look="InkRise",BloomSize=24,Bloom=.3); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","InkRiseFighter",(x,3.,0.)); them=stage.person(S,s,"Other","InkRiseOther",(x,3.,-D),"toward",grey=True)
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    INK,NAVY,PALE="030306","0a1638","e8ecf4"; GLOW,RING,SMOKE,DOT,PATCH="284205403","92824085650493","120879598695287","13887114225","107821950776778"; UPS=("14944433028","11794599322","15484052560")
    # ---- the stroke: a ribbon off the fist, three strengths of one ink and the dry hairs of a brush
    arm=me.find("Right Arm")
    for w0,tex,col,B,LE,life,tr,w_ in((1.3,"12251461261",[NAVY],1,.45,1.0,[(0,0),(.6,.2),(1,1)],[(0,1),(1,.7)]),(1.0,"15398097961",[INK],0,0,.9,[(0,0),(.7,.05),(1,1)],[(0,1),(1,.55)]),(.7,"12251461261",[INK],0,0,.75,[(0,0),(.75,0),(1,1)],[(0,1),(1,.35)]),(.5,"9035801067",[PALE],2,0,.45,[(0,0),(.6,.1),(1,1)],[(0,1),(1,.2)])):
        stage.ribbon(S,arm,(-w0,-1.1,0),(w0,-1.1,0),tex,col,life*.5,(46,66),B=B,LE=LE,tr=tr,width=w_,length=1,mode=0,face=True)
    p=at("Pool",(1.5,.08,2.2)); 
    for tex,sz,LE in(("13784241004",9,0),("12263979438",7,0)): E(p,"Pool",tex,2.2,Gr(.5,sz,.2,.6),[INK],B=0,LE=LE,tr=[(0,0),(.8,.1),(1,1)],rot=(0,360),flip="4x4" if tex=="13784241004" else 0)
    E(p,"Soft",GLOW,2.2,Gr(1,6,.2,.6),[INK],B=0,tr=[(0,.1),(.8,.2),(1,1)],z=.1)
    d=A(arm,"Drip",(0,-1,0)); E(d,"Drop",DOT,(.3,.6),[(0,0),(.15,.34),(1,.1)],[INK],B=0,ori="FC",acc=(0,-50,0),spd=(0,5),spread=(180,180),n=0,dur=.75,rate=44,env=.15); E(d,"Coat",SMOKE,(.2,.35),(1.2,1.7,fx.EVEN),[INK],B=0,tr=(.2,1,fx.EVEN),rot=(0,360),ori="FC",flip="4x4",n=0,dur=.7,rate=26,env=.3,locked=True)
    # ---- 46: the download's own torn rings, stood on edge
    k=S.rbxw.new("Model","Rings",f); sl=S.ink.find("InkSlash").find("SlashMesh").children+S.ink.find("StartAuraMesh").find("StartAuraMesh1").children; shape=lambda i:next(m.find("Start") for m in sl if str(m.find("Start").props.get("MeshId")).endswith(i)); ring,torn=shape("5922911173"),shape("5922911391")
    for mesh,p0,q0,life,col,t in((ring,(5,4,5),(21,4,21),.55,INK,130),(torn,(6,5,6),(25,6,26),.7,NAVY,165),(ring,(4,3,4),(17,6,17),.4,"8a90a4",-150)): fx.solid(k,mesh,(x,5.0,-D+.6)+fx.mul(fx.rz(90),fx.rx(10)),None,p0,q0,turn=t,life=life,col=col,size_ease=fx.PLAIN,fade=fx.PLAIN)
    p=at("Column",(0,.2,-D)); h=A(p,"Up",(0,1.5,0)); E(h,"Paper",PATCH,.9,Gr(14,40,.12,.4),["ffffff"],B=1.4,LE=.5,tr=[(0,.1),(.6,.35),(1,1)],ori="FC",z=-9)
    E(h,"Splat","16132530029",(1.0,1.3),Gr(6,16,.08,.25),[INK],B=0,tr=[(0,0),(.6,.1),(1,1)],ori="FC",rot=(70,110),n=1,z=-3); E(h,"Burst",SMOKE,(.6,.9),Gr(4,10,.2,.5),["ffffff"],B=1,tr=0,ori="FC",flip="4x4",n=3,env=2,z=-1.5,spd=(6,20),spread=(50,50),rot=(0,360))
    E(h,"Drop",DOT,(.7,1.7),[(0,0),(.05,.7),(1,.15)],[INK],B=0,ori="FC",dir="Top",spd=(30,100),spread=(50,50),acc=(0,-80,0),drag=.9,n=110,env=.4,z=.6); E(p,"Ring",RING,.6,Gr(3,34,.14,.5),[INK],B=0,tr=(.1,1,fx.EVEN),rot=(0,360),spin=150,n=3,env=3); E(p,"Stain",GLOW,2.3,Gr(5,17,.08,.3),[INK],B=0,tr=[(0,.05),(.75,.2),(1,1)]); E(p,"Splat","12263979438",2.3,Gr(6,18,.08,.3),[INK],B=0,tr=[(0,0),(.75,.15),(1,1)],rot=(0,360),n=2,env=3)
    # the stroke itself: one brush arc, from behind the hip, under the fist and up over the other fighter. It follows the uppercut and turns with it
    p=at("Stroke",(0,5.0,-1.2))
    for tex,size,col,life,z,r in(("15149886056",14,["ffffff"],1.35,.4,34),("15149886056",16.2,[NAVY],1.15,-.8,26),("71465468734298",12.4,["ffffff"],.95,.9,40)):
        E(p,"Arc",tex,life,Gr(size*.72,size,.07,.22),col,B=1,LE=0,tr=[(0,0),(.7,.05),(1,1)],ori="FC",rot=r,spin=-9,z=z)
    t=A(them.find("Torso"),"Fly"); E(t,"Ink",SMOKE,(.5,1.0),Gr(1,4.2,.2,.6),[INK],B=0,tr=(.05,1,fx.EVEN),rot=(0,360),ori="FC",flip="4x4",n=0,dur=.6,rate=50,env=1,z=-1); E(t,"Drop",DOT,(.5,1.1),[(0,0),(.1,.5),(1,.1)],[INK],B=0,ori="FC",acc=(0,-50,0),spd=(2,12),spread=(180,180),n=0,dur=1.0,rate=50,env=.25)
    p=at("Drips",(0,20,-4),(22,1,22)); E(p,"Line","14128173698",(.55,.65),[(0,1.5),(1,1.5)],["101018"],B=0,tr=.1,ori="PAR",rot=90,sq=2.4,dir="Bottom",spd=(36,42),n=0,dur=1.1,rate=90,env=.4)
    p=at("Land",(1.5,.15,-D-9)); E(p,"Ring",RING,.5,Gr(2,13,.16,.5),[INK],B=0,tr=(.1,1,fx.EVEN),rot=(0,360),n=2); E(p,"Splat","12263979438",1.4,Gr(3,9,.1,.4),[INK],B=0,tr=[(0,0),(.7,.15),(1,1)],rot=(0,360))
    S.shift(s,(0.,0.,Z))
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); act.check(b[:40],"other"); B.wall(a,[0,14,26,40,45,48,52,60,70,84,96,104,130,170])
