"""My ink slash: the same performance as Marcid's, in navy porcelain ink.
The trick being practised: ONE ink in four strengths. LightEmission is the water in it: 0 solid, .55 thin, .75 thinner, .9 a wash."""
import math
NAVY="020a2c"; DEEP="000207"; TINT="0b2a86"; PALE="dfe6f2"; WHITE="ffffff"
SOLID,THIN,THINNER,WASH=0,.45,.65,.85
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,G=fx.E,fx.grow; I=S.I
    s,d,cf=S.inkstage("InkMine",4,600.); f=S.rbxw.new("Folder","Fx",s); rig=s.find("Rig"); x,y,z=cf[:3]; face=tuple(cf[3:])
    shape=lambda i:next(m.find("Start") for m in S.ink.find("InkSlash").find("SlashMesh").children+S.ink.find("StartAuraMesh").find("StartAuraMesh1").children if str(m.find("Start").props.get("MeshId")).endswith(i))
    ring,torn,torn2=shape("5922911173"),shape("5922911391"),shape("5922911496")
    def whirl(par,mesh,a,b,up,life,col,turn=165,tilt=0,y0=0.):                       # torn rings that open and turn: the air of the swing, but solid
        q=fx.solid(par,mesh,(x,y+y0,z)+fx.mul(face,fx.rz(tilt)),None,a,b,turn=turn,move=(0,up,0),life=life,col=col,size_ease=fx.PLAIN,fade=fx.PLAIN); return q
    # ---- frame 2: the brush. Ink runs off the bristles for 0.7 s and the stroke hangs in the air
    b=rig.find("Model").find("5_-BrushInk_1_0_0"); at=[k for k in b.children if k.cls=="Attachment" and k.name!="BigTrail"]; b.children=at
    for par,(p0,p1) in((b,at[:2]),):
        fx.trail(par,p0,p1,"15398097961",[NAVY],.4,S.ttrail,B=1,LE=.3,tr=G(.1,1,.26,.59),width=G(1,0,.25,.84),length=13.3,mode=2)
        fx.trail(par,p0,p1,"12251461261",[DEEP],.3,S.ttrail,B=1,LE=.2,tr=G(.2,1,.26,.59),width=G(1,0,.5,.9))
        fx.trail(par,p0,p1,"9035801067",[PALE],.15,S.ttrail,B=2,tr=G(0,1,.5,.9),width=G(.42,0,.16,.77),length=.6)
    drip=dict(dir="Bottom",dur=.7)
    for tx in("137744725663143","93138557189628"): E(b,"Drop",tx,.15,G(0,1.42,.32,1),[NAVY],B=1,tr=G(0,1,.35,.6),rot=90,spd=24,spread=(30,30),drag=8,acc=(0,-40,0),ori="PAR",sq=G(0,.77,.5,.9),rate=90,**drip)
    E(b,"Bead","8511527728",.15,[(0,0),(.18,.55),(1,0)],[DEEP],B=1,rot=(0,360),spd=24,spread=(50,50),drag=5,acc=(0,-40,0),ori="FC",env=.5,n=3,rate=100,**drip)
    E(b,"Hair","15718952644",.15,[(0,0),(.17,.39),(1,0)],[NAVY],B=1,rot=90,spd=24,spread=(50,50),drag=5,acc=(0,-40,0),ori="PAR",sq=G(-3,.7,.1,1),n=3,rate=100,**drip)
    for m,c in zip(sorted(rig.find("Smears").children,key=lambda k:k.name),((.73,.76,.82),(.0,.01,.05),(.16,.26,.55))):   # smears: the brush as one drawn blur, three sizes over each other
        for e in("Start","End"): m.find(e).props["Color3uint8"]=c
    a=S.rbxw.new("Model","StartAuraMesh",f)
    for mesh,p,q,up,c in((ring,(9,8.5,9.2),(20.7,2.7,21.1),-2.5,"02061a"),(ring,(7,6.4,7.2),(19.2,6.3,19.7),0,"5a6477"),(torn,(5.9,6.8,6.3),(20.8,6.5,22.3),-1,"050f38"),(torn2,(8.1,7.7,8.7),(21.1,5.5,22.6),-1.2,"020617")): whirl(a,mesh,p,q,up,.4,c,y0=.6)
    # ---- frame 40: the slash
    k=S.rbxw.new("Model","InkSlash",f); tilt=fx.mul(face,fx.rx(180)); cut=P(k,"Cut",(x,y,z)+tilt); c=A(cut,"Cut",(.16,-.76,0),fx.rz(11.6))
    for (mesh,p,q,up,life,col,t) in((ring,(6.8,4.1,7),(30.4,7.3,31.1),2.2,1.,"050f38",112),(ring,(7.9,4.7,8.1),(28.3,9.3,29),2.4,.4,"5a6477",172),(torn,(8.7,5.6,9.3),(30.6,9.5,32.8),.8,1.,"050f38",165)): whirl(k,mesh,p,q,up,life,col,t,8.6,-1)
    # the cut itself: full size at once. One crisp drawing, then thinner ones that stay behind it
    # "black" at Brightness 10 is not black: 27,27,27 comes out white and 0d,0d,0d grey. So the core of the cut is LIGHT, and the ink lies round it
    for tx,life,size,LE,w,dr,col,B in(("74423014151204",.2,10,0,0,"Top","e6edff",1.4),("15637447149",.15,10,0,-700,"Top","7f8db0",1),("95185012543861",.6,10,.55,0,"Bottom",DEEP,1),("15637447149",.4,10,.4,-280,"Bottom",DEEP,1),("15637447149",.6,11,.75,-280,"Bottom",NAVY,1)):
        E(c,"Cut",tx,life,size,[col],B=B,LE=LE,tr=(0,1,fx.HOLDTHENDROP),rot=20,spin=w,dir=dr,flip=4,z=0 if LE==0 else -.2)
    for tx,life,tr,w,col,B,LE in(("73649245182561",(.5,.6),G(.58,1,.2,.7),360,WHITE,.3,.7),("109440284900004",(.3,.4),G(.7,1,.1,.5),(100,500),PALE,1.1,.2)): E(c,"White",tx,life,G(0,18.5,.27,.74),[col],B=B,LE=LE,tr=tr,rot=(-360,360),spin=w,flip=4,dir="Bottom")
    for life,w,col,LE,n in(((.6,1),200,WHITE,1,2),((.4,.6),500,WHITE,1,2),((.6,1),200,DEEP,.8,3)): E(c,"Air","18527700887",life,G(0,17.5,.27,.8),[col],B=.4,LE=LE,tr=G(0,1,.4,.8),rot=(-360,360),spin=w,spd=(1,5),spread=(20,20),n=n)
    # brush rings and washes: the same ink, thinner and wider each time
    for tx,life,size,LE,w in(("87844320963654",.6,G(2.2,10,.33,1),THIN,30),("83368395603160",.6,G(8.3,17.5,.43,1),THINNER,-230),("71260831432005",1,G(0,16,.19,.66),THIN,0),("15694384576",(.6,1),G(0,30,.29,.74),THINNER,0),("12937922388",(.6,.8),G(0,24,.29,.74),THINNER,0),("129473903509636",1,G(0,23,.29,.73),THINNER,50)):
        E(c,"Wash",tx,life,size,[TINT if LE==THINNER else NAVY],B=.35,LE=LE,tr=(0,1,fx.EVEN),rot=(-360,360),spin=w,env=1.5,z=.1)
    # six places round the rim throw ink ALONG the stroke, never away from it
    for ang,R in((13,9.3),(56,9),(101,8.4),(149,8),(199,8.1),(239,8.4)):
        t=math.radians(ang); o=(R*math.cos(t),0.207*R*math.cos(t),R*math.sin(t))
        X=(math.sin(t),.2*math.sin(t),-math.cos(t)); n=math.sqrt(sum(v*v for v in X)); X=tuple(v/n for v in X); Y=(-.21,.978,0); Z=tuple(X[(i+1)%3]*Y[(i+2)%3]-X[(i+2)%3]*Y[(i+1)%3] for i in range(3))
        q=P(k,"Splash",(x+o[0],y+o[1],z+o[2],X[0],Y[0],Z[0],X[1],Y[1],Z[1],X[2],Y[2],Z[2]),(5.2,.05,5.2))
        go=dict(dir="Right",spd=(32,58),drag=7,acc=(0,30,-45)); slow={**go,"drag":5,"spread":(20,20)}
        E(q,"Fleck","84849028410631",(.2,.7),[(0,0),(.1,2.6),(1,0)],[DEEP],B=1,LE=.6,rot=-90,ori="PAR",flip=4,env=1.3,z=3,**go)
        E(q,"Lash","107845853952089",.2,G(10.6,0,.12,1),[NAVY],B=1,rot=-90,ori="PAR",flip=4,env=2.5,z=3,sq=[(0,0),(.1,.25),(1,0)],**go)
        E(q,"Lash","129623777159943",1,G(6,0,.1,1),[DEEP],B=1,LE=.82,rot=-90,ori="PAR",flip=4,env=1.3,z=3,tr=(0,1,fx.EVEN),**go)
        E(q,"Spin","125570183631896",(.7,1.4),[(0,0),(.1,.46),(1,0)],[NAVY],B=1,rot=(-360,360),spin=(360,720),ori="PAR",env=.2,z=3,**go)
        for tx in("16860226897","16860219678","122954463046434","135866425386690","125606840536264"): E(q,"Cloud",tx,.6,G(0,5.3,.52,1),[NAVY],B=.6,LE=WASH,rot=(-360,360),ori="FC",flip=4,z=-1,**slow)
        for tx,nn in(("137744725663143",2),("93138557189628",1)): E(q,"Blot",tx,(.5,1),G(0,4,.29,.59),[DEEP],B=1,tr=G(0,1,.3,.52),rot=(-360,360),ori="FC",dir="Right",spd=(1,60),spread=(30,30),drag=8,n=nn)
    # the floor: a white flash for a tenth of a second, then a puddle that spreads and thins, with smoke rolling off it
    g=A(P(k,"Floor",(x,.12,z)+I),"Floor")
    E(g,"Flash","243660373",.1,16,[WHITE],B=2,LE=.7,tr=(0,1,fx.EVEN),rot=(-360,360),z=.2)
    for ori in("PERP","FC"): E(g,"Light","107821950776778",1,12.8,[WHITE],B=.9,LE=1,tr=G(0,1,.5,.9),rot=(-360,360),ori=ori,z=.3)      # the fighter stands in a patch of light: all that black needs something to be black against
    E(g,"Cracks","119458597983431",1.5,G(0,10,.17,.57),[DEEP],B=1,tr=G(0,1,.27,.61),rot=(-360,360),flip=4,z=.1)
    for tx,life,size,fl,LE,n in(("16865854535",(.35,.5),G(2,22.6,.36,.74),4,.5,2),("100213642098530",1,G(.65,14.2,.36,.74),4,.78,1),("106839046681234",1,G(.65,11.6,.2,.58),8,.65,1),("14727016281",1.6,G(9.7,22.6,.2,.58),8,.55,1),("87844320963654",1.5,G(8.3,10,.2,1),0,THIN,1),("83368395603160",1.5,G(8.3,17.5,.43,1),0,THINNER,1)):
        E(g,"Puddle",tx,life,size,[NAVY],B=.7,LE=LE,rot=(-360,360),flip=fl,n=n,tr=(0,1,fx.EVEN) if fl in(0,8) else 0)
    for tx in("129473903509636","15333808121","13556694436","12491910703","9841260358"): E(g,"Spread",tx,(1.2,1.6),G(0,18,.18,.58),[TINT],B=.22,LE=.62,tr=(0,1,fx.EVEN),rot=(-360,360),spin=(-120,40),env=3)
    for tx,fl,col,LE,li in(("15415212938",4,WHITE,0,0),("8527116276",0,"7f90b5",0,.75),("15415212938",4,NAVY,.6,0),("82971002345504",0,NAVY,.5,0)): E(g,"Roll",tx,(1,2),G(0,7.5,.2,.6),[col],B=.5,LE=LE,LI=li,tr=G(0,1,.15,.5),rot=(-360,360),dir="Right",spd=(15,50),spread=(0,180),drag=7,acc=(0,-6,0),ori="FC",flip=fl,n=3,z=.2)
