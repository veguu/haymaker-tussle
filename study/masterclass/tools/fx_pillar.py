"""My pillar of fire, as a staged skill: gather, collapse, erupt, leave something behind.
What it practises: one ramp for everything, one shared motion for the whole body, black twins, a collapse just before the blast."""
import math
HOT=["ff59c8","2e70ff","0d319e"]; HT=[0,.08,1]                    # every bright layer: pink for an instant, blue, then navy
BODY=["ff59c8","3052ff","2949ff","0d319e"]; BT=[0,.15,.4,1]
def build(fx,P,A,m,at,meshes,trail,k=1.,t0=0.,gather=True,last=True):
    """k = size of the whole eruption. gather = with the charge. last = with the pieces only the biggest hit gets"""
    E=fx.E; G=fx.grow; I=(1,0,0,0,1,0,0,0,1); x,y,z=at
    h=P(m,"Pillar",(x,y+.6,z)+I); boom=t0+(1.1 if gather else .2)
    # 1 gather, 0 to 1 s: a circle on the ground that opens fast and then waits, with specks rising out of it
    if gather:
        g=A(h,"Ground",(0,-.5,0)); box=P(m,"Specks",(x,y+.1,z)+I,(8,.3,8))
        E(g,"Glow","284205403",1,G(0,6,.02,.20),HOT,B=20,tr=G(.8,1,.24,.99),rot=(-180,180),spin=(-180,180),z=1,times=HT,delay=t0)
        E(g,"Circle","11902406031",1,[(0,0),(.02,3),(.15,5.4),(.59,6.1),(.8,3.6),(1,0)],HOT,B=20,rot=(-180,180),spin=(-180,180),times=HT,delay=t0)
        E(g,"GroundSmoke","111630914878968",1,G(0,7,.03,.27),["000000"],B=1,tr=G(.8,1,.24,.99),rot=(-180,180),spin=(-180,180),z=-1,flip=8,delay=t0)
        E(g,"Rising","13975880803",1,G(0,6,.02,.23),["000000"],B=1,tr=G(.8,1,.33,.72),rot=(-180,180),spin=(-180,180),spd=15,drag=5,ori="FC",z=-2,flip=4,n=1,dur=.9,rate=2,delay=t0)
        for tx,s,sp,fl,LE in(("15419161283",1,0,0,-1),("16846802222",G(0,.5,.02,.23),20,4,0),("16879797476",1,0,0,-1)):
            E(box,"Speck",tx,(.3,.6),s,HOT,B=30,LE=LE,tr=G(0,1,.65,.82),rot=(-180,180),spin=(-180,180),spd=15,spread=(sp,sp),ori="FC",z=1,flip=fl,n=1,dur=1,rate=45,times=HT,delay=t0)
    # 2 collapse, 0.2 s before: a star that only shrinks, with its black twin behind it
    c=A(h,"Collapse",(0,0,0))
    E(c,"Star","17391818367",.3,G(7*k,0,.01,.17),["3e65ff"],B=25,ori="FC",rot=(-180,180),spin=(-180,180),z=2,delay=boom-.2)
    E(c,"StarBlack","13877773941",.3,G(6*k,0,.01,.17),["000000"],B=1,LE=-1,ori="FC",rot=(-180,180),spin=(-180,180),z=-2,n=2,delay=boom-.2)
    E(c,"StarEdge","13051695094",.3,G(5*k,0,.01,.17),["658cff","2e70ff","0d319e"],B=25,ori="FC",rot=(-180,180),spin=(-180,180),z=-1,times=HT,delay=boom-.2)
    # 3 the eruption: twelve drawings, ONE motion. They are born squashed flat and stretch while they fly, so they read as one flame
    b=A(h,"Body",(0,4*k,0)); one=dict(ori="PAR",rot=90,spd=55*k,drag=2,delay=boom)
    for tx,fl,zz,ramp,tms,sq in[
        ("16867479408",4,2,BODY,BT,1.),("13997926164",4,2,BODY,BT,1.),("116462363168500",4,2,BODY,BT,1.),("79593708822934","6x4",2,BODY,BT,1.),
        ("16845480590",4,0,["ff59c8","304cd4","2a5bd8","0d319e"],[0,.1,.4,1],1.),("70418763522849",4,0,["ff59c8","304cd4","2a5bd8","0d319e"],[0,.1,.4,1],1.5),
        ("16846880120",4,0,["ff59c8","304cd4","2a5bd8","0d319e"],[0,.1,.4,1],1.),("108311429809696",4,0,["ff41a0","1717ff","3939ff","10109e"],[0,.2,.4,1],1.)]:
        E(b,"Flame",tx,.3,G(0,10*k,.01,.17),ramp,B=25,tr=G(0,1,.75,.87),sq=G(0,sq,.38,.62),z=zz,flip=fl,times=tms,**one)
    E(b,"Hollow","103572034637275",.3,G(0,10*k,.02,.25),HOT,B=25,LE=1,tr=G(0,1,.18,.54),sq=G(0,1,.43,.71),z=2,flip=4,times=HT,**one)
    E(b,"Tip","16867361532",.3,G(0,8*k,.02,.25),["ff41a0","3e7bff","4ea7ff","1d519e"],B=25,LE=1,tr=G(0,1,.19,.56),sq=G(0,2,.33,.65),z=1,flip=4,times=[0,.2,.4,1],**one)
    E(b,"Glow","284205403",.3,G(0,9*k,.03,.35),HOT,B=20,tr=G(.8,1,.24,.99),sq=G(0,1,.27,.54),ori="PAR",rot=90,z=5,times=HT,delay=boom)
    E(b,"Halo","284205403",.45,G(0,20*k,.03,.23),HOT,B=10,LE=1,tr=G(.75,1,.61,.74),sq=G(0,1,.60,.74),spd=15,ori="FC",z=10,times=HT,delay=boom)
    # black behind the flame, and it outlives it
    for tx,s in(("11822996479",10),("88067521974782",13)):
        E(b,"Scorch",tx,(.4,.7),G(0,s*k,.03,.30),["000000"],B=1,tr=G(.75,1,.38,.66),sq=G(0,1,.43,.69),ori="PAR",rot=90,spin=(-20,20),z=-4,flip=4,n=3,delay=boom)
    E(b,"ScorchRing","81370745056400",.28,G(0,10*k,.03,.22),["000000"],B=1,tr=G(.75,1,.52,.66),rot=(-180,180),spin=(-180,180),spd=(65*k,100*k),spread=(10,10),drag=5,flip=4,n=6,delay=boom)
    # 4 air: rings thrown up the pillar, and wide ones left on the ground
    w=A(h,"Wind",(0,0,0))
    E(w,"AirUp","92824085650493",(.3,.8),G(0,10*k,.02,.20),["ffffff"],B=1,tr=G(.75,1,.51,.68),rot=(-180,180),spin=(-180,180),spd=(100*k,150*k),spread=(5,5),drag=10,z=2,n=4,delay=boom)
    E(w,"AirFlat","122484551759506",(.3,.8),G(0,15*k,.05,.29),["ffffff"],B=1,tr=G(0,1,.02,.23),rot=(-180,180),spin=(-180,180),drag=10,z=2,n=4,delay=boom)
    # 5 small fire thrown off it
    q=P(m,"Licks",(x,y+2.6,z)+I,(5*k,5*k,5*k))
    for a,c_ in((50,100),(100,150)):
        E(q,"Lick","16845480590",(.2,.4),G(0,2*k,.39,.60),["ffa0cc","35a2e1","2b6bff","0f2563"],B=25,tr=G(0,1,.52,.65),sq=G(0,1,.39,.60),spd=(a,c_),spread=(20,20),drag=10,ori="UP",flip=4,n=10,times=[0,.14,.19,1],delay=boom)
    few=15 if last else 5
    # 6 what is left: specks that shoot up, stop in the air and drop, and smoke that keeps climbing
    r=P(m,"Embers",(x,y+8.7*k,z)+I,(7*k,7*k,7*k))
    for a,c_ in((25,65),(50,100),(100,200)):
        E(r,"Dot","71174473329086",(.8,1.5),[(0,0),(.2,1.5),(.28,.75),(.38,.15),(1,0)],HOT,B=40,LE=-1,tr=G(0,1,.71,.91),rot=(-180,180),spin=(-180,180),spd=(a,c_),spread=(40,40),drag=15,acc=(0,-50,0),ori="FC",z=3,n=few,times=HT,delay=boom)
        for tx in("15419161283","16879797476"):
            E(r,"Glint",tx,(.4,.8),1,HOT,B=40,LE=-1,tr=G(0,1,.71,.91),rot=(-180,180),spin=(-180,180),spd=(a,c_),drag=15,acc=(0,-50,0),ori="FC",z=3,n=few,times=HT,delay=boom)
    if not last: return
    E(r,"Smoke","70600769252278",(1,2),G(0,5*k,.01,.15),["0e1534"],B=40,tr=G(.5,1,.03,.21),rot=(-180,180),spin=(-180,180),spd=(100,200),spread=(40,40),drag=15,acc=(0,50,0),ori="FC",z=-5,flip=4,n=15,delay=boom)
    E(r,"SmokeDark","111630914878968",(1,2),G(0,5*k,.01,.15),["0b0b0c"],B=10,tr=G(0,1,.50,.64),rot=(-180,180),spin=(-180,180),spd=(100,200),spread=(40,40),drag=15,acc=(0,50,0),ori="FC",z=-5,flip=8,n=15,delay=boom)
    # 7 only the biggest one: four ribbons weaving up round it, and solid shells
    if last:
        for a in range(4):
            c_,s_=math.cos(a*math.pi/2),math.sin(a*math.pi/2)
            f=lambda px,py,pz:(k*(c_*px-s_*pz),k*py,k*(s_*px+c_*pz))     # far out to one side low down, and round to the other as it closes over the top
            fx.ribbon(h,"Ribbon",[f(0,0,0),f(18.6,4,-15.7),f(15.1,29,13.2),f(0,33,0)],[("83108983635987",["0f37ff","1952ff","07174f"],20,.2),("128022764849916",["0f37ff","1952ff","07174f"],20,.2)],.28,.5,trail,A,P,delay=boom)
        up,dn=fx.rx(-90),fx.rx(90); spin=lambda R,d:fx.mul(R,fx.rz(d))
        S=lambda y0,s0,y1,s1,tex,col,R,t=(0.,1.):fx.shell(m,meshes["roll"],((x,y+y0*k,z)+R,tuple(v*k for v in s0)),((x,y+y1*k,z)+spin(R,105),tuple(v*k for v in s1)),tex,col,delay=boom,t=t)
        hot=(.41,1.24,4.); hot2=(.67,1.51,4.)
        S(37.2,(3.6,3.6,6.5),-7.2,(6.8,6.8,1.6),"16892247104",hot,dn)           # a shell that falls to the floor and spreads
        S(-1.7,(1,1,.15),12.8,(4.55,4.55,5.75),"104304232262370",hot,dn)        # a dome
        S(.5,(1.6,1.6,1.2),28.6,(2.3,2.3,2.7),"14101024770",hot2,up)            # one that climbs with the flame
        S(.8,(.8,.8,1.45),40.2,(3.4,3.4,.7),"112737586671011",(1.,1.,1.),up,t=(.8,1.))
        # black shapes under all that light: a ring that rises, spikes that drop and spread, cracks that hang
        fly=dict(move_ease=(.04,.71,.45,1.05),fade=(.92,.03,.07,1.02),size_ease=fx.PLAIN,mat=256,delay=boom)
        B_=lambda mesh,y0,a,b,dy,**q: fx.solid(m,meshes[mesh],(x,y+y0*k,z)+I,None,tuple(v*k for v in a),tuple(v*k for v in b),move=(0,dy*k,0),**q)
        B_("ring",.1,(2,1,2),(18,3,18),25,life=.28,t=(.75,1.),**fly)
        B_("spikes",32.2,(9.9,18.4,9.9),(61.9,6.3,61.9),-34.4,life=.28,t=(.85,1.),turn=150,**fly)
        B_("cracks",-.5,(11.2,5.8,11.4),(35.6,24.4,36.2),25.9,life=.75,t=(0.,1.),turn=135,move_ease=(0,.88,.15,1),fade=(0,.82,.18,1),size_ease=fx.PLAIN,mat=256,delay=boom)
        # and one bright drawing on a solid, upside down, that narrows as it shoots up
        fx.solid(m,meshes["flare"],(x,y-3.5*k,z)+fx.rx(180),None,(15.2*k,4.7*k,14*k),(9.8*k,14.4*k,9*k),move=(0,-30.2*k,0),turn=135,life=.25,t=(0.,1.),col="2c8bff",mat=288,
            move_ease=(.25,.1,.25,1),size_ease=fx.PLAIN,fade=(.98,.05,.64,.97),delay=boom)

def march(fx,P,A,m,at,meshes,trail,lamp,rbxw):
    """My own piece, made only from the rules: the same eruption three times, each bigger. A quick pair, a held breath, then the big one.
    Only the last gets smoke, ribbons, solid pieces and the rings it leaves behind on its way up."""
    x,y,z=at; E=fx.E; G=fx.grow; I=(1,0,0,0,1,0,0,0,1)
    HITS=[(0.,.42,1.1),(8.5,.62,1.27),(23.,1.12,1.86)]                # how far along, how big, when
    build(fx,P,A,m,(x,y,z),meshes,trail,k=HITS[0][1],last=False)
    build(fx,P,A,m,(x+HITS[1][0],y,z),meshes,trail,k=HITS[1][1],t0=HITS[1][2]-.2,gather=False,last=False)
    bx,k,boom=HITS[2]; build(fx,P,A,m,(x+bx,y,z),meshes,trail,k=k,t0=boom-.2,gather=False)
    # the held breath: the ground where the last one will come is already lit, and specks are pulled in to it
    h=P(m,"Breath",(x+bx,y+.6,z)+I); g=A(h,"Ground",(0,-.4,0)); d=.42; t=boom-d
    E(g,"Circle","11902406031",d,[(0,0),(.06,8),(.3,13),(.75,14),(1,0)],HOT,B=20,rot=(-180,180),spin=240,times=HT,delay=t)
    E(g,"Glow","284205403",d,G(0,15,.05,.3),HOT,B=14,tr=[(0,1),(.2,.8),(.8,.7),(1,1)],rot=(-180,180),z=1,times=HT,delay=t)
    E(g,"Dark","13877773941",d,G(15,0,.6,.9),["000000"],B=1,tr=[(0,1),(.3,.5),(1,0)],rot=(-180,180),spin=-200,z=-.2,delay=t)
    # rings left behind by something going up: each later, higher and smaller
    for n,(up,size,late) in enumerate(((2,18,.03),(6.5,12,.07),(11,7.5,.12))):
        r=A(h,"Ring",(0,up*k,0))
        E(r,"Left","14152113700",.5,G(size*.35*k,size*k,.12,.55),HOT,B=12,LE=.5,tr=G(0,1,.55,.85),rot=(-180,180),spin=(-60,60),flip=4,times=HT,delay=boom+late,z=.5)
    # the opposite colour, tiny and only here
    w=P(m,"Warm",(x+bx,y+5,z)+I,(6,6,6))
    E(w,"WarmSpeck","71174473329086",(.6,1.1),[(0,0),(.08,2.6),(.35,1.7),(1,0)],["ff8a3c","ff4a12","782009"],B=14,tr=G(0,1,.7,.9),rot=(-180,180),spd=(110,230),spread=(75,75),drag=9,acc=(0,-45,0),ori="FC",z=8,n=16,times=[0,.3,1],delay=boom+.03)
    # light on the ground: it flickers while the first one gathers, then a flash for every hit
    L=lambda px,full,rng,delay,life,**q:lamp(m,(px,y+7,z),full,rng,(.2,.34,1.),delay,life,**q)
    L(x,1.6,14,0,1.,flicker=True)
    for px,kk,b in HITS: L(x+px,2.4*kk,24+22*kk,b,.2+.2*kk)     # soft: a strong lamp also lights the solid pieces and turns them another colour
    m.props["AttributesSerialize"]=rbxw.attrs(Effect=True,Kicks="1.1:0.25,1.27:0.45,1.86:1")
