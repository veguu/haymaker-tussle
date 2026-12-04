"""Bloom: my own skill. One touch leaves a seed, petals close round them, and it bursts open."""
import numpy as np
import bloom_act as B
X=-300.; I=(1.,0,0,0,1.,0,0,0,1.); BACK=(-1.,0,0,0,1.,0,0,0,-1.)
# ---- the camera: frame, where it stands, what it looks at (studs from the flower's middle, the floor is 0), how far it leans
CAM=[(0,(6.5,3.3,-1.3),(-.2,3.4,-2.1),2),
     (30,(6.1,3.2,-1.0),(-.2,3.5,-1.6),3),
     (58,(6.8,2.6,8.5),(-1.4,3.7,0),4),
     (90,(5.4,1.9,17.5),(-2.8,5.2,1),3),
     (126,(4.6,1.6,22.6),(-3.1,7.2,1),-2),
     (140,(4.5,1.5,22.6),(-3.1,7.5,1),-2.5),
     (177,(3.9,1.5,20.8),(-3.2,7.5,1),-4),
     (184,(4.8,1.7,28.6),(-1.8,10.2,0),4),
     (215,(4.2,1.9,28.8),(-2.2,10.2,0),2),
     (262,(-4.2,2.8,23.0),(-5.4,4.6,7.5),0),
     (300,(-6.6,3.2,18.6),(-5.6,3.9,9.0),-1),
     (330,(-6.7,3.2,18.4),(-5.6,3.9,9.0),-1)]
SHAKE=[(138,.16,7),(180,.55,11)]                                                          # frame, studs, frames until it is half gone
def curve(keys,n):
    """through every key without a stop, never past it (monotone Hermite)"""
    t=np.array([k[0] for k in keys],float); v=np.array([[*k[1],*k[2],k[3]] for k in keys],float)
    d=np.diff(v,axis=0)/np.diff(t)[:,None]; m=np.zeros_like(v)
    for i in range(1,len(t)-1):
        a,b=d[i-1],d[i]; m[i]=np.where(a*b>0,2*a*b/np.where(a*b>0,a+b,1),0)
    out=[]
    for f in range(n):
        i=min(max(np.searchsorted(t,f,side="right")-1,0),len(t)-2); h=t[i+1]-t[i]; u=(f-t[i])/h
        out.append((2*u**3-3*u**2+1)*v[i]+(u**3-2*u**2+u)*h*m[i]+(-2*u**3+3*u**2)*v[i+1]+(u**3-u**2)*h*m[i+1])
    return np.array(out)
def camera(n):
    rows=[]
    for i,(ex,ey,ez,lx,ly,lz,roll) in enumerate(curve(CAM,n)):
        e=np.array([ex,ey,ez])+np.array([np.sin(i*.037),np.sin(i*.051+1),0])*.05      # a held camera is never quite still
        for f0,size,half in SHAKE:
            if i>=f0: e=e+np.array([np.sin(i*1.9),np.sin(i*2.7+1),0])*size*.5**((i-f0)/half)
        b=e-np.array([lx,ly,lz]); b/=np.linalg.norm(b); r=np.cross([0,1,0],b); r/=np.linalg.norm(r); u=np.cross(b,r)
        a=np.radians(roll); r,u=r*np.cos(a)+u*np.sin(a),u*np.cos(a)-r*np.sin(a)
        rows.append([round(float(v),4) for v in [*e,*np.stack([r,u,b],1).flatten()]])
    return rows
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,G=fx.E,fx.grow; x=X; gone=(0,1,fx.EVEN); soft=[(0,1),(.25,.35),(1,1)]
    S.clips["BloomFighter"],S.clips["BloomOther"]=B.make(); S.clips["BloomCam"]={"CamPart":camera(B.END+1)}
    S.looks["Bloom"]=dict(Fov=[[0,50,"Sine InOut"],[60,56,"Sine InOut"],[126,60,"Sine InOut"],[177,54,"Quart Out"],[184,70,"Sine InOut"],[225,66,"Sine InOut"],[300,44,"Linear"]],
        Saturation=[[0,0,"Linear"],[128,0,"Sine InOut"],[146,-.12,"Linear"],[178,-.12,"Quad Out"],[182,.12,"Sine Out"],[214,0,"Linear"]],
        Brightness=[[0,0,"Linear"],[134,0,"Sine InOut"],[150,-.05,"Linear"],[178,-.07,"Quad Out"],[183,.22,"Sine Out"],[206,0,"Linear"]],
        Contrast=[[0,0,"Linear"],[134,0,"Sine InOut"],[160,.14,"Linear"],[178,.16,"Quad Out"],[183,.3,"Sine Out"],[214,0,"Linear"]],
        Blur=[[0,0,"Linear"],[178,0,"Quad Out"],[182,10,"Sine Out"],[194,0,"Linear"]],
        Tint=[[0,(1,1,1),"Linear"],[178,(1,1,1),"Quad Out"],[183,(1,.88,.85),"Sine Out"],[216,(1,1,1),"Linear"]])
    cues={"25":["@Other/Torso/Touch"],"48":["@Other/Torso/Beat","Crack1"],"70":["@Other/Torso/Beat","Crack2"],str(B.RISE-1):["Rise"],str(B.SHUT-2):["Shut"],"164":["Breath"],str(B.BLOOM-1):["Burst","@Other/Torso/Fly"],"252":["Land"],"226":["Falling"],"281":["Home"]}
    s=S.scene("Bloom",7,B.END,cues,CamClip="BloomCam",Look="Bloom",BloomSize=40,Bloom=.8); f=S.rbxw.new("Folder","Fx",s)
    tip=(B.fighter()[0][282]["Left Arm"]@[0,-1,0,1])[:3]; hand=(x-float(tip[0]),3+float(tip[1])+.5,-float(tip[2])-.1)   # the clip walks in a space turned round
    P(s,"FlowerAt",(x,0.,0.)+I).props["AttributesSerialize"]=S.rbxw.attrs(Home=hand,HomeAt=282)
    src=S.red.find("Chewy_Good"); home=src.find("HumanoidRootPart").props["CFrame"]
    for name,clip,rot in(("Fighter","BloomFighter",BACK),("Other","BloomOther",I)):   # both stand at the flower's middle; the clips walk them
        r=S.body(s,src,(0,0,0),name); fx.move(r,tuple(home),(x,3.,0.)+tuple(rot)); r.props["AttributesSerialize"]=S.rbxw.attrs(Clip=clip)
        r.children=[c for c in r.children if c.cls!="Model"]                         # no sword: this one is empty-handed
        for q in r.walk(): q.children=[c for c in q.children if c.cls not in("ParticleEmitter","Beam","Trail")]
        if name=="Other":
            r.children=[c for c in r.children if c.cls not in("Accessory","Shirt","Pants","ShirtGraphic","BodyColors","CharacterMesh")]
            for q in r.walk():
                if q.cls in("Part","MeshPart") and q.props.get("Transparency",0)<.5: q.props["Color3uint8"]=(.8,.815,.84)
            torso=r.find("Torso")
    P(s,"Cam",(x,0.,0.)+I)
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,STAR,FLARE,RING,RING2="284205403","14221498728","90246218106752","92824085650493","122484551759506"
    SMOKE,BLACK,BLACK2,DOT,RAY="72664396360724","88067521974782","11822996479","13887114225","14128173698"
    ROSE,PETAL,PETAL2,CRACK,PATCH="18765222068","6602413638","6602421253","119458597983431","107821950776778"
    HOT=["fff0e0","ff5a4a","c8001c"]; RED=["ff3048","a80018"]; DUST=["b8a8a6","6a5a5a"]
    def petals(p,n,v,size,life=(1.2,2.6),spread=(180,180),acc=-14,drag=2.4,round_ones=True,**q):
        """loose petals: three drawings, tumbling, dark ones among the bright ones"""
        for tex,fl,col,k in((ROSE,"2",["ff2a44","b00020"],1.),(PETAL,0,["e80026","7a0014"],.8),(PETAL2,0,["5a0010","2a0008"],.9)):
            if tex==ROSE and not round_ones: continue                                   # near the lens a curled petal is only a red blob
            E(p,"Petal",tex,life,[(0,0),(.06,size*k),(.8,size*k),(1,0)],col,B=1.5,rot=(0,360),spin=(-260,260),ori="FC",spd=v,drag=drag,acc=(0,acc,0),spread=spread,flip=fl,n=max(1,n//3) if n else 0,env=size*.4,z=1,**q)
    # ---- 18: a palm on a chest. Something small stays there
    t=A(torso,"Touch",(0,.35,-.62)); on=dict(locked=True,ori="FC")
    E(t,"Seed",GLOW,1.25,[(0,0),(.08,1.1),(.3,.7),(.9,.7),(1,0)],["ff2a20"],B=1.6,LE=1,z=.6,**on); E(t,"Core",GLOW,1.25,[(0,0),(.06,.4),(.3,.28),(.9,.28),(1,0)],["ffc0a8"],B=2,LE=1,z=.8,**on)
    E(t,"Star",STAR,.28,[(0,0),(.25,1.0),(1,0)],["ff5a48"],B=2,LE=1,z=1,rot=20,**on); E(t,"Ring",RING,.45,G(.2,2.0,.2,.6),["ffb0a0"],B=1,LE=.3,tr=(.5,1,fx.EVEN),z=.7,**on)
    b=A(torso,"Beat",(0,.35,-.62)); E(b,"Seed",GLOW,.5,[(0,.6),(.18,2.4),(1,.4)],["ff2418"],B=2,LE=1,tr=[(0,0),(.5,.2),(1,1)],z=.9,**on); E(b,"Core",STAR,.35,[(0,0),(.25,2.2),(1,0)],["ffd0b8"],B=6,LE=1,z=1.2,**on)
    E(b,"Ring",RING,.5,G(.5,3.4,.2,.6),["ff5a50"],B=1.2,LE=.4,tr=(.5,1,fx.EVEN),z=.8,**on)
    w=A(torso,"Fly",(0,0,0)); E(w,"Smoke",SMOKE,(.4,.8),G(1,3.4,.2,.6),["e8d8d8","7a5a5a"],B=1,tr=(.3,1,fx.EVEN),rot=(0,360),ori="FC",spd=(0,3),spread=(180,180),flip="4x4",n=0,dur=.5,rate=46,z=-1)
    E(w,"Red",GLOW,(.2,.45),(2.6,0,fx.EVEN),["ff3a30","a00014"],B=2,LE=.8,ori="FC",n=0,dur=.45,rate=60,z=-2); petals(w,0,(2,9),.8,(.7,1.5),dur=.5,rate=14)
    p=at("Land",(3.2,.3,5.5)); E(p,"Dust",SMOKE,(.5,1.1),G(.8,3.6,.2,.6),DUST,B=1,tr=(.3,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(8,26),spread=(14,180),drag=4,flip="4x4",n=12,env=1); E(p,"Ring",RING,.4,G(2,12,.16,.5),["d8c8c8"],B=1,tr=(.4,1,fx.EVEN),rot=(0,360))
    # ---- 48, 70: the floor splits from their feet, wider with the second beat
    for n,size,last in(("Crack1",9,2.1),("Crack2",17,1.75)):
        p=at(n,(0,.06,0)); E(p,"Under",CRACK,last,G(size*.5,size,.06,.2),["1a0004"],B=1,tr=[(0,.1),(.85,.1),(1,1)],flip="4x4",rot=(0,360)); E(p,"Crack",CRACK,last,G(size*.5,size*.97,.06,.2),["ff5038","d0001c"],B=4,LE=.4,tr=[(0,0),(.12,.1),(.3,.5),(.85,.6),(1,1)],flip="4x4",rot=(0,360),z=.1)
        E(p,"Glow",GLOW,.45,G(size*.3,size*.9,.2,.5),["ff1a14"],B=1.5,LE=1,tr=(.4,1,fx.EVEN)); E(p,"Dust",SMOKE,(.4,.9),G(.4,2.2,.2,.6),DUST,B=1,tr=(.55,1,fx.EVEN),rot=(0,360),ori="FC",spd=(2,9),spread=(60,60),drag=4,flip="4x4",n=7)
    # ---- 87: every petal throws up its own piece of floor
    p=at("Rise",(0,0,0)); rng=np.random.RandomState(4)
    for k,order in enumerate((6,3,1,0,2,4,5)):
        a=np.radians(124)+(k+.5)/7*2*np.pi; c,d=np.cos(a),np.sin(a); t0=order*2.8/60; q=A(p,"Root",(c*3.4,.3,d*3.4)); g=dict(delay=t0)
        E(q,"Dust",SMOKE,(.4,.85),G(.8,4.2,.2,.6),DUST,B=1,tr=(.4,1,fx.EVEN),rot=(0,360),spin=(-40,40),ori="FC",spd=(6,24),spread=(55,55),drag=4,flip="4x4",n=9,env=1,**g)
        E(q,"Dark",BLACK,(.4,.8),G(.6,3.6,.2,.6),["2a1214","120406"],B=1,tr=(.2,1,fx.EVEN),rot=(0,360),ori="FC",spd=(8,22),spread=(45,45),drag=4,flip="4x4",n=4,z=-1,**g)
        E(q,"Glint",STAR,.2,[(0,0),(.3,3),(1,0)],["ff6a58"],B=4,LE=1,ori="FC",z=1,**g); E(q,"Speck",DOT,(.4,.9),[(0,0),(.1,.3),(1,0)],RED,B=5,LE=.5,ori="FC",spd=(10,45),spread=(40,40),drag=3,acc=(0,-20,0),n=8,env=.15,**g)
        for j in range(3):                                                             # real lumps: up, over and back into the ground
            e=a+rng.uniform(-.5,.5); R0,R1=rng.uniform(2.5,4.5),rng.uniform(7,12); h=rng.uniform(7,15); size=float(rng.uniform(.45,1.1))
            w=lambda r,y: (x+float(np.cos(e))*r,float(y),float(np.sin(e))*r)
            z=fx.ribbon(p,"Lump",[(c_[0]-x,c_[1],c_[2]) for c_ in(w(R0,0),w(R0+1,h),w(R1-1,h),w(R1,-1.2))],[],float(rng.uniform(.7,1.0)),.2,S.ttrail,A,P,delay=t0)
            b_=z.find("Piece"); b_.props.update(Transparency=0.,Color3uint8=(.33,.33,.35),Material=816); b_.props["size"]=(size,size*.7,size*.85)
    # ---- 136: it shuts
    p=at("Shut",(0,.3,0)); E(p,"Ring",RING,.55,G(8,34,.16,.5),["d8c8c8"],B=1,tr=(.35,1,fx.EVEN),rot=(0,360),spin=120,n=2); E(p,"Dust",SMOKE,(.5,1.0),G(1.2,4.5,.2,.6),DUST,B=1,tr=(.65,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,spd=(34,64),spread=(8,180),dir="Front",drag=4,flip="4x4",n=14,env=1.5)
    q=at("Shut2",(0,9,0)); petals(A(p,"Loose",(0,9,0)),12,(10,26),.9)
    # ---- 164: a breath in. Everything near is pulled to the bud
    p=at("Breath",(0,8,0),(34,24,34)); 
    for n,tex,size,col,k in(("Speck",DOT,.4,["ff8a70","ff2030"],34),("Petal",PETAL,.9,["e80026","7a0014"],10),("Line",RAY,1.2,["ffb0a0","ff2030"],12)):
        e=E(p,n,tex,(.22,.34),[(0,0),(.4,size),(1,0)],col,B=3,LE=.5 if n!="Petal" else 0,ori="PAR" if n=="Line" else "FC",rot=90 if n=="Line" else (0,360),spd=(38,52),sq=2 if n=="Line" else 0,n=0,dur=.2,rate=k*5,env=size*.3); e.props.update(ShapeInOut=1,ShapeStyle=1,Shape=1)
    # ---- 179: bloom
    p=at("Burst",(0,.35,0)); c=A(p,"Heart",(0,6,0)); g=A(p,"Floor"); up=A(p,"Up",(0,3,0))
    E(c,"White",GLOW,.2,G(10,46,.2,.6),["fff4e8","ff7a60"],B=4,LE=1,tr=[(0,0),(.4,.25),(1,1)],ori="FC",z=3); E(c,"Halo",GLOW,.6,G(20,58,.15,.5),["ff2018","900010"],B=1.2,LE=.25,tr=(.5,1,fx.EVEN),ori="FC",z=-6)
    E(c,"Star",STAR,.24,[(0,10),(.25,40),(1,0)],["ffd8c8"],B=5,LE=1,ori="FC",rot=12,z=4); E(c,"Flare",FLARE,.3,[(0,20),(.3,56),(1,30)],["ff5a48"],B=3,LE=1,tr=gone,ori="FC",z=3)
    E(c,"Ray",RAY,(.2,.4),G(14,40,.2,.6),HOT,B=3,LE=.35,tr=gone,sq=G(0,1,.3,.67),rot=(0,360),spin=(-60,60),spd=.1,spread=(360,360),n=12,env=10)
    E(g,"Light",PATCH,.28,G(20,66,.15,.5),["fff0e8","ff6a58"],B=2.5,LE=1,tr=(.1,1,fx.EVEN)); E(g,"Burn",GLOW,1.9,G(24,52,.06,.2),["120004"],B=1,tr=[(0,.2),(.5,.4),(1,1)])
    E(g,"Crack",CRACK,1.1,G(12,21,.05,.18),["ff3a30","a00014","200006"],B=2,LE=.2,tr=[(0,0),(.4,.3),(1,1)],flip="4x4",rot=(0,360),z=.2)
    for tex,size,life,col,w in((RING,84,.6,["ffe0d8","d89a94"],200),(RING2,66,.8,["ff6a60","5a0010"],-160)): E(g,"Ring",tex,life,G(12,size,.14,.5),col,B=1.6,tr=(.15,1,fx.EVEN),rot=(0,360),spin=w,n=2,env=5,z=.3)
    E(g,"Dust",SMOKE,(.7,1.7),G(2,8,.18,.55),["e0cccb","8a6a6a"],B=1,tr=(.5,1,fx.EVEN),rot=(0,360),spin=(-40,40),ori="FC",disc=True,dir="Front",spd=(50,125),spread=(9,180),drag=4.2,flip="4x4",n=26,env=2)
    E(up,"Dark",GLOW,1.5,G(22,74,.08,.3),["14020a"],B=0,tr=[(0,.1),(.5,.3),(1,1)],ori="FC",z=-10)                  # a wall of dark petals behind the flower (it was the smoke burst every other piece had)
    for n,size,v,col in((54,4.6,(18,78),["8a0018","3c0008"]),(40,3.2,(30,100),["c80a26","5a0010"])): E(up,"Wall",ROSE,(.8,1.45),[(0,size*.5),(.1,size),(1,size*.8)],col,B=1,tr=[(0,0),(.7,.05),(1,1)],rot=(0,360),spin=(-160,160),ori="FC",spd=v,spread=(64,64),drag=3.2,acc=(0,-6,0),flip="2x2",n=n,env=1.2,z=-7)
    petals(up,66,(40,120),1.5,(1.4,3.2),(75,75),drag=2.6); petals(up,9,(50,100),2.3,(1.1,1.9),(60,60),drag=2.6)
    E(up,"Ember",DOT,(.6,1.9),[(0,0),(.08,.6),(1,0)],["ffe0b0","ff5a3a","c0001c"],B=6,LE=.6,ori="FC",spd=(40,150),spread=(80,80),drag=3.2,acc=(0,-10,0),n=70,env=.35,z=1)
    E(up,"Streak",RAY,(.2,.5),[(0,0),(.2,1.6),(1,0)],HOT,B=4,LE=.8,sq=3,rot=90,ori="PAR",spd=(90,190),spread=(65,65),drag=3,n=22,env=.6)
    # ---- 226: the last ones drift down
    q=at("Falling",(0,17,0),(34,2,34)); petals(q,0,(0,3),1.1,(2.0,3.0),(180,180),acc=-5,drag=.8,round_ones=False,dur=1.1,rate=13)
    # ---- 281: the light comes home and goes out
    q=at("Home",(hand[0]-x,hand[1],hand[2])); E(q,"Glow",GLOW,.5,[(0,.9),(.2,1.7),(1,0)],["ffb060"],B=1.4,LE=1,tr=gone,ori="FC",z=1); E(q,"Star",STAR,.35,[(0,0),(.3,1.3),(1,0)],["ffd0a0"],B=2.5,LE=1,ori="FC",z=1.4)
    E(q,"Speck",DOT,(.5,1.1),[(0,0),(.1,.16),(1,0)],["ffd090","ff6a40"],B=5,LE=.6,ori="FC",spd=(1,5),spread=(180,180),drag=2,acc=(0,2,0),n=12,env=.08)
