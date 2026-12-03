"""Ink Rise (plans/05): a fist dragged through ink, and an uppercut that paints the sky. From the owner's InkSwing download."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage
HIT,DOWN,END=48,96,215
X,Z,D=-460.,500.,4.6
G=dict(yaw=-10,up=(0,1,0),pos=(0,-.04,0),R=(1.6,-1.25,.1),L=(-1.6,-1.15,-.3),face=(0,3))
MOVES=[
 dict(at=16,s=1.5,pose=dict(yaw=-58,up=(.22,1,-.2),pos=(.25,-1.2,.35),R=(1.55,-2.85,2.0),L=(-1.3,.15,-2.3),RE=(1.45,.45,.1),face=(0,10)),via=dict(R=(2.1,-1.2,1.0),L=(-2.0,-.2,-.8)),lag=dict(L=2)),
 dict(at=32,s=1.2,pose=dict(yaw=-66,pos=(.28,-1.32,.4),R=(1.5,-2.9,2.2))),
 # the whole body unwinds from the floor: the fist leaves it last
 dict(at=HIT-4,tail=.12,s=dict([("*",.8),("pos",1.1)]),hard=1.1,pose=dict(yaw=62,up=(-.05,1,.12),pos=(0,.0,-2.2),R=(.35,2.35,-4.1),L=(-1.3,-.5,-.6),RE=act.SR,face=(4,-30)),via=dict(R=(1.2,-2.75,-.6)),lag=dict(pos=-3,yaw=-1.5,R=1.2,L=1.5)),
 dict(at=66,s=1.9,pose=dict(yaw=168,up=(0,1,.06),R=(-1.45,2.5,-2.45),L=(1.8,-1.1,-2.0),face=(130,-26))),
 dict(at=DOWN,s=1.2,pose=dict(yaw=186,pos=(0,-.55,-2.2),R=(-2.5,-.5,-2.5),L=(2.4,-.6,-2.5),face=(176,12)),via=dict(R=(2.9,.9,.1)),lag=dict(R=4,L=2)),
 dict(at=138,s=2.4,pose=dict(yaw=188,pos=(0,-.04,-2.2),R=(-1.62,-1.22,-2.2),L=(1.62,-1.22,-2.2),face=(182,4))),
]
FALLS={1:[(.6,.7,0),(-.45,-1.75,DOWN+1,HIT+1)],-1:[(-.5,-.4,0),(-.45,-2.5,42,28),(.5,-2.7,DOWN-2,HIT+2)]}
def lift(t):
    if t<HIT: return None
    u=min((t-HIT)/(DOWN-HIT),1.); m=np.eye(4); m[1,3]=5.6*4*u*(1-u)*(1.25-.5*u) if u<1 else 0.; return m
THEM=[dict(at=30,s=1.6,pose=dict(up=(0,1,-.05),face=(0,24),R=(1.6,-.8,-.7),L=(-1.6,-.8,-.7))),dict(at=HIT+1,s=.42,hard=1.3,pose=dict(up=(0,1,.36),pos=(0,.3,.2),R=(1.9,-1.0,.6),L=(-1.9,-1.0,.6),face=(0,-56)),lag=dict(R=2,L=2.5)),dict(at=72,s=1.6,pose=dict(up=(0,1,.1),R=(2.3,.8,.2),L=(-2.3,.6,.3),face=(0,-20)))]
def actors():
    yaw=np.array([0.]*(END+1)); a=act.body(G,MOVES,END,FALLS,turn=.0,heading=[-18*act.smooth(t/16)*(1-act.smooth((t-30)/14))+186*act.smooth((t-HIT-2)/34) for t in range(END+1)],air={1:(HIT+2,DOWN),-1:(HIT+3,DOWN-1)},root=lift)
    fly=act.thrown(HIT+3,(-1.5,9),up=17,fall=95,spin=92); b=act.body({},THEM,END,{1:[(.55,.35,0)],-1:[(-.55,0,0)]},root=fly); return a,b,fly.land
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
    INK,NAVY,PALE="030306","0a1638","e8ecf4"; GLOW,RING,SMOKE,DOT,PATCH="284205403","92824085650493","87435985713613","13887114225","107821950776778"; UPS=("14944433028","11794599322","15484052560")
    # ---- the stroke: a ribbon off the fist, three strengths of one ink and the dry hairs of a brush
    arm=me.find("Right Arm")
    for w0,tex,col,B,LE,life,tr,w_ in((3.6,"12251461261",[NAVY],1,.45,1.0,[(0,0),(.6,.2),(1,1)],[(0,1),(1,.7)]),(2.7,"15398097961",[INK],0,0,.9,[(0,0),(.7,.05),(1,1)],[(0,1),(1,.55)]),(2.0,"12251461261",[INK],0,0,.75,[(0,0),(.75,0),(1,1)],[(0,1),(1,.35)]),(.5,"9035801067",[PALE],2,0,.45,[(0,0),(.6,.1),(1,1)],[(0,1),(1,.2)])):
        stage.ribbon(S,arm,(-w0,-1.1,0),(w0,-1.1,0),tex,col,life,(36,70),B=B,LE=LE,tr=tr,width=w_,length=1,mode=0,face=True)
    p=at("Pool",(1.5,.08,2.2)); 
    for tex,sz,LE in(("13784241004",9,0),("12263979438",7,0)): E(p,"Pool",tex,2.2,Gr(.5,sz,.2,.6),[INK],B=0,LE=LE,tr=[(0,0),(.8,.1),(1,1)],rot=(0,360),flip="4x4" if tex=="13784241004" else 0)
    E(p,"Soft",GLOW,2.2,Gr(1,6,.2,.6),[INK],B=0,tr=[(0,.1),(.8,.2),(1,1)],z=.1)
    d=A(arm,"Drip",(0,-1,0)); E(d,"Drop",DOT,(.3,.6),[(0,0),(.15,.34),(1,.1)],[INK],B=0,ori="FC",acc=(0,-50,0),spd=(0,5),spread=(180,180),n=0,dur=.75,rate=44,env=.15); E(d,"Coat",SMOKE,(.2,.35),(1.2,1.7,fx.EVEN),[INK],B=0,tr=(.2,1,fx.EVEN),rot=(0,360),ori="FC",flip="4x4",n=0,dur=.7,rate=26,env=.3,locked=True)
    # ---- 46: the download's own torn rings, stood on edge
    k=S.rbxw.new("Model","Rings",f); sl=S.ink.find("InkSlash").find("SlashMesh").children+S.ink.find("StartAuraMesh").find("StartAuraMesh1").children; shape=lambda i:next(m.find("Start") for m in sl if str(m.find("Start").props.get("MeshId")).endswith(i)); ring,torn=shape("5922911173"),shape("5922911391")
    for mesh,p0,q0,life,col,t in((ring,(5,4,5),(21,4,21),.55,INK,130),(torn,(6,5,6),(25,6,26),.7,NAVY,165),(ring,(4,3,4),(17,6,17),.4,"8a90a4",-150)): fx.solid(k,mesh,(x,5.0,-D+.6)+fx.mul(fx.rz(90),fx.rx(10)),None,p0,q0,turn=t,life=life,col=col,size_ease=fx.PLAIN,fade=fx.PLAIN)
    p=at("Column",(0,.2,-D)); h=A(p,"Up",(0,1.5,0)); E(h,"Paper",PATCH,.9,Gr(14,40,.12,.4),["ffffff"],B=1.4,LE=.5,tr=[(0,.1),(.6,.35),(1,1)],ori="FC",z=-9)
    for i,tex in enumerate(UPS):
        E(h,"Wash",tex,(.8,1.1),Gr(8,20-2*i,.2,.55),[NAVY],B=1,LE=.5,tr=.2,ori="FC",flip="4x4",n=1,env=3,z=-5,spd=(4,14),spread=(40,40),rot=(-12,12)); E(h,"Ink",tex,(.65,.95),Gr(6,16-2*i,.2,.55),[INK],B=0,tr=0,ori="FC",flip="4x4",n=1,env=3,z=-3,spd=(6,22),spread=(50,50),rot=(-16,16)); E(h,"Edge",tex,(.4,.55),Gr(3,7-i,.2,.55),[PALE],B=1,tr=.35,ori="FC",flip="4x4",n=1,env=2,z=.8,spd=(6,22),spread=(50,50),rot=(-16,16))
    E(h,"Drop",DOT,(.7,1.7),[(0,0),(.05,.7),(1,.15)],[INK],B=0,ori="FC",dir="Top",spd=(30,100),spread=(50,50),acc=(0,-80,0),drag=.9,n=110,env=.4,z=.6); E(p,"Ring",RING,.6,Gr(3,34,.14,.5),[INK],B=0,tr=(.1,1,fx.EVEN),rot=(0,360),spin=150,n=3,env=3); E(p,"Stain",GLOW,2.3,Gr(5,17,.08,.3),[INK],B=0,tr=[(0,.05),(.75,.2),(1,1)]); E(p,"Splat","12263979438",2.3,Gr(6,18,.08,.3),[INK],B=0,tr=[(0,0),(.75,.15),(1,1)],rot=(0,360),n=2,env=3)
    # the stroke itself: one tapered mark from the floor to the sky, three strengths of the same ink
    c=at("Stroke",(0,0,0)); a0,a1=A(c,"a",(.9,-.4,3.4)),A(c,"b",(-.2,21,-5.6))
    for tex,w0,w1,life,col,B,LE,z in(("7104844885",8.4,8.4,1.25,[NAVY],1,.5,-1.2),("7104844885",6.0,6.0,1.1,[INK],0,0,-.6),("7104844885",4.4,4.4,.95,[INK],0,0,-.4),("9035801067",3.0,1.4,.5,[PALE],2,0,.2)):
        fx.beam(c,"Ink",tex,a0,a1,((w0,w0*.55),(w1,w1*.55)),life,col,S.tbeam,B=B,LE=LE,z=z,texlen=1,speed=0,tr=[(0,0,0),(1,0,0)],fade=2.,hold=(.9,0,1,.3))
    t=A(them.find("Torso"),"Fly"); E(t,"Ink",SMOKE,(.5,1.0),Gr(1,4.2,.2,.6),[INK],B=0,tr=(.05,1,fx.EVEN),rot=(0,360),ori="FC",flip="4x4",n=0,dur=.6,rate=50,env=1,z=-1); E(t,"Drop",DOT,(.5,1.1),[(0,0),(.1,.5),(1,.1)],[INK],B=0,ori="FC",acc=(0,-50,0),spd=(2,12),spread=(180,180),n=0,dur=1.0,rate=50,env=.25)
    p=at("Drips",(0,20,-4),(22,1,22)); E(p,"Line","14128173698",(.55,.65),[(0,1.5),(1,1.5)],["101018"],B=0,tr=.1,ori="PAR",rot=90,sq=2.4,dir="Bottom",spd=(36,42),n=0,dur=1.1,rate=90,env=.4)
    p=at("Land",(1.5,.15,-D-9)); E(p,"Ring",RING,.5,Gr(2,13,.16,.5),[INK],B=0,tr=(.1,1,fx.EVEN),rot=(0,360),n=2); E(p,"Splat","12263979438",1.4,Gr(3,9,.1,.4),[INK],B=0,tr=[(0,0),(.7,.15),(1,1)],rot=(0,360))
    S.shift(s,(0.,0.,Z))
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); print("lands",round(land)); print([(t,(a[t]["Right Arm"]@[0,-1,0,1])[:3].round(1).tolist()) for t in(16,32,40,44,46,48,50,54,66,96)])
