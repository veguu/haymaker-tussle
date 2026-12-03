"""Arena art pass, piece 4 (HANDOFF "artpass-4", 2026-11-30): MAP 1's HOUSES AND THE FARM'S FIELD, BEFORE AND AFTER
(a working copy: nothing here reaches the game until the owner picks).

    blender -b --factory-startup -P ap_houses.py -- <out folder> [--after A|B] [--full] [--shape]

Runs meadow.py up to its build line. BEFORE = what is IN THE GAME: the islands' build meadow_r3 (its five GLBs, the
textures that were uploaded). AFTER rebuilds only the house families (Village, Farm, FarHouse: `house()` feeds all of
them) and the farm's crops, and stands them among the unchanged pieces of that same build.

  A  NEW SHAPE AND PAINT, inside each house's own envelope (same footprint, wall height, ridge, overhangs, chimney):
     - the roof: each slope one profiled slab, its eave cut PLUMB (a tall shaded face that carries from the arena), a
       rounded shoulder over it; a newer patch on some roofs;
     - walnut timbers where the roof's load goes: stout corner posts, the wall plate, on each gable a king post, two
       struts and two knee braces, the purlin ends and the barge boards under the verge; a timber door frame;
     - the long wall away from the door is left UNBROKEN (no windows); the front keeps its door and one window; a stone
       doorstep; each house keeps ONE accent (its door, or its shutters), the other is walnut;
     - the field: wheat standing in raised rows, cut back from the west (a stepped harvest front, pale stalk ends on
       each cut face), stubble behind it, the six bales rounded, bound twice, three lying in a row as the baler left
       them and three stacked.
  B  TODAY'S SHAPES KEPT, repainted only (the same paint as A wherever the shape allows): no triangle changes.
  Paint in both: walnut timber, a softer warmer cream with the eave's shadow painted on the wall, broad courses on
  the roofs with dark cut faces and soffits, the accents faded a little, barns in oak boards.
--full = every house family on every island (the in-place views); without it the farm alone (quick).
--shape = no bake, flat colours (shape checks).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.dirname(HERE)
_A = sys.argv[sys.argv.index("--") + 1 :]
AFTER = _A[_A.index("--after") + 1] if "--after" in _A else None
SHAPE = "--shape" in _A
FULL = "--full" in _A
AP_PATH = os.path.join(SUITE, "meadow.py")
AP_SRC = open(AP_PATH, encoding="utf-8").read().replace("\r\n", "\n")
AP_SRC = AP_SRC[: AP_SRC.rindex("\nBUILDERS = ")]
# THE RECORD OF THE COMPARISON, NOT A LIVING TOOL: it compared the houses BEFORE meadow.py took the owner's pick (A, the
# same day). meadow.py now builds that house and field itself, so this script only runs against the generator as it
# was:  git show 097ef6b:design/maps/suite/meadow.py > meadow.py  (in a scratch copy of the suite).
assert "def roof_slab(" not in AP_SRC, "ap_houses.py compared the houses before meadow.py took pick A: run it against git 097ef6b's meadow.py"
__file__ = AP_PATH
exec(compile(AP_SRC, AP_PATH, "exec"))  # noqa: S102
__file__ = os.path.join(HERE, "ap_houses.py")

SUITE_OUT = os.path.join(MAPS, "out", "suite")
GAME_BUILD = "meadow_r3"  # the islands' build that is in the game (upload_ids.json: meadow_1..5)
HOUSE_ELEMENTS = ("Village", "Farm", "FarHouse")
FARM_CROPS = ("_Crops_Wheat_N", "_Crops_Furrow_N", "_Crops_Green_N", "_Crops_Sage_N", "_Crops_Bales_N")
CHANGED = tuple(f"_{e}_" for e in HOUSE_ELEMENTS) + ("_Crops_",) if FULL else ("_Farm_",) + FARM_CROPS

PAL.update(
    {
        "ap_walnut": (srgb(98, 70, 54), srgb(150, 112, 82), srgb(52, 38, 38)),
        "ap_newthatch": (srgb(238, 208, 132), srgb(252, 232, 166), srgb(178, 140, 82)),
        "ap_newslate": (srgb(152, 168, 190), srgb(192, 204, 220), srgb(100, 110, 134)),
        "ap_newmoss": (srgb(190, 194, 104), srgb(216, 220, 138), srgb(126, 132, 70)),
    }
)
PATCH_KEY = {"bark_thatch": "ap_newthatch", "stone_slate": "ap_newslate", "bark_moss": "ap_newmoss"}
HOUSES = []  # every house built: its frame and sizes, for the paint
PATCHES = []  # (a roof slope's inverse frame, lo, hi, the roof's key): a newer patch of thatch or slate
GROUND = [None]  # the island's own top as a BVH (main() fills it): the flat rows are laid on it in A
BALES = []  # each bale's inverse frame (its axis along local z)
FIELD = {}  # the wheat field's frame
_house_old = house
_farm_old = farm


def _own(x, z):
    """A house's own dice (its place decides them), so the generator's shared dice roll exactly as they did."""
    return random.Random(int(round(x * 7.0)) * 100003 + int(round(z * 7.0)))


def _roof_numbers(w, d, wall_h, roof, storeys):
    top = 1.5 + wall_h
    if storeys == 2:
        top = top + 0.8 + wall_h * 0.8
    thatch = roof.startswith("bark")
    th = 3.0 if thatch else 1.8
    over_d, over_l = (3.2, 2.4) if thatch else (2.4, 1.8)
    rise = d * (0.78 if thatch else 0.62)
    run_ = math.hypot(d / 2 + over_d, rise + over_d * rise / (d / 2))
    pitch = math.atan2(rise, d / 2)
    return top, thatch, th, over_d, over_l, rise, run_, pitch


def _slab_frame(top, rise, run_, pitch, side):
    """A roof slope's frame: x along the ridge, y = side * (distance down the slope - run / 2), z out of the roof,
    0 on the slab's middle plane (house() sets its slab the same way)."""
    return Matrix.Translation((0, side * (run_ / 2) * math.cos(pitch), top + rise - (run_ / 2) * math.sin(pitch) + 0.2)) @ Matrix.Rotation(-side * pitch, 4, "X")


def _plan(x, z, w, d, wall_h, roof, storeys, door_side):
    """What a house's own dice decide (the same for A and B)."""
    own = _own(x, z)
    top, thatch, th, over_d, over_l, rise, run_, pitch = _roof_numbers(w, d, wall_h, roof, storeys)
    p = dict(shutters_accent=own.random() < 0.5, win=(-door_side * 0.3) if door_side else own.choice((-0.3, 0.3)), patch=None)
    if own.random() < 0.45:
        pw, ps = own.uniform(7.0, 11.0), own.uniform(6.0, 9.0)
        p["patch"] = (own.choice((-1, 1)), own.uniform(-w * 0.32, w * 0.32 - pw), pw, own.uniform(0.18, 0.42) * run_, ps)
    return p


def _register(x, z, yaw, w, d, wall_h, roof, walls, accent, storeys, element, door_side, skew):
    y = H(x, z)
    m = Matrix.Translation(W(x, z, y)) @ Matrix.Rotation(yaw, 4, "Z")
    top, thatch, th, over_d, over_l, rise, run_, pitch = _roof_numbers(w, d, wall_h, roof, storeys)
    plan = _plan(x, z, w, d, wall_h, roof, storeys, door_side)
    HOUSES.append(dict(inv=m.inverted(), w=w, d=d, top=top, rise=rise, th=th, pitch=pitch, wall_h=wall_h, storeys=storeys, walls=walls,
                       lip=top + rise + 0.2 - run_ * math.sin(pitch) - (th / 2) * math.cos(pitch), door_x=door_side * w * 0.25,
                       oak_door=AFTER == "A" and accent != "bark_door" and plan["shutters_accent"]))
    if plan["patch"]:
        side, px0, pw, s0, ps = plan["patch"]
        ya, yb = side * (s0 - run_ / 2), side * (s0 + ps - run_ / 2)
        PATCHES.append(((m @ skew @ _slab_frame(top, rise, run_, pitch, side)).inverted(), (px0, min(ya, yb), th / 2 - 1.0), (px0 + pw, max(ya, yb), th / 2 + 1.2), roof))
    return m, plan


def house_b(x, z, yaw, w, d, wall_h, rng, roof="bark_thatch", walls="plaster", accent="cloth_teal", storeys=1,
            chimney=True, element="Village", door_side=0.0):
    """B: today's house, word for word; only its frame is noted for the paint."""
    st = rng.getstate()
    skew = Matrix.Rotation(rng.uniform(-0.03, 0.03), 4, "Z")
    rng.setstate(st)
    _register(x, z, yaw, w, d, wall_h, roof, walls, accent, storeys, element, door_side, skew)
    _house_old(x, z, yaw, w, d, wall_h, rng, roof=roof, walls=walls, accent=accent, storeys=storeys, chimney=chimney, element=element, door_side=door_side)


def roof_slab(length, run_, th, thatch, pitch, side):
    """One slope: a profile (distance down the slope, height off the slab's middle plane) drawn along the ridge. The
    eave is cut plumb from the old slab's lower corner up, so the roof is no deeper and reaches no further than it did."""
    sp, cp = math.sin(pitch), math.cos(pitch)
    hv = 3.4 if thatch else 2.2  # the plumb face's height
    s1, t1 = run_ - hv * sp, -th / 2 + hv * cp
    if thatch:
        t1 = min(t1, th / 2 - 0.9)
        prof = [(0.0, -th / 2), (run_, -th / 2), (s1, t1), (s1 - 0.55, t1 + 0.6), (s1 - 1.7, th / 2 + 0.12), (run_ * 0.5, th / 2 + 0.3), (0.0, th * 0.42)]
    else:
        t1 = min(t1, th / 2 - 0.3)
        prof = [(0.0, -th / 2), (run_, -th / 2), (s1, t1), (s1 - 0.4, th / 2), (0.0, th / 2)]
    b = bmesh.new()
    loops = [[b.verts.new((xx, side * (s - run_ / 2), t)) for s, t in prof] for xx in (-length / 2, length / 2)]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        b.faces.new((loops[0][i], loops[0][j], loops[1][j], loops[1][i]))
    b.faces.new(loops[0])
    b.faces.new(list(reversed(loops[1])))
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:])
    return b


def house_v2(x, z, yaw, w, d, wall_h, rng, roof="bark_thatch", walls="plaster", accent="cloth_teal", storeys=1,
             chimney=True, element="Village", door_side=0.0):
    """A: the same house in the same place and envelope, built so its roof's load can be read."""
    R = VREGION[0]
    skew = Matrix.Rotation(rng.uniform(-0.03, 0.03), 4, "Z")  # the generator's own dice, in the generator's order
    m, plan = _register(x, z, yaw, w, d, wall_h, roof, walls, accent, storeys, element, door_side, skew)
    top, thatch, th, over_d, over_l, rise, run_, pitch = _roof_numbers(w, d, wall_h, roof, storeys)

    def put_(key, b, mat=Matrix()):
        vput(element, key, b, m @ mat, region=R)

    def timber(p0, p1, sw, sh, mat=Matrix(), key="bark_timber"):
        b, bm_ = beam(p0, p1, sw, sh)
        put_(key, b, mat @ bm_)

    # the plinth, the walls, the jetty: as they are
    put_("stone_wall", bbox((w + 1.8, d + 1.8, 9.5), 0.5), T(0, 0, -8.0))
    put_(walls, bbox((w, d, wall_h), 0.5, (0.97, 0.97)), T(0, 0, 1.5))
    if storeys == 2:
        up = wall_h * 0.8
        put_("bark_timber", bbox((w + 2.2, d + 2.2, 1.2), 0.3), T(0, 0, 1.5 + wall_h - 0.4))
        put_(walls, bbox((w + 1.8, d + 1.8, up), 0.5, (0.98, 0.98)), T(0, 0, 1.5 + wall_h + 0.8))
    # the frame: stout corner posts on the plinth, the wall plate on them
    for sx in (-1, 1):
        for sy in (-1, 1):
            put_("bark_timber", bbox((2.0, 2.0, top - 1.6), 0.3), T(sx * (w / 2 - 0.1), sy * (d / 2 - 0.1), 1.5))
    put_("bark_timber", bbox((w + 0.9, d + 0.9, 1.3), 0.3), T(0, 0, top - 1.0))
    # the gable volume, as it is
    g = bmesh.new()
    L, D = w / 2 - 0.2, d / 2 - 0.2
    a = [g.verts.new((-L, -D, top)), g.verts.new((-L, D, top)), g.verts.new((-L, 0, top + rise))]
    c = [g.verts.new((L, -D, top)), g.verts.new((L, D, top)), g.verts.new((L, 0, top + rise))]
    g.faces.new((a[0], a[1], a[2]))
    g.faces.new((c[2], c[1], c[0]))
    g.faces.new((a[0], c[0], c[1], a[1]))
    bmesh.ops.recalc_face_normals(g, faces=g.faces[:])
    put_(walls, g)
    # the roof: two profiled slopes and the ridge roll, turned a touch off square as before
    for side in (-1, 1):
        put_(roof, roof_slab(w + 2 * over_l, run_, th, thatch, pitch, side), skew @ _slab_frame(top, rise, run_, pitch, side))
    ridge = bmesh.new()
    tube(ridge, [(-(w / 2 + over_l), 0, top + rise + th * 0.55), ((w / 2 + over_l), 0, top + rise + th * 0.55)], [th * 0.75, th * 0.75], sides=6)
    put_(roof, ridge, skew)
    # each gable: a king post and two struts off the tie beam, knee braces off the posts, the purlin ends and the
    # barge boards under the verge
    tanp = math.tan(pitch)

    def under(yy, drop):  # the roof's underside over y, `drop` further down
        return top + rise + 0.2 - abs(yy) * tanp - (th / 2 + drop) / math.cos(pitch)

    for sx in (-1, 1):
        xg = sx * (w / 2 + 0.2)
        timber((xg, 0, top + 0.2), (xg, 0, top + rise - 1.4), 1.4, 1.0)
        for sy in (-1, 1):
            timber((xg, sy * D * 0.62, top + 0.2), (xg, sy * 0.4, top + rise * 0.6), 1.1, 0.9)
            timber((xg, sy * (d / 2 - 0.6), top - 4.4), (xg, sy * (d / 2 - 4.6), top - 0.6), 1.1, 0.9)
        xv = sx * (w / 2 + over_l - 0.7)
        ye = d / 2 + over_d - 1.0
        for sy in (-1, 1):
            timber((xv, 0, under(0, 0.5)), (xv, sy * ye, under(ye, 0.5)), 1.2, 1.2, skew)
        x0, x1 = sx * (w / 2 - 0.4), sx * (w / 2 + over_l - 0.25)
        timber((x0, 0, under(0, 0.6) - 0.2), (x1, 0, under(0, 0.6) - 0.2), 1.5, 1.5, skew)
        for sy in (-1, 1):
            timber((x0, sy * (d / 2 + 0.1), top - 0.35), (x1 - 0.3, sy * (d / 2 + 0.1), top - 0.35), 1.2, 1.2)
    if chimney:
        cx = w / 2 - 4.0
        lean = Matrix.Rotation(rng.uniform(-0.07, 0.07), 4, "Y")
        ch_h = rise + 6.0
        put_("stone_wall", bbox((3.8, 3.8, ch_h), 0.4, (0.82, 0.82)), T(cx, d * 0.18, top - 1.0) @ lean)
        put_("stone_wall", bbox((4.4, 4.4, 1.0), 0.3), T(cx, d * 0.18, top - 1.0) @ lean @ T(0, 0, ch_h))
    # the door in a timber frame over a stone doorstep; one window; the back wall unbroken
    dx = door_side * w * 0.25
    plain = accent == "bark_door"
    door_key = accent if (plain or not plan["shutters_accent"]) else "bark_door"
    shut_key = accent if (plain or plan["shutters_accent"]) else "bark_door"
    put_(door_key, bbox((4.4, 1.0, 7.4), 0.3), T(dx, -d / 2 - 0.25, 1.5))
    for s in (-1, 1):
        timber((dx + s * 2.75, -d / 2 - 0.45, 1.5), (dx + s * 2.75, -d / 2 - 0.45, 9.2), 1.0, 1.3)
    timber((dx - 3.6, -d / 2 - 0.5, 9.7), (dx + 3.6, -d / 2 - 0.5, 9.7), 1.3, 1.5)
    put_("stone_wall", bbox((7.0, 2.6, 2.4), 0.3), T(dx, -d / 2 - 2.1, -0.9))
    rows = [(5.0, -d / 2 - 0.2, [plan["win"]])]
    if storeys == 2:
        rows.append((top - wall_h * 0.8 + 2.0, -d / 2 - 1.1, [-0.28, 0.28]))
    for z0, front, xs in rows:
        for fx in xs:
            wx = fx * w
            put_("bark_door", bbox((3.4, 0.8, 3.6), 0.0), T(wx, front, z0))
            put_("stone_wall", bbox((4.4, 1.3, 0.7), 0.0), T(wx, front - 0.2, z0 - 0.6))
            for s in (-1, 1):
                put_(shut_key, bbox((1.6, 0.7, 3.9), 0.0), T(wx + s * 2.7, front - 0.1, z0 - 0.15))


# --- THE FARM'S FIELDS ------------------------------------------------------------------------------------------------
WHEAT_CUT = {0: -58.0, 2: -46.0, 4: -34.0, 6: -22.0, 8: -10.0}  # where each wheat row is cut back to (along the row, from the west)
WHEAT_H = 3.2
BALE_SPOTS = [(-66.0, 24.6, 0), (-50.0, 24.6, 0), (-36.0, 24.6, 0), (-60.0, 31.4, 1), (-60.0, 38.2, 1), (-60.0, 34.8, 2)]  # u, v, 0 lying / 1 stacked / 2 on top


def farm_v2():
    """farm(), its dice rolled exactly as they were (the hedges, the corner trees and the houses come out the same);
    A lifts the wheat into rows cut back from the west and rounds the bales, B keeps the flat strips and cylinders."""
    rng = random.Random(211)
    _n, cx, cz, rx, rz = ISLE["Farm"][:5]
    for (fx, fz, fw, fd, yaw, ka, kb) in (
        (cx - 85, cz + 15, 150, 100, 0.12, "crop_wheat", "crop_furrow"),
        (cx + 95, cz - 45, 140, 90, -0.2, "crop_green", "crop_sage"),
    ):
        ux, uz = math.cos(yaw), math.sin(yaw)
        vx, vz = -uz, ux
        sw = 10.0
        wheat = ka == "crop_wheat"

        def at(u, v, h=0.6):
            px, pz = fx + u * ux + v * vx, fz + u * uz + v * vz
            y = H(px, pz)
            if AFTER == "A" and GROUND[0] is not None:
                hit = GROUND[0].ray_cast(W(px, pz, 900.0), Vector((0.0, 0.0, -1.0)))[0]
                if hit is not None:
                    y = max(y, hit.z)
            return W(px, pz, y + h)

        if wheat:
            FIELD.update(fx=fx, fz=fz, ux=ux, uz=uz, vx=vx, vz=vz, fw=fw, fd=fd, sw=sw)
        for k in range(int(fd / sw)):
            v0, v1 = -fd / 2 + k * sw, -fd / 2 + (k + 1) * sw - 0.8
            key = ka if k % 2 == 0 else kb
            bm = bmesh.new()
            ucut = WHEAT_CUT[k] if (AFTER == "A" and key == "crop_wheat") else fw / 2
            n_flat = max(2, int((ucut + fw / 2) / (7.5 if AFTER == "A" else 15)))
            us = [-fw / 2 + q * (ucut + fw / 2) / n_flat for q in range(n_flat + 1)]
            row0, row1 = [bm.verts.new(at(u, v0)) for u in us], [bm.verts.new(at(u, v1)) for u in us]
            for q in range(n_flat):
                bm.faces.new((row0[q], row0[q + 1], row1[q + 1], row1[q]))
            for f in bm.faces:
                f.normal_update()
                if f.normal.z < 0:
                    f.normal_flip()
            if ucut < fw / 2:  # the standing wheat: a raised row with a rounded shoulder, its west end the cut face
                n_up = max(2, int((fw / 2 - ucut) / 15))
                us = [ucut + q * (fw / 2 - ucut) / n_up for q in range(n_up + 1)]
                sec = [(0.0, -0.3), (0.3, WHEAT_H * 0.72), (1.3, WHEAT_H), (v1 - v0 - 1.3, WHEAT_H), (v1 - v0 - 0.3, WHEAT_H * 0.72), (v1 - v0, -0.3)]
                up = bmesh.new()
                rings = [[up.verts.new(at(u, v0 + dv, 0.6 + dh)) for dv, dh in sec] for u in us]
                for q in range(n_up):
                    for i in range(len(sec) - 1):
                        up.faces.new((rings[q][i], rings[q][i + 1], rings[q + 1][i + 1], rings[q + 1][i]))
                up.faces.new(rings[0])
                up.faces.new(list(reversed(rings[-1])))
                bmesh.ops.recalc_face_normals(up, faces=up.faces[:])
                append(bm, up)
            add("Crops", key.split("_")[1].capitalize(), key, bm, region=grp("Farm"))
        corners = [(fx + su * (fw / 2 + 4) * ux + sv * (fd / 2 + 4) * vx, fz + su * (fw / 2 + 4) * uz + sv * (fd / 2 + 4) * vz) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        hedge(corners, rng, closed=True, region=grp("Farm"))
        for x, z in corners:
            if rng.random() < 0.75:
                put(rng.choice(["Tree_A", "Tree_C", "Tree_E"]), x, z, H(x, z), rng.uniform(0, 6.28), rng.uniform(2.4, 3.0))
        if wheat:
            for _b in range(6):
                u, v = rng.uniform(-fw * 0.4, fw * 0.4), rng.uniform(-fd * 0.4, fd * 0.4)
                turn = rng.uniform(0, 6.28)
                if AFTER == "A":
                    u, v, kind = BALE_SPOTS[_b]
                    b = turned([(2.75, -2.5), (3.4, -1.85), (3.4, 1.85), (2.75, 2.5)], 12)
                    p = at(u, v, 0.6 + 3.1 + (5.3 if kind == 2 else 0.0))
                    mb = Matrix.Translation(p) @ Matrix.Rotation(-yaw + (0.0 if kind else math.pi / 2) + (0.12 if _b % 2 else -0.08), 4, "Z") @ Matrix.Diagonal((1.0, 1.0, 0.92, 1.0)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
                else:
                    b = bmesh.new()
                    bmesh.ops.create_cone(b, cap_ends=True, cap_tris=False, segments=8, radius1=3.4, radius2=3.4, depth=5.0)
                    px, pz = fx + u * ux + v * vx, fz + u * uz + v * vz
                    mb = Matrix.Translation(W(px, pz, H(px, pz) + 3.0)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
                BALES.append(mb.inverted())
                add("Crops", "Bales", "crop_hay", b, mb, region=grp("Farm"))
    hx, hz = cx + 20, cz + 110
    VREGION[0] = "Farm"
    house(hx, hz, facing(hx, hz, 0.0, 0.0), 36, 24, 14, rng, roof="bark_thatch", walls="plaster", accent="cloth_teal", element="Farm")
    house(hx + 85, hz - 25, facing(hx + 85, hz - 25, 0.0, 0.0) + 0.4, 54, 32, 19, rng, roof="stone_slate", walls="bark_timber", accent="bark_door", chimney=False, element="Farm")
    VREGION[0] = ""
    village_flush()


# --- THE PAINT (art_paint.py's DETAILS and TINTS) ---------------------------------------------------------------------
SHADE = np.array(srgb(150, 126, 130))  # the eave's shadow on cream: a cool plum-grey
SPLASH = np.array(srgb(170, 142, 106))  # rain splash off the plinth
FADE = {"cloth_teal": (np.array(srgb(108, 156, 160)), 0.8), "cloth_coral": (np.array(srgb(216, 132, 112)), 0.32),
        "cloth_gold": (np.array(srgb(222, 184, 104)), 0.26), "paint_sage": (np.array(srgb(138, 160, 140)), 0.2)}


def _eaves(c, col, only_barn=False):
    """The eave's shadow on the long walls, the verge's on the gables, the jetty's under an upper floor."""
    x, y, z = c["x"], c["y"], c["z"]
    for h in HOUSES:
        if only_barn and h["walls"] != "bark_timber":
            continue
        lx, ly, lz = art_local(h["inv"], x, y, z)
        hw, hd = h["w"] / 2, h["d"] / 2
        on = (np.abs(lx) < hw + 1.6) & (np.abs(ly) < hd + 1.6) & (lz > 1.2) & (lz < h["top"] + h["rise"] + 1.0)
        long_wall = np.abs(ly) > hd * 0.9
        t = P.smoothstep(h["lip"] - 3.4, h["lip"] + 0.4, lz) * 0.5 * long_wall
        zu = h["top"] + h["rise"] + 0.2 - np.abs(ly) * math.tan(h["pitch"]) - (h["th"] / 2) / math.cos(h["pitch"])
        t = np.maximum(t, P.smoothstep(zu - 3.0, zu - 0.2, lz) * 0.42 * (np.abs(lx) > hw * 0.9))
        if h["storeys"] == 2:
            zj = 1.5 + h["wall_h"] - 0.4
            t = np.maximum(t, P.smoothstep(zj - 2.4, zj, lz) * (lz < zj + 0.1) * 0.36)
        sp = (1.0 - P.smoothstep(1.5, 3.6, lz)) * 0.24 * (0.4 + 1.2 * P.fbm3(x * 0.3, y * 0.3, z * 0.3, 17, 2))
        col = np.where(on[..., None], P.mix(P.mix(col, SHADE, t), SPLASH, np.clip(sp, 0.0, 0.4)), col)
    return col


def _wall_paint(c):
    return _eaves(c, c["col"] * np.array([0.985, 0.955, 0.9]))  # the cream a little softer and warmer


def _roof_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    col, nz = c["col"], c["N"][..., 2]
    thatch = c["key"] != "stone_slate"
    wob = 1.6 * (P.fbm3(x * 0.3, y * 0.3, z * 0.3, 77, 2) - 0.5)
    for inv, lo, hi, k1 in PATCHES:  # the newer patch first, so the courses run on across it
        if k1 != c["key"]:
            continue
        lx, ly, lz = art_local(inv, x, y, z)
        m_ = P.smoothstep(lo[0] - 0.6, lo[0] + 0.6, lx + wob) * (1.0 - P.smoothstep(hi[0] - 0.6, hi[0] + 0.6, lx + wob))
        m_ = m_ * P.smoothstep(lo[1] - 0.6, lo[1] + 0.6, ly - wob) * (1.0 - P.smoothstep(hi[1] - 0.6, hi[1] + 0.6, ly - wob)) * ((lz > lo[2]) & (lz < hi[2]))
        col = P.mix(col, col * (np.array(PAL[PATCH_KEY[k1]][0]) / np.array(PAL[k1][0])), 0.8 * m_)
    ph = z / (5.2 if thatch else 2.8) + 0.3 * (P.fbm3(x * 0.05, y * 0.05, 0.0, 3, 2) - 0.5)
    fr = ph - np.floor(ph)
    slope = nz > 0.3
    col = P.mix(col, c["dark"], (0.4 if thatch else 0.28) * slope * (1.0 - P.smoothstep(0.0, 0.2, fr)))  # under each course's butt
    col = P.mix(col, c["light"], 0.16 * slope * P.smoothstep(0.2, 0.5, fr) * (1.0 - P.smoothstep(0.5, 1.0, fr)))
    plumb = 1.0 - P.smoothstep(0.1, 0.3, np.abs(nz))  # the eave's and the verge's cut faces
    col = P.mix(col, np.array(srgb(128, 94, 62)) if thatch else np.array(srgb(70, 76, 98)), 0.74 * plumb)
    return P.mix(col, np.array(srgb(72, 54, 52)), 0.8 * P.smoothstep(0.15, 0.5, -nz))  # the soffit


def _timber_paint(c):
    """The frame is walnut (the bake's palette); a barn's walls are oak boards."""
    x, y, z = c["x"], c["y"], c["z"]
    col = c["col"]
    oak = np.array(srgb(190, 142, 94)) / np.array(PAL["ap_walnut"][0])
    for h in HOUSES:
        if h["walls"] != "bark_timber":
            continue
        lx, ly, lz = art_local(h["inv"], x, y, z)
        hw, hd = h["w"] / 2, h["d"] / 2
        on = (np.abs(lx) < hw + 0.12) & (np.abs(ly) < hd + 0.12) & (lz > 1.4) & (lz < h["top"] + h["rise"] + 0.5)
        q = np.where(np.abs(ly) > hd * 0.9, lx, ly) / 2.4
        gap = 1.0 - P.smoothstep(0.0, 0.1, np.abs(q - np.round(q)))
        tone = ((np.round(q) * 0.618) % 1.0) * 0.18 - 0.09
        boards = P.mix(col * oak * (1.0 + tone)[..., None], np.array(PAL["ap_walnut"][2]), 0.6 * gap)
        col = np.where(on[..., None], boards, col)
    return _eaves(c, col, only_barn=True)


def _accent_paint(c):
    to, k = FADE[c["key"]]
    n = P.fbm3(c["x"] * 0.5, c["y"] * 0.5, c["z"] * 0.5, 13, 2)
    return P.mix(c["col"], to, np.clip(k * (0.5 + n), 0.0, 0.8))


def _door_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    col = c["col"]
    oak = np.array(srgb(198, 152, 102)) / np.array(PAL["bark_door"][0])
    for h in HOUSES:
        if not h["oak_door"]:
            continue
        lx, ly, lz = art_local(h["inv"], x, y, z)
        on = (np.abs(lx - h["door_x"]) < 2.3) & (ly < -h["d"] / 2 + 0.4) & (ly > -h["d"] / 2 - 1.0) & (lz > 1.4) & (lz < 9.0)
        q = (lx - h["door_x"]) / 1.1
        boards = P.mix(col * oak, np.array(PAL["ap_walnut"][2]), 0.55 * (1.0 - P.smoothstep(0.0, 0.12, np.abs(q - np.round(q)))))
        ledge = (np.abs(lz - 3.3) < 0.36) | (np.abs(lz - 7.3) < 0.36)  # the door's two cross boards
        col = np.where(on[..., None], P.mix(boards, np.array(PAL["ap_walnut"][0]), 0.7 * ledge), col)
    return col


def _house_detail(c):
    k = c["key"]
    if k == "bark_door":
        return _door_paint(c)
    if k.startswith("plaster"):
        return _wall_paint(c)
    if k in PATCH_KEY:
        return _roof_paint(c)
    if k == "bark_timber":
        return _timber_paint(c)
    if k in FADE:
        return _accent_paint(c)
    return c["col"]


def _wheat_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    f = FIELD
    ax, az = x - f["fx"], -y - f["fz"]
    u, v = ax * f["ux"] + az * f["uz"], ax * f["vx"] + az * f["vz"]
    N = c["N"]
    top = np.clip(N[..., 2], 0.0, 1.0)
    k = np.clip(np.floor((v + f["fd"] / 2) / f["sw"]), 0, 9).astype(int)
    cuts = np.array([WHEAT_CUT.get(i, -1e9) for i in range(10)])
    stubble = u < cuts[k] - 0.05
    col = c["col"]
    heads = P.smoothstep(0.42, 0.66, P.fbm3(u * 0.22, v * 0.9, 0.0, 5, 2))
    stand = P.mix(col, c["light"], 0.4 * top * heads)
    stalks = P.smoothstep(0.42, 0.62, P.fbm3(u * 1.7, v * 1.7, z * 0.1, 21, 2))
    stand = P.mix(stand, c["dark"], 0.42 * (1.0 - top) * (0.55 + 0.8 * stalks))
    face = P.smoothstep(0.6, 0.85, -(N[..., 0] * f["ux"] - N[..., 1] * f["uz"]))  # the cut face looks west, down the row
    stand = P.mix(stand, np.array(srgb(252, 238, 190)), 0.86 * face)
    stand = P.mix(stand, c["dark"], 0.3 * face * P.smoothstep(0.55, 0.7, P.fbm3(v * 2.4, z * 2.4, 0.0, 9, 1)))
    rows = 0.5 + 0.5 * np.sin(v * math.tau / 3.1)
    stub = P.mix(P.fill(z.shape, srgb(232, 204, 140)), c["dark"], 0.2 * rows + 0.14 * P.smoothstep(0.6, 0.75, P.fbm3(u * 0.8, v * 0.8, 0.0, 33, 2)))
    return np.where(stubble[..., None], stub, stand)


def _bale_paint(c):
    x, y, z = c["x"], c["y"], c["z"]
    col = c["col"]
    twine = np.array(srgb(112, 78, 52))
    for inv in BALES:
        lx, ly, lz = art_local(inv, x, y, z)
        r, ang = np.hypot(lx, ly), np.arctan2(ly, lx)
        on = (r < 4.3) & (np.abs(lz) < 3.3)
        side = np.abs(lz) < 1.95
        wrap = P.fbm3(ang * 1.3, lz * 3.0, 0.0, 31, 2)  # straw running round the roll
        c2 = P.mix(col, c["dark"], 0.26 * side * P.smoothstep(0.5, 0.66, wrap))
        c2 = P.mix(c2, c["light"], 0.22 * side * P.smoothstep(0.5, 0.66, 1.0 - wrap))
        coil = 0.5 + 0.5 * np.sin(r * math.tau / 1.05 + ang)  # the end grain: the bundle's own spiral
        c2 = P.mix(c2, c["dark"], 0.34 * (~side) * P.smoothstep(0.55, 0.9, coil))
        c2 = P.mix(c2, c["light"], 0.3 * (~side) * (1.0 - P.smoothstep(0.0, 1.3, r)))
        band = side * (1.0 - P.smoothstep(0.2, 0.32, np.abs(np.abs(lz) - 0.95)))
        col = np.where(on[..., None], P.mix(c2, twine, 0.85 * band), col)
    return col


if AFTER:
    for el in HOUSE_ELEMENTS:
        DETAILS.append((f"Map_{NAME}_{el}_", _house_detail))
    DETAILS.append(("_Crops_Wheat", _wheat_paint))
    DETAILS.append(("_Crops_Bales", _bale_paint))
    house = house_v2 if AFTER == "A" else house_b
    farm = farm_v2


def paint(obj, px):
    """The frame's timber is baked from the walnut palette; every other mesh from its own key."""
    swap = obj["kit_key"] == "bark_timber" and any(f"Map_{NAME}_{el}_" in obj.name for el in HOUSE_ELEMENTS)
    old = PAL["bark_timber"]
    if swap:
        PAL["bark_timber"] = PAL["ap_walnut"]
    try:
        K["bake_paint"](obj, px)
    finally:
        PAL["bark_timber"] = old


# --- the review scene -------------------------------------------------------------------------------------------------
def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def main():
    C.reset()
    C.sky_and_sun(225, 38)
    os.makedirs(TEX, exist_ok=True)
    col = preview_collection()
    build = os.path.join(SUITE_OUT, GAME_BUILD)
    manifest = json.load(open(os.path.join(build, "manifest.json"), encoding="utf-8"))["meshes"]
    old_arena = ("_Floor_", "_Lip_", f"Map_{NAME}_Soil_", "_Crag_", "_Core_", "_FieldGrass_", "_FloorFlowers_")  # r3's own arena: replaced since
    stats = {}
    for f in sorted(os.listdir(os.path.join(build, "export"))):
        if not f.endswith(".glb"):
            continue
        for o in _import_glb(os.path.join(build, "export", f), col):
            arena = any(k in o.name for k in old_arena)
            changed = o.type == "MESH" and any(k in o.name for k in CHANGED)
            if changed and not AFTER:
                stats[o.name] = tris(o)
                assert o.name in manifest and manifest[o.name]["tris"] == stats[o.name], ("not the uploaded mesh", o.name, stats[o.name])
            if arena or (changed and AFTER):
                data = o.data if o.type == "MESH" else None
                bpy.data.objects.remove(o, do_unlink=True)
                if data is not None and data.users == 0:
                    bpy.data.meshes.remove(data)
    import addon_utils

    addon_utils.enable("cycles", default_set=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    tag = "after" + AFTER if AFTER else "before"
    if AFTER:
        from mathutils.bvhtree import BVHTree

        tops = [o for o in bpy.data.objects if o.type == "MESH" and f"Map_{NAME}_Island_Grass_" in o.name]
        bpy.context.view_layer.update()
        vs, fs = [], []
        for o in tops:
            n0 = len(vs)
            vs.extend(o.matrix_world @ v.co for v in o.data.vertices)
            fs.extend([n0 + i for i in p.vertices] for p in o.data.polygons)
        GROUND[0] = BVHTree.FromPolygons(vs, fs)
        if FULL:
            village()
            farm()
            groves()
            pack()
        else:
            farm()
        flush(NAME)
        PLACE.clear()
        mine = []
        for _asset, key, o in list(REGISTRY):
            if any(k in o.name for k in CHANGED):
                mine.append((key, o))
            else:
                bpy.data.objects.remove(o, do_unlink=True)
        for key, o in mine:
            stats[o.name] = tris(o)
        if SHAPE:
            for key, o in mine:
                show = "ap_walnut" if key == "bark_timber" else key
                if not o.data.materials:
                    o.data.materials.append(C.flat_material(f"{o.name}_Flat", tuple(float(c) for c in PAL[show][0]), 0.95))
        else:
            scene.render.bake.target = "IMAGE_TEXTURES"
            if scene.world:
                scene.world.light_settings.distance = 3.0
            for key, o in mine:
                was = manifest.get(o.name)
                px = 256 if stats[o.name] < 600 and max(o.dimensions) < 60 else 512
                if "px" in o.keys():
                    px = int(o["px"])
                paint(o, px)
                print(f"PAINTED {o.name}: {stats[o.name]} tris (was {was and was['tris']}), {px}px", flush=True)
    stats["total"] = sum(stats.values())
    stats["was"] = sum(v["tris"] for n, v in manifest.items() if any(k in n for k in CHANGED))
    json.dump(stats, open(os.path.join(OUT, f"houses_{tag}_stats.json"), "w", encoding="utf-8"), indent=1)
    print("HOUSES", tag, stats["total"], "was", stats["was"], flush=True)

    PLACE.extend(json.load(open(os.path.join(build, "placements.json"), encoding="utf-8")))
    add_kit()
    _n, cx, cz = ISLE["Farm"][:3]
    hx, hz = cx + 20, cz + 110

    def to_arena(px, pz, dist, side=0.0):
        """A point `dist` toward the arena from (px, pz), `side` to its right."""
        ln = math.hypot(px, pz)
        dx, dz = -px / ln, -pz / ln
        return px + dx * dist - dz * side, pz + dz * dist + dx * side

    def P3(px, pz, up):
        return W(px, pz, H(px, pz) + up)

    fpx, fpz = to_arena(hx, hz, 19.0, -9.0)
    g = P3(fpx, fpz, 0.0)
    _fighter(g.x, g.y, (52, 96, 214), 0.6, z=g.z)
    f = FIELD or dict(fx=cx - 85, fz=cz + 15, ux=math.cos(0.12), uz=math.sin(0.12), vx=-math.sin(0.12), vz=math.cos(0.12))

    def F3(u, v, up):
        px, pz = f["fx"] + u * f["ux"] + v * f["vx"], f["fz"] + u * f["uz"] + v * f["vz"]
        return W(px, pz, H(px, pz) + up)

    g = F3(-47.0, 31.0, 0.6)
    _fighter(g.x, g.y, (238, 96, 92), 2.2, z=g.z)
    bx, bz = hx + 85, hz - 25
    views = {
        # the farmhouse from the arena's side: its front, a fighter at the door
        "house_front": (P3(*to_arena(hx, hz, 58.0, 26.0), 7.0), P3(hx, hz, 13.0), 35),
        # from behind: the wall away from the door
        "house_back": (P3(*to_arena(hx, hz, -56.0, -24.0), 9.0), P3(hx, hz, 13.0), 35),
        # the barn
        "barn": (P3(*to_arena(bx, bz, 76.0, -30.0), 8.0), P3(bx, bz, 15.0), 35),
        # the wheat field from the south-west, above
        "field": (F3(-120.0, 105.0, 62.0), F3(-8.0, 4.0, 0.0), 35),
        # standing in the stubble, looking east along the rows at the cut faces
        "bales": (F3(-78.0, 45.0, 9.5), F3(-30.0, 20.0, 2.0), 22),
    }
    if FULL:  # from the arena: the tour's own cameras (eye 14 up at the centre, the game's 70 degrees), the same
        # eye with a long lens on each house island, and two closer looks at the kinds of house
        disc = bmesh.new()
        bmesh.ops.create_circle(disc, cap_ends=True, segments=96, radius=RADIUS)
        me = bpy.data.meshes.new("PreviewFloor")
        disc.to_mesh(me)
        disc.free()
        me.materials.append(flat_material("PreviewFloor", GRASS_GAME))
        col.objects.link(bpy.data.objects.new("PreviewFloor", me))
        eye = W(0, 0, 14.0)
        hm, gv = ISLE["Hamlet"], ISLE["GroveW"]
        views.update({
            "look_N": (eye, W(0, -700, 25), None),
            "look_NW": (eye, W(-495, -495, 25), None),
            "look_NE": (eye, W(495, -495, 25), None),
            "zoom_village": (eye, W(VC[0], VC[1] + 60, V_Y + 30), 75),
            "zoom_farm": (eye, W(cx + 30, cz + 60, 85), 95),
            "zoom_hamlet": (eye, W(hm[1], hm[2], hm[5] + 40), 95),
            "zoom_grove": (eye, W(gv[1], gv[2], gv[5] + 25), 150),
            "village": (W(VC[0] + 90, VC[1] + 300, V_Y + 80), W(VC[0] - 10, VC[1], V_Y + 12), 35),
            "hamlet": (W(hm[1] + 300, hm[2] + 60, hm[5] + 75), W(hm[1], hm[2], hm[5] + 22), 40),
        })
    scene.cycles.samples = 16 if SHAPE else 40
    try:
        scene.cycles.use_denoising = True
    except AttributeError:
        pass
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x, scene.render.resolution_y = (960, 540) if SHAPE else (1280, 720)
    only = _A[_A.index("--views") + 1].split(",") if "--views" in _A else None
    for name, (eye, look, lens) in views.items():
        if only and name not in only:
            continue
        scene.camera = C.camera(name, tuple(eye), tuple(look), lens or 28)
        if lens is None:
            scene.camera.data.sensor_fit = "VERTICAL"
            scene.camera.data.angle_y = math.radians(70.0)
        scene.render.filepath = os.path.join(OUT, f"houses_{tag}_{name}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"houses_{tag}.blend"))
    print("AP HOUSES DONE", tag, flush=True)


main()
