"""Everything a skill scene needs besides its effects: the two people, a camera on a path with cuts, and the sound mix."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
I=(1.,0,0,0,1.,0,0,0,1.); BACK=(-1.,0,0,0,1.,0,0,0,-1.)
def curve(keys,n):
    """through every key without a stop, never past it (monotone Hermite). Two keys one frame apart are a cut"""
    t=np.array([k[0] for k in keys],float); v=np.array([[*k[1],*k[2],k[3]] for k in keys],float)
    d=np.diff(v,axis=0)/np.diff(t)[:,None]; m=np.zeros_like(v)
    for i in range(1,len(t)-1):
        if t[i]-t[i-1]<=1 or t[i+1]-t[i]<=1: continue                                    # still at a cut
        a,b=d[i-1],d[i]; m[i]=np.where(a*b>0,2*a*b/np.where(a*b>0,a+b,1),0)
    out=[]
    for f in range(n):
        i=min(max(np.searchsorted(t,f,side="right")-1,0),len(t)-2); h=t[i+1]-t[i]; u=min((f-t[i])/h,1.)
        if h<=1: out.append(v[i] if u<1 else v[i+1]); continue
        out.append((2*u**3-3*u**2+1)*v[i]+(u**3-2*u**2+u)*h*m[i]+(-2*u**3+3*u**2)*v[i+1]+(u**3-u**2)*h*m[i+1])
    return np.array(out)
def camera(keys,n,shake=(),sway=.05):
    """keys = (frame, eye, look at, roll). shake = (frame, studs, frames until half gone)"""
    rows=[]
    for i,(ex,ey,ez,lx,ly,lz,roll) in enumerate(curve(keys,n)):
        e=np.array([ex,ey,ez])+np.array([np.sin(i*.037),np.sin(i*.051+1),0])*sway
        l=np.array([lx,ly,lz])
        for f0,size,half in shake:
            if i>=f0: j=np.array([np.sin(i*1.9),np.sin(i*2.7+1),np.sin(i*2.3+2)])*size*.5**((i-f0)/half); e=e+j; l=l+j*.6
        b=e-l; b/=np.linalg.norm(b); r=np.cross([0,1,0],b); r/=np.linalg.norm(r); u=np.cross(b,r)
        a=np.radians(roll); r,u=r*np.cos(a)+u*np.sin(a),u*np.cos(a)-r*np.sin(a)
        rows.append([round(float(v),4) for v in [*e,*np.stack([r,u,b],1).flatten()]])
    return {"CamPart":rows}
def person(S,scene,name,clip,at,facing="away",grey=False):
    """the same fighter as in the other scenes, or a grey dummy. facing away = looks along -z"""
    fx=S.fx; src=S.red.find("Chewy_Good"); home=src.find("HumanoidRootPart").props["CFrame"]
    r=S.body(scene,src,(0,0,0),name); fx.move(r,tuple(home),tuple(at)+(I if facing=="away" else BACK)); r.props["AttributesSerialize"]=S.rbxw.attrs(Clip=clip)
    r.children=[c for c in r.children if c.cls!="Model"]
    for q in r.walk(): q.children=[c for c in q.children if c.cls not in("ParticleEmitter","Beam","Trail")]
    if grey:
        r.children=[c for c in r.children if c.cls not in("Accessory","Shirt","Pants","ShirtGraphic","BodyColors","CharacterMesh")]
        for q in r.walk():
            if q.cls in("Part","MeshPart") and q.props.get("Transparency",0)<.5: q.props["Color3uint8"]=(.8,.815,.84)
    return r
LOOK=lambda *keys: [list(k) if len(k)==3 else [*k,"Linear"] for k in keys]
# ---------------------------------------------------------------- sound
SR=48000
class Mix:
    """one sound per event, each its own kind, quiet in between (the owner, 2026-12-03). Check with cues.py"""
    def __init__(s,seconds): s.x=np.zeros((int(seconds*SR),2))
    @staticmethod
    def load(name):
        w=wave.open("out/sfx/%s.wav"%name); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels()).mean(1)/32768
        return np.interp(np.arange(0,len(x),w.getframerate()/SR),np.arange(len(x)),x)
    @staticmethod
    def band(x,lo=None,hi=None,order=4):
        f=np.fft.rfftfreq(len(x),1/SR)+1e-6; g=np.ones_like(f)
        if lo: g/=1+(lo/f)**order
        if hi: g/=1+(f/hi)**order
        return np.fft.irfft(np.fft.rfft(x)*g,len(x))
    @staticmethod
    def pitch(x,k): return np.interp(np.arange(0,len(x)-1,k),np.arange(len(x)),x)
    @staticmethod
    def tail(x,seconds,gone):
        n=int((seconds+gone)*SR); x=np.pad(x,(0,max(0,n-len(x))))[:n].copy(); k=int(seconds*SR); x[k:]*=np.cos(np.linspace(0,np.pi/2,n-k)); return x
    def put(s,x,frame,db,silent_before=None,start=False):
        """its loudest moment (or its start) lands on that frame of the film, at that level"""
        env=np.sqrt(np.convolve(x**2,np.ones(960)/960,"same")); first=int((env>.05*env.max()).argmax())
        at=int(frame/60*SR)-(first if start else int(env.argmax())); x=x/np.abs(x).max()*10**(db/20)
        if at<0: x,at=x[-at:],0
        x=x[:max(0,len(s.x)-at)].copy()
        if silent_before is not None:
            k=int(silent_before/60*SR)-at
            if k>0: x[:k]=0; x[k:k+720]*=np.linspace(0,1,len(x[k:k+720]))
        s.x[at:at+len(x)]+=x[:,None]
    def save(s,name,gain=1.):
        y=s.x*gain; n=int(.5*SR); y[-n:]*=np.linspace(1,0,n)[:,None]
        with wave.open("out/sfx/%s.wav"%name,"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes())
# ---------------------------------------------------------------- layers taken from a downloaded effect
def layers(S,source,keep=lambda delay,e: True):
    """every particle emitter of an effect with its delay, in order"""
    out=[]
    for e in source.walk():
        if e.cls=="ParticleEmitter":
            a=S.rbx.attrs(e.props.get("AttributesSerialize") or b"") or {}; d=float(a.get("EmitDelay",0) or 0)
            if keep(d,e): out.append((d,a,e))
    return out
def adapt(S,picked,parent,at0=0.,size=1.,speed=1.,life=1.,count=1.,hue=None,z=0.):
    """the artist's own layers, hung on a new place: shifted in time, scaled, recoloured (hue = a function of r,g,b)"""
    n=0
    for d,a,e in picked:
        q=S.rbxw.clone(e,parent); p=q.props; k=lambda v:tuple(x*size for x in v)
        p["Size"]=[(t,v*size,env*size) for t,v,env in p["Size"]]; p["Speed"]=tuple(v*speed*size for v in p["Speed"]); p["Lifetime"]=tuple(v*life for v in p["Lifetime"])
        if "Acceleration" in p: p["Acceleration"]=tuple(v*size for v in p["Acceleration"])
        if hue: p["Color"]=[(t,*hue(r,g,b)) for t,r,g,b in p["Color"]]
        p["ZOffset"]=float(p.get("ZOffset",0))*size+z; p["Enabled"]=False
        p["AttributesSerialize"]=S.rbxw.attrs(EmitCount=max(1,int(round(float(a.get("EmitCount",1) or 0)*count))) if float(a.get("EmitCount",1) or 0)>0 else 0,EmitDelay=max(0.,(d-at0)*life),EmitDuration=float(a.get("EmitDuration",0) or 0)*life); n+=1
    return n
def scale(e,size=1.,speed=1.,life=1.):
    """one emitter bigger, faster or longer"""
    p=e.props; p["Size"]=[(t,v*size,env*size) for t,v,env in p["Size"]]; p["Speed"]=tuple(v*speed*size for v in p["Speed"]); p["Lifetime"]=tuple(v*life for v in p["Lifetime"])
    if "Acceleration" in p: p["Acceleration"]=tuple(v*size for v in p["Acceleration"])
def place(S,parts,parent,old,new,R=I,size=1.,skip=(),life=1.,hue=None,z=0.):
    """whole pieces of a downloaded effect, kept as they stand to each other, at a new place, turned by R and scaled"""
    for src in parts:
        q=S.rbxw.clone(src,parent); c=q.props["CFrame"]; d=[(c[i]-old[i])*size for i in range(3)]
        q.props["CFrame"]=tuple(new[i]+sum(R[3*i+k]*d[k] for k in range(3)) for i in range(3))+S.fx.mul(R,tuple(c[3:]))
        for k in q.walk():
            k.children=[x for x in k.children if x.name not in skip and x.cls not in("Script","LocalScript","WeldConstraint")]
            if k.cls in("Part","MeshPart"): k.props.update(Anchored=True,CanCollide=False,CanQuery=False,CanTouch=False)
            if k.cls=="Attachment" and size!=1: a=k.props["CFrame"]; k.props["CFrame"]=tuple(v*size for v in a[:3])+tuple(a[3:])
            if k.cls=="ParticleEmitter": scale(k,size,1.,life); k.props["Enabled"]=False; k.props["ZOffset"]=float(k.props.get("ZOffset",0))+z
            if k.cls=="ParticleEmitter" and hue: k.props["Color"]=[(t,*hue(r,g,b)) for t,r,g,b in k.props["Color"]]
def take(S,source,names,parent,dur=None,size=1.,life=1.,hue=None,rate=1.,z=0.,count=None):
    """whole attachments of a downloaded effect, with their own places and directions. dur = how long a continuous one runs here"""
    for src in source.children:
        if src.name not in names or src.cls!="Attachment": continue
        q=S.rbxw.clone(src,parent); c=q.props["CFrame"]; q.props["CFrame"]=tuple(v*size for v in c[:3])+tuple(c[3:])
        for k in q.walk():
            if k.cls!="ParticleEmitter": continue
            a=S.rbx.attrs(k.props.get("AttributesSerialize") or b"") or {}; scale(k,size,1.,life); p=k.props; p["Enabled"]=False; p["ZOffset"]=float(p.get("ZOffset",0))+z; p["Rate"]=float(p["Rate"])*rate
            if hue: p["Color"]=[(t,*hue(r,g,b)) for t,r,g,b in p["Color"]]
            d=float(a.get("EmitDuration",0) or 0); n=a.get("EmitCount")
            p["AttributesSerialize"]=S.rbxw.attrs(EmitCount=count if count is not None else int(n) if n else (0 if d else 1),EmitDelay=float(a.get("EmitDelay",0) or 0),EmitDuration=min(d,dur) if dur else d)
def ribbon(S,limb,a,b,tex,col,life,frames,**k):
    """a wave, a blade or a brush stroke drawn by a limb, only between two frames. a and b = its two edges, in the limb's own space"""
    t=S.fx.trail(limb,S.A(limb,"R0",a),S.A(limb,"R1",b),tex,col,life,S.ttrail,**k); t.props["AttributesSerialize"]=S.rbxw.attrs(From=frames[0],To=frames[1]); return t
