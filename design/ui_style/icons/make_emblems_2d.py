# Kit emblems for the kit cards (design/ui-style-plan-round2.md section 4), drawn in 2D with Blender's Grease Pencil.
# The owner, 2026-12-11, on the first set (3D renders from make_icons.py): "ok the emblems are 3d instead of 2d
# drawings", then picked "Flat cartoon colour" from two looks (reference: Robert Brooks' Magic Element Icons on
# itch.io: front-on, thick dark outline, two or three flat tones, a small white shine).
#
# Every shape is a Grease Pencil drawing seen straight on: a flat fill, a darker shade crescent on the side away
# from the light (top left) kept inside the shape by a layer mask, a white shine streak with a glint just inside the
# lit edge, and the navy #1C2440 outline drawn last on top. Detail lines (laces, cracks, ridges) are navy strokes.
#
# Run: blender -b --factory-startup --python design/ui_style/icons/make_emblems_2d.py -- <out_dir> [names...]

import math
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
OUT = argv[0] if argv else "."
ONLY = set(argv[1:])

NAVY = "#1C2440"
LINE = 0.05  # outline radius, for a picture about 2.2 units across
FINE = 0.026  # detail lines
LIGHT = (-0.7071, 0.7071)  # toward the light, in the picture plane (x, z)


def srgb(h):
	h = h.lstrip("#")
	c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
	return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


# --------------------------------------------------------------------------- geometry in the picture plane


def smooth_closed(pts, sub=8):
	"""Catmull-Rom through a closed list of points. A point written (x, z, "s") is a sharp corner (a tip)."""
	ctrl = []
	for p in pts:
		ctrl.append((p[0], p[1]))
		if len(p) > 2:
			ctrl.append((p[0], p[1]))
	out = []
	n = len(ctrl)
	for i in range(n):
		p0, p1, p2, p3 = ctrl[i - 1], ctrl[i], ctrl[(i + 1) % n], ctrl[(i + 2) % n]
		if p1 == p2:
			continue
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


def smooth_open(pts, sub=8):
	ext = [pts[0]] + list(pts) + [pts[-1]]
	out = []
	for i in range(1, len(ext) - 2):
		p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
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
	out.append(tuple(pts[-1][:2]))
	return out


def move(pts, s=1.0, dx=0.0, dz=0.0, rot=0.0, sx=None):
	c, si = math.cos(math.radians(rot)), math.sin(math.radians(rot))
	sx = s if sx is None else sx
	res = []
	for p in pts:
		x, z = p[0] * sx, p[1] * s
		q = (x * c - z * si + dx, x * si + z * c + dz)
		res.append(q + tuple(p[2:]))
	return res


def circle(cx, cz, r, n=48, rz=None):
	rz = r if rz is None else rz
	return [(cx + math.cos(i * math.tau / n) * r, cz + math.sin(i * math.tau / n) * rz) for i in range(n)]


def rrect(x0, z0, x1, z1, r, n=6):
	pts = []
	for cx, cz, a0 in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)):
		for i in range(n + 1):
			a = math.radians(a0 + 90 * i / n)
			pts.append((cx + math.cos(a) * r, cz + math.sin(a) * r))
	return pts


def area(pts):
	return 0.5 * sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))


def normals(pts):
	"""Outward unit normal at each point of a closed outline."""
	ccw = area(pts) > 0
	res = []
	n = len(pts)
	for i in range(n):
		a, b = pts[i - 1], pts[(i + 1) % n]
		dx, dz = b[0] - a[0], b[1] - a[1]
		ln = math.hypot(dx, dz) or 1
		nx, nz = (dz / ln, -dx / ln) if ccw else (-dz / ln, dx / ln)
		res.append((nx, nz))
	return res


# --------------------------------------------------------------------------- Grease Pencil


class Pic:
	"""One emblem: a Grease Pencil object whose layers are stacked back to front as shapes are added."""

	def __init__(self, name):
		self.gp = bpy.data.grease_pencils.new(name)
		self.ob = bpy.data.objects.new(name, self.gp)
		bpy.context.scene.collection.objects.link(self.ob)
		self.mats = {}
		self.n = 0
		self.fills = 0

	def mat(self, kind, hexcol):
		key = (kind, hexcol)
		if key in self.mats:
			return self.mats[key]
		m = bpy.data.materials.new(f"{kind}_{hexcol}")
		bpy.data.materials.create_gpencil_data(m)
		g = m.grease_pencil
		col = (*srgb(hexcol), 1)
		# Blender 5: a material draws its fill or its line when that colour's alpha is above zero (show_fill and
		# show_stroke are unused), and a new material starts with both opaque black
		if kind == "fill":
			g.fill_color, g.color = col, (0, 0, 0, 0)
		else:
			g.fill_color, g.color = (0, 0, 0, 0), col
		self.gp.materials.append(m)
		self.mats[key] = len(self.gp.materials) - 1
		return self.mats[key]

	def layer(self, tag):
		self.n += 1
		ly = self.gp.layers.new(f"{self.n:03d}_{tag}")
		ly.use_lights = False  # flat colour: the drawing is not lit by the scene
		ly.frames.new(1)
		return ly

	def stroke(self, ly, pts, mi, radius, cyclic):
		d = ly.frames[0].drawing
		d.add_strokes([len(pts)])
		s = d.strokes[len(d.strokes) - 1]
		s.material_index = mi
		s.cyclic = cyclic
		if self.gp.materials[mi].grease_pencil.fill_color[3] > 0:
			# Blender 5 fills a stroke only when it has a fill id; each shape is its own fill
			self.fills += 1
			s.fill_id = self.fills
			s.hide_stroke = True
		for p, q in zip(s.points, pts):
			p.position = (q[0], 0.0, q[1])
			p.radius = radius(q) if callable(radius) else radius
		d.tag_positions_changed()  # rebuild the fill triangles for the new positions
		return s

	def shape(self, pts, base, shade=None, shine=True, depth=0.1, line=LINE, ink=True):
		"""A filled outline: base colour, a shade crescent away from the light, a shine and the navy outline."""
		fill = self.layer("fill")
		self.stroke(fill, pts, self.mat("fill", base), 0.001, True)
		if shade:
			sh = self.layer("shade")
			sh.use_masks = True
			sh.mask_layers.add(fill)
			self.stroke(sh, pts, self.mat("fill", shade), 0.001, True)
			lit = move(pts, 1, LIGHT[0] * depth, LIGHT[1] * depth)
			self.stroke(sh, lit, self.mat("fill", base), 0.001, True)
		if shine:
			self.shine(pts, fill)
		if ink:
			lk = self.layer("ink")
			self.stroke(lk, pts, self.mat("line", NAVY), line, True)
		return fill

	def shine(self, pts, fill, inset=0.13, width=0.05):
		"""The white streak just inside the lit edge: the longest run of outline facing the light, set inside,
		tapering to nothing, with a round glint where it starts."""
		ns = normals(pts)
		n = len(pts)
		good = [ns[i][0] * LIGHT[0] + ns[i][1] * LIGHT[1] > 0.45 for i in range(n)]
		if all(good) or not any(good):
			return
		start = next(i for i in range(n) if good[i] and not good[i - 1])
		runs, run = [], []
		for k in range(n):
			i = (start + k) % n
			if good[i]:
				run.append(i)
			elif run:
				runs.append(run)
				run = []
		if run:
			runs.append(run)
		best = max(runs, key=len)
		if len(best) < 4:
			return
		path = [(pts[i][0] - ns[i][0] * inset, pts[i][1] - ns[i][1] * inset) for i in best]
		# go from the top-left-most end, and only most of the way round
		if path[0][1] - path[0][0] < path[-1][1] - path[-1][0]:
			path.reverse()
		path = path[: max(4, int(len(path) * 0.75))]
		ly = self.layer("shine")
		ly.use_masks = True
		ly.mask_layers.add(fill)
		m = len(path)
		idx = {id(p): k for k, p in enumerate(path)}
		self.stroke(ly, path, self.mat("line", "#FFFFFF"), lambda q: width * (1 - idx[id(q)] / (m - 1)) ** 1.1 + 0.002, False)
		self.stroke(ly, circle(path[0][0], path[0][1], width * 0.85, 16), self.mat("fill", "#FFFFFF"), 0.001, True)

	def line(self, pts, radius=FINE, col=NAVY, smooth=True):
		ly = self.layer("line")
		path = smooth_open(pts) if smooth and len(pts) > 2 else [tuple(p[:2]) for p in pts]
		self.stroke(ly, path, self.mat("line", col), radius, False)

	def tube(self, pts, radius, col, ink_extra=LINE * 1.3):
		"""A thick drawn line with an outline: the navy pass wider, the colour pass on top."""
		path = smooth_open(pts)
		ly = self.layer("tube")
		r = radius if callable(radius) else (lambda t, r=radius: r)
		m = len(path)
		idx = {id(p): k for k, p in enumerate(path)}
		self.stroke(ly, path, self.mat("line", NAVY), lambda q: r(idx[id(q)] / (m - 1)) + ink_extra, False)
		self.stroke(ly, path, self.mat("line", col), lambda q: r(idx[id(q)] / (m - 1)), False)


# --------------------------------------------------------------------------- the eight emblems


def boxer(p):
	"""A red boxing glove, front three-quarter, its white cuff laced."""
	glove = smooth_closed([(-0.42, -0.3), (-0.6, 0.12), (-0.52, 0.56), (-0.2, 0.86), (0.2, 0.92), (0.55, 0.74), (0.72, 0.38), (0.68, -0.02), (0.48, -0.3)])
	p.shape(glove, "#FF5A5F", "#C9313A", depth=0.16)
	thumb = smooth_closed([(-0.42, 0.3), (-0.72, 0.16), (-0.8, -0.1), (-0.62, -0.3), (-0.36, -0.22), (-0.3, 0.06)])
	p.shape(thumb, "#FF5A5F", "#C9313A", depth=0.1, shine=False)
	p.line([(0.42, 0.5), (0.5, 0.28), (0.48, 0.05)], FINE * 1.1, "#C9313A")
	cuff = rrect(-0.5, -0.95, 0.5, -0.28, 0.12)
	p.shape(cuff, "#FFF6E0", "#C8CEDD", depth=0.1, shine=False)
	p.line([(-0.5, -0.42), (0.5, -0.42)], FINE)
	# the lace: three crossings down the cuff's middle
	for z in (-0.52, -0.66, -0.8):
		p.line([(-0.1, z + 0.05), (0.1, z - 0.05)], FINE, smooth=False)
		p.line([(-0.1, z - 0.05), (0.1, z + 0.05)], FINE, smooth=False)


def tempest(p):
	"""A white whirlwind: one funnel, wide mouth on top, wobbling down to a curled tail, swirl lines wrapped round
	it and two loose swooshes of wind beside it."""
	funnel = smooth_closed([
		(-0.92, 0.74, "s"), (-0.4, 0.92), (0.3, 0.94), (0.9, 0.76, "s"), (0.66, 0.46), (0.6, 0.2), (0.34, -0.02),
		(0.3, -0.26), (0.12, -0.46), (0.14, -0.66), (0.02, -0.84), (-0.14, -0.98, "s"), (-0.08, -0.72),
		(-0.2, -0.5), (-0.32, -0.26), (-0.44, -0.02), (-0.62, 0.24), (-0.8, 0.46),
	])
	p.shape(funnel, "#FFFFFF", "#BFD3EE", depth=0.14)
	# the mouth's front lip, then the swirl lines, each sagging like a ring seen from a little above
	p.line([(-0.88, 0.72), (-0.3, 0.6), (0.3, 0.6), (0.86, 0.74)], FINE * 1.2)
	for z, x0, x1 in ((0.38, -0.72, 0.58), (0.12, -0.52, 0.46), (-0.14, -0.38, 0.3), (-0.38, -0.26, 0.2), (-0.6, -0.14, 0.12)):
		mid = (x0 + x1) / 2
		p.line([(x0, z + 0.03), (mid - (x1 - x0) * 0.25, z - 0.06), (mid + (x1 - x0) * 0.25, z - 0.06), (x1, z + 0.02)], FINE)
	sw = lambda t: 0.055 * math.sin(math.pi * (0.1 + 0.9 * t)) + 0.012
	p.tube([(-0.98, 0.1), (-0.86, -0.04), (-0.66, -0.02), (-0.6, 0.12)], sw, "#FFFFFF", ink_extra=0.04)
	p.tube([(0.98, -0.3), (0.84, -0.46), (0.6, -0.44), (0.54, -0.28)], sw, "#FFFFFF", ink_extra=0.04)


def bruiser(p):
	"""A fist driven down into a stone slab: knuckles sunk in, cracks running out, chips flying."""
	slab = rrect(-1.0, -1.0, 1.0, -0.42, 0.1)
	p.shape(slab, "#DCE3EE", "#9AA7BE", depth=0.12, shine=False)
	for path in ([(-0.2, -0.42), (-0.35, -0.6), (-0.3, -0.72), (-0.55, -0.9)], [(0.2, -0.42), (0.42, -0.58), (0.36, -0.7), (0.62, -0.86)], [(-0.55, -0.42), (-0.72, -0.56), (-0.88, -0.52)], [(0.6, -0.42), (0.74, -0.6)]):
		p.line(path, FINE * 1.3, smooth=False)
	arm = rrect(-0.3, 0.2, 0.3, 1.05, 0.08)
	p.shape(arm, "#FFE3C8", "#E2A987", depth=0.1)
	wrap = rrect(-0.36, 0.22, 0.36, 0.46, 0.08)
	p.shape(wrap, "#FFFFFF", "#C8CEDD", depth=0.07, shine=False)
	back = rrect(-0.52, -0.3, 0.52, 0.3, 0.2)
	p.shape(back, "#FFE3C8", "#E2A987", depth=0.12)
	for x in (-0.39, -0.13, 0.13, 0.39):
		f = rrect(x - 0.13, -0.56, x + 0.13, -0.06, 0.12)
		p.shape(f, "#FFE3C8", "#E2A987", depth=0.07, shine=False)
	thumb = smooth_closed([(-0.58, 0.02), (-0.5, 0.2), (0.12, 0.2), (0.2, 0.06), (0.06, -0.06), (-0.5, -0.08)])
	p.shape(thumb, "#FFE3C8", "#E2A987", depth=0.06, shine=False)
	for chip, rot in (((-0.82, -0.18), 20), ((-0.98, 0.12), -15), ((0.84, -0.14), -25), ((1.0, 0.16), 10)):
		pts = move([(-0.08, -0.06), (0.09, -0.07), (0.07, 0.07), (-0.06, 0.08)], 1, *chip, rot=rot)
		p.shape(pts, "#DCE3EE", "#9AA7BE", depth=0.04, shine=False, line=LINE * 0.7)
	for a, b in (((-0.62, -0.3), (-0.78, -0.1)), ((0.64, -0.3), (0.8, -0.08))):
		p.line([a, b], FINE, smooth=False)


FLAME = [
	(0, -1.0), (0.6, -0.86), (0.88, -0.42), (0.84, 0.08), (0.66, 0.36), (0.8, 0.88, "s"), (0.42, 0.5),
	(0.3, 0.66), (0.1, 1.3, "s"), (-0.08, 0.62), (-0.28, 0.44), (-0.6, 0.92, "s"), (-0.62, 0.32), (-0.86, -0.02),
	(-0.84, -0.48), (-0.52, -0.88),
]


def inferno(p):
	"""A fireball: a round body with three tongues of flame trailing up, a yellow heart and a white-hot core."""
	outer = smooth_closed(move(FLAME, 1, rot=-8))
	p.shape(outer, "#FF4A2E", "#C92A26", depth=0.16)  # redder than the Inferno card (#FF7A2F) so it stands off it
	mid = smooth_closed(move(FLAME, 0.64, 0.0, -0.3, rot=-8))
	p.shape(mid, "#FFD23F", "#FFA92E", depth=0.08, shine=False, ink=False)
	core = smooth_closed(move(FLAME, 0.34, 0.02, -0.52, rot=-8))
	p.shape(core, "#FFF7D6", "#FFE58A", depth=0.04, shine=False, ink=False)


def frost(p):
	"""A six-armed snowflake of ice: drawn arms with side branches, diamond tips and a faceted gem at the heart."""
	arms = []
	for i in range(6):
		a = math.radians(90 + i * 60)
		dx, dz = math.cos(a), math.sin(a)
		arms.append([(0, 0), (dx * 0.82, dz * 0.82)])
		for f, ln in ((0.42, 0.3), (0.64, 0.22)):
			for turn in (55, -55):
				b = a + math.radians(turn)
				arms.append([(dx * f, dz * f), (dx * f + math.cos(b) * ln, dz * f + math.sin(b) * ln)])
	ly = p.layer("arms_ink")
	for seg in arms:
		p.stroke(ly, seg, p.mat("line", NAVY), 0.072 + LINE * 1.1, False)
	ly = p.layer("arms")
	for seg in arms:
		p.stroke(ly, seg, p.mat("line", "#EAF6FF"), 0.072, False)
	ly = p.layer("arms_core")
	for seg in arms[::5]:
		p.stroke(ly, seg, p.mat("line", "#B5DAF7"), 0.022, False)
	for i in range(6):
		a = math.radians(90 + i * 60)
		dx, dz = math.cos(a), math.sin(a)
		tip = move([(0, -0.13), (0.1, 0.02), (0, 0.2, "s"), (-0.1, 0.02)], 1, dx * 0.84, dz * 0.84, rot=math.degrees(a) - 90)
		p.shape([q[:2] for q in tip], "#EAF6FF", "#94C6EE", depth=0.05, shine=False, line=LINE * 0.8)
	gem = [(math.cos(math.radians(90 + k * 60)) * 0.3, math.sin(math.radians(90 + k * 60)) * 0.3) for k in range(6)]
	p.shape(gem, "#F4FBFF", "#94C6EE", depth=0.1)
	for k in (0, 2, 4):
		q = gem[k]
		p.line([(0, 0), q], FINE * 0.8, "#94C6EE", smooth=False)


def blade(x0, z0, ln, bend, w0):
	left, right = [], []
	n = 16
	for i in range(n + 1):
		t = i / n
		cx, cz = x0 + bend * t * t, z0 + ln * t
		tx, tz = 2 * bend * t, ln
		tl = math.hypot(tx, tz)
		nx, nz = -tz / tl, tx / tl
		w = w0 * (1 - t) ** 0.85 / 2
		left.append((cx + nx * w, cz + nz * w))
		right.append((cx - nx * w, cz - nz * w))
	tip = left[-1] + ("s",)
	return smooth_closed(left[:-1] + [tip] + list(reversed(right[:-1])), 2)


def beast(p):
	"""Three curved claw blades side by side, rising from a steel knuckle bar with three studs."""
	for x0, ln, w in ((-0.5, 1.45, 0.3), (0.5, 1.45, 0.3), (0.0, 1.7, 0.34)):
		b = blade(x0, -0.5, ln, 0.5, w)
		p.shape(b, "#FFFFFF", "#B6C3D8", depth=0.07)
		p.line([(x0 + 0.02, -0.4), (x0 + 0.08, 0.1), (x0 + 0.24, 0.55)], FINE * 0.8, "#8FA0B8")
	bar = rrect(-0.9, -0.88, 0.9, -0.38, 0.2)
	p.shape(bar, "#C8D3E6", "#8FA0B8", depth=0.12)
	for x in (-0.5, 0.0, 0.5):
		p.shape(circle(x, -0.63, 0.1, 24), "#EEF2F8", "#A8B5CA", depth=0.04, shine=False, line=LINE * 0.7)


def trickster(p):
	"""A round cartoon bomb, a steel cap, a curled lit fuse and a burst spark."""
	body = circle(-0.12, -0.22, 0.74, 64)
	p.shape(body, "#58648F", "#323B5E", depth=0.2)
	cap = move(rrect(-0.2, -0.13, 0.2, 0.13, 0.05), 1, 0.3, 0.46, rot=-32)
	p.tube([(0.38, 0.52), (0.46, 0.72), (0.62, 0.84), (0.8, 0.78)], 0.055, "#F2DCAE")
	p.shape(cap, "#C8D3E6", "#8FA0B8", depth=0.06, shine=False)
	star = []
	for i in range(16):
		a = math.radians(i * 360 / 16 + 8)
		r = 0.34 if i % 2 == 0 else 0.15
		star.append((0.86 + math.cos(a) * r, 0.82 + math.sin(a) * r, "s"))
	p.shape(smooth_closed(star, 2), "#FFD23F", "#FF8A2E", depth=0.05, shine=False, line=LINE * 0.8)
	p.shape(circle(0.86, 0.82, 0.09, 20), "#FFFFFF", None, shine=False, ink=False)
	for c in ((0.5, 1.02), (1.18, 0.56), (1.16, 1.08)):
		p.shape(circle(*c, 0.04, 12), "#FFD23F", None, shine=False, line=LINE * 0.5)


def dragon(p):
	"""A horned dragon's head in profile, facing right, its neck curving down, jaw open on a burst of fire."""
	ivory, ivory_d = "#FFF1CF", "#D3B27A"
	pale, pale_d = "#F3F6FA", "#A6B3C9"
	# horns behind the head
	p.shape(blade_curve((-0.5, 0.36), (-1.06, 0.6), 0.22), ivory, ivory_d, depth=0.05, shine=False)
	p.shape(blade_curve((-0.36, 0.46), (-0.98, 0.98), 0.26), ivory, ivory_d, depth=0.06)
	neck = smooth_closed([(-0.62, 0.0), (-0.22, -0.18), (-0.3, -0.6), (-0.5, -1.0, "s"), (-1.0, -1.0, "s"), (-0.88, -0.5)])
	# three broad back spikes down the neck (thin ones drown in the outline at card size)
	for t in (0.12, 0.45, 0.78):
		bx, bz = -0.66 - 0.28 * t, -0.04 - 0.84 * t
		spike = [(bx + 0.05, bz + 0.13), (bx - 0.32, bz + 0.08, "s"), (bx + 0.02, bz - 0.15)]
		p.shape(smooth_closed(spike, 3), ivory, ivory_d, depth=0.04, shine=False)
	p.shape(neck, pale, pale_d, depth=0.12, shine=False)
	mouth = [(-0.16, 0.02), (0.66, 0.06), (0.5, -0.22), (-0.2, -0.12)]
	p.shape(mouth, "#9A2E44", None, shine=False, ink=False)
	jaw = smooth_closed([(-0.26, -0.04, "s"), (0.1, -0.1), (0.5, -0.24, "s"), (0.42, -0.34), (0.05, -0.38), (-0.42, -0.28)])
	p.shape(jaw, pale, pale_d, depth=0.08, shine=False)
	head = smooth_closed([(-0.62, -0.1), (-0.72, 0.22), (-0.5, 0.5), (-0.15, 0.54), (0.05, 0.42, "s"), (0.36, 0.3), (0.62, 0.28), (0.74, 0.18, "s"), (0.66, 0.06, "s"), (0.3, 0.02), (-0.1, 0.0, "s"), (-0.36, -0.18)])
	p.shape(head, pale, pale_d, depth=0.12)
	for f in ([(0.26, 0.03), (0.38, 0.03), (0.32, -0.12, "s")], [(0.04, 0.01), (0.14, 0.01), (0.09, -0.11, "s")]):
		p.shape([q[:2] for q in f], "#FFFFFF", None, shine=False, line=LINE * 0.5)
	eye = smooth_closed([(-0.18, 0.24, "s"), (-0.04, 0.32), (0.08, 0.27, "s"), (-0.04, 0.19)], 4)
	p.shape(eye, "#FFD23F", None, shine=False, line=LINE * 0.6)
	p.shape(circle(-0.03, 0.26, 0.035, 12), NAVY, None, shine=False, ink=False)
	p.line([(-0.26, 0.38), (-0.04, 0.4), (0.12, 0.32)], FINE * 1.4)
	p.shape(circle(0.56, 0.2, 0.03, 12), NAVY, None, shine=False, ink=False)
	p.line([(-0.5, 0.1), (-0.42, 0.0)], FINE)
	p.line([(-0.56, -0.02), (-0.48, -0.12)], FINE)
	burst = [(0.0, 0.0), (0.3, 0.12), (0.55, 0.3), (0.78, 0.48, "s"), (0.8, 0.26), (1.06, 0.34, "s"), (0.96, 0.1), (1.26, 0.0, "s"), (0.96, -0.12), (1.06, -0.36, "s"), (0.78, -0.26), (0.72, -0.48, "s"), (0.5, -0.28), (0.28, -0.12)]
	mo = (0.5, -0.1)
	p.shape(smooth_closed(move(burst, 1.0, *mo, rot=-4)), "#FF7A2E", "#E0412A", depth=0.08, shine=False)
	p.shape(smooth_closed(move(burst, 0.66, mo[0] + 0.1, mo[1], rot=-4)), "#FFD23F", "#FFA92E", depth=0.05, shine=False, ink=False)
	p.shape(smooth_closed(move(burst, 0.36, mo[0] + 0.16, mo[1], rot=-4)), "#FFF7D6", None, shine=False, ink=False)


def blade_curve(base, tip, w):
	"""A horn: a tapered crescent from a base point to a sharp tip, bowed upward."""
	bx, bz = base
	tx, tz = tip
	left, right = [], []
	n = 14
	for i in range(n + 1):
		t = i / n
		cx = bx + (tx - bx) * t
		cz = bz + (tz - bz) * t + 0.18 * math.sin(math.pi * t) * (1 - t * 0.3)
		dx, dz = tx - bx, (tz - bz) + 0.18 * math.pi * math.cos(math.pi * t)
		ln = math.hypot(dx, dz)
		nx, nz = -dz / ln, dx / ln
		ww = w * (1 - t) ** 0.9 / 2
		left.append((cx + nx * ww, cz + nz * ww))
		right.append((cx - nx * ww, cz - nz * ww))
	return smooth_closed(left[:-1] + [left[-1] + ("s",)] + list(reversed(right[:-1])), 2)


EMBLEMS = {
	"emblem_Boxer": boxer,
	"emblem_Tempest": tempest,
	"emblem_Bruiser": bruiser,
	"emblem_Inferno": inferno,
	"emblem_Frost": frost,
	"emblem_Beast": beast,
	"emblem_Trickster": trickster,
	"emblem_Dragon": dragon,
}


def render(name, fn, fill=0.86, size=2.2):
	bpy.ops.wm.read_factory_settings(use_empty=True)
	sc = bpy.context.scene
	sc.render.engine = "BLENDER_EEVEE"
	sc.render.resolution_x = sc.render.resolution_y = 256
	sc.render.film_transparent = True
	sc.view_settings.view_transform = "Standard"
	sc.render.image_settings.file_format = "PNG"
	sc.render.image_settings.color_mode = "RGBA"
	cam_d = bpy.data.cameras.new("cam")
	cam_d.type = "ORTHO"
	cam = bpy.data.objects.new("cam", cam_d)
	cam.rotation_euler = (math.radians(90), 0, 0)
	sc.collection.objects.link(cam)
	sc.camera = cam
	p = Pic(name)
	fn(p)
	# fit: bounds of every point with its radius; outline widths kept even across pictures of different sizes
	xs, zs = [], []
	for ly in p.gp.layers:
		for s in ly.frames[0].drawing.strokes:
			for pt in s.points:
				x, _, z = pt.position
				xs += [x - pt.radius, x + pt.radius]
				zs += [z - pt.radius, z + pt.radius]
	ext = max(max(xs) - min(xs), max(zs) - min(zs))
	k = ext / size
	if abs(k - 1) > 0.02:
		for ly in p.gp.layers:
			for s in ly.frames[0].drawing.strokes:
				if p.gp.materials[s.material_index].grease_pencil.color[3] > 0:
					for pt in s.points:
						pt.radius *= k
	cam.location = ((max(xs) + min(xs)) / 2, -10, (max(zs) + min(zs)) / 2)
	cam_d.ortho_scale = ext / fill
	sc.render.filepath = f"{OUT}/{name}.png"
	bpy.ops.render.render(write_still=True)
	print("RENDERED", name)


if __name__ == "__main__":
	for name, fn in EMBLEMS.items():
		if not ONLY or name in ONLY:
			render(name, fn)
