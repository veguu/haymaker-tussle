import os, sys, glob, json, collections, math, colorsys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx, curves
D=__import__("os").path.expanduser(r"~\Downloads")
FILES=["clorinde skill remake.rbxm","flame spell os.rbxm","water wheel os.rbxm","WindAndSmokeOS.rbxm","JaxelosCosmoOS.rbxl","SlashboomOSjax.rbxl","JaxelosOSExplosionn.rbxm","InkSwingOSByMarcid.rbxl","ArtemisArrowRainVFXOSByMarcid.rbxl","DoubleFireSlashVFXOSBy@Marcid.rbxl","day1.rbxl","day2.rbxm","day3.rbxm","day4.rbxm","slash blue.rbxl","fancyslash.rbxl","redcube.rbxl","VFX Water.rbxl","excall.rbxm","DBZ FX.rbxm","Kurukuru.rbxm","lightningblasts.rbxm","m1 and dash.rbxm","MEshFlipOpenSource.rbxm","SlashesThingieLol.rbxm","Roblox_TSBG_Combat.rbxl"]
TS=np.linspace(0,1,21)
def samp(s):
    return np.interp(TS,[k[0] for k in s],[k[1] for k in s])
L=[]; seen=set()
for f in FILES:
    r,i=rbx.load(os.path.join(D,f))
    for x in i.values():
        if x.cls!="ParticleEmitter": continue
        p=x.props; sz=samp(p["Size"]); tr=samp(p["Transparency"]); sq=samp(p.get("Squash",[(0,0,0),(1,0,0)]))
        key=(x.name,str(p.get("TextureContent") or p.get("Texture")),tuple(sz.round(2)),tuple(tr.round(2)),p["Lifetime"],tuple(map(tuple,p["Color"])),p["Speed"])
        if key in seen: continue
        seen.add(key)
        L.append(dict(f=f,g=x.parent.path(),n=str(x.name),life=p["Lifetime"],sz=sz,tr=tr,sq=sq,spd=p["Speed"],drag=p["Drag"],acc=p["Acceleration"],rot=p["Rotation"],rs=p["RotSpeed"],ori=p["Orientation"],B=p["Brightness"],LE=p["LightEmission"],LI=p["LightInfluence"],z=p["ZOffset"],col=p["Color"],flip=p.get("FlipbookLayout",0),cnt=x.attrs.get("EmitCount"),delay=x.attrs.get("EmitDelay",0) or 0,dur=x.attrs.get("EmitDuration",0) or 0,ts=p.get("TimeScale",1),cv={k:curves.nodes(v) for k,v in x.attrs.items() if k.endswith("_Curve")}))
print("layers",len(L),"files",len(FILES))
# 1 size-over-life shapes
def shape(v):
    m=np.abs(v).max()
    if m<1e-3: return "none"
    a,b,c=v[0],v.max(),v[-1]; i=int(v.argmax())/20
    if v.max()-v.min()<0.05*m: return "constant"
    if a<0.35*b and c>0.85*b: return "grow"
    if a<0.35*b and c<0.35*b: return "pop (grow then shrink)"
    if c<0.35*b and a>0.8*b: return "shrink"
    if a>=0.35*b and c>0.85*b: return "grow from big"
    return "other"
C=collections.Counter(shape(l["sz"]) for l in L); print("size shapes",{k:"%d%%"%(100*v/len(L)) for k,v in C.most_common()})
g=[l for l in L if shape(l["sz"])in("grow","grow from big")]
def t_at(v,fr):
    u=(v-v[0])/(v.max()-v[0]); return float(np.interp(fr,np.maximum.accumulate(u)+np.arange(21)*1e-6,TS))
t5=np.array([t_at(l["sz"],.5) for l in g]); t9=np.array([t_at(l["sz"],.9) for l in g])
print("growing layers: reach 50%% size at life",np.percentile(t5,[10,25,50,75,90]).round(2),"90%% at",np.percentile(t9,[10,25,50,75,90]).round(2))
for nm,rg in (("snap (<=5%)",(0,.05)),("fast (5-15%)",(.05,.15)),("medium (15-35%)",(.15,.35)),("slow/linear (35%+)",(.35,2))):
    m=(t5>rg[0])&(t5<=rg[1]) if rg[0] else (t5<=rg[1]); gg=[l for l,k in zip(g,m) if k]
    if gg: print("  ",nm,"%d%%"%(100*len(gg)/len(g)),"life med %.2f"%np.median([l["life"][1] for l in gg]),"speed>0 %d%%"%(100*np.mean([l["spd"][1]>1 for l in gg])),"common names",collections.Counter("".join(c for c in l["n"] if not c.isdigit()).strip().lower() for l in gg).most_common(7))
# exact bezier handles
for key in("Size_Curve","Squash_Curve","Transparency_Curve"):
    c=collections.Counter(); 
    for l in L:
        if key in l["cv"] and len(l["cv"][key])==2:
            a=l["cv"][key][0]; c[tuple(round(v,1) for v in (a[2],1-a[3],a[4],1-a[5]))]+=1
    print(key,"cubic-bezier (x1,y1,x2,y2):",c.most_common(8))
# transparency
T=collections.Counter()
for l in L:
    v=l["tr"]; 
    if v.max()-v.min()<0.02: T["no fade, opaque" if v[0]<0.1 else "no fade, see-through"]+=1
    elif v[0]>0.8 and v.min()<0.9*v[0] : T["fade in + out"]+=1
    else:
        h=float(np.interp(v[0]+.5*(v[-1]-v[0]),np.maximum.accumulate(v)+np.arange(21)*1e-6,TS)); T["fade out early (<30%)" if h<.3 else "fade out mid" if h<.6 else "fade out late (60%+)"]+=1
print("fade",{k:"%d%%"%(100*v/len(L)) for k,v in T.most_common()})
# 2 chassis: layers in one group sharing identical motion
ch=[]; big=[]
gr=collections.defaultdict(list)
for l in L: gr[l["g"]].append(l)
for k,v in gr.items():
    if len(v)<4: continue
    m=collections.Counter((l["life"],l["spd"],round(l["drag"],1),tuple((l["sz"]/max(1e-3,np.abs(l["sz"]).max())).round(1)),l["ori"]) for l in v)
    ch.append(m.most_common(1)[0][1]/len(v)); big.append((len(v),len(m)))
print("groups",len(ch),"largest shared-motion share of a group (median,75,90)",np.percentile(ch,[50,75,90]).round(2),"| layers vs distinct motions",np.median([b[0] for b in big]),np.median([b[1] for b in big]))
# 3 colour over life
hs=[];dv=[];multi=0;start_l=[];end_l=[]
for l in L:
    c=l["col"]; a,b=c[0][1:],c[-1][1:]
    if len(set((round(k[1],2),round(k[2],2),round(k[3],2)) for k in c))>1:
        multi+=1; ha,sa,va=colorsys.rgb_to_hsv(*[max(0,min(1,q)) for q in a]); hb,sb,vb=colorsys.rgb_to_hsv(*[max(0,min(1,q)) for q in b])
        start_l.append(va);end_l.append(vb)
        if sa>.15 and sb>.15: d=abs(ha-hb); hs.append(360*min(d,1-d))
print("colour changes over life %d%%"%(100*multi/len(L)),"brightness start",np.median(start_l).round(2),"end",np.percentile(end_l,[25,50,75]).round(2),"hue shift deg",np.percentile(hs,[25,50,75]).round(0))
# 4 rotation, spin, z
print("random start angle %d%%"%(100*np.mean([l["rot"][1]-l["rot"][0]>100 for l in L])),"spinning %d%%"%(100*np.mean([max(map(abs,l["rs"]))>1 for l in L])),"spin speeds",np.percentile([max(map(abs,l["rs"])) for l in L if max(map(abs,l["rs"]))>1],[25,50,75]))
print("Brightness",np.percentile([l["B"] for l in L],[10,25,50,75,90]),"LE",collections.Counter("neg" if l["LE"]<0 else "0" if l["LE"]==0 else "1+" if l["LE"]>=1 else "0-1" for l in L))
print("moving layers: speed max",np.percentile([l["spd"][1] for l in L if l["spd"][1]>1],[25,50,75]),"drag",np.percentile([l["drag"] for l in L if l["spd"][1]>1],[25,50,75]),"travel studs=spd/drag*(1-e^-drag*life*ln2..)",np.percentile([l["spd"][1]/(l["drag"]*math.log(2))*(1-2**(-l["drag"]*l["life"][1])) for l in L if l["spd"][1]>1 and l["drag"]>0],[25,50,75]).round(1))
sq=[l for l in L if np.ptp(l["sq"])>0.1]; print("animated squash %d%%"%(100*len(sq)/len(L)),"start",np.percentile([l["sq"][0] for l in sq],[25,50,75]).round(1),"end",np.percentile([l["sq"][-1] for l in sq],[25,50,75]).round(1))
import pickle; pickle.dump(L,open("out/layers.pkl","wb"))
