"""Cube Spike (plans/09): a little cube is tossed up, spiked like a volleyball, and lands the size of a house. From the owner's redcube: its cube, its leap, its ring of risen cubes.
Both bodies are animated in Eclipse Animator ("Cube in Eclipse.rbxl"). The big shape and the thick rings are solid; everything small or flat is a glowing particle."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, eclipse, solid
from solid import rot, slerp, EDGE, BLOCK
from fx_moon import keyed, ease, out_
TOSS,HIT,LAND,PULL,BURST,CATCH,END=24,75,113,167,176,318,405      # re-timed 2026-12-05 to the approved pacing test: was 24,75,100,111,118,165,192
FLY=CATCH-96                                                     # the little cube hangs high over the fighter until here, then FALLS
HEAT=LAND+11                                                      # the block has landed and sprung back; from here to PULL it heats to white
X,Z,D=-900.,500.,40.      # the target stood 20 studs off: the owner, 2026-12-05: "far too close ... theyd get caught up in the explosion ... no reason for such a dramtic throw"
DZ=D-20.
PLACE="Cube in Eclipse.rbxl"
FOOT=np.array([0,3.,0]); SPOT=np.array([0,0,-D-.95])
BIG=11.
def actors():
    a,b=eclipse.clip(PLACE,"Fighter")[:END+1],eclipse.clip(PLACE,"Target")[:END+1]; b=b+[b[-1]]*(END+1-len(b)); fly=act.thrown(BURST+1,(-16,33),up=17,fall=66,spin=88)       # the owner: "the victim needs to fly way further": 37 studs instead of 19, and higher
    b=[w if fly(t) is None else {p:fly(t)@m for p,m in w.items()} for t,w in enumerate(b)]; return a,b,fly.land
# studs along each side. It breathes on the palm, is squashed flat by the hit, grows past its size on the way down, splats, springs back, swells, and is crushed small before it bursts
SIZE=[(0,(1.0,1.0,1.0),0),(18,(1.15,.8,1.15),"io"),(TOSS,(.85,1.4,.85),"out"),(34,(1.1,1.1,1.1),"io"),(HIT-1,(1.35,1.35,1.35),"io"),(HIT+2,(2.7,.5,2.7),"out"),(HIT+6,(1.7,2.4,1.7),"out"),(HIT+14,(5.2,6.0,5.2),"io"),
      (LAND-2,(10.4,12.6,10.4),"in"),(LAND+2,(13.4,7.6,13.4),"out"),(LAND+7,(10.3,12.2,10.3),"out"),(LAND+11,(11.2,10.8,11.2),"io"),(PULL+2,(12.2,12.0,12.2),"io"),(BURST-1,(3.4,3.4,3.4),"in"),(BURST,(3.0,3.0,3.0),"io")]
def cube(a):
    """(place, turn, size) of the cube on every frame, and of the little one that comes back"""
    hand=lambda t,arm="Left Arm",up=1.15: FOOT+(a[int(t)][arm]@[0,-1.0,0,1])[:3]+[0,up,0]
    p0=hand(TOSS); palm=FOOT+(a[HIT]["Right Arm"]@[0,-1.2,0,1])[:3]; hitp=palm+[-.2,.35,-1.0]; out=[]; tilt=lambda t: rot("y",4.5*t)@rot("x",24+1.7*t); end=rot("y",22)
    for t in range(BURST+1):
        s=keyed(SIZE,t); h=min(1.,max(0.,(t-HEAT)/(PULL-HEAT))); breath=1+.04*np.sin(t*.5) if t<TOSS else 1+((.012+.045*h*h)*np.sin(.9*(t-HEAT)+.035*(t-HEAT)**2) if t>LAND+8 else 0); s=s*breath
        if t<=TOSS: p,R=hand(t),tilt(t)
        elif t<=HIT: u=(t-TOSS)/(HIT-TOSS); p=p0*(1-u)+hitp*u+[0,17.5*u*(1-u),0]; R=tilt(t)
        elif t<=HIT+2: p,R=hitp+(t-HIT)*np.array([0,-.12,-.5]),rot("x",-52)
        elif t<LAND: u=(t-HIT-2)/(LAND-HIT-2); w=u**1.7; q=hitp+[0,-.2,-1]; p=q*(1-w)+(SPOT+[0,s[1]/2,0])*w+[0,5.5*u*(1-u),0]; R=slerp(rot("x",-52),rot("y",22+200*(1-u))@rot("x",150*(1-u)),ease(u*2.5)); R=slerp(R,end,ease((u-.45)/.5)); p[1]=max(p[1],s[1]/2+.1)
        else: up=4.6*ease((t-PULL)/(BURST-PULL)); p,R=SPOT+[0,max(s[1]/2,up),0],end
        out.append((p,R,s))
    grip=lambda t: FOOT+(a[int(t)]["Right Arm"]@[0,-1.5,0,1])[:3]; held=lambda t: a[int(t)]["Right Arm"][:3,:3]@rot("y",45)
    back=[]; c=SPOT+[0,4.6,0]; h1=grip(CATCH)
    for t in range(BURST+2,END+1):
        u=(t-BURST-2)/(CATCH-BURST-2); s=np.ones(3)*(1.0+.5*np.exp(-u*6))
        if u<1:                                                                          # the owner: "i want to see the cube FALLING not just it traversing the sky"
            # the owner: the arc looked "as if it was being dragged by something, like it floats up and THEN starts going up as if it wasnt boosted by the explosion".
            # ONE throw from the burst itself: fastest on the frame it bursts (about 50 studs a second upward), 35 studs at the top, about 55 studs a second at the grab.
            p=c*(1-u)+h1*u+[0,4*30*u*(1-u),0]
        else: q=.3*np.exp(-(t-CATCH)/7.)*np.cos((t-CATCH)*.75); p=grip(t); s=s*np.array([1+q,1-1.2*q,1+q])*(1+.04*np.sin(t*.5))
        back.append((p,rot("y",9*t)@rot("x",24+11*t) if u<1 else held(t),s*(1 if u<1 else 1/(1+.04*np.sin(t*.5)))))
    return out,back
CAM=[(0,(5.4,1.2,-5.8),(-.1,3.4,-.7),2),(18,(5.3,1.0,-6.2),(-.1,3.3,-.8),3),(29,(11.8,2.0,-4.6),(0,5.6,-1.6),1),(45,(14.6,2.6,-6.4),(0,6.0,-5.2),-2),(60,(11.4,7.0,-7.4),(0,11.2,-7.4),-4),(HIT+3,(10.4,7.6,-8.8),(0,11.5,-9.2),-9),
     (HIT+4,(4.2,.7,-31.5-DZ),(-.2,9.4,-15.5-DZ/2),5),(LAND-1,(3.4,.6,-30.6-DZ),(-.1,7.4,-18.5-DZ),8),
     (LAND,(24.0,2.6,-10.0-DZ),(0,5.0,-17.5-DZ),-4),(PULL,(22.0,2.4,-11.4-DZ),(0,5.2,-18.2-DZ),-2),(BURST-1,(21.0,2.35,-11.9-DZ),(0,5.1,-18.5-DZ),-2),(BURST+22,(28.0,3.8,-8.0-DZ),(0,7.0,-17.0-DZ),-3),(235,(26.0,4.0,-6.0-DZ),(0,6.4,-14.5-DZ),-1)]
def catchcam(back,a):
    """The owner, round 14: the fall was smooth and then the cube or the camera "suddenly speeds up"; the CATCH should be seen with the whole body, and the camera goes in
    only once the cube is IN the hand. So ONE slow move from 236 to 306, from above and behind the cube (him small on the ground beyond it) down to a wide shot of his
    whole body with room over his head; it stays wide through the stop, the wind-up, the jump and the grab; from 320 it eases in to the cube and arm as the cube settles;
    from 360 it eases back out to the whole body."""
    at_=lambda f: np.array(back[f-BURST-2][0]); me=lambda f: FOOT+a[f]["Torso"][:3,3]; keys=[]; NEAR,BODY=np.array([-3.5,.3,-4.3]),np.array([-6.0,.3,-9.4]); IN0,IN1,OUT0=320,338,360
    # the camera is always placed FROM THE CUBE, so the cube cannot leave the picture: it starts above and behind it on its path and comes round, as the cube
    # comes down, to the front and side at 13 studs, where his whole body is in the shot for the stop, the wind-up, the jump and the grab
    D2=np.array([-.55,.22,-.8]); D2=D2/np.linalg.norm(D2)
    def ride(f):
        c,m=at_(min(f,CATCH)),me(f); w=ease((f-236)/72.); d=(c-m)/np.linalg.norm(c-m); v=d*(1-w)+D2*w; v=v/np.linalg.norm(v); a_=.46*w*w
        return c+v*(7.5+5.5*w)+np.array([-5.5,.8,-2.5])*(1-w), c*(1-a_)+(m+[0,.4,0])*a_
    for f in list(range(236,IN0,6))+[IN0]: p_,l_=ride(f); keys.append((f,tuple(p_),tuple(l_),-3+3*ease((f-236)/72.)))
    wide=ride
    for f in (326,332,IN1): k=ease((f-IN0)/(IN1-IN0)); c=at_(f); p1,l1=wide(f); keys.append((f,tuple(p1*(1-k)+(c+NEAR)*k),tuple(l1*(1-k)+(c+[.1,-.35,0])*k),0))
    for f in range(IN1+7,OUT0+1,7): c=at_(f); keys.append((f,tuple(c+NEAR),tuple(c+[.1,-.35,0]),0))
    for f in list(range(OUT0+7,END,7))+[END]: k=ease((f-OUT0)/(END-OUT0)); c=at_(f); m=me(f); keys.append((f,tuple((c+NEAR)*(1-k)+(m+BODY)*k),tuple((c+[.1,-.35,0])*(1-k)+(m+[-.5,.3,0])*k),0))
    return keys
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; I=S.I
    a,b,land=actors(); M,back=cube(a); S.clips["SpikeFighter"],S.clips["SpikeOther"]=act.rows(a),act.rows(b)
    S.clips["SpikeCam"]=stage.camera(CAM+catchcam(back,a),END+1,shake=[(HIT,.5,6),(LAND,1.1,12),(BURST,.9,14),(CATCH,.2,6)]); L=stage.LOOK
    S.looks["Spike"]=dict(Fov=L((0,44,"Sine InOut"),(22,50,"Sine InOut"),(34,60,"Sine InOut"),(46,60,"Sine InOut"),(70,46,"Quad Out"),(HIT+3,56),(HIT+4,74,"Sine In"),(LAND-1,60),(LAND,58,"Quad Out"),(LAND+6,64,"Sine InOut"),(PULL,54,"Sine InOut"),(BURST-1,44,"Quad Out"),(BURST+8,72,"Sine InOut"),(235,62),(236,64,"Sine InOut"),(306,62,"Sine InOut"),(320,60,"Sine InOut"),(338,50,"Sine InOut"),(END,52)),
        Saturation=L((0,-.03),(PULL,-.03),(BURST-1,-.45),(BURST+1,-.5,"Sine Out"),(BURST+5,.12),(END,.08)),Brightness=L((0,.02),(LAND,.02),(LAND+1,.1,"Quad Out"),(LAND+6,0),(HEAT,0,"Sine In"),(PULL,.06),(BURST-1,-.14),(BURST,.06,"Quad Out"),(BURST+8,0),(END,.02)),
        Contrast=L((0,.05),(BURST,.12),(END,.05)),Tint=L((0,(1,1,1)),(END,(1,1,1))),Blur=L((0,0),(LAND,0),(LAND+1,8,"Sine Out"),(LAND+8,0),(BURST,0),(BURST+2,9,"Sine Out"),(BURST+11,0)))
    cues={"0.1":["@Solids/Heart/HaloA"],"16":["@Fighter/Left Arm/Toss"],str(TOSS):["@Solids/Heart/Up"],"32":["@Fighter/Left Leg/Step"],"39":["@Fighter/Right Leg/Step"],"44":["@Fighter/Left Leg/Step"],"47":["Leap"],"58":["@Fighter/Right Arm/Charge"],str(HIT):["Hit","@Solids/Heart/HaloB"],str(HIT+3):["@Solids/Heart/Fall","Shade"],
        "98":["@Fighter/Left Leg/Step","@Fighter/Right Leg/Step"],str(LAND):["Slam"],str(LAND+2):["@Fighter/Left Leg/Step","@Fighter/Right Leg/Step"],str(HEAT):["@Solids/Heart/Heat"],str(PULL):["Pull"],str(BURST):["Burst"],str(BURST+1):["@Other/Torso/Fly","@Fighter/Left Leg/Step","@Fighter/Right Leg/Step"],str(BURST+2):["@Solids/LittleHeart/Home"],str(CATCH):["@Fighter/Right Arm/Catch"],str(int(land)):["Land"]}
    s=S.scene("Spike",89,END,cues,CamClip="SpikeCam",Look="Spike",BloomSize=44,Bloom=1.05,Clock=5.35); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","SpikeFighter",(x,3.,0.)); them=stage.person(S,s,"Other","SpikeOther",(x,3.,-D),"toward",grey=True)
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    GLOW,DOT,RAY,GLINT,ENERGY="284205403","13887114225","14128173698","11037778608","12830011666"; WIRE,SQ,SQRING,SQFRAME,SQBURST="79287936202855","138775068643272","12363852152","78030401736724","12363851930"
    H1,H2,GO=["fff0d8","ff9a50","e0301a"],["ffb070","ff4a24","a01010"],["fff6d0","ffc050","ff7a20"]; hot=dict(LE=1,ori="FC"); EV=fx.EVEN
    # ---- the cube: a hot heart, dark red glass, burning edges, a faint rim
    B=solid.Solids(S,s,"Spike",(x,0,Z)); k8=1/8
    SKIN="119065330083012"; corners=[(x_,y_,z_) for x_ in(-1,0,1) for y_ in(-1,0,1) for z_ in(-1,0,1) if abs(x_)+abs(y_)+abs(z_)>=2]
    # this PC plays at graphics quality 2: no bloom. The glow is drawn: redcube's own picture keeps the faces deep, small soft lights sit on the edges, one lies behind
    def body(tag,rows,t0,light):
        h=B.add(tag+"Heart",BLOCK,t0,[(p,R,s_*k8*.97,0) for p,R,s_ in rows],"787878",light=light,grow=True,tex=SKIN); B.add(tag+"Edge",EDGE,t0,[(p,R,s_*k8*1.02,0) for p,R,s_ in rows],"ff7850"); return h
    def follow(t0,t1,k_): return [(float(v),float(k_*np.mean(M[int(round(t0+(t1-t0)*v))][2]))) for v in np.linspace(0,1,15)]
    def halo(h,name,t0,t1,size,edge):
        q=A(h,name); E(q,"Behind",GLOW,(t1-t0)/60,size(1.95),["ff3210"],B=1,LE=1,tr=.8,z=-2,locked=True,ori="FC")
        for i,c_ in enumerate(corners): E(A(q,"E%d"%i,tuple(4.*v for v in c_)),"Edge",GLOW,(t1-t0)/60,size(edge),["ff7832"],B=1,LE=1,tr=.62,z=.1,locked=True,ori="FC")
    heart=body("",M,0,("ff8a50",1.2,24)); little=body("Little",back,BURST+2,("ff8a50",.8,12))
    halo(heart,"HaloA",0,HIT,lambda k_: follow(0,HIT,k_),.38); halo(heart,"HaloB",HIT,BURST,lambda k_: follow(HIT,BURST,k_),.38)
    hq=lambda t: min(1.,max(0.,(t-HEAT)/(PULL-HEAT)))
    B.add("HeatWhite",BLOCK,HEAT,[(M[t][0],M[t][1],M[t][2]*k8*.985,1-.36*hq(t)**1.6) for t in range(HEAT,BURST)],"fff0dc"); B.add("HeatEdge",EDGE,HEAT,[(M[t][0],M[t][1],M[t][2]*k8*1.035,1-.95*hq(t)**1.2) for t in range(HEAT,BURST)],"ffffff")
    for g in range(1,5): B.add("Ghost%d"%g,EDGE,HIT+3,[(M[max(t-2*g,HIT+2)][0],M[max(t-2*g,HIT+2)][1],M[max(t-2*g,HIT+2)][2]*k8*1.02,min(1,.35+.13*g)) for t in range(HIT+3,LAND+2)],"ff4a20")      # only its edges lag behind: a tunnel of frames
    u=A(heart,"Up"); E(u,"Streak",RAY,(.14,.3),[(0,0),(.3,1.5),(1,0)],H1,B=4,LE=1,ori="PAR",rot=90,sq=2.4,spd=(1,5),spread=(180,180),n=0,dur=.6,rate=40,env=.4); E(u,"Bit",SQ,(.4,.9),[(0,0),(.1,.34),(1,0)],H1+GO,B=3,n=4,dur=.75,rate=34,spd=(1,5),spread=(180,180),acc=(0,-6,0),rot=(0,90),spin=(-120,120),env=.16,**hot)
    m=A(heart,"Fall"); full=(LAND-HIT-3)/60                                            # positions on a heart of 8 x .64 studs: they ride on it as it grows
    for j,(sx,sz) in enumerate(((1,1),(1,-1),(-1,1),(-1,-1))):
        q=A(m,"C%d"%j,(3.9*sx,3.9,3.9*sz)); E(q,"Bit",SQ,(.4,1.0),[(0,0),(.1,.6),(1,0)],H1+GO,B=3,n=0,dur=full,rate=60,spd=(2,12),spread=(180,180),rot=(0,90),spin=(-200,200),env=.35,**hot)
        E(q,"Wisp",ENERGY,(.25,.5),[(0,2),(.4,5),(1,6.5)],H2,B=2,LE=1,ori="FC",tr=[(0,.5),(.3,.25),(1,1)],rot=(0,360),n=0,dur=full,rate=26,spd=(1,6),spread=(180,180),flip=8,z=-.5,env=1)
    heat=(PULL-HEAT)/60; ht=A(heart,"Heat",(0,4.2,0)); E(ht,"Ember",SQ,(.5,1.2),[(0,0),(.1,.5),(1,0)],H1+GO,B=3,n=0,dur=heat,rate=44,spd=(6,17),spread=(42,42),acc=(0,9,0),rot=(0,90),spin=(-200,200),env=.3,**hot)
    E(ht,"Wisp",ENERGY,(.4,.75),[(0,2.5),(.4,5.5),(1,7.5)],H2,B=2,LE=1,ori="FC",tr=[(0,.6),(.3,.3),(1,1)],rot=(0,360),n=0,dur=heat,rate=13,spd=(3,10),spread=(40,40),flip=8,z=-.5,env=1)
    # ---- the toss, the steps, the leap, the fist
    g=A(me.find("Left Arm"),"Toss",(0,-1.1,0)); E(g,"In",SQ,(.25,.4),[(0,0),(.5,.28),(1,0)],H1+GO,B=3,n=0,dur=.14,rate=120,spd=(-10,-5),spread=(180,180),env=.12,**hot)
    g=A(me.find("Right Arm"),"Catch",(0,-1.5,0)); E(g,"Bit",SQ,(.35,.8),[(0,0),(.1,.3),(1,0)],H1+GO,B=3,n=14,spd=(4,12),spread=(180,180),drag=3,acc=(0,-8,0),rot=(0,90),spin=(-160,160),env=.15,locked=True,**hot); E(g,"Sq",SQRING,.24,Gr(.4,2.6,.2,.6),["fff0d8","ff5a24"],B=1.8,LE=1,tr=(.15,1,EV),rot=(0,90),locked=True); E(g,"Ray",RAY,(.12,.22),[(0,0),(.2,1.5),(1,0)],H1+GO,B=4,LE=1,ori="PAR",rot=90,sq=2.4,spd=(10,24),spread=(180,180),drag=4,n=9,env=.8,locked=True)
    for leg in("Right Leg","Left Leg"):
        q=A(me.find(leg),"Step",(0,-1,0)); E(q,"Spark",RAY,(.14,.3),[(0,0),(.2,1.4),(1,0)],H1,B=4,LE=1,ori="PAR",rot=90,sq=2.2,dir="Back",spd=(12,30),spread=(50,30),drag=3,n=9,env=.5); E(q,"Sq",SQRING,.26,Gr(.5,4.6,.2,.6),["ff7846","a01010"],B=2,LE=1,tr=(.2,1,EV),rot=(0,90))
    p=at("Leap",(0,.2,-5.2)); E(p,"Ring",SQRING,.4,Gr(1.4,13,.2,.6),["fff0d8","ff4a24"],B=2.6,LE=1,tr=(.05,1,EV),rot=20); E(p,"Spark",RAY,(.2,.45),[(0,0),(.2,2.2),(1,0)],H1,B=4,LE=1,ori="PAR",rot=90,sq=2.4,spd=(20,52),spread=(8,180),dir="Front",drag=4,n=26,env=.7)
    arm=me.find("Right Arm"); c=A(arm,"Charge",(0,-1.1,0)); E(c,"Glow",GLOW,.3,[(0,.6),(1,3.2)],["ff8a40"],B=1.4,LE=1,tr=[(0,.6),(1,.15)],z=.4,locked=True,ori="FC"); E(c,"In",SQ,(.2,.34),[(0,0),(.4,.3),(1,0)],H1+GO,B=3,n=0,dur=.28,rate=90,spd=(-14,-7),spread=(180,180),env=.12,**hot); E(c,"Glint",GLINT,.14,[(0,0),(.4,3.4),(1,0)],["ffffff","ffd8a0"],B=4,LE=1,spin=160,z=1,delay=.2,locked=True,ori="FC")
    stage.ribbon(S,arm,(0,-.2,0),(0,-1.6,0),"13821091893",["fff0d8","ff7846","a01010"],.2,(HIT-5,HIT+8),B=4,LE=1)
    # ---- 75: the spike. One thick square ring across the way it goes
    hp=M[HIT][0]; way=rot("x",-52)@rot("x",90)
    K=lambda num,frm,rows,col,name,**k_: B.add(name,num,frm,rows,col,**k_)
    def sq(a0,a1,n_,deep): return lambda u_: np.array([a0+(a1-a0)*out_(u_/n_)]*2+[deep*(1-.65*u_/n_)])
    r=sq(.14,.8,12,.8); K(28,HIT,[(hp+np.array([0,-.3,-.5])*.35*i,way@rot("z",8+5*i),r(i),max(0,(i-5)/8)) for i in range(14)],"ffa878","RingHit")
    h=at("Hit",tuple(hp)); E(h,"Flash",GLOW,.08,Gr(1.4,5,.2,.6),["ffffff","ff9a50"],B=1.2,tr=(0,1,EV),z=1,**hot); E(h,"Ray",RAY,(.14,.32),[(0,0),(.2,4),(1,0)],H1+GO,B=5,LE=1,ori="PAR",rot=90,sq=2.6,spd=(40,110),spread=(180,180),drag=4,n=34,env=1.6); E(h,"Bit",SQ,(.5,1.2),[(0,0),(.08,.6),(1,0)],H1+GO,B=3,n=40,spd=(14,60),spread=(180,180),drag=3,acc=(0,-14,0),rot=(0,90),spin=(-240,240),env=.35,**hot); E(h,"Wire",WIRE,(.4,.7),[(0,0),(.1,2.2),(1,0)],H1,B=4,n=8,spd=(14,40),spread=(180,180),drag=3,flip=8,env=1,**hot)
    # ---- its light on the floor grows before it lands
    q=at("Shade",(0,.12,SPOT[2])); E(q,"Sq",SQBURST,full,[(0,1),(1,15)],["ff3a14","ff5a24"],B=1,LE=1,tr=[(0,.9),(.7,.55),(1,.3)],rot=22); E(q,"Line",SQRING,.34,[(0,22),(1,9)],["ff5a24"],B=1.8,LE=1,tr=[(0,1),(.5,.3),(1,.6)],rot=22,n=0,dur=full,rate=9)
    # ---- 100: it lands. Thick square ring along the floor, and cubes pushed up out of it
    def square(name,frm,n_,r0,r1,thick,yaw,tip,y,col,hot_):
        for e in range(4):
            rows=[]
            for i in range(n_):
                v=i/(n_-1); rr=r0+(r1-r0)*out_(v); w=thick*(1-.72*v); R=rot("z",tip)@rot("y",yaw+90*e+.8*i); rows.append((np.array([0,y+.03*i,SPOT[2]])+R@np.array([0,0,rr]),R,np.array([2*rr+w,w,w])*k8,max(0,(v-.4)/.6)))
            K(BLOCK,frm,rows,col,"%s%d"%(name,e))
    square("SlamA",LAND,15,6.8,13,1.0,22,0,.6,"ff7a48","ffffff"); square("SlamB",LAND+3,17,6.4,10.4,.75,67,0,.9,"ff4a20","ff7850")
    rng=np.random.default_rng(3)
    for i in range(13):
        an=2*np.pi*i/13+rng.uniform(-.14,.14); rad=rng.uniform(9.4,12.5); w=rng.uniform(1.3,3.0); t0=LAND+1+int(rng.integers(0,3)); yaw=rng.uniform(0,90); tip=rng.uniform(-16,16); rows=[]
        if abs(np.sin(an))<.35 and np.cos(an)<0: rad+=3.0                                  # room for the fighter
        for u_ in range(PULL+6-t0):
            e=keyed([(0,0,0),(4,1.35,"out"),(8,.92,"io"),(12,1.,"io")],u_); pull=ease((t0+u_-PULL)/6); hh=hq(t0+u_); p=np.array([np.sin(an)*rad,(-.5+1.05*e)*w*.62+.9*hh**1.5+.1*hh*np.sin(1.7*u_+i),SPOT[2]-np.cos(an)*rad]); p=p*(1-pull**2)+(SPOT+[0,4.6,0])*pull**2
            rows.append((p,rot("y",yaw+200*pull)@rot("z",tip),np.ones(3)*w*k8*(1-.8*pull)*np.array([1,.6+.4*min(e,1.3),1]),0))
        K(BLOCK,t0,[(p,R,s_*.97,.2) for p,R,s_,_ in rows],"787878","Up%dg"%i,tex=SKIN); K(EDGE,t0,[(p,R,s_*1.03,0) for p,R,s_,_ in rows],"ff7850" if i%3 else "ff9a50","Up%de"%i)
    q=at("Slam",(0,.25,SPOT[2])); E(q,"Light",GLOW,.7,Gr(12,40,.15,.5),["ff5020","7a0c08"],B=.5,LE=1,tr=(.4,1,EV)); E(q,"Sq",SQRING,.55,Gr(9,46,.15,.5),["ff9a60","a01408"],B=1.4,LE=1,tr=(.05,1,EV),rot=22,n=1); E(q,"Sq2",SQRING,.7,Gr(7,34,.15,.5),["ff6a30","7a0c08"],B=1.2,LE=1,tr=(.25,1,EV),rot=67,delay=.06)
    E(q,"Line",RAY,(.3,.7),[(0,0),(.12,7),(1,0)],H1+GO,B=4,LE=1,ori="PAR",rot=90,sq=2.6,spd=(50,120),spread=(5,180),dir="Front",drag=4,n=30,env=2); E(q,"Bit",SQ,(.8,2.0),[(0,0),(.06,.8),(1,0)],H1+GO,B=3,n=110,spd=(20,74),spread=(70,70),drag=1.6,acc=(0,-46,0),rot=(0,90),spin=(-260,260),env=.45,**hot); E(q,"Wire",WIRE,(.7,1.3),[(0,0),(.1,3),(1,0)],H1,B=4,n=16,spd=(24,60),spread=(64,64),drag=1.6,acc=(0,-40,0),flip=8,env=1.4,**hot)
    # ---- 111: everything is pulled in. 118: it bursts
    C=SPOT+[0,4.6,0]; q=at("Pull",tuple(C)); E(q,"In",SQ,(.12,.2),[(0,0),(.3,.8),(1,0)],H1+GO,B=3,n=0,dur=.1,rate=420,spd=(-120,-70),spread=(180,180),env=.35,**hot); E(q,"InRay",RAY,(.1,.16),[(0,0),(.4,6),(1,0)],H1,B=4,LE=1,ori="PAR",rot=90,sq=2.6,spd=(-130,-80),spread=(180,180),n=0,dur=.1,rate=260,env=2)
    K(BLOCK,BURST,[(C,rot("y",82+6*i),(.3+.45*out_(i/4))*np.ones(3),min(1,max(0,(i-1)/3))) for i in range(6)],"ffffff","Flash"); K(BLOCK,BURST,[(C,rot("y",82),(.4+1.7*out_(i/16))*np.ones(3),.1+.9*i/16) for i in range(17)],"ff5a24","Dome",mat=1584)
    for j,(big,n_,col,w1,w2) in enumerate(((1.6,16,"ffb890",3.2,2),(2.1,20,"ff8a50",-2.6,1.4))): K(EDGE,BURST+2*j,[(C,rot("y",82+w1*i)@rot("x",w2*i),(.35+(big-.35)*out_(i/n_))*np.ones(3),max(.05,(i/n_)**.8)) for i in range(n_+1)],col,"Frame%d"%j)       # its edges open outward, one frame after another
    K(BLOCK,BURST,[(C+[0,2,0],np.eye(3),.01,i/40) for i in range(41)],"ffffff","Lamp",unseen=True,light=("ffa060",3.2,45))
    q=at("Burst",tuple(C)); fl=A(q,"Floor",(0,.25-C[1],0)); E(q,"White",GLOW,.06,Gr(5,14,.2,.6),["ffffff","ffb070"],B=1,tr=(0,1,EV),z=3,**hot); E(q,"Halo",GLOW,.8,Gr(14,42,.15,.5),["ff5a24","7a0c08"],B=.6,tr=(.45,1,EV),z=-3,**hot); E(q,"Ray",RAY,(.2,.5),[(0,0),(.15,7),(1,0)],H1+GO,B=5,LE=1,ori="PAR",rot=90,sq=2.7,spd=(50,150),spread=(180,180),drag=4,n=40,env=2.6)
    for nm,tx,num,sz,spd_,lf,hue,fb in(("Wires",WIRE,34,2.2,(46,128),(1.2,2.4),H2,8),("WiresGold",WIRE,24,1.6,(40,134),(1.2,2.6),GO,8),("Bits",SQ,120,.9,(40,150),(1.2,3.0),H2+GO,0)): E(q,nm,tx,lf,[(0,0),(.05,sz*1.5),(.13,sz),(.6,sz*.75),(1,0)],hue,B=2,rot=(0,90),spin=(-220,220),spd=spd_,spread=(180,180),drag=3,acc=(0,-9,0),n=num,env=sz*.4,flip=fb,z=.6,**hot)
    E(q,"Wisp",ENERGY,(.4,.8),Gr(3,10,.2,.6),H2,B=1.5,tr=[(0,.3),(.3,.5),(1,1)],rot=(0,360),spd=(20,80),spread=(180,180),drag=5,n=14,flip=8,env=3,z=-1,**hot)
    E(q,"Rain",SQ,(1.8,3.2),[(0,0),(.1,.36),(.8,.26),(1,0)],H1+GO,B=3,n=0,dur=1.3,rate=46,delay=.3,spd=(10,34),spread=(180,180),drag=2,acc=(0,-7,0),rot=(0,90),spin=(-90,90),env=.14,**hot); E(fl,"Sq",SQRING,.6,Gr(6,52,.15,.5),["ff9a60","a01408"],B=1.4,LE=1,tr=(.05,1,EV),rot=40,n=1); E(fl,"Light",GLOW,.8,Gr(14,56,.15,.5),["ff6a30","7a0c08"],B=.7,LE=1,tr=(.35,1,EV))
    g=A(them.find("Torso"),"Fly"); E(g,"Bit",SQ,(.4,1.0),[(0,0),(.1,.6),(1,0)],H1+GO,B=3,n=0,dur=.9,rate=60,env=.25,spd=(0,5),spread=(180,180),rot=(0,90),spin=(-200,200),**hot)
    lh=next(c_ for c_ in B.box.children if c_.name=="LittleHeart"); q=A(lh,"Home"); E(q,"Bit",SQ,(.4,.9),[(0,0),(.1,.4),(1,0)],H1+GO,B=3,n=0,dur=(CATCH-BURST-2)/60,rate=130,spd=(0,3),spread=(180,180),rot=(0,90),spin=(-120,120),env=.15,**hot); E(q,"Glow",GLOW,(END-BURST)/60,8.5,["ff7a34"],B=1,LE=1,tr=.5,z=-1,locked=True,ori="FC")
    p=at("Land",(16,.2,-D-34)); E(p,"Sq",SQRING,.4,Gr(2,14,.2,.6),["ff7846"],B=2,LE=1,tr=(.1,1,EV)); E(p,"Spark",RAY,(.2,.5),[(0,0),(.2,2),(1,0)],H1,B=4,LE=1,ori="PAR",rot=90,sq=2.2,spd=(12,40),spread=(80,80),drag=3,n=20,env=.5)
    B.done(); S.shift(f,(0.,0.,Z)); [S.shift(k,(0.,0.,Z)) for k in s.children if k.name in("Cam","Fighter","Other")]
if __name__=="__main__":
    a,b,land=actors(); M,back=cube(a); print([(t,M[t][0].round(1).tolist(),M[t][2].round(1).tolist()) for t in(0,24,40,60,75,78,84,90,96,100,104,111,117)]); print([(t,back[t-BURST-2][0].round(1).tolist()) for t in(120,135,150,165,180)],"lands",land)
