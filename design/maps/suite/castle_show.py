"""OPENS THE WHOLE MAP 4 IN A NEW BLENDER WINDOW, ready to look at (map4-4, 2026-12-02). Saves nothing.

    blender.exe ../out/suite/castle_r1/castle_layout.blend -P castle_show.py

It waits until the window is up, puts the painted map, the cut floor, the dragon on its loop and the cameras in (castle_map_in.py), adds
the "Map 4" tab (cameras_panel.py), looks through Look_WholeMap_Near (haze off for the whole-map cameras) and starts the animation.
"""
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
VIEW = "Look_WholeMap_Near"
tries = [0]


def run(name, **kw):
    g = {"__name__": name, "__file__": os.path.join(HERE, name + ".py"), "HERE": HERE, **kw}
    exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)  # noqa: S102
    return g


def go():
    wm = bpy.context.window_manager
    tries[0] += 1
    if not wm.windows or not wm.windows[0].screen:
        return 0.5 if tries[0] < 40 else None
    print("SHOW", run("castle_map_in")["result"], flush=True)
    p = run("cameras_panel", PANEL_TAB="Map 4")
    win = wm.windows[0]
    area = next(a for a in win.screen.areas if a.type == "VIEW_3D")
    s = area.spaces.active
    s.shading.type, s.overlay.show_overlays, s.clip_end = "RENDERED", False, 30000
    with bpy.context.temp_override(window=win, screen=win.screen, area=area, region=next(r for r in area.regions if r.type == "WINDOW")):
        p["_look"](bpy.context, VIEW)
        bpy.ops.screen.animation_play()
    bpy.app.timers.register(tab, first_interval=1.5)
    return None


def tab():
    """The tab only exists after the panel has been drawn once."""
    for area in bpy.context.window_manager.windows[0].screen.areas:
        if area.type == "VIEW_3D":
            try:
                next(r for r in area.regions if r.type == "UI").active_panel_category = "Map 4"
            except TypeError:
                return 1.0
            area.tag_redraw()
    print("SHOW ready", flush=True)
    return None


bpy.app.timers.register(go, first_interval=1.5)
