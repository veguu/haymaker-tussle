"""MAP 4: THE ARENA'S OWN BODY, under the floor's edge (map4s-1, 2026-12-02): the layout had a plain ring, 24 boxes and a cone there.
castle.py execs this file after castle_isles.py; built alone and dry (`castle.py -- <out> --dry --only Arena`), painted by
castle_tex.py's sheets in castle_game.py (nothing baked).

WHAT IT IS: the colosseum's cellars, where the beasts and fighters wait: a honey coping that ends the floor, an arcade of 36 deep
arches all round (a beast gate's bars in every third), piers between them, a sill course, the old wall toothed into the rock, then
the same split crags and keel as the map's islands. Seen by a fighter knocked off the edge, from the lobby and from low cameras.

RULES: nothing stands above the floor (the highest point is 0.05 under it: his ruling on the snowy map's rocks, 2026-11-28); the floor's
collider is the game's, this is decoration; the ring-out line is at 240, so it stays inside 190.
"""


def arena_body():
    rng = random.Random(4620)
    REG[0] = "Arena"
    el = "Rim"

    def add(key, b, m=Matrix()):
        place(el, key, b, m, "Arena")

    def ring_of(prof, seg=96):
        """An open (r, z) profile swept all the way round, its faces looking out."""
        b = bmesh.new()
        rr = [[b.verts.new((math.cos(k / seg * math.tau) * r, math.sin(k / seg * math.tau) * r, z)) for k in range(seg)] for r, z in prof]
        for a, c in zip(rr, rr[1:]):
            for k in range(seg):
                j = (k + 1) % seg
                b.faces.new((a[k], c[k], c[j]))
                b.faces.new((a[k], c[j], a[j]))
        return b

    OUTW = Rz(math.pi)  # SF's -y looks at the middle: turned round it looks out
    n = 36
    # the coping that ends the floor: it never reaches past the floor by more than a stud (nobody steps onto it), and is the darker stone (honey stone in full sun burned out to white beside the floor); the frieze, the sill, the battered foot
    add("stone_podium", ring_of([(179.9, -0.05), (180.4, -0.6), (180.8, -1.6), (181.0, -3.4), (180.6, -4.2)], 144))
    add("stone_podium", ring_of([(180.6, -4.2), (180.6, -9.0)], 72))
    add("stone_honey", ring_of([(181.0, -9.0), (182.0, -9.4), (182.0, -11.4), (181.0, -12.0)], 72))
    add("stone_honey", ring_of([(180.8, -38.0), (183.4, -38.6), (183.4, -41.4), (181.6, -42.6)], 72))
    add("stone_podium", ring_of([(181.6, -42.6), (180.2, -52.0), (176.4, -64.0)], 72))
    # the arcade: an arch a bay, dark behind it, bars in every third
    add("stone_soot", ring_of([(172.5, -11.0), (172.5, -38.5)], 36))
    add("stone_podium", ring_of([(181.0, -38.2), (172.0, -38.2)], 72))  # the sill's top, seen through the arches from above
    for k in range(n):
        a = (k + 0.5) * 360.0 / n
        m = SF(a, 181.2, -38.2) @ OUTW
        gate = k % 3 == 1
        ow, oh = (17.0, 22.0) if gate else (13.0, 19.5)
        add("stone_podium", arch_wall(32.0, 27.0, ow, oh, 6.5), m)
        add("stone_honey", prism([(-ow / 2 - 2.2, oh - ow / 2)] + [(x * (1 + 4.4 / ow), z + abs(x) * 0.0 + 2.2 * (z - oh + ow / 2) / (ow / 2)) for x, z in arch_pts(ow, oh, 7)] + [(ow / 2 + 2.2, oh - ow / 2)]
                                 + list(reversed(arch_pts(ow, oh, 7))), -0.9, 0.4), m)  # the arch's own stones, proud of the wall
        if gate:
            for x in (-6.0, -3.0, 0.0, 3.0, 6.0):
                add("metal_steel", bbox((0.9, 0.9, oh - 1.0 - abs(x) * 0.55), 0.0), m @ T(x, 2.4, 0.0))
            for z in (5.0, 11.0):
                add("metal_steel", bbox((ow, 0.7, 0.9), 0.0), m @ T(0, 2.4, z))
        # a pier between two bays, its foot stepped out
        p = SF(k * 360.0 / n, 182.6, 0.0) @ OUTW
        add("stone_honey", bbox((7.0, 4.6, 34.0), 0.0, (0.86, 0.8)), p @ T(0, 0.6, -43.0))
        add("stone_honey", bbox((8.4, 6.2, 3.0), 0.0), p @ T(0, 0.2, -12.4))
        add("stone_honey", bbox((9.4, 7.0, 15.0), 0.0, (0.82, 0.72)), p @ T(0, 0.8, -57.0 - rng.uniform(0.0, 4.0)))
    # ivy where the wall is old: five places, hanging from the coping, never over the edge
    for a0 in (28.0, 101.0, 163.0, 236.0, 309.0):
        for q in range(4):
            a = a0 + (q - 1.5) * 2.6 + rng.uniform(-0.5, 0.5)
            for j in range(rng.randint(2, 4)):
                add("leaf_ivy", lump((4.6 - j * 0.7) * rng.uniform(0.9, 1.1), rng, squash=1.0, jitter=0.24, subdiv=1, flat_bottom=0.6),
                    SF(a, 182.6, -9.0 - j * 4.6) @ Matrix.Diagonal((1.0, 0.42, 0.95, 1.0)))
    # the rock: two bands of split crags and a keel, as every island of this map (castle_parts.py fnd)
    R0 = 180.0
    for frac, head, w, tall, cnt, key in ((0.9, 46.0, 50.0, 88.0, 26, "stone_crag"), (0.66, 78.0, 62.0, 118.0, 17, "stone_deep")):
        for k in range(cnt):
            a = (k + rng.uniform(-0.25, 0.25)) / cnt * math.tau
            big = rng.uniform(0.78, 1.24)
            hgt = tall * big
            b = crag(w * big * 1.1, w * big, hgt, rng, 6)
            f = T(math.cos(a) * R0 * frac * rng.uniform(0.97, 1.03), math.sin(a) * R0 * frac, 0.0) @ Rz(a) @ Ry(rng.uniform(0.0, 0.1)) @ Rz(rng.uniform(0, 6.28))
            topz = max((f @ v.co).z for v in b.verts)
            add(key, b, T(0, 0, -head - rng.uniform(0.0, 14.0) - topz) @ f)
    add("stone_deep", chunk((R0 * 0.86, R0 * 0.86, 150.0), rng, cuts=12, bevel=0.0), T(0, 0, -268.0) @ Rz(rng.uniform(0, 6.28)))
    core = bmesh.new()
    loops = [[core.verts.new((math.cos(i / 24 * math.tau) * r, math.sin(i / 24 * math.tau) * r, z)) for i in range(24)] for r, z in ((176.6, -60.0), (166.0, -84.0), (134.0, -124.0), (58.0, -216.0))]
    core.faces.new(loops[0])
    core.faces.new(list(reversed(loops[-1])))
    sheet(core, loops)
    bmesh.ops.recalc_face_normals(core, faces=core.faces[:])
    add("stone_crag", core)


ISLE_JOBS["Arena"] = arena_body
