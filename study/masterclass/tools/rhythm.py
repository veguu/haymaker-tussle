"""Beats of a long clip: every burst of movement, how far, how long, and how still the gap after it is."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flowprint as F, turns as TT
R=F.R
src=json.load(open("out/clips.json"))
for w in sys.argv[1:]:
    for d in src:
        if w in d["id"]:
            c=R.Clip(d); 
            if "Torso" not in c.parts: continue
            sp=F.speeds(c); tp,root,P=TT.tips(c)
            T=F.smooth(F.smooth(sp["Torso"])); E=sum(F.smooth(F.smooth(v)) for v in sp.values())/len(sp)
            print("###",d["id"],len(T),"frames")
            hi=max(2.5,0.12*np.percentile(E,98)); on=E>hi; i=0; last=0
            while i<len(E):
                if on[i]:
                    a=i
                    while i<len(E) and (on[i] or (i+2<len(E) and on[i+2])): i+=1
                    k=a+int(np.argmax(E[a:i])); dr=np.median(E[last:a]) if a>last else 0
                    order=sorted(((a+int(np.argmax(v[a:i])),p) for p,v in sp.items() if v[a:i].max()>3))
                    mv=root[min(i,len(root)-1)]-root[a]
                    print("  gap %3df (drift %.1f) | f%3d-%3d (%2df) peak@%2d%% torso %3.0fdeg hips(%+.1f,%+.1f,%+.1f) top %2.0f/f order:%s"%(a-last,dr,a,i,i-a,100*(k-a)/(i-a),sp["Torso"][a:i].sum(),*mv,sp["Torso"][a:i].max()," ".join("%s%+d"%(p.replace("Right ","R").replace("Left ","L")[:4],t-k) for t,p in order)))
                    last=i
                else: i+=1
            break
