"""Each rebuild at its worst moment, theirs then mine -> out/worst.npz"""
import sys,os,glob,json,importlib.util; sys.path.insert(0,"tools"); import fk,flowcopy as F,pin,numpy as np
D=json.load(open("out/clips.json"))
def load(n):
    s=importlib.util.spec_from_file_location(n,"copies/%s.py"%n); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); f,c,o=m.SRC; d=next(d for d in D if f in d["file"] and d["name"]==c and "Cam" not in d["owner"] and (not o or d["owner"]==o)); cl=fk.R.Clip(d); W=[cl.pose(min(t/60,cl.length)) for t in range(m.END+1)]; return W,pin.pin(F.body(m.TR,m.END),W)
if __name__=="__main__":
    o=[]; names=[os.path.basename(p)[:-3] for p in sorted(glob.glob("copies/*.py")) if "SRC=" in open(p,encoding="utf-8").read()]; k=0
    for n in names:
        W,G=load(n); e=[np.mean(list(fk.apart(a,b).values())) for a,b in zip(W,G)]; f=int(np.argmax(e)); a=fk.apart(W[f],G[f]); w=max(a,key=a.get); o+=[fk.still(W[f]),fk.still(G[f])]; print("%2d,%2d %-13s frame %3d of %3d  %.2f studs, most: %s %.2f"%(k,k+1,n,f,len(W),e[f],w,a[w])); k+=2
    fk.save(o,"out/worst.npz")
