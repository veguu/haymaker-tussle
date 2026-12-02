"""Map 4 (the medieval map: castles, a colosseum as the arena): the LAYOUT, first pass (map4-2, 2026-12-02).
Rough stand-in models, labelled, NOT the look.

    blender -b --factory-startup -P castle_layout.py -- --out=<folder> [--check]

Uses castle_look.py's pieces (its helpers, materials and arena; then its fighters, sky, light and cameras) with the
owner's picks of 2026-12-02: LIGHT A (tournament day), FLOOR F (the courtyard; here still the look's PAINT on one disc,
the cut floor is castle_floor.py) and THE DRAGON, circling above the map.

THE STORY: tournament day at the king's castle in the sky. The circle of 180 is the colosseum's fighting floor; its
stands are a BROKEN RING of four stretches on their own islands (open sky between every two and 52 studs of sky between
the floor's edge and every stand, so ring-outs stay). Every island has ONE job; the south stays open (the lobby fills
it in the game); nothing under the arena.

WHAT A FIGHTER SEES decides where each job stands: the stands hide what is low behind them, so the LOW, WIDE jobs sit in
the gaps (the castle north, the tiltyard east, the market village west) and the TALL silhouettes on the diagonals, over
the stands (the dragon's roost, the abbey's spire, the trebuchet, the forge's chimney).

THE DRAGON: one loop round and over the arena (DRAGON below: an ellipse, 24 s a lap, highest over its roost, lowest on
the lobby side), passing between the arena and the castle on every lap. A box stand-in: the model is shown alone first.
Labels name each job (collection "Labels"; hide it to look without them). Saves castle_layout.blend in <out>;
--check also renders check_<camera>.png for every camera.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_p = os.path.join(HERE, "castle_look.py")
SRC = open(_p, encoding="utf-8").read()
A = SRC.index("# the stands: a broken ring.")
B = SRC.index("def avatar(")
E = SRC.index('only = ARGS.get("only", "")')
exec(compile(SRC[:A], _p, "exec"))  # helpers, materials, the arena, torch(), stand()  # noqa: S102

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

JOBS = []
LOOKS = {}  # camera name -> (eye, look, fov)
C.update({
    "thatch": (196, 164, 96), "plaster": (232, 220, 196), "timber": (86, 62, 46), "white": (240, 238, 232),
    "leaf": (74, 122, 66), "leaf_dk": (56, 98, 58), "soot": (48, 44, 46), "bone": (228, 220, 200),
    "straw": (214, 186, 110), "ember": (255, 120, 40),
})


def job(name, x, y, top, look=None, base=0.0):
    """A label over an island, and a camera that hovers before it on the arena's side (base = the island's top)."""
    JOBS.append((name, x, y, top))
    if look:
        d = Vector((x, y, 0.0)).normalized()
        eye = Vector((x, y, 0.0)) - d * 330.0 + Vector((0, 0, base + 95.0))
        LOOKS["Look_" + look] = (eye, Vector((x, y, base + 45.0)), 50.0)


# ------------------------------------------------------------------------------------------------- the stands
def stand_stretch(ac, hw, tiers, wall, seed, ruin=False, royal=False):
    """One stretch of seating on its own island: centre angle ac, half-width hw (degrees). `ruin`: the outer wall
    steps down toward one end and blocks lie on the seats. `royal`: the king's box, canopied, in the middle."""
    a0, a1 = math.radians(ac - hw), math.radians(ac + hw)
    r_out = 238 + tiers * 14
    sector("Stand_Rock", 226, r_out + 26, -40, -22, a0 - 0.02, a1 + 0.02, M("rock"), seg=12)
    for k in range(5):
        a = a0 + (a1 - a0) * (k + 0.5) / 5
        rm = (226 + r_out + 26) / 2
        cyl("Stand_Under", 46, 5, 90 + 40 * RNG.random(), (math.cos(a) * rm, math.sin(a) * rm, -40 - 50), M("rock_dk"),
            seg=7, rot=(math.pi, 0, RNG.random()), base=False)
    sector("Stand_Podium", 232, 238, -22, 9, a0, a1, M("stone_sh"), seg=12)
    parts = 4 if ruin else 1
    tiers_at = [max(1, tiers - q) if ruin else tiers for q in range(parts)]
    for q in range(parts):  # a ruined stretch steps down along its length: fewer tiers, a lower outer wall
        b0 = a0 + (a1 - a0) * q / parts
        b1 = a0 + (a1 - a0) * (q + 1) / parts
        h = wall * (1.0, 0.66, 0.36, 0.12)[q] if ruin else wall
        for t in range(tiers_at[q]):
            sector("Stand_Tier", 238 + t * 14, 252 + t * 14, -22, 5 + t * 11, b0, b1,
                   M("stone" if t % 2 == 0 else "stone_sh"), seg=max(3, 12 // parts))
        sector("Stand_Wall", r_out, r_out + 14, -22, h, b0, b1, M("stone"), seg=4)
        sector("Stand_Cornice", r_out - 2, r_out + 16, h, h + 5, b0, b1, M("stone_sh"), seg=4)
        n = max(2, int(math.degrees(b1 - b0) / 6))
        for k in range(n + 1):
            a = b0 + (b1 - b0) * k / n
            c, s = math.cos(a), math.sin(a)
            if 0 < k < n and h > 60:
                box("Arch", (1.0, 13, 20), (c * (r_out - 0.6), s * (r_out - 0.6), h - 22), M("dark"), a)
                cyl("Arch_Top", 6.5, 6.5, 1.0, (c * (r_out - 0.6), s * (r_out - 0.6), h - 12), M("dark"), seg=12,
                    rot=(0, math.pi / 2, a), base=False)
            box("Merlon", (9, 6, 7), (c * (r_out + 7), s * (r_out + 7), h + 8.5), M("stone"), a)
            if k % 2 == 0 and not (ruin and q > 1):
                banner(c * (r_out + 7), s * (r_out + 7), h + 12, 24, ("red", "gold", "blue")[(k // 2 + seed) % 3],
                       a + math.pi / 2)
    if ruin:  # fallen blocks on the seats and the rock, each resting on a tier
        for k in range(9):
            u = 0.45 + 0.5 * RNG.random()
            a = a0 + (a1 - a0) * u
            t = int(RNG.integers(0, tiers_at[min(parts - 1, int(u * parts))]))
            r = 245 + t * 14
            box("Stand_Fallen", (10 + 8 * RNG.random(), 8, 6), (math.cos(a) * r, math.sin(a) * r, 8 + t * 11),
                M("stone_dk"), a + RNG.random())
    for k in range(3):  # stair doors through the seats
        a = a0 + (a1 - a0) * (k + 0.5) / 3
        if tiers_at[min(parts - 1, int((k + 0.5) / 3 * parts))] >= 3:
            box("Door", (1.0, 9, 12), (math.cos(a) * 265.4, math.sin(a) * 265.4, 22), M("dark"), a)
    for a in (a0 + 0.03, a1 - 0.03):
        torch(math.cos(a) * 235, math.sin(a) * 235, 9, 1.6)
    if royal:  # the king's box: a canopied box over the podium, two great banners
        a = math.radians(ac)
        c, s = math.cos(a), math.sin(a)
        box("Royal_Box", (30, 54, 14), (c * 250, s * 250, 22), M("stone"), a)
        box("Royal_Front", (2, 54, 8), (c * 234.5, s * 234.5, 24), M("red"), a)
        for side in (-1, 1):
            px, py = at(c * 250, s * 250, a, -13 * 0, side * 25)
            for d in (-13, 13):
                qx, qy = at(c * 250, s * 250, a, d, side * 25)
                box("Royal_Post", (1.6, 1.6, 30), (qx, qy, 44), M("gold"), a)
            banner(px, py, 60, 34, "red" if side < 0 else "gold", a + math.pi / 2, 12)
        box("Royal_Canopy", (34, 58, 3), (c * 250, s * 250, 60), M("red"), a)
        cyl("Royal_Canopy_Top", 26, 0.4, 18, (c * 250, s * 250, 61.5), M("gold"), seg=4, rot=(0, 0, a + math.pi / 4))
        box("Royal_Throne", (6, 8, 12), (c * 256, s * 256, 35), M("gold"), a)


# NE the royal stand (the king's box), NW the great stand, SE and SW the old stands, half fallen. Gaps: north 56
# degrees (the castle), east and west 42 (the tiltyard, the village), south 56 (the lobby).
STANDS = (("The royal stand", 41, 21, 6, 96, False, True), ("The great stand", 139, 21, 6, 96, False, False),
          ("The old stand", -42, 20, 4, 78, True, False), ("The fallen stand", 222, 20, 4, 78, True, False))
for i, (name, ac, hw, tiers, wall, ruin, royal) in enumerate(STANDS):
    stand_stretch(ac, hw, tiers, wall, i, ruin, royal)
    a = math.radians(ac)
    JOBS.append((name, math.cos(a) * 300, math.sin(a) * 300, wall + 30))


# ------------------------------------------------------------------------------------------------- stand-in props
def house(x, y, z, w, d, h, yaw=0.0, roof="tile", wall="plaster"):
    box("House", (w, d, h), (x, y, z + h / 2), M(wall), yaw)
    box("House_Beam", (w + 0.6, d + 0.6, 1.2), (x, y, z + h * 0.55), M("timber"), yaw)
    for s in (-1, 1):  # a steep roof: two slabs
        px, py = at(x, y, yaw, 0, s * d * 0.27)
        box("House_Roof", (w + 3, d * 0.78, 1.6), (px, py, z + h + d * 0.3), M(roof), rot=(s * -0.92, 0, yaw))
    box("House_Door", (3.2, 0.6, 6.5), at(x, y, yaw, 0, -d / 2) + (z + 3.2,), M("timber"), yaw)


def pavilion(x, y, z, r, col, col2="white"):
    cyl("Pavilion_Wall", r, r, r * 0.8, (x, y, z), M(col2), seg=10)
    cyl("Pavilion_Band", r * 1.02, r * 1.02, r * 0.22, (x, y, z + r * 0.58), M(col), seg=10)
    cyl("Pavilion_Roof", r * 1.18, 0.3, r * 1.3, (x, y, z + r * 0.8), M(col), seg=10)
    box("Pavilion_Pole", (0.6, 0.6, r * 0.9), (x, y, z + r * 2.4), M("wood_dk"))
    box("Pavilion_Pennant", (r * 0.7, 0.4, r * 0.3), (x + r * 0.38, y, z + r * 2.7), M(col))


def oak(x, y, z, s=1.0):
    cyl("Oak_Trunk", 2.6 * s, 1.8 * s, 16 * s, (x, y, z), M("timber"), seg=6)
    ico("Oak_Crown", 14 * s, (x, y, z + 24 * s), M("leaf"), scale=(1.15, 1.1, 0.8), sub=1, rot=(0, 0, x))
    ico("Oak_Crown2", 9 * s, (x + 7 * s, y - 4 * s, z + 31 * s), M("leaf_dk"), scale=(1, 1, 0.8), sub=1)


def stall(x, y, z, yaw, col):
    box("Stall_Table", (9, 5, 3.4), (x, y, z + 1.7), M("wood"), yaw)
    box("Stall_Awning", (11, 7, 0.8), (x, y, z + 9), M(col), rot=(0.25, 0, yaw))
    for s in (-1, 1):
        px, py = at(x, y, yaw, s * 4.6, 2.4)
        box("Stall_Post", (0.7, 0.7, 9.4), (px, py, z + 4.7), M("wood_dk"))


def wall_run(x0, y0, x1, y1, z, h, thick=8):
    """A battlemented wall between two points."""
    dx, dy = x1 - x0, y1 - y0
    ln, yaw = math.hypot(dx, dy), math.atan2(dy, dx)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box("Wall", (ln, thick, h), (cx, cy, z + h / 2), M("stone_sh"), yaw)
    merlons(cx, cy, z + h, ln, thick, M("stone"), yaw, every=11)


# ------------------------------------------------------------------------------------------------- the islands
# N: THE GREAT CASTLE (through the north gap; the dragon passes in front of it every lap)
KX, KY, KZ = 0.0, 770.0, 40.0
island(KX, KY, KZ, 235, 2)
box("Keep", (110, 100, 170), (KX, KY, KZ + 85), M("stone"))
merlons(KX, KY, KZ + 170, 110, 100, M("stone"), every=12, size=(7, 7, 8))
for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
    round_tower(KX + sx * 62, KY + sy * 56, KZ, 24, 200, "slate", 70)
GT = (KX - 20, KY + 10)  # the great tower
round_tower(GT[0], GT[1], KZ, 30, 300, "slate", 95)
banner(GT[0], GT[1], KZ + 404, 26, "red", 0.3, 20)
for sx in (-1, 1):  # the curtain wall and its towers
    wall_run(KX + sx * 22, KY - 135, KX + sx * 190, KY - 135, KZ, 60, 14)
    round_tower(KX + sx * 190, KY - 135, KZ, 20, 110, "tile", 50)
    round_tower(KX + sx * 30, KY - 137, KZ, 17, 95, "tile", 42)
    wall_run(KX + sx * 190, KY - 135, KX + sx * 205, KY + 60, KZ, 52, 12)
    round_tower(KX + sx * 205, KY + 60, KZ, 18, 100, "slate", 46)
    banner(KX + sx * 34, KY - 147, KZ + 60, 30, "gold" if sx < 0 else "red", 0.0, 12)
box("Gate", (44, 10, 52), (KX, KY - 138, KZ + 26), M("dark"))
box("Gate_Portcullis", (30, 2, 30), (KX, KY - 144, KZ + 17), M("iron"))
# the old causeway toward the colosseum, broken off: held by the island (a deck on a corbel that leans back to the rock)
box("Causeway", (30, 110, 8), (KX, KY - 235 - 30, KZ - 2), M("stone_sh"))
box("Causeway_Corbel", (26, 110, 30), (KX, KY - 235 - 16, KZ - 26), M("stone_dk"), rot=(0.42, 0, 0))
for sx in (-1, 1):
    wall_run(KX + sx * 15, KY - 215, KX + sx * 15, KY - 318, KZ + 2, 6, 3)
job("The great castle", KX, KY, KZ + 420, "Castle", KZ + 60)

# NW, over the great stand: THE DRAGON'S ROOST (a crag, the burnt broken tower, the nest on its top)
RX, RY, RZ, RTH = -299.0, 375.0, 80.0, 60.0  # under the loop's highest point; the nest 30 under the dragon
island(RX, RY, RZ, 88, 31, green=False)
cyl("Roost_Crag", 70, 46, 70, (RX, RY, RZ - 6), M("rock"), seg=8, rot=(0, 0, 0.4))
cyl("Roost_Tower", 30, 28, RTH, (RX, RY, RZ + 60), M("stone_dk"), seg=12)
cyl("Roost_Scorch", 30.2, 28.6, 26, (RX, RY, RZ + 60 + RTH - 26), M("soot"), seg=12)
for k in range(5):  # the broken crown: teeth of wall left standing on one side
    a = 0.6 + k * 0.5
    box("Roost_Tooth", (12, 7, 16 + 14 * (k % 3)), (RX + math.cos(a) * 26, RY + math.sin(a) * 26, RZ + 60 + RTH + 8 + 7 * (k % 3)),
        M("stone_dk"), a)
cyl("Roost_Nest", 30, 36, 9, (RX, RY, RZ + 60 + RTH), M("timber"), seg=11)
for k in range(3):
    ico("Roost_Egg", 5.5, (RX + math.cos(k * 2.1) * 9, RY + math.sin(k * 2.1) * 9, RZ + 60 + RTH + 13), M("gold", 0.4), scale=(1, 1, 1.35), sub=2)
for k in range(7):  # fallen stones and old bones at the tower's foot
    a = k * 0.9
    box("Roost_Rubble", (12, 9, 7), (RX + math.cos(a) * 52, RY + math.sin(a) * 52, RZ + 66), M("stone_dk"), a * 1.7)
    box("Roost_Bone", (9, 1.2, 1.2), (RX + math.cos(a + 0.4) * 44, RY + math.sin(a + 0.4) * 44, RZ + 65), M("bone"), a * 2.3)
for k in range(4):  # burnt trees
    a = 2.6 + k * 0.7
    cyl("Roost_Burnt_Tree", 2.2, 0.5, 30, (RX + math.cos(a) * 66, RY + math.sin(a) * 66, RZ + 40), M("soot"), seg=5)
job("The dragon's roost", RX, RY, RZ + 60 + RTH + 70, "Roost", RZ + 40)

# NE, over the royal stand: THE ABBEY (the church and its tall spire, the cloister, the graveyard, yews)
AX, AY, AZ = 452.0, 452.0, 205.0  # a monastery on a high rock: the nave shows over the royal stand
island(AX, AY, AZ, 132, 41)
AYAW = math.atan2(-AY, -AX) + math.pi / 2  # its long side faces the arena
box("Abbey_Nave", (88, 34, 46), (AX, AY, AZ + 23), M("stone"), AYAW)
for s in (-1, 1):
    px, py = at(AX, AY, AYAW, 0, s * 9.5)
    box("Abbey_Roof", (92, 27, 2), (px, py, AZ + 46 + 10), M("slate"), rot=(s * -0.85, 0, AYAW))
tx, ty = at(AX, AY, AYAW, -52, 0)
box("Abbey_Tower", (30, 30, 150), (tx, ty, AZ + 75), M("stone"))
box("Abbey_Belfry", (33, 33, 8), (tx, ty, AZ + 118), M("stone_sh"))
cyl("Abbey_Spire", 22, 0.3, 90, (tx, ty, AZ + 150), M("slate"), seg=8)
box("Abbey_Cross", (1.6, 1.6, 16), (tx, ty, AZ + 246), M("gold"))
box("Abbey_Cross_Arm", (9, 1.6, 1.6), (tx, ty, AZ + 249), M("gold"))
cyl("Abbey_Rose", 9, 9, 1.0, at(AX, AY, AYAW, 20, -17.2) + (AZ + 30,), M("blue", 0.4), seg=12, rot=(math.pi / 2, 0, AYAW), base=False)
cx, cy = at(AX, AY, AYAW, 30, 46)
for sx, sy, w, d in ((0, -22, 50, 6), (0, 22, 50, 6), (-22, 0, 6, 50), (22, 0, 6, 50)):  # the cloister
    px, py = at(cx, cy, AYAW, sx, sy)
    box("Abbey_Cloister", (w, d, 14), (px, py, AZ + 7), M("stone_sh"), AYAW)
    box("Abbey_Cloister_Roof", (w + 2, d + 2, 2), (px, py, AZ + 15), M("tile"), AYAW)
for k in range(10):  # the graveyard
    px, py = at(AX, AY, AYAW, -30 + (k % 5) * 12, -44 - (k // 5) * 12)
    box("Abbey_Grave", (4, 1.4, 6), (px, py, AZ + 3), M("stone_dk"), AYAW)
for k in range(6):
    a = k * 1.05
    cyl("Abbey_Yew", 9, 1, 34, (AX + math.cos(a) * 106, AY + math.sin(a) * 106, AZ), M("leaf_dk"), seg=7)
job("The abbey", AX, AY, AZ + 270, "Abbey", AZ + 40)

# E, through the east gap: THE TILTYARD (the lists and the tilt, striped pavilions, a timber stand, lances, banners)
TX, TY, TZ = 645.0, 10.0, 14.0
island(TX, TY, TZ, 172, 51)
box("Tilt_Sand", (48, 250, 0.6), (TX - 40, TY, TZ + 0.3), M("straw"))
for k in range(12):  # the tilt: a striped barrier down the lists
    box("Tilt_Barrier", (2.2, 19, 9), (TX - 40, TY - 115 + k * 21, TZ + 4.5), M("red" if k % 2 else "white"))
for k, (dx, dy, col) in enumerate(((40, -112, "red"), (86, -66, "blue"), (120, -8, "gold"), (88, 62, "red"), (40, 112, "blue"),
                                   (-104, -70, "gold"), (-108, 66, "red"))):
    pavilion(TX + dx, TY + dy, TZ, 17 + (k % 2) * 4, col)
for t in range(3):  # the gallery beyond the lists, facing the arena: three steps of benches under an awning
    box("Tilt_Stand", (8, 120, 8 + t * 7), (TX + 2 + t * 8, TY, TZ + (8 + t * 7) / 2), M("wood"))
box("Tilt_Stand_Awning", (30, 124, 2), (TX + 10, TY, TZ + 40), M("blue"), rot=(0, -0.2, 0))
for s in (-1, 1):
    for dx in (-3, 23):
        box("Tilt_Stand_Post", (1.4, 1.4, 40), (TX + dx, TY + s * 60, TZ + 20), M("wood_dk"))
for s in (-1, 1):
    for k in range(4):
        banner(TX - 40 + s * 30, TY - 120 + k * 80, TZ, 46, ("red", "gold", "blue", "red")[k], math.pi / 2, 10)
    box("Tilt_Lances", (2, 26, 2), (TX - 6, TY + s * 126, TZ + 12), M("wood_dk"), rot=(0.9 * s, 0, 0))
    for k in range(2):  # the horses, caparisoned (boxes)
        hx, hy = TX - 40 + (-9 if s < 0 else 9), TY + s * (104 - k * 4) * (1 if k == 0 else -0.2)
        box("Tilt_Horse", (5, 15, 9), (hx, hy, TZ + 8), M("blue" if s < 0 else "red"))
        box("Tilt_Rider", (4, 4, 9), (hx, hy, TZ + 17), M("iron", 0.4))
job("The tiltyard", TX, TY, TZ + 110, "Tiltyard", TZ)

# W, through the west gap: THE MARKET VILLAGE (timber houses, the market cross and its stalls, the well, the inn)
VX, VY, VZ = -655.0, -10.0, 34.0
island(VX, VY, VZ, 168, 61)
for k, (dx, dy, w, d, h, yaw, roof) in enumerate((
        (60, -96, 30, 22, 26, 0.3, "tile"), (84, -44, 26, 20, 34, 1.5, "thatch"), (88, 8, 34, 24, 30, 1.6, "tile"),
        (80, 62, 28, 22, 38, 1.4, "thatch"), (52, 108, 30, 22, 26, -0.4, "tile"), (-6, 118, 34, 24, 30, 0.1, "thatch"),
        (-64, 96, 30, 22, 36, 0.6, "tile"), (-104, 40, 28, 22, 28, 1.3, "thatch"), (-108, -22, 36, 26, 40, 1.7, "tile"),
        (-78, -84, 30, 22, 30, 2.3, "thatch"), (-14, -120, 32, 22, 28, 3.1, "tile"))):
    house(VX + dx, VY + dy, VZ, w, d, h, yaw, roof)
cyl("Market_Steps", 16, 13, 4, (VX, VY, VZ), M("stone_sh"), seg=8)
box("Market_Cross", (3, 3, 34), (VX, VY, VZ + 21), M("stone"))
box("Market_Cross_Arm", (12, 3, 3), (VX, VY, VZ + 32), M("stone"))
for k in range(8):
    a = k * TAU / 8 + 0.2
    stall(VX + math.cos(a) * 40, VY + math.sin(a) * 40, VZ, a + math.pi / 2, ("red", "blue", "gold", "white")[k % 4])
cyl("Village_Well", 6, 6, 5, (VX + 30, VY + 14, VZ), M("stone_dk"), seg=10)
box("Village_Well_Roof", (12, 12, 1.5), (VX + 30, VY + 14, VZ + 14), M("tile"), rot=(0.3, 0, 0.4))
for k in range(5):
    oak(VX + math.cos(2.4 + k * 0.5) * 140, VY + math.sin(2.4 + k * 0.5) * 140, VZ, 0.9)
job("The market village", VX, VY, VZ + 100, "Village", VZ)

# SE, over the old stand: THE SIEGE YARD (the great trebuchet at rest, stone shot, mantlets, the engineers' sheds)
SX, SY, SZ = 432.0, -432.0, 125.0
island(SX, SY, SZ, 122, 71)
SYAW = math.atan2(-SY, -SX)  # the arm points up and away, side-on to the arena
W_, WD = M("wood"), M("wood_dk")
for sx in (-1, 1):
    for lean in (-1, 1):
        px, py = at(SX, SY, SYAW + math.pi / 2, sx * 20, lean * 22)
        box("Treb_Leg", (9, 9, 120), (px, py, SZ + 55), W_, rot=(lean * 0.36, 0, SYAW + math.pi / 2))
    px, py = at(SX, SY, SYAW + math.pi / 2, sx * 20, 0)
    box("Treb_Sill", (9, 96, 7), (px, py, SZ + 3.5), WD, SYAW + math.pi / 2)
box("Treb_Axle", (50, 5, 5), (SX, SY, SZ + 110), M("iron"), SYAW + math.pi / 2)
ARM_T = 0.95
ad = Vector((math.cos(SYAW + math.pi / 2) * math.cos(ARM_T), math.sin(SYAW + math.pi / 2) * math.cos(ARM_T), math.sin(ARM_T)))
pv = Vector((SX, SY, SZ + 110))
box("Treb_Arm", (190, 9, 11), pv + ad * 55, W_, rot=(0, -ARM_T, SYAW + math.pi / 2))
box("Treb_Weight", (34, 34, 38), pv - ad * 40 + Vector((0, 0, -26)), M("stone_dk"))
box("Treb_Hanger", (4, 4, 26), pv - ad * 40 + Vector((0, 0, -8)), M("iron"))
banner(SX + 30, SY + 30, SZ, 40, "blue", 0.4, 12)
for k in range(10):  # the stone shot, piled
    ico("Siege_Shot", 6, (SX - 60 + (k % 4) * 11, SY + 50 + (k // 4) * 11, SZ + 5 + (k // 8) * 9), M("rock"), sub=1)
for k in range(4):  # mantlets (slanted timber shields)
    a = SYAW + (k - 1.5) * 0.3
    box("Siege_Mantlet", (3, 20, 18), (SX + math.cos(a) * 100, SY + math.sin(a) * 100, SZ + 8), W_, rot=(0, 0.35, a))
for k, (dx, dy) in enumerate(((-70, -40), (-40, -80), (60, -70))):
    house(SX + dx, SY + dy, SZ, 26, 18, 16, k * 0.8, "thatch", "wood")
job("The siege yard", SX, SY, SZ + 210, "Siege", SZ + 30)

# SW, over the fallen stand: THE SMITHY AND ARMOURY (the forge and its great chimney, the bellows house, racks, coal)
FX, FY, FZ = -440.0, -422.0, 140.0
island(FX, FY, FZ, 116, 81)
FYAW = math.atan2(-FY, -FX) + math.pi / 2
box("Forge_Hall", (70, 40, 30), (FX, FY, FZ + 15), M("stone_dk"), FYAW)
for s in (-1, 1):
    px, py = at(FX, FY, FYAW, 0, s * 11)
    box("Forge_Roof", (74, 30, 2), (px, py, FZ + 30 + 9), M("slate"), rot=(s * -0.7, 0, FYAW))
px, py = at(FX, FY, FYAW, 20, -21)
box("Forge_Mouth", (22, 3, 18), (px, py, FZ + 9), mat("ember", C["ember"], 0.6, C["ember"], 4.0, fog=False), FYAW)
px, py = at(FX, FY, FYAW, -24, 6)
cyl("Forge_Chimney", 13, 9, 120, (px, py, FZ), M("stone"), seg=8)
cyl("Forge_Chimney_Cap", 11, 11, 5, (px, py, FZ + 120), M("soot"), seg=8)
for k in range(5):  # smoke (stand-in puffs, each resting on the last)
    ico("Forge_Smoke", 12 + k * 4, (px + k * 9, py - k * 4, FZ + 134 + k * 20), mat("smoke", (120, 118, 122), 1.0), sub=1)
for k in range(6):  # weapon racks and shields along the arena side
    qx, qy = at(FX, FY, FYAW, -50 + k * 20, -52)
    box("Armoury_Rack", (14, 2, 12), (qx, qy, FZ + 6), M("wood_dk"), FYAW)
    box("Armoury_Shield", (6, 1, 8), (qx, qy - 0.8, FZ + 8), M(("red", "blue", "gold")[k % 3]), FYAW)
for k in range(3):
    qx, qy = at(FX, FY, FYAW, 56, 20 - k * 22)
    ico("Forge_Coal", 9, (qx, qy, FZ + 2), M("soot"), scale=(1.2, 1, 0.6), sub=1)
qx, qy = at(FX, FY, FYAW, -62, -24)
cyl("Forge_Wheel", 22, 22, 6, (qx, qy, FZ + 24), M("wood"), seg=14, rot=(0, math.pi / 2, FYAW), base=False)  # the grindstone wheel
box("Forge_Wheel_Frame", (10, 30, 24), (qx, qy, FZ + 12), M("wood_dk"), FYAW)
job("The smithy and armoury", FX, FY, FZ + 190, "Smithy", FZ + 20)

# NNW, beside the castle: THE ROYAL FOREST (old oaks, the hunting lodge, the archery butts)
OX, OY, OZ = -372.0, 990.0, 150.0
island(OX, OY, OZ, 132, 91)
for k in range(22):
    a, q = RNG.random() * TAU, 22 + RNG.random() * 100
    if abs(math.cos(a) * q - 10) < 34 and math.sin(a) * q < -30:
        continue  # the glade toward the arena stays clear for the butts
    oak(OX + math.cos(a) * q, OY + math.sin(a) * q, OZ, 1.0 + RNG.random() * 0.7)
house(OX - 30, OY - 60, OZ, 34, 24, 20, 0.2, "thatch", "wood")
for k in range(4):  # the butts: straw targets
    cyl("Forest_Butt", 7, 7, 3, (OX + 10 + k * 16, OY - 96, OZ + 9), M("straw"), seg=12, rot=(math.pi / 2, 0, 0), base=False)
    cyl("Forest_Butt_Eye", 3, 3, 3.4, (OX + 10 + k * 16, OY - 96, OZ + 9), M("red"), seg=10, rot=(math.pi / 2, 0, 0), base=False)
job("The royal forest", OX, OY, OZ + 100, "Forest", OZ)

# NNE, beside the castle: THE KING'S BRIDGE (two crags joined by a stone bridge, the toll gate on it)
BX0, BY0, BX1, BY1, BZ = 300.0, 1010.0, 500.0, 930.0, 130.0
island(BX0, BY0, BZ, 78, 101)
island(BX1, BY1, BZ, 70, 102)
BYAW = math.atan2(BY1 - BY0, BX1 - BX0)
bm_x, bm_y = (BX0 + BX1) / 2, (BY0 + BY1) / 2
blen = math.hypot(BX1 - BX0, BY1 - BY0)
box("Bridge_Deck", (blen, 22, 7), (bm_x, bm_y, BZ + 22), M("stone"), BYAW)
for k in range(-1, 2):  # three arches under the deck: dark openings and piers that come down onto the crags' edges
    qx, qy = at(bm_x, bm_y, BYAW, k * blen / 3.4, 0)
    box("Bridge_Spandrel", (blen / 3.6, 20, 22), (qx, qy, BZ + 8), M("stone_sh"), BYAW)
    cyl("Bridge_Arch", 20, 20, 20.6, (qx, qy, BZ - 3), M("dark"), seg=14, rot=(math.pi / 2, 0, BYAW), base=False)
merlons(bm_x, bm_y, BZ + 25.5, blen, 22, M("stone"), BYAW, every=13, size=(5, 3, 5))
box("Bridge_Gate", (22, 26, 60), (bm_x, bm_y, BZ + 52), M("stone"), BYAW)
box("Bridge_Gate_Arch", (23, 14, 22), (bm_x, bm_y, BZ + 37), M("dark"), BYAW)
cyl("Bridge_Gate_Roof", 20, 0.3, 30, (bm_x, bm_y, BZ + 82), M("tile"), seg=4, rot=(0, 0, BYAW + math.pi / 4))
round_tower(BX0, BY0, BZ, 18, 90, "slate", 44)
round_tower(BX1, BY1, BZ, 16, 70, "tile", 40)
for k in range(4):
    oak(BX0 + math.cos(k * 1.5 + 2) * 52, BY0 + math.sin(k * 1.5 + 2) * 52, BZ, 0.8)
job("The king's bridge", bm_x, bm_y, BZ + 150, "Bridge", BZ + 10)

# far: watchtowers on crags, wooded hills and one far castle on the horizon (the south left open for the lobby)
for k in range(13):
    a = k * TAU / 13 + 0.12
    q = 1320 + (k % 3) * 190
    fx, fy = math.cos(a) * q, math.sin(a) * q
    if fy < -760:
        continue
    t = 60 + (k % 4) * 45
    r = 120 + (k % 3) * 34
    island(fx, fy, t, r, 300 + k)
    if k % 3 == 0:  # a watchtower and its beacon
        round_tower(fx, fy, t, r * 0.26, r * 1.6, "tile" if k % 2 else "slate", r * 0.7)
        banner(fx - r * 0.5, fy, t, 30, "red", 0.5)
    elif k % 3 == 1:  # a wooded hill
        ico("Far_Hill", r * 0.8, (fx, fy, t - r * 0.25), M("grass"), scale=(1, 1, 0.55), sub=2)
        for s in range(9):
            oak(fx + math.cos(s * 0.7) * r * 0.55, fy + math.sin(s * 0.7) * r * 0.55, t + r * 0.12, 1.6)
    else:  # a village wall and a hall
        box("Far_Hall", (r * 0.8, r * 0.5, r * 0.45), (fx, fy, t + r * 0.22), M("stone_sh"), a)
        round_tower(fx + r * 0.5, fy, t, r * 0.2, r * 1.0, "slate", r * 0.5)
FCX, FCY, FCZ = 1250.0, 1250.0, 120.0  # the far castle, north-east on the horizon
island(FCX, FCY, FCZ, 230, 399)
box("FarCastle_Keep", (130, 110, 150), (FCX, FCY, FCZ + 75), M("stone"), 0.6)
for k in range(5):
    a = k * TAU / 5
    round_tower(FCX + math.cos(a) * 130, FCY + math.sin(a) * 130, FCZ, 26, 190 + (k % 2) * 50, "slate", 70)

CLOUD = mat("cloud", (250, 250, 250), 1.0, (255, 255, 255), 0.15)
for k in range(22):
    a = RNG.random() * TAU
    d = 1500 + RNG.random() * 1100
    s = 70 + RNG.random() * 90
    ico("Cloud", s, (math.cos(a) * d, abs(math.sin(a)) * d + 200, 460 + RNG.random() * 520), CLOUD,
        scale=(2.2, 1.2, 0.26), sub=2, rot=(0, 0, RNG.random() * 3))
for k in range(16):  # the cloud floor far below
    a = RNG.random() * TAU
    d = 300 + RNG.random() * 1300
    ico("Cloud_Low", 220, (math.cos(a) * d, math.sin(a) * d, -420 - RNG.random() * 200), CLOUD, scale=(1.8, 1.3, 0.3), sub=2)

# ------------------------------------------------------------------------------------------------- the spawns
# 25 fighters on the ring at 0.9 of the radius (MapEnvironments arena.spawnShare 0.9, GameConfig SpawnCount 25)
SPAWN_M = mat("spawn", (255, 255, 255), 0.8, (255, 255, 255), 0.6, fog=False)
sp_col = bpy.data.collections.new("Spawns (0.9 of the radius)")
SC.collection.children.link(sp_col)
for k in range(25):
    a = math.pi / 2 + k * TAU / 25
    o = cyl("Spawn", 3.0, 3.0, 0.3, (math.cos(a) * R * 0.9, math.sin(a) * R * 0.9, 0.08), SPAWN_M, seg=14)
    SC.collection.objects.unlink(o)
    sp_col.objects.link(o)

# ------------------------------------------------------------------------------------------------- the dragon
# A BOX STAND-IN that shows WHERE it flies and how big it reads; the model itself is shown alone first.
DRAGON = dict(cx=-40.0, cy=60.0, rx=420.0, ry=400.0, z=185.0, dz=45.0, high_at=128.0, lap_s=24.0, scale=0.55)
DR, DK = M("dragon"), M("dragon_dk")
dragon = bpy.data.objects.new("Dragon (stand-in)", None)
SC.collection.objects.link(dragon)
dcol = []
GROUP = dcol
ico("Dr_Body", 20, (0, 0, 0), DR, scale=(2.6, 1.0, 0.9), sub=2)
cyl("Dr_Tail", 11, 0.6, 96, (-88, 0, -2), DR, seg=7, rot=(0, -math.pi / 2, 0), base=False)
cyl("Dr_Neck", 10, 6, 46, (60, 0, 10), DR, seg=7, rot=(0, math.pi / 2 - 0.35, 0), base=False)
box("Dr_Head", (26, 13, 12), (92, 0, 20), DK)
for s in (-1, 1):
    box("Dr_Horn", (10, 2.5, 2.5), (84, s * 5, 28), M("gold"))
GROUP = None
WINGS = []
for s in (-1, 1):  # each wing hinged at the shoulder so it can beat
    hinge = bpy.data.objects.new("Dr_Wing_Hinge", None)
    SC.collection.objects.link(hinge)
    hinge.location = (0, s * 12, 6)
    hinge.parent = dragon
    w1 = tri("Dr_Wing", [(26, 0, 0), (8, s * 106, 0), (-52, s * 50, 0), (-30, 0, 0)], DK)
    w2 = tri("Dr_Wing2", [(8, s * 106, 0), (-12, s * 138, 0), (-52, s * 50, 0)], DR)
    for w in (w1, w2):
        w.parent = hinge
    WINGS.append((hinge, s))
for o in dcol:
    o.parent = dragon
dragon.scale = (DRAGON["scale"],) * 3


def dragon_at(u):
    """Position, heading and bank at lap share u (0..1); anticlockwise seen from above."""
    a = u * TAU + math.radians(DRAGON["high_at"])
    x = DRAGON["cx"] + DRAGON["rx"] * math.cos(a)
    y = DRAGON["cy"] + DRAGON["ry"] * math.sin(a)
    z = DRAGON["z"] + DRAGON["dz"] * math.cos(u * TAU)
    head = math.atan2(DRAGON["ry"] * math.cos(a), -DRAGON["rx"] * math.sin(a))
    climb = -DRAGON["dz"] * math.sin(u * TAU) / ((DRAGON["rx"] + DRAGON["ry"]) / 2)
    return (x, y, z), head, climb


SC.render.fps = 24
LAP = int(DRAGON["lap_s"] * SC.render.fps)
SC.frame_start, SC.frame_end = 1, LAP
h0 = None
for k in range(49):
    u = k / 48
    pos, head, climb = dragon_at(u)
    if h0 is None:
        h0 = head
    head = h0 + u * TAU  # unwrapped, so the turn never flips
    dragon.location = pos
    dragon.rotation_euler = (-0.42, -climb * 0.8, head)  # banked into the turn, nose following the climb
    f = 1 + round(u * LAP)
    dragon.keyframe_insert("location", frame=f)
    dragon.keyframe_insert("rotation_euler", frame=f)
BEAT = 32  # frames a wing beat (1.33 s; 18 beats a lap, so the loop closes)
for hinge, s in WINGS:
    for k in range(LAP // (BEAT // 2) + 1):
        hinge.rotation_euler = (s * (0.5 if k % 2 == 0 else -0.35), 0, 0)
        hinge.keyframe_insert("rotation_euler", index=0, frame=1 + k * (BEAT // 2))


def fcurves_of(obj):
    act = obj.animation_data.action
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


for fc in fcurves_of(dragon):
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
    md = fc.modifiers.new("CYCLES")
    if fc.data_path == "rotation_euler" and fc.array_index == 2:
        md.mode_before = md.mode_after = "REPEAT_OFFSET"
for hinge, s in WINGS:
    for fc in fcurves_of(hinge):
        fc.modifiers.new("CYCLES")

# its path, drawn (collection "Dragon path"; hide it to look without)
pcol = bpy.data.collections.new("Dragon path")
SC.collection.children.link(pcol)
cu = bpy.data.curves.new("DragonPath", "CURVE")
cu.dimensions, cu.bevel_depth = "3D", 1.6
sp = cu.splines.new("POLY")
sp.points.add(95)
for k in range(96):
    sp.points[k].co = dragon_at(k / 96)[0] + (1.0,)
sp.use_cyclic_u = True
po = bpy.data.objects.new("DragonPath", cu)
po.data.materials.append(mat("path", (255, 90, 60), 1.0, (255, 90, 60), 2.0, fog=False))
pcol.objects.link(po)
po.visible_shadow = False
JOBS.append(("The dragon's loop (24 s a lap)", DRAGON["cx"], DRAGON["cy"] + DRAGON["ry"], 235))  # north: it faces every camera

# ------------------------------------------------------------------------------------------------- fighters, light
ARGS["only"] = "none"
exec(compile(SRC[B:E], _p, "exec"))  # avatar() and the fighters, the sun and sky, LIGHTS, CAMS, the render set-up  # noqa: S102

floor_image("F")
bpy.data.images["HT_FloorPaint"].pack()
set_light("A")

# labels: each job, facing the scene camera
lab_col = bpy.data.collections.new("Labels")
SC.collection.children.link(lab_col)
lab_mat = mat("label", (255, 255, 255), 1.0, (255, 255, 255), 3.0, fog=False)
lab_aim = bpy.data.objects.new("Label_Aim", None)  # labels face the arena's middle, so every floor camera reads them
lab_col.objects.link(lab_aim)
lab_aim.location = (0, 0, 10)
for name, x, y, top in JOBS:
    tc = bpy.data.curves.new("Label", "FONT")
    tc.body, tc.align_x, tc.size = name, "CENTER", 24
    o = bpy.data.objects.new("Label_" + name, tc)
    lab_col.objects.link(o)
    o.data.materials.append(lab_mat)
    o.location = (x, y, top + 30)
    o.visible_shadow = False
    c = o.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = lab_aim, "TRACK_Z", "UP_Y"

# cameras: the fighter's (the scene camera), one over the whole layout, the four ways a fighter turns at the middle,
# one per island from the arena's edge on its side, and one that follows the dragon from the lobby-side spawn
eye, look, fov = CAMS["fighter"]
CAM.location = eye
CAM.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
cd.angle_y = math.radians(fov)
CAM.name = "Fighter"


def camera(name, eye, look, fov, lens=None):
    d = bpy.data.cameras.new(name)
    d.sensor_fit, d.clip_start, d.clip_end = "VERTICAL", 0.5, 30000
    if lens:
        d.lens = lens
    else:
        d.angle_y = math.radians(fov)
    o = bpy.data.objects.new(name, d)
    SC.collection.objects.link(o)
    o.location = eye
    o.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    return o


camera("Over", Vector((0, -1320, 1250)), Vector((0, 170, 0)), 0, lens=30)
for nm, (dx, dy) in (("North", (0, 1)), ("East", (1, 0)), ("South", (0, -1)), ("West", (-1, 0))):
    camera("Look_Turn_" + nm, Vector((-dx * 22, -dy * 22, 9.5)), Vector((dx * 400, dy * 400, 75)), 70)
for nm, (eye, look, fov) in LOOKS.items():
    camera(nm, eye, look, fov)
dcam = camera("Look_Dragon", Vector((0, -167, 9.5)), Vector((0, 300, 200)), 62)
tr = dcam.constraints.new("TRACK_TO")
tr.target, tr.track_axis, tr.up_axis = dragon, "TRACK_NEGATIVE_Z", "UP_Y"

SC.frame_set(1)
out = os.path.join(OUT, "castle_layout.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out, len(JOBS), "labels", flush=True)

if "check" in ARGS:
    SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = 1280, 720, 75
    frames = {"Look_Dragon": (1, 145, 289, 433)}
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        SC.camera = o
        for f in frames.get(o.name, (int(LAP * 0.34),)):
            SC.frame_set(f)
            SC.render.filepath = os.path.join(OUT, f"check_{o.name}" + (f"_{f}" if o.name in frames else "") + ".png")
            bpy.ops.render.render(write_still=True)
            print("RENDERED", SC.render.filepath, flush=True)
print("DONE", flush=True)
