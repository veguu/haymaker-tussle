"""Shared steps for kit weapon models (vault: 14 3D Modeling / Blender Mastery 4): the per-piece report, the
texture bake (a 3D-built Blender material baked to one image; the model itself stays grey), the GLB read-back
and a four-view preview. Used by design/kits/boxer_gloves.py, katana.py, greataxe.py and bow.py.
"""
import json
import math
import os
import struct

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "export")
SIZE = 1024


def model_report(ob, budget, shells_wanted):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    tris = len(bm.faces)
    non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
    loose = sum(1 for v in bm.verts if not v.link_edges)
    seen, shells = set(), 0
    for v in bm.verts:
        if v.index in seen:
            continue
        shells += 1
        stack = [v]
        while stack:
            w = stack.pop()
            if w.index in seen:
                continue
            seen.add(w.index)
            stack.extend(e.other_vert(w) for e in w.link_edges)
    xs, ys, zs = ([v.co[i] for v in bm.verts] for i in range(3))
    bm.free()
    report = dict(triangles=tris, non_manifold=non_manifold, loose=loose, shells=shells,
                  size=(round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3)),
                  centre_xy=(round((max(xs) + min(xs)) / 2, 4), round((max(ys) + min(ys)) / 2, 4)), z_min=round(min(zs), 4),
                  colour_sets=len(ob.data.color_attributes))
    print("MODEL", ob.name, report)
    assert tris <= budget and non_manifold == 0 and loose == 0 and shells == shells_wanted, report
    return report


def bake(ob, look, name, roughness=0.55, metallic=0.0, split_materials=False):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    looks = list(look) if isinstance(look, (list, tuple)) else [look]
    if split_materials and len(looks) > 1:
        # Each material unwrapped on its own, so no island holds two materials: the line between them (a blade's
        # silver bevel against its cheek) is then as sharp as the mesh edge, not as coarse as the image's pixels.
        bpy.context.tool_settings.mesh_select_mode = (False, False, True)
        for index in range(len(ob.data.materials)):
            for polygon in ob.data.polygons:
                polygon.select = polygon.material_index == index
            if not any(polygon.select for polygon in ob.data.polygons):
                continue
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
            bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(margin=0.012)
        bpy.ops.object.mode_set(mode="OBJECT")
    else:
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")
    image = bpy.data.images.new(name, SIZE, SIZE, alpha=False)
    # `look` may be a list: the piece's parts then already carry those materials (one bake, one image)
    if len(looks) == 1:
        ob.data.materials.clear()
        ob.data.materials.append(looks[0])
    for each in looks:
        target = each.node_tree.nodes.new("ShaderNodeTexImage")
        target.image = image
        each.node_tree.nodes.active = target
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.render.bake.margin = 8
    targets = [n for each in looks for n in each.node_tree.nodes if n.type == "TEX_IMAGE" and n.image == image]
    bpy.ops.object.bake(type="EMIT")
    path = os.path.join(OUT, name + ".png")
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()
    # A second image when every look carries a "PBR" node (weapons.py look().done): green = roughness, blue =
    # metallic, the glTF layout, so each surface keeps its own shine (silver bevel, quiet cheek, dull wood).
    surface = None
    if all("PBR" in each.node_tree.nodes for each in looks):
        surface = bpy.data.images.new(name + "_surface", SIZE, SIZE, alpha=False, is_data=True)
        for each in looks:
            tree = each.node_tree
            emit = next(n for n in tree.nodes if n.type == "EMISSION")
            tree.links.new(tree.nodes["PBR"].outputs[0], emit.inputs["Color"])
        for target in targets:
            target.image = surface
        bpy.ops.object.bake(type="EMIT")
        surface.filepath_raw = os.path.join(OUT, name + "_surface.png")
        surface.file_format = "PNG"
        surface.save()
    # The model itself stays grey: the colour is only this image.
    final = bpy.data.materials.new(ob.name)
    final.use_nodes = True
    bsdf = final.node_tree.nodes["Principled BSDF"]
    tex = final.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    final.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if surface:
        data = final.node_tree.nodes.new("ShaderNodeTexImage")
        data.image = surface
        split = final.node_tree.nodes.new("ShaderNodeSeparateColor")
        final.node_tree.links.new(data.outputs["Color"], split.inputs[0])
        final.node_tree.links.new(split.outputs[1], bsdf.inputs["Roughness"])
        final.node_tree.links.new(split.outputs[2], bsdf.inputs["Metallic"])
    ob.data.materials.clear()
    ob.data.materials.append(final)
    for polygon in ob.data.polygons:
        polygon.material_index = 0
    return path


def glb_report(path):
    with open(path, "rb") as handle:
        handle.read(12)
        length, _kind = struct.unpack("<II", handle.read(8))
        doc = json.loads(handle.read(length))
    prim = doc["meshes"][0]["primitives"][0]
    acc = doc["accessors"]
    report = dict(attributes=sorted(prim["attributes"]), triangles=acc[prim["indices"]]["count"] // 3,
                  bounds=(acc[prim["attributes"]["POSITION"]]["min"], acc[prim["attributes"]["POSITION"]]["max"]),
                  images=len(doc.get("images", [])), materials=[m["name"] for m in doc.get("materials", [])])
    print("GLB", os.path.basename(path), report)
    assert not any(a.startswith("COLOR") for a in report["attributes"]) and "TEXCOORD_0" in report["attributes"]
    assert report["images"] in (1, 2)  # the colour, and the roughness/metallic image when the piece has one
    return report


def preview(ob, name, arm_at=(0, 0, 1.3), look_at=(0, 0, 1.2), ortho=3.6, size=(420, 520)):
    """Four views of the piece beside a grey R6 arm block (1 x 1 x 2 studs, centred at `arm_at`), in flat studio
    light, joined into out/export/<name>_preview.png by the caller's ffmpeg step."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("W")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.80, 0.82, 0.86, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    scene.world = world
    bpy.ops.mesh.primitive_cube_add(size=1, location=arm_at)
    arm = bpy.context.active_object
    arm.scale = (1, 1, 2)
    bpy.ops.object.shade_flat()
    grey = bpy.data.materials.new("Arm")
    grey.diffuse_color = (0.64, 0.64, 0.66, 1)
    arm.data.materials.append(grey)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(30)))
    bpy.context.active_object.data.energy = 3.0
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho
    cam = bpy.data.objects.new("Cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = size
    paths = []
    for index, angle in enumerate((35, 125, 215, 305)):
        a = math.radians(angle)
        cam.location = (look_at[0] + 12 * math.sin(a), look_at[1] - 12 * math.cos(a), look_at[2] + 4.5)
        cam.rotation_euler = (Vector(look_at) - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, f"_{name}_view{index}.png")
        bpy.ops.render.render(write_still=True)
        paths.append(scene.render.filepath)
    return paths




def finish(ob, look, name, budget, shells, roughness=0.55, metallic=0.0, split_materials=False, **view):
    """Report, bake, export, read back, preview, save: everything after the piece is built."""
    os.makedirs(OUT, exist_ok=True)
    model_report(ob, budget, shells)
    print("TEXTURE", bake(ob, look, name, roughness, metallic, split_materials))
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    glb = os.path.join(OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_apply=True, export_yup=True,
                              export_vertex_color="NONE", export_materials="EXPORT")
    glb_report(glb)
    print("PREVIEW", preview(ob, name, **view))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + ".blend"))


def centre_on_floor(ob):
    """Bounding box centred in X and Y, bottom at z = 0 (how the game places a MeshPart)."""
    xs, ys, zs = ([v.co[i] for v in ob.data.vertices] for i in range(3))
    shift = Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, min(zs)))
    for v in ob.data.vertices:
        v.co -= shift
    return shift


def rounded_box(name, size, location, bevel=0.3, segments=4):
    """A box with rounded edges: its faces stay where they are (a subdivided cube shrinks to a ball)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = ob.modifiers.new("Round", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, segments, "NONE"
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob


def join(parts, name):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in parts:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob


def ramp(nodes, stops, constant=False):
    node = nodes.new("ShaderNodeValToRGB")
    if constant:
        node.color_ramp.interpolation = "CONSTANT"
    elements = node.color_ramp.elements
    while len(elements) < len(stops):
        elements.new(0.5)
    for element, (position, colour) in zip(elements, stops):
        element.position, element.color = position, colour
    return node


def loft(name, rings):
    """A closed skin over `rings` (each a list of the same number of (x, y, z) points, bottom ring first): quads
    between neighbouring rings, one face over the bottom ring and one over the top."""
    bm = bmesh.new()
    made = [[bm.verts.new(p) for p in ring] for ring in rings]
    count = len(rings[0])
    for lower, upper in zip(made, made[1:]):
        for i in range(count):
            j = (i + 1) % count
            bm.faces.new((lower[i], lower[j], upper[j], upper[i]))
    bm.faces.new(list(reversed(made[0])))  # one face, not a fan: a fan's pole pinches into a dot when smoothed
    bm.faces.new(made[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def smooth(ob, levels=1):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    mod = ob.modifiers.new("Smooth", "SUBSURF")
    mod.levels = mod.render_levels = levels
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob
