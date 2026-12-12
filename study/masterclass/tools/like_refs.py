"""Sounds in the library that resemble the JoJo / JJK hits, with how crisp each is.  python tools/like_refs.py ["words to lean towards"] [n]"""
import sys,os; sys.path.insert(0,os.path.expanduser("~/.claude/tools/ear")); sys.path.insert(0,"tools"); import ear,crisp,numpy as np
refs=["jotaro_dio","itadori","steely_dan","jjk_jojo","blackflash","maxflash","mahito"]; q=[]
for r in refs:
    x=crisp.load("out/sfx/study/%s.wav"%r)
    for i in crisp.hits(x,6): q.append(ear.hear(x[max(0,i-480):i+48000].mean(1)))
q=np.array(q); L=np.load(os.path.expanduser("~/.claude/tools/ear/library.npz")); s=np.sort(L["v"]@q.T,1)[:,-8:].mean(1)
if len(sys.argv)>1 and sys.argv[1]: s=.5*s+.5*(L["v"]@ear.words(sys.argv[1])[0])
n=int(sys.argv[2]) if len(sys.argv)>2 else 14; seen={}
print(" like | attack  air   top  wide dense  body  sub")
for i in np.argsort(-s):
    f=str(L["f"][i]); b=os.path.basename(f)
    if seen.get(b,0)>=2: continue
    seen[b]=seen.get(b,0)+1; a,e=L["t"][i]; x=crisp.load(f)[int(a*48000):int((e+.3)*48000)]
    if len(x)<9600: continue
    m=crisp.measure(x,crisp.hits(x,1)[0]); print(" %.2f | %3.0fms %4.0f %5.1fk %.2f %4.1f %4.2fs %4.0f  %s %.2f-%.2f"%(s[i],*m,b[:78],a,e)); n-=1
    if n==0: break
