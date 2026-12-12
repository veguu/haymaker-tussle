"""What makes a pose look posed?  python tools/posestats.py   the pros' stopped poses (on their feet) against mine, one number per habit"""
import numpy as np,sys
def ang(a,b): return np.degrees(np.arccos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1)))
def feat(m):
    T,H,RA,LA,RL,LL=m; i=np.linalg.inv(T); d=lambda q:(i@q)[:3,:3]@np.array([0,-1.,0]); e=lambda q,y:(i@q@np.array([0,y,0,1.]))[:3]
    r,l=d(RA),d(LA); rx,lx=r[0],-l[0]; mir=l*np.array([-1,1,1]); ld=[q[:3,:3]@np.array([0,-1.,0]) for q in(RL,LL)]; lv=[ang(x,np.array([0,-1.,0])) for x in ld]; out=lambda a,x:(x>.25)&(a[1]<-.6)&(abs(a[2])<.45)
    hf=-H[:3,2]; cr,cl=e(RA,-1),e(LA,-1); foot=[(q@np.array([0,-1,0,1.]))[:3] for q in(RL,LL)]; mid=(foot[0]+foot[1])/2
    return {"legs: angle between them":ang(*ld),"legs: straightest one (deg off upright)":min(lv),"legs: other one":max(lv),"chest leans (deg)":ang(T[:3,1],np.array([0,1.,0])),"chest turned away from where the face looks":ang(np.array([hf[0],0,hf[2]]),np.array([-T[0,2],0,-T[2,2]])),"head tilts":ang(H[:3,1],np.array([0,1.,0])),
      "arms: how unlike a mirror (deg)":ang(r,mir),"arms: nearest hand to the middle line (studs)":min(cr[0],-cl[0]),"arms: hands apart":np.linalg.norm(cr-cl),"arms hanging out like a penguin (0-2)":float(out(r,rx))+float(out(l,lx)),"arms: higher hand":max(cr[1],cl[1]),"arms: lower hand":min(cr[1],cl[1]),
      "feet apart":np.linalg.norm((foot[0]-foot[1])[[0,2]]),"hips ahead of the feet's middle":-(T@np.array([0,-1,0,1.]))[2]+mid[2],"arm top slid from the shoulder":max(np.linalg.norm(e(RA,1)-[1.5,1,0]),np.linalg.norm(e(LA,1)-[-1.5,1,0])),"leg top away from the hip":max(np.linalg.norm(e(RL,1)-[.5,-1,0]),np.linalg.norm(e(LL,1)-[-.5,-1,0]))}
def standing(m): T=m[0]; return T[1,1]>.45 and -2.2<T[1,3]<1.5
def table(M): F=[feat(m) for m in M if standing(m)]; return {k:np.array([f[k] for f in F]) for k in F[0]}
if __name__=="__main__":
    Z=np.load("out/poses.npz",allow_pickle=True); me=np.load("out/myposes.npz",allow_pickle=True); x=Z["x"].reshape(-1,9,3)
    keep=[i for i,l in enumerate(Z["l"]) if not any(w in l.lower() for w in("idle","walk","cam","griddy","emote","dance"))]
    A,B=table(Z["m"][keep]),table(me["m"]); print(len(next(iter(A.values()))),"pro poses",len(next(iter(B.values()))),"mine"); print("%-48s %20s   %20s"%("","pros 20% 50% 80%","mine 20% 50% 80%"))
    for k in A: a,b=np.percentile(A[k],[20,50,80]),np.percentile(B[k],[20,50,80]); print("%-48s %6.1f %6.1f %6.1f   %6.1f %6.1f %6.1f %s"%(k,*a,*b,"<<<" if not a[0]<=b[1]<=a[2] or abs(b[1]-a[1])>.6*(a[2]-a[0])/2 else ""))
