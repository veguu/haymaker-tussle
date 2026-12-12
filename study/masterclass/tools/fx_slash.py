"""My slash. Six things happen, as in Marcid's: a blade of light that snaps shut to a line, the crescents, fire thrown along the cut,
a sharp streak through the ground, thin arcs that fly off, and smoke. Built on the path of the sword (a skeleton of parts and attachments)."""
POP=lambda s:[(0,0),(.1,s),(1,0)]
def blue(*h):
    """a fire palette turned into blue fire: swap red and blue and keep every other number. The steps from white-hot to dark stay the same,
    because they come from how much of each channel is left after Brightness multiplies it"""
    return [x[4:6]+x[2:4]+x[0:2] for x in h]
HOT=blue("ff2f14","ff3c2a","661111","000000"); HT=[0,.36,.61,1]          # blades and shards
FIRE=blue("343eff","ff2525","ff4625","ff2b2b"); FT=[0,.26,.49,1]         # flames: born in the opposite colour
LICK=blue("1e29ff","441eb8","ff3b21","f12424","ff3122"); LT=[0,.11,.2,.46,1]
INK="000000"
def grow(a,b,half,most):
    """grow from a to b: halfway at `half` of its life, nine tenths there at `most`. Read off the original, layer by layer"""
    d=b-a; return [(0,a),(half,a+d/2),(most,a+.9*d),(1,b)]
def build(fx,m,tb):
    E,S,EV=fx.E,fx.SOFT,fx.EVEN
    cut=next(c for c in m.children if c.name in("Up","Down")); a=cut.children[0]; D=dict(dir="Bottom"); up=cut.name=="Up"
    ang=(180,140,120,-180,-155) if up else (30,-70,-75,15,-5)            # the arc's angle for each drawing on this cut
    # 1 the blade of light: wide at one end, a point at the other. It snaps shut into a thin line
    bl=cut.find("BeamLaunch"); A1,A2=bl.find("A1"),bl.find("A2")
    fx.beam(A2,"Blade","12991508490",A1,A2,((40,0),(0,0)),.15,blue("ff2d11"),tb,B=10,LE=.5,z=-.05)
    fx.beam(A2,"BladeCore","13821091893",A1,A2,((38,0),(0,0)),.15,blue("ff0f0f"),tb,B=10,LE=.4)
    fx.beam(A2,"BladeInk","12991508490",A1,A2,((48,0),(0,0)),.13,[INK],tb,B=1,LE=0,z=-.4)
    # ... and the line stays a moment as a glint, with a star at its tip
    fx.beam(A2,"Glint","13821091893",A1,A2,((1.5,0),(0,0)),.22,["7fb4ff"],tb,B=10,LE=1,z=.4,delay=.1,tr=[(0,1,0),(.3,.15,0),(1,0,0)],ease=(.6,0,.8,.4))
    E(A2,"GlintStar","17062454806",.16,[(0,0),(.25,12),(1,0)],["9fc4ff","1e5bff"],B=10,LE=1,ori="FC",rot=45,sq=.5,z=1,delay=.11)
    E(A2,"GlintFlare","17391818367",.13,[(0,0),(.3,6),(1,0)],["ff8a3c"],B=8,LE=1,ori="FC",rot=20,spin=120,z=1,delay=.12)
    # 2 the crescents: full size at once, all on one arc
    E(a,"Body","74423014151204",.2,10,blue("ff4e2f","ff4423","ff2f2f","000000"),B=30,rot=ang[0],spin=-360,flip=4,tr=(0,1,EV))
    E(a,"Core","87333577017587",.2,11,blue("ff3d23","ff1717","000000"),B=20,rot=ang[1],flip=4,**D)
    E(a,"Ink","95185012543861",.2,10,[INK],B=10,LE=.55,rot=ang[2],flip=4,tr=(0,1,EV),**D)
    E(a,"Edge","15637447149",.15,10,blue("ff2d1a","ff2b2b","000000"),B=15,LE=-1,rot=ang[3],spin=-700,flip=4,tr=(0,1,fx.LATE),**D)
    E(a,"Ghost","15637447149",.4,10,blue("2d11ff"),B=0,LE=.6,rot=ang[3],spin=-280,flip=4,z=-.2,tr=(0,1,EV),**D)
    E(a,"After","15637447149",.4,10,blue("ff2410","340803","000000"),B=15,rot=ang[4],spin=-280,flip=4,z=-.2,tr=(.74,1,EV),**D)
    E(a,"Flicker","17085222506",.3,7,blue("ff4534"),B=10,LE=-2,rot=(-360,360),spin=-500,flip=4,n=2,z=.1,tr=[(0,1),(.27,0),(1,1)],**D)
    # 3 the thin arcs that fly off at the end
    E(a,"Arcs","17826438728",.25,grow(7.8,15.6,.39,.87),["1440ff","1034ff","0a185a","000000"],B=7,LE=-1,rot=(-360,360),spin=-700 if up else 700,flip=4,n=2,**D)
    # 4 air in the plane of the cut
    for k,(l,sz,sp,n) in enumerate([((.6,1.),16.8,200,2),((.4,.6),18.8,500,2)]):
        E(a,"Air%d"%k,"18527700887",l,grow(0,sz,.26,.80),["ffffff"],B=.4,LE=1,rot=(-360,360),spin=sp,n=n,tr=(0,1,S))
    E(a,"Air2","73649245182561",(.5,.6),grow(0,18.5,.16,.54),["ffffff"],B=.3,LE=.7,rot=(-360,360),spin=360,flip=4,tr=(.58,1,S))
    # 5 fire from six places round the rim, thrown along the cut
    for q in [c for c in m.children if c.name=="_"]:
        M=dict(dir="Right",drag=7,acc=(0,30,-35),spd=(25,45),disc=True,inherit=1.)
        E(q,"Shard","84849028410631",(.2,.7),POP(2),HOT,times=HT,env=1,ori="PAR",rot=-90,flip=4,z=3,B=20,sq=POP(.25),**M)
        E(q,"Glow","107420715710066",(.2,.5),POP(2.5),HOT,times=HT,env=1.2,ori="FC",rot=(-360,360),z=3,B=1,LE=1,spread=(20,20),tr=(0,1,EV),**M)
        E(q,"Mote","125570183631896",(.7,1.4),POP(.35),HOT,times=HT,env=.17,ori="PAR",rot=(-360,360),spin=(360,720),z=3,B=25,ts=.75,n=2,**M)
        E(q,"Streak","107845853952089",.2,grow(8.2,0,.05,.71),HOT,times=HT,env=1.9,ori="PAR",rot=-90,flip=4,z=3,B=25,sq=POP(.25),**M)
        E(q,"Blast","129623777159943",.2,grow(7,0,.07,.69),HOT,times=HT,env=2,ori="PAR",rot=-90,flip=4,z=3,B=45,sq=POP(1),**M)
        E(q,"Flat","84849028410631",(.4,1.4),POP(1),HOT,times=HT,env=.5,ori="PERP",rot=(-360,360),flip=4,z=3,B=20,sq=-.5,**M)
        o=q.find("Origin")
        if o is not None: E(o,"Jet","129623777159943",.2,POP(3),blue("ff1a1a"),B=45,LE=-2,ori="PAR",rot=-90,flip=4,z=3,sq=POP(1),dir="Right",spd=60,drag=15,acc=(0,10,-100),locked=True)
        F=dict(dir="Right",drag=5,acc=(0,30,-35),spd=(25,45),spread=(20,20),rot=(-360,360))
        for k,(tx,sz,B,LE,sq,h,n_) in enumerate([("16860226897",2.2,10,0,0,.36,.87),("16860219678",1.4,10,0,0,.30,.85),("122954463046434",1.0,10,0,0,.23,.72),("135866425386690",1.64,10,-1,0,.19,.82),("125606840536264",1.64,10,0,.4,.19,.82)]):
            E(q,"Flame%d"%k,tx,(.3,.6),grow(0,sz,h,n_),FIRE,times=FT,ori="FC",flip=4,z=1,B=B,LE=LE,sq=sq,**F)
        E(q,"Burn","129636587672114",(.3,.6),grow(0,1.37,.30,.81),FIRE,times=FT,ori="FC",flip=8,z=1,B=30,LE=-1,**F)
        E(q,"Vapour","119272314820246",(.3,.6),grow(.2,1.4,.34,.72),HOT,times=HT,env=.2,ori="PAR",flip=4,B=12,sq=.3,tr=(0,1,EV),**F)
        # sparks of lightning instead of his last flame drawings: the one thing that makes this mine
        E(q,"Arc","17005865240",(.1,.2),(.8,2.4,S),blue("ff5a3a","ff2d1a","40100a"),ori="PAR",flip=4,z=2.5,B=6,n=1,sq=.5,dir="Right",spd=(20,50),drag=7,rot=90,spread=(20,20))
        L=dict(dir="Right",drag=7,acc=(0,30,-35),spd=(40,60),disc=True,inherit=1.,ori="PAR",z=1,sq=(.19,1.09,EV),env=1,times=LT)
        for k,(tx,g,B,LE,rot,sp) in enumerate([("86955745604080",4,40,0,-90,0),("125589219124561","3x4",40,-1,90,0),("90450352696620","3x2",25,-1,90,10),("82694450715960","4x2",25,-1,-90,20),("125933365360022","4x2",40,-1,-90,20),("90941340189047","4x4",40,-1,-90,20),("99467489605633","4x4",40,-1,-90,20)]):
            E(q,"Lick%d"%k,tx,(.3,.6),POP(2),LICK,flip=g,B=B,LE=LE,rot=rot,spread=(sp,sp),**L)
    # 6 the ground: a thin streak, sharp at both ends, with black beside it, then cracks that glow and die
    fl=next(c for c in m.children if c.name=="Floor"); g=fl.children[0]; L_=dict(dir="Left"); R_=dict(dir="Right")
    E(g,"Line","17511015942",.2,4.3,["2a6cff"],B=10,LE=6,rot=5,sq=1,z=3,tr=(0,1,EV),**L_)
    E(g,"LineInk","82576941307593",.2,6.8,[INK],B=5,LE=.6,rot=-85,sq=-.65,z=2,tr=(0,1,EV),**L_)
    E(g,"Scar","125314922601956",.4,grow(0,3.19,.20,.77),blue("ff3c1a","000000"),B=50,rot=5,sq=1,z=1,tr=(0,1,EV),**L_)
    E(g,"Split","112043969867945",.2,grow(3.44,5,.20,.84),blue("ff2c19"),B=20,LE=-1,sq=(.26,3,S),z=.1,tr=(0,1,EV),**R_)
    E(g,"Shatter","123537613064060",.2,5,[INK],B=1,sq=2,z=.1,tr=(0,1,EV),**R_)
    E(g,"Fade","13781849388",.2,grow(0,3,.13,.55),blue("ff3511","000000"),B=10,sq=(1,3,fx.POP),flip=4,z=.1,tr=(0,1,fx.FAST),**R_)
    E(fl,"Scars","125314922601956",.4,grow(0,3.19,.20,.77),blue("ff3523","000000"),B=50,sq=1,z=1,n=3,surf=True,tr=(0,1,EV),**L_)
    # 7 smoke and stones
    d=a.find("DustRaycast"); G=["9d9d9d","646464"]; R=dict(dir="Right",spread=(0,180),rot=(-360,360),ori="FC")
    PACE=[(.18,.52),(.10,.34),(.10,.34),(.19,.83),(.10,.74),(.20,.74)]
    for k,(tx,l,sz,sp,dr,tr,fl_,B,LE,LI) in enumerate([("92256100738715",(.6,.9),5.6,(51,154),8,(0,1,S),0,1,0,.75),("129439214802271",.5,4.4,(7,59),3,[(0,1),(.23,.52),(1,1)],4,4.8,-1,0),("99243995635638",.4,4.4,(1,80),2.4,[(0,1),(.19,.59),(1,1)],0,1,0,1),("116535655897049",(.4,.7),4.2,(22,44),0,(0,1,S),0,1,.4,0),("125085407527682",(.6,1),6,(15,66),4,(.49,1,S),4,0,-.3,1),("104565188420017",(.5,1.6),4.2,(22,73),5,[(0,1),(.11,.46),(1,1)],0,2,0,1)]):
        E(d,"Smoke%d"%k,tx,l,grow(0,sz,*PACE[k]),G,B=B,LE=LE,LI=LI,spd=sp,drag=dr,n=3,env=.8,flip=fl_,tr=tr,**R)
    E(d,"Rocks","81575182597575",.3,grow(.93,0,.28,.81),["707070"],B=3,spd=121,drag=1.9,flip=2,n=2,z=2,**R)
