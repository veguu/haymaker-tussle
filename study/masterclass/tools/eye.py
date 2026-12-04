"""My eye against the truth.  python tools/eye.py <module in copies> <file> <clip> frame,frame,..  ->  errors in degrees and studs, out/eye.npz (theirs, mine, ...)"""
import sys; sys.path[:0]=["tools","copies"]; import importlib,numpy as np,fk
m=importlib.import_module(sys.argv[1]); c=fk.find(sys.argv[2],sys.argv[3]); fr=[float(x) for x in sys.argv[4].split(",")]; W=[]; tot={p:[] for p in fk.PARTS}
for k,f in zip(m.G,fr):
    t=fk.still(c.pose(f/60)); g=fk.still(fk.world(m.G[k])); W+=[t,g]; T=fk.read(t)
    for p in fk.PARTS:
        a=t[p][:3,:3] if p=="Torso" else np.linalg.inv(t["Torso"])[:3,:3]@t[p][:3,:3]; b=g[p][:3,:3] if p=="Torso" else np.linalg.inv(g["Torso"])[:3,:3]@g[p][:3,:3]
        e=np.degrees(np.arccos(np.clip((np.trace(a.T@b)-1)/2,-1,1))); d=np.degrees(np.arccos(np.clip(a[:,1]@b[:,1],-1,1))); tot[p].append(d)
        print("%s %-10s off by %3.0f (way it points %3.0f) | true turn/swing %4.0f lean/out %4.0f tilt/twist %4.0f slide %s | mine %s"%(k,p,e,d,*T[p][:3],np.round(T[p][3:],1).tolist(),m.G[k].get(p,(0,0,0))))
print({p:round(float(np.mean(v))) for p,v in tot.items()}); fk.save(W,"out/eye.npz")
