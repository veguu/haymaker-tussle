"""My own key poses, drawn like the professionals' and compared with them.  python tools/myposes.py [skill ...]  ->  out/myposes.npz
For each: the closest professional pose, and how far away it is (the pros' own poses are about .45 to .9 from their nearest neighbour in another clip)."""
import sys; sys.path.insert(0,"tools"); import importlib,json,numpy as np, poses as Q; R=Q.R; P=Q.P
KEY=dict(cosmo=[24,62,100,111,130,175],cross=[12,48,61,75,100,116,150],thunder=[14,26,45,62,67,84,91,120],tidal=[16,30,46,56,60,75,110],inkrise=[14,34,40,49,60,80,120],dawn=[14,40,70,83,100,140,175],claw=[14,40,56,62,75,95,130])
if __name__=="__main__":
    D={d["id"]:R.Clip(d) for d in json.load(open("out/mine.json"))}; Z=np.load("out/poses.npz",allow_pickle=True); X=Z["x"].reshape(len(Z["x"]),9,3); m,l,x=[],[],[]
    for k in sys.argv[1:] or KEY:
        for f in KEY[k]:
            p=D[k].pose(min(f/60,D[k].length)); p=Q.level({a:p[a] for a in P}); s=Q.shape(p); e=np.linalg.norm(X-s.reshape(9,3),axis=2).mean(1); i=int(e.argmin()); m.append([p[a] for a in P]); l.append("%s %d"%(k,f)); x.append(s); print("%3d %-12s nearest %.2f %s"%(len(m)-1,l[-1],e[i],Z["l"][i]))
    np.savez("out/myposes.npz",m=np.array(m),l=np.array(l),x=np.array(x))
