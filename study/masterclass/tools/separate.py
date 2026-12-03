"""Which measures really tell pro strikes from ours? AUC 0.5 = no difference, 1 = always."""
import sys,warnings,glob,os; warnings.filterwarnings("ignore"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, flowcheck as K, unbake_all as A, flowprint as F
R=F.R
def vals(cl):
    o=[]
    for c in cl:
        try: v=K.check(c)
        except Exception: v=None
        if v: o.append(v)
    return np.array(o,float)
seen=set(); P=[]
for d in A.sources():
    c=R.Clip(d)
    if c.hash in seen or not c.r6 or c.length<.4 or c.length>3.5: continue
    seen.add(c.hash); P.append(c)
O=[c for f in glob.glob("../../animations/export/*.rbxm") for c in F.fromrbxm(f) if c.r6 and c.length>=.4]
p,o=vals(P),vals(O); print(len(p),len(o))
for i,(n,lo,hi,_) in enumerate(K.RULES):
    a=p[:,i];b=o[:,i];a=a[~np.isnan(a)];b=b[~np.isnan(b)]
    auc=np.mean([(x>b).mean()+.5*(x==b).mean() for x in a])
    print("%-38s pros %s  ours %s  AUC %.2f"%(n,np.percentile(a,[10,25,50,75,90]).round(2),np.percentile(b,[10,25,50,75,90]).round(2),auc))
# combined: total of the speed around the hit (how spread out the strike is)
for nm,X in(("pros",p),("ours",o)):
    s=(X[:,0]+X[:,1]); print(nm,"speed 4 before + 2 after:",np.percentile(s[~np.isnan(s)],[10,25,50,75,90]).round(2))
a=p[:,0]+p[:,1]; b=o[:,0]+o[:,1]; a=a[~np.isnan(a)];b=b[~np.isnan(b)]; print("AUC combined %.2f"%np.mean([(x>b).mean() for x in a]))

for nm,X in(("pros",p),("ours",o)):
    f=np.array([sum(not lo<=x<=hi for (_,lo,hi,_),x in zip(K.RULES,r) if x==x) for r in X]); print(nm,"stiff (3+ misses): %.0f%%"%(100*np.mean(f>=3)),"misses per clip",np.bincount(f,minlength=7))
