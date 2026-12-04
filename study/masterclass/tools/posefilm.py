"""Only the body, moving, from two sides.  blender -b --factory-startup --python tools/posefilm.py -- frames.npz out_folder [every 2] [views 220,90]"""
import bpy,sys,os,math,mathutils,numpy as np
A=sys.argv[sys.argv.index("--")+1:]; M=np.load(A[0])["m"]; out=A[1]; step=int(A[2]) if len(A)>2 else 2; views=[float(v) for v in (A[3] if len(A)>3 else "220,270").split(",")]
PN=["Torso","Head","Right Arm","Left Arm","Right Leg","Left Leg"]; SZ=dict(zip(PN,[(2,2,1),(1.15,1.15,1.15),(1,2,1),(1,2,1),(1,2,1),(1,2,1)])); COL={"Torso":(.16,.18,.24),"Head":(.95,.78,.6),"Right Arm":(.75,.16,.12),"Left Arm":(.15,.38,.8),"Right Leg":(.45,.13,.1),"Left Leg":(.12,.25,.5)}
s=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
s.render.engine="BLENDER_WORKBENCH"; sh=s.display.shading; sh.light,sh.color_type,sh.show_cavity,sh.show_shadows="STUDIO","OBJECT",True,True; sh.show_object_outline=True; s.world=bpy.data.worlds.new("W"); sh.background_type,sh.background_color="VIEWPORT",(.82,.86,.9); s.view_settings.view_transform="Standard"
TO=np.eye(4); TO[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
def mesh(z): m=bpy.data.meshes.new("b"); m.from_pydata([(a*z[0]/2,b*z[1]/2,d*z[2]/2) for a in(-1,1) for b in(-1,1) for d in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); return m
def obj(m,c): o=bpy.data.objects.new("b",m); o.color=(*c,1); s.collection.objects.link(o); return o
O=[]
for v in views: O.append({p:(obj(mesh(SZ[p]),COL[p]),obj(mesh((1.03,.42,1.03)),(.96,.8,.62) if "Arm" in p else (.93,.93,.93)) if p[-3:] in("Arm","Leg") else (obj(mesh((.6,.16,.1)),(.05,.05,.05)) if p=="Head" else None)) for p in PN})
DX=float(A[4]) if len(A)>4 else 11.
for i,v in enumerate(views): f=obj(mesh((DX-.6,.06,12)),(.6,.7,.58)); T=np.eye(4); T[:3,3]=(i*DX,-3.04,0); f.matrix_world=mathutils.Matrix((TO@T).tolist())
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(cam); cam.data.type="ORTHO"; cam.data.ortho_scale=DX*len(views); cen=np.array([(len(views)-1)*DX/2,-.2,0,1]); tl=math.radians(8); e=mathutils.Vector((TO@(cen+np.array([0,60*math.sin(tl),60*math.cos(tl),0])))[:3]); l=mathutils.Vector((TO@cen)[:3]); cam.location=e; cam.rotation_euler=(l-e).to_track_quat("-Z","Y").to_euler(); s.camera=cam
s.render.resolution_x=1280; s.render.resolution_y=int(1280*8.2/(DX*len(views)))//2*2; s.render.image_settings.file_format="JPEG"; os.makedirs(out,exist_ok=True)
G=[int(v) for v in A[6].split(",")] if len(A)>6 else None                                    # a stand-in for the light: from, fires, gone
if G:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1.); ball=bpy.context.object; bm=ball.data; BALLS=[ball]+[obj(bm,(1,.85,.25)) for _ in views[1:]]; ball.color=(1,.85,.25,1); BEAMS=[obj(mesh((1,1,1)),(1,.9,.45)) for _ in views]
for n,f in enumerate(range(0,len(M),step)):
    for i,v in enumerate(views):
        a=math.radians(v); r=np.eye(4); r[:3,:3]=[[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]; W=np.eye(4); W[0,3]=i*DX; P0=np.eye(4); P0[2,3]=float(A[5]) if len(A)>5 else 0.; r=r@P0
        for p,m in zip(PN,M[f]):
            o,h=O[i][p]if isinstance(O[i][p],tuple) else (O[i][p],None); o.matrix_world=mathutils.Matrix((TO@W@r@m).tolist())
            if h: T=np.eye(4); T[:3,3]=(0,.08,-.57) if p=="Head" else (0,-.82,0); h.matrix_world=mathutils.Matrix((TO@W@r@m@T).tolist())
        if G:
            h=[(M[f][k]@[0,-1.35,0,1])[:3] for k in(2,3)]; c=(h[0]+h[1])/2; c=c+(c-(M[f][0]@[0,0,0,1])[:3])*.12; u=np.clip((f-G[0])/(G[1]-G[0]),0,1); k=.15+.75*u if G[0]<=f<G[1] else 0.; S=np.diag([max(k,1e-4)]*3+[1.]); S[:3,3]=c; BALLS[i].matrix_world=mathutils.Matrix((TO@W@r@S).tolist())
            w=0. if not G[1]+1<=f<=G[2] else 1.5*min(1,(f-G[1])/3)*min(1,(G[2]-f+1)/6); far=(DX/2-.4-abs(c[2])) if abs(v-270)<1 else 3.; far=max(far+c[2]+0.,2.) if False else 3.4; S=np.diag([max(w,1e-4),max(w,1e-4),far,1.]); S[:3,3]=(h[0]+h[1])/2+[0,0,-far/2+.35]; BEAMS[i].matrix_world=mathutils.Matrix((TO@W@r@S).tolist())
    s.render.filepath=os.path.join(os.path.abspath(out),"%04d.jpg"%n); bpy.ops.render.render(write_still=True)
