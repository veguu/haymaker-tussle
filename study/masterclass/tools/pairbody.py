"""Two bodies doing the same thing, side by side.  blender -b --factory-startup --python tools/pairbody.py -- a.npz b.npz out_folder [view 215] [width 11] [height of the middle 0]"""
import bpy,sys,os,math,mathutils,numpy as np
A=sys.argv[sys.argv.index("--")+1:]; MS=[np.load(A[0])["m"],np.load(A[1])["m"]]; out=A[2]; v=float(A[3]) if len(A)>3 else 215.; DX=float(A[4]) if len(A)>4 else 11.; MID=float(A[5]) if len(A)>5 else 0.
PN=["Torso","Head","Right Arm","Left Arm","Right Leg","Left Leg"]; SZ=dict(zip(PN,[(2,2,1),(1.15,1.15,1.15),(1,2,1),(1,2,1),(1,2,1),(1,2,1)])); COL={"Torso":(.16,.18,.24),"Head":(.95,.78,.6),"Right Arm":(.75,.16,.12),"Left Arm":(.15,.38,.8),"Right Leg":(.45,.13,.1),"Left Leg":(.12,.25,.5)}
s=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
s.render.engine="BLENDER_WORKBENCH"; sh=s.display.shading; sh.light,sh.color_type,sh.show_cavity,sh.show_shadows="STUDIO","OBJECT",True,True; sh.show_object_outline=True; s.world=bpy.data.worlds.new("W"); sh.background_type,sh.background_color="VIEWPORT",(.82,.86,.9); s.view_settings.view_transform="Standard"
TO=np.eye(4); TO[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
def mesh(z): m=bpy.data.meshes.new("b"); m.from_pydata([(a*z[0]/2,b*z[1]/2,d*z[2]/2) for a in(-1,1) for b in(-1,1) for d in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); return m
def obj(m,c): o=bpy.data.objects.new("b",m); o.color=(*c,1); s.collection.objects.link(o); return o
O=[{p:(obj(mesh(SZ[p]),COL[p]),obj(mesh((1.03,.42,1.03)),(.96,.8,.62) if "Arm" in p else (.93,.93,.93)) if p[-3:] in("Arm","Leg") else (obj(mesh((.6,.16,.1)),(.05,.05,.05)) if p=="Head" else None)) for p in PN} for _ in MS]
for i in(0,1): f=obj(mesh((DX-.5,.06,9)),(.6,.7,.58)); T=np.eye(4); T[:3,3]=(i*DX,-3.04,0); f.matrix_world=mathutils.Matrix((TO@T).tolist())
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(cam); cam.data.type="ORTHO"; cam.data.ortho_scale=DX*2; cam.data.clip_end=400; cen=np.array([DX/2,MID,0,1]); tl=math.radians(8); e=mathutils.Vector((TO@(cen+np.array([0,60*math.sin(tl),60*math.cos(tl),0])))[:3]); l=mathutils.Vector((TO@cen)[:3]); cam.location=e; cam.rotation_euler=(l-e).to_track_quat("-Z","Y").to_euler(); s.camera=cam
s.render.resolution_x=1280; s.render.resolution_y=640; s.render.image_settings.file_format="JPEG"; os.makedirs(out,exist_ok=True); a=math.radians(v); r=np.eye(4); r[:3,:3]=[[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]
for n in range(len(MS[0])):
    for i,M in enumerate(MS):
        W=np.eye(4); W[0,3]=i*DX
        for p,m in zip(PN,M[min(n,len(M)-1)]):
            o,h=O[i][p]; o.matrix_world=mathutils.Matrix((TO@W@r@m).tolist())
            if h: T=np.eye(4); T[:3,3]=(0,.08,-.57) if p=="Head" else (0,-.82,0); h.matrix_world=mathutils.Matrix((TO@W@r@m@T).tolist())
    s.render.filepath=os.path.join(os.path.abspath(out),"%04d.jpg"%n); bpy.ops.render.render(write_still=True)
