"""blender -b --factory-startup --python tools/film2.py -- <out folder> <clip id> <turn deg> <hold frames>: 60 fps, then again at half speed"""
import bpy, sys, os, math, json, mathutils
import numpy as np
A=sys.argv[sys.argv.index("--")+1:]
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","..","gold","tools"))
import r6_clips as R
out,cid,turn,hold=A[0],A[1],math.radians(float(A[2])),int(A[3]); os.makedirs(out,exist_ok=True)
clip=R.Clip(next(c for c in json.load(open("out/film_clips.json")) if c["id"]==cid))
s=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
s.render.engine="BLENDER_WORKBENCH"; sh=s.display.shading; sh.light,sh.color_type,sh.show_cavity,sh.show_shadows,sh.show_object_outline="STUDIO","OBJECT",True,True,True
s.world=bpy.data.worlds.new("W"); sh.background_type,sh.background_color="VIEWPORT",(.42,.55,.70); s.view_settings.view_transform="Standard"
TO=np.eye(4); TO[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
COL={"Torso":(.2,.23,.32),"Head":(.96,.8,.62),"Right Arm":(.9,.3,.22),"Left Arm":(.3,.55,.95),"Right Leg":(.62,.18,.16),"Left Leg":(.17,.33,.66)}
def box(sz,c):
    m=bpy.data.meshes.new("b"); co=[(a*sz[0]/2,b*sz[1]/2,d*sz[2]/2) for a in(-1,1) for b in(-1,1) for d in(-1,1)]
    m.from_pydata(co,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); o=bpy.data.objects.new("b",m); o.color=(*c,1); s.collection.objects.link(o); return o
parts={p:box(R.SIZES[p],COL[p]) for p in R.SIZES}
f=box((60,.1,60),(.34,.38,.42)); F=np.eye(4); F[1,3]=-3.05; f.matrix_world=mathutils.Matrix((TO@F).tolist())
for i in range(-8,9): 
    l=box((60,.11,.12),(.28,.32,.36)); F=np.eye(4); F[:3,3]=(0,-3.04,i*4); l.matrix_world=mathutils.Matrix((TO@F).tolist())
    l=box((.12,.11,60),(.28,.32,.36)); F=np.eye(4); F[:3,3]=(i*4,-3.04,0); l.matrix_world=mathutils.Matrix((TO@F).tolist())
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); s.collection.objects.link(cam); e=mathutils.Vector((TO@np.array([.9,1.6,11.5,1]))[:3]); t=mathutils.Vector((TO@np.array([.9,-.1,0,1]))[:3]); cam.location=e; cam.rotation_euler=(t-e).to_track_quat("-Z","Y").to_euler(); cam.data.angle=math.radians(46); s.camera=cam
W=np.eye(4); W[:3,:3]=[[math.cos(turn),0,math.sin(turn)],[0,1,0],[-math.sin(turn),0,math.cos(turn)]]
s.render.resolution_x,s.render.resolution_y=640,560; s.render.image_settings.file_format="JPEG"; s.render.image_settings.quality=92
n=int(clip.length*60); ts=[i for i in range(n+hold)]+[i/2 for i in range(2*n+hold)]
for k,fr in enumerate(ts):
    for p,m in clip.pose(min(fr/60,clip.length)).items(): parts[p].matrix_world=mathutils.Matrix((TO@W@m).tolist())
    s.render.filepath=os.path.abspath(os.path.join(out,"%04d.jpg"%k)); bpy.ops.render.render(write_still=True)
