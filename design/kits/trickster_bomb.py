"""The Trickster's bomb for the Roll's trap (design/kits/plans_v2/trickster_bombs_plan_v1.md, sections 0 and 2).

  Run in Blender 5.3: blender.exe -b --factory-startup --python design/kits/trickster_bomb.py -- blockout
  ("blockout": grey shapes beside an R6 body for the owner's sign-off; detail and the baked texture come after it.)

The owner, 2026-12-11: "1. round bombs 2. three the same". The R6-game example looked for first (the claws review's lesson,
vault rule 15): Roblox's classic bomb gear, a round black ball with a short collar and a fuse. Studs throughout: 1 Blender
unit = 1 stud, the floor at z = 0, +Y away from the camera.

What the blockout holds:
  - THE BOMB, 0.8 studs across: palm sized (an R6 hand is 1 stud; v1 was 1.3, the owner: "smaller", "palm sized").
  - THE COLLAR on top: a short neck 0.27 across and 0.10 tall, sunk 0.025 into the ball, with a lip 0.31 across.
  - THE FUSE, a separate piece: a cord 0.045 thick that rises out of the collar and bends over to one side. In the game it
    burns down (it shortens from its tip toward the collar while a spark rides the tip), so the three fuses are laid at
    different lengths: 0.38, 0.5 and 0.62 studs, the shortest going first (section 0: the fuse is the timer).
  - The three as they land: in a row across the roll, 1.1 studs between centres (they never touch).
  - An R6 body (boxes at R6 sizes: legs and arms 1 x 1 x 2, torso 2 x 1 x 2, head 1.2) standing 2.5 studs to one side.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"C:\Users\spicy\OneDrive\Documents\Haymaker Tussle\design\kits"
OUT = os.path.join(HERE, "out", "trickster_bomb")

BALL = 0.8  # studs across: palm sized (the owner, 2026-12-11: "smaller", "should be like palm sized")
COLLAR_W, COLLAR_H, COLLAR_SUNK = 0.27, 0.10, 0.025
LIP_W, LIP_H = 0.31, 0.03
CORD = 0.045  # thickness
FUSES = (0.38, 0.5, 0.62)  # laid lengths, first to go first
SPACING = 1.1


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def grey(name, value):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (value, value, value, 1)
    bsdf.inputs["Roughness"].default_value = 0.6
    return mat


def ball_at(x, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=BALL / 2, location=(x, 0, BALL / 2))
    ob = bpy.context.active_object
    ob.name = f"Bomb_{x:+.1f}"
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(mat)
    top = BALL - COLLAR_SUNK
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=COLLAR_W / 2, depth=COLLAR_H, location=(x, 0, top + COLLAR_H / 2))
    neck = bpy.context.active_object
    neck.data.materials.append(mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=LIP_W / 2, depth=LIP_H, location=(x, 0, top + COLLAR_H - LIP_H / 2))
    lip = bpy.context.active_object
    lip.data.materials.append(mat)
    return ob, top + COLLAR_H


def fuse_at(x, z, length, mat):
    """A cord out of the collar's middle: straight up for 40 % of its length, then bending over toward +X."""
    curve = bpy.data.curves.new("Fuse", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = CORD / 2
    curve.bevel_resolution = 3
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(2)
    up = length * 0.4
    rest = length * 0.6
    points = (
        Vector((x, 0, z - 0.04)),
        Vector((x + rest * 0.25, 0.02, z + up + rest * 0.35)),
        Vector((x + rest * 0.75, 0.05, z + up + rest * 0.25)),
    )
    for point, at in zip(spline.bezier_points, points):
        point.co = at
        point.handle_left_type = point.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(f"Fuse_{length:.1f}", curve)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def r6_at(x, y, mat):
    boxes = (
        ((x - 0.5, y, 1.0), (1, 1, 2)),
        ((x + 0.5, y, 1.0), (1, 1, 2)),
        ((x, y, 3.0), (2, 1, 2)),
        ((x - 1.5, y, 3.0), (1, 1, 2)),
        ((x + 1.5, y, 3.0), (1, 1, 2)),
    )
    for at, size in boxes:
        bpy.ops.mesh.primitive_cube_add(size=1, location=at)
        ob = bpy.context.active_object
        ob.scale = size
        ob.data.materials.append(mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.6, depth=1.2, location=(x, y, 4.6))
    bpy.context.active_object.data.materials.append(mat)


def stage(floor_value):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("W")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.70, 0.80, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    scene.world = world
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(grey("Floor", floor_value))
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(35)))
    bpy.context.active_object.data.energy = 3.0


def shoot(name, location, look_at, lens=24, size=(960, 540)):
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = lens
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = location
    cam.rotation_euler = (Vector(look_at) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    return scene.render.filepath


def blockout():
    os.makedirs(OUT, exist_ok=True)
    shots = []
    for floor_name, floor_value in (("pale", 0.62), ("dark", 0.12)):
        clear()
        stage(floor_value)
        bomb_grey = grey("Bomb", 0.35)
        body_grey = grey("Body", 0.7)
        for index, length in enumerate(FUSES):
            x = (index - 1) * SPACING
            _ball, top = ball_at(x, bomb_grey)
            fuse_at(x, top, length, bomb_grey)
        r6_at(-4.2, 0.5, body_grey)
        # the game camera: about 12 studs behind a fighter and 5 up, looking at the floor where the trap is
        shots.append(shoot(f"blockout_{floor_name}_game_camera", (0, -13, 6.5), (0, 0, 1.0), lens=24))
        if floor_name == "pale":
            shots.append(shoot("blockout_pale_close", (3.0, -4.0, 2.6), (-1.6, 0, 1.0), lens=35))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "trickster_bomb_blockout.blend"))
    print("SHOTS", shots)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["blockout"]
    if args[0] == "blockout":
        blockout()
