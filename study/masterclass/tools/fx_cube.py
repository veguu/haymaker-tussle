"""My version of 'redcube', in ice blue: same body, same camera, same frames, my effects.
Being practised: one shape (the cube) at every size, from real blocks to specks; light pillars that stand still and thin out;
and a camera so low that the effects are walked through, not looked at."""
import math
ICE,DEEP,PALE,CYAN="2c8bff","0a2cff","a8d8ff","30d0ff"
HOT=["7ac6ff","2c6bff"]; FADE=["5ad0ff","1c3cff"]
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,G=fx.E,fx.grow; I=S.I; gone=(0,1,fx.EVEN); inout=[(0,1),(.3,0),(1,1)]
    s,d=S.redstage("RedMine",6,900.,Pieces="Ice",PieceEnd=(.15,.35,1.)); f=S.rbxw.new("Folder","Fx",s); x,y,z=900.,3.,0.
    at=lambda n,o,size,R=I: P(f,n,(x+o[0],y+o[1],z+o[2])+tuple(R),size)
    CUBES=("126951455870703",); HEX="72320817855123"; DOT="13887114225"
    def dust(p,n,v,k=1.,dir="Top",spread=(0,0),**q):
        """the specks of every stage: the same cubes, dots and thin lights, only faster or slower"""
        E(p,"Hex",HEX,(.5,1.5),[(0,0),(.19,.37*k),(1,0)],["00d8ff","0090ff"],B=6,spin=(-50,50),ori="FC",spd=(0,v),drag=5,dir=dir,spread=spread,z=2,n=n,env=.37*k,**q)
        E(p,"Dot",DOT,(.5,1.5),[(0,0),(.2,.62*k),(1,0)],["2c6bff"],B=10,LE=.5,rot=(0,360),spin=(-300,300),ori="FC",spd=(0,v),drag=5,dir=dir,spread=(spread[0]+15,spread[1]+15),z=2,n=n,env=.6*k,**q)
    def pillars(p,n):
        """light that does not fly: it stands, and gets thinner"""
        E(p,"Thin","81809824747454",(.5,1.5),[(0,0),(.2,.31),(1,0)],["1c90ff","0c2cff"],B=3,sq=G(2,0,.5,.9),rot=90,ori="PAR",spd=(0,50),drag=5,z=2,n=2*n,env=.3)
        E(p,"Tall","72508873685165",(.5,1),G(5,0,.6,.85),["1c50ff"],B=5,LE=.5,tr=(.56,1,fx.EVEN),sq=G(0,1,.5,.9),rot=-90,ori="PAR",spd=.1,drag=5,n=n,env=2)
    def rays(a,size,n,B=10): E(a,"Ray","14128173698",(.2,.5),G(size,0,.3,.67),["0390ff","0730ff"],B=B,LE=1,tr=gone,sq=G(0,1,.3,.67),rot=(0,360),spin=(-300,300),spd=.1,spread=(360,360),n=n,env=size*.4)
    def lens(a,size,life,col,B,ori="FC",z=2,tr=(.73,1,fx.EVEN),**q): E(a,"Lens","122583135220918",life,size,[col] if isinstance(col,str) else col,B=B,LE=1,tr=tr,ori=ori,z=z,**q)
    def smoke(a,size,v,col=("abd0ff","ffffff"),spread=(30,180)):
        E(a,"Smoke","87435985713613",(.2,2),G(0,size,.27,.6),list(col),B=1,tr=(.73,1,fx.EVEN),rot=(0,360),spin=(-50,50),ori="FC",dir="Front",spd=(v/4,v),spread=spread,drag=5,flip="4x4",n=20,env=size*.2)
        E(a,"Arc","17062568640",(.5,1),G(0,7,.3,.6),["a0d0ff"],B=1,LE=.5,tr=gone,rot=(0,360),spd=(0,10),spread=(15,15),drag=5,flip="4x4",n=5,env=3,z=2)
        E(a,"Air","73041967539025",(.5,1),G(0,10,.16,.58),["a0d0ff"],B=1,LE=.5,tr=(.5,1,fx.EVEN),rot=(0,360),spin=200,spd=(0,10),drag=5,n=2,env=3)
    # ---- 14: a step that glints
    p=at("step",(-5.6,-2.75,7.2),(4,.5,4)); a=A(p,"Step"); dust(p,5,50,.5,spread=(90,90)); rays(a,7,10,5)
    E(a,"Dial","75512937974560",(.2,.5),G(5,0,.36,.89),["19b0ff","1d50ff"],B=2.9,tr=G(0,1,.19,.8),rot=(0,360),spin=360,spread=(360,360),n=10,env=2,z=-1); lens(a,10,.2,"1180ff",1,z=8)
    # ---- 34: the jump. Fire under the feet, jets on the back, blocks thrown out behind
    R=tuple(v for v in fx.rx(60)); p=at("Boost",(-2.6,3.17,6.53),(8,8,7.2),R); b=S.boost; off=[900.-S.rhome[0],0,-S.rhome[2]]
    fx.move(p,tuple(p.props["CFrame"]),tuple(b[1][1][i]+off[i] for i in range(3))+tuple(b[1][1][3:])); t=P(f,"BoostTo",tuple(b[2][1][i]+off[i] for i in range(3))+tuple(b[2][1][3:])); t.props["AttributesSerialize"]=S.rbxw.attrs(Seconds=.3,Ease="Linear")
    a=A(p,"Fire",(0,0,1)); burst=dict(dur=.2,dir="Back")
    for tx,life,v in(("16846880120",.3,50),("16848303531",.3,100),("16860267787",.2,100)): E(a,"Flame",tx,life,(5,10,fx.EVEN),["54d0ff","0040ff"],B=6.2,tr=(0,1,fx.LATE),sq=(0,.82,fx.EVEN),rot=-90,ori="PAR",spd=v,drag=5,flip="4x4",rate=5,z=-5,**burst)
    for tx in CUBES: E(p,"Cube",tx,(.1,.5),[(0,0),(.3,1.75),(1,0)],["00d8ff","0090ff"],B=6,sq=G(0,1,.17,.49),rot=90,ori="PAR",spd=(0,120),drag=5,n=5,rate=20,env=1,**burst)
    for tx in("16859930558","96626727980511"): E(p,"Fog",tx,(.2,1),G(0,5,.38,.81),["2a8ae0","1048c0"],B=1.6,tr=(.82,1,fx.LATE),rot=(0,360),ori="FC",spd=(20,100),drag=5,flip="4x4",n=20,rate=35,env=2,**burst)
    dust(p,10,100,.8,**burst,rate=50); lens(a,(5,20,fx.EVEN),(.2,.5),"0088ff",3,tr=[(0,1),(.12,.94),(1,1)],n=10,rate=50,**burst)
    a0,a1=A(p,"Near",(0,0,-3.65)),A(p,"Far",(0,0,19.4))
    fx.beam(p,"Jet","15937996601",a0,a1,((7,0),(3,0)),.2,["0066ff"],S.tbeam,B=10,LE=1,texlen=1,speed=5,tr=[(0,1,0),(.13,1,0),(.3,0,0),(1,1,0)])
    fx.beam(p,"Jet","81142553627574",a0,a1,((7,7),(7,7)),.3,["47e0ff","4177ff","0101ff"],S.tbeam,B=5,LE=0,texlen=1,speed=5,z=-5,tr=[(0,1,0),(.29,0,0),(.63,0,0),(1,1,0)],fade=2)
    p=at("ground0",(-3.1,-2.75,5.2),(10,.5,10)); a=A(p,"Launch"); pillars(p,10); rays(a,7,10); smoke(a,10,80); dust(p,20,50)
    for tx,life,size,col,B,fl,w in(("84899020984442",1,G(0,5,.15,.58),["2a90ff","142c84"],10,4,0),("16878130833",1,G(0,7,.08,.41),["0a2c66"],1,0,200),("18254173589",1,G(0,7,.08,.41),["2a90ff"],1,"4x4",0)): E(a,"Ring",tx,life,size,col,B=B,LE=0 if B!=1 or fl==0 else .5,tr=gone,spin=w,flip=fl)
    E(a,"Pop","138487779668330",.1,G(13,5,.3,.67),["0390ff","0730ff"],B=10,LE=1,rot=(0,360),spd=.1,spread=(360,360),ori="FC"); lens(a,10,.2,"2a90ff",10,"UP"); lens(a,10,.2,"0350ff",10,"PERP")
    for n in("mfb1","mfb2"):                                                               # drawn fire on a solid, eight pictures long. The shape is the artist's, the colour mine
        q=S.rbxw.clone(S.red.find(n),f); S.shift(q,d)
        for k in q.walk():
            if k.cls=="Decal": k.props["Color3"]=(.1,3.6,14.)
            if k.cls=="Part": k.props["Anchored"]=True
    torso=s.find("Rig").find("Torso")                                                      # two jets of exhaust, one behind each shoulder, for a second
    for j in[k for k in torso.children if k.name=="right"]:
        far=next(k for k in j.children if k.cls=="Attachment"); j.children=[far]; on=dict(dur=1,dir="Bottom",locked=True)
        for tx,col,B,w,tl,sp,tr in(("14050906710",["203667"],1,(1.5,3),1,3,[(0,0,0),(.61,0,0),(1,1,0)]),("13075025861",["00a0ff","4370ff","091230"],10,(.5,2),1,1,[(0,1,0),(.2,.23,0),(1,1,0)]),("13315699616",["22c8ff","0048ff","000027"],8.5,(1.5,3),.5,1,[(0,0,0),(.61,0,0),(1,1,0)]),("8965648552",["55d0ff","4970ff","000027"],10,(.5,4),.5,2,[(0,1,0),(.2,.23,0),(1,1,0)])):
            fx.beam(torso,"Jet",tx,j,far,((w[0],w[0]),(w[1],w[1])),1.,col,S.tbeam,B=B,LE=1 if tx=="13075025861" else 0,texlen=tl,speed=sp,tr=tr)
        for tx,size in(("12356442287",2),("80330286700273",1.5),("80330286700273",2)): E(j,"Smoke",tx,(.2,.7),G(.2,size,.25,.65),["35b4ff","2a78e0","1c48a0","0a1a44"],B=2,times=[0,.35,.7,1],tr=gone,rot=-90,ori="PAR",spd=(20,80),spread=(15,15),drag=8,flip="4x4",rate=20,z=-1,env=.2,**on)
        E(j,"Dot",DOT,(.2,1),[(0,0),(.2,.31),(1,0)],["00a0ff","0040ff"],B=10,LE=.5,rot=(0,360),ori="FC",spd=(10,70),spread=(15,15),drag=5,rate=50,env=.3,**on)
        lens(j,G(1,5,.25,.65),.5,["00a0ff","0030ff"],10,"PAR",tr=[(0,1),(.3,.56),(1,1)],rate=10,rot=-90,spd=30,drag=2,**on)
    # ---- 75: the landing. Standing light, a wall that sinks, and 35 real cubes
    p=at("ground",(-1.6,-2.75,1.2),(10,.5,10)); a=A(p,"Land"); pillars(p,10); rays(a,7,10); smoke(a,5,40); dust(p,20,50)
    E(p,"Block","81809824747454",(.2,1),(2,0,fx.EVEN),["0a5cff","0030d0"],B=1.6,sq=1,ori="UP",spd=(20,50),drag=5,n=5,env=.8,z=2)
    E(p,"Needle","81729442315187",(.2,1),(.94,0,fx.EVEN),["050c23"],B=1,sq=3,ori="UP",spd=(10,50),drag=5,n=5,env=.8,z=2)          # the black twin: thin dark spikes between the bright ones
    E(p,"Fire","16860461660",(.5,1),G(0,5,.29,.68),["27b0ff","0b2c81","050c23"],B=1,LE=.5,tr=gone,rot=(0,360),ori="FC",spd=(0,50),drag=8,flip="4x4",n=10,env=.5)
    for tx,life in(("131725470525741",(.1,.5)),("123636824685062",(.1,.3))): E(a,"Crack",tx,life,G(0,12,.16,.64),["1770ff"],B=5,rot=(0,360),drag=5,flip="4x4",n=5,env=3)
    E(a,"Pop","138487779668330",.1,G(13,5,.3,.67),["0390ff","0730ff"],B=10,LE=1,rot=(0,360),spd=.1,spread=(360,360),ori="FC",z=5); lens(a,10,.2,"2a90ff",10,"UP"); lens(a,10,.2,"0350ff",10,"PERP")
    E(a,"Ring","18254173589",1,G(0,7,.08,.41),["2a90ff"],B=1,LE=.5,tr=G(0,1,.3,.8),flip="4x4")
    for m,col,glow,t in zip([m for m in S.red.find("ground").children if m.name=="cylinder"],((.05,.45,1.),(.02,.1,.5)),(288,256),((0.,0.),(.5,.5))):
        q=S.rbxw.clone(m,p); S.shift(q,d)                                                  # the rim glows, the wall behind it is dark and half see-through: the camera stands inside it
        at_=S.rbx.attrs(m.props["AttributesSerialize"]); q.props["AttributesSerialize"]=S.rbxw.attrs(EffectDuration=(1.,1.),EmitDelay=0,Part_Transparency_Start=t[0],Part_Transparency_End=t[1],Part_CFrame_Curve=at_["Part_CFrame_Curve"],Part_Size_Curve=at_["Part_Size_Curve"])
        for k in q.walk():
            if k.cls=="MeshPart": k.props.update(Color3uint8=col,Anchored=True,Material=glow,TextureID=""); k.props.pop("TextureContent",None)
    # ---- 162: the arm. Dials close on one point, a thin star grows there, threads come in trailing cubes
    arm=s.find("Rig").find("Right Arm"); arm.children=[k for k in arm.children if k.name!="charge"]; c=A(arm,"charge",(0,-1,0)); a=A(c,"Gather"); on=dict(locked=True)
    for size,col,B,LE,n,zz in((6,"1950ff",1,0,1,3),(4,"15a0ff",5,1,2,4)): E(c,"Star","13903581452",.6,G(0,size,.56,.81),[col],B=B,LE=LE,ori="FC",n=n,z=zz,**on)
    E(a,"Dial","75512937974560",(.7,1.2),G(8,0,.28,.73),["37a0ff","72c0ff"],B=2.9,tr=[(0,1),(.21,0),(.42,0),(1,1)],rot=(0,360),spin=(200,700),spread=(360,360),ori="FC",n=10,env=2,z=2,**on)
    E(a,"Swirl","2048097307",.5,G(7,0,.28,.73),["19b0ff","1d50ff"],B=2.9,tr=[(0,1),(.16,0),(.68,0),(1,1)],rot=(0,360),spin=360,ori="FC",z=2,**on)
    E(a,"Petal","120078029174414",(.5,1),5,["00d8ff","0090ff"],B=6,rot=(0,360),spread=(360,360),flip="4x4",n=5,z=2,**on)
    E(a,"Ray","87617291266023",1.2,10,["2ea0ff","2650ff"],B=2,LE=.5,tr=inout,sq=G(0,1,.5,.9),rot=(0,360),spin=300,spd=.1,spread=(360,360),n=5,z=2,**on)
    E(a,"Flare","90246218106752",.9,G(10,0,.36,.89),["19b0ff","1d50ff"],B=2.9,LE=1,tr=gone,rot=(0,360),ori="FC",z=2,**on); lens(a,G(10,0,.36,.89),1.2,"2060ff",1,tr=gone,z=3,**on)
    E(a,"Ring","18254173589",1.2,G(0,5,.36,.89),["2a90ff"],B=1,LE=.5,tr=G(0,1,.3,.8),ori="FC",flip="4x4",z=2,**on)
    r=fx.ribbon(a,"Thread",[(0,0,0),(5.5,0,-4),(5,0,-11),(0,0,-15)],[("16892370570",["0088ff"],3,.2)],.5,1.2,S.ttrail,A,P); r.props["AttributesSerialize"]=S.rbxw.attrs(Duration=(.5,.5),EmitCount=6,SpreadAngle=(360.,360.,0.))
    E(r.find("Piece"),"Cube",HEX,.2,(.8,0,fx.EVEN),["00d8ff","0090ff"],B=6,rot=(0,360),spin=(-50,50),ori="FC",n=3,dur=.4,rate=50)
    # ---- 199: the slash, on the one tilted plane of the sword
    p=at("slash",(.87,-.41,1.33),(10,1,10),(.95,.28,-.11,-.21,.89,.41,.21,-.37,.91)); a=A(p,"Cut"); burn=["3d90ff","2570ff","2238a2","07124d"]
    for tx,life,size,col,B,rot,w,sq,dr,tr in(("71388668613742",.7,8,burn,1,225,0,0,"Top",0),("112992912425881",.3,7,["31a0ff","2350ff"],4.4,120,0,0,"Bottom",0),("125934554957599",.5,6.5,["2a80ff"],5,0,0,0,"Top",0),("80275361728655",1,8,["2280ff","000c41","000000"],2,-65,0,0,"Top",0),
        ("114761326987204",.5,9,["0060ff","0f1c4b"],5,120,-100,0,"Top",gone),("95870663221025",.7,8,burn,10,-30,0,.2,"Bottom",0)): E(a,"Cut",tx,life,size,col,B=B,tr=tr,rot=rot,spin=w,sq=sq,dir=dr,flip="4x4",z=-1 if life>=.7 else 0)
    for life,size,w,LE,col in(((.35,.9),G(6,10,.28,.73),-360,-2,["31a0ff","3d70ff"]),((.3,.5),G(5,7,.28,.73),(-500,-300),-5,["31a0ff","091c4f"])): E(a,"Wind","76109550912270",life,size,col,B=10,LE=LE,tr=gone,rot=(0,360),spin=w,n=5,env=1.5)
    h=A(p,"Hit",(1,.25,-5.5)); away=dict(dir="Left",ori="FC")
    E(h,"Star","14221498728",.2,G(5,0,.28,.73),["1a70ff"],B=10,LE=1,rot=30,z=1,**away); E(h,"StarDark","14221498728",.2,G(6,0,.28,.73),["0c1c5f"],B=1,rot=30,**away)
    E(h,"Flare","90246218106752",.3,5,["37a0ff"],B=4.5,tr=gone,sq=G(0,-2,.28,.73),rot=15,z=1,**away); E(h,"Ray","87617291266023",.3,5,["3c80ff"],B=9.8,tr=gone,sq=.5,rot=(0,360),spin=(-300,300),spread=(360,360),n=3,dir="Left")
    w=A(p,"Wind",(1.1,-1.05,-2.4),(.95,-.26,.15,.28,.95,-.12,-.11,.16,.98)); smoke(w,5,50,spread=(15,180))
    E(w,"Fire","16860461660",(.5,1),G(0,5,.29,.68),["27b0ff","0b2c81","050c23"],B=1,LE=.5,tr=gone,rot=(0,360),ori="FC",dir="Left",spd=(0,50),spread=(15,180),drag=8,flip="4x4",n=10,env=.5)
    q=P(p,"Sparks",(x-3.22,y-.17,z-1.89,.95,.28,-.11,-.21,.89,.41,.21,-.37,.91),(1.75,2.5,9.75))
    E(q,"Line","84208535416388",(.5,1.5),[(0,0),(.13,.5),(1,0)],["2bb0ff","0040ff"],B=5,sq=2,rot=90,ori="PAR",dir="Right",spd=(20,50),drag=5,n=10,env=.5); dust(q,10,50,1.2,dir="Right",spread=(0,45))
    # the real pieces, in ice
    for n in("Cube","Block"):
        q=S.rbxw.clone(S.props.find(n),S.props); q.name=n+"Ice"; q.props["Name"]=n+"Ice"
        for k in q.walk():
            if k.cls in("Part","MeshPart"):
                k.props["Color3uint8"]=(.1,.42,1.) if k.name=="Cube2" or n=="Block" else (.05,.28,.95); k.props["Material"]=288 if k.name=="Cube2" or n=="Block" else 256
                if "TextureID" in k.props: k.props["TextureID"]=""
                k.props.pop("TextureContent",None)
            if k.cls=="SelectionBox": k.props["Color3"]=(.6,.88,1.)
