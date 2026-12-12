"""Which sound fits a moment?  python tools/pick.py "words" ["more words"] [-n 8] [-s seconds at most]
Listens (C:/Users/<you>/.claude/tools/ear) to the pros' own sounds from the downloads (out/sfx/ref), our ElevenLabs takes (out/sfx/b_*, gen_*) and the sound library,
and ranks them by how well they match the words AND how little they match other things. Prints the file and the part of it."""
import sys,os,glob
E=os.path.expanduser("~/.claude/tools/ear"); sys.path.insert(0,E)
import numpy as np, ear
CACHE="out/sfx/heard.npz"
OTHER=["an explosion","a punch","a whoosh","static noise","a person talking","a drum hit","music","an animal","footsteps","a door"]
def mine():
    """our own files, listened to once each"""
    files=sorted(glob.glob("out/sfx/ref/*.wav")+glob.glob("out/sfx/b_*.wav")+glob.glob("out/sfx/gen_*.wav")+glob.glob("out/sfx/pse/*.wav")+[f for k in("kal","glow","breeze","leaf","clap","open","heart","bolt","wave") for f in glob.glob("out/sfx/%s[0-9].wav"%k)])
    old=dict(zip(*[np.load(CACHE)[k] for k in("f","v")])) if os.path.exists(CACHE) else {}
    for f in files:
        if f not in old: old[f]=ear.hear(ear.load(f))
    np.savez(CACHE,f=np.array(files),v=np.array([old[f] for f in files])); return files,np.array([old[f] for f in files])
def rank(phrases,n=8,longest=99.):
    f,v=mine(); L=np.load(E+"/library.npz"); t=np.concatenate([np.array([[0.,0.]]*len(f)),L["t"]]); F=list(f)+list(L["f"]); V=np.concatenate([v,L["v"]])
    q=ear.words(*phrases).mean(0); q/=np.linalg.norm(q); o=ear.words(*OTHER); s=V@q; spare=np.maximum(0,(V@o.T)-(o@q)[None]).max(1); s=s-.25*spare
    return [(s[i],F[i],t[i]) for i in np.argsort(-s) if t[i][1]-t[i][0]<longest][:n]
if __name__=="__main__":
    a=sys.argv[1:]; n=8; m=99.
    if "-n" in a: i=a.index("-n"); n=int(a[i+1]); del a[i:i+2]
    if "-s" in a: i=a.index("-s"); m=float(a[i+1]); del a[i:i+2]
    for s,f,t in rank(a,n,m): print("%.2f %s %s"%(s,"/".join(str(f).replace("\\","/").split("/")[-2:])[-105:],"%.2f-%.2f"%tuple(t) if t[1] else ""))
