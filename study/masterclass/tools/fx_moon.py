"""Moonburst, fourth version (plans/08 Moonburst - rebuild.md): a solid glowing crescent is charged and held, thrown across a 26-stud gap, slices
into the target's chest and stays there, the fighter crashes down on it out of a leap and punches it in, it is squeezed gold through the sink-in
and bursts into small moons. The owner on the third: "the crescent should impale the target ... or like slice into the target". The owner on the first: "overuse of flat 2d effects ... extremely static ... a glowing mesh core
surrounded by particles"; on the second: "player too close, move happens to fast". Both bodies and the camera are keyed in Blender
(tools/moon_blender.py) and read here from its bake, out/moon/bodies.json; this file only reads them and hangs the effects on them."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, solid, blendclip
from solid import rot, slerp
BAKE="out/moon/bodies.json"
_bake=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..",BAKE),encoding="utf-8")); _ev=_bake["events"]
THROW,CATCH,PUNCH,BURST,END=_ev["THROW"],_ev["CATCH"],_ev["PUNCH"],_ev["BURST"],_ev["END"]
X,Z,D=-800.,500.,float(_bake["D"])
ease=lambda u: (lambda u:u*u*(3-2*u))(float(np.clip(u,0,1)))
out_=lambda u,p=3: 1-(1-float(np.clip(u,0,1)))**p
def actors():
    """both bodies as keyed in Blender (the target's throw is keyed there too), and where the target lands: the lowest its chest gets after the burst"""
    a,b=blendclip.clip(BAKE,"Fighter")[:END+1],blendclip.clip(BAKE,"Target")[:END+1]
    land=next(t for t in range(BURST+20,END) if min((b[t][p]@[0,-1,0,1])[1] for p in b[t])<-2.6); return a,b,land
def steps(a,lo,hi):
    """the frames the fighter's soles come down (measured from the keys), for the step sparks"""
    out=[]
    for t in range(lo,hi):
        for leg in("Right Leg","Left Leg"):
            y=lambda f: (a[f][leg]@[0,-1,0,1])[1]
            if y(t)<-2.95 and y(t-2)>-2.88 and not any(l==leg and t-f<5 for f,l in out): out.append((t,leg))
    return out
FOOT=np.array([0,3.,0])
BORN=16
def keyed(keys,t):
    """(frame, value, how it gets there): out = fast then settles, in = slow then fast, io = both ends soft"""
    for (t0,v0,_),(t1,v1,e) in zip(keys,keys[1:]):
        if t<=t1: u=max(0,(t-t0)/(t1-t0)); return np.array(v0,float)+(np.array(v1,float)-np.array(v0,float))*{"out":out_(u),"in":u**2.2,"io":ease(u)}[e]
    return np.array(keys[-1][1],float)
# thickness, length, depth. A sliver at first; it snaps open past its size, stretches as it flies, bites into the chest, and is squeezed smaller and brighter until it breaks
# In the hand it grows to an arm's length (half its flying size, so it never cuts the body or the floor), swells a little through the hold,
# draws in tight in the whip, then snaps open past full size as it leaves; at the fist it is squeezed small for the whole fold and bursts
SIZE=[(BORN,(.05,.12,.1),0),(30,(.3,.34,.4),"in"),(42,(.5,.55,.62),"out"),(70,(.52,.57,.65),"io"),(96,(.56,.6,.7),"io"),(THROW,(.45,.5,.55),"io"),(THROW+5,(.9,1.5,1.45),"out"),(THROW+11,(1.0,1.12,1.3),"io"),
      (CATCH-1,(1.05,1.2,1.35),"io"),(CATCH+2,(1.4,.8,.8),"out"),(CATCH+8,(1.0,.62,.9),"io"),(PUNCH-2,(1.05,.62,.9),"io"),
      (PUNCH+3,(1.45,.5,.66),"out"),(BURST-2,(1.6,.38,.46),"io"),(BURST,(2.4,.7,.8),"out")]   # it sinks in to about 5 studs tall (the body is 5)
hum=lambda t: 1+(.03+.04*float(np.clip((t-42)/54,0,1))*(t<THROW))*np.sin(t*(1.9+1.2*(PUNCH<=t)))
def blade(a,b):
    """where the blade is on every frame from its birth to the burst: drawn by the swing, thrown, and from the hit on lodged in the target's
    chest, moving with it: its bulge about 0.8 studs inside the chest, standing upright, facing back down the line. (place, turn, size)"""
    grip=np.array([[1.,0,0],[0,0,-1],[0,1,0]]); up=rot("y",180); out={}; F3=np.diag([-1.,1,-1])
    torso=lambda t: (np.array([0,3.,-D])+(b[t]["Torso"]@[0,0,0,1])[:3]*[-1,1,-1],F3@b[t]["Torso"][:3,:3])   # the target's chest, scene space
    def front(t): c,Rt=torso(t); return c+Rt@[0,0,-.5]                                    # the front of the chest (its own -z faces the fighter)
    arm=lambda t: (a[t]["Right Arm"][:3,:3]@grip,FOOT+(a[t]["Right Arm"]@[0,-1.7,0,1])[:3])
    R0,p0=arm(THROW); kc=keyed(SIZE,CATCH)*hum(CATCH)
    pc=front(CATCH)+[0,0,1.6*kc[2]-.8]                                                   # the bulge 0.8 inside the chest on the hit
    c0,Rt0=torso(CATCH); prel,Rrel=Rt0.T@(pc-c0),Rt0.T@up
    for t in range(BORN,BURST+2):
        k=keyed(SIZE,t)*hum(t)
        if t<=THROW: R,p=arm(t)
        elif t<CATCH:
            u=(t-THROW)/(CATCH-THROW); p=p0*(1-u)+pc*u; R=slerp(R0,up,out_((t-THROW)/11,2))
        else: c,Rt=torso(min(t,BURST)); p,R=c+Rt@prel,Rt@Rrel
        out[t]=(p,R,k)
    return out
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; I=S.I
    a,b,land=actors(); M=blade(a,b); S.clips["MoonFighter"],S.clips["MoonOther"]=act.rows(a),act.rows(b)
    S.clips["MoonCam"]={"CamPart":_bake["Cam"][:END+1]}                              # keyed in Blender, shakes included
    L=stage.LOOK; S.looks["Moon"]=dict(Fov=L(*[(f,v) for f,v in enumerate(_bake["Fov"][:END+1])]),
        Saturation=L((0,.05),(PUNCH,.05),(BURST-1,-.15),(BURST,-.6),(BURST+1,-.5,"Sine Out"),(BURST+4,.15),(END,.1)),
        Brightness=L((0,.02),(PUNCH,.02),(PUNCH+4,-.04,"Quad Out"),(BURST-1,-.07),(BURST,.08),(BURST+3,.04,"Quad Out"),(BURST+9,0),(END,.02)),
        Contrast=L((0,.1),(46,.18),(PUNCH,.2),(BURST-1,.28),(BURST+6,.2),(END,.12)),Tint=L((0,(1,1,1)),(END,(1,1,1))),Blur=L((0,0),(BURST,0),(BURST+2,8,"Sine Out"),(BURST+10,0)))
    cues={}
    def cue(t,*names): cues.setdefault(str(t),[]).extend(names)
    cue(16,"@Fighter/Right Arm/Rise"); cue(60,"@Fighter/Right Arm/Hum"); cue(BORN+1,*["@Solids/Core/Aura%d"%j for j in range(13)]); cue(THROW-2,"@Fighter/Right Arm/Swipe"); cue(THROW,"@Solids/Core/Stream")
    cue(CATCH,"@Solids/Core/Grind","Heels"); cue(176,"@Fighter/Right Arm/Charge"); cue(PUNCH,"Fold"); cue(BURST,"Blast"); cue(BURST+2,"@Other/Torso/Fly"); cue(land,"Land")
    for t in (160,PUNCH,BURST+4,BURST+16):                                                   # the push-off, the landing, the skid
        for leg in("Right Leg","Left Leg"): cue(t,"@Fighter/%s/Step"%leg)
    z0,z1=M[THROW+2][0][2],M[CATCH][0][2]; cuts=np.linspace(z0-2.2,z1+2.2,5)                       # the floor is cut where the crescent passes, piece by piece
    for j,zc in enumerate(cuts): cue(next(t for t in range(THROW,CATCH+1) if M[t][0][2]<=zc+2.2),"Cut%d"%j)
    s=S.scene("Moon",88,END,cues,CamClip="MoonCam",Look="Moon",BloomSize=44,Bloom=1.1,Clock=5.35); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","MoonFighter",(x,3.,0.)); them=stage.person(S,s,"Other","MoonOther",(x,3.,-D),"toward",grey=True); arm=me.find("Right Arm")
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,DOT,RAY,GLINT="284205403","13887114225","14128173698","11037778608"; PLASMA,ENERGY,MOON,ARC="70702055722501","12830011666","1266209505","138790489396431"
    G1,G2,GO=["f4ffe0","8cf06a","1fae3c"],["d8ffb8","47da4f","0e7a2a"],["fff6c8","ffc83a","d88a10"]; hot=dict(LE=1,ori="FC")
    # ---- the blade: a white-hot solid core, a green shell, a wide faint one, and four ghosts behind it
    B=solid.Solids(S,s,"Moon",(x,0,Z)); t0=BORN; ts=range(t0,BURST+1)
    core=B.add("Core",196,t0,[(M[t][0],M[t][1],M[t][2]*np.array([1.1,.98,.92]),0) for t in ts],"c8ffb4",light=("a8ffa0",1.1,20),grow=True)
    back=lambda t,d: M[t][0]-M[t][1][:,2]*d*M[t][2][2]
    B.add("Shell",196,t0,[(back(t,.1),M[t][1],M[t][2]*np.array([1.3,1.05,1.1])*(1+.03*np.sin(t*2.7)),.85*ease((t-PUNCH)/10)) for t in ts],"5aff78",mat=1584)   # it fades in the fold, leaving the gold
    def mid(t): i=int(np.floor(t)); k=t-i; A_,B_=M[max(i,t0)],M[min(max(i+1,t0),BURST+1)]; return A_[0]*(1-k)+B_[0]*k,slerp(A_[1],B_[1],k),A_[2]*(1-k)+B_[2]*k
    for g in range(1,4):                                                                   # faint copies: the eye reads them as speed
        rows=[]
        for t in range(THROW+1,CATCH+3): p,R,k=mid(max(t-1.1*g,BORN)); rows.append((p,R,k*np.array([.6,1-.04*g,.9]),min(1,.62+.1*g+.4*ease((t-CATCH+2)/4))))
        B.add("Ghost%d"%g,196,THROW+1,rows,"8cf06a")
    # a soft light that follows the curve, and streaks drawn by the whole edge
    curve=lambda y: (0.,float(y),float(1.6-.245*y*y)); edge=lambda y: (0.,float(y),float(2.3-.29*y*y)); full=(BURST-BORN)/60
    for j,y in enumerate(np.linspace(-3.7,3.7,13)):
        q=A(core,"Aura%d"%j,curve(y)); w_=1-.5*abs(y)/4
        E(q,"Soft",GLOW,full,[(0,.3*w_),(.05,.7*w_),(.13,1.8*w_),(.42,2.6*w_),(.44,3.6*w_),(.8,3.2*w_),(.93,3.2*w_),(1,1.0*w_)],["2fd048"],B=1.2,LE=1,tr=[(0,.8),(.13,.72),(.42,.5),(.44,.66),(.8,.62),(1,.4)],z=-.6,locked=True,ori="FC")   # brighter through the hold
        if j%3==0: E(q,"Wide",GLOW,full,[(0,0),(.05,.4),(.14,3*w_),(.42,4.5*w_),(.44,8*w_),(.93,6*w_),(1,1.5*w_)],["12a838"],B=.8,LE=1,tr=.86,z=-1.6,locked=True,ori="FC")
    for j,(y0,y1) in enumerate(((-3.9,-2.7),(-2.5,-1.0),(-.8,.8),(1.0,2.5),(2.7,3.9))):
        t_=fx.trail(core,A(core,"W%da"%j,curve(y0)),A(core,"W%db"%j,curve(y1)),"13821091893",["e8ffd0","47da4f","0e5a22"],.17+.03*(j%2),S.ttrail,B=2.4,LE=1,tr=[(0,.35),(.5,.7),(1,1)]); t_.props["AttributesSerialize"]=S.rbxw.attrs(From=THROW-1,To=CATCH+2)
    # what streams off it. The core's own -z is behind it
    def stream(name,dur,ys,rate,fast,gl=(3,11,13),gb=.5):
        m=A(core,name)
        for j,y in enumerate(ys):
            q=A(m,"E%d"%j,edge(y))
            E(q,"Streak",RAY,(.16,.38),[(0,0),(.2,2.2),(1,0)],G1,B=4.5,LE=1,ori="PAR",rot=90,sq=2.4,dir="Front",spd=fast,spread=(26,26),drag=2,n=0,dur=dur,rate=rate,env=.8)
            E(q,"Ember",DOT,(.4,1.1),[(0,0),(.08,.34),(1,0)],G1 if j%2 else GO,B=6,n=0,dur=dur,rate=rate*.8,dir="Front",spd=(2,fast[1]*.5),spread=(60,60),drag=2,acc=(0,5,0),env=.16,**hot)
            E(q,"Wisp",PLASMA if j%2 else ENERGY,(.22,.46),[(0,1.4),(.4,3.4),(1,4.4)],G2,B=2.2,tr=[(0,.5),(.25,.25),(1,1)],rot=(0,360),spin=(-120,120),dir="Front",spd=(3,9),spread=(30,30),n=0,dur=dur,rate=rate*.42,flip=8,z=-.6,env=.6,**hot)
        E(m,"Glow",GLOW,dur,[(0,gl[0]),(.15,gl[1]),(1,gl[2])],["2fd048"],B=gb,LE=1,tr=[(0,.75),(1,.7)],z=-1.5,locked=True,ori="FC")
        return m
    FLY,HOLD=(CATCH-THROW)/60,(PUNCH-CATCH)/60
    stream("Stream",FLY,(-3.6,-1.8,0,1.8,3.6),52,(16,40))
    # the wound (fourth version): one bright pop on the cut, then the lodged blade simmers: a small glow, few streaks, sparks bleeding out of the chest
    m=stream("Grind",HOLD,(-3.0,0,3.0),16,(8,20),gl=(2,4.5,5.5),gb=.35); q=A(m,"Jet",(0,-.4,3.0)); E(q,"Spark",RAY,(.12,.34),[(0,0),(.2,2.6),(1,0)],GO+G1[:1],B=6,LE=1,ori="PAR",rot=90,sq=2.6,spd=(26,70),spread=(180,180),drag=3,n=24,dur=HOLD,rate=22,env=.9,z=.6); E(q,"Flash",GLOW,.1,Gr(2.5,7,.2,.6),["f4ffe0","47da4f"],B=2,LE=1,tr=(0,1,fx.EVEN),ori="FC",z=1)
    for nm,dur in(("Stream",FLY),("Grind",HOLD)):                         # its surface is never still
        m=next(c for c in core.children if c.name==nm); sc=.85 if nm=="Stream" else .6
        for j,y in enumerate((-3.9,-2.6,-1.3,0,1.3,2.6,3.9)):
            q=A(m,"S%d"%j,curve(y*.92)); E(q,"Skin",ENERGY,(.12,.22),[(0,1.2*sc),(.5,2.7*sc),(1,2.2*sc)],G2 if j%2 else GO,B=1.3,LE=1,ori="FC",tr=[(0,.5),(.4,.35),(1,1)],rot=(0,360),spin=(-200,200),n=1,dur=dur,rate=16,flip=8,z=1.5,locked=True)
    # ---- the arm and the feet
    RISE=(THROW-16)/60                                                                        # the moonrise and the hold, 16 to the release
    g=A(arm,"Rise",(0,-.9,0)); E(g,"Glow",GLOW,RISE,[(0,0),(.3,1.6),(.85,2.3),(1,2.7)],["47da4f"],B=1.4,LE=1,tr=[(0,.6),(.3,.4),(1,.15)],z=.3,locked=True,ori="FC"); E(g,"In",DOT,(.3,.5),[(0,0),(.4,.3),(1,0)],G1+GO,B=6,n=0,dur=RISE,rate=40,spd=(-12,-5),spread=(180,180),env=.12,**hot); E(g,"Pull",RAY,(.14,.26),[(0,0),(.5,1.7),(1,0)],G1,B=4,LE=1,ori="PAR",rot=90,sq=2.4,spd=(-26,-14),spread=(180,180),n=0,dur=RISE,rate=26,env=.5); E(g,"Core",ENERGY,(.16,.26),[(0,.6),(.5,2.2),(1,1.4)],G2,B=2,LE=1,tr=[(0,.6),(.4,.1),(1,1)],rot=(0,360),spin=(-300,300),n=0,dur=RISE,rate=18,flip=8,z=.7,locked=True,ori="FC"); E(g,"White",GLOW,RISE,[(0,0),(.75,.9),(.93,1.6),(1,.3)],["f4ffe0"],B=2.4,LE=1,tr=[(0,.3),(1,0)],z=.8,locked=True,ori="FC")
    h=A(arm,"Hum",(0,-.9,0)); E(h,"In",DOT,(.25,.4),[(0,0),(.4,.32),(1,0)],GO+G1,B=6,n=0,dur=(THROW-60)/60,rate=120,spd=(-20,-9),spread=(180,180),env=.12,**hot); E(h,"Pull",RAY,(.12,.2),[(0,0),(.5,1.9),(1,0)],G1+GO,B=4.5,LE=1,ori="PAR",rot=90,sq=2.4,spd=(-34,-18),spread=(180,180),n=0,dur=(THROW-60)/60,rate=60,env=.5)   # faster and faster
    stage.ribbon(S,arm,(0,-.2,0),(0,-1.6,0),"13821091893",["f4ffe0","47da4f","0e5a22"],.2,(THROW-7,THROW+10),B=4,LE=1); stage.ribbon(S,arm,(0,-.7,0),(0,-1.3,0),"13821091893",["fff6c8","ffc83a","d88a10"],.16,(190,PUNCH+4),B=5,LE=1)
    w=A(arm,"Swipe",(0,-1.2,0)); E(w,"Speck",DOT,(.3,.7),[(0,0),(.1,.34),(1,0)],GO+G1,B=7,spd=(6,28),spread=(60,60),drag=3,n=16,dur=.14,rate=150,env=.15,**hot)
    GOLD=(PUNCH-176)/60                                                                       # the fist burns gold from the last strides to the punch
    c=A(arm,"Charge",(0,-1.1,0)); E(c,"Glow",GLOW,GOLD,[(0,.5),(.6,2.2),(1,3)],["ffc83a"],B=1.4,LE=1,tr=[(0,.6),(.6,.3),(1,.1)],z=.5,locked=True,ori="FC"); E(c,"Glint",GLINT,.16,[(0,0),(.4,3),(1,0)],["ffffff","fff0a0"],B=4,LE=1,spin=200,z=1,delay=GOLD-.2,locked=True,ori="FC"); E(c,"In",RAY,(.1,.18),[(0,0),(.4,1.8),(1,0)],GO,B=5,LE=1,ori="PAR",rot=90,sq=2.4,spd=(-34,-20),spread=(180,180),n=0,dur=GOLD,rate=90,env=.4)
    for leg in("Right Leg","Left Leg"):
        q=A(me.find(leg),"Step",(0,-1,0)); E(q,"Spark",RAY,(.14,.3),[(0,0),(.2,1.4),(1,0)],G1,B=4,LE=1,ori="PAR",rot=90,sq=2.2,dir="Back",spd=(12,30),spread=(50,30),drag=3,n=9,env=.5); E(q,"Ring",GLOW,.22,Gr(.5,5,.2,.6),["47da4f"],B=1,LE=1,tr=(.3,1,fx.EVEN))
    # ---- the floor it passes over and the heels it pushes
    for j,zc in enumerate(cuts):
        c=at("Cut%d"%j,(0,.14,float(zc)),(.6,.2,4.4)); E(c,"Line",RAY,(.5,1.0),[(0,0),(.1,3.0),(1,0)],G1,B=4,LE=1,ori="PERP",n=5,env=.5,tr=(0,1,fx.EVEN)); E(c,"Up",DOT,(.5,1.4),[(0,0),(.1,.3),(1,0)],G1+GO,B=6,acc=(0,7,0),spd=(3,14),spread=(40,40),drag=1,n=12,env=.14,**hot); E(c,"Wisp",PLASMA,(.4,.8),[(0,1),(.4,3),(1,4)],G2,B=1.6,tr=[(0,.4),(1,1)],rot=(0,360),n=4,flip=8,acc=(0,6,0),**hot)
    p=at("Heels",(0,.2,-D-2.5),(2.4,.2,5.0)); E(p,"Spark",RAY,(.2,.45),[(0,0),(.2,1.8),(1,0)],GO+G1[:1],B=5,LE=1,ori="PAR",rot=90,sq=2.4,spd=(10,34),spread=(80,80),acc=(0,-50,0),drag=1,n=6,dur=HOLD*.8,rate=70,env=.6)
    # ---- the punch and the fold: the crescent is squeezed small around the fist, turns gold, and draws the light in
    K=lambda num,frm,rows,col,name,**k_: B.add(name,num,frm,rows,col,**k_)
    K(196,PUNCH,[(M[t][0],M[t][1],M[t][2]*np.array([1.36,1.08,1.14]),1-.95*ease((t-PUNCH)/12)) for t in range(PUNCH,BURST+1)],"ffd27a","Gold",light=("ffc860",1.6,16))
    Cf=M[PUNCH][0]+[0,.2,-1.0]; fo=at("Fold",tuple(Cf),(4,4,4)); FOLD=(BURST-PUNCH)/60
    E(fo,"Gold",GLOW,FOLD,[(0,1.2),(.8,3.2),(1,.4)],["ffd27a","ffc83a"],B=2,LE=1,tr=[(0,.5),(.8,0),(1,.3)],z=1,locked=True,ori="FC")
    E(fo,"Suck",DOT,(.12,.16),[(0,.4),(1,0)],GO+G1[:1],B=6,spd=(-16,-12),n=0,dur=FOLD,rate=200,surf=True,**hot)
    E(fo,"Draw",RAY,(.1,.14),[(0,0),(.5,1.6),(1,0)],GO,B=5,LE=1,ori="PAR",rot=90,sq=2.4,spd=(-18,-14),n=0,dur=FOLD,rate=90,surf=True)
    # ---- the burst
    C=M[BURST][0]+[0,.2,-1.0]
    K(59,BURST,[(C,np.eye(3),.2+.7*out_(u/4),min(1,max(0,(u-1)/4))) for u in range(6)],"ffffff","Ball")
    K(59,BURST,[(C,np.eye(3),.4+2.3*out_(u/22),.1+.9*(u/22)) for u in range(23)],"49e85a","Dome",mat=1584)
    # shockwaves are thick solid rings. Their tube gets thinner as they open; whatever is flat is made of particles
    def ring(a0,a1,n_,tall): return lambda u: (a0+(a1-a0)*out_(u/n_))*np.array([1,tall*(1-.6*u/n_),1])
    r1,r2,r3=ring(.25,1.45,20,1.0),ring(.4,3.0,32,1.25),ring(.3,2.1,26,1.9)                       # each a little slower than before, for the longer afterglow
    K(343,BURST,[((C[0],C[1],C[2]+.3),rot("x",90)@rot("y",4*u),r1(u),max(0,(u-8)/13)) for u in range(22)],"c8ff9a","RingFist")
    K(394,BURST+1,[((C[0],1.0+.04*u,C[2]),rot("x",9)@rot("z",-7)@rot("y",3*u),r2(u),max(.12,(u-12)/22)) for u in range(35)],"9dff8a","RingFloor")
    K(394,BURST+3,[((C[0],C[1]+.5,C[2]),rot("z",26)@rot("y",3*u),r3(u),max(.2,(u-8)/20)) for u in range(29)],"ffdc8c","RingTilt")
    K(59,BURST,[(C+[0,2,0],np.eye(3),.01,u/70) for u in range(71)],"ffffff","Lamp",unseen=True,light=("b8ff90",3.5,45))
    B.done()
    st=at("Blast",tuple(C)); big=A(st,"Big"); fl=A(st,"Floor",(0,.25-C[1],0))
    E(big,"White",GLOW,.05,Gr(4,11,.2,.6),["ffffff","c8ff9a"],B=1.2,LE=1,tr=(0,1,fx.EVEN),ori="FC",z=3); E(big,"Halo",GLOW,.8,Gr(16,46,.15,.5),["49e85a","0e7a2a"],B=.6,LE=1,tr=(.5,1,fx.EVEN),ori="FC",z=-3); E(big,"Rain",DOT,(2.4,3.4),[(0,0),(.1,.3),(.8,.22),(1,0)],G1+GO,B=6,spd=(10,34),spread=(180,180),drag=2.6,acc=(0,-4,0),n=0,dur=1.2,rate=70,env=.14,delay=.3,**hot)
    E(big,"Ray",RAY,(.2,.5),[(0,0),(.15,7),(1,0)],G1+GO,B=5,LE=1,ori="PAR",rot=90,sq=2.7,spd=(50,150),spread=(180,180),drag=4,n=34,env=2.4); E(big,"Ember",DOT,(1.0,2.6),[(0,0),(.05,.44),(.7,.3),(1,0)],G1+GO,B=6,spd=(14,80),spread=(180,180),drag=3,acc=(0,-5,0),n=190,env=.2,**hot)
    E(big,"Plasma",PLASMA,(.45,.9),Gr(4,11,.2,.6),G2,B=1.2,tr=[(0,.2),(.3,.5),(1,1)],rot=(0,360),spin=(-60,60),spd=(8,34),spread=(180,180),drag=4,n=10,flip=8,env=3,z=-1,**hot)
    # the blade breaks into many small ones: glowing pictures, thrown out fast, snapping open and thinning away
    for nm,tx,num,sz,spd_,lf,hue in(("Big",MOON,12,2.5,(34,74),(1.4,2.2),G2),("Gold",MOON,14,2.0,(30,70),(1.5,2.4),GO),("Small",MOON,44,1.15,(40,120),(1.8,2.8),G2),("Thin",ARC,16,1.8,(50,120),(.5,1.1),G1)):
        E(big,nm,tx,lf,[(0,0),(.04,sz*1.45),(.1,sz),(.7,sz*.75),(1,0)],hue,B=2.8,LE=.85,ori="FC",rot=(0,360),spin=(-200,200),spd=spd_,spread=(180,180),drag=4.2,acc=(0,-3,0),n=num,env=sz*.35,z=.6)   # they drift down for about two seconds
    E(fl,"Light",GLOW,.8,Gr(14,60,.15,.5),["8cf06a","0e7a2a"],B=.7,LE=1,tr=(.4,1,fx.EVEN)); E(fl,"Flat","100035775651006",.5,Gr(4,34,.15,.5),["f4ffe0","47da4f"],B=2.6,LE=1,tr=(.05,1,fx.EVEN),rot=(0,360)); E(fl,"Flat2","12329133324",.7,Gr(3,26,.15,.5),["8cf06a","0e7a2a"],B=2.2,LE=1,tr=(.1,1,fx.EVEN),rot=(0,360),spin=60,delay=.05,n=2); E(fl,"Line",RAY,(.4,.9),[(0,0),(.12,9),(1,0)],G1+GO,B=4,LE=1,ori="PAR",rot=90,sq=2.6,spd=(40,90),spread=(4,180),dir="Front",drag=4,n=24,env=2.4)
    g=A(them.find("Torso"),"Fly"); E(g,"Trail",DOT,(.4,1.0),[(0,0),(.1,.5),(1,0)],G1+GO,B=6,n=0,dur=.9,rate=70,env=.2,spd=(0,5),spread=(180,180),**hot); E(g,"Wisp",PLASMA,(.3,.6),[(0,2),(1,4)],G2,B=2,tr=[(0,.3),(1,1)],rot=(0,360),n=0,dur=.7,rate=16,flip=8,**hot)
    lp=np.diag([-1,1,-1,1.])@b[land]["Torso"]; p=at("Land",(float(lp[0,3]),.2,float(lp[2,3])-D)); E(p,"Ring",GLOW,.4,Gr(2,16,.2,.6),["47da4f"],B=1.2,LE=1,tr=(.2,1,fx.EVEN)); E(p,"Spark",RAY,(.2,.5),[(0,0),(.2,2),(1,0)],G1,B=4,LE=1,ori="PAR",rot=90,sq=2.2,spd=(12,40),spread=(80,80),drag=3,n=24,env=.5)
    S.shift(f,(0.,0.,Z)); [S.shift(k,(0.,0.,Z)) for k in s.children if k.name in("Cam","Fighter","Other")]
if __name__=="__main__":
    a,b,land=actors(); M=blade(a,b); print([(t,M[t][0].round(1).tolist(),M[t][2].round(2).tolist()) for t in(30,42,70,96,104,110,120,136,150,200,210,218,224)],"lands",land)
    print("steps",steps(a,146,206))
    # the crescent in the hand against the body and the floor: its two tips (the length is its own y, 8 studs at scale 1) and its middle
    worst=[]
    for t in range(BORN,THROW+1):
        p,R_,k=M[t]; tips=[p+R_[:,1]*4*k[1]*s for s in(-1,0,1)]
        T=a[t]["Torso"]; ch=FOOT+T[:3,3]; hd=FOOT+a[t]["Head"][:3,3]
        worst.append((round(min(q[1] for q in tips),2),round(min(min(np.linalg.norm(q-ch),np.linalg.norm(q-hd)) for q in tips),2),t))
    print("lowest tip",min(worst),"\nnearest the chest or head",min(worst,key=lambda w:w[1]))
    # lodged: its tips against the floor, and the fighter's fist against its back, every frame from the hit to the burst
    low=[]
    for t in range(CATCH,BURST+1):
        p,R_,k=M[t]; tips=[p+R_[:,1]*4*k[1]*s for s in(-1,1)]; low.append((round(min(q[1] for q in tips),2),t))
    print("lodged: lowest tip",min(low),"at the hit",low[0],"at the punch",low[PUNCH-CATCH])
    fist=lambda t: FOOT+(a[t]["Right Arm"]@[0,-1,0,1])[:3]
    print("fist to the blade's middle",[(t,(fist(t)-M[t][0]).round(2).tolist()) for t in(PUNCH,PUNCH+10,BURST-2)])
