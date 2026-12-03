"""My impact on the five-beat rhythm: swell, suck in, cross flash, hit, and an aftermath that sits on the floor."""
A1,A2="ff1236","00c8b4"
def build(fx,P,A,m,at,meshes):
    E=fx.E; I=(1,0,0,0,1,0,0,0,1)
    h=P(m,"Hit",tuple(at)+I); a=A(h,"Hit"); g=P(m,"Floor",(at[0],.2,at[2])+I); f=A(g,"Floor")
    # 1 swell, 0 s: a star and a ring of light grow while they spin
    E(a,"Swell","17062454806",.15,(0,16,fx.EVEN),[A1],B=3,LE=1,ori="FC",rot=(-360,360),spin=-750,z=1.5)
    E(a,"SwellRing","14152113700",.15,(0,15,fx.EVEN),[A1],B=12,LE=1,ori="FC",rot=(-360,360),spin=-750,flip=4,z=1.4,n=2)
    # 2 pulled back in, 0.17 s: the same ring in the other colour, shrinking to nothing
    E(a,"Pull","14152113700",.1,(13,0,fx.EVEN),[A2],B=8,LE=.4,ori="FC",rot=(-360,360),spin=-100,flip=4,z=1.5,delay=.17)
    E(a,"PullDark","119697158190230",.07,(6,0,fx.EVEN),["12020a"],B=1,ori="FC",rot=(-360,360),z=1.2,delay=.18)
    # 3 a cross of light for five frames, 0.23 s
    for s,c in((1,A1),(-1,A2)): E(a,"Cross","17062454806",.08,(0,20,fx.EVEN),[c],B=10,LE=1,ori="PAR",rot=90,sq=s,z=1.7,delay=.23)
    E(f,"FloorFlash","12591789267",.1,(0,24,fx.SOFT),[A1,A2],B=4,LE=1,delay=.23,tr=(0,1,fx.HOLDTHENDROP))
    # 4 the hit, 0.28 s: one set of drawings in red, teal and black, with one small white heart
    for tx,fl,l,sz in [("115257157082446",4,(.1,.16),15),("13736993818",4,(.1,.15),14),("12385813444",0,.08,13)]:
        for col,B,LE,z,k,n in [("ffffff",6,1,2,.42,1),(A1,7,1,1,1,4),(A2,6,1,1.1,.9,2),("000000",0,0,1.5,.95,4)]:
            E(a,"Burst",tx,l,(4*k,sz*k,fx.SOFT),[col],B=B,LE=LE,ori="PERP",rot=(-360,360),spread=(180,180),z=z,n=n,flip=fl,env=3*k,delay=.28,tr=(0,1,fx.HOLDTHENDROP))
    for col,B,n in [(A1,4,6),(A2,3,5),("000000",0,4)]:
        E(a,"Spikes","129378836572027",(.12,.36),4.6,[col],B=B,LE=0 if B==0 else 2,ori="PAR",rot=90,spd=(12,90),spread=(180,180),drag=11,sq=.6,n=n,flip=4,env=1,delay=.28)
    fx.solid(m,meshes[1],(at[0],.7,at[2])+I,None,(5,3.6,5),(25,1.1,26),turn=150,life=.34,t=(.35,1.),col=A1,delay=.28)
    fx.solid(m,meshes[0],(at[0],.9,at[2])+I,None,(6,5,6),(30,2,31),turn=165,life=.6,t=(.86,1.),col="ffffff",delay=.29)
    # 5 what is left, 0.34 s: on the floor a ring, a star and rolling smoke; in the air specks that hang and drop
    E(f,"FloorRing","14152113700",.85,(15,18,fx.SOFT),[A1],B=4.5,LE=1,rot=(-360,360),flip=4,tr=[(0,1),(.12,.2),(1,1)],delay=.32)
    E(f,"FloorStar","17391818367",.75,(0,14,fx.SOFT),[A2],B=5.5,LE=1,rot=(-360,360),spin=(-25,25),env=1,tr=(0,1,fx.LATE),delay=.33,z=.1)
    E(f,"Cracks","119458597983431",1.4,(0,10,fx.SOFT),["1a0409"],B=1,rot=(-360,360),flip=4,tr=(0,1,fx.EVEN),delay=.33)
    for tx in("16867375106","135225004857852","94299836143369","92487337375861"):
        E(f,"Roll",tx,(.35,1.4),(.6,4.4,fx.SOFT),["8e2a3c","3c0f1c"],B=.8,LE=.6,ori="FC",rot=(-360,360),spin=(-20,20),spd=(8,72),dir="Right",spread=(0,180),drag=5,acc=(0,.4,0),n=6,env=.9,flip=4,tr=(.35,1,fx.LATE),delay=.33,z=.4)
    for col in(A1,A2):
        E(a,"Specks","13047163430",(.75,1.5),(6.2,0,fx.LATE),[col],B=10,LE=3,ori="FC",rot=(-360,360),spin=(-250,250),spd=(10,110),spread=(90,90),drag=10,acc=(0,-2,0),n=8,env=.8,z=1,delay=.34)
    E(a,"BlackSpecks","13047163430",(.75,1.5),(5.5,0,fx.LATE),["000000"],B=0,ori="FC",rot=(-360,360),spd=(10,110),spread=(90,90),drag=10,n=3,env=1,z=1,delay=.34)
