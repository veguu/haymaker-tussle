"""Downloaded performances beside my rebuilds of them, played together. Original on the left of the picture, mine on the right."""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import act,stage,worst
I=(1.,0,0,0,1.,0,0,0,1.)
LIST="meteor_start ink_swing ashina redcube fancyslash shadow sky_jump finisher sword_swing1 sword_swing2 nagin_heavy redcube_flip".split()
def add(S):
    for i,name in enumerate(LIST):
        key="Copy"+chr(65+i); W,G=worst.load(name); n=len(W)-1; g=np.exp(-((np.arange(-20,21)/8.)**2)); g/=g.sum(); p=[np.convolve(np.pad([w["Torso"][k,3] for w in W],20,mode="edge"),g,"valid") for k in(0,2)]
        def stay(ws):
            o=[]
            for t,w in enumerate(ws): m=np.eye(4); m[0,3],m[2,3]=-p[0][t],-p[1][t]; o.append({a:m@b for a,b in w.items()})
            return o+[o[-1]]*25
        S.clips[key+"1"],S.clips[key+"2"]=act.rows(stay(W)),act.rows(stay(G)); END=n+25; top=max(0.,max(w["Torso"][1,3] for w in W)-.6); far=62.+top*7.; eye=(0,7.+top*.45,-far); look=(0,3.1+top*.42,0)
        S.clips[key+"Cam"]=stage.camera([(0,eye,look,0),(END,eye,look,0)],END+1,sway=0); S.looks[key]=dict(Fov=stage.LOOK((0,9.6),(END,9.6)))
        x=-400.+i*70; s=S.scene(key,70+i,END,{},CamClip=key+"Cam",Look=key); S.rbxw.new("Folder","Fx",s); S.P(s,"Cam",(x,0.,0.)+I)
        stage.person(S,s,"Fighter",key+"1",(x+3.4,3.,0.)); stage.person(S,s,"Other",key+"2",(x-3.4,3.,0.)); S.shift(s,(0.,0.,850.))
