"""Moonburst (plans/08): a crescent moon is thrown, caught, and turns into a star. From the owner's SlashboomOSjax download. Both bodies are animated in Eclipse Animator ("Crescent in Eclipse.rbxl")."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, eclipse
THROW,CATCH,FOLD,STAR,END=54,74,100,108,215
X,Z,D=-800.,500.,17.
PLACE="Crescent in Eclipse.rbxl"
def actors():
    a,b=eclipse.clip(PLACE,"Fighter")[:END+1],eclipse.clip(PLACE,"Target")[:END+1]; fly=act.thrown(STAR+2,(-13,9),up=17,fall=66,spin=88)
    b=[w if fly(t) is None else {p:fly(t)@m for p,m in w.items()} for t,w in enumerate(b)]; return a,b,fly.land
def hands(w): return np.mean([(w[k]@[0,-1.1,0,1])[:3] for k in("Right Arm","Left Arm")],axis=0)
def moonpath(b):
    """where the moon is, seen from the scene's middle (the fighter's feet are at 0,0,0). It leaves the hand lying flat and stands up on the way"""
    held=lambda t: np.array([0,3.,-D])+hands(b[min(t,FOLD+6)])*[-1,1,-1]*[1,1,1]+[0,.1,.55]
    out=[]
    for t in range(END+1):
        if t<THROW: p=np.array([.4,3.3,-2.2]); r=80.
        elif t<CATCH: u=(t-THROW)/(CATCH-THROW); p=np.array([.4,3.3,-2.2])*(1-u)+held(CATCH)*u; r=80.*(1-min(1,u*1.4))**2
        else: p=held(min(t,STAR)); r=0.
        a=np.radians(r); c,s=np.cos(a),np.sin(a); m=np.eye(4); m[:3,:3]=[[c,-s,0],[s,c,0],[0,0,1]]; m[:3,3]=p-[0,3,0]; out.append(m)
    return out
CAM=[(0,(-4.6,1.5,-9.6),(.2,2.9,-.2),-3),(44,(-3.4,1.3,-8.0),(.3,2.8,-.2),-5),(THROW+1,(-3.2,1.3,-7.8),(.3,2.9,-.4),-5),
     (THROW+2,(12.5,2.6,-5.2),(0,3.3,-6.0),3),(CATCH,(12.0,2.4,-12.6),(0,3.4,-14.6),2),(FOLD-1,(10.4,2.2,-15.4),(0,3.5,-18.0),-2),
     (FOLD,(6.2,1.0,7.2),(1.4,4.6,-16.0),-3),(STAR-1,(6.0,1.0,6.8),(1.4,5.0,-16.0),-3),(STAR+5,(6.9,.9,9.2),(2.4,10.6,-16.0),-1),(150,(6.5,1.0,8.6),(2.4,10.0,-16.0),-1),(END,(5.4,1.6,7.4),(1.0,5.6,-14.0),0)]
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; gone=(0,1,fx.EVEN); I=S.I
    a,b,land=actors(); M=moonpath(b); S.clips["MoonFighter"],S.clips["MoonOther"]=act.rows(a),act.rows(b)
    rest=dict(zip(act.R.JOINTS,[None]*6)); still={p:m for p,m in a[0].items()}; inv=np.linalg.inv(still["Torso"]); S.clips["MoonPath"]=act.rows([{p:m@inv@q for p,q in still.items()} for m in M])
    S.clips["MoonCam"]=stage.camera(CAM,END+1,shake=[(THROW,.12,4),(CATCH,.35,6),(STAR,.7,9)])
    S.looks["Moon"]=dict(Fov=stage.LOOK((0,52,"Sine InOut"),(THROW-4,46,"Quad Out"),(THROW+1,60),(THROW+2,56,"Sine Out"),(CATCH,50,"Sine InOut"),(FOLD-1,42),(FOLD,60),(STAR-1,56,"Quad Out"),(STAR+6,74,"Sine InOut"),(END,58)),
        Saturation=stage.LOOK((0,0),(20,0,"Sine InOut"),(50,-.2),(THROW,-.2,"Quad Out"),(THROW+4,.05),(FOLD-4,.05,"Sine InOut"),(STAR-2,-.6),(STAR-1,-.6,"Quad Out"),(STAR+3,.15,"Sine Out"),(160,0)),
        Brightness=stage.LOOK((0,0),(20,0,"Sine InOut"),(50,-.12),(THROW+6,-.06),(FOLD-4,-.06,"Sine InOut"),(STAR-2,-.24),(STAR-1,-.24,"Quad Out"),(STAR+2,.1,"Sine Out"),(STAR+24,0,"Sine InOut"),(190,0)),
        Contrast=stage.LOOK((0,0),(20,0,"Sine InOut"),(50,.12),(FOLD,.12,"Sine InOut"),(STAR-2,.22),(STAR+3,.2,"Sine Out"),(170,0)),
        Tint=stage.LOOK((0,(1,1,1)),(50,(.94,1,.95)),(STAR-1,(.9,1,.92),"Quad Out"),(STAR+3,(1,.98,.86),"Sine Out"),(180,(1,1,1))),Blur=stage.LOOK((0,0),(STAR,0),(STAR+2,9,"Sine Out"),(STAR+13,0)))
    cues={"18":["@Fighter/Right Arm/Rise"],"20":["@Fighter/Right Arm/Moonrise"],str(THROW-2):["@Fighter/Right Arm/Swipe"],str(THROW):["@Moon/Torso/Moon","Cut"],str(CATCH):["@Moon/Torso/Caught","Heels"],str(FOLD):["@Moon/Torso/Fold"],str(STAR):["Star"],str(STAR+3):["@Other/Torso/Fly"],str(int(land)):["Land"]}
    s=S.scene("Moon",88,END,cues,CamClip="MoonCam",Look="Moon",BloomSize=36,Bloom=.9); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","MoonFighter",(x,3.,0.)); them=stage.person(S,s,"Other","MoonOther",(x,3.,-D),"toward",grey=True); moon=stage.person(S,s,"Moon","MoonPath",(x,3.,0.),grey=True)
    for q in moon.walk():
        if q.cls in("Part","MeshPart"): q.props["Transparency"]=1.; q.props["CastShadow"]=False
        q.children=[c for c in q.children if c.cls not in("Decal","SpecialMesh","Texture")]
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,DOT,RAY="284205403","13887114225","14128173698"; SLASH="132896267631926"; FIVE,LINE5,CUT5="12362728616","12362727262","12362726009"; GLINT,BURST,BEAMS="11037778608","11815755770","13427689179"
    GR,GO,DK=["b6f08a","47da4f","1c8a34"],["fff0b0","ffb822","e08a10"],"06140a"; on=dict(locked=True,ori="FC")
    src=next(n for r in S.rbx.load(os.path.expanduser("~/Downloads/SlashboomOSjax.rbxl"))[0] for n in r.walk() if n.cls=="Part" and n.name=="Slash"); sub=lambda n: next(k for k in src.walk() if k.cls=="Attachment" and k.name==n and any(c.cls=="ParticleEmitter" for c in k.children))
    sparks=lambda d,e: e.props["Texture"].split("/")[-1] not in("14152113700","14005262616")
    arm=me.find("Right Arm"); t=moon.find("Torso")
    # ---- 18: the arm begins to shine; specks drift into it
    g=A(arm,"Rise",(0,-.9,0)); E(g,"Glow",GLOW,.62,[(0,0),(.6,1.5),(1,2.2)],["47da4f"],B=1.2,LE=.9,tr=[(0,.6),(1,.2)],z=.3,**on); e=E(g,"In",DOT,(.3,.5),[(0,0),(.4,.28),(1,0)],GO+["80da44"],B=6,LE=.6,n=0,dur=.5,rate=56,spd=(-8,-4),spread=(180,180),env=.12,ori="FC")
    # ---- 52: one wide sweep from the hand
    stage.ribbon(S,arm,(0,-.2,0),(0,-1.5,0),"13821091893",["d8ffb0","47da4f","0e5a22"],.22,(THROW-7,THROW+6),B=4,LE=.3); stage.ribbon(S,arm,(0,-.9,0),(0,-1.7,0),"13821091893",[DK],.26,(THROW-7,THROW+6),B=0)
    w=A(arm,"Swipe",(0,-1.2,0)); E(w,"Speck",DOT,(.3,.7),[(0,0),(.1,.3),(1,0)],GO+GR[:2],B=7,LE=.5,ori="FC",spd=(6,26),spread=(60,60),drag=3,n=14,dur=.12,rate=120,env=.15)
    # ---- 54: the moon. The download's own two bent beams, upright, with a dark edge and a gold inner line
    def crescent(parent,name,k,life,w0=1.,w1=1.,at=(0,0,0),turn=None,ease=(.3,.0,.4,1.),**kw):
        """one bent beam from tip to tip, so there is no seam. Its back points along -z (turned by `turn`)"""
        m=A(parent,name); W=np.eye(3) if turn is None else np.array(turn,float); pt=lambda q: tuple(float(v) for v in W@np.array(q)+at)
        def o(x): x=np.array(x)/np.linalg.norm(x); n=np.array([1.,0,0]); return tuple(float(v) for v in (W@np.stack([x,n,np.cross(x,n)],1)).flatten())
        up,dn=A(m,"Up",pt((0,5*k,2.2*k)),o((0,-.5,-.87))),A(m,"Down",pt((0,-5*k,2.2*k)),o((0,-.5,.87)))
        for nm,wd,col,B,LE,z in(("Edge",4.3,[DK],0,0,-.3),("Body",3.6,["47da4f","80da44"],5,.1,0),("Heart",1.5,["fff0b0","ffb822"],5,.4,.3)):
            q=fx.beam(m,nm,SLASH,up,dn,((wd*k*w0,wd*k*w1),(wd*k*w0,wd*k*w1)),life,col,S.tbeam,B=B,LE=LE,z=z*min(1,k*2),texlen=1.,speed=0.,tr=[(0,0,0),(1,0,0)],fade=1.,ease=ease,**kw); q.props.update(CurveSize0=3.8*k,CurveSize1=3.8*k,TextureMode=0,Segments=40)
        return m
    crescent(arm,"Moonrise",.42,(THROW-20)/60,.02,1.,at=(0,-1.9,0),turn=[[1,0,0],[0,0,1],[0,-1,0]],ease=(.3,0,.5,1))      # held like a blade, its back away from the hand
    m=crescent(t,"Moon",.84,(FOLD-THROW+4)/60); crescent(t,"Fold",.84,9/60,1.,.02,ease=(.5,0,.8,.6))
    E(m,"Halo",GLOW,(FOLD-THROW)/60,[(0,0),(.05,5),(.8,5),(1,2)],["2c9a3c"],B=.6,LE=.6,tr=[(0,.65),(1,.6)],z=-1.2,**on)
    stage.adapt(S,[(d,q,e) for d,q,e in stage.layers(S,sub("Specs")) if "Spec" in e.name or "dot" in e.name][:4],m,size=.5,life=.8)
    for q in m.children[-4:]:
        if q.cls=="ParticleEmitter": q.props["AttributesSerialize"]=S.rbxw.attrs(EmitCount=0,EmitDelay=0.,EmitDuration=.36)
    c=at("Cut",(0,.14,-8.4),(.5,.2,12)); E(c,"Line",RAY,(.5,.9),[(0,0),(.1,2.6),(1,0)],["d8ffb0","47da4f"],B=4,LE=.5,ori="PERP",n=16,env=.5,tr=gone); E(c,"Leaf",DOT,(.5,1.3),[(0,0),(.1,.26),(1,0)],GR,B=5,LE=.4,ori="FC",acc=(0,6,0),spd=(1,8),spread=(50,50),n=34,env=.1)
    # ---- 74: caught. Sparks past both arms, dust off the heels
    h=A(t,"Caught",(0,0,-.4)); E(h,"Flash",GLOW,.1,Gr(2,8,.2,.6),["f4ffe0","47da4f"],B=1.8,LE=1,tr=gone,ori="FC",z=1); E(h,"Spark",RAY,(.12,.3),[(0,0),(.25,1.9),(1,0)],GO+GR[:1],B=6,LE=.5,ori="PAR",rot=90,sq=2.4,dir="Front",spd=(26,64),spread=(70,50),drag=3,n=16,dur=.42,rate=76,env=.6,z=.6)
    p=at("Heels",(0,.15,-D-1.6),(2.2,.2,4.6)); E(p,"Dust","135225004857852",(.4,.9),Gr(.8,3.2,.2,.6),["c8ccb8","5c604e"],B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",spd=(1,6),spread=(80,80),acc=(0,5,0),drag=2,flip="4x4",n=6,dur=.45,rate=34)
    # ---- 98: it folds up into one point
    q=next(c for c in t.children if c.name=="Fold"); E(q,"Shrink",GLOW,.18,[(0,9),(1,1)],["ffb822","47da4f"],B=1.6,LE=.9,tr=[(0,.8),(1,.1)],z=.8,**on); E(q,"Point",CUT5,.15,[(0,0),(.4,2.2),(1,4.4)],["fff8dc","ffd860"],B=5,LE=.5,rot=0,spin=260,z=4,**on)
    e=E(q,"In",RAY,(.14,.2),[(0,0),(.4,1.8),(1,0)],GO,B=5,LE=.6,ori="PAR",rot=90,sq=2.6,spd=(-46,-30),spread=(180,180),n=0,dur=.1,rate=240,env=.4)
    # ---- 108: the star, flat and five-pointed, with the download's rings and sparks behind it
    v=np.array(M[STAR][:3,3])+[0,3,0]; st=at("Star",(v[0],13.0,v[2]-.4)); big=A(st,"Big"); back=A(st,"Back"); fl=A(st,"Floor",(0,-12.8,0))
    up5=[(0,1.5),(.05,14),(.13,19.5),(.22,18.0),(.8,19),(.87,20.5),(1,.5)]; out5=[(0,0),(1,0)]
    for nm,tx,sz,col,B,LE,z in(("Dark",FIVE,1.16,[DK],0,0,2.0),("Green",FIVE,1.07,["47da4f"],2.4,.2,2.2),("Gold",FIVE,.94,["ffae10"],1.9,.1,2.4),("Facets",CUT5,.94,["ffe04a"],2.3,.15,2.6)): E(big,nm,tx,.72,[(u_,v_*sz) for u_,v_ in up5],col,B=B,LE=LE,tr=out5,rot=-26,spin=46,ori="FC",z=z)
    # the shine: rays turning behind it, gleams that jump from tip to tip, a flash when it breaks, and glitter that blinks
    E(back,"Rays",BEAMS,.74,[(0,14),(.15,44),(1,50)],["ffe07a","ffb822"],B=1.6,LE=1,tr=[(0,.1),(.75,.25),(1,1)],ori="FC",rot=0,spin=40,z=-1.5)
    for i in range(5):
        wait=.1+.1*i; q=np.radians(72*((i*2)%5)-(-14+42*(wait+.12))); R_=11.0
        e=E(A(st,"Tip%d"%i,(float(-np.sin(q)*R_),float(np.cos(q)*R_),0)),"Gleam",GLINT,.26,[(0,0),(.3,9.5),(1,0)],["ffffff","fff0a0"],B=4,LE=1,tr=[(0,0),(1,.2)],ori="FC",rot=0,spin=90,z=4.5,delay=wait)
    E(big,"Pop",BURST,.17,[(0,4),(.25,34),(1,8)],["ffffff","ffd84a"],B=3.5,LE=1,tr=[(0,0),(.5,.2),(1,1)],ori="FC",z=4,delay=.64)
    blink=[(0,0),(.12,.9),(.24,0),(.4,.95),(.52,0),(.68,.9),(.8,.1),(1,1)]
    for nm,w_,n in(("Glitter",.1,22),("GlitterB",.66,20)): E(big,nm,GLINT,(1.2,2.4),[(0,0),(.05,2.6),(.8,2.0),(1,0)],["ffe27a","ffc83a"],B=2.4,LE=.8,tr=blink,ori="FC",rot=0,spd=(12,70),spread=(180,180),drag=3,acc=(0,-5,0),n=n,env=.7,delay=w_,z=1.6)
    E(big,"Shine",GLOW,.5,[(0,16),(.4,11),(1,6)],["ffe89a","ffb822"],B=.8,LE=1,tr=[(0,.3),(.4,.7),(1,1)],ori="FC",z=3.2)
    E(big,"White",GLOW,.05,Gr(8,30,.2,.6),["ffffff","fff0b0"],B=2,LE=1,tr=gone,ori="FC",z=3); E(back,"Halo",GLOW,.9,Gr(18,44,.15,.5),["ffb822","1c8a34"],B=.9,LE=.6,tr=(.45,1,fx.EVEN),ori="FC",z=-3)
    stage.adapt(S,[l for l in stage.layers(S,sub("Spikes"))+stage.layers(S,next(k_ for k_ in src.walk() if k_.name=="Impact" and k_.cls=="Attachment" and any(c_.name=="YellowImpact" for c_ in k_.children))) if sparks(*l[::2])],back,at0=.22,size=1.5,life=1.3,z=-2)
    for nm,n,col in(("Little",26,GO[1:]),("LittleG",20,GR[1:])): E(big,nm,FIVE,(1.2,2.6),[(0,0),(.06,1.5),(.7,1.1),(1,0)],col,B=3.2,LE=.35,ori="FC",rot=(0,360),spin=(-160,160),spd=(20,78),spread=(180,180),drag=2.8,acc=(0,-7,0),n=n,env=.6,delay=.64 if n==26 else .05,z=1)
    E(big,"Outline",LINE5,.5,Gr(16,50,.15,.5),["80da44","1c8a34"],B=1.6,LE=.3,tr=(.1,1,fx.EVEN),rot=-14,spin=16,ori="FC",z=-1.5)
    E(fl,"Light",GLOW,.7,Gr(12,50,.15,.5),["ffb822","1c8a34"],B=1.1,LE=.7,tr=(.3,1,fx.EVEN))
    g=A(them.find("Torso"),"Fly"); E(g,"Trail",FIVE,(.5,1.0),[(0,0),(.15,.9),(1,0)],GO+GR[:2],B=3,LE=.3,ori="FC",rot=(0,360),spin=(-200,200),n=0,dur=.8,rate=30,env=.3,spd=(0,3),spread=(180,180))
    p=at("Land",(13,.2,-D-13.5)); E(p,"Dust","94299836143369",(.5,1.0),Gr(.8,4,.2,.6),["c8ccb8","5c604e"],B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(8,28),spread=(14,180),drag=4,flip="4x4",n=10,env=1)
    S.shift(s,(0.,0.,Z))
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); act.check(b[:100],"other"); M=moonpath(b); print([(t,M[t][:3,3].round(1).tolist()) for t in(54,60,74,90,100,108)],"lands",land)
