"""The Boxer's gloves, v7: the simple one. One model worn on both arms (it is symmetric), made in Blender.

  "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 --python design/kits/boxer_gloves.py

The owner, 2026-11-29, after six builds: "Please simplify the Boxer gloves." Main reference: the raised glove in
design/kits/refs/9_block_gloves_main.png; fit on the arm and the red-and-white scheme: refs/12_fit_and_colour.webp;
distance check: refs/10_gameplay_distance.webp. Two visible shapes and nothing else:
  - ONE COMPACT RED FIST: a short block aligned with the forearm, the arm's width or just slightly wider, the
    sides mostly straight, the knuckle face broad, a small bevel so the corners catch light. No thumb piece
    ("Remove that piece and let the simple red silhouette carry the design").
  - ONE SLIM WHITE WRISTBAND, snug where the red meets the arm, the same angle and close to the same width.
"Once the size, angle, and silhouette read clearly in those poses, call it finished. A simple glove that looks
right in motion is exactly what I want."

Build space, studs: the END of the arm is z = 0, its axis x = y = 0, the arm (1 x 1) runs up +Z.
Vault: 14 3D Modeling / Blender Mastery 4 (grey model, colour from one Blender-made baked texture).
"""
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_model_tools as tools  # noqa: E402

WIDTH = 1.14               # against the arm's 1.0: just slightly wider
FIST_LOW, FIST_TOP = -0.16, 0.84   # the red block: a little past the arm's end, about as long as it is wide
BAND_TOP = 1.04            # the white band: 0.2 studs, the same width as the fist
BEVEL = 0.045


def build():
    fist = tools.rounded_box("Fist", (WIDTH, WIDTH, FIST_TOP - FIST_LOW), (0, 0, (FIST_TOP + FIST_LOW) / 2),
                             bevel=BEVEL, segments=2)
    band = tools.rounded_box("Band", (WIDTH, WIDTH, BAND_TOP - FIST_TOP + 0.02), (0, 0, (BAND_TOP + FIST_TOP - 0.02) / 2),
                             bevel=BEVEL * 0.6, segments=1)
    glove = tools.join([fist, band], "Boxer_Glove")
    shift = tools.centre_on_floor(glove)
    bpy.ops.object.shade_flat()
    return glove, shift


def material(shift):
    """A clean bright red and a clean white strip (refs/12: about (226, 34, 38) and near white on screen)."""
    mat = bpy.data.materials.new("GloveLook")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emit = nodes.new("ShaderNodeEmission")
    links.new(emit.outputs[0], out.inputs["Surface"])
    coord = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Object"], sep.inputs[0])
    total = BAND_TOP - shift.z
    height = nodes.new("ShaderNodeMapRange")
    height.inputs["From Min"].default_value, height.inputs["From Max"].default_value = 0.0, total
    links.new(sep.outputs["Z"], height.inputs["Value"])
    band = tools.ramp(nodes, [(0.0, (0.76, 0.016, 0.019, 1)), ((FIST_TOP - 0.005 - shift.z) / total, (0.87, 0.87, 0.87, 1))],
                      constant=True)
    links.new(height.outputs[0], band.inputs["Fac"])
    links.new(band.outputs["Color"], emit.inputs["Color"])
    return mat


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
glove, shift = build()
os.makedirs(tools.OUT, exist_ok=True)
with open(os.path.join(tools.OUT, "boxer_glove.json"), "w", encoding="utf-8") as handle:
    json.dump({"arm_end": [round(-shift.x, 4), round(-shift.y, 4), round(-shift.z, 4)],
               "note": "model studs: where the R6 arm end face sits; +Z runs up the arm. Symmetric: no left/right"}, handle)
print("ARM END in the model:", tuple(round(-c, 3) for c in shift))
tools.finish(glove, material(shift), "boxer_glove", 400, 2, roughness=0.45,
             arm_at=(0, 0, -shift.z + 1.0), look_at=(0, 0, 0.9), ortho=3.6)
