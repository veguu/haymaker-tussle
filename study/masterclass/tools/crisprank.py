"""Rank sounds by how close they are to the owner's crisp references (King Crimson collection first, then JoJo / JJK).  python tools/crisprank.py <wav ...>"""
import sys,os,glob; sys.path.insert(0,os.path.expanduser("~/.claude/tools/ear")); sys.path.insert(0,"tools"); import ear,crisp,numpy as np
C="out/sfx/study/targets.npz"
def targets():
    if os.path.exists(C): return np.load(C)["q"]
    q=[]
    for r,n,k in(("best",40,2),("jotaro_dio",6,1),("itadori",6,1),("steely_dan",6,1),("jjk_jojo",6,1)):
        x=crisp.load("out/sfx/study/%s.wav"%r)
        for i in crisp.hits(x,n): q+= [ear.hear(x[max(0,i-480):i+40000].mean(1))]*k
    np.savez(C,q=np.array(q)); return np.array(q)
def score(x):
    l=float(np.sort(targets()@ear.hear(x.mean(1)))[-10:].mean()); m=crisp.measure(x,crisp.hits(x,1)[0]); return l,m
if __name__=="__main__":
    R=[]
    for f in [g for a in sys.argv[1:] for g in sorted(glob.glob(a))]: l,m=score(crisp.load(f)); R.append((l,os.path.basename(f)[:-4],m))
    for l,n,m in sorted(R,reverse=True): print("%.2f %-24s %3.0fms air %4.0f top %5.1fk wide %.2f dense %4.1f body %.2f sub %4.0f"%(l,n,*m))
