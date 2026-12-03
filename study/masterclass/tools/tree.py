import os, sys, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
D=__import__("os").path.expanduser(r"~\Downloads")
VFX={"ParticleEmitter","Beam","Trail","MeshPart","SpecialMesh","PointLight","KeyframeSequence","Decal","Highlight","Script","LocalScript","ModuleScript","Part","Sound","Animation"}
SKIP={"CoreGui","Chat","TextChatService","StarterPlayer","StarterGui","SoundService","Teams","Lighting","MaterialService","TestService","LocalizationService"}
names=sys.argv[1:]
for n in names:
    f=os.path.join(D,n)
    r,i=rbx.load(f)
    cnt={}
    def count(x):
        c=collections.Counter()
        if x.cls in VFX: c[x.cls]+=1
        for k in x.children: c+=count(k)
        cnt[x.ref]=c; return c
    print("#####",n)
    def show(x,d):
        c=cnt[x.ref]
        if not (c["ParticleEmitter"] or c["Beam"] or c["KeyframeSequence"] or c["Trail"] or c["ModuleScript"] or c["Script"] or c["LocalScript"] or c["MeshPart"]): return
        if x.cls in("ParticleEmitter","Beam","Trail","Keyframe","Decal","Motor6D","Bone"): return
        print("  "*d+x.cls+":"+str(x.name)[:40]," ".join("%s%d"%(k[:9],v) for k,v in c.items()))
        if d<int(os.environ.get("DEPTH","4")):
            for k in x.children: show(k,d+1)
    for x in r: 
        count(x)
        if x.cls in SKIP: continue
        show(x,0)
