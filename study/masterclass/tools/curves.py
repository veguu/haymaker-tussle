"""Decode VFX Forge style bezier curves and describe them as easings."""
import struct, math
DEFAULT=(0.0,1.0,0.215,0.39,0.355,0.0,1.0,0.0,0.0,0.0,0.0,0.0)
def nodes(v):
    b=v if isinstance(v,bytes) else v.encode("utf-8")
    n=len(b)//24
    f=struct.unpack("<%df"%(n*6),b[:n*24])
    return [f[i*6:i*6+6] for i in range(n)]
def is_default(nd):
    f=[a for n in nd for a in n]
    return len(f)==12 and all(abs(a-b)<0.002 for a,b in zip(f,DEFAULT))
def sample(nd,ts):
    """value (1=start 0=end by convention) at times ts"""
    pts=[]
    for a,b in zip(nd,nd[1:]):
        p0,c1,c2,p3=a[0:2],a[2:4],a[4:6],b[0:2]
        for k in range(61):
            u=k/60;w=1-u
            pts.append(tuple(w**3*p0[j]+3*w*w*u*c1[j]+3*w*u*u*c2[j]+u**3*p3[j] for j in(0,1)))
    out=[];i=0
    for t in ts:
        while i+1<len(pts)-1 and pts[i+1][0]<t: i+=1
        a,b=pts[i],pts[i+1]
        d=b[0]-a[0]
        out.append(b[1] if d<1e-9 else a[1]+(b[1]-a[1])*max(0,min(1,(t-a[0])/d)))
    return out
