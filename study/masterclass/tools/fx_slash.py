"""My slash, built the way Marcid's are: full size at once, colour starts saturated (never white) and runs to dark, sparks fly ALONG the cut."""
import math
HOT=["0034ff","0048ff","001a7a","00020c"]; CORE=["0058ff","0040ff","00145a"]; DARK="02040b"; WARM=["ff6a08","ff3a05","2a0500"]  # one channel near zero, or the brightness washes it white
def build(fx,P,A,m,at,meshes,tilt):
    E=fx.E; I=(1,0,0,0,1,0,0,0,1)
    c=P(m,"Cut",tuple(at)+tilt); a=A(c,"Cut")
    # 1 the cut: every drawing on ONE arc. Layers that emit downward are mirrored, so their angle is given that way. No growth, 0.15 to 0.4 s
    D=dict(dir="Bottom")
    E(a,"Core","87333577017587",.2,11,CORE,B=9,rot=140,flip=4,z=1,**D)
    E(a,"Body","74423014151204",.2,10,HOT,B=18,rot=180,spin=-360,flip=4,z=.8,tr=(0,1,fx.EVEN))
    E(a,"Edge","15637447149",.15,10,HOT,B=15,LE=-1,rot=-180,spin=-700,flip=4,z=1.1,tr=(0,1,fx.HOLDTHENDROP),**D)
    E(a,"Warm","15637447149",.1,7.6,WARM,B=9,rot=-175,spin=-700,flip=4,z=1.3,tr=(0,1,fx.HOLDTHENDROP),**D)
    E(a,"Ink","95185012543861",.24,10.6,[DARK],B=1,LE=.2,rot=120,flip=4,z=-1,tr=(0,1,fx.EVEN),**D)
    E(a,"Ghost","15637447149",.4,10.2,["5a1010"],B=1,LE=.6,rot=-180,spin=-280,flip=4,z=-.2,tr=(0,1,fx.EVEN),**D)
    E(a,"After","15637447149",.4,10,["0040ff","000f4a","00020c"],B=12,rot=-155,spin=-280,flip=4,z=-.2,tr=(.7,1,fx.EVEN),**D)
    E(a,"Second","15637447149",.28,12.2,["0048ff","000f4a"],B=9,rot=-150,spin=-420,flip=4,z=-.1,tr=(.25,1,fx.EVEN),delay=.03,**D)
    # 2 air pushed out in the plane of the cut
    for n,(sz,l,sp) in enumerate([(16,(.6,1.),200),(18,(.4,.6),500)]):
        E(a,"Air%d"%n,"18527700887",l,(0,sz,fx.SOFT),["cfeaff"],B=.35,LE=1,rot=(-360,360),spin=sp,n=2,tr=(.1,1,fx.SOFT))
    E(a,"Air2","73649245182561",(.45,.6),(0,17,fx.SOFT),["dff8ff"],B=.35,LE=.7,rot=(-360,360),spin=360,flip=4,tr=(.55,1,fx.FAST))
    # 3 six points round the rim; everything leaves along the cut on one shared motion
    for k,ang in enumerate([-150,-112,-74,-36,2,42]):
        r=5.6; x,z=r*math.cos(math.radians(ang)),r*math.sin(math.radians(ang))
        pos=tuple(at[i]+tilt[3*i]*x+tilt[3*i+2]*z for i in range(3)); rot=fx.mul(tilt,fx.ry(90-ang))
        q=P(m,"Rim",pos+rot,(3.2,.1,3.2)); M=dict(spd=(25,48),dir="Right",drag=7,acc=(0,14,0))
        pop=lambda s:[(0,0),(.1,s),(1,0)]
        E(q,"Shard","84849028410631",(.2,.6),pop(1.9),HOT,env=.8,ori="PAR",rot=-90,flip=4,z=.7,B=20,**M)
        E(q,"Lick","86955745604080",(.3,.6),pop(1.9),["1a00ff","0024ff","0058ff","0078ff"],env=.8,ori="PAR",rot=-90,flip=4,z=.5,B=20,sq=(.2,1.1,fx.EVEN),**M)
        E(q,"Lick2","90941340189047",(.3,.6),pop(1.8),["1a00ff","0024ff","0058ff","0078ff"],env=.8,ori="PAR",rot=-90,flip=4,z=.5,B=20,LE=-1,sq=(.2,1.1,fx.EVEN),**M)
        E(q,"Mote","125570183631896",(.7,1.3),pop(.34),HOT[:2],env=.15,ori="PAR",rot=(-360,360),spin=(360,720),spread=(12,12),z=.7,B=22,**M)
        E(q,"Streak","107845853952089",.2,(6.2,0,fx.FAST),HOT,env=1.5,ori="PAR",rot=-90,flip=4,z=.6,B=18,**M)
        E(q,"Vapour","119272314820246",(.3,.6),(.2,1.5,fx.SOFT),["0058ff","001a7a","00020c"],env=.2,ori="PAR",rot=(-360,360),flip=4,spread=(8,8),tr=(0,1,fx.EVEN),B=12,**M)
        E(q,"Black","84849028410631",(.25,.6),pop(1.6),[DARK],env=.7,ori="PAR",rot=-90,flip=4,z=.2,spread=(5,5),B=1,**M)
        if k%2==0: E(q,"Warm","129623777159943",.2,(4.4,0,fx.FAST),WARM,env=1.2,ori="PAR",rot=-90,flip=4,z=.6,B=14,**M)
    # 4 one sheet of air that opens and turns with the cut
    cf=tuple(at)+tilt
    fx.solid(m,meshes[0],cf,None,(7,2.2,7.2),(19,1.2,19.6),turn=150,life=.26,t=(.6,1.),col="0a50ff")
    # 5 smoke thrown out flat at the height of the cut, and a few stones. It sits in front of the scene, not behind it
    g=P(m,"Dust",(at[0],at[1]-1.2,at[2])+I); f=A(g,"Dust")
    for n,(tx,l,sz,sp,fl) in enumerate([("92256100738715",(.6,.9),5.6,(50,150),0),("129439214802271",.5,4.4,(8,58),4),("104565188420017",(.6,1.4),4.6,(16,70),0),("125085407527682",(.6,1),6,(15,66),4)]):
        E(f,"Dust%d"%n,tx,l,(0,sz,fx.FAST),["9d9d9d","646464"],B=1,LI=.8,ori="FC",rot=(-360,360),spd=sp,dir="Right",spread=(0,180),drag=6,n=2,env=.8,flip=fl,tr=(.35,1,fx.EVEN),z=-.5)
    E(f,"Rocks","81575182597575",.32,(.9,0,fx.EVEN),["707070"],B=3,ori="FC",rot=(-360,360),spd=(90,122),dir="Right",spread=(0,180),drag=2,flip=2,n=3)
