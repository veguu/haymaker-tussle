"""How a camera works with a body: where it stands, how far, how tilted, and how fast both move. redcube is the example.
   Uses the same baked clips as scenes.py (body standing at 0,3,0; the camera's own root 2.5 lower)."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
def M(c): m=np.eye(4); m[:3,3]=c[:3]; m[:3,:3]=np.array(c[3:]).reshape(3,3); return m
def joint(c0,t,c1): return c0@t@np.linalg.inv(c1)
def run(clips,body,cam,look,every=6,n=227):
    B,C=clips[body],clips[cam]; root=np.eye(4); root[1,3]=3
    R=M([0,0,0,-1,0,0,0,0,1,0,1,0]); RS=M([1,.5,0,0,0,1,0,1,0,-1,0,0]); RSb=M([-.5,.5,0,0,0,1,0,1,0,-1,0,0])
    rows=[]
    for f in range(n):
        g=lambda p:M(B[p][min(f,len(B[p])-1)]) if p in B else np.eye(4)
        torso=joint(root@R,g("Torso"),R); arm=joint(torso@RS,g("Right Arm"),RSb); hand=(arm@np.array([0,-1,0,1]))[:3]
        base=np.eye(4); base[1,3]=.5; c=base@M(C["CamPart"][min(f,len(C["CamPart"])-1)])
        rows.append((torso,hand,c))
    print("frame | torso xyz        yaw | cam from torso (body space)  dist | pitch roll fov | torso speed  cam speed  fist speed (studs/frame)")
    fov=dict((int(k[0]),k[1]) for k in look["Fov"])
    for f in range(0,n,every):
        t,h,c=rows[f]; p=max(0,f-1); d=c[:3,3]-t[:3,3]; fwd=-c[:3,2]; right=c[:3,0]
        yaw=math.degrees(math.atan2(-t[0,2],-t[2,2])); pitch=math.degrees(math.asin(fwd[1])); flat=np.cross(fwd,[0,1,0]); flat/=np.linalg.norm(flat)+1e-9
        roll=math.degrees(math.atan2(right[1],np.dot(right,flat))); sp=lambda a,b:np.linalg.norm(a-b)
        print("%4d | %5.1f %5.1f %5.1f %5.0f | %5.1f %5.1f %5.1f  %5.1f | %4.0f %4.0f %5.1f | %.2f %.2f %.2f"%(f,*t[:3,3],yaw,*d,np.linalg.norm(d),pitch,roll,fov.get(f,fov.get(min(fov,key=lambda k:abs(k-f)))),sp(t[:3,3],rows[p][0][:3,3]),sp(c[:3,3],rows[p][2][:3,3]),sp(h,rows[p][1])))
if __name__=="__main__":
    import scenes; run(scenes.clips,"Red","RedCam",scenes.looks["Red"],int(sys.argv[1]) if len(sys.argv)>1 else 6)
