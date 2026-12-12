"""What does a soundtrack sound like to someone who can't see it?  python tools/heard.py <mix name ...>"""
import sys,os; sys.path.insert(0,os.path.expanduser("~/.claude/tools/ear")); import ear,numpy as np
P=["a punch","an explosion","a fire explosion","a whoosh","a slash","a claw slash","thunder","electric zap","a water splash","a laser beam","magic sparkles","energy charging up","liquid splattering","a deep boom","a drum","static noise","rocks falling"]
W=ear.words(*P)
for n in sys.argv[1:]:
    x=ear.load("out/sfx/%s.wav"%n); print("==",n)
    for a,b in ear.events(x,quiet=.03,gap=.06):
        s=W@ear.hear(x[int(a*48000):int(b*48000)]); o=np.argsort(-s)[:3]; print("   %.2f-%.2f s  "%(a,b),", ".join("%s %.2f"%(P[i],s[i]) for i in o))
