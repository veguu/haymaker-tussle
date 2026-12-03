"""Author particle layers in the terms learned from the pros."""
import sys, os, struct, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx, rbxw
SNAP=(0,.8,.1,1); POP=(0,.68,.07,1); FAST=(0,.6,.4,.9); SOFT=(.2,.6,.4,1); EVEN=(.25,.25,.75,.75); PLAIN=(.215,.61,.355,1); LATE=(.8,0,.5,1); HOLDTHENDROP=(1,0,1,.2)
def bez(e,t):
    x1,y1,x2,y2=e; lo,hi=0.,1.
    for _ in range(30):
        u=(lo+hi)/2;w=1-u
        if 3*w*w*u*x1+3*w*u*u*x2+u**3<t: lo=u
        else: hi=u
    w=1-u; return 3*w*w*u*y1+3*w*u*u*y2+u**3
TT=[0,.02,.05,.1,.16,.24,.34,.46,.6,.76,.9,1]
def ns(v,env=0):
    """number | (a,b,ease) | [(t,v),...]"""
    if isinstance(v,(int,float)): return [(0,v,env),(1,v,env)]
    if isinstance(v,list): return [(t,x,0 if x==0 else min(env,abs(x))) for t,x in v]
    a,b,e=v; return [(t,a+(b-a)*bez(e,t),min(env,abs(a+(b-a)*bez(e,t)))) for t in TT]
def grow(a,b,half,most):
    """from a to b: halfway at `half` of its life, nine tenths there at `most`. The pace the scores print as [half/most]"""
    d=b-a; return [(0,a),(half,a+d/2),(most,a+.9*d),(1,b)]
def cs(h,times=None):
    h=h if isinstance(h,(list,tuple)) else [h]
    c=[tuple(int(x[i:i+2],16)/255 for i in(0,2,4)) for x in h]
    if len(c)==1: c=c*2
    # hot colours pass quickly, the dark end is long: the pros' keys sit near 0, .25, .6, 1
    pos={2:[0,1],6:[0,.1,.2,.4,.7,1],3:[0,.45,1],4:[0,.22,.6,1],5:[0,.12,.3,.65,1]}[len(c)]
    return [(p,*x) for p,x in zip(times or pos,c)]
ORI={"FC":0,"UP":1,"PAR":2,"PERP":3}; DIR={"Right":0,"Top":1,"Back":2,"Left":3,"Bottom":4,"Front":5}
TEMPLATE=None
def E(parent,name,tex,life,size,col,B=10,LE=0,LI=0,tr=0,rot=0,spin=0,spd=0,drag=0,acc=(0,0,0),ori="PERP",z=0,n=1,delay=0,dur=0,rate=0,sq=0,spread=(0,0),env=0,dir="Top",flip=0,locked=False,ts=1,surf=False,disc=False,times=None,inherit=0.):
    r=lambda v:v if isinstance(v,tuple) else (v,v)
    if spd==0 and ori in("PERP","PAR"): spd=.001   # a flat layer needs a direction to lie across
    x=rbxw.new("ParticleEmitter",name,parent,**TEMPLATE.props)
    lay={0:0,"2":1,"4":2,"8":3}.get(flip if flip==0 else str(flip),4)  # "3x4" = its own grid
    x.props.update(Texture="rbxassetid://%s"%tex,Lifetime=r(life),Size=ns(size,env),Color=cs(col,times),Brightness=float(B),LightEmission=float(LE),LightInfluence=float(LI),Transparency=ns(tr),Rotation=r(rot),RotSpeed=r(spin),Speed=r(spd),Drag=float(drag),Acceleration=tuple(map(float,acc)),Orientation=ORI[ori],ZOffset=float(z),Squash=ns(sq),SpreadAngle=tuple(map(float,spread)),EmissionDirection=DIR[dir],FlipbookLayout=lay,FlipbookMode=1,FlipbookFramerate=(1.,1.),FlipbookStartRandom=False,LockedToPart=locked,TimeScale=float(ts),Enabled=False,Rate=float(rate),VelocityInheritance=float(inherit),ShapeStyle=1 if surf else 0,Shape=3 if disc else 0,ShapeInOut=0,ShapePartial=.5 if disc else 1.,
        AttributesSerialize=rbxw.attrs(EmitCount=n,EmitDelay=delay,EmitDuration=dur))
    for k in("FlipbookSizeX","FlipbookSizeY"):
        if k in x.props: x.props[k]=int(str(flip).split("x")[0 if k[-1]=="X" else 1]) if lay==4 else 1
    x.props["Name"]=name
    return x
def solid(parent,mesh,start,end,a,b,turn=0,move=(0,0,0),life=.3,t=(0.,1.),col="ffffff",mat=288,delay=0,size_ease=SNAP,fade=LATE,axis="y",move_ease=None):
    """a solid piece that opens from size a to size b while it turns. mesh = a MeshPart from an original file to take the shape from"""
    m=rbxw.new("Model","Solid",parent); m.props["AttributesSerialize"]=rbxw.attrs(EffectDuration=(life,life),EmitDelay=delay,Part_Transparency_Start=t[0],Part_Transparency_End=t[1],Part_Size_Curve=rbxw.bez(*size_ease),Part_CFrame_Curve=rbxw.bez(*(move_ease or size_ease)),Part_Transparency_Curve=rbxw.bez(*fade))
    c=tuple(int(col[i:i+2],16)/255 for i in(0,2,4))
    th=math.radians(turn); C,S=math.cos(th),math.sin(th)
    Rm={"y":(C,0,S,0,1,0,-S,0,C),"x":(1,0,0,0,C,-S,0,S,C),"z":(C,-S,0,S,C,0,0,0,1)}[axis]
    for nm,sz in(("Start",a),("End",b)):
        p=rbxw.clone(mesh,m); p.name=nm; p.props["Name"]=nm; p.children=[k for k in p.children if k.cls in("SpecialMesh",)]
        sk="size" if "size" in p.props else "Size"; p.props[sk]=tuple(map(float,sz)); p.props["Color3uint8"]=c; p.props["Material"]=mat; p.props["Transparency"]=1.; p.props["Anchored"]=True
        for k in("CanCollide","CanQuery","CanTouch","CastShadow"): p.props[k]=False
        s=start; 
        if nm=="End":
            R0=start[3:]; mul=lambda A,B:tuple(sum(A[3*i+k]*B[3*k+j] for k in range(3)) for i in range(3) for j in range(3))
            s=tuple(start[i]+sum(R0[3*i+k]*move[k] for k in range(3)) for i in range(3))+mul(R0,Rm)
        p.props["CFrame"]=tuple(map(float,s))
    return m
def part(parent,name,cf,size=(1,1,1),t=1.,tmpl=None):
    p=rbxw.new("Part",name,parent,**tmpl.props); p.props.update(CFrame=tuple(map(float,cf)),Transparency=float(t),Anchored=True,CanCollide=False,CanQuery=False,CanTouch=False,CastShadow=False,Name=name); p.props["size"]=tuple(map(float,size)); p.props.pop("AttributesSerialize",None); p.props["AttributesSerialize"]=b""
    return p
def att(parent,name,cf=(0,0,0)+(1,0,0,0,1,0,0,0,1),tmpl=None):
    a=rbxw.new("Attachment",name,parent,**tmpl.props); a.props.update(CFrame=tuple(map(float,cf)),Name=name,AttributesSerialize=b""); return a
def rx(d): c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); return (1,0,0,0,c,-s,0,s,c)
def ry(d): c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); return (c,0,s,0,1,0,-s,0,c)
def rz(d): c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); return (c,-s,0,s,c,0,0,0,1)
def mul(A,B): return tuple(sum(A[3*i+k]*B[3*k+j] for k in range(3)) for i in range(3) for j in range(3))
def move(root,old,new):
    """carry a whole effect from one frame (12 numbers) to another"""
    Ro,Rn=old[3:],new[3:]; T=tuple(sum(Rn[3*i+k]*Ro[3*j+k] for k in range(3)) for i in range(3) for j in range(3))
    for x in root.walk():
        c=x.props.get("CFrame")
        if c and x.cls not in("Attachment",) and "size" in x.props or (c and x.cls in("Part","MeshPart")):
            d=[c[i]-old[i] for i in range(3)]
            x.props["CFrame"]=tuple(new[i]+sum(T[3*i+k]*d[k] for k in range(3)) for i in range(3))+mul(T,c[3:])

def beam(parent,name,tex,a0,a1,width,life,col,tmpl,B=10,LE=.4,z=0,delay=0,tr=None,ease=(.215,.61,.355,1),texlen=.5,speed=10,fade=1.,face=True,hold=None):
    """a blade of light between two attachments. width = ((start, end) at a0, (start, end) at a1)"""
    b=rbxw.new("Beam",name,parent,**tmpl.props); (w0,e0),(w1,e1)=width
    b.props.update(Name=name,Texture="rbxassetid://%s"%tex,Attachment0=a0.ref,Attachment1=a1.ref,Brightness=float(B),LightEmission=float(LE),LightInfluence=0.,ZOffset=float(z),Color=cs(col),Width0=float(w0),Width1=float(w1),CurveSize0=0.,CurveSize1=0.,TextureLength=float(texlen),TextureSpeed=float(speed),Enabled=False,FaceCamera=face,Transparency=tr or [(0,1,0),(.13,.7,0),(.26,.25,0),(1,0,0)],
        AttributesSerialize=rbxw.attrs(EffectDuration=(life,life),EmitDelay=delay,Width0_Start=w0,Width0_End=e0,Width1_Start=w1,Width1_End=e1,Width0_Curve=rbxw.bez(*ease),Transparency_Scale_Start=1.,Transparency_Scale_End=float(fade),**({"Transparency_Scale_Curve":rbxw.bez(*hold)} if hold else {})))
    return b

def ribbon(parent,name,points,trails,life,width,tmpl,A,P,delay=0,n=1,shape=None):
    """a small piece that flies along a drawn path (4 world points: start, pull out, pull in, end) and leaves trails.
    trails = [(texture, colours, brightness, seconds it lasts)]"""
    at=A(parent,name); at.props["AttributesSerialize"]=rbxw.attrs(Duration=(life,life),EmitDelay=delay,EmitCount=n)
    pts=A(at,"Points")
    for k,p in enumerate(points): A(pts,str(k+1),p)
    q=P(at,"Piece",(0,0,0,1,0,0,0,1,0,0,0,1),(.2,.2,.2)); a0=A(q,"a0",(-width/2,0,0)); a1=A(q,"a1",(width/2,0,0))
    for tex,col,B,last in trails:
        t=rbxw.new("Trail","Trail",q,**tmpl.props)
        t.props.update(Texture="rbxassetid://%s"%tex,Attachment0=a0.ref,Attachment1=a1.ref,Color=cs(col),Brightness=float(B),Lifetime=float(last),Enabled=True,FaceCamera=True,Name="Trail",**({"WidthScale":ns(shape)} if shape else {}))
    return at
def shell(parent,mesh,start,end,tex,col,life=.3,delay=0,t=(0.,1.),size_ease=PLAIN,fade=PLAIN):
    """a solid piece painted by a tinted picture. start/end = (frame, mesh scale). mesh = a Part with a SpecialMesh to take the shape from"""
    m=rbxw.new("Model","Shell",parent); m.props["AttributesSerialize"]=rbxw.attrs(EffectDuration=(life,life),EmitDelay=delay,Part_CFrame_Curve=rbxw.bez(*size_ease),Part_Size_Curve=rbxw.bez(*size_ease))
    for nm,(cf,sc) in(("Start",start),("End",end)):
        p=rbxw.clone(mesh,m); p.name=nm; p.props.update(Name=nm,CFrame=tuple(map(float,cf)),Transparency=1.,Anchored=True,CanCollide=False,CanQuery=False,CanTouch=False,CastShadow=False,AttributesSerialize=b"")
        for k in p.children:
            if k.cls=="SpecialMesh": k.props["Scale"]=tuple(map(float,sc))
            if k.cls=="Decal": k.props.update(Texture="rbxassetid://%s"%tex,Color3=tuple(map(float,col)),Transparency=1.,AttributesSerialize=rbxw.attrs(Transparency_Start=t[0],Transparency_End=t[1],Transparency_Curve=rbxw.bez(*fade)))
    return m

def trail(parent,a0,a1,tex,col,life,tmpl,B=1,LE=0,tr=None,width=None,length=1,mode=0,face=True):
    """a ribbon left behind by something a body carries. mode 0 stretch, 1 wrap, 2 static"""
    t=rbxw.new("Trail","Trail",parent,**tmpl.props)
    t.props.update(Name="Trail",Attachment0=a0.ref,Attachment1=a1.ref,Texture="rbxassetid://%s"%tex,Color=cs(col),Lifetime=float(life),Brightness=float(B),LightEmission=float(LE),Transparency=ns(tr if tr is not None else grow(.2,1,.26,.59)),
        WidthScale=ns(width if width is not None else 1),TextureLength=float(length),TextureMode=mode,FaceCamera=face,Enabled=True,MinLength=.07,LightInfluence=0.); return t
