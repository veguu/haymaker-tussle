"""A wall of poses in one image.  blender -b --factory-startup --python tools/posewall.py -- out.jpg poses.npz 3,17,40 [view: 34|front|side|back] [columns]
Skin hands and shoes are drawn, so the way an arm points can be seen."""
import bpy,sys,os,math,mathutils,numpy as np
A=sys.argv[sys.argv.index("--")+1:]; Z=np.load(A[1],allow_pickle=True); ids=[int(x) for x in A[2].split(",")]; view=A[3] if len(A)>3 else "34"; cols=int(A[4]) if len(A)>4 else 10
PN=["Torso","Head","Right Arm","Left Arm","Right Leg","Left Leg"]; SZ=dict(zip(PN,[(2,2,1),(1.15,1.15,1.15),(1,2,1),(1,2,1),(1,2,1),(1,2,1)]))
COL={"Torso":(.16,.18,.24),"Head":(.95,.78,.6),"Right Arm":(.75,.16,.12),"Left Arm":(.15,.38,.8),"Right Leg":(.45,.13,.1),"Left Leg":(.12,.25,.5)}
s=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
s.render.engine="BLENDER_WORKBENCH"; sh=s.display.shading; sh.light,sh.color_type,sh.show_cavity,sh.show_shadows="STUDIO","OBJECT",True,True; sh.show_object_outline=True
s.world=bpy.data.worlds.new("W"); sh.background_type,sh.background_color="VIEWPORT",(.82,.86,.9); s.view_settings.view_transform="Standard"
TO=np.eye(4); TO[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
def mesh(sz):
    m=bpy.data.meshes.new("b"); m.from_pydata([(a*sz[0]/2,b*sz[1]/2,d*sz[2]/2) for a in(-1,1) for b in(-1,1) for d in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); return m
def put(m,c,M): o=bpy.data.objects.new("b",m); o.color=(*c,1); s.collection.objects.link(o); o.matrix_world=mathutils.Matrix((TO@M).tolist())
B={k:mesh(v) for k,v in SZ.items()}; HAND=mesh((1.03,.42,1.03)); FACE=mesh((.6,.16,.1)); FLOOR=mesh((7,.06,5))
cols=min(cols,len(ids)); rows=math.ceil(len(ids)/cols); DX,DY=8.2,8.0; a={"side":math.radians(90),"back":0,"34":math.radians(140),"front":math.radians(180),"b34":math.radians(35),"r34":math.radians(220),"rside":math.radians(270),"rb34":math.radians(-35)}.get(view) if not view.lstrip("-").isdigit() else math.radians(int(view))
rot=np.eye(4); rot[:3,:3]=[[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]
for i,k in enumerate(ids):
    x,y=(i%cols)*DX,-(i//cols)*DY; W=np.eye(4); W[:3,3]=(x,y,0); q=Z["m"][k].copy()
    low=min((m@[sx*.5,-1,sz*.5,1])[1] for m in q[4:] for sx in(-1,1) for sz in(-1,1)); air=max(-.6,min(1.2,low+3))
    for m in q: m[1,3]-=low+3-max(0,air)                                                       # very high poses come down to the row
    for p,m in zip(PN,q):
        put(B[p],COL[p],W@rot@m); T=np.eye(4)
        if "Arm" in p or "Leg" in p: T[1,3]=-.82; put(HAND,(.96,.8,.62) if "Arm" in p else (.93,.93,.93),W@rot@m@T)
        if p=="Head": T[:3,3]=(0,.08,-.57); put(FACE,(.05,.05,.05),W@rot@m@T)
    F=np.eye(4); F[:3,3]=(x,y-3.04,0); put(FLOOR,(.6,.7,.58),F)
    t=bpy.data.curves.new("t","FONT"); t.body=str(k); t.size=1.1; to=bpy.data.objects.new("t",t); to.color=(0,0,0,1); s.collection.objects.link(to); to.rotation_euler=(math.radians(90),0,0); to.location=mathutils.Vector((TO@np.array([x-3.6,y+2.9,3.5,1]))[:3])
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(cam); cam.data.type="ORTHO"; w,h=cols*DX,rows*DY; cam.data.ortho_scale=max(w,h); cam.data.clip_end=500
cen=np.array([(cols-1)*DX/2,-(rows-1)*DY/2,0,1]); tl=math.radians(float(A[5]) if len(A)>5 else 10); eye=cen+np.array([0,90*math.sin(tl),90*math.cos(tl),0]); e=mathutils.Vector((TO@eye)[:3]); l=mathutils.Vector((TO@cen)[:3]); cam.location=e; cam.rotation_euler=(l-e).to_track_quat("-Z","Y").to_euler(); s.camera=cam
s.render.resolution_x=1900; s.render.resolution_y=int(1900*h/w); s.render.image_settings.file_format="JPEG"; s.render.filepath=os.path.abspath(A[0]); bpy.ops.render.render(write_still=True)
