"""A standing foot doesn't move: after the curves are made, every foot that nearly stands still is held on one spot and one heading."""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fk
def stands(W,n,slow=.09,least=5):
    """[(first, last)] of the frames where this foot stands"""
    f=np.array([(w[n]@[0,-1,0,1])[:3] for w in W]); v=np.r_[np.linalg.norm(np.diff(f,axis=0),axis=1),0]; v=np.convolve(np.pad(v,2,mode="edge"),np.ones(5)/5,"valid"); lo=np.percentile(f[:,1],20); on=(v<slow)&(f[:,1]<lo+.45); o=[]; i=0
    while i<len(W):
        if not on[i]: i+=1; continue
        j=i
        while j+1<len(W) and on[j+1]: j+=1
        if j-i>=least: o.append((i,j))
        i=j+1
    return o,f
def pin(W,like=None,ease=4):
    """like = the same performance whose standing feet are to be trusted (the original), else this one's own"""
    W=[dict(w) for w in W]; R=fk.R
    for n in("Right Leg","Left Leg"):
        S,f=stands(like or W,n); mine=np.array([(w[n]@[0,-1,0,1])[:3] for w in W]); d=np.zeros((len(W),3)); k=np.zeros(len(W))
        for i,j in S:
            spot=np.median(f[i:j+1],axis=0)
            for t in range(max(0,i-ease),min(len(W),j+ease+1)):
                w=1. if i<=t<=j else 1-((i-t) if t<i else (t-j))/(ease+1); w=w*w*(3-2*w)
                if w>k[t]: k[t]=w; d[t]=(spot-mine[t])*w
        for t in range(len(W)):
            if not k[t]: continue
            m=W[t][n].copy(); top=(m@[0,1,0,1])[:3]; sole=mine[t]+d[t]; up=top+d[t]*.15-sole; up/=np.linalg.norm(up); x=m[:3,0]-up*(up@m[:3,0]); x/=np.linalg.norm(x); m[:3,0],m[:3,1],m[:3,2],m[:3,3]=x,up,np.cross(x,up),sole+up; W[t][n]=m
    return W
def slide(W,like=None):
    """studs a standing foot slips, a frame"""
    s=[]
    for n in("Right Leg","Left Leg"):
        S,_=stands(like or W,n); f=np.array([(w[n]@[0,-1,0,1])[:3] for w in W])
        for i,j in S: s+=list(np.linalg.norm(np.diff(f[i:j+1],axis=0),axis=1))
    return float(np.mean(s)) if s else 0.
