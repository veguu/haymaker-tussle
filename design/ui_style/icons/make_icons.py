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


def coin_parts(star=True, shine_on=True, ot=0.085):
	"""The round-1 gold coin, face toward the camera (-Y), radius 1. Round 2 reuses it for the coin packs."""
	gold = toon("gold", "#FFD23F", "#E09A12", hi="#FFF6CF", hicut=0.8)
	gold_d = toon("gold_d", "#F5B82A", "#C9800E", hi="#FFF1B8", hicut=0.8)
	body = cylinder(1.0, 0.36)
	ob = mesh_obj("coin", body, gold)
	ob.rotation_euler = (math.radians(90), 0, 0)
	bevel(ob, 0.08, 4)
	outline(ob, ot)
	parts = [ob]
	if star:
		# the raised star on the face
		st = mesh_obj("star", prism(star_points(5, 0.56, 0.25), 0.14), gold_d)
		st.location = (0, -0.22, 0)
		bevel(st, 0.04, 3)
		outline(st, ot * 0.53)
		parts.append(st)
	if shine_on:
		parts.append(shine(0.86, 150, 70, 0.11, -0.19, glint=0.075))
	return parts


def coin():
	group(coin_parts(), -20, extra=(14, 0, 30))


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


# --------------------------------------------------------------------------- round 2 (design/ui-style-plan-round2.md)
# Side buttons (section 2), kit emblems (section 4) and coin-pack pictures (section 7), in the same recipe. Each is
# framed by fit(): the whole picture is scaled to a common size (outlines kept at the same width) and the camera
# is fitted to it, so every picture fills its frame the same way.


def empty(name, objs=(), loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
	e = bpy.data.objects.new(name, None)
	bpy.context.scene.collection.objects.link(e)
	for o in objs:
		o.parent = e
	e.location = loc
	e.rotation_euler = Euler([math.radians(a) for a in rot])
	e.scale = (s, s, s)
	return e


def coin_at(loc, rot, s, star=True, shine_on=True):
	"""A round-1 coin at scale s, its outline kept as wide as the rest of the picture's."""
	return empty("coinroot", coin_parts(star, shine_on, 0.075 / s), loc, rot, s)


def flat_coin(loc, s, tilt=(0, 0), star=False):
	return coin_at(loc, (-90 + tilt[0], tilt[1], 0), s, star=star, shine_on=star)


def rbox(name, size, mat, loc=(0, 0, 0), bev=0.08, seg=4, ot=0.075, rot=(0, 0, 0)):
	bm = bmesh.new()
	bmesh.ops.create_cube(bm, size=1)
	bmesh.ops.scale(bm, vec=size, verts=bm.verts)
	ob = mesh_obj(name, bm, mat)
	ob.location = loc
	ob.rotation_euler = Euler([math.radians(a) for a in rot])
	bevel(ob, bev, seg)
	if ot:
		outline(ob, ot)
	return ob


def sphere(name, r, mat, loc=(0, 0, 0), sc=(1, 1, 1), ot=0.075):
	bm = bmesh.new()
	bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=r)
	bmesh.ops.scale(bm, vec=sc, verts=bm.verts)
	ob = mesh_obj(name, bm, mat)
	ob.location = loc
	if ot:
		outline(ob, ot)
	return ob


def slab(name, pts, depth, mat, y=0.0, bev=0.05, ot=0.075, smooth=True):
	"""A 2D outline (x, z) given thickness, standing in the picture plane at depth y."""
	ob = mesh_obj(name, prism(pts, depth), mat)
	ob.location = (0, y, 0)
	if bev:
		bevel(ob, bev, 3)
	if ot:
		outline(ob, ot)
	return ob


def smooth_closed(pts, sub=8):
	"""Catmull-Rom through a closed list of 2D points: soft cartoon curves from a few hand-placed points."""
	out = []
	n = len(pts)
	for i in range(n):
		p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
		for k in range(sub):
			t = k / sub
			t2, t3 = t * t, t * t * t
			out.append(
				tuple(
					0.5
					* (
						2 * p1[j]
						+ (-p0[j] + p2[j]) * t
						+ (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
						+ (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3
					)
					for j in (0, 1)
				)
			)
	return out


def xform2(pts, s=1.0, dx=0.0, dz=0.0, rot=0.0):
	c, si = math.cos(math.radians(rot)), math.sin(math.radians(rot))
	return [((x * c - z * si) * s + dx, (x * si + z * c) * s + dz) for x, z in pts]


def tube(name, path, radius, mat, k=20, flat=1.0, up=(0, 1, 0), ot=0.06):
	"""A swept tube along a 3D path; radius(t) for t in 0..1 tapers it (claws, horns, fuse, gusts). flat < 1 squashes
	the section along the binormal, for blades."""
	bm = bmesh.new()
	n = len(path)
	upv = Vector(up)
	rings = []
	for i, p in enumerate(path):
		p = Vector(p)
		T = (Vector(path[min(i + 1, n - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
		N = T.cross(upv)
		if N.length < 1e-6:
			N = T.orthogonal()
		N.normalize()
		B = T.cross(N)
		r = radius(i / (n - 1))
		rings.append(
			[
				bm.verts.new(p + N * math.cos(a) * r + B * math.sin(a) * r * flat)
				for a in (j * math.tau / k for j in range(k))
			]
		)
	for i in range(n - 1):
		for j in range(k):
			bm.faces.new((rings[i][j], rings[i][(j + 1) % k], rings[i + 1][(j + 1) % k], rings[i + 1][j]))
	for ring, p, rev in ((rings[0], path[0], True), (rings[-1], path[-1], False)):
		c = bm.verts.new(p)
		for j in range(k):
			a, b = ring[j], ring[(j + 1) % k]
			bm.faces.new((c, b, a) if rev else (c, a, b))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
	ob = mesh_obj(name, bm, mat)
	if ot:
		outline(ob, ot)
	return ob


def lathe(name, profile, mat, segs=48, ot=0.075):
	"""Revolve a (r, z) profile, bottom to top, round Z; a point with r = 0 becomes a pole."""
	bm = bmesh.new()
	rows = []
	for r, z in profile:
		if r < 1e-6:
			rows.append([bm.verts.new((0, 0, z))])
		else:
			rows.append(
				[bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)) for a in (j * math.tau / segs for j in range(segs))]
			)
	for a, b in zip(rows, rows[1:]):
		for j in range(segs):
			if len(a) == 1:
				bm.faces.new((a[0], b[(j + 1) % segs], b[j]))
			elif len(b) == 1:
				bm.faces.new((a[j], a[(j + 1) % segs], b[0]))
			else:
				bm.faces.new((a[j], a[(j + 1) % segs], b[(j + 1) % segs], b[j]))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
	ob = mesh_obj(name, bm, mat)
	if ot:
		outline(ob, ot)
	return ob


def ink_flat():
	"""The outline navy without back-face culling, for flat strips (cracks, planks, brows)."""
	m = bpy.data.materials.get("ink_flat")
	if m:
		return m
	m = ink().copy()
	m.name = "ink_flat"
	m.use_backface_culling = False
	return m


def ribbon(name, pts, width, mat, plane="front", at=0.0, taper=(1.0, 1.0)):
	"""A flat strip along a 2D polyline: cracks (ink) and straight shine streaks (white). plane 'front' lays (x, z) at
	depth y = at; 'top' lays (x, y) at height z = at."""
	bm = bmesh.new()
	n = len(pts)
	left, right = [], []
	for i, (u, v) in enumerate(pts):
		a = pts[min(i + 1, n - 1)]
		b = pts[max(i - 1, 0)]
		tx, tv = a[0] - b[0], a[1] - b[1]
		ln = math.hypot(tx, tv) or 1
		nx, nv = -tv / ln, tx / ln
		t = i / (n - 1)
		w = width * (taper[0] + (taper[1] - taper[0]) * t) / 2
		for side, sgn in ((left, 1), (right, -1)):
			pu, pv = u + nx * w * sgn, v + nv * w * sgn
			co = (pu, at, pv) if plane == "front" else (pu, pv, at)
			side.append(bm.verts.new(co))
	for i in range(n - 1):
		bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))
	return mesh_obj(name, bm, mat)


def fit(fill, size=2.2):
	"""Scale the whole picture to a common size, keep every outline at its designed width, and fit the camera."""
	sc = bpy.context.scene
	root = bpy.data.objects.new("fit", None)
	sc.collection.objects.link(root)
	for o in list(sc.objects):
		if o is not root and o.parent is None and o.type in ("MESH", "EMPTY"):
			o.parent = root

	def bounds():
		bpy.context.view_layer.update()
		dg = bpy.context.evaluated_depsgraph_get()
		xs, zs = [], []
		for o in sc.objects:
			if o.type != "MESH":
				continue
			oe = o.evaluated_get(dg)
			me = oe.to_mesh()
			for v in me.vertices:
				w = oe.matrix_world @ v.co
				xs.append(w.x)
				zs.append(w.z)
			oe.to_mesh_clear()
		return min(xs), max(xs), min(zs), max(zs)

	x0, x1, z0, z1 = bounds()
	s = size / max(x1 - x0, z1 - z0)
	root.scale = (s, s, s)
	for o in sc.objects:
		for m in getattr(o, "modifiers", []):
			if m.type == "SOLIDIFY":
				m.thickness /= s
	x0, x1, z0, z1 = bounds()
	cam = sc.camera
	cam.location.x = (x0 + x1) / 2
	cam.location.z = (z0 + z1) / 2
	cam.data.ortho_scale = max(x1 - x0, z1 - z0) / fill


# palettes shared by several pictures
def cream():
	return toon("cream", "#FFF4D6", "#C8CEDD")


def red():
	return toon("red", "#FF5A5F", "#C9313A", hi="#FFE1E1")


def fire_mats():
	return toon("flame", "#FFA23C", "#E8552A", hi="#FFE7B0"), toon("core", "#FFEA7A", "#FFB43A", hi="#FFFFFF")


# ---- side buttons


def strip_shop():
	"""A market stall: a scalloped red and cream striped awning on two posts over a counter, a coin on the counter."""
	r, c = red(), cream()
	awn = bmesh.new()
	stripes = 5
	w = 2.3 / stripes
	for i in range(stripes):
		x0 = -1.15 + i * w
		pts = [(x0, 0.0), (x0, 0.55), (x0 + w, 0.55), (x0 + w, 0.0)]
		# the scallop: half a circle hanging under the stripe
		for k in range(1, 12):
			a = math.radians(k * 180 / 12)
			pts.append((x0 + w / 2 + math.cos(a) * w / 2, -math.sin(a) * w / 2))
		tmp = prism(pts, 0.22)
		me = bpy.data.meshes.new("t")
		tmp.to_mesh(me)
		tmp.free()
		for p in me.polygons:
			p.material_index = i % 2
		awn.from_mesh(me)
		bpy.data.meshes.remove(me)
	aw = mesh_obj("awning", awn, r)
	aw.data.materials.append(c)
	aw.location = (0, 0, 0.55)
	aw.rotation_euler = (math.radians(-28), 0, 0)
	bevel(aw, 0.035, 2)
	aw.data.materials.append(ink())  # outline materials sit after red and cream
	mod = aw.modifiers.new("outline", "SOLIDIFY")
	mod.thickness = 0.075
	mod.offset = 1
	mod.use_flip_normals = True
	mod.material_offset = 2
	mod.use_rim = False
	aw.data.materials.append(ink())
	posts = [
		tube("post", [(x, 0.12, -0.2), (x, 0.12, 0.62)], lambda t: 0.07, c, k=16, up=(1, 0, 0)) for x in (-0.95, 0.95)
	]
	top = rbox("countertop", (2.35, 0.9, 0.16), r, (0, -0.05, -0.24), bev=0.05)
	body = rbox("counter", (2.1, 0.7, 0.7), c, (0, 0.02, -0.66), bev=0.06)
	# two planks on the counter front
	planks = [
		ribbon("plank", [(-0.95, z), (0.95, z)], 0.035, ink_flat(), "front", -0.34) for z in (-0.55, -0.78)
	]
	cn = coin_at((0.38, -0.35, 0.16), (0, 0, 18), 0.38)
	group([aw, top, body, cn, *posts, *planks], -6, extra=(10, 0, -16))


def strip_quests():
	"""A cream scroll, open between two rolls, a big green tick on the sheet and a green ribbon tied round the
	bottom roll."""
	paper = toon("paper", "#FFF6DC", "#E0CB98", hi="#FFFFFF")
	rollm = toon("roll", "#FFE9B8", "#D4AE68", hi="#FFF8E6")
	green = toon("green", "#5BE39B", "#2EA86B", hi="#E9FFF2")
	sheet = slab("sheet", [(-0.72, -0.78), (0.72, -0.78), (0.72, 0.78), (-0.72, 0.78)], 0.08, paper, bev=0.03)
	rolls = []
	for z in (0.82, -0.82):
		ro = mesh_obj("roll", cylinder(0.19, 1.75, 40), rollm)
		ro.rotation_euler = (0, math.radians(90), 0)
		ro.location = (0, 0.02, z)
		bevel(ro, 0.05, 3)
		outline(ro, 0.07)
		rolls.append(ro)
	tk = [(-0.95, 0.05), (-0.55, 0.45), (-0.25, 0.12), (0.62, 0.95), (1.0, 0.55), (-0.25, -0.75)]
	tick_ob = slab("tick", xform2(tk, 0.5, 0.02, 0.05), 0.16, green, y=-0.12, bev=0.04)
	band = mesh_obj("band", cylinder(0.215, 0.24, 40), green)
	band.rotation_euler = (0, math.radians(90), 0)
	band.location = (0.38, 0.02, -0.82)
	bevel(band, 0.03, 2)
	outline(band, 0.06)
	tails = []
	for dx, ang in ((-0.08, 14), (0.1, -12)):
		pts = [(-0.09, 0.0), (0.09, 0.0), (0.1, -0.5), (0.0, -0.4), (-0.1, -0.5)]
		tails.append(slab("tail", xform2(pts, 1, 0.38 + dx, -0.92, ang), 0.06, green, y=-0.17, bev=0.015, ot=0.055))
	hi = ribbon("streak", [(-0.6, 0.66), (0.25, 0.66)], 0.07, white(), "front", -0.05, taper=(1, 0))
	group([sheet, *rolls, tick_ob, band, *tails, hi], -14, extra=(8, 0, 12))


def ticket_outline(w=0.95, h=0.55, cr=0.12, nr=0.2):
	pts = []

	def arc(cx, cz, r, a0, a1, steps=8):
		for i in range(steps + 1):
			a = math.radians(a0 + (a1 - a0) * i / steps)
			pts.append((cx + math.cos(a) * r, cz + math.sin(a) * r))

	arc(w - cr, -h + cr, cr, -90, 0)
	arc(w, 0, nr, -90, -270, 14)
	arc(w - cr, h - cr, cr, 0, 90)
	arc(-w + cr, h - cr, cr, 90, 180)
	arc(-w, 0, nr, 90, -90, 14)
	arc(-w + cr, -h + cr, cr, 180, 270)
	# drop exact repeats where arcs meet
	clean = [pts[0]]
	for p in pts[1:]:
		if math.dist(p, clean[-1]) > 1e-4:
			clean.append(p)
	if math.dist(clean[0], clean[-1]) < 1e-4:
		clean.pop()
	return clean


def strip_codes():
	"""A pink ticket with notched sides, a gold star and a row of punched holes."""
	pink = toon("pink", "#FF9FD0", "#E0619F", hi="#FFE6F3")
	gold = toon("gold", "#FFD23F", "#E09A12", hi="#FFF6CF", hicut=0.8)
	t = slab("ticket", ticket_outline(), 0.22, pink, bev=0.05, ot=0.08)
	holes = []
	for i in range(5):
		h = mesh_obj("hole", cylinder(0.05, 0.25, 20), ink())
		h.rotation_euler = (math.radians(90), 0, 0)
		h.location = (0.5, 0, -0.36 + i * 0.18)
		holes.append(h)
	st = slab("star", star_points(5, 0.34, 0.15), 0.12, gold, y=-0.13, bev=0.03, ot=0.045)
	st.location.x = -0.22
	hi = ribbon("streak", [(-0.78, 0.43), (0.25, 0.43)], 0.07, white(), "front", -0.115, taper=(1, 0))
	glint = mesh_obj("glint", cylinder(0.045, 0.01, 16), white())
	glint.rotation_euler = (math.radians(90), 0, 0)
	glint.location = (-0.74, -0.12, 0.43)
	group([t, *holes, st, hi, glint], -16, extra=(10, 0, 14))


# ---- kit emblems


def emblem_Boxer():
	"""The strip's red glove, with a white lace across the cuff."""
	glove()
	root = [o for o in bpy.context.scene.objects if o.name == "root"][0]
	lace_m = toon("lace", "#FFFFFF", "#C8CEDD")
	laces = []
	for z in (-0.5, -0.72):
		for ang in (32, -32):
			laces.append(rbox("lace", (0.34, 0.06, 0.06), lace_m, (0.1, -0.53, z), bev=0.02, seg=2, ot=0.03, rot=(0, ang, 0)))
	for o in laces:
		o.parent = root


def emblem_Tempest():
	"""A white whirlwind: three curled gusts, wide at the top and narrowing down a funnel, with a curl at the tip."""
	wind = toon("wind", "#FFFFFF", "#BFD0EA", hi="#FFFFFF", cut=0.4)
	parts = []
	rings = ((0.62, 0.98, 0, 300), (0.1, 0.72, 60, 330), (-0.38, 0.46, 120, 330))
	for z, r, a0, span in rings:
		path = []
		for i in range(40):
			t = i / 39
			a = math.radians(a0 + span * t)
			rr = r * (1 - 0.08 * t)
			path.append((math.cos(a) * rr, math.sin(a) * rr, z + 0.16 * (t - 0.5)))
		parts.append(
			tube("gust", path, lambda t: 0.035 + 0.12 * math.sin(math.pi * min(1, t * 1.1)) ** 0.8, wind, up=(0, 0, 1), ot=0.07)
		)
	tip = [(0.0, 0.0, -0.6), (0.12, -0.04, -0.75), (0.08, -0.08, -0.92), (-0.08, -0.04, -1.0), (-0.12, 0.04, -0.92)]
	parts.append(tube("tip", tip, lambda t: 0.1 * (1 - t) + 0.02, wind, up=(0, 1, 0), ot=0.06))
	group(parts, -10, extra=(24, 0, 0))


def emblem_Bruiser():
	"""A fist driven down into a stone slab: knuckles sunk in, cracks running out, chips flying."""
	stone = toon("stone", "#D5DCE8", "#8A97AF", hi="#FFFFFF")
	skin = toon("skin", "#FFE9D2", "#E2AE8C", hi="#FFFFFF")
	band = toon("wrap", "#FFFFFF", "#BFC9DA")
	sl = rbox("slab", (2.4, 1.1, 0.42), stone, (0, 0, -0.78), bev=0.05)
	fist = rbox("fist", (1.0, 0.82, 0.72), skin, (0, -0.05, -0.12), bev=0.22, seg=5)
	knuckles = [sphere("knuckle", 0.15, skin, (x, -0.3, -0.45), ot=0.05) for x in (-0.33, -0.11, 0.11, 0.33)]
	thumb = tube("thumb", [(-0.5, -0.45, -0.08), (-0.15, -0.5, -0.12), (0.12, -0.48, -0.16)], lambda t: 0.14 - 0.03 * t, skin, up=(0, 0, 1), ot=0.06)
	arm = mesh_obj("arm", cylinder(0.33, 0.7, 40), skin)
	arm.location = (0, 0, 0.55)
	bevel(arm, 0.04, 2)
	outline(arm, 0.075)
	wrap = mesh_obj("wrap", cylinder(0.37, 0.2, 40), band)
	wrap.location = (0, 0, 0.32)
	bevel(wrap, 0.04, 2)
	outline(wrap, 0.06)
	front = -0.556
	creases = [
		ribbon("crease", [(x, -0.22), (x, -0.4)], 0.035, ink_flat(), "front", -0.475, taper=(0.3, 1))
		for x in (-0.22, 0.0, 0.22)
	]
	cracks = [
		ribbon("crack", [(-0.05, -0.57), (-0.3, -0.72), (-0.42, -0.66), (-0.7, -0.86), (-0.85, -0.82)], 0.06, ink_flat(), "front", front, taper=(1, 0.2)),
		ribbon("crack", [(0.08, -0.57), (0.28, -0.76), (0.5, -0.7), (0.66, -0.95)], 0.06, ink_flat(), "front", front, taper=(1, 0.2)),
		ribbon("crack", [(-0.45, -0.3), (-0.75, -0.2), (-0.9, -0.38), (-1.1, -0.3)], 0.05, ink_flat(), "top", -0.565, taper=(1, 0.2)),
		ribbon("crack", [(0.45, -0.25), (0.72, -0.4), (0.95, -0.28)], 0.05, ink_flat(), "top", -0.565, taper=(1, 0.2)),
	]
	chips = [
		rbox("chip", (0.18, 0.16, 0.15), stone, loc, bev=0.03, seg=2, ot=0.045, rot=rot)
		for loc, rot in (
			((-0.82, -0.3, -0.22), (20, 30, 15)),
			((-1.05, -0.2, 0.05), (40, -20, 30)),
			((0.85, -0.3, -0.18), (-25, 15, 40)),
			((1.08, -0.2, 0.1), (10, 45, -20)),
		)
	]
	group([sl, fist, *knuckles, thumb, arm, wrap, *cracks, *creases, *chips], 0, extra=(16, 0, 0))


FLAME = [
	(0, -1.0), (0.6, -0.86), (0.88, -0.42), (0.84, 0.08), (0.66, 0.36), (0.8, 0.86), (0.42, 0.5),
	(0.3, 0.66), (0.1, 1.3), (-0.08, 0.62), (-0.28, 0.44), (-0.6, 0.9), (-0.62, 0.32), (-0.86, -0.02),
	(-0.84, -0.48), (-0.52, -0.88),
]


def emblem_Inferno():
	"""A fireball: a round orange body, three tongues of flame trailing up, a hot yellow core, a white glint."""
	flame, core = fire_mats()
	outer = slab("fire", smooth_closed(FLAME, 6), 0.42, flame, bev=0.12, ot=0.08)
	inner_pts = smooth_closed(xform2(FLAME, 0.56, 0.0, -0.28), 6)
	inner = slab("core", inner_pts, 0.2, core, y=-0.2, bev=0.07, ot=0.05)
	sh = shine(0.6, 165, 105, 0.1, -0.23, glint=0.07)
	sh.location.z = -0.3
	group([outer, inner, sh], -18, extra=(0, 0, 0))


def octa(bm, base, tip, w, t):
	"""A stretched octahedron from base to tip, width w in the picture plane and t in depth: one faceted ice arm."""
	base, tip = Vector(base), Vector(tip)
	d = tip - base
	mid = base + d * 0.42
	side = Vector((-d.z, 0, d.x)).normalized()
	depth = Vector((0, 1, 0))
	b = bm.verts.new(base)
	tp = bm.verts.new(tip)
	ring = [bm.verts.new(mid + side * w), bm.verts.new(mid + depth * t), bm.verts.new(mid - side * w), bm.verts.new(mid - depth * t)]
	for i in range(4):
		a, c = ring[i], ring[(i + 1) % 4]
		bm.faces.new((b, a, c))
		bm.faces.new((tp, c, a))


def emblem_Frost():
	"""A six-armed snowflake of faceted ice: each arm a long crystal with two side branches, a gem at the heart."""
	ice = toon("ice", "#F2FAFF", "#94C6EE", hi="#FFFFFF", cut=0.42)
	bm = bmesh.new()
	for i in range(6):
		a = math.radians(90 + i * 60)
		dx, dz = math.cos(a), math.sin(a)
		octa(bm, (0, 0, 0), (dx * 1.05, 0, dz * 1.05), 0.13, 0.11)
		for f, ln in ((0.5, 0.36), (0.74, 0.24)):
			bx, bz = dx * f, dz * f
			for turn in (52, -52):
				b = a + math.radians(turn)
				octa(bm, (bx, 0, bz), (bx + math.cos(b) * ln, 0, bz + math.sin(b) * ln), 0.07, 0.06)
	gem_r = 0.3
	top = bm.verts.new((0, -0.16, 0))
	bot = bm.verts.new((0, 0.16, 0))
	hexv = [bm.verts.new((math.cos(math.radians(30 + k * 60)) * gem_r, 0, math.sin(math.radians(30 + k * 60)) * gem_r)) for k in range(6)]
	for k in range(6):
		a, c = hexv[k], hexv[(k + 1) % 6]
		bm.faces.new((top, a, c))
		bm.faces.new((bot, c, a))
	bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
	ob = mesh_obj("flake", bm, ice)
	for p in ob.data.polygons:
		p.use_smooth = False
	outline(ob, 0.06)
	group([ob], -8, extra=(14, 0, 18))


def emblem_Beast():
	"""Three curved claw blades side by side, rising from a steel knuckle plate, like the Beast kit's claws."""
	blade = toon("blade", "#FFFFFF", "#B6C3D8", hi="#FFFFFF", cut=0.4)
	steel = toon("steel", "#C8D3E6", "#8FA0B8", hi="#FFFFFF")
	claws = []
	for x0, yy, ln in ((-0.45, 0.12, 1.55), (0.0, 0.0, 1.8), (0.45, -0.12, 1.55)):
		path = []
		for i in range(30):
			t = i / 29
			path.append((x0 + 0.55 * t * t, yy, -0.72 + ln * t))
		claws.append(tube("claw", path, lambda t: 0.15 * (1 - t) ** 0.75 + 0.006, blade, k=24, flat=0.34, up=(0, 1, 0), ot=0.06))
	plate = rbox("plate", (1.55, 0.55, 0.36), steel, (0.02, 0, -0.82), bev=0.12, seg=4)
	studs = [sphere("stud", 0.07, steel, (x, -0.28, -0.82), ot=0.03) for x in (-0.45, 0.0, 0.45)]
	group([*claws, plate, *studs], -18, extra=(8, 0, 22))


def emblem_Trickster():
	"""A round cartoon bomb (pale, so it reads on the kit colour), a steel cap, a curled fuse and a burst spark."""
	body_m = toon("bomb", "#E9EDF5", "#8E9AB3", hi="#FFFFFF")
	cap_m = toon("cap", "#B9C4D8", "#76839C", hi="#FFFFFF")
	fuse_m = toon("fuse", "#F2DCAE", "#B8955C", hi="#FFF6E2")
	spark_m = toon("spark", "#FFE34D", "#FF9A2E", hi="#FFFFFF")
	core_m = toon("sparkcore", "#FFFFFF", "#FFF0A0")
	body = sphere("bomb", 0.82, body_m, (0, 0, -0.15), ot=0.085)
	d = Vector((math.sin(math.radians(32)), 0, math.cos(math.radians(32))))
	cap = mesh_obj("cap", cylinder(0.26, 0.24, 32), cap_m)
	cap.location = Vector((0, 0, -0.15)) + d * 0.82
	cap.rotation_euler = (0, math.radians(32), 0)
	bevel(cap, 0.05, 3)
	outline(cap, 0.06)
	s = Vector((0, 0, -0.15)) + d * 0.95
	fuse = tube("fuse", [tuple(s), (s.x + 0.1, 0, s.z + 0.16), (s.x + 0.28, 0, s.z + 0.26), (s.x + 0.44, 0, s.z + 0.2)], lambda t: 0.065, fuse_m, up=(0, 1, 0), ot=0.05)
	tip = (s.x + 0.47, s.z + 0.2)
	spark = slab("spark", xform2(star_points(8, 0.34, 0.14, turn=12), 1, *tip), 0.1, spark_m, y=-0.08, bev=0.02, ot=0.045)
	core = slab("sparkcore", xform2(star_points(8, 0.16, 0.07, turn=34), 1, *tip), 0.06, core_m, y=-0.15, bev=0.01, ot=0.0)
	sh = shine(0.68, 165, 100, 0.13, -0.84, glint=0.09)
	sh.location.z = -0.15
	group([body, cap, fuse, spark, core, sh], -10, extra=(0, 0, 0))


def emblem_Dragon():
	"""A horned dragon's head in profile, facing right, jaw open and a short burst of fire from its mouth."""
	scale_m = toon("scales", "#F3F6FA", "#A6B3C9", hi="#FFFFFF")
	horn_m = toon("horn", "#FFF1CF", "#D3B27A", hi="#FFFFFF")
	mouth_m = toon("mouth", "#9A2E44", "#6E1F31")
	flame, core = fire_mats()
	head = [(-0.78, -0.22), (-0.86, 0.12), (-0.62, 0.44), (-0.2, 0.5), (0.0, 0.4), (0.34, 0.28), (0.58, 0.22), (0.7, 0.06), (0.5, -0.02), (-0.12, -0.06), (-0.5, -0.3)]
	jaw = [(-0.2, -0.1), (0.36, -0.26), (0.48, -0.34), (0.38, -0.44), (-0.2, -0.46), (-0.55, -0.34)]
	parts = [
		slab("head", smooth_closed(head, 8), 0.5, scale_m, bev=0.08, ot=0.08),
		slab("jaw", smooth_closed(jaw, 8), 0.42, scale_m, y=0.04, bev=0.07, ot=0.075),
		slab("inside", [(-0.25, -0.02), (0.52, -0.02), (0.44, -0.3), (-0.25, -0.3)], 0.3, mouth_m, y=0.12, bev=0, ot=0),
		slab("frill", smooth_closed([(-0.5, 0.12), (-1.12, 0.2), (-0.8, -0.04), (-1.08, -0.36), (-0.55, -0.32)], 6), 0.3, horn_m, y=0.12, bev=0.04, ot=0.06),
	]
	for f in ([(0.28, -0.02), (0.38, -0.02), (0.33, -0.16)], [(0.06, -0.04), (0.15, -0.04), (0.105, -0.15)]):
		parts.append(slab("fang", f, 0.08, horn_m, y=-0.2, bev=0, ot=0.025))
	for start, yy, s in (((-0.38, 0.42), -0.12, 1.25), ((-0.56, 0.36), 0.14, 1.05)):
		path = []
		for i in range(24):
			t = i / 23
			path.append((start[0] - (0.12 * t + 0.62 * t * t) * s, yy, start[1] + (0.62 * t - 0.3 * t * t) * s))
		parts.append(tube("horn", path, lambda t, s=s: (0.12 * (1 - t) ** 0.8 + 0.008) * s, horn_m, k=18, up=(0, 1, 0), ot=0.06))
	eye = mesh_obj("eye", cylinder(0.075, 0.04, 20), ink())
	eye.rotation_euler = (math.radians(90), 0, 0)
	eye.location = (-0.06, -0.27, 0.22)
	glint = mesh_obj("eyeglint", cylinder(0.025, 0.01, 12), white())
	glint.rotation_euler = (math.radians(90), 0, 0)
	glint.location = (-0.04, -0.3, 0.245)
	nostril = mesh_obj("nostril", cylinder(0.035, 0.04, 12), ink())
	nostril.rotation_euler = (math.radians(90), 0, 0)
	nostril.location = (0.52, -0.27, 0.13)
	brow = ribbon("brow", [(-0.24, 0.36), (-0.04, 0.34), (0.14, 0.26)], 0.075, ink_flat(), "front", -0.27, taper=(0.5, 1))
	crest = [(-0.9, -0.1), (-1.02, 0.42), (-0.82, 0.22), (-0.86, 0.7), (-0.62, 0.42), (-0.5, 0.62), (-0.42, 0.4)]
	parts.append(slab("crest", crest, 0.24, horn_m, y=0.16, bev=0.02, ot=0.06))
	burst = [(0.0, 0.0), (0.3, 0.12), (0.55, 0.3), (0.78, 0.46), (0.8, 0.26), (1.06, 0.32), (0.96, 0.1), (1.24, 0.0), (0.96, -0.12), (1.06, -0.34), (0.78, -0.26), (0.72, -0.46), (0.5, -0.28), (0.28, -0.12)]
	mouth = (0.44, -0.16)
	parts.append(slab("breath", smooth_closed(xform2(burst, 1.12, *mouth, rot=-4), 6), 0.3, flame, y=-0.3, bev=0.08, ot=0.07))
	parts.append(slab("breathcore", smooth_closed(xform2(burst, 0.7, mouth[0] + 0.08, mouth[1], rot=-4), 6), 0.16, core, y=-0.42, bev=0.05, ot=0.045))
	group([*parts, eye, glint, nostril, brow], 8, extra=(0, 0, -14))


# ---- coin packs


def coins_1():
	"""A few coins: two lying flat, one standing in front."""
	a = flat_coin((-0.78, 0.3, -0.62), 0.6, (6, 8), star=True)
	b = flat_coin((0.82, 0.25, -0.66), 0.55, (-4, -10), star=True)
	c = coin_at((0.02, -0.45, -0.18), (0, 0, 22), 0.66)
	group([a, b, c], -8, extra=(20, 0, 0))


def coins_2():
	"""A stack of coins with a coin leaning on it and one at its foot."""
	objs = []
	for i in range(7):
		jitter = (0.04, -0.03, 0.05, -0.02, 0.03, -0.05, 0.0)[i]
		objs.append(flat_coin((-0.28 + jitter, 0.1, -0.78 + i * 0.205), 0.6, star=(i == 6)))
	objs.append(coin_at((0.52, -0.3, -0.38), (0, -16, 12), 0.6))
	objs.append(flat_coin((0.45, -0.5, -0.9), 0.42, (8, 0), star=True))
	group(objs, -6, extra=(18, 0, 0))


def coins_3():
	"""A tied burlap sack bulging with gold, coins heaped in its mouth and a few spilt in front."""
	sack_m = toon("sack", "#F2CF8E", "#C08A4A", hi="#FFF3D6")
	rope_m = toon("rope", "#D18A4A", "#8A4E22", hi="#FFE2C0")
	gold = toon("gold", "#FFD23F", "#E09A12", hi="#FFF6CF", hicut=0.8)
	prof = [(0.0, -0.86), (0.5, -0.84), (0.8, -0.6), (0.9, -0.2), (0.8, 0.18), (0.5, 0.44), (0.34, 0.54), (0.42, 0.66), (0.58, 0.8), (0.5, 0.86), (0.0, 0.8)]
	sack = lathe("sack", prof, sack_m)
	rope = tube("rope", [(math.cos(a) * 0.37, math.sin(a) * 0.37, 0.53) for a in (j * math.tau / 40 for j in range(41))], lambda t: 0.075, rope_m, k=14, up=(0, 0, 1), ot=0.05)
	heap = sphere("heap", 0.46, gold, (0, 0, 0.84), sc=(1, 1, 0.5), ot=0.06)
	top = [coin_at((x, y, 0.98), (a, b, c), 0.3) for x, y, a, b, c in ((-0.15, -0.05, 10, -20, 15), (0.18, 0.0, -5, 25, -20))]
	star = slab("mark", star_points(5, 0.3, 0.13), 0.1, gold, y=-0.9, bev=0.03, ot=0.045)
	star.location.z = -0.18
	spill = [flat_coin((-0.7, -0.65, -0.86), 0.36, (10, 0), star=True), flat_coin((0.15, -0.95, -0.88), 0.34, (6, 12), star=True)]
	stand = coin_at((0.78, -0.55, -0.6), (0, 0, 25), 0.42)
	group([sack, rope, heap, *top, star, *spill, stand], -8, extra=(10, 0, 0))


def coins_4():
	"""A treasure chest, lid thrown open, heaped with gold, coins spilling over the front."""
	wood = toon("wood", "#D8925A", "#94562C", hi="#FFE2C4")
	gold = toon("gold", "#FFD23F", "#E09A12", hi="#FFF6CF", hicut=0.8)
	base = rbox("chest", (1.9, 1.1, 0.95), wood, (0, 0, -0.4), bev=0.06)
	bands = [rbox("band", (0.18, 1.16, 1.0), gold, (x, 0, -0.4), bev=0.04, ot=0.05) for x in (-0.6, 0.6)]
	lockp = rbox("lock", (0.36, 0.1, 0.42), gold, (0, -0.58, -0.12), bev=0.04, ot=0.05)
	key = mesh_obj("keyhole", cylinder(0.06, 0.06, 16), ink())
	key.rotation_euler = (math.radians(90), 0, 0)
	key.location = (0, -0.64, -0.14)
	# the lid: a plank lid hinged at the back edge and thrown open, gold bands carried over it
	lid = rbox("lid", (1.9, 1.1, 0.2), wood, (0, -0.55, 0.1), bev=0.06)
	lid_band = [rbox("lidband", (0.18, 1.14, 0.24), gold, (x, -0.55, 0.1), bev=0.03, ot=0.05) for x in (-0.6, 0.6)]
	hinge = empty("hinge", [lid, *lid_band], (0, 0.55, 0.075), (-100, 0, 0))
	heap = sphere("heap", 0.86, gold, (0, -0.02, 0.06), sc=(1.0, 0.56, 0.42), ot=0.06)
	on_heap = [coin_at((x, -0.1, z), (a, b, c), 0.3) for x, z, a, b, c in ((-0.45, 0.3, 10, 25, 10), (0.05, 0.42, -5, -10, -15), (0.5, 0.28, 0, -30, 20))]
	spill = [flat_coin((-0.4, -0.82, -0.9), 0.34, (12, 0), star=True), coin_at((0.62, -0.75, -0.62), (0, 0, 25), 0.36)]
	group([base, *bands, lockp, key, hinge, heap, *on_heap, *spill], -5, extra=(16, 0, -20))


# name -> (builder, how much of the frame the picture fills)
ROUND2 = {
	"strip_shop": (strip_shop, 0.9),
	"strip_quests": (strip_quests, 0.9),
	"strip_codes": (strip_codes, 0.9),
	"strip_kits": (glove, 0.9),
	"strip_settings": (gear, 0.9),
	"strip_afk": (moon, 0.9),
	"emblem_Boxer": (emblem_Boxer, 0.86),
	"emblem_Tempest": (emblem_Tempest, 0.86),
	"emblem_Bruiser": (emblem_Bruiser, 0.86),
	"emblem_Inferno": (emblem_Inferno, 0.86),
	"emblem_Frost": (emblem_Frost, 0.86),
	"emblem_Beast": (emblem_Beast, 0.86),
	"emblem_Trickster": (emblem_Trickster, 0.86),
	"emblem_Dragon": (emblem_Dragon, 0.86),
	"coins_1": (coins_1, 0.88),
	"coins_2": (coins_2, 0.88),
	"coins_3": (coins_3, 0.88),
	"coins_4": (coins_4, 0.88),
}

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
	for name, (fn, fill) in ROUND2.items():
		if ONLY and name not in ONLY:
			continue
		sc = reset()
		fn()
		fit(fill)
		sc.render.filepath = f"{OUT}/{name}.png"
		bpy.ops.render.render(write_still=True)
		print("RENDERED", name)
