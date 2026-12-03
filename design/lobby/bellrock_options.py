"""Mockups of Bell Rock as a hangout, one layout per run, for the owner to pick from (2026-11-20).

    blender -b --factory-startup -P bellrock_options.py -- <out folder> <A|B|C>

Builds ONLY Bell Rock (the island, the bell, the glove, the summit flag) plus the layout's hangout props from
hangout.py, colours each mesh with its palette colour (no paint bake) and renders two views. Nothing else is
written: the real build is village.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_path = os.path.join(HERE, "village.py")
_src = open(_path, encoding="utf-8").read()
_src = _src[: _src.rindex("\nmain()")]
exec(compile(_src, _path, "exec"), globals())
exec(compile(open(os.path.join(HERE, "hangout.py"), encoding="utf-8").read(), os.path.join(HERE, "hangout.py"), "exec"), globals())

VARIANT = next((a for a in ARGS if a in ("A", "B", "C")), "A")
marks = {c["Name"]: c for c in SKY["Checkpoints"]}
br = marks["Bell Rock"]
BU, BD, BH, BR = br["X"], br["Back"], br["Up"], br["Radius"]


def base(rng):
    float_isle(BU, BD, BH, BR, rng, element="BellRock", depth=52.0)
    u, d, top, r = ISLES[-1]
    float_isle(u, d, top, r, rng)
    bell_post(SKY["Bell"]["X"], SKY["Bell"]["Back"], BH, rng)
    glove_machine(SKY["Glove"]["X"], SKY["Glove"]["Back"], BH, rng)


def picnic_lawn(rng):
    """A: PICNIC LAWN. Two picnic tables by the tree, three checked blankets with baskets and cushions, a ring of
    string lights round the back."""
    sakura(6.0, 586.0, BH, rng, s=1.7)
    summit_flag(-9.0, 589.0, BH, rng)
    picnic_table(-10.0, 578.0, BH, rng, along_u=True)
    picnic_table(17.0, 586.0, BH, rng, along_u=False)
    for (u, d, a, b, yaw) in ((-22.0, 579.0, "cloth_coral", "cloth_cream", 0.3), (21.0, 571.0, "cloth_teal", "cloth_cream", -0.2), (-2.0, 595.0, "cloth_gold", "cloth_cream", 0.1)):
        blanket(u, d, BH, 7.0, 7.0, a, b, yaw=yaw)
        basket(u + 1.8, d + 1.6, BH + 0.1, rng)
        cushion(u - 1.6, d - 1.2, BH + 0.1, "cloth_gold" if a != "cloth_gold" else "cloth_teal", rng)
    string_lights([(-28.0, 568.0), (-25.0, 589.0), (-4.0, 599.0), (19.0, 595.0), (28.0, 575.0)], BH, rng)


def cafe_terrace(rng):
    """B: CAFE TERRACE. A raised timber deck with three round tables and stools, two striped parasols, a lemonade
    stall at the back, string lights round the deck."""
    tim = bag("Hangout", "Timber", "bark_timber")
    top = BH + 1.0
    deck(tim, -21.0, 21.0, 568.0, 594.0, top, rng)
    plain_box(bag("Hangout", "Stone", "stone_cream"), -20.6, 20.6, 568.4, 593.6, BH - 0.5, top - 0.6)
    for k in range(2):
        crate(tim, 0.0, 566.6 - k * 1.3, BH - 0.3, (10.0, 1.4, 0.3 + (2 - k) * 0.5), rng)
    box_c(-21.0, 21.0, 568.0, 594.0, BH, top)
    COLLISION.append({"kind": "wedge", "u0": -5.0, "u1": 5.0, "d0": 564.0, "d1": 568.0, "h0": BH, "h1": top})
    for (u, d, a, b) in ((-12.0, 576.0, "cloth_coral", "cloth_cream"), (8.0, 576.0, "cloth_teal", "cloth_cream")):
        round_table(u, d, top, rng)
        parasol(u, d, top, a, b, rng)
    round_table(-4.0, 587.0, top, rng)
    lemonade_stall(13.0, 590.0, top, rng)
    string_lights([(-21.0, 568.0), (-21.0, 594.0), (21.0, 594.0), (21.0, 568.0)], top, rng)
    sakura(25.0, 571.0, BH, rng, s=1.5)
    summit_flag(-26.0, 583.0, BH, rng)


def campfire(rng):
    """C: CAMPFIRE CIRCLE. A stone fire pit ringed by four log seats, a hammock between two posts, bean bags, a
    picnic table by the tree, string lights round the back."""
    fire_pit(0.0, 579.0, BH, rng)
    log_seat(0.0, 572.5, BH, rng, 0.0)
    log_seat(0.0, 585.5, BH, rng, 0.0)
    log_seat(-6.5, 579.0, BH, rng, math.pi / 2)
    log_seat(6.5, 579.0, BH, rng, math.pi / 2)
    hammock((-26.0, 575.0), (-17.0, 590.0), BH, rng)
    sakura(18.0, 589.0, BH, rng, s=1.7)
    picnic_table(22.0, 572.0, BH, rng, along_u=False)
    bean_bag(-11.0, 591.0, BH, "cloth_gold", rng)
    bean_bag(6.0, 593.0, BH, "cloth_teal", rng)
    string_lights([(-28.0, 566.0), (-13.0, 592.0), (12.0, 592.0), (28.0, 566.0)], BH, rng)
    summit_flag(-4.0, 596.0, BH, rng)


def render():
    scene = bpy.context.scene
    for o in bpy.data.objects:
        pass
    for (element, part, key), bm in BAGS.items():
        if key.startswith("cloth") or key == "paper":
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        emit(element, part, key, bm)
    tris = 0
    for asset, key, obj in REGISTRY:
        tris += sum(len(p.vertices) - 2 for p in obj.data.polygons)
        base_c = PAL[key][0]
        obj.color = (float(base_c[0]) ** (1 / 2.2), float(base_c[1]) ** (1 / 2.2), float(base_c[2]) ** (1 / 2.2), 1.0)
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "OBJECT"
    scene.display.shading.show_cavity = True
    scene.display.shading.show_shadows = True
    cams = {
        "Front": C.camera("Front", at(-44, 518, 64), at(0, 576, 37), lens=22),
        "Close": C.camera("Close", at(30, 548, 50), at(-4, 582, 38), lens=20),
    }
    C.render_all(OUT, f"option_{VARIANT}", cams, resolution=(1280, 720))
    print("TRIANGLES", tris, "SEATS", len(SEATS), flush=True)


C.reset()
C.sky_and_sun(250, 16)
os.makedirs(OUT, exist_ok=True)
rng = random.Random(211)
base(rng)
{"A": picnic_lawn, "B": cafe_terrace, "C": campfire}[VARIANT](rng)
render()
