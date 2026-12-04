"""writes out/pair_<name>_a.npz and _b.npz (theirs, mine) for pairbody.py: the sideways travel is taken out of both alike"""
import sys; sys.path.insert(0,"tools"); import fk,worst,numpy as np
for name in sys.argv[1:]:
    W,G=worst.load(name); g=np.exp(-((np.arange(-20,21)/8.)**2)); g/=g.sum(); p=[np.convolve(np.pad([w["Torso"][k,3] for w in W],20,mode="edge"),g,"valid") for k in(0,2)]
    def stay(ws):
        o=[]
        for t,w in enumerate(ws): m=np.eye(4); m[0,3],m[2,3]=-p[0][t],-p[1][t]; o.append({a:m@b for a,b in w.items()})
        return o+[o[-1]]*15
    fk.save(stay(W),"out/pair_%s_a.npz"%name); fk.save(stay(G),"out/pair_%s_b.npz"%name); print(name,len(W),"top %.1f"%max(w["Torso"][1,3] for w in W))
