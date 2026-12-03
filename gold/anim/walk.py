"""The Boxer's basic punches with stepping feet (foot_steps.luau) under them, for filming.

python gold/anim/walk.py <folder>      writes m1_walk.json and fwd.json (his travel per frame) there"""
import json,subprocess,sys
W=sys.argv[1]; sys.path.insert(0,"gold/anim"); sys.path.insert(0,"gold/tools")
import numpy as np, r6_clips as R, pose_lab as PL
def walk(clip,forward,punches,name):
    json.dump(dict(forward=forward,punches=punches),open(W+"/job.json","w"))
    print(subprocess.run(["lune","run","gold/anim/foot_run.luau",W+"/job.json",W+"/feet.json"],capture_output=True,text=True).stdout.strip())
    feet=json.load(open(W+"/feet.json")); c=R.Clip(clip); keys=[]; gaps=[]
    for i,f in enumerate(feet):
        w=c.pose(min(i/60,c.length)); torso=w["Torso"]
        for part,side,s in (("Right Leg",1,f[:3]),("Left Leg",-1,f[3:])):
            sole=np.array([s[0],-3+s[1],s[2]]); hip=(torso@np.array([.5*side,-1,0,1.]))[:3]
            far=np.linalg.norm((hip-sole)[[0,2]]); h=hip[1]+3; sole[1]=max(sole[1],-3+max(h-np.sqrt(max(2.45**2-far**2,.25)),0)); way=PL.unit(hip-sole); gaps.append(np.linalg.norm(hip-sole)-2)
            x=torso[:3,0]-way*np.dot(torso[:3,0],way); x=PL.unit(x*0.6+PL.unit(np.array([1.,0,0])-way*way[0])*0.4); z=np.cross(x,way)
            m=np.eye(4); m[:3,:3]=np.column_stack([x,way,z]); m[:3,3]=sole+way; w[part]=m
        poses={}
        for part,(parent,c0,c1) in R.JOINTS.items():
            base=w[parent] if parent else np.eye(4); t=np.linalg.inv(base@c0)@w[part]@c1
            poses[part]={"cf":[*t[:3,3].tolist(),*t[:3,:3].flatten().tolist()],"style":"Linear","dir":"In"}
        keys.append({"t":i/60,"poses":poses,"name":"Keyframe"})
    print("leg to hip gap: up to %.2f studs, middle %.2f"%(max(gaps),np.median(gaps)))
    print("feet forward of hips (z):",[round(-f[2],1) for f in feet[::4]],"left",[round(-f[5],1) for f in feet[::4]])
    return {"id":name,"name":name,"loop":False,"keys":keys}
if __name__=="__main__":
    import m1
    made=m1.make(); s=m1.string(made,[m1.GAP]*3); n=len(s["keys"])
    # the game's own travel: 20 studs/s toward the target until he is close enough, about 3.5 studs a punch
    fwd=[];pos=0.
    for i in range(n):
        k=min(i//19,3); inpunch=i-19*k
        v=20. if (k>0 and 2<=inpunch<=12) else (12. if k==0 and 2<=inpunch<=6 else 0.)
        pos+=v/60; fwd.append(pos)
    json.dump([walk(s,fwd,[[0,-1],[19,1],[38,-1],[57,1]],"Walk")],open(W+"/m1_walk.json","w"))
    json.dump(fwd,open(W+"/fwd.json","w"))
    print("travel %.1f studs, steps:"%pos,",".join(f"{i}={p:.2f}" for i,p in enumerate(fwd) if i%3==0 or i==n-1)[:60],"...")
