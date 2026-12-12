# Contact sheet for the UI pictures: lays the rendered PNGs out as image planes on the menu's blue and renders them
# in Blender (orthographic, Standard view), so they can be judged side by side at their real look.
#
# Run: blender -b --factory-startup --python design/ui_style/icons/make_sheet.py -- <out.png> <cols> <png> [<png> ...]

import math
import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :]
OUT, COLS, FILES = argv[0], int(argv[1]), argv[2:]
CELL = 1.0
GAP = 0.12

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"
rows = math.ceil(len(FILES) / COLS)
w = COLS * (CELL + GAP) + GAP
h = rows * (CELL + GAP + 0.14) + GAP
px = 200
sc.render.resolution_x = int(w / (CELL + GAP) * px)
sc.render.resolution_y = int(h / (CELL + GAP) * px)
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.13, 0.21, 0.55, 1)  # the menu blue, #6688CC
sc.world = world
cam_d = bpy.data.cameras.new("cam")
cam_d.type = "ORTHO"
cam_d.ortho_scale = max(w, h)
cam = bpy.data.objects.new("cam", cam_d)
cam.location = (w / 2, -5, -h / 2)
cam.rotation_euler = (math.radians(90), 0, 0)
sc.collection.objects.link(cam)
sc.camera = cam

for i, path in enumerate(FILES):
	r, c = divmod(i, COLS)
	img = bpy.data.images.load(os.path.abspath(path))
	m = bpy.data.materials.new(os.path.basename(path))
	m.use_nodes = True
	nt = m.node_tree
	for n in list(nt.nodes):
		nt.nodes.remove(n)
	out = nt.nodes.new("ShaderNodeOutputMaterial")
	tex = nt.nodes.new("ShaderNodeTexImage")
	tex.image = img
	emit = nt.nodes.new("ShaderNodeEmission")
	tr = nt.nodes.new("ShaderNodeBsdfTransparent")
	mix = nt.nodes.new("ShaderNodeMixShader")
	nt.links.new(tex.outputs["Color"], emit.inputs[0])
	nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
	nt.links.new(tr.outputs[0], mix.inputs[1])
	nt.links.new(emit.outputs[0], mix.inputs[2])
	nt.links.new(mix.outputs[0], out.inputs[0])
	bpy.ops.mesh.primitive_plane_add(size=CELL)
	p = bpy.context.active_object
	p.rotation_euler = (math.radians(90), 0, 0)
	p.location = (GAP + c * (CELL + GAP) + CELL / 2, 0, -(GAP + r * (CELL + GAP + 0.14) + CELL / 2))
	p.data.materials.append(m)
	# the name under each picture
	bpy.ops.object.text_add(location=(p.location.x, -0.01, p.location.z - CELL / 2 - 0.1))
	t = bpy.context.active_object
	t.rotation_euler = (math.radians(90), 0, 0)
	t.data.body = os.path.splitext(os.path.basename(path))[0]
	t.data.size = 0.09
	t.data.align_x = "CENTER"
	tm = bpy.data.materials.new("txt")
	tm.use_nodes = True
	tm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1)
	tm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1
	t.data.materials.append(tm)

sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("SHEET", OUT)
