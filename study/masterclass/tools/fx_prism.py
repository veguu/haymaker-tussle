"""My version of 'slash blue', in aurora colours.
Being practised: everything lives 0.05 to 0.3 s and is born full size, layers are only ever seen as a pile,
a second hue sits inside every ramp, and after the cut everything is pulled in to one star before the blast."""
A1,A2,A3="ff5a4a","ff8a2c","ff2c86"           # coral, amber, rose
INK="2a0610"
turn=lambda h:h[2:4]+h[4:6]+h[0:2]
def add(S):
    fx,P,A=S.fx,S.P,S.A; G=fx.grow; I=S.I
    import layers
    own={}; now=["slash"]                      # which colours each drawing had, per stage. My own guesses at warm colours burned out to white
    for g in("slash","impact","slice","PreExplosion","explosion"):
        for x in S.vfx.find(g).walk():
            if x.cls=="ParticleEmitter": own.setdefault((g,x.props["Texture"].split("/")[-1].split("=")[-1]),layers.col(x.props["Color"]).split(">"))
    def E(parent,name,tex,life,size,col,**k):
        c=own.get((now[0],tex)); return fx.E(parent,name,tex,life,size,[turn(h) for h in c] if c else col,**k)
    s,o=S.bluestage("BlueMine",5,750.,"Aurora"); f=S.rbxw.new("Folder","Fx",s); back=(-1.,0,0,0,1.,0,0,0,-1.); x,y,z=o
    at=lambda n,away,size: P(f,n,(x,y,z-away)+back,size)
    def shards(p,col,spd,drag,spread,k=1.,n=1.,dur=0,rate=0,dir="Front",env=1.,life=1.):
        """what every stage throws: needles, dots, petals and a breath of coloured haze. One direction, very different lives"""
        q=dict(spd=spd,drag=drag,spread=spread,dir=dir,dur=dur,rate=rate)
        E(p,"Dot","13887114225",(.2,2*life),[(0,0),(.18,1.1*k),(1,0)],col,B=6,LE=1,rot=(0,360),spin=(-300,300),ori="FC",z=5,env=k*env,n=round(30*n),**q)
        E(p,"Needle","16879836402",(.2,life),[(0,0),(.15,1.5*k),(1,0)],col,B=6,LE=1,rot=90,ori="PAR",z=5,env=1.4*k*env,sq=G(2,0,.16,.65),n=round(15*n),**q)
        E(p,"Glint","16879578139",(.5,1.5*life),(.56*k,0,fx.EVEN),col,B=6,LE=1,rot=(0,360),spin=(-300,300),ori="FC",z=5,env=.5*k*env,flip="8x8",n=round(15*n),**q)
        for tx in("92808947460641","95131970461822"): E(p,"Petal",tx,(.15,life),(1.5*k,0,fx.EVEN),[A3,A2,A3],B=10,rot=(0,360),spin=(-200,200),ori="FC",z=5,flip="4x4",n=round(10*n),**q)
        E(p,"Haze","80300446146363",(.2,1.5*life),G(7.5*k,15*k,.16,.65),col,B=1,LE=1,tr=[(0,1),(.18,.9),(1,1)],rot=(0,360),spin=(-50,50),ori="FC",env=2*k,n=round(12*n),spd=(spd[0],spd[1]*.4),drag=drag,spread=spread,dir=dir,dur=dur,rate=rate)
    # ---- frame 0: the cut. Nothing grows: ten drawings are simply there, at slightly different angles, and gone
    p=at("slash",0,(22.5,4.5,22.5)); shards(p,[A1],(15,112),5,(30,120)); a=A(p,"Cut")
    gone=(0,1,fx.EVEN)
    for tx,life,size,col,B,LE,rot,w,sq,n,zz,tr,dr in(
        ("136470222168949",.3,15,["000000","5c0014","ff3c00"],2.5,0,-85,0,.06,1,5,gone,"Top"),          # the dark one that gives it an edge
        ("91842381194398",.3,13.5,["ff9a6a"],10,1,45,0,-.06,1,10,gone,"Top"),("17069553571",.2,13.5,["ff8a6a"],5,1,-45,-200,-.06,1,5,gone,"Top"),
        ("95407544631692",.2,15,["ff7a3c"],5,1,45,-200,-.06,1,5,gone,"Top"),("115519129367487",.3,22.5,[A1],10,1,140,-360,.3,1,5,0,"Top"),
        ("135532382482100",.05,13.5,["ffc02c"],10,1,-95,0,0,1,5,gone,"Top"),("17069553571",(.2,.3),G(7.5,12,.29,.73),["4a2016","3c0a20"],1,0,(-150,-60),0,.06,5,-2,gone,"Top"),
        ("17069519875",.4,13.5,["ff3a1e"],3,.5,(-170,-130),280,.06,5,0,[(0,1),(.28,1),(.47,.4),(1,1)],"Bottom"),("15999331354",.3,13.5,["ff8a4a","ff5a9a"],.5,0,-85,0,.06,1,-2,gone,"Bottom"),
        ("99925185052573",(.2,.4),G(12,15,.29,.73),["7a1a20","ff4a2c"],1,1,145,0,.06,3,5,(0,1,fx.HOLDTHENDROP),"Top")):
        E(a,"Cut",tx,life,size,col,B=B,LE=LE,tr=tr,rot=rot,spin=w,sq=sq,n=n,z=zz,flip=0 if tx=="135532382482100" else "4x4",dir=dr)
    for tx,life,size,col,tr,w,n in(("102374151967894",(.2,.8),G(5,15,.12,.48),["ff2c5a","ffd24a","ff6a3c","ffb08a"],G(0,1,.18,.8),(-270,-150),5),("90956254243960",(.2,.8),G(5,18,.12,.48),[A2],G(0,1,.18,.8),-270,5),
        ("82431051811025",(.1,.3),G(10.5,16.5,.07,.39),[A1],G(.78,1,.5,.9),-700,3),("115178122155246",(.2,.6),(10.5,24,fx.EVEN),["fff06a","ff7a5a","ff2c50"],[(0,1),(.13,.93),(1,1)],(-300,-200),3),("88577791598503",.2,G(10.5,24,.18,.65),["ffffff"],G(0,1,.23,.8),0,1)):
        E(a,"Air",tx,life,size,col,B=1,LE=1 if tx!="88577791598503" else 0,tr=tr,rot=(0,360),spin=w,n=n,env=3,z=3,spread=(15,15))
    # ---- frame 0: the hit, 15 studs ahead. Stars that live 0.1 s, and shards thrown to BOTH sides only
    now[0]="impact"; p=at("impact",15,(7.5,7.5,7.5)); a=A(p,"Hit")
    for tx,life,size,col,B,sq,rot,zz,n,fl,ori,tr in(
        ("99620467780509",.1,G(20,5,.36,.74),["ff9a73"],5,0,0,5,2,0,"PAR",gone),("16846986401",(.2,.5),G(0,15,.15,.64),["ffd24a","ff2c50"],10,G(0,.5,.15,.64),(0,360),5,2,"4x4","PAR",0),
        ("90246218106752",.1,G(7.5,22.5,.14,.57),["ff7a4e"],10,(-1,1,fx.EVEN),90,10,2,0,"PAR",gone),("15056677063",(.1,.2),G(0,15,.14,.57),["ffffff"],1,.3,90,0,3,0,"PERP",gone),
        ("16892294888",.2,G(15,0,.36,.74),["ff6a3c"],10,0,(0,360),10,2,0,"PAR",0),("87617291266023",.1,22.5,["ff7a4e"],1,G(-1,.5,.16,.65),90,5,4,0,"PAR",gone),
        ("15264848485",.1,G(0,30,.14,.57),["ff2c50"],1,0,(0,360),5,2,0,"FC",gone),("127261152401550",.5,G(0,15,.16,.65),["ffe04a","ff3c3c","ff8ab0"],20,0,90,5,1,"4x4","PAR",0),
        ("127261152401550",.5,G(0,15,.16,.65),["ffe04a","ff3c3c","ff8ab0"],20,G(-1,2,.27,.67),90,5,1,"4x4","PAR",0),("75685094993236",.2,G(0,15,.16,.65),["ad3d4f"],10,G(-2,2,.27,.67),-90,0,1,2,"PAR",0),
        ("16015157826",.2,G(0,15,.16,.65),[INK],1,G(-1,2,.16,.65),-90,2,1,"4x4","PAR",0),("13051695094",.2,G(0,15,.16,.65),["ff8a5e"],3,-1,0,5,1,0,"PAR",gone),("112363783718281",.25,G(7.5,22.5,.29,.73),["ff6a4c"],1,0,(0,360),10,2,"4x4","FC",0)):
        E(a,"Hit",tx,life,size,col,B=B,LE=0 if col==[INK] else 1,tr=tr,rot=rot,sq=sq,ori=ori,z=zz,n=n,flip=fl,dir="Left")
    E(a,"Lens","122583135220918",.2,22.5,["ffd23c","ff4a6a"],B=5.8,LE=1,tr=(.45,1,fx.EVEN),rot=(0,360),ori="FC",z=5)
    for dr in("Left","Right"): shards(a,[A1],(30,225),7,(15,15),n=.4,dir=dr,life=.7)
    # ---- frame 0: the wave. A blade of light 50 studs in a second, shedding shards the whole way
    now[0]="slice"; p=at("slice",0,(18.7,1.2,12.5)); t=P(f,"sliceTo",(x,y,z-50)+back); t.props["AttributesSerialize"]=S.rbxw.attrs(Seconds=1,Ease="Cubic Out")
    shards(p,[A2,A3],(12,94),5,(15,45),k=.65,n=.6,dur=.5,rate=20); tip=A(p,"Tip",(0,0,9.4)); mid=[(0,1),(.5,0),(1,1)]
    for dz,tx,size,B in((-.6,"17388365582",G(10,13.7,.29,.73),5),(.6,"17388367693",11.5,10)): E(A(p,"Blade",(0,0,dz)),"Blade",tx,.2,size,[A2],B=B,LE=1,tr=[(0,1),(.48,.15),(1,1)],sq=-.2,z=1,locked=True,n=2,dur=.5,rate=20)
    for tx,size,sq,rot in(("90246218106752",6.2,2,90),("17211298816",8.7,-.5,45),("17211298816",8.7,-.5,-45)): E(tip,"Star",tx,.5,size,[A2],B=1,LE=1,tr=mid,sq=sq,rot=rot,ori="PAR",z=5,locked=True,n=2,dur=.5,rate=7,dir="Left")
    E(tip,"Lens","122583135220918",.5,18.7,[A2],B=1,LE=1,tr=[(0,1),(.5,.76),(1,1)],ori="FC",z=8,locked=True,n=2,dur=.5,rate=5,dir="Left")
    for tx,c_ in(("103572034637275","42131c"),("12356442287","3b0f18")): E(p,"Smoke",tx,(.3,.7),4.5,[c_],B=1,LE=.3,tr=(.2,1,fx.LATE),sq=.6,rot=-90,ori="PAR",spd=(25,70),drag=5,spread=(5,5),dir="Front",z=-2,flip="4x4",n=3,dur=.5,rate=10)
    for dx,wide,far in((0,12.5,-24),(-6.2,8.3,-12),(6.2,8.3,-12)):                        # what the blade drags through the air: flat ribbons that fade as a whole
        a0,a1=A(p,"Near",(dx,0,8)),A(p,"Far",(dx*1.4,-.5 if dx else 0,far))
        for tx,col,B,LE,tl,sp,tr in(("125283151882051",["51ff00"],20,1,.2,2,[(0,0,0),(.54,0,0),(1,1,0)]),("12842713075",["30ff18"],20,1,.2,2,[(0,0,0),(.4,0,0),(1,1,0)]),
            ("14050986957",["ccff40","388751","1a361f","00360f"],1,0,.5,1,[(0,1,0),(.49,0,0),(1,1,0)]),("108170985018134",["f7ff65","57ffc7"],1,1,.5,1,[(0,1,0),(.1,.75,0),(1,1,0)])):
            fx.beam(p,"Wake",tx,a0,a1,((wide,wide),(wide,wide*.8)),.7,col,S.tbeam,B=B,LE=LE,texlen=tl,speed=sp,tr=tr,fade=2,face=False)
    # ---- frame 35: everything pulled in to one thin star
    now[0]="PreExplosion"; p=at("PreExplosion",60,(1,1,1)); a=A(p,"Gather")
    E(a,"Star","13908198788",.4,G(20,0,.57,.8),["ffe9a4","ff9a57","ff5a4a"],B=10,LE=1,sq=G(0,-5,.44,.65),rot=-15,ori="FC",z=20)
    E(a,"Star","13908198788",.4,G(20,0,.36,.74),["ff5a34"],B=10,LE=1,sq=G(-1,0,.36,.66),rot=75,ori="FC",z=20)
    E(a,"Lens","122583135220918",.3,40,["ffb27c","ff7a5a","ff4a58"],B=5,LE=1,tr=gone,ori="FC",z=40)
    E(a,"Flare","90246218106752",.3,30,["ffe9a4","ff6a1d"],B=1,LE=1,tr=gone,ori="FC",z=20)
    # ---- frame 51: the blast. Rings that carry a whole rainbow, rays, and petals that come home
    now[0]="explosion"; p=at("explosion",60,(90,90,90)); a=A(p,"Blast"); rain=["ffe04a","ff3c3c","ff4ab0","ff9a5a"]
    for tx,life,size,col,B,tr,fl,n,ori,w in(
        ("77629463247168",.3,G(0,60,.17,.58),rain,10,0,"4x4",1,"FC",0),("77629463247168",.5,G(0,60,.25,.66),rain,10,gone,"4x4",1,"FC",0),("126034245450101",.7,G(0,35,.25,.66),["fff04a","ff3c3c","ff5af3","ff7a4a"],10,0,"4x4",1,"FC",0),
        ("79338909305152",.3,G(0,30,.36,.74),["ff7a39"],10,0,"4x4",1,"FC",0),("18254173589",.5,G(0,38,.3,.67),["ff7a47","ffd0ab"],1,0,"4x4",1,"FC",0),("15846281508",.2,G(0,50,.36,.67),["ff7a47","ffd0ab"],10,gone,0,1,"FC",0),
        ("88577791598503",.5,G(0,60,.17,.58),["ffffff"],4,(.87,1,fx.EVEN),0,1,"FC",0),("74423014151204",(.2,.5),G(0,35,.16,.58),["ffda54","ff4a6a"],10,(0,1,fx.HOLDTHENDROP),"4x4",2,"PERP",0),("104817409304094",(.2,.5),G(0,35,.16,.58),["ffda54","ff4a6a"],10,(0,1,fx.HOLDTHENDROP),"4x4",2,"PERP",0),
        ("115178122155246",(.1,.5),G(0,40,.16,.58),["ff7a47","ffd0ab"],1,gone,0,5,"PERP",-360),("90246218106752",.05,50,["ff9a40"],10,0,0,1,"FC",0),("134161291597289",.05,20,["ffd0ab"],1,0,0,1,"FC",0)):
        E(a,"Blast",tx,life,size,col,B=B,LE=1,tr=tr,flip=fl,n=n,ori=ori,spin=w,rot=(0,360) if ori=="PERP" else 0,spread=(360,360) if ori=="PERP" else (0,0),z=35,env=4 if n>1 else 0)
    E(a,"Lens","122583135220918",1,60,["fff05a","ff7a4a","ff5a54"],B=10,LE=1,tr=G(0,1,.14,.58),ori="FC",z=35)
    E(a,"Ray","87617291266023",(.05,.3),G(40,30,.25,.66),["ff7a58"],B=10,LE=1,tr=gone,sq=G(0,1,.25,.66),rot=(0,360),spin=(300,700),spread=(360,360),n=20,env=8,z=35)
    E(a,"Swirl","14475273913",(.3,1),G(0,60,.13,.56),["82302f","44151c"],B=1,tr=(.5,1,fx.EVEN),rot=(0,360),spin=(-100,0),ori="FC",n=5,env=8,z=35)
    out=A(a,"Out"); shards(out,["ff9a57","ff2c6a"],(100,250),7,(360,360),k=1.6,n=.9,life=1.3)
    E(out,"Needle","16879836402",(.2,.5),[(0,0),(.2,7.4),(1,0)],["ffb257","ff2c5a"],B=10,LE=1,rot=90,ori="PAR",sq=(2,.2,fx.EVEN),spd=(150,250),drag=7,spread=(360,360),dir="Front",n=30,env=2.4,z=35)
    E(out,"Flame","86644934246125",(.2,.5),G(5,20,.13,.56),["ffe04a","ff5a2c","ff2c8a"],B=10,LE=1,rot=(0,360),ori="FC",spd=(100,200),drag=7,spread=(360,360),dir="Front",flip="4x4",n=10,env=3,z=35)
    E(out,"Twinkle","118962778719886",(.5,1),[(0,0),(.1,10),(1,0)],["ffffff","ff6a4a"],B=10,LE=1,ori="FC",spd=(50,150),drag=5,spread=(360,360),dir="Front",n=10,z=35)
    for tx,c_ in(("12356442287","3b1818"),("18326864825","ff7a49")): E(out,"Smoke",tx,(.3,1),G(8,15,.13,.56),[c_],B=1,LE=.4,tr=[(0,1),(.25,.6),(1,1)],rot=-90,ori="PAR",spd=(0,250),drag=7,spread=(360,360),dir="Front",flip="4x4",n=18,z=20)
    hump=[(0,0),(.08,.6),(.2,1),(.55,.8),(1,0)]                             # threads that start anywhere in the ball and curl home to its middle, long after the bang
    home=[(0,0,11.5),(-26,0,7.5),(0,0,0),(0,0,0)]; late=S.rbxw.bez(.08,.19,.56,.04)
    for tx,col,B,n,wide in(("13315699616",["2e31ff","5eecff","4dff2e"],10,10,8),("14050906710",["29643a"],1,8,4)):
        r=fx.ribbon(p,"Thread",home,[(tx,col,B,.5)],1.,wide,S.ttrail,A,P,shape=hump); A(r,"End"); r.props["AttributesSerialize"]=S.rbxw.attrs(Duration=(.5,2.),EmitCount=n,Easing_Curve=late)
    r=fx.ribbon(p,"Butterfly",home,[],3.,1,S.ttrail,A,P); A(r,"End"); r.props["AttributesSerialize"]=S.rbxw.attrs(Duration=(3.,3.),EmitCount=20,Easing_Curve=late); q=r.find("Piece")
    for tx in("140130148963625","95131970461822"): E(q,"Butterfly",tx,(1,2),[(0,0),(.23,2.8),(1,0)],[A2],B=10,rot=(0,360),spin=(-300,300),ori="FC",spd=20,spread=(360,360),drag=7,flip="4x4",env=1.7,z=35,locked=True,dir="Front")
