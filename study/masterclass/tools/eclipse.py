"""Reads clips that were animated in Eclipse Animator (export.bake_animation) out of a saved place. Nothing is animated here.
clip("Crescent in Eclipse.rbxl","Fighter") -> every frame's placed parts"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rbx,flowprint as F,fk
R=F.R; HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
def clip(place,rig,name=None):
    for r in rbx.load(os.path.join(HERE,place))[0]:
        if r.cls!="Workspace": continue
        m=next(c for c in r.children if c.name==rig); ks=[n for n in m.walk() if n.cls=="KeyframeSequence" and (not name or n.name==name)][-1]; keys=[]
        for k in ks.children:
            if k.cls=="Keyframe": keys.append({"t":k.props["Time"],"poses":{str(p.name):{"cf":list(p.props["CFrame"]),"style":"Linear","dir":"In"} for p in k.walk() if p.cls=="Pose" and p.name!="HumanoidRootPart"}})
        keys.sort(key=lambda k:k["t"]); c=R.Clip({"id":rig,"name":rig,"keys":keys}); n=int(round(c.length*60)); return [c.pose(min(t/60,c.length)) for t in range(n+1)]
if __name__=="__main__":
    import act,joints,numpy as np
    for rig in sys.argv[2:]:
        W=clip(sys.argv[1],rig); act.check(W,rig); print(len(W),"frames, roughness %.3f (pros .03 to .06)"%F.__dict__.get("jerk",lambda w:0)(W) if 0 else len(W)); joints.outside(W[:120],rig)
        import flowcopy; print("roughness %.3f"%flowcopy.jerk(W)); fk.save([fk.still(W[t]) for t in(0,8,22,45,50,53,56,59,62,70,86,130)],"out/w_%s.npz"%rig)
        x=np.array([[(w[p]@[*fk.TIPS[p],1])[:3] for p in fk.PARTS] for w in W]); a=np.linalg.norm(np.diff(x,2,axis=0),axis=2).max(1); print("biggest jolts at",[(int(i)+1,round(float(a[i]),2)) for i in np.argsort(-a)[:6]])
