"""MAP 4's CENTREPIECE (map4s-1, 2026-12-02; the owner, on the plain slabs in the middle of the floor: "in the middle of the map for map 4, make
it resemble something medieval ... the theme of it should be similar to the map obviously, come up with designs and send me design options").
His word for THIS map over the suite's "no centre medallion".

Four designs as CUT STONE, the floor's own method (castle_floor.py: every colour boundary is geometry, joints of sand between the
pieces), inside the first three rings (radius 35.3). All are the same from every side: fighters stand all round it.

    DESIGNS["table" | "crown" | "swords" | "rose"]() -> [(key, polygon)], drawn in order, later ones on top
Keys: castle_floor.py's, and Gold, Blue, Steel (calm coloured stones, never bright).
"""
import math

TAU = math.tau
RE = 35.3  # its outer edge: where the third ring of flags ended


def P(r, a):
    return (r * math.cos(a), r * math.sin(a))


def arc(r, a0, a1, n=None):
    n = n or max(2, math.ceil(abs(a1 - a0) * r / 2.2))
    return [P(r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]


def disc(r, cx=0.0, cy=0.0, n=None):
    n = n or max(10, math.ceil(TAU * r / 1.8))
    return [(cx + r * math.cos(i / n * TAU), cy + r * math.sin(i / n * TAU)) for i in range(n)]


def seg(r0, r1, a0, a1):
    return arc(r1, a0, a1) + arc(r0, a1, a0)


def turn(poly, a, r=0.0):
    """A shape drawn along +x (x out from the middle) turned to the angle a."""
    c, s = math.cos(a), math.sin(a)
    return [((x + r) * c - y * s, (x + r) * s + y * c) for x, y in poly]


def grow(poly, d):
    """The outline d outside a shape (a sand joint round it): each corner moved along its two edges' normals."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    if area < 0:
        poly = poly[::-1]
    out = []
    for i in range(n):
        (x0, y0), (x1, y1), (x2, y2) = poly[i - 1], poly[i], poly[(i + 1) % n]
        ax, ay, bx, by = y1 - y0, x0 - x1, y2 - y1, x1 - x2
        la, lb = math.hypot(ax, ay) or 1.0, math.hypot(bx, by) or 1.0
        mx, my = ax / la + bx / lb, ay / la + by / lb
        k = 2.0 / max(mx * mx + my * my, 0.9)  # a long point's mitre is cut short
        out.append((x1 + mx * d * k, y1 + my * d * k))
    return out


def inlay(out, key, poly, joint=0.32):
    out.append(("Joint", grow(poly, joint)))
    out.append((key, poly))


def ground(field="StoneB", slabs=12, inner=33.2, off=0.13):
    """The roundel all four lie in: a dark kerb, a joint, a field of plain slabs."""
    out = [("Joint", disc(RE + 0.35, n=120))]
    n = 30
    for k in range(n):
        g = 0.14 / 34
        out.append(("Kerb", seg(inner + 0.3, RE, (k + off) * TAU / n + g, (k + 1 + off) * TAU / n - g)))
    for r0, r1, m, o in ((0.0, 11.6, 6, 0.4), (12.2, 22.4, slabs, 0.0), (23.0, inner - 0.3, slabs + 4, 0.37)):
        for k in range(m):
            a0, a1 = (k + o) * TAU / m, (k + 1 + o) * TAU / m
            g = 0.3 / max(r1, 4)
            key = field if (k * 7 + m) % 5 else "StoneA"
            out.append((key, seg(r0, r1, a0 + g, a1 - g) if r0 > 0 else [(0.0, 0.0)] + arc(r1, a0 + g, a1 - g)))
    return out


# (a dragon curled in a ring was drawn first and thrown away: its head did not read from above, less so from a fighter's eye)
# --- A. THE ROUND TABLE ------------------------------------------------------------------------------------------------------------------
def table():
    out = ground(field="StoneB")
    inlay(out, "Kerb", disc(31.2, n=110), 0.4)
    out.append(("Joint", disc(29.9, n=106)))
    n = 12
    for k in range(n):  # twelve seats: red, pale, blue, pale (the joust's two camps)
        a0, a1 = k * TAU / n, (k + 1) * TAU / n
        key = ("BrickA", "StoneWorn", "Blue", "StoneWorn")[k % 4]
        g0, g1 = 0.3 / 10.0, 0.3 / 29.5
        out.append((key, arc(29.6, a0 + g1, a1 - g1) + arc(10.2, a1 - g0, a0 + g0)))
        a = (a0 + a1) / 2  # each knight's little shield at his place
        sh = [(22.0, 0.0), (24.0, -2.2), (27.6, -2.5), (27.6, 2.5), (24.0, 2.2)]
        inlay(out, "Gold", turn(sh, a), 0.25)
        inner = [(23.1, 0.0), (24.5, -1.4), (26.8, -1.6), (26.8, 1.6), (24.5, 1.4)]
        out.append((("StoneWorn", "BrickA", "StoneWorn", "Blue")[k % 4], turn(inner, a)))
    inlay(out, "Gold", disc(10.4, n=56), 0.35)
    out.append(("Joint", disc(9.4, n=52)))
    out.append(("Kerb", disc(9.1, n=52)))

    def petal(r0, r1, w):
        return [(r0, -w * 0.45), (r0 + (r1 - r0) * 0.45, -w), (r0 + (r1 - r0) * 0.85, -w * 0.86), (r1 - 0.5, 0.0), (r0 + (r1 - r0) * 0.85, w * 0.86), (r0 + (r1 - r0) * 0.45, w), (r0, w * 0.45)]

    for k in range(5):  # the rose: five red petals, five white inside, a gold heart
        out.append(("Joint", turn(petal(2.0, 9.0, 3.9), k * TAU / 5)))
        out.append(("BrickA", turn(petal(2.4, 8.6, 3.5), k * TAU / 5)))
    for k in range(5):
        out.append(("Joint", turn(petal(1.0, 5.9, 2.6), (k + 0.5) * TAU / 5)))
        out.append(("StoneWorn", turn(petal(1.3, 5.6, 2.3), (k + 0.5) * TAU / 5)))
    inlay(out, "Gold", disc(1.8, n=16), 0.25)
    return out


# --- B. THE KING'S CROWN, seen from above ---------------------------------------------------------------------------------------------
def crown():
    out = ground()
    for k in range(8):
        a = k * TAU / 8
        big = k % 2 == 0
        if big:  # a fleur: a leaf and two small ones, a stone in it
            inlay(out, "Gold", turn([(20, -3.6), (25.0, -2.2), (26.2, -4.8), (28.0, -2.6), (32.4, 0.0), (28.0, 2.6), (26.2, 4.8), (25.0, 2.2), (20, 3.6)], a))
            inlay(out, "Blue" if k % 4 else "BrickA", turn(disc(1.35, n=10), a, 27.2), 0.2)
        else:  # a point with a ball
            inlay(out, "Gold", turn([(20, -2.6), (28.2, -0.8), (28.2, 0.8), (20, 2.6)], a))
            inlay(out, "StoneWorn", turn(disc(1.7, n=12), a, 29.2), 0.22)
    inlay(out, "Gold", disc(22.4, n=96), 0.45)
    out.append(("Joint", disc(21.3, n=90)))
    out.append(("Gold", disc(21.0, n=90)))
    out.append(("Joint", disc(16.9, n=80)))
    for k in range(16):  # the band's jewels
        a = (k + 0.5) * TAU / 16
        q = turn([(-1.3, 0), (0, -1.5), (1.3, 0), (0, 1.5)], a, 19.0) if k % 2 else turn(disc(1.0, n=10), a, 19.0)
        inlay(out, ("BrickA", "Blue")[k % 2], q, 0.2)
    for k in range(8):  # the red cap in eight gores
        a0, a1 = k * TAU / 8 + 0.03, (k + 1) * TAU / 8 - 0.03
        out.append(("BrickA" if k % 2 else "BrickB", [(0.0, 0.0)] + arc(16.5, a0, a1)))
    for k in range(4):  # the two arches over it
        a = k * TAU / 4
        inlay(out, "Gold", turn([(2.0, -1.2), (16.9, -2.1), (16.9, 2.1), (2.0, 1.2)], a), 0.3)
        for x in (6.0, 10.0, 14.0):
            inlay(out, "StoneWorn", turn(disc(0.85, n=8), a, x), 0.16)
    inlay(out, "Gold", disc(4.6, n=26), 0.4)
    c = [(-0.9, -3.2), (0.9, -3.2), (0.9, -0.9), (3.2, -0.9), (3.2, 0.9), (0.9, 0.9), (0.9, 3.2), (-0.9, 3.2), (-0.9, 0.9), (-3.2, 0.9), (-3.2, -0.9), (-0.9, -0.9)]
    inlay(out, "Blue", c, 0.2)
    return out


# --- C. EIGHT SWORDS ROUND A SHIELD ----------------------------------------------------------------------------------------------------
def swords():
    out = ground()
    for k in range(8):
        a = (k + 0.5) * TAU / 8
        inlay(out, "Steel", turn([(11.8, 0.0), (14.6, -1.75), (24.2, -1.75), (24.2, 1.75), (14.6, 1.75)], a), 0.3)
        out.append(("Joint", turn([(13.4, -0.14), (23.6, -0.14), (23.6, 0.14), (13.4, 0.14)], a)))
        inlay(out, "Kerb", turn([(25.2, -0.9), (30.2, -0.9), (30.2, 0.9), (25.2, 0.9)], a), 0.25)
        inlay(out, "Gold", turn([(23.8, -4.6), (25.6, -4.2), (25.6, 4.2), (23.8, 4.6)], a), 0.28)
        inlay(out, "Gold", turn(disc(1.55, n=12), a, 31.2), 0.25)
    inlay(out, "Kerb", disc(10.6, n=60), 0.5)
    out.append(("Joint", disc(9.7, n=54)))
    for k in range(4):  # red and blue quarters: the two knights of the joust
        a0, a1 = k * TAU / 4 + 0.02, (k + 1) * TAU / 4 - 0.02
        out.append(("BrickA" if k % 2 else "Blue", [(0.0, 0.0)] + arc(9.4, a0, a1)))
    for k in range(4):
        inlay(out, "Gold", turn([(0, -0.95), (9.5, -0.95), (9.5, 0.95), (0, 0.95)], k * TAU / 4), 0.22)
    for k in range(12):
        inlay(out, "Gold", turn(disc(0.45, n=8), (k + 0.5) * TAU / 12, 10.15), 0.0)
    inlay(out, "Gold", disc(3.3, n=22), 0.35)
    inlay(out, "Steel", disc(1.7, n=14), 0.2)
    return out


# --- D. THE ABBEY'S ROSE WINDOW -----------------------------------------------------------------------------------------------------------
def rose():
    out = ground(field="Kerb")
    out.append(("Joint", disc(32.9, n=120)))
    out.append(("Kerb", disc(32.6, n=120)))
    n = 8
    for k in range(n):
        a = k * TAU / n
        # a petal: a pointed light, its tip toward the rim, a smaller one inside it
        def petal(s, lo, hi):
            w = [(0.0, 0.16), (0.18, 0.62), (0.42, 0.95), (0.62, 1.0), (0.8, 0.8), (0.92, 0.46), (1.0, 0.0)]
            L = [(lo + (hi - lo) * t, -s * q) for t, q in w]
            return L + [(x, -y) for x, y in reversed(L[:-1])]

        out.append(("Joint", turn(petal(8.1, 9.2, 30.6), a)))
        out.append(("BrickA" if k % 2 else "Blue", turn(petal(7.7, 9.7, 30.0), a)))
        out.append(("Joint", turn(petal(4.6, 12.6, 25.6), a)))
        out.append(("Gold", turn(petal(4.3, 13.0, 25.1), a)))
        out.append(("Joint", turn(petal(2.7, 15.0, 22.8), a)))
        out.append(("BrickB" if k % 2 else "Steel", turn(petal(2.4, 15.4, 22.4), a)))
        b = a + TAU / n / 2
        out.append(("Joint", turn(disc(2.9, n=18), b, 28.6)))
        out.append(("Gold", turn(disc(2.6, n=18), b, 28.6)))
        out.append(("Joint", turn(disc(1.5, n=12), b, 28.6)))
        out.append(("BrickA" if k % 2 else "Blue", turn(disc(1.25, n=12), b, 28.6)))
    out.append(("Joint", disc(8.9, n=48)))
    out.append(("StoneWorn", disc(8.5, n=48)))
    for k in range(4):
        out.append(("Joint", turn(disc(3.3, n=20), (k + 0.5) * TAU / 4, 4.0)))
        out.append(("BrickA" if k % 2 else "Blue", turn(disc(3.0, n=20), (k + 0.5) * TAU / 4, 4.0)))
    inlay(out, "Gold", disc(2.3, n=18), 0.3)
    return out


DESIGNS = {"table": table, "crown": crown, "swords": swords, "rose": rose}
