"""Listen through a recording: every sound in it, when, how long, what it sounds like and how crisp.  python tools/listen.py <wav> [from] [to]"""
import sys,os; sys.path.insert(0,os.path.expanduser("~/.claude/tools/ear")); sys.path.insert(0,"tools"); import ear,crisp,numpy as np
P=["a punch","an explosion","a whoosh","a slash","a laser","magic shimmer","a time stop, reversed whoosh","a clock ticking","glass shattering","electric zap","a deep bass drop","a metal clang","a man shouting","a person talking","music","a high pitched ringing","a robotic synth sound","a vacuum suction","gunshot","thunder","bubbles","a click"]
W=ear.words(*P); x=crisp.load(sys.argv[1]); a0=float(sys.argv[2]) if len(sys.argv)>2 else 0; b0=float(sys.argv[3]) if len(sys.argv)>3 else len(x)/48000; m=x[int(a0*48000):int(b0*48000)]
for a,b in ear.events(m.mean(1),quiet=.04,gap=.12,least=.1,most=6):
    y=m[int(a*48000):int(b*48000)]; s=W@ear.hear(y.mean(1)); o=np.argsort(-s)[:3]; q=crisp.measure(y,crisp.hits(y,1)[0]) if len(y)>9600 else [0]*7
    print("%6.2f %4.1fs | %3.0fms air %3.0f top %4.1fk wide %.2f sub %3.0f | %s"%(a0+a,b-a,q[0],q[1],q[2],q[3],q[6],", ".join("%s %.2f"%(P[i],s[i]) for i in o)))
