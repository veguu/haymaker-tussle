# Kit card portraits for the UI restyle (design/ui-style-plan.md, owner 2026-12-11: "Yes, all four"): each kit's
# fighter in the first frame of its stance, on the project's R6 rig (animations/hand/r6_rig.py), drawn in the same
# glossy toon style as the icons (make_icons.py): grey body (no kit colours), two-tone split, navy outline.
#
# Run: blender -b --factory-startup --python design/ui_style/icons/portraits.py -- <clips.json> <ClassIdleClips.luau> <out dir>

import json
import math
import os
import re
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "animations", "hand"))
import make_icons as mi  # noqa: E402
import r6_rig  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1 :]
CLIPS, IDLES, OUT = (os.path.abspath(a) for a in args[:3])
YAW = float(args[3]) if len(args) > 3 else -30.0  # degrees round from straight in front, positive = to its left
ONLY = args[4:]
os.makedirs(OUT, exist_ok=True)

# kit id -> the stance clip the game plays (Config/AnimClipsKitStyles); Base stands in ClassIdleClips.Base
KITS = {
	"Tempest": "TmpStance",
	"Inferno": "InfStance",
	"Frost": "FrsStance",
	"Beast": "BstStance",
	"Dragon": "DrgStance",
	"Bruiser": "BrzStance",
	"Trickster": "TrkStance",
}


def base_pose():
	text = open(IDLES, encoding="utf-8").read()
	block = text[text.index("Base = {") :]
	block = block[: block.index("},\n\t\t\t},")]  # the first frame
	pose = {}
	for joint, nums in re.findall(r'\["([^"]+)"\]\s*=\s*\{([^}]*)\}', block):
		pose[joint] = [float(x) for x in nums.split(",")]
	return pose


def render(name, pose):
	sc = mi.reset()
	sc.render.resolution_x = 320
	sc.render.resolution_y = 320
	cam = sc.camera
	cam.data.ortho_scale = 6.4
	# three-quarter front: the fighter faces -Y
	r = 12.3
	cam.location = (math.sin(math.radians(YAW)) * r, -math.cos(math.radians(YAW)) * r, 4.4)
	direction = Vector((0, 0, 2.55)) - cam.location
	cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
	rig, body = r6_rig.build_rig()
	skin = mi.toon("skin", "#E6EAF2", "#A9B4C9", hi="#FFFFFF", cut=0.3, hicut=0.9)
	visor = mi.toon("visor", "#2A3150", "#1C2440", hi="#4A5272")
	for i, m in enumerate(body.data.materials):
		body.data.materials[i] = visor if m.name.startswith("R6_Face") else skin
	bev = body.modifiers.new("bevel", "BEVEL")
	bev.width = 0.08
	bev.segments = 3
	body.modifiers.move(len(body.modifiers) - 1, 0)  # round the boxes before the armature moves them
	mi.outline(body, 0.07)
	r6_rig.set_pose(rig, pose)
	bpy.context.view_layer.update()
	sc.render.filepath = os.path.join(OUT, f"portrait_{name}.png" if not ONLY else f"test_{name}_{int(YAW)}.png")
	bpy.ops.render.render(write_still=True)
	print("RENDERED", name)


clips = json.load(open(CLIPS, encoding="utf-8"))
if not ONLY or "Base" in ONLY:
	render("Base", base_pose())
for kit, clip in KITS.items():
	if not ONLY or kit in ONLY:
		render(kit, clips[clip]["frames"][0]["pose"])
