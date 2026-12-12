"""The Beast's claws, v3: Codex's plan (study/masterclass/plans/codex brief - Beast claws.txt.answer.txt), agreed 2026-12-05.

  Run in Blender 5.2 (the Blender MCP, or: blender.exe -b --factory-startup --python design/kits/beast_claws.py)

The owner, 2026-12-05: claws "like wovlerine"; on v1 (blades from the middle of the fist) "the claws shouldnt be in the
center, they are from the fingers or knuckels" with the R6 reference https://www.youtube.com/watch?v=oRNGQYBS8Rs (close-ups
1.6-2.0 s); on v2 (fanned, angled away from the palm) "the claws should slightly curve inwards, not outwards", and the
design plan from Codex; then "the claws were positioned not at the top of the fist but the bottom": v2's knuckle edge was
on the arm face that turns DOWN when an R6 arm is raised forward, so v3 puts it on the face that turns UP (the arm's front
face at rest, -Z), which is +Y in this build space.
What v3 builds:
  - A SLATE KNUCKLE BLOCK 1.08 x 1.08 x 0.68 studs, from 0.18 past the arm's end to 0.5 up the arm, one 0.035 bevel.
  - A BLACK BAND 0.08 long and 1.10 square where the white arm goes into the block.
  - THREE BLADES out of the knuckle edge, roots at x = -0.32, 0, +0.32, 0.43 toward the knuckle side (0.11 inside the
    edge), each 1.72 studs past the block, a flattened diamond 0.10 x 0.14 at the exit narrowing to a point. Straight for
    0.8 studs, then hooking toward the palm: 0.02 by 1.10, 0.07 by 1.40, 0.15 at the point (about 14 degrees at the end).
    No fan: the points stay 0.32 apart.
  - Colours: block slate (54, 63, 76), band (15, 18, 23), blades near-black steel (26, 32, 40), the last 0.32 stud silver
    (205, 216, 225), baked from a Blender material onto the grey model (vault: 14 3D Modeling / Blender Mastery 4).
Build space, studs: the END of the arm is z = 0, its axis x = y = 0, the arm (1 x 1) runs up +Z; the blades point down -Z;
the knuckle edge is +Y (the arm's -Z face once worn: on top when the arm is raised forward), the palm -Y.
"""
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"C:\Users\spicy\OneDrive\Documents\Haymaker Tussle\design\kits")
import kit_model_tools as tools  # noqa: E402

KNUCKLE = 1  # +Y is the knuckle side, -Y the palm
BLOCK_LOW, BLOCK_TOP, BLOCK_W = -0.18, 0.50, 1.08
BAND_TOP, BAND_W = 0.58, 1.10
ROOTS_X, BURIED = (-0.32, 0.0, 0.32), 0.10
# along the blade from the block's exit face: (distance out, how far toward the knuckle side, width across X, depth through Y)
STATIONS = ((-BURIED, 0.43, 0.10, 0.14), (0.0, 0.43, 0.10, 0.14), (0.8, 0.43, 0.09, 0.12), (1.1, 0.41, 0.08, 0.105),
            (1.4, 0.36, 0.065, 0.085), (1.6, 0.32, 0.03, 0.04), (1.72, 0.28, 0.004, 0.004))
SILVER_FROM = 1.40


def srgb(r, g, b):
    return tuple((c / 255) ** 2.2 for c in (r, g, b)) + (1,)


def blade(name, x):
    rings = []
    for out, edge, w, d in reversed(STATIONS):  # the point first
        z, y = BLOCK_LOW - out, edge * KNUCKLE
        rings.append([(x, y - d / 2, z), (x + w / 2, y, z), (x, y + d / 2, z), (x - w / 2, y, z)])
    return tools.loft(name, rings)


def build():
    block = tools.rounded_box("Knuckles", (BLOCK_W, BLOCK_W, BLOCK_TOP - BLOCK_LOW), (0, 0, (BLOCK_TOP + BLOCK_LOW) / 2),
                              bevel=0.035, segments=1)
    band = tools.rounded_box("Band", (BAND_W, BAND_W, BAND_TOP - BLOCK_TOP), (0, 0, (BAND_TOP + BLOCK_TOP) / 2), bevel=0.01, segments=1)
    claws = tools.join([block, band] + [blade("Blade%d" % i, x) for i, x in enumerate(ROOTS_X)], "Beast_Claws")
    shift = tools.centre_on_floor(claws)
    bpy.ops.object.shade_flat()
    return claws, shift


def material(shift):
    """Four zones by height in the model: silver points, dark steel blades, the slate block, the black band."""
    mat = bpy.data.materials.new("ClawLook")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emit = nodes.new("ShaderNodeEmission")
    links.new(emit.outputs[0], out.inputs["Surface"])
    coord = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Object"], sep.inputs[0])
    top = BAND_TOP - shift.z
    height = nodes.new("ShaderNodeMapRange")
    height.inputs["From Min"].default_value, height.inputs["From Max"].default_value = 0.0, top
    links.new(sep.outputs["Z"], height.inputs["Value"])

    def k(z):
        return (z - shift.z) / top

    silver, steel, slate, band = srgb(205, 216, 225), srgb(26, 32, 40), srgb(54, 63, 76), srgb(15, 18, 23)
    look = tools.ramp(nodes, [(0.0, silver), (k(BLOCK_LOW - SILVER_FROM) - 0.005, silver), (k(BLOCK_LOW - SILVER_FROM) + 0.005, steel),
                              (k(BLOCK_LOW) - 0.004, steel), (k(BLOCK_LOW), slate), (k(BLOCK_TOP) - 0.004, slate),
                              (k(BLOCK_TOP), band), (1.0, band)])
    links.new(height.outputs[0], look.inputs["Fac"])
    links.new(look.outputs["Color"], emit.inputs["Color"])
    return mat


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
for old in [m for m in bpy.data.materials if m.name.startswith(("ClawLook", "Beast_Claws"))]:
    bpy.data.materials.remove(old)
claws, shift = build()
os.makedirs(tools.OUT, exist_ok=True)
with open(os.path.join(tools.OUT, "beast_claws.json"), "w", encoding="utf-8") as handle:
    json.dump({"arm_end": [round(-shift.x, 4), round(-shift.y, 4), round(-shift.z, 4)],
               "note": "model studs: where the R6 arm end face sits; +Z runs up the arm, the blades point -Z; knuckle edge +Y (the arm's -Z face), palm -Y"}, handle)
print("ARM END in the model:", tuple(round(-c, 3) for c in shift))
tools.finish(claws, material(shift), "beast_claws", 250, 5, roughness=0.3, metallic=0.6,
             arm_at=(-shift.x, -shift.y, -shift.z + 1.0), look_at=(-shift.x, -shift.y, -shift.z - 0.6), ortho=4.0)
