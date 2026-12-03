"""One image: many moments of a clip side by side. blender -b --factory-startup --python tools/sheet.py -- out.png clips.json id f0,f1,... [view: side|back|34]"""
import bpy, sys, os, math, mathutils
import numpy as np
A=sys.argv[sys.argv.index("--")+1:]
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","..","gold","tools"))
import r6_clips as R
out,path,cid,frames,view=A[0],A[1],A[2],[int(x) for x in A[3].split(",")],(A[4] if len(A)>4 else "34")
import json
clip=R.Clip(next(c for c in json.load(open(path)) if c["id"]==cid))
s=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
s.render.engine="BLENDER_WORKBENCH"; sh=s.display.shading; sh.light,sh.color_type,sh.show_cavity,sh.show_shadows="STUDIO","OBJECT",True,True; sh.show_object_outline=True
s.world=bpy.data.worlds.new("W"); sh.background_type,sh.background_color="VIEWPORT",(.8,.85,.9); s.view_settings.view_transform="Standard"
TO=np.eye(4); TO[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
COL={"Torso":(.2,.22,.28),"Head":(.93,.76,.6),"Right Arm":(.85,.2,.15),"Left Arm":(.2,.45,.85),"Right Leg":(.45,.12,.1),"Left Leg":(.12,.25,.5)}
def box(sz,c):
    m=bpy.data.meshes.new("b"); co=[(a*sz[0]/2,b*sz[1]/2,d*sz[2]/2) for a in(-1,1) for b in(-1,1) for d in(-1,1)]
    m.from_pydata(co,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o=bpy.data.objects.new("b",m); o.color=(*c,1); s.collection.objects.link(o); return o
cols=8; rows=math.ceil(len(frames)/cols); DX,DY=8.5,8.5
ang={"side":math.radians(90),"back":0,"34":math.radians(50),"front":math.radians(180)}[view]
rot=np.eye(4); rot[:3,:3]=[[math.cos(ang),0,math.sin(ang)],[0,1,0],[-math.sin(ang),0,math.cos(ang)]]
for i,f in enumerate(frames):
    x=(i%cols)*DX; y=-(i//cols)*DY
    W=np.eye(4); W[:3,3]=(x,y,0); c=np.eye(4); c[:3,3]=(0,0,0)
    for p,m in clip.pose(min(f/60,clip.length)).items():
        o=box(R.SIZES[p],COL[p]); o.matrix_world=mathutils.Matrix((TO@W@rot@m).tolist())
    fl=box((7.4,.08,5),(.55,.7,.5)); F=np.eye(4); F[:3,3]=(x,y-3.04,0); fl.matrix_world=mathutils.Matrix((TO@F).tolist())
    t=bpy.data.curves.new("t","FONT"); t.body=str(f); t.size=1; to=bpy.data.objects.new("t",t); to.color=(0,0,0,1); s.collection.objects.link(to); T=np.eye(4); T[:3,3]=(x-3.5,y+3.2,2.5); to.matrix_world=mathutils.Matrix((TO@T).tolist())@mathutils.Matrix.Rotation(0,4,'X'); to.rotation_euler=(math.radians(90),0,0); to.location=mathutils.Vector((TO@np.array([x-3.5,y+3.0,2.5,1]))[:3])
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(cam); cam.data.type="ORTHO"
w=cols*DX; h=rows*DY; cam.data.ortho_scale=max(w,h)
cen=np.array([(cols-1)*DX/2,-(rows-1)*DY/2+.2,0,1]); tilt=math.radians(12)
eye=cen+np.array([0,60*math.sin(tilt),60*math.cos(tilt),0]); e=mathutils.Vector((TO@eye)[:3]); l=mathutils.Vector((TO@cen)[:3]); cam.location=e; cam.rotation_euler=(l-e).to_track_quat("-Z","Y").to_euler(); s.camera=cam
s.render.resolution_x=1900; s.render.resolution_y=int(1900*h/w); s.render.image_settings.file_format="JPEG"; s.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
