# Glossy UI icons for the game UI restyle (design/ui-style-plan.md), made in Blender and rendered with Eevee.
# Style: the owner's icon reference (vault 21 LihFolk UI Design System/Glossy Icon Style - Owner Reference.md):
# one bold tilted shape, thick navy outline (inverted hull), crisp two-tone toon split (Shader to RGB + constant
# ramp), a white highlight band from the specular, light from the top left, transparent background.
#
# Run: blender -b --factory-startup --python design/ui_style/icons/make_icons.py -- <out_dir> [names...]

import math
import sys

import bmesh
import bpy
from mathutils import Euler, Vector

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
OUT = argv[0] if argv else "."
ONLY = set(argv[1:])

NAVY = (0x1C / 255, 0x24 / 255, 0x40 / 255)


def srgb(h):
	h = h.lstrip("#")
	c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
	return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def reset():
	bpy.ops.wm.read_factory_settings(use_empty=True)
	sc = bpy.context.scene
	sc.render.engine = "BLENDER_EEVEE"
	sc.render.resolution_x = 256
	sc.render.resolution_y = 256
	sc.render.film_transparent = True
	sc.view_settings.view_transform = "Standard"
	sc.render.image_settings.file_format = "PNG"
	sc.render.image_settings.color_mode = "RGBA"
	cam_data = bpy.data.cameras.new("cam")
	cam_data.type = "ORTHO"
	cam_data.ortho_scale = 2.9
	cam = bpy.data.objects.new("cam", cam_data)
	cam.location = (0, -10, 0)
	cam.rotation_euler = (math.radians(90), 0, 0)
	sc.collection.objects.link(cam)
	sc.camera = cam
	sun_data = bpy.data.lights.new("sun", "SUN")
	sun_data.energy = 4
	sun_data.use_shadow = False  # the toon split comes from the light's angle; shadows only add grain
	sun = bpy.data.objects.new("sun", sun_data)
	# from the top left, a little in front
	sun.rotation_euler = Euler((math.radians(55), math.radians(-35), math.radians(-25)))
	sc.collection.objects.link(sun)
	world = bpy.data.worlds.new("w")
	world.color = (0, 0, 0)
	sc.world = world
	return sc


def toon(name, lit, shade, hi="#FFFFFF", cut=0.32, hicut=0.86):
	"""Two-tone toon material with a crisp white highlight band."""
	m = bpy.data.materials.new(name)
	m.use_nodes = True
	nt = m.node_tree
	for n in list(nt.nodes):
		nt.nodes.remove(n)
	out = nt.nodes.new("ShaderNodeOutputMaterial")
	diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
	gl = nt.nodes.new("ShaderNodeBsdfGlossy")
	gl.inputs["Roughness"].default_value = 0.18
	add = nt.nodes.new("ShaderNodeAddShader")
	s2r = nt.nodes.new("ShaderNodeShaderToRGB")
	ramp = nt.nodes.new("ShaderNodeValToRGB")
	ramp.color_ramp.interpolation = "CONSTANT"
	e = ramp.color_ramp.elements
	e[0].position = 0.0
	e[0].color = (*srgb(shade), 1)
	e[1].position = cut
	e[1].color = (*srgb(lit), 1)
	h = e.new(hicut)
	h.color = (*srgb(hi), 1)
	emit = nt.nodes.new("ShaderNodeEmission")
	nt.links.new(diff.outputs[0], add.inputs[0])
	nt.links.new(gl.outputs[0], add.inputs[1])
	nt.links.new(add.outputs[0], s2r.inputs[0])
	nt.links.new(s2r.outputs[0], ramp.inputs[0])
	nt.links.new(ramp.outputs[0], emit.inputs[0])
	nt.links.new(emit.outputs[0], out.inputs[0])
	return m


def ink():
	m = bpy.data.materials.get("ink")
	if m:
		return m
	m = bpy.data.materials.new("ink")
	m.use_nodes = True
	nt = m.node_tree
	for n in list(nt.nodes):
		nt.nodes.remove(n)
	out = nt.nodes.new("ShaderNodeOutputMaterial")
	emit = nt.nodes.new("ShaderNodeEmission")
	emit.inputs[0].default_value = (*[c ** 2.2 for c in NAVY], 1)
	nt.links.new(emit.outputs[0], out.inputs[0])
	m.use_backface_culling = True
	return m


def outline(obj, thickness=0.085):
	"""Inverted-hull ink outline: a flipped Solidify shell in the ink material."""
	obj.data.materials.append(ink())
	mod = obj.modifiers.new("outline", "SOLIDIFY")
	mod.thickness = thickness
	mod.offset = 1
	mod.use_flip_normals = True
	mod.material_offset = len(obj.data.materials) - 1
	mod.use_rim = False


def bevel(obj, width=0.05, seg=3):
	mod = obj.modifiers.new("bevel", "BEVEL")
	mod.width = width
	mod.segments = seg
	mod.limit_method = "ANGLE"


def mesh_obj(name, bm, mat):
	me = bpy.data.meshes.new(name)
	bm.to_mesh(me)
	bm.free()
	ob = bpy.data.objects.new(name, me)
	bpy.context.scene.collection.objects.link(ob)
	ob.data.materials.append(mat)
	for p in ob.data.polygons:
		p.use_smooth = True
	return ob


def cylinder(r, depth, segs=48):
	bm = bmesh.new()
	bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=depth)
	return bm


def prism(points, depth):
	"""Extrude a 2D outline (x, z) along Y by depth, centred."""
	bm = bmesh.new()
	vs = [bm.verts.new((x, -depth / 2, z)) for x, z in points]
	f = bm.faces.new(vs)
	r = bmesh.ops.extrude_face_region(bm, geom=[f])
	moved = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
	bmesh.ops.translate(bm, verts=moved, vec=(0, depth, 0))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
	return bm


def star_points(n, r_out, r_in, turn=90):
	pts = []
	for i in range(n * 2):
		a = math.radians(turn + i * 180 / n)
		r = r_out if i % 2 == 0 else r_in
		pts.append((math.cos(a) * r, math.sin(a) * r))
	return pts


def group(objs, tilt_deg, extra=(0, 0, 0)):
	root = bpy.data.objects.new("root", None)
	bpy.context.scene.collection.objects.link(root)
	for o in objs:
		o.parent = root
	root.rotation_euler = Euler(
		(math.radians(extra[0]), math.radians(extra[1]), math.radians(extra[2]))
	)
	root.rotation_euler.y += math.radians(tilt_deg)
	return root


# --------------------------------------------------------------------------- icons


def white():
	m = bpy.data.materials.get("white")
	if m:
		return m
	m = bpy.data.materials.new("white")
	m.use_nodes = True
	nt = m.node_tree
	for n in list(nt.nodes):
		nt.nodes.remove(n)
	out = nt.nodes.new("ShaderNodeOutputMaterial")
	emit = nt.nodes.new("ShaderNodeEmission")
	emit.inputs[0].default_value = (1, 1, 1, 1)
	nt.links.new(emit.outputs[0], out.inputs[0])
	return m


def shine(radius, a_from, a_to, width, y, glint=0.0):
	"""The recipe's specular streak: a white band just inside the outline on the lit edge, starting at the top
	left and tapering to nothing about halfway round, plus an optional round glint where it starts."""
	bm = bmesh.new()
	steps = 24
	inner, outer = [], []
	for i in range(steps + 1):
		t = i / steps
		a = math.radians(a_from + (a_to - a_from) * t)
		w = width * (1 - t) ** 1.2
		outer.append(bm.verts.new((math.cos(a) * radius, y, math.sin(a) * radius)))
		inner.append(bm.verts.new((math.cos(a) * (radius - w), y, math.sin(a) * (radius - w))))
	for i in range(steps):
		bm.faces.new((outer[i], outer[i + 1], inner[i + 1], inner[i]))
	if glint > 0:
		a = math.radians(a_from + 6)
		cx, cz = math.cos(a) * (radius - width * 0.5), math.sin(a) * (radius - width * 0.5)
		ring = [
			bm.verts.new((cx + math.cos(k * math.tau / 16) * glint, y - 0.001, cz + math.sin(k * math.tau / 16) * glint))
			for k in range(16)
		]
		bm.faces.new(ring)
	return mesh_obj("shine", bm, white())


def coin():
	gold = toon("gold", "#FFD23F", "#E09A12", hi="#FFF6CF", hicut=0.8)
	gold_d = toon("gold_d", "#F5B82A", "#C9800E", hi="#FFF1B8", hicut=0.8)
	body = cylinder(1.0, 0.36)
	ob = mesh_obj("coin", body, gold)
	ob.rotation_euler = (math.radians(90), 0, 0)
	bevel(ob, 0.08, 4)
	outline(ob, 0.085)
	# the raised star on the face
	st = mesh_obj("star", prism(star_points(5, 0.56, 0.25), 0.14), gold_d)
	st.location = (0, -0.22, 0)
	bevel(st, 0.04, 3)
	outline(st, 0.045)
	sh = shine(0.86, 150, 70, 0.11, -0.19, glint=0.075)
	group([ob, st, sh], -20, extra=(14, 0, 30))


def glove():
	"""A boxing glove: the kits button and the game's mark."""
	red = toon("red", "#FF5A5F", "#C9313A", hi="#FFE1E1")
	cuff_m = toon("cuff", "#FFF4D6", "#C8CEDD")
	bm = bmesh.new()
	bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=0.78)
	bmesh.ops.scale(bm, vec=(1.0, 0.85, 1.05), verts=bm.verts)
	fist = mesh_obj("fist", bm, red)
	fist.location = (0.05, 0, 0.28)
	outline(fist, 0.08)
	bm = bmesh.new()
	bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.36)
	bmesh.ops.scale(bm, vec=(0.9, 0.8, 1.2), verts=bm.verts)
	thumb = mesh_obj("thumb", bm, red)
	thumb.location = (-0.68, -0.12, 0.05)
	thumb.rotation_euler = (0, math.radians(-30), 0)
	outline(thumb, 0.07)
	cuff = mesh_obj("cuff", cylinder(0.5, 0.55, 40), cuff_m)
	cuff.location = (0.1, 0, -0.62)
	bevel(cuff, 0.08, 3)
	outline(cuff, 0.08)
	group([fist, thumb, cuff], 20)


def gear():
	slate = toon("slate", "#C8D3E6", "#8FA0B8", hi="#FFFFFF")
	pts = []
	teeth = 8
	for i in range(teeth * 4):
		a = math.radians(i * 360 / (teeth * 4))
		r = 0.98 if (i % 4) in (1, 2) else 0.74
		pts.append((math.cos(a) * r, math.sin(a) * r))
	g = mesh_obj("gear", prism(pts, 0.3), slate)
	bevel(g, 0.04, 3)
	outline(g, 0.08)
	hole = mesh_obj("hole", cylinder(0.3, 0.34, 32), ink())
	hole.rotation_euler = (math.radians(90), 0, 0)
	group([g, hole], -15)


def moon():
	"""AFK: a crescent moon."""
	mat = toon("moon", "#BFD7FF", "#64A3FF", hi="#FFFFFF")
	# the disc minus a second disc up and to the right: walk the outer circle where it lies outside the cut
	# (counter-clockwise, round the left), then come back along the cut circle where it lies inside the disc
	cx, cz, rc = 0.42, 0.22, 0.8
	outer = []
	for d in range(0, 360, 2):
		a = math.radians(d)
		p = (math.cos(a), math.sin(a))
		if math.hypot(p[0] - cx, p[1] - cz) > rc:
			outer.append(p)
	inner = []
	for d in range(0, 360, 2):
		a = math.radians(d)
		p = (cx + math.cos(a) * rc, cz + math.sin(a) * rc)
		if math.hypot(*p) < 1:
			inner.append(p)
	clean = outer + list(reversed(inner))
	c = mesh_obj("moon", prism(clean, 0.3), mat)
	bevel(c, 0.04, 3)
	outline(c, 0.08)
	group([c], 0, extra=(0, 0, 0))
	c.parent.rotation_euler.y = math.radians(-25)


def lock():
	steel = toon("steel", "#C8D3E6", "#8FA0B8", hi="#FFFFFF")
	gold = toon("gold2", "#FFD23F", "#E09A12", hi="#FFF6CF")
	bm = bmesh.new()
	bmesh.ops.create_cube(bm, size=1)
	bmesh.ops.scale(bm, vec=(1.5, 0.45, 1.15), verts=bm.verts)
	body = mesh_obj("lockbody", bm, gold)
	body.location = (0, 0, -0.32)
	bevel(body, 0.12, 4)
	outline(body, 0.08)
	bm = bmesh.new()
	bmesh.ops.create_circle(bm, segments=1, radius=0)  # placeholder, replaced below
	bm.free()
	bm = bmesh.new()
	bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=0.01)
	bm.free()
	# the shackle: half a torus
	bpy.ops.mesh.primitive_torus_add(
		major_radius=0.5, minor_radius=0.13, major_segments=48, minor_segments=16
	)
	sh = bpy.context.active_object
	sh.name = "shackle"
	sh.rotation_euler = (math.radians(90), 0, 0)
	sh.location = (0, 0, 0.3)
	sh.data.materials.append(steel)
	bm = bmesh.new()
	bm.from_mesh(sh.data)
	# keep only the top half (local y >= -0.05 before rotation -> world z)
	kill = [v for v in bm.verts if v.co.y < -0.02]
	bmesh.ops.delete(bm, geom=kill, context="VERTS")
	bm.to_mesh(sh.data)
	bm.free()
	for p in sh.data.polygons:
		p.use_smooth = True
	outline(sh, 0.06)
	hole = mesh_obj("keyhole", cylinder(0.14, 0.1, 24), ink())
	hole.rotation_euler = (math.radians(90), 0, 0)
	hole.location = (0, -0.26, -0.25)
	group([body, sh, hole], -12)


def tick():
	green = toon("green", "#5BE39B", "#2EA86B", hi="#E9FFF2")
	pts = [(-0.95, 0.05), (-0.55, 0.45), (-0.25, 0.12), (0.62, 0.95), (1.0, 0.55), (-0.25, -0.75)]
	t = mesh_obj("tick", prism(pts, 0.32), green)
	bevel(t, 0.06, 3)
	outline(t, 0.085)
	group([t], -10)


def rays():
	"""12 soft white rays on transparent, for the slow turning burst behind a featured thing (flat, no outline)."""
	m = bpy.data.materials.new("ray")
	m.use_nodes = True
	nt = m.node_tree
	for n in list(nt.nodes):
		nt.nodes.remove(n)
	out = nt.nodes.new("ShaderNodeOutputMaterial")
	emit = nt.nodes.new("ShaderNodeEmission")
	emit.inputs[0].default_value = (1, 1, 1, 1)
	tr = nt.nodes.new("ShaderNodeBsdfTransparent")
	mix = nt.nodes.new("ShaderNodeMixShader")
	grad = nt.nodes.new("ShaderNodeTexGradient")
	grad.gradient_type = "SPHERICAL"
	tc = nt.nodes.new("ShaderNodeTexCoord")
	mp = nt.nodes.new("ShaderNodeMapping")
	mp.inputs["Scale"].default_value = (0.69, 0.69, 0.69)
	nt.links.new(tc.outputs["Object"], mp.inputs[0])
	nt.links.new(mp.outputs[0], grad.inputs[0])
	nt.links.new(grad.outputs["Fac"], mix.inputs[0])
	nt.links.new(tr.outputs[0], mix.inputs[1])
	nt.links.new(emit.outputs[0], mix.inputs[2])
	nt.links.new(mix.outputs[0], out.inputs[0])
	m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
	n = 12
	bm = bmesh.new()
	for i in range(n):
		a = math.radians(i * 360 / n)
		w = math.radians(360 / n * 0.32)
		c = bm.verts.new((0, 0, 0))
		p1 = bm.verts.new((math.cos(a - w) * 1.45, 0, math.sin(a - w) * 1.45))
		p2 = bm.verts.new((math.cos(a + w) * 1.45, 0, math.sin(a + w) * 1.45))
		bm.faces.new((c, p2, p1))
	mesh_obj("rays", bm, m)
	bpy.context.scene.render.resolution_x = 512
	bpy.context.scene.render.resolution_y = 512


ICONS = {
	"coin": coin,
	"glove": glove,
	"gear": gear,
	"moon": moon,
	"lock": lock,
	"tick": tick,
	"rays": rays,
}

if __name__ == "__main__":
	for name, fn in ICONS.items():
		if ONLY and name not in ONLY:
			continue
		sc = reset()
		fn()
		sc.render.filepath = f"{OUT}/{name}.png"
		bpy.ops.render.render(write_still=True)
		print("RENDERED", name)
