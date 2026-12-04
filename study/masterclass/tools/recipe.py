"""What is a strike made of?  python tools/recipe.py   every pro strike lined up on the striking hand's fastest frame, as a right-handed blow toward -z"""
import sys,numpy as np,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,"tools"); import poses as Q,fk
AT=[-18,-12,-8,-5,-3,-1,0,2,4,7,12,18]; S=[]; seen=set(); F=np.diag([-1.,1,1,1])
def mirror(w): return {k.replace("Right","@").replace("Left","Right").replace("@","Left"):F@m@F for k,m in w.items()}
for s,d,c in Q.clips():
    n=int(c.length*60)
    if not 20<n<700 or c.hash in seen: continue
    seen.add(c.hash)
    try: W=[c.pose(i/60) for i in range(n+1)]
    except Exception: continue
    H={k:np.array([(w[k]@[0,-1,0,1])[:3] for w in W]) for k in("Right Arm","Left Arm")}; V={k:np.r_[0,np.linalg.norm(np.diff(h,axis=0),axis=1)] for k,h in H.items()}
    for k,v in V.items():
        o=V["Left Arm" if k[0]=="R" else "Right Arm"]
        for f in range(8,n-6):
            if v[f]<.75 or v[f]>2.6 or v[f]<v[max(0,f-9):f+10].max()-1e-9 or v[f]<o[max(0,f-3):f+4].max(): continue
            if any(W[g]["Torso"][1,1]<.4 for g in range(max(0,f-8),min(n,f+9))): continue
            way=H[k][min(n,f+2)]-H[k][max(0,f-3)]; U=[mirror(w) for w in W] if k[0]=="L" else W
            t=U[min(n,f+3)]["Head"]; a=-t[:3,2]; g=fk.ry(-np.degrees(np.arctan2(-a[0],-a[2]))); row=[]
            for x in AT:
                w=U[int(np.clip(f+x,0,n))]; G=np.eye(4); G[:3,:3]=g; w={p:G@m for p,m in w.items()}; r=fk.read(w); hy=-w["Head"][:3,2]; hx=np.degrees(np.arctan2(-hy[0],-hy[2])); ft=[(w[q]@[0,-1,0,1])[:3] for q in("Right Leg","Left Leg")]
                row.append([r["Torso"][0],r["Torso"][1],r["Torso"][2],hx,*r["Right Arm"][:2],*r["Left Arm"][:2],w["Torso"][1,3]-np.median([u["Torso"][1,3] for u in U]),ft[0][2]-w["Torso"][2,3],ft[1][2]-w["Torso"][2,3],np.linalg.norm(r["Right Arm"][3:]),np.linalg.norm(r["Left Arm"][3:])])
            S.append(row)
S=np.array(S); X0=np.degrees(np.unwrap(np.radians(S[:,:,0]),axis=1)); ok=(np.ptp(X0[:,2:10],axis=1)>45)&(np.ptp(S[:,:,9],axis=1)+np.ptp(S[:,:,10],axis=1)>.25); sg=np.sign(X0[:,8]-X0[:,3]); fwd=ok&(sg>0); back=ok&(sg<0); print("full body",ok.sum(),"of them the chest turns with the hand (a straight or hook)",fwd.sum(),"or against it (a backhand)",back.sum()); S=S[back if len(sys.argv)>1 else fwd]; print(len(S),"strikes from",len(seen),"different clips")
N=["chest turned (+ = right shoulder ahead)","chest leans forward","chest tips right","face turned","STRIKING arm swings forward","STRIKING arm swings out","other arm swings forward","other arm swings out","hips higher/lower","right foot behind(+)","left foot behind(+)","striking arm slid (studs)","other arm slid"]
print("%-40s"%"frames from the hit"+"".join("%7d"%a for a in AT))
for j,n in enumerate(N):
    x=S[:,:,j]
    if j in(4,6): x=np.degrees(np.unwrap(np.radians(x),axis=1)); x=np.where(x.mean(1,keepdims=True)<-60,x+360,x)
    if j==0: x=np.degrees(np.unwrap(np.radians(x),axis=1)); x=x-360*np.round(x[:,6:7]/360)
    print("%-40s"%n+"".join(("%7.0f" if j<8 else "%7.2f")%v for v in np.nanmedian(x,axis=0)))
    if j in(0,1,4,6): print("%-40s"%"      middle half"+"".join("%7s"%("%.0f/%.0f"%tuple(v)) for v in np.nanpercentile(x,[25,75],axis=0).T))
