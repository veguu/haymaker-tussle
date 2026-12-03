"""Practice combo: right straight, left hook, spinning right back kick. make() = learned flow; make(old=True) = the same poses with our old speed curve."""
import sys, os, json, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flow, pose_lab_copy as PL
G=PL.stance(); SR,SL=PL.SHOULDER_R,PL.SHOULDER_L; TL,TR=(-1.2,-.5,-.45),(1.2,-.5,-.45)   # elbows low and in, as in the stance
def body(yaw,up,pos,**hands):
    T=flow.torso(yaw,up,pos); return dict(yaw=yaw,up=up,pos=pos,**{k:(T@np.array([*v,1.]))[:3] for k,v in hands.items()})
moves=[
 dict(at=6,s=.9,pose=dict(body(-46,(.10,1,.10),(.25,-.25,.25),R=(1.5,.35,-.75),L=(-.95,.75,-1.75)),RE=(1.45,.4,.15),LE=(-1.45,.1,-.5),RF=(.8,-3,.95),LF=(-.55,-3,-.8),face=(-5,4))),
 # right straight: steps in, side-on, the left arm thrown back
 dict(at=16,s=.72,hard=1.15,pose=dict(yaw=80,up=(-.10,1,-.16),pos=(-.1,-.38,-.85),R=(.0,.36,-3.7),L=(-.75,-.1,1.2),RE=SR,LE=(-1.45,.35,.1),RF=(.75,-2.85,.45),LF=(-.6,-3,-1.7),face=(10,6)),via=dict(R=(1.9,.35,-1.35))),
 # left hook: the back foot steps past, wide base, hips drop into it
 dict(at=35,s=.78,hard=1.15,pose=dict(yaw=-84,up=(.12,1,-.16),pos=(.05,-.52,-1.55),L=(.35,.30,-4.35),R=(1.0,-.1,.55),LE=SL,RE=(1.45,.35,.1),RF=(.75,-3,-2.45),LF=(-.65,-2.85,-.55),face=(-12,6)),via=dict(L=(-2.55,.45,-.75)),lag=dict(RF=-4,LF=1)),
 # gather: keeps turning the same way, drops, hands in to the chest
 dict(at=51,s=.85,pose=dict(body(-205,(.05,1,.08),(.1,-.72,-1.95),L=(-.6,1.0,-1.35),R=(.6,1.0,-1.35)),LE=TL,RE=TR,LF=(-.15,-3,-2.15),RF=(.15,-2.75,-2.9),face=(-150,10)),lag=dict(face=-1,LF=-4,RF=1)),
 # spinning back kick. The right arm goes out WITH the leg, the left stays at the chin. (It was thrown behind the back, and came home elbow first: the owner, "the fist is originally facing forward but then its now the elbow")
 dict(at=62,s=.72,hard=1.1,pose=dict(body(-322,(-.05,.80,.60),(.05,.05,-2.1),R=(1.95,.45,-1.55),L=(-.6,1.0,-1.4)),RE=SR,LE=TL,RF=(.1,.45,-5.2),LF=(-.1,-3,-1.95),face=(-358,2)),lag=dict(RF=1.2,LF=-3,face=-4,R=1.5,L=1.5,pos=0),air=dict(RF=(48,74))),
 # the foot comes down in front and takes the weight; the fists come straight home in front of the elbows
 dict(at=83,s=1.1,pose=dict(body(-338,(0,1,-.18),(0,-.55,-2.0),R=(.75,1.05,-1.25),L=(-.6,1.25,-1.4)),RE=TR,LE=TL,RF=(.75,-3,-.95),LF=(-.6,-3,-2.95),face=(-360,6)),lag=dict(RF=0,LF=6,R=3,L=4,up=0)),
]
home=dict(G); home["yaw"]=float(np.atleast_1d(G["yaw"])[0])-360; fc=np.atleast_1d(G["face"]); home["face"]=(fc[0]-360,fc[1])
for k in("pos","R","L","RF","LF"): home[k]=np.array(G[k])+np.array([0,0,-2.0])
moves.append(dict(at=102,s=1.3,pose=home))
END=126
def make(name="Combo",old=False):
    m=copy.deepcopy(moves)
    if old:  # our measured curve: 20% two frames before, dead two frames after, every part on the same frame
        c0,l0=flow.cum,flow.LAG
        def spike(t,at,s,tail=.2,hard=1.0):
            G_=flow.G; L=np.exp(-(np.abs(np.minimum(G_,0))/1.25)**1.1); v=np.where(G_<0,L,np.exp(-(np.maximum(G_,0)/.55)**1.6)+.012*np.exp(-np.maximum(G_,0)/8)); C=np.cumsum(v);C/=C[-1]
            return np.interp(t-at,G_,C),float(np.interp(0,G_,C))
        flow.cum,flow.LAG=spike,{k:0 for k in l0}
        for x in m: x["lag"]={}
        r=flow.clip(name,G,m,END,settle=False); flow.cum,flow.LAG=c0,l0; return r
    return flow.clip(name,G,m,END,settle=False)
if __name__=="__main__":
    a,b=make(),make("ComboOld",True); json.dump([a,b],open("out/combo.json","w")); flow.report(a); flow.report(b)
