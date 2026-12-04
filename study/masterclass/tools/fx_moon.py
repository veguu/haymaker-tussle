"""Moonburst, second version (plans/08): a solid glowing crescent is thrown, held back, and punched to pieces. The owner on the first: "overuse of flat 2d effects ... extremely static ... a glowing mesh core surrounded by particles".
Both bodies are animated in Eclipse Animator ("Crescent in Eclipse.rbxl"). Everything that flies glows."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, eclipse, solid
from solid import rot, slerp
THROW,CATCH,HIT,END=54,74,107,182
X,Z,D=-800.,500.,17.
PLACE="Crescent in Eclipse.rbxl"
ease=lambda u: (lambda u:u*u*(3-2*u))(float(np.clip(u,0,1)))
out_=lambda u,p=3: 1-(1-float(np.clip(u,0,1)))**p
def actors():
    a,b=eclipse.clip(PLACE,"Fighter")[:END+1],eclipse.clip(PLACE,"Target")[:END+1]; fly=act.thrown(HIT+1,(-7,21),up=13,fall=70,spin=88)
    b=[w if fly(t) is None else {p:fly(t)@m for p,m in w.items()} for t,w in enumerate(b)]; return a,b,fly.land
FOOT=np.array([0,3.,0])
BORN=THROW-5
def keyed(keys,t):
    """(frame, value, how it gets there): out = fast then settles, in = slow then fast, io = both ends soft"""
    for (t0,v0,_),(t1,v1,e) in zip(keys,keys[1:]):
        if t<=t1: u=max(0,(t-t0)/(t1-t0)); return np.array(v0,float)+(np.array(v1,float)-np.array(v0,float))*{"out":out_(u),"in":u**2.2,"io":ease(u)}[e]
    return np.array(keys[-1][1],float)
# thickness, length, depth. A sliver at first; it snaps open past its size, stretches as it flies, squashes on the guard, and is squeezed smaller and brighter until it breaks
SIZE=[(BORN,(.05,.12,.1),0),(THROW,(.3,.75,.5),"in"),(THROW+5,(.9,1.5,1.45),"out"),(THROW+11,(1.0,1.12,1.3),"io"),(CATCH-1,(1.05,1.2,1.35),"io"),(CATCH+2,(1.7,1.42,.62),"out"),(CATCH+8,(1.0,.98,1.12),"io"),(CATCH+13,(1.25,1.02,.92),"io"),(HIT-5,(1.35,.66,.74),"io"),(HIT-2,(1.6,.5,.5),"io"),(HIT,(2.4,.78,.8),"out")]
def blade(a,b):
    """where the blade is on every frame from its birth to the hit: drawn by the swing, thrown, stands up, and is held back. (place, turn, (thickness, length, depth))"""
    grip=np.array([[1.,0,0],[0,0,-1],[0,1,0]]); up=rot("y",180); out={}
    hands=lambda t: np.array([0,3.,-D])+np.mean([(b[t][k]@[0,-1.1,0,1])[:3] for k in("Right Arm","Left Arm")],axis=0)*[-1,1,-1]
    arm=lambda t: (a[t]["Right Arm"][:3,:3]@grip,FOOT+(a[t]["Right Arm"]@[0,-1.7,0,1])[:3])
    R0,p0=arm(THROW)
    for t in range(BORN,HIT+2):
        k=keyed(SIZE,t)*(1+.03*np.sin(t*1.9))
        if t<=THROW: R,p=arm(t)
        else:
            u=(t-THROW)/(CATCH-THROW); h=hands(min(max(t,CATCH),HIT)); tall=4*k[1]; goal=np.array([h[0],max(3.3,tall-.5),h[2]+2.33*k[2]])
            p=p0*(1-u)+goal*u if u<1 else goal; lean=8*ease((t-CATCH)/6)+14*ease((t-CATCH-6)/24); R=slerp(R0,up@rot("x",lean),out_((t-THROW)/11,2))
        out[t]=(p,R,k)
    return out
CAM=[(0,(-6.4,1.7,-8.6),(.1,2.9,-.2),-3),(44,(-.6,1.0,-8.4),(.2,2.8,-.2),-6),(THROW+1,(1.4,.9,-8.8),(.2,3.0,-.6),-7),
     (THROW+2,(13.5,2.0,-3.6),(0,3.8,-5.0),4),(CATCH,(12.8,1.6,-10.2),(0,4.0,-11.4),2),(94,(11.6,1.2,-13.0),(0,4.0,-13.8),-2),(HIT-1,(9.8,1.0,-14.6),(0,4.1,-15.2),-7),
     (HIT+2,(11.6,1.8,-14.0),(0,4.4,-16.4),-9),(HIT+16,(18.5,2.6,-10.0),(0,6.4,-17.4),-4),(142,(15.5,1.8,-8.6),(0,5.8,-16.6),-2),(END,(7.6,1.8,-9.4),(0,3.9,-15.2),0)]
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; I=S.I
    a,b,land=actors(); M=blade(a,b); S.clips["MoonFighter"],S.clips["MoonOther"]=act.rows(a),act.rows(b)
    S.clips["MoonCam"]=stage.camera(CAM,END+1,shake=[(THROW,.2,5),(CATCH,.5,8),(HIT,.75,14)])
    L=stage.LOOK; S.looks["Moon"]=dict(Fov=L((0,50,"Sine InOut"),(THROW-4,44,"Quad Out"),(THROW+1,62),(THROW+2,64,"Sine Out"),(CATCH,54,"Sine InOut"),(HIT-1,46),(HIT,50,"Quad Out"),(HIT+12,76,"Sine InOut"),(END,56)),
        Saturation=L((0,.05),(HIT,.05),(HIT+1,-.6),(HIT+2,-.5,"Sine Out"),(HIT+4,.15),(END,.1)),
        Brightness=L((0,.02),(HIT,0),(HIT+1,.08),(HIT+3,.04,"Quad Out"),(HIT+9,0),(END,.02)),
        Contrast=L((0,.1),(46,.18),(HIT,.2),(END,.12)),Tint=L((0,(1,1,1)),(END,(1,1,1))),Blur=L((0,0),(HIT,0),(HIT+2,8,"Sine Out"),(HIT+10,0)))
    cues={"16":["@Fighter/Right Arm/Rise"],str(THROW-2):["@Fighter/Right Arm/Swipe"],str(BORN+1):["@Solids/Core/Aura%d"%j for j in range(13)],str(THROW):["@Solids/Core/Stream","Cut"],str(CATCH):["@Solids/Core/Grind","Heels"],"74.5":["@Fighter/Right Leg/Step"],"81":["@Fighter/Left Leg/Step"],"87":["@Fighter/Right Leg/Step"],"95":["@Fighter/Left Leg/Step","@Fighter/Right Arm/Charge"],
        str(HIT):["Blast"],str(HIT+2):["@Other/Torso/Fly"],"117":["@Fighter/Right Leg/Step","@Fighter/Left Leg/Step"],str(int(land)):["Land"]}
    s=S.scene("Moon",88,END,cues,CamClip="MoonCam",Look="Moon",BloomSize=44,Bloom=1.1,Clock=5.35); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","MoonFighter",(x,3.,0.)); them=stage.person(S,s,"Other","MoonOther",(x,3.,-D),"toward",grey=True); arm=me.find("Right Arm")
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,DOT,RAY,GLINT="284205403","13887114225","14128173698","11037778608"; PLASMA,ENERGY,MOON,ARC="70702055722501","12830011666","1266209505","138790489396431"
    G1,G2,GO=["f4ffe0","8cf06a","1fae3c"],["d8ffb8","47da4f","0e7a2a"],["fff6c8","ffc83a","d88a10"]; hot=dict(LE=1,ori="FC")
    # ---- the blade: a white-hot solid core, a green shell, a wide faint one, and four ghosts behind it
    B=solid.Solids(S,s,"Moon",(x,0,Z)); t0=BORN; ts=range(t0,HIT+1)
    core=B.add("Core",196,t0,[(M[t][0],M[t][1],M[t][2]*np.array([1.1,.98,.92]),0) for t in ts],"c8ffb4",light=("a8ffa0",1.1,20),grow=True)
    back=lambda t,d: M[t][0]-M[t][1][:,2]*d*M[t][2][2]
    B.add("Shell",196,t0,[(back(t,.1),M[t][1],M[t][2]*np.array([1.3,1.05,1.1])*(1+.03*np.sin(t*2.7)),0) for t in ts],"5aff78",mat=1584)
    def mid(t): i=int(np.floor(t)); k=t-i; A_,B_=M[max(i,t0)],M[min(max(i+1,t0),HIT+1)]; return A_[0]*(1-k)+B_[0]*k,slerp(A_[1],B_[1],k),A_[2]*(1-k)+B_[2]*k
    for g in range(1,4):                                                                   # faint copies: the eye reads them as speed
        rows=[]
        for t in range(THROW+1,CATCH+3): p,R,k=mid(max(t-1.1*g,BORN)); rows.append((p,R,k*np.array([.6,1-.04*g,.9]),min(1,.62+.1*g+.4*ease((t-CATCH+2)/4))))
        B.add("Ghost%d"%g,196,THROW+1,rows,"8cf06a")
    # a soft light that follows the curve, and streaks drawn by the whole edge
    curve=lambda y: (0.,float(y),float(1.6-.245*y*y)); edge=lambda y: (0.,float(y),float(2.3-.29*y*y)); full=(HIT-BORN)/60
    for j,y in enumerate(np.linspace(-3.7,3.7,13)):
        q=A(core,"Aura%d"%j,curve(y)); w_=1-.5*abs(y)/4
        E(q,"Soft",GLOW,full,[(0,.3*w_),(.05,.8*w_),(.13,3.6*w_),(.8,3.2*w_),(1,4*w_)],["2fd048"],B=1.2,LE=1,tr=[(0,.8),(.1,.66),(.8,.62),(1,.4)],z=-.6,locked=True,ori="FC")
        if j%3==0: E(q,"Wide",GLOW,full,[(0,0),(.05,.5),(.14,8*w_),(1,6*w_)],["12a838"],B=.8,LE=1,tr=.86,z=-1.6,locked=True,ori="FC")
    for j,(y0,y1) in enumerate(((-3.9,-2.7),(-2.5,-1.0),(-.8,.8),(1.0,2.5),(2.7,3.9))):
        t_=fx.trail(core,A(core,"W%da"%j,curve(y0)),A(core,"W%db"%j,curve(y1)),"13821091893",["e8ffd0","47da4f","0e5a22"],.17+.03*(j%2),S.ttrail,B=2.4,LE=1,tr=[(0,.35),(.5,.7),(1,1)]); t_.props["AttributesSerialize"]=S.rbxw.attrs(From=THROW-1,To=CATCH+2)
    # what streams off it. The core's own -z is behind it
    def stream(name,dur,ys,rate,fast):
        m=A(core,name)
        for j,y in enumerate(ys):
            q=A(m,"E%d"%j,edge(y))
            E(q,"Streak",RAY,(.16,.38),[(0,0),(.2,2.2),(1,0)],G1,B=4.5,LE=1,ori="PAR",rot=90,sq=2.4,dir="Front",spd=fast,spread=(26,26),drag=2,n=0,dur=dur,rate=rate,env=.8)
            E(q,"Ember",DOT,(.4,1.1),[(0,0),(.08,.34),(1,0)],G1 if j%2 else GO,B=6,n=0,dur=dur,rate=rate*.8,dir="Front",spd=(2,fast[1]*.5),spread=(60,60),drag=2,acc=(0,5,0),env=.16,**hot)
            E(q,"Wisp",PLASMA if j%2 else ENERGY,(.22,.46),[(0,1.4),(.4,3.4),(1,4.4)],G2,B=2.2,tr=[(0,.5),(.25,.25),(1,1)],rot=(0,360),spin=(-120,120),dir="Front",spd=(3,9),spread=(30,30),n=0,dur=dur,rate=rate*.42,flip=8,z=-.6,env=.6,**hot)
        E(m,"Glow",GLOW,dur,[(0,3),(.15,11),(1,13)],["2fd048"],B=.5,LE=1,tr=[(0,.75),(1,.7)],z=-1.5,locked=True,ori="FC")
        return m
    stream("Stream",.34,(-3.6,-1.8,0,1.8,3.6),52,(16,40))
    m=stream("Grind",.54,(-3.0,0,3.0),44,(14,34)); q=A(m,"Jet",(0,-.4,3.0)); E(q,"Spark",RAY,(.12,.34),[(0,0),(.2,2.6),(1,0)],GO+G1[:1],B=6,LE=1,ori="PAR",rot=90,sq=2.6,spd=(26,70),spread=(180,180),drag=3,n=20,dur=.54,rate=110,env=.9,z=.6); E(q,"Flash",GLOW,.1,Gr(3,12,.2,.6),["f4ffe0","47da4f"],B=2,LE=1,tr=(0,1,fx.EVEN),ori="FC",z=1)
    for nm,dur in(("Stream",.34),("Grind",.54)):                         # its surface is never still
        m=next(c for c in core.children if c.name==nm); sc=.85 if nm=="Stream" else .6
        for j,y in enumerate((-3.9,-2.6,-1.3,0,1.3,2.6,3.9)):
            q=A(m,"S%d"%j,curve(y*.92)); E(q,"Skin",ENERGY,(.12,.22),[(0,1.2*sc),(.5,2.7*sc),(1,2.2*sc)],G2 if j%2 else GO,B=1.3,LE=1,ori="FC",tr=[(0,.5),(.4,.35),(1,1)],rot=(0,360),spin=(-200,200),n=1,dur=dur,rate=16,flip=8,z=1.5,locked=True)
    # ---- the arm and the feet
    g=A(arm,"Rise",(0,-.9,0)); E(g,"Glow",GLOW,.66,[(0,0),(.6,1.8),(1,2.6)],["47da4f"],B=1.4,LE=1,tr=[(0,.6),(1,.2)],z=.3,locked=True,ori="FC"); E(g,"In",DOT,(.3,.5),[(0,0),(.4,.3),(1,0)],G1+GO,B=6,n=0,dur=.6,rate=80,spd=(-12,-5),spread=(180,180),env=.12,**hot); E(g,"Pull",RAY,(.14,.26),[(0,0),(.5,1.7),(1,0)],G1,B=4,LE=1,ori="PAR",rot=90,sq=2.4,spd=(-26,-14),spread=(180,180),n=0,dur=.56,rate=44,env=.5); E(g,"Core",ENERGY,(.16,.26),[(0,.6),(.5,2.2),(1,1.4)],G2,B=2,LE=1,tr=[(0,.6),(.4,.1),(1,1)],rot=(0,360),spin=(-300,300),n=0,dur=.58,rate=22,flip=8,z=.7,locked=True,ori="FC"); E(g,"White",GLOW,.6,[(0,0),(.7,.9),(.9,1.5),(1,.3)],["f4ffe0"],B=2.4,LE=1,tr=[(0,.3),(1,0)],z=.8,locked=True,ori="FC")
    stage.ribbon(S,arm,(0,-.2,0),(0,-1.6,0),"13821091893",["f4ffe0","47da4f","0e5a22"],.2,(THROW-7,THROW+10),B=4,LE=1); stage.ribbon(S,arm,(0,-.7,0),(0,-1.3,0),"13821091893",["fff6c8","ffc83a","d88a10"],.16,(100,114),B=5,LE=1)
    w=A(arm,"Swipe",(0,-1.2,0)); E(w,"Speck",DOT,(.3,.7),[(0,0),(.1,.34),(1,0)],GO+G1,B=7,spd=(6,28),spread=(60,60),drag=3,n=16,dur=.14,rate=150,env=.15,**hot)
    c=A(arm,"Charge",(0,-1.1,0)); E(c,"Glow",GLOW,.22,[(0,1),(1,3)],["ffc83a"],B=1.4,LE=1,tr=[(0,.5),(1,.1)],z=.5,locked=True,ori="FC"); E(c,"Glint",GLINT,.16,[(0,0),(.4,3),(1,0)],["ffffff","fff0a0"],B=4,LE=1,spin=200,z=1,delay=.05,locked=True,ori="FC"); E(c,"In",RAY,(.1,.18),[(0,0),(.4,1.8),(1,0)],GO,B=5,LE=1,ori="PAR",rot=90,sq=2.4,spd=(-34,-20),spread=(180,180),n=0,dur=.16,rate=160,env=.4)
    for leg in("Right Leg","Left Leg"):
        q=A(me.find(leg),"Step",(0,-1,0)); E(q,"Spark",RAY,(.14,.3),[(0,0),(.2,1.4),(1,0)],G1,B=4,LE=1,ori="PAR",rot=90,sq=2.2,dir="Back",spd=(12,30),spread=(50,30),drag=3,n=9,env=.5); E(q,"Ring",GLOW,.22,Gr(.5,5,.2,.6),["47da4f"],B=1,LE=1,tr=(.3,1,fx.EVEN))
    # ---- the floor it passes over and the heels it pushes
    c=at("Cut",(0,.14,-8.4),(.6,.2,12)); E(c,"Line",RAY,(.5,1.0),[(0,0),(.1,3.0),(1,0)],G1,B=4,LE=1,ori="PERP",n=20,env=.5,tr=(0,1,fx.EVEN)); E(c,"Up",DOT,(.5,1.4),[(0,0),(.1,.3),(1,0)],G1+GO,B=6,acc=(0,7,0),spd=(3,14),spread=(40,40),drag=1,n=46,env=.14,**hot); E(c,"Wisp",PLASMA,(.4,.8),[(0,1),(.4,3),(1,4)],G2,B=1.6,tr=[(0,.4),(1,1)],rot=(0,360),n=14,flip=8,acc=(0,6,0),**hot)
    p=at("Heels",(0,.2,-D-1.6),(2.4,.2,4.6)); E(p,"Spark",RAY,(.2,.45),[(0,0),(.2,1.8),(1,0)],GO+G1[:1],B=5,LE=1,ori="PAR",rot=90,sq=2.4,spd=(10,34),spread=(80,80),acc=(0,-50,0),drag=1,n=6,dur=.5,rate=70,env=.6)
    # ---- 107: the fist goes through it
    C=M[HIT][0]+[0,.2,-1.0]; K=lambda num,frm,rows,col,name,**k_: B.add(name,num,frm,rows,col,**k_)
    K(59,HIT,[(C,np.eye(3),.2+.7*out_(u/4),min(1,max(0,(u-1)/4))) for u in range(6)],"ffffff","Ball")
    K(59,HIT,[(C,np.eye(3),.4+2.3*out_(u/16),.1+.9*(u/16)) for u in range(17)],"49e85a","Dome",mat=1584)
    # shockwaves are thick solid rings. Their tube gets thinner as they open; whatever is flat is made of particles
    def ring(a0,a1,n_,tall): return lambda u: (a0+(a1-a0)*out_(u/n_))*np.array([1,tall*(1-.6*u/n_),1])
    r1,r2,r3=ring(.25,1.45,14,1.0),ring(.4,3.0,22,1.25),ring(.3,2.1,18,1.9)
    K(343,HIT,[((C[0],C[1],C[2]+.3),rot("x",90)@rot("y",5*u),r1(u),max(0,(u-6)/9)) for u in range(16)],"c8ff9a","RingFist")
    K(394,HIT+1,[((C[0],1.0+.05*u,C[2]),rot("x",9)@rot("z",-7)@rot("y",4*u),r2(u),max(.12,(u-8)/15)) for u in range(24)],"9dff8a","RingFloor")
    K(394,HIT+3,[((C[0],C[1]+.5,C[2]),rot("z",26)@rot("y",4*u),r3(u),max(.2,(u-5)/14)) for u in range(20)],"ffdc8c","RingTilt")
    K(59,HIT,[(C+[0,2,0],np.eye(3),.01,u/44) for u in range(45)],"ffffff","Lamp",unseen=True,light=("b8ff90",3.5,45))
    B.done()
    st=at("Blast",tuple(C)); big=A(st,"Big"); fl=A(st,"Floor",(0,.25-C[1],0))
    E(big,"White",GLOW,.05,Gr(4,11,.2,.6),["ffffff","c8ff9a"],B=1.2,LE=1,tr=(0,1,fx.EVEN),ori="FC",z=3); E(big,"Halo",GLOW,.8,Gr(16,46,.15,.5),["49e85a","0e7a2a"],B=.6,LE=1,tr=(.5,1,fx.EVEN),ori="FC",z=-3); E(big,"Rain",DOT,(1.6,2.8),[(0,0),(.1,.3),(.8,.22),(1,0)],G1+GO,B=6,spd=(10,34),spread=(180,180),drag=2,acc=(0,-6,0),n=0,dur=.5,rate=90,env=.14,delay=.3,**hot)
    E(big,"Ray",RAY,(.2,.5),[(0,0),(.15,7),(1,0)],G1+GO,B=5,LE=1,ori="PAR",rot=90,sq=2.7,spd=(50,150),spread=(180,180),drag=4,n=34,env=2.4); E(big,"Ember",DOT,(1.0,2.6),[(0,0),(.05,.44),(.7,.3),(1,0)],G1+GO,B=6,spd=(14,80),spread=(180,180),drag=3,acc=(0,-5,0),n=190,env=.2,**hot)
    E(big,"Plasma",PLASMA,(.45,.9),Gr(4,11,.2,.6),G2,B=1.2,tr=[(0,.2),(.3,.5),(1,1)],rot=(0,360),spin=(-60,60),spd=(8,34),spread=(180,180),drag=4,n=10,flip=8,env=3,z=-1,**hot)
    # the blade breaks into many small ones: glowing pictures, thrown out fast, snapping open and thinning away
    for nm,tx,num,sz,spd_,lf,hue in(("Big",MOON,12,2.5,(34,74),(.8,1.6),G2),("Gold",MOON,14,2.0,(30,70),(.8,1.7),GO),("Small",MOON,44,1.15,(40,120),(.8,1.9),G2),("Thin",ARC,16,1.8,(50,120),(.5,1.1),G1)):
        E(big,nm,tx,lf,[(0,0),(.05,sz*1.45),(.13,sz),(.6,sz*.75),(1,0)],hue,B=2.8,LE=.85,ori="FC",rot=(0,360),spin=(-260,260),spd=spd_,spread=(180,180),drag=3.6,acc=(0,-8,0),n=num,env=sz*.35,z=.6)
    E(fl,"Light",GLOW,.8,Gr(14,60,.15,.5),["8cf06a","0e7a2a"],B=.7,LE=1,tr=(.4,1,fx.EVEN)); E(fl,"Flat","100035775651006",.5,Gr(4,34,.15,.5),["f4ffe0","47da4f"],B=2.6,LE=1,tr=(.05,1,fx.EVEN),rot=(0,360)); E(fl,"Flat2","12329133324",.7,Gr(3,26,.15,.5),["8cf06a","0e7a2a"],B=2.2,LE=1,tr=(.1,1,fx.EVEN),rot=(0,360),spin=60,delay=.05,n=2); E(fl,"Line",RAY,(.4,.9),[(0,0),(.12,9),(1,0)],G1+GO,B=4,LE=1,ori="PAR",rot=90,sq=2.6,spd=(40,90),spread=(4,180),dir="Front",drag=4,n=24,env=2.4)
    g=A(them.find("Torso"),"Fly"); E(g,"Trail",DOT,(.4,1.0),[(0,0),(.1,.5),(1,0)],G1+GO,B=6,n=0,dur=.9,rate=70,env=.2,spd=(0,5),spread=(180,180),**hot); E(g,"Wisp",PLASMA,(.3,.6),[(0,2),(1,4)],G2,B=2,tr=[(0,.3),(1,1)],rot=(0,360),n=0,dur=.7,rate=16,flip=8,**hot)
    p=at("Land",(7,.2,-D-25.5)); E(p,"Ring",GLOW,.4,Gr(2,16,.2,.6),["47da4f"],B=1.2,LE=1,tr=(.2,1,fx.EVEN)); E(p,"Spark",RAY,(.2,.5),[(0,0),(.2,2),(1,0)],G1,B=4,LE=1,ori="PAR",rot=90,sq=2.2,spd=(12,40),spread=(80,80),drag=3,n=24,env=.5)
    S.shift(f,(0.,0.,Z)); [S.shift(k,(0.,0.,Z)) for k in s.children if k.name in("Cam","Fighter","Other")]
if __name__=="__main__":
    a,b,land=actors(); M=blade(a,b); print([(t,M[t][0].round(1).tolist(),M[t][2].round(2).tolist()) for t in(50,54,58,64,74,76,82,90,102,107)],"lands",land)
