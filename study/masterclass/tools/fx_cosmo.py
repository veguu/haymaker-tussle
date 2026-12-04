"""Star Crusher (plans/01): catch a star, crush it, punch it through someone. From the owner's download JaxelosCosmoOS."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act, stage, flow
CRUSH,HIT,OUT,END=62,110,116,250
X=-620.; D=5.1                                                                             # the other fighter stands this far in front
G=dict(yaw=-16,up=(0,1,.01),pos=(0,-.06,0),R=(1.6,-1.2,.1),L=(-1.55,-1.15,-.35),face=(0,3))
MOVES=[
 # reaching up for it: shoulder first, hand last, the chest opens after
 dict(at=32,s=2.5,pose=dict(yaw=-26,up=(.06,1,.12),pos=(.05,.04,.05),R=(1.25,2.5,-.55),L=(-1.7,-1.1,.15),face=(-10,-30)),via=dict(R=(1.75,.6,-1.5)),lag=dict(R=4,face=2)),
 # got it: everything gets smaller at once
 dict(at=CRUSH,s=.5,hard=1.2,pose=dict(pos=(.05,-.16,.05),R=(1.2,2.2,-.5),face=(-10,-24))),
 dict(at=76,s=1.15,pose=dict(yaw=-66,up=(.05,1,-.10),pos=(.1,-.55,.35),R=(1.3,-.75,1.9),L=(-.55,.35,-2.75),RE=(1.45,.45,.1),face=(0,8)),via=dict(R=(2.5,.9,.3),L=(-1.9,.2,-.9)),lag=dict(L=3,face=-6,R=1)),
 dict(at=95,s=1.3,pose=dict(yaw=-72,pos=(.12,-.64,.5),R=(1.3,-.8,2.0))),
 # one straight, the hips first and the fist last
 dict(at=HIT-2,tail=.1,s=dict([("*",.75),("pos",1.1)]),hard=1.3,pose=dict(yaw=80,up=(-.06,1,-.15),pos=(-.1,-.45,-2.35),R=(.0,.42,-D-.1),L=(-1.0,-.55,.45),RE=act.SR,face=(6,6)),via=dict(R=(1.45,.25,-.7)),lag=dict(pos=-3.5,yaw=-1,R=.8,L=2)),
 dict(at=138,s=1.9,pose=dict(yaw=70,pos=(-.08,-.38,-2.3),R=(.15,.1,-D),L=(-1.2,-.9,.1),face=(4,4))),
 dict(at=184,s=2.6,pose=dict(yaw=14,up=(0,1,0),pos=(0,-.05,-2.3),R=(1.65,-1.2,-2.6),L=(-1.6,-1.2,-2.4),face=(-4,-4)),lag=dict(R=6)),
]
FALLS={1:[(.6,.7,0),(.55,-1.15,115,102),(.5,-2.2,190,174)],-1:[(-.5,-.5,0),(-.35,-3.15,108,94)]}
THEM=[dict(at=40,s=2,pose=dict(face=(0,-14))),dict(at=74,s=1.6,pose=dict(yaw=10,up=(0,1,.05),pos=(0,-.06,.1),face=(0,4),R=(1.75,-.9,-.35),L=(-1.75,-.9,-.3))),
 dict(at=HIT,s=.45,hard=1.3,pose=dict(yaw=-6,up=(0,1,-.2),pos=(0,-.05,.45),face=(0,24),R=(1.5,-.2,-1.35),L=(-1.5,-.3,-1.3)),lag=dict(R=2,L=2.5,face=1.5)),
 dict(at=132,s=1.6,pose=dict(up=(0,1,.02),pos=(0,0,.2),face=(0,-20),R=(2.1,.8,-.2),L=(-2.1,.6,-.1)))]
def actors():
    a=act.body(G,MOVES,END,FALLS,lean=3.2,turn=.45)
    fly=act.thrown(OUT,(2.5,34),up=6,fall=95,spin=88)
    b=act.body({},THEM,END,{1:[(.5,.25,0)],-1:[(-.5,.1,0)]},root=fly)
    return a,b,fly.land
CAM=[(0,(4.6,1.4,-4.6),(.8,4.2,-.2),-3),(60,(4.2,1.7,-4.2),(1.1,4.6,-.4),-5),
     (72,(6.4,2.2,-1.6),(.5,3.1,-.2),2),(98,(5.3,2.1,-1.5),(.5,2.9,.2),4),
     (99,(9.6,2.3,-3.6),(0,3.1,-3.0),-3),(115,(9.0,2.3,-3.8),(0,3.1,-3.4),-4),
     (116,(-3.4,3.4,5.0),(.4,4.6,-16),5),(150,(-4.0,3.1,7.4),(.2,4.8,-16),3),(END,(-4.6,2.9,9.2),(0,4.4,-14),1)]
def add(S):
    fx,P,A=S.fx,S.P,S.A; E,Gr=fx.E,fx.grow; x=X; gone=(0,1,fx.EVEN); I=S.I
    a,b,land=actors(); S.clips["CosmoFighter"],S.clips["CosmoOther"]=act.rows(a),act.rows(b)
    S.clips["CosmoCam"]=stage.camera(CAM,END+1,shake=[(HIT,.35,5),(OUT,.7,10)])
    S.looks["Cosmo"]=dict(Fov=stage.LOOK((0,60,"Sine InOut"),(61,54,"Sine InOut"),(98,42),(99,50),(115,48),(116,80,"Quad Out"),(140,72,"Sine InOut"),(END,62)),
        Saturation=stage.LOOK((0,0),(62,0,"Sine Out"),(80,-.2),(109,-.3),(110,-1),(113,-1),(114,.1,"Sine Out"),(150,0)),
        Brightness=stage.LOOK((0,0),(62,0,"Sine Out"),(80,-.06),(109,-.1),(110,-.05),(114,-.02),(117,.16,"Sine Out"),(134,0)),
        Contrast=stage.LOOK((0,0),(62,0,"Sine Out"),(80,.1),(109,.16),(110,.85),(113,.85),(114,.25,"Sine Out"),(150,0)),
        Blur=stage.LOOK((0,0),(115,0),(117,12,"Sine Out"),(130,0)))
    cues={"14":["@Fighter/Right Arm/Gather"],str(CRUSH-5):["@Fighter/Right Arm/Swell"],str(CRUSH+1):["@Fighter/Right Arm/Crush"],"107":["Step"],str(HIT):["Hit"],str(OUT):["Galaxy","@Other/Torso/Fly"],str(int(land)):["Land"],"128":["@Fighter/Right Arm/Smoke"]}
    s=S.scene("Cosmo",8,END,cues,CamClip="CosmoCam",Look="Cosmo",BloomSize=40,Bloom=.8); f=S.rbxw.new("Folder","Fx",s); P(s,"Cam",(x,0.,0.)+I)
    me=stage.person(S,s,"Fighter","CosmoFighter",(x,3.,0.)); them=stage.person(S,s,"Other","CosmoOther",(x,3.,-D),"toward",grey=True)
    at=lambda n,o,size=(1,1,1),R=I: P(f,n,(x+o[0],o[1],o[2])+tuple(R),size)
    src=next(k for r in S.rbx.load(os.path.expanduser("~/Downloads/JaxelosCosmoOS.rbxl"))[0] for k in r.walk() if k.name=="Cosmo" and k.cls=="Part")
    flat=lambda e:e.props["Orientation"]==3; L=lambda t: stage.layers(S,src,t)
    GOLD,BLUE=["fff6e8","c4a8ff","5a50ff"],["7c8cff","2a1a90"]; night=lambda r,g,b:(min(1.,.62+.38*r),.60+.25*g,1.) if r>b+.05 else (r*.5+.16*b,g*.62,b); GLOW,STAR,RING,SMOKE,DOT,RAY="284205403","14221498728","92824085650493","11989899750","13887114225","14128173698"
    def dim(a,k):
        for q in a.children: q.props['Brightness']=q.props['Brightness']*k
    arm=me.find("Right Arm"); palm=lambda n,y=-1.9: A(arm,n,(0,y,0)); on=dict(locked=True,ori="FC")
    # ---- 14: a star is born over the palm. The download's own shrinking rings, and one that grows
    g=palm("Gather"); stage.adapt(S,L(lambda d,e:d<.1 and not e.name.startswith("Spec")),g,size=.42,life=.8,hue=night)
    for q in g.children: q.props["LockedToPart"]=True
    E(g,"Star",STAR,.8,[(0,0),(.4,.9),(.9,2.0),(1,1.7)],["ffffff","d8c8ff"],B=2.4,LE=1,z=.6,rot=10,spin=60,**on); E(g,"Core",GLOW,.8,[(0,0),(.5,.5),(1,1.0)],["ffffff","a890ff"],B=1.4,LE=1,z=.5,**on)
    E(g,"Halo",GLOW,.8,[(0,0),(.6,2.6),(1,3.6)],["4a38ff"],B=1,LE=.6,tr=[(0,1),(.3,.6),(1,.4)],z=-.5,**on)
    e=E(g,"In",DOT,(.25,.4),[(0,0),(.4,.34),(1,0)],GOLD,B=8,LE=.6,n=0,dur=.65,rate=60,spd=(-9,-5),spread=(180,180),env=.15,ori="FC")
    # ---- 57: it swells, and is gone inside the fist
    w=palm("Swell",-1.3); stage.adapt(S,L(lambda d,e:1.7<d<1.97),w,at0=1.75,size=.34,life=.55,hue=night)
    for q in w.children: q.props["LockedToPart"]=True
    c=palm("Crush",-1.0); E(c,"Ring",RING,.4,Gr(.4,7,.14,.5),["438bff","0b1488"],B=3,LE=.4,tr=(.1,1,fx.EVEN),ori="FC",rot=(0,360)); E(c,"Dark",GLOW,.35,[(0,4.5),(1,0)],["000208"],B=1,tr=[(0,.25),(1,.6)],z=-.2,**on)
    E(c,"Light",GLOW,.85,[(0,2.2),(.15,1.5),(.9,1.9),(1,0)],["9a80ff"],B=1.4,LE=.9,tr=[(0,.1),(.3,.5),(1,.4)],z=.8,**on); E(c,"Leak",RAY,(.25,.45),[(0,0),(.3,2.0),(1,0)],["ffffff","a890ff"],B=4,LE=1,rot=(0,360),spin=(-90,90),n=2,dur=.7,rate=14,env=.6,z=.7,locked=True,spd=.1,spread=(180,180))
    E(c,"Black",DOT,(.3,.6),[(0,0),(.2,.3),(1,0)],["050818"],B=0,ori="FC",spd=(1,5),spread=(180,180),n=4,dur=.6,rate=20,env=.12,acc=(0,5,0))
    # ---- the step that carries it
    p=at("Step",(-.4,.1,-3.1)); E(p,"Dust",SMOKE,(.4,.8),Gr(.6,3.2,.2,.6),["9a9aa4","5a5c66"],B=1,tr=(.4,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(6,22),spread=(14,180),drag=4,flip="4x4",n=9,env=.6); E(p,"Ring",RING,.35,Gr(1.5,9,.16,.5),["c8ccd8"],B=1,tr=(.4,1,fx.EVEN),rot=(0,360))
    for k in range(3): E(p,"Wind",RAY,(.12,.2),[(0,0),(.3,2.4),(1,0)],["ffffff","8ab0ff"],B=2,LE=.4,ori="PAR",rot=90,sq=2.6,dir="Front",spd=(60,90),spread=(6,6),n=2,env=.6,z=.2)
    # ---- 110: the download's impact, at the chest
    R=fx.rx(-90); p=at("Hit",(0,3.35,-D+.4),R=R); h=A(p,"Star"); stage.adapt(S,L(lambda d,e:1.97<=d<2.07),h,at0=1.98,size=.42,life=1.0,hue=night); dim(h,.4)
    # ---- 116: it leaves through their back. The galaxy stands up like a wall
    p=at("Galaxy",(0,3.6,-D-1.4),R=R); wall=A(p,"Wall"); stage.adapt(S,L(lambda d,e:d>=2.07 and flat(e)),wall,at0=2.08,size=2.0,life=1.0,hue=night); sky=A(p,"Stars"); stage.adapt(S,L(lambda d,e:d>=2.07 and not flat(e)),sky,at0=2.08,size=1.1,speed=1.5,life=.9,count=1.6,hue=night); dim(wall,.35); dim(sky,.5)
    E(wall,"Flash",GLOW,.16,Gr(5,22,.2,.6),["ffffff","b0a0ff"],B=1.1,LE=1,tr=[(0,0),(.4,.3),(1,1)],ori="FC",z=2); E(wall,"Nebula","167063256",1.7,Gr(10,62,.1,.35),["ffffff"],B=1.5,LE=.2,tr=[(0,0),(.6,.1),(1,1)],rot=(0,360),spin=14,n=2,env=6,z=-3); E(wall,"Galaxy","2423258489",1.5,Gr(6,46,.1,.35),["ffffff"],B=1.8,LE=.35,tr=[(0,0),(.6,.05),(1,1)],rot=(0,360),spin=70,z=-1)
    for tex,size,life,col,w in((RING,46,.5,["ffffff","b8a8ff"],180),(RING,64,.75,["7c8cff","3a20b0"],-140)): E(wall,"Ring",tex,life,Gr(4,size,.14,.5),col,B=3,LE=.2,tr=(.1,1,fx.EVEN),rot=(0,360),spin=w,env=2,z=.4)
    E(sky,"Comet",RAY,(.35,.8),[(0,0),(.15,2.2),(1,0)],["ffffff","c4b0ff","5a50ff"],B=6,LE=.6,ori="PAR",rot=90,sq=3,spd=(110,240),spread=(26,26),drag=2.4,n=34,env=.9); E(sky,"Speck",DOT,(.8,2.2),[(0,0),(.05,.8),(1,0)],["ffffff","c4b0ff","4a78ff"],B=8,LE=.5,ori="FC",spd=(40,200),spread=(45,45),drag=2.2,n=60,env=.5)
    g=at("Galaxy2",(0,.1,-D-2)); t=A(them.find("Torso"),"Fly"); E(t,"Glow",GLOW,(.2,.5),(4,0,fx.EVEN),["c4b0ff","4a38ff"],B=2,LE=.8,ori="FC",n=0,dur=.55,rate=50,z=-1); E(t,"Trail",SMOKE,(.5,1.0),Gr(1,4,.2,.6),["5a4ac0","201850"],B=1.4,tr=(.25,1,fx.EVEN),rot=(0,360),ori="FC",flip="4x4",n=0,dur=.7,rate=44,z=-1); E(t,"Dot",DOT,(.6,1.2),[(0,0),(.1,.5),(1,0)],GOLD,B=8,LE=.5,ori="FC",spd=(2,10),spread=(180,180),n=0,dur=.7,rate=50,env=.25)
    p=at("Land",(2.5,.2,-D-34)); E(p,"Dust",SMOKE,(.6,1.2),Gr(1,6,.2,.6),["9a9aa4","5a5c66"],B=1,tr=(.35,1,fx.EVEN),rot=(0,360),ori="FC",disc=True,dir="Front",spd=(10,36),spread=(16,180),drag=4,flip="4x4",n=12,env=1.5)
    m=palm("Smoke",-1.0); E(m,"Smoke",SMOKE,(.6,1.2),Gr(.3,1.6,.2,.6),["8a90a8","3a4058"],B=1,tr=[(0,1),(.2,.55),(1,1)],rot=(0,360),ori="FC",acc=(0,5,0),spd=(0,1),flip="4x4",n=0,dur=1.1,rate=12); E(m,"Dot",DOT,(.5,1.0),[(0,0),(.2,.18),(1,0)],GOLD,B=6,LE=.5,ori="FC",acc=(0,4,0),spd=(0,2),spread=(180,180),n=0,dur=1.1,rate=10,env=.08)
if __name__=="__main__":
    a,b,land=actors(); act.check(a,"fighter"); print("lands",round(land)); i=HIT; print("fist at the hit",(a[i]["Right Arm"]@[0,-1,0,1])[:3].round(2))
