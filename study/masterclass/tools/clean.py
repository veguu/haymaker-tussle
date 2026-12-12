"""Natural and crisp: ranks every sound by what it IS, then by clarity, against electric and bassy ones.  python tools/clean.py "words" [n] [longest s]"""
import sys,os; sys.path.insert(0,os.path.expanduser("~/.claude/tools/ear")); sys.path.insert(0,"tools"); import ear,crisp,pick,numpy as np
NO=ear.words("electric zap","a synthesizer","a deep bass drop","a laser","static noise","a squelch, wet flesh","a person talking","an animal")
def go(q,n=8,longest=6.):
    f,v=pick.mine(); L=np.load(pick.E+"/library.npz"); F=list(f)+list(L["f"]); t=np.concatenate([np.zeros((len(f),2)),L["t"]]); V=np.concatenate([v,L["v"]]); w=ear.words(*q.split("|")).mean(0); w/=np.linalg.norm(w)
    s=V@w-.45*np.maximum(0,(V@NO.T)-(NO@w)[None]-.05).max(1); out=[]
    for i in np.argsort(-s)[:n*4]:
        if t[i][1]-t[i][0]>longest: continue
        g=str(F[i]); st="out/sfx/st/"+os.path.basename(g); g=st if os.path.exists(st) else g
        x=crisp.load(g); x=x[int(t[i][0]*48000):int(t[i][1]*48000)] if t[i][1] else x
        if len(x)<4800: continue
        m=crisp.measure(x,crisp.hits(x,1)[0]); k=s[i]+.10*np.clip((m[1]+22)/14,0,1)+.06*np.clip(m[2]/12,0,1)-.14*np.clip((m[6]+9)/8,0,1)+.03*(m[3]>.05); out.append((k,s[i],os.path.basename(g)[:70],t[i],m))
    for k,a,b,c,m in sorted(out,key=lambda o:-o[0])[:n]: print("  %.2f is %.2f | air %3.0f top %4.1fk wide %.2f bass %3.0f | %s %s"%(k,a,m[1],m[2],m[3],m[6],b,"%.2f-%.2f"%tuple(c) if c[1] else ""))
if __name__=="__main__":
    a=sys.argv[1:]
    for q in a: print("##",q); go(q,6)
