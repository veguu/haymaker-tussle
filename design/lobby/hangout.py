"""Bell Rock's hangout props (owner, 2026-11-20: "make the end of an obby like a chill area, with a picnic, tables,
etc. make it look like a hangout place"). exec'd by village.py (after its helpers) and by bellrock_options.py.

Every piece is chunky low-poly in the village's kit and palette (Modelling Reference Study: one idea per model,
detail painted, not modelled). Everything you can sit on is listed in SEATS (u, d, h of the seat's top, and the
way a sitter faces), so LobbyService can put a real Seat there.
"""

SEATS = []  # {"u", "d", "h", "fu", "fd"}: a sit spot (top of the seat) and the way the sitter faces


def seat_spot(u, d, h, fu, fd):
    length = math.hypot(fu, fd) or 1.0
    SEATS.append({"u": round(u, 2), "d": round(d, 2), "h": round(h, 2), "fu": round(fu / length, 3), "fd": round(fd / length, 3)})


def picnic_table(u, d, h, rng, along_u=True, length=8.0):
    """A picnic table with a bench down each side: plank top on two leg frames, the benches on the same frames."""
    tim = bag("Hangout", "Timber", "bark_timber")
    lu, ld = (length, 3.2) if along_u else (3.2, length)
    crate(tim, u, d, h + 2.45, (lu, ld, 0.35), rng)
    for s in (-1, 1):  # the two leg frames, near each end
        eu, ed = (u + s * (length / 2 - 1.0), d) if along_u else (u, d + s * (length / 2 - 1.0))
        crate(tim, eu, ed, h - 0.1, (0.45, 6.6, 0.3) if along_u else (6.6, 0.45, 0.3), rng)  # foot rail
        crate(tim, eu, ed, h, (0.45, 0.55, 2.5) if along_u else (0.55, 0.45, 2.5), rng)  # post
        crate(tim, eu, ed, h + 1.25, (0.4, 6.0, 0.3) if along_u else (6.0, 0.4, 0.3), rng)  # bench rail
    for s in (-1, 1):  # the benches
        bu, bd = (u, d + s * 2.7) if along_u else (u + s * 2.7, d)
        crate(tim, bu, bd, h + 1.45, (length, 1.1, 0.3) if along_u else (1.1, length, 0.3), rng)
        if along_u:
            box_c(u - length / 2, u + length / 2, bd - 0.6, bd + 0.6, h, h + 1.75)
            for k in (-2.4, 0.0, 2.4):
                seat_spot(u + k, bd, h + 1.75, 0, -s)
        else:
            box_c(bu - 0.6, bu + 0.6, d - length / 2, d + length / 2, h, h + 1.75)
            for k in (-2.4, 0.0, 2.4):
                seat_spot(bu, d + k, h + 1.75, -s, 0)
    box_c(u - lu / 2, u + lu / 2, d - ld / 2, d + ld / 2, h, h + 2.8)


def blanket(u, d, h, w, l, key_a, key_b, n=4, yaw=0.0):
    """A checked picnic blanket lying on the grass: n x n squares in two cloths, a hair above the ground."""
    ca, cb = cloth("Hangout", key_a), cloth("Hangout", key_b)
    c, s = math.cos(yaw), math.sin(yaw)
    for i in range(n):
        for j in range(n):
            target = ca if (i + j) % 2 == 0 else cb
            corners = []
            for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                x, y = -w / 2 + w * a / n, -l / 2 + l * b / n
                corners.append(at(u + x * c - y * s, d + x * s + y * c, h + 0.09))
            target.faces.new([target.verts.new(p) for p in corners])


def basket(u, d, h, rng):
    tim = bag("Hangout", "Wicker", "bark_timber")
    crate(tim, u, d, h - 0.05, (1.4, 1.0, 0.9), rng)
    tube(tim, [at(u - 0.55, d, h + 0.8), at(u, d, h + 1.5), at(u + 0.55, d, h + 0.8)], [0.08, 0.08, 0.08], sides=5, caps=(False, False), jitter=0.0)
    append(cloth("Hangout", "cloth_coral"), lump(0.28, rng, squash=1.0, jitter=0.05, subdiv=1, flat_bottom=0.3), Matrix.Translation(at(u - 0.2, d, h + 0.95)))
    append(bag("Hangout", "Bread", "leaf_blush"), lump(0.32, rng, squash=0.6, jitter=0.05, subdiv=1, flat_bottom=0.3), Matrix.Translation(at(u + 0.3, d + 0.1, h + 0.9)))


def cushion(u, d, h, key, rng, r=1.1):
    c = lump(r, rng, squash=0.42, jitter=0.06, subdiv=1, flat_bottom=0.45)
    append(cloth("Hangout", key), c, Matrix.Translation(at(u, d, h + r * 0.25)))
    seat_spot(u, d, h + r * 0.45, 0, -1)


def parasol(u, d, h, key_a, key_b, rng, r=4.6, tall=7.6, segments=8):
    """A striped parasol: a timber pole and a low cone of alternating cloth panels with a small finial."""
    tim = bag("Hangout", "Timber", "bark_timber")
    tube(tim, [at(u, d, h - 0.2), at(u, d, h + tall + 1.1)], [0.22, 0.2], sides=6, rng=rng)
    apex, rim = at(u, d, h + tall + 0.9), h + tall - 0.4
    for k in range(segments):
        a0, a1 = k / segments * math.tau, (k + 1) / segments * math.tau
        target = cloth("Hangout", key_a if k % 2 == 0 else key_b)
        p0 = at(u + math.cos(a0) * r, d + math.sin(a0) * r, rim)
        p1 = at(u + math.cos(a1) * r, d + math.sin(a1) * r, rim)
        target.faces.new([target.verts.new(v) for v in (apex, p0, p1)])
        drop = (p0 + p1) / 2 + Vector((0, 0, -0.55))
        target.faces.new([target.verts.new(v) for v in (p0, drop, p1)])
    cyl_c(u, d, 0.35, h, h + tall)


def round_table(u, d, h, rng, stools=4, key="cloth_cream"):
    tim = bag("Hangout", "Timber", "bark_timber")
    tube(tim, [at(u, d, h - 0.1), at(u, d, h + 2.3)], [0.3, 0.3], sides=6, rng=rng)
    tube(tim, [at(u, d, h - 0.1), at(u, d, h + 0.15)], [1.0, 1.0], sides=8, jitter=0.0)
    tube(cloth("Hangout", key), [at(u, d, h + 2.3), at(u, d, h + 2.6)], [1.9, 1.9], sides=10, jitter=0.0)
    cyl_c(u, d, 1.9, h, h + 2.6)
    for k in range(stools):
        a = k / stools * math.tau + 0.4
        su, sd = u + math.cos(a) * 3.0, d + math.sin(a) * 3.0
        tube(tim, [at(su, sd, h - 0.1), at(su, sd, h + 1.45)], [0.62, 0.55], sides=8, rng=rng)
        tube(cloth("Hangout", "cloth_coral"), [at(su, sd, h + 1.45), at(su, sd, h + 1.7)], [0.68, 0.64], sides=8, jitter=0.0)
        cyl_c(su, sd, 0.7, h, h + 1.7)
        seat_spot(su, sd, h + 1.7, u - su, d - sd)


def lemonade_stall(u, d, h, rng, face=-1):
    """A little lemonade stand: a counter with yellow jugs and cups, a striped awning on two posts. It faces
    `face` along d (-1: toward the village)."""
    tim, gold, cream = bag("Hangout", "Timber", "bark_timber"), cloth("Hangout", "cloth_gold"), cloth("Hangout", "cloth_cream")
    crate(tim, u, d, h - 0.1, (7.0, 2.2, 3.1), rng)
    crate(tim, u, d, h + 3.0, (7.6, 2.6, 0.3), rng)
    for su in (-3.3, 3.3):
        tube(tim, [at(u + su, d - face * 1.2, h - 0.2), at(u + su, d - face * 1.2, h + 7.4)], [0.3, 0.26], sides=6, rng=rng)
    n = 6
    for k in range(n):  # the awning: stripes reaching toward the front
        a, b = u - 3.6 + 7.2 * k / n, u - 3.6 + 7.2 * (k + 1) / n
        target = gold if k % 2 == 0 else cream
        p = [at(a, d - face * 1.4, h + 7.2), at(b, d - face * 1.4, h + 7.2), at(b, d + face * 2.6, h + 5.9), at(a, d + face * 2.6, h + 5.9)]
        target.faces.new([target.verts.new(v) for v in p])
    for k, du in enumerate((-2.2, -0.6, 1.0, 2.4)):
        if k % 2 == 0:
            tube(gold, [at(u + du, d, h + 3.15), at(u + du, d, h + 4.2)], [0.42, 0.36], sides=8, jitter=0.0)
        else:
            tube(cream, [at(u + du, d, h + 3.15), at(u + du, d, h + 3.75)], [0.22, 0.26], sides=6, jitter=0.0)
    box_c(u - 3.5, u + 3.5, d - 1.1, d + 1.1, h, h + 3.2)


def fire_pit(u, d, h, rng):
    """A stone ring with crossed logs and a heap of embers (LobbyService can add the flame)."""
    stone, bark, ember = bag("Hangout", "Stone", "stone_cream"), bag("Hangout", "Logs", "bark"), cloth("Hangout", "cloth_coral")
    for k in range(9):
        a = k / 9 * math.tau
        append(stone, chunk((1.4, 1.2, 1.0), rng, cuts=8, bevel=0.0), T(u + math.cos(a) * 2.3, d + math.sin(a) * 2.3, h - 0.2, rng.uniform(0, 6.28)))
    for a in (0.3, 1.9):
        v = Vector((math.cos(a), math.sin(a), 0))
        tube(bark, [at(u, d, h + 0.3) - v * 1.5, at(u, d, h + 0.55) + v * 1.5], [0.32, 0.3], sides=6, rng=rng)
    append(ember, lump(0.9, rng, squash=0.45, jitter=0.1, subdiv=1, flat_bottom=0.4), Matrix.Translation(at(u, d, h + 0.1)))
    cyl_c(u, d, 3.0, h, h + 0.9)


def log_seat(u, d, h, rng, yaw):
    bark = bag("Hangout", "Logs", "bark")
    v = Vector((math.cos(yaw), -math.sin(yaw), 0))
    tube(bark, [at(u, d, h + 0.6) - v * 2.2, at(u, d, h + 0.6) + v * 2.2], [0.7, 0.66], sides=8, rng=rng)
    box_c(u - 2.3, u + 2.3, d - 0.8, d + 0.8, h, h + 1.3) if abs(math.cos(yaw)) > 0.7 else box_c(u - 0.8, u + 0.8, d - 2.3, d + 2.3, h, h + 1.3)


def hammock(a, b, h, rng):
    """A hammock slung between two posts: a cream cloth sagging in the middle, ropes to the posts."""
    tim, cl = bag("Hangout", "Timber", "bark_timber"), cloth("Hangout", "cloth_cream")
    for u, d in (a, b):
        tube(tim, [at(u, d, h - 0.2), at(u, d, h + 5.2)], [0.42, 0.36], sides=6, rng=rng)
        cyl_c(u, d, 0.5, h, h + 5.2)
    pa, pb = Vector((a[0], -a[1], h + 4.4)), Vector((b[0], -b[1], h + 4.4))
    along = (pb - pa).normalized()
    side = Vector((-along.y, along.x, 0)) * 0.9
    n = 8
    rows = []
    for k in range(n + 1):
        t = k / n
        p = pa + (pb - pa) * (0.15 + 0.7 * t) + Vector((0, 0, -2.4 * 4 * t * (1 - t) - 0.9))
        rows.append((cl.verts.new(p - side), cl.verts.new(p + side)))
    for k in range(n):
        cl.faces.new((rows[k][0], rows[k + 1][0], rows[k + 1][1], rows[k][1]))
    for end, row in ((pa, rows[0]), (pb, rows[-1])):
        tube(bag("Hangout", "Rope", "cloth_cream"), [end, (row[0].co + row[1].co) / 2], [0.06, 0.06], sides=4, caps=(False, False), jitter=0.0)
    mid = (rows[n // 2][0].co + rows[n // 2][1].co) / 2
    seat_spot(mid.x, -mid.y, mid.z, along.y, along.x)


def string_lights(points, h, rng):
    """Lantern posts joined by strings of small paper lanterns (they glow in Studio, like the village's)."""
    tim = bag("Hangout", "Timber", "bark_timber")
    tops = []
    for u, d in points:
        tube(tim, [at(u, d, h - 0.2), at(u, d, h + 8.2)], [0.3, 0.26], sides=6, rng=rng)
        cyl_c(u, d, 0.4, h, h + 8.2)
        tops.append(at(u, d, h + 8.0))
    for p, q in zip(tops, tops[1:]):
        length = (q - p).length
        n = max(3, round(length / 3.6))
        pts = [p + (q - p) * (k / n) + Vector((0, 0, -length * 0.06 * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]
        tube(bag("Hangout", "Rope", "cloth_cream"), pts, [0.05] * (n + 1), sides=4, caps=(False, False), jitter=0.0)
        for k in range(1, n):
            hang(pts[k], drop=0.15, s=0.45)


def bean_bag(u, d, h, key, rng):
    c = lump(1.5, rng, squash=0.55, jitter=0.08, subdiv=2, flat_bottom=0.5)
    for v in c.verts:
        if v.co.z > 0.2:
            v.co.y += 0.35  # a dip where you sit, leaning back
    append(cloth("Hangout", key), c, Matrix.Translation(at(u, d, h + 0.6)))
    box_c(u - 1.4, u + 1.4, d - 1.4, d + 1.4, h, h + 1.2)
    seat_spot(u, d, h + 1.2, 0, -1)
