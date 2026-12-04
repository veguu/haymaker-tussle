"""Legs from footprints, by the rule measured on pros (planted.py), and a test of it on their own clips.  python tools/steps.py
legs(torsos, prints): prints = {1 (right) or -1 (left): [(first frame it stands, last frame, x, z, heading), ...]}; between two prints the foot is in the air"""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fk
AHEAD=([-1.6,-1.0,-.6,0.,.5,.9,1.4],[0.,0.,.2,.12,.39,.82,1.1]); SM=lambda x:(lambda u:u*u*u*(u*(u*6-15)+10))(np.clip(x,0,1))
def yaw(m): f=-m[:3,2]; return np.arctan2(-f[0],-f[2])
def leg(T,side,foot,head,floor=-3.,lift=0.,knee=0.):
    """one leg: sole at `foot` (x, z), pointing `head`; its top goes to the hip, or ahead of it when the foot is"""
    hip=(T@[side*.5,-1,0,1])[:3]; f=np.array([-np.sin(head),0,-np.cos(head)]); r=np.array([np.cos(head),0,-np.sin(head)]); d=np.array([foot[0],0,foot[1]])-hip*[1,0,1]; a,b=d@f,d@r
    top=np.interp(a,*AHEAD)+knee; lean=np.clip(top-a,.02,1.75); out=np.clip(-b,-.9,.9); up=f*lean+r*out; up=up+np.array([0,np.sqrt(max(4-up@up,.3)),0]); up/=np.linalg.norm(up)
    sole=np.array([foot[0],floor+lift+.45*np.sqrt(max(0,1-up[1]**2)),foot[1]]); x=r-up*(r@up); x/=np.linalg.norm(x); m=np.eye(4); m[:3,0],m[:3,1],m[:3,2],m[:3,3]=x,up,np.cross(x,up),sole+up; return m
def legs(Ts,prints,floor=-3.,share=.5):
    out={}
    for side,n in((1,"Right Leg"),(-1,"Left Leg")):
        P=prints[side]; rows=[]
        for t,T in enumerate(Ts):
            k=max([i for i,p in enumerate(P) if p[0]<=t] or [0]); a=P[k]; turn=lambda p,q:p[4]+share*((yaw(Ts[min(t,p[1])])-yaw(Ts[min(max(p[0],0),len(Ts)-1)])+np.pi)%(2*np.pi)-np.pi)
            if t<=a[1] or k+1>=len(P): rows.append(leg(T,side,(a[2],a[3]),turn(a,t),floor)); continue
            b=P[k+1]; u=(t-a[1])/max(b[0]-a[1],1); s=SM(u); w=np.sin(np.pi*u); far=np.hypot(b[2]-a[2],b[3]-a[3]); h=turn(a,t); dh=(b[4]-h+np.pi)%(2*np.pi)-np.pi; rows.append(leg(T,side,(a[2]+(b[2]-a[2])*s,a[3]+(b[3]-a[3])*s),h+dh*s,floor,lift=w*min(.7,.15+.2*far),knee=.45*w))
        out[n]=rows
    return out
def read(W):
    """the footprints of a finished clip"""
    out={}
    for side,n in((1,"Right Leg"),(-1,"Left Leg")):
        ft=np.array([(w[n]@[0,-1,0,1])[:3] for w in W]); v=np.r_[np.linalg.norm(np.diff(ft[:,[0,2]],axis=0),axis=1),0]; v=np.convolve(np.pad(v,1,mode="edge"),[.25,.5,.25],"valid"); on=v<.075; P=[]; i=0
        while i<len(W):
            if not on[i]: i+=1; continue
            j=i
            while j+1<len(W) and on[j+1]: j+=1
            if j-i>=3: m=(i+j)//2; P.append((i,j,float(np.median(ft[i:j+1,0])),float(np.median(ft[i:j+1,2])),float(yaw(W[i][n]))))
            i=j+1
        out[side]=P or [(0,len(W),ft[0,0],ft[0,2],float(yaw(W[0][n])))]
    return out
if __name__=="__main__":
    import poses as Q; R=[]
    for s,d,c in Q.clips():
        n=int(c.length*60)
        if not 25<n<420: continue
        try: W=[c.pose(i/60) for i in range(n+1)]
        except Exception: continue
        if min(w["Torso"][1,1] for w in W)<.45 or max(abs(w["Torso"][1,3]) for w in W)>1.6: continue
        F=np.median([min((w[a]@[0,-1,0,1])[1] for a in("Right Leg","Left Leg")) for w in W]); G=legs([w["Torso"] for w in W],read(W),floor=min(F,-2.7)); a=[]; mv=0
        for n_ in("Right Leg","Left Leg"):
            x=np.array([np.linalg.norm((G[n_][i]@[0,y,0,1])[:3]-(W[i][n_]@[0,y,0,1])[:3]) for i in range(len(W)) for y in(-1,1)]); a.append(x.mean()); z=np.array([(w[n_]@[0,-1,0,1])[:3] for w in W]); mv+=np.ptp(z,axis=0).max()
        if mv>1.5: R.append((np.mean(a),s,(d.get("name") or d["id"])[:26],n))
    R.sort(key=lambda r:r[0]); e=np.array([r[0] for r in R]); print(len(R),"clips with real steps. Legs rebuilt from chest and footprints are off by %.2f / %.2f / %.2f studs (25/50/75%%)"%tuple(np.percentile(e,[25,50,75]))); print("best",R[:4]); print("worst",R[-6:])
