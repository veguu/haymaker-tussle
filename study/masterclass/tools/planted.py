"""What does a leg do while its foot stands still and the body turns above it?  python tools/planted.py"""
import sys,numpy as np,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,"tools"); import poses as Q,fk
def yaw(m): f=-m[:3,2]; return np.degrees(np.arctan2(-f[0],-f[2]))
rows=[]; tops=[]
for s,d,c in Q.clips():
    n=int(c.length*60)
    if not 20<n<700: continue
    try: W=[c.pose(i/60) for i in range(n+1)]
    except Exception: continue
    for side,sg in(("Right Leg",1),("Left Leg",-1)):
        ft=np.array([(w[side]@[0,-1,0,1])[:3] for w in W]); v=np.linalg.norm(np.diff(ft,axis=0),axis=1); lo=np.percentile(ft[:,1],10); on=(v<.06)&(ft[:-1,1]<lo+.35); i=0
        while i<n:
            if not on[i]: i+=1; continue
            j=i
            while j<n and on[j]: j+=1
            if j-i>=8:
                ty=np.unwrap(np.radians([yaw(w["Torso"]) for w in W[i:j]])); ly=np.unwrap(np.radians([yaw(w[side]) for w in W[i:j]])); dt=np.degrees(ty[-1]-ty[0]); dl=np.degrees(ly[-1]-ly[0])
                if abs(dt)>25 and all(w["Torso"][1,1]>.5 and w[side][1,1]>.5 for w in W[i:j]): rows.append((dt,dl,j-i))
                for w in W[i:j:4]:
                    if w["Torso"][1,1]<.5: continue
                    h=(w["Torso"]@[sg*.5,-1,0,1])[:3]; t=(w[side]@[0,1,0,1])[:3]; f=-w[side][:3,2]*[1,0,1]; f/=max(np.linalg.norm(f),1e-6); r=np.array([-f[2],0,f[0]])*sg; a=ft[i]-h; tops.append(((t-h)@f,(t-h)@r,t[1]-h[1],a@f,a@r,w[side][1,1]))
            i=j+1
rows=np.array(rows); tops=np.array(tops); k=np.abs(rows[:,1])/np.abs(rows[:,0])
print(len(rows),"planted feet with the body turning over 25 degrees. The leg turns with it by: %.0f%% / %.0f%% / %.0f%% (25/50/75)"%tuple(100*np.percentile(k,[25,50,75])))
print("leg top against its hip, in the leg's own directions (studs): ahead %s  outward %s  up %s"%tuple(np.percentile(tops[:,i],[10,50,90]).round(2).tolist() for i in range(3)))
print("foot against the hip: ahead %s outward %s"%tuple(np.percentile(tops[:,i],[10,50,90]).round(2).tolist() for i in(3,4)))
for a,b in((-9,-1),(-1,-.4),(-.4,.2),(.2,.8),(.8,9)):
    m=(tops[:,3]>a)&(tops[:,3]<=b); 
    if m.sum()>20: print("  foot %4.1f to %4.1f ahead of the hip: leg top %.2f ahead, %.2f up, leg %.0f deg off upright (%d)"%(a,b,np.median(tops[m,0]),np.median(tops[m,2]),np.degrees(np.arccos(np.median(tops[m,5]))),m.sum()))
