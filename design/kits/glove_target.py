"""The glove from the TARGET's angle (design/kits/refs/work/target_glove.png), alone, for the side-by-side and the
overlay, plus a palm-side view of how the thumb joins. Check renders only.

  blender.exe -b --factory-startup --python-exit-code 1 --python design/kits/glove_target.py

Writes refs/work/glove_grey.png, glove_red.png (the target's framing, 800 x 920) and glove_palm_grey.png /
glove_palm_red.png. The view: the broad back-of-hand face toward the camera, seen a little from the wrist end and
from the inner side, the arm leaning as in the picture. VIEW holds the numbers found by overlaying.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "refs", "work")
# direction from the glove to the camera (build space), the picture's roll (degrees), ortho scale, centre offset
VIEW = dict(direction=(-0.40, 1.0, 0.05), roll=-13.0, scale=2.62, shift=(-0.01, 0.01))

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "out", "export", "boxer_glove.glb"))
glove = [ob for ob in bpy.data.objects if ob.type == "MESH"][0]
centre = sum((glove.matrix_world @ Vector(c) for c in glove.bound_box), Vector()) / 8
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
shading = scene.display.shading
shading.show_object_outline = False
shading.show_shadows = False
data = bpy.data.cameras.new("Cam")
data.type = "ORTHO"
cam = bpy.data.objects.new("Cam", data)
scene.collection.objects.link(cam)
scene.camera = cam


def shoot(name, direction, roll, scale, shift, grey, size=(800, 920)):
    data.ortho_scale = scale
    way = Vector(direction).normalized()
    cam.location = centre + way * 12
    look = (centre - cam.location).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    cam.matrix_world = Matrix.Translation(cam.location) @ look @ Matrix.Rotation(math.radians(roll), 4, "Z")
    data.shift_x, data.shift_y = shift
    shading.light = "STUDIO" if grey else "FLAT"
    shading.color_type = "SINGLE" if grey else "TEXTURE"
    shading.single_color = (0.62, 0.62, 0.64)
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(WORK, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("SHOT", scene.render.filepath)


for grey in (True, False):
    tag = "grey" if grey else "red"
    shoot("glove_" + tag, VIEW["direction"], VIEW["roll"], VIEW["scale"], VIEW["shift"], grey)
    shoot("glove_palm_" + tag, (-0.75, -0.80, 0.10), 0.0, 3.0, (0, 0), grey, size=(800, 800))
