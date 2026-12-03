"""A "Map 3" tab in the 3D view's sidebar (N) with one button per camera: a click makes it the scene camera AND puts the
view into camera view, framed (map3-5, 2026-11-28). Exec in the owner's open Blender (lasts until Blender closes).

Why: picking a camera in Scene properties > Camera only changes the scene camera; once he clicks and drags, scrolls or
orbits in the 3D view, the view leaves camera view and the list "stops working" (his words: "when i clcik the screen and
change scenes it stops working??"). The buttons always bring the view back into the camera.
Groups: Arena (Fighter, Over, Look_Floor_*, Look_Rim, Look_IceMarks_*), Islands (Look_<Island>), Life (Look_<letter>_*).
"""
import bpy

TAB = globals().get("PANEL_TAB", "Map 3")
if "__file__" in globals():
    import os

    bpy.context.scene["ht_suite"] = os.path.dirname(os.path.abspath(__file__))


def _haze(scene, on):
    """The layout's distance haze off for the whole-map cameras (they stand 2,000 studs off and would see only haze), back on for
    every other button."""
    g = bpy.data.node_groups.get("HT_Fog")
    n = g and g.nodes.get("Density")
    if not n:
        return
    v = n.outputs[0]
    if "ht_fog_density" not in scene and v.default_value > 0:
        scene["ht_fog_density"] = v.default_value
    if "ht_fog_density" in scene:
        v.default_value = scene["ht_fog_density"] if on else 0.0


def _look(context, name):
    cam = bpy.data.objects.get(name)
    if cam is None:
        return False
    context.scene.camera = cam
    _haze(context.scene, not name.startswith("Look_WholeMap"))
    for win in context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                region = next(r for r in area.regions if r.type == "WINDOW")
                with context.temp_override(window=win, area=area, region=region):
                    bpy.ops.view3d.view_center_camera()
                area.tag_redraw()
    return True


class HT_OT_look(bpy.types.Operator):
    """Look through this camera (switches the view into camera view)"""
    bl_idname = "ht.look"
    bl_label = "Look through"
    cam: bpy.props.StringProperty()

    def execute(self, context):
        return {"FINISHED"} if _look(context, self.cam) else {"CANCELLED"}


class HT_OT_rebuild(bpy.types.Operator):
    """Builds the map again from the newest scripts and bake (after a fix), and comes back to this camera. Saves nothing"""
    bl_idname = "ht.rebuild"
    bl_label = "Rebuild the map"

    def execute(self, context):
        import os

        here = bpy.context.scene.get("ht_suite", "")
        f = os.path.join(here, "castle_map_in.py")
        if not os.path.exists(f):
            self.report({"ERROR"}, "castle_map_in.py not found")
            return {"CANCELLED"}
        cam = context.scene.camera.name if context.scene.camera else "Look_WholeMap_Near"
        g = {"__name__": "castle_map_in", "__file__": f, "HERE": here}
        exec(compile(open(f, encoding="utf-8").read(), f, "exec"), g)  # noqa: S102
        _look(context, cam)
        self.report({"INFO"}, "Rebuilt: %d triangles" % g["result"]["triangles"])
        return {"FINISHED"}


GROUPS = (
    ("The whole map (no haze)", lambda n: n.startswith("Look_WholeMap")),
    ("Arena", lambda n: n in ("Fighter", "Over") or n.startswith(("Look_Floor", "Look_Rim", "Look_IceMarks"))),
    ("Turning round at the middle", lambda n: n.startswith("Look_Turn_")),
    ("From the floor's edge", lambda n: n.startswith("Look_FromTheRim_")),
    ("Islands", lambda n: n.startswith("Look_") and n.count("_") == 1 and not n.startswith(("Look_Floor", "Look_Rim"))),
    ("The new islands' life (by number)", lambda n: n.startswith("Look_") and n[5:].split("_")[0].isdigit()),  # m1: Look_1_Wheel ... Look_11_ShipGulls
    ("Life", lambda n: n.startswith("Look_") and len(n) > 6 and n[6] == "_" and not n[5].isdigit()),
    ("Snowmen", lambda n: n.startswith("Look_Snowman_") and not n.startswith(("Look_Snowman_Show", "Look_Snowman_Smash", "Look_Snowman_Round"))),
    ("The dragon, alone", lambda n: n.startswith(("Look_KingDragon", "Look_DragonShow"))),
    ("Snowman showroom", lambda n: n.startswith(("Look_Snowman_Show", "Look_Snowman_Smash", "Look_Snowman_Round"))),
)


class HT_PT_looks(bpy.types.Panel):
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = TAB
    bl_label = "Cameras"

    def draw(self, context):
        cams = sorted(o.name for o in bpy.data.objects if o.type == "CAMERA")
        cur = context.scene.camera.name if context.scene.camera else ""
        if TAB == "Map 4":
            self.layout.operator("ht.rebuild", icon="FILE_REFRESH")
        for title, test in GROUPS:
            names = sorted((n for n in cams if test(n)), key=lambda n: (int(n[5:].split("_")[0]) if n[5:].split("_")[0].isdigit() else 0, n))
            if not names:
                continue
            box = self.layout.box()
            box.label(text=title)
            col = box.column(align=True)
            for n in names:
                col.operator("ht.look", text=n.replace("Look_", ""), depress=(n == cur)).cam = n


for cls in (HT_OT_look, HT_OT_rebuild, HT_PT_looks):
    try:
        bpy.utils.unregister_class(getattr(bpy.types, cls.__name__))
    except Exception:
        pass
    bpy.utils.register_class(cls)
for win in bpy.context.window_manager.windows:
    for area in win.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.show_region_ui = True
            ui = next(r for r in area.regions if r.type == "UI")
            try:
                ui.active_panel_category = TAB
            except Exception:
                pass
            area.tag_redraw()
result = {"panel": TAB}
