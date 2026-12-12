"""How far does each limb go from its own joint, in the body's own space?  python tools/joints.py   pros against mine, over whole motions
Right side only (the left is mirrored in). leg/arm top = where it is held, away from its socket. swing = the way it points."""
import sys,json,numpy as np; sys.path.insert(0,"tools"); import poses as Q; R=Q.R
def rows(c,step=3):
    o=[]
    for f in range(0,int(c.length*60)+1,step):
        p=c.pose(min(f/60,c.length)); i=np.linalg.inv(p["Torso"])
        if p["Torso"][1,1]<.5: continue
        r=[]
        for part,x,y in(("Leg",.5,-1.),("Arm",1.5,1.)):
            for s,n in((1,"Right "),(-1,"Left ")):
                m=i@p[n+part]; t=(m@[0,1,0,1])[:3]*[s,1,1]-[x,y,0]; d=-m[:3,1]*[s,1,1]; r.append([*t,np.degrees(np.arctan2(-d[2],-d[1])),np.degrees(np.arcsin(np.clip(d[0],-1,1))),(m@[0,-1,0,1])[2],(m@[0,-1,0,1])[0]*s])
        o.append(r)
    return o
N=["top out to the side","top up into the body","top behind(+)/ahead(-)","swings forward (deg)","swings outward (deg)","end: behind(+)/ahead(-)","end: outward (- = across)"]
def main():
    A=[]
    for s,d,c in Q.clips():
        if .4<c.length<6:
            try: A+=rows(c)
            except Exception: pass
    A=np.array(A); np.savez("out/joints.npz",a=A); B={d["id"]:np.array(rows(R.Clip(d))) for d in json.load(open("out/mine.json"))}; M=np.concatenate(list(B.values())); D=B["dawn"]
    for k,n in((0,"LEG"),(2,"ARM")):
        print(n,len(A)); g=lambda X:X[:,k:k+2].reshape(-1,7)
        for j in range(7): print("  %-28s pros 5%% %6.1f 50%% %6.1f 95%% %6.1f | mine %6.1f %6.1f %6.1f | dawn %6.1f %6.1f"%(N[j],*np.percentile(g(A)[:,j],[5,50,95]),*np.percentile(g(M)[:,j],[5,50,95]),*np.percentile(g(D)[:,j],[5,95])))
def outside(frames,name=""):
    """share of frames where a limb goes further from its joint than 98% of the pros' frames do"""
    A=np.load("out/joints.npz")["a"]; o=[]
    for p in frames:
        i=np.linalg.inv(p["Torso"]); r=[]
        for part,x,y in(("Leg",.5,-1.),("Arm",1.5,1.)):
            for s,n in((1,"Right "),(-1,"Left ")):
                m=i@p[n+part]; t=(m@[0,1,0,1])[:3]*[s,1,1]-[x,y,0]; d=-m[:3,1]*[s,1,1]; r.append([*t,np.degrees(np.arctan2(-d[2],-d[1])),np.degrees(np.arcsin(np.clip(d[0],-1,1))),(m@[0,-1,0,1])[2],(m@[0,-1,0,1])[0]*s])
        o.append(r)
    B=np.array(o)
    for k,n in((0,"leg"),(2,"arm")):
        g=lambda X:X[:,k:k+2].reshape(-1,7); lo,hi=np.percentile(g(A),[1,99],axis=0)
        for j in range(7):
            v=g(B)[:,j]; bad=float(((v<lo[j]-.1)|(v>hi[j]+.1)).mean())
            if bad>.01: print("  %s %s: %s %.0f%% of frames outside (%.1f to %.1f; pros %.1f to %.1f)"%(name,n,N[j],bad*100,v.min(),v.max(),lo[j],hi[j]))
if __name__=="__main__": main()
