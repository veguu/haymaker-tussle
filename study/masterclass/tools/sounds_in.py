"""Every sound inside the downloads: where it sits, its id, loudness, speed and effects.  python tools/sounds_in.py [folder]"""
import sys,os,glob,collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
D=sys.argv[1] if len(sys.argv)>1 else os.path.expanduser("~/Downloads")
def go(x,path,out):
    if x.cls=="Sound":
        p=x.props; out.append((path,x.name,str(p.get("SoundId") or p.get("AudioContent") or ""),p.get("Volume"),p.get("PlaybackSpeed"),p.get("TimePosition"),[(k.cls,{a:round(b,2) for a,b in k.props.items() if isinstance(b,float)}) for k in x.children]))
    for k in x.children: go(k,path+"/"+str(x.name),out)
for f in sorted(glob.glob(D+"/**/*.rbx[lm]",recursive=True)):
    try: roots=rbx.load(f)[0]
    except Exception as e: print("??",os.path.basename(f),str(e)[:60]); continue
    out=[]
    for r in roots: go(r,"",out)
    if not out: continue
    ids=collections.OrderedDict((o[2],o) for o in out if o[2]); print("==",os.path.relpath(f,D),len(out),"sounds,",len(ids),"different")
    for i,o in ids.items(): print("  ",o[0][-60:],"|",o[1],"|",i[-40:],"vol",o[3],"speed",o[4],o[6] or "")
