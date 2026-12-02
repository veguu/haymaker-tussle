"""A "Map 3" tab in the 3D view's sidebar (N) with one button per camera: a click makes it the scene camera AND puts the
view into camera view, framed (map3-5, 2026-11-28). Exec in the owner's open Blender (lasts until Blender closes).

Why: picking a camera in Scene properties > Camera only changes the scene camera; once he clicks and drags, scrolls or
orbits in the 3D view, the view leaves camera view and the list "stops working" (his words: "when i clcik the screen and
change scenes it stops working??"). The buttons always bring the view back into the camera.
Groups: Arena (Fighter, Over, Look_Floor_*, Look_Rim, Look_IceMarks_*), Islands (Look_<Island>), Life (Look_<letter>_*).
"""
import bpy

TAB = globals().get("PANEL_TAB", "Map 3")


def _look(context, name):
    cam = bpy.data.objects.get(name)
    if cam is None:
        return False
    context.scene.camera = cam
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


GROUPS = (
    ("Arena", lambda n: n in ("Fighter", "Over") or n.startswith(("Look_Floor", "Look_Rim", "Look_IceMarks"))),
    ("Turning round at the middle", lambda n: n.startswith("Look_Turn_")),
    ("Islands", lambda n: n.startswith("Look_") and n.count("_") == 1 and not n.startswith(("Look_Floor", "Look_Rim"))),
    ("Life", lambda n: n.startswith("Look_") and len(n) > 6 and n[6] == "_"),
    ("Snowmen", lambda n: n.startswith("Look_Snowman_") and not n.startswith(("Look_Snowman_Show", "Look_Snowman_Smash", "Look_Snowman_Round"))),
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
        for title, test in GROUPS:
            names = [n for n in cams if test(n)]
            if not names:
                continue
            box = self.layout.box()
            box.label(text=title)
            col = box.column(align=True)
            for n in names:
                col.operator("ht.look", text=n.replace("Look_", ""), depress=(n == cur)).cam = n


for cls in (HT_OT_look, HT_PT_looks):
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
