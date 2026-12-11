"""THE GRASS MAP's NEW PLACES (M4, 2026-12-11): the owner's distance rule ("A, this will apply to every map now": the big near
pieces about 470 studs from the middle at their nearest, the next islands about 580, NOTHING under 375) for the grass map (Map 1,
the Meadow). Pure Python, quarry_places.py's way, with the meadow's own outlines (meadow.py outline(): a gentle wobble, no yaw).

    python meadow_places.py            # solves the moved and the new islands, prints every distance, gap and height in view
    python meadow_places.py plot <png> # the plan from above: today grey, the new places green, the new islands gold

An island moves by a pure step, so meadow.py builds it the same from its new centre and everything on it moves with it. The Mill's
catch island (the pond under its waterfall, out/suite/meadow_catch) takes the Mill's step, so the fall still lands in its pool.
Arena-local Roblox axes: +x east, -z north. The lobby is south: no island between bearings 150 and 210.
"""
import ast
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "meadow.py"), encoding="utf-8").read()
_i0 = _src.index("\nISLANDS = [") + 1
ISLANDS = ast.literal_eval(_src[_i0 + len("ISLANDS = ") : _src.index("\n]\n", _i0) + 2])
TODAY = {i[0]: dict(cx=i[1], cz=i[2], rx=i[3], rz=i[4], top=i[5], hill=i[6]) for i in ISLANDS}
# the Mill's catch island as it stands in the place (ServerStorage.HT_Maps.Meadow, read 2026-12-11): a round island 120 across
CATCH = {"CatchMill": ("Mill", -339.0, -732.0, 60.0)}


def wob(name, a):
    s = sum(map(ord, name))
    return 1.0 + 0.07 * math.sin(3 * a + s) + 0.04 * math.sin(5 * a + s * 0.7)


def outline(name, cx, cz, rx, rz, n=72, f=1.005):
    return [(cx + math.cos(k / n * math.tau) * rx * f * wob(name, k / n * math.tau), cz + math.sin(k / n * math.tau) * rz * f * wob(name, k / n * math.tau)) for k in range(n)]


def circle(cx, cz, r, n=36):
    return [(cx + math.cos(k / n * math.tau) * r, cz + math.sin(k / n * math.tau) * r) for k in range(n)]


def near(P):
    return min(math.hypot(*p) for p in P)


def seg(p, a, b):
    vx, vz = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vz) / (vx * vx + vz * vz)))
    return math.hypot(p[0] - a[0] - vx * t, p[1] - a[1] - vz * t)


def inside(p, Q):
    c = False
    for i in range(len(Q)):
        a, b = Q[i - 1], Q[i]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c


def gap(P, Q):
    """Studs between two outlines seen from above (negative: they overlap)."""
    if any(inside(p, Q) for p in P[::3]) or any(inside(q, P) for q in Q[::3]):
        return -1.0
    return min(min(seg(p, Q[i - 1], Q[i]) for i in range(len(Q))) for p in P[::2])


# what moves: (bearing window, the nearest its edge may stand, least gap to any other island). Bearings: 0 north, 90 east.
# THE LAYOUT: every island keeps its side of the sky (the mill and the village north, the farm north-east, the orchard east,
# the hamlet west, the pasture and the dovecote on the lobby's flanks). RING 1 (about 470): the mill (the landmark, with its
# waterfall and pond) and the small or low ones; RING 2 (about 580): the big ones behind; the three far islands come in from
# 2,300 (where the haze has all but taken them) to stand high behind ring 2.
MOVE = {
    # ring 1
    "Mill": ((-32, -22), 470, 30), "GroveW": ((-68, -58), 470, 30), "GroveE": ((58, 66), 470, 30),
    "Pasture": ((108, 116), 470, 30), "Dovecote": ((-116, -108), 470, 30),
    # ring 2 (the hamlet stands behind kite hill, so it lands a little further: it is big and tall, and reads over it)
    "Village": ((-8, 6), 580, 30), "Farm": ((40, 54), 580, 30), "Orchard": ((76, 90), 580, 30), "Hamlet": ((-92, -78), 580, 30),
    # behind
    "FarN": ((-4, 10), 1000, 40), "FarNE": ((56, 70), 900, 40), "FarNW": ((-52, -40), 900, 40),
}
ORDER = ["Mill", "GroveW", "GroveE", "Pasture", "Dovecote", "Village", "Farm", "Orchard", "Hamlet", "FarNE", "FarNW", "FarN"]
RING1 = ["Mill", "GroveW", "GroveE", "Pasture", "Dovecote"]  # solved first; then the ring-1 new islands; then the rest
NEW_FIRST = ["Kites", "Sunflowers", "Maypole", "Barn", "Watermill"]
# THE NEW ISLANDS (M4), each one idea in the grass map's own story (farm country in the sky on a fair day), each TALL, COLOURED or
# MOVING so it reads through the pale blue haze. name: (rx, rz, top, bearings, nearest, gap, the idea).
NEW = {
    "Barn": (90.0, 80.0, 60.0, (134, 140), 470, 26, "A the red barn: a big red barn, a tall silo, a weather vane, hay bales"),
    "Kites": (75.0, 65.0, 50.0, (-88, -78), 470, 26, "B kite hill: a bare hill, kites high on their strings, streamers"),
    "Sunflowers": (85.0, 75.0, 40.0, (84, 92), 470, 26, "C the sunflower rise: giant sunflowers in terraces, a scarecrow"),
    "Watermill": (85.0, 75.0, 80.0, (-140, -134), 470, 26, "D the watermill: a wheel on a stream that pours off the edge"),
    "Stones": (70.0, 65.0, 150.0, (-52, -42), 580, 26, "E the standing stones: a ring of tall old stones on a mound"),
    "Maypole": (80.0, 70.0, 70.0, (22, 34), 470, 26, "F the maypole green: a tall maypole, turning ribbons, bunting, tents"),
}


def group(name, dx, dz):
    i = TODAY[name]
    out = [outline(name, i["cx"] + dx, i["cz"] + dz, i["rx"], i["rz"])]
    for c, (p, x, z, r) in CATCH.items():
        if p == name:
            out.append(circle(x + dx, z + dz, r))
    return out


def solve(stand, names):
    got = {}
    for name in names:
        (b0, b1), least, room = MOVE[name]
        i = TODAY[name]
        best = None
        for k in range(15):
            b = math.radians(b0 + (b1 - b0) * k / 14)
            r = least
            while r < 2600:
                dx, dz = math.sin(b) * r - i["cx"], -math.cos(b) * r - i["cz"]
                G = group(name, dx, dz)
                if min(near(P) for P in G) >= least - 4 and all(gap(P, Q) >= room for P in G for q, Qs in stand.items() if q != name for Q in Qs):
                    break
                r += 5.0
            if best is None or r < best[0] - 0.1:
                best = (r, dx, dz, G)
        got[name] = (round(best[1], 1), round(best[2], 1))
        stand[name] = best[3]
    return got


def solve_new(stand, names):
    got = {}
    for name in names:
        rx, rz, top, (b0, b1), least, room, _idea = NEW[name]
        best = None
        for k in range(13):
            b = math.radians(b0 + (b1 - b0) * k / 12)
            r = least + min(rx, rz) * 0.9
            while r < 2600:
                cx, cz = math.sin(b) * r, -math.cos(b) * r
                P = outline(name, cx, cz, rx, rz)
                if near(P) >= least - 4 and all(gap(P, Q) >= room for q, Qs in stand.items() if q != name for Q in Qs):
                    break
                r += 5.0
            if best is None or r < best[0] - 0.1:
                best = (r, cx, cz, P)
        got[name] = (round(best[1], 1), round(best[2], 1), rx, rz, top)
        stand[name] = [best[3]]
    return got


def places():
    stand = {}
    steps = solve(stand, RING1)
    new = solve_new(stand, NEW_FIRST)
    steps.update(solve(stand, [n for n in ORDER if n not in RING1]))
    new.update(solve_new(stand, [n for n in NEW if n not in NEW_FIRST]))
    return steps, new, stand


# the answer, written in once he has seen the plan (meadow.py reads it with --next; a later change of the rules above cannot move
# an uploaded island by itself)
STEP = {'Mill': (50.3, 290.3), 'GroveW': (192.2, 82.4), 'GroveE': (-176.6, -2.1), 'Pasture': (-252.0, -245.2), 'Dovecote': (298.3, -286.0), 'Village': (177.2, 332.0), 'Farm': (54.3, 447.1), 'Orchard': (-214.7, -172.6), 'Hamlet': (218.6, -136.7), 'FarNE': (-309.8, 1508.5), 'FarNW': (750.0, 1240.7), 'FarN': (-344.8, 1288.0)}
# the new islands: (cx, cz, rx, rz, top), written in the same way (his "Keep all six", 2026-12-11)
NEW_FIXED = {'Kites': (-543.2, -19.0, 75.0, 65.0, 50.0), 'Sunflowers': (552.5, 6.4, 85.0, 75.0, 40.0), 'Maypole': (282.4, -452.0, 80.0, 70.0, 70.0), 'Barn': (383.7, 457.3, 90.0, 80.0, 60.0), 'Watermill': (-364.8, 434.7, 85.0, 75.0, 80.0), 'Stones': (-537.7, -445.9, 70.0, 65.0, 150.0)}

if __name__ == "__main__":
    steps, new, stand = places()
    print("STEP = " + repr(steps))
    print("NEW_FIXED = " + repr(new))
    rows = []
    for k in ORDER:
        i = TODAY[k]
        was = min(near(P) for P in group(k, 0.0, 0.0))
        rows.append((k, was, i["cx"] + steps[k][0], i["cz"] + steps[k][1], i["top"] + i["hill"]))
    for k, v in new.items():
        rows.append((k, None, v[0], v[1], v[4]))
    for k, was, cx, cz, top in rows:
        now = min(near(P) for P in stand[k])
        g, w = min((gap(P, Q), q) for P in stand[k] for q, Qs in stand.items() if q != k for Q in Qs)
        print("%-10s nearest %5.0f (was %s) bearing %5.0f  top %4.0f  up %4.1f deg  gap %4.0f to %s" % (
            k, now, "%5.0f" % was if was else "  new", math.degrees(math.atan2(cx, -cz)), top, math.degrees(math.atan2(top - 5, now)), g, w))
    if len(sys.argv) > 2 and sys.argv[1] == "plot":
        from PIL import Image, ImageDraw, ImageFont

        S, R = 1400, 1500.0  # pixels, studs from the middle to the picture's edge
        PANEL = 640
        im = Image.new("RGB", (S + PANEL, S), (236, 242, 246))
        d = ImageDraw.Draw(im)
        try:
            font = ImageFont.truetype("arialbd.ttf", 20)
            small = ImageFont.truetype("arial.ttf", 16)
        except OSError:
            font = small = ImageFont.load_default()

        def px(p):
            return (S / 2 + p[0] / R * S / 2, S / 2 + p[1] / R * S / 2)

        for rr, col in ((375, (214, 120, 110)), (470, (150, 170, 190)), (580, (150, 170, 190))):
            d.ellipse([px((-rr, -rr)), px((rr, rr))], outline=col, width=2)
            d.text(px((rr * 0.71 + 6, rr * 0.71 + 2)), str(rr), fill=col, font=small)
        d.ellipse([px((-180, -180)), px((180, 180))], fill=(120, 176, 104), outline=(70, 110, 66), width=2)
        d.text(px((-40, -10)), "arena", fill=(255, 255, 255), font=font)
        d.pieslice([px((-1480, -1480)), px((1480, 1480))], 60, 120, outline=(190, 190, 200))  # bearings 150 to 210: the lobby's
        d.text(px((-40, 700)), "lobby side", fill=(120, 120, 135), font=small)
        for k in ORDER:  # today, where the picture holds it
            for P in group(k, 0.0, 0.0):
                if max(abs(c) for p in P for c in p) < R:
                    d.polygon([px(p) for p in P], outline=(176, 176, 182))
        for k in list(ORDER) + list(new):
            fill, edge = ((246, 214, 120), (170, 120, 30)) if k in new else ((168, 210, 150), (60, 110, 60))
            for P in stand[k]:
                d.polygon([px(p) for p in P], fill=fill, outline=edge)
            cx = sum(p[0] for p in stand[k][0]) / len(stand[k][0])
            cz = sum(p[1] for p in stand[k][0]) / len(stand[k][0])
            label = NEW[k][6].split(":")[0] if k in new else k
            d.text((px((cx, cz))[0] - d.textlength(label, font=small) / 2, px((cx, cz))[1] - 9), label, fill=(30, 40, 30), font=small)
        d.rectangle([S, 0, S + PANEL, S], fill=(24, 28, 34))
        try:
            big = ImageFont.truetype("arialbd.ttf", 34)
            mid = ImageFont.truetype("arialbd.ttf", 24)
            body = ImageFont.truetype("arial.ttf", 22)
        except OSError:
            big = mid = body = font
        y = 30
        for text, f, col, gapy in (
            ("THE GRASS MAP: THE PLAN", big, (255, 255, 255), 50),
            ("seen from above; north (the mill) is up", body, (190, 200, 210), 46),
            ("GREEN: the islands you have, moved", mid, (168, 210, 150), 32),
            ("in to your distance rule (near ring", body, (220, 226, 232), 28),
            ("about 470 studs out, the big ones", body, (220, 226, 232), 28),
            ("about 580). The thin grey outlines", body, (220, 226, 232), 28),
            ("are where they stand today.", body, (220, 226, 232), 28),
            ("The three far islands come in from", body, (220, 226, 232), 28),
            ("2,300 studs (lost in the haze) to", body, (220, 226, 232), 28),
            ("about 1,000, high behind the rest.", body, (220, 226, 232), 46),
            ("GOLD: six NEW islands, one idea each.", mid, (246, 214, 120), 32),
            ("All six are planned. Cut any you", body, (220, 226, 232), 28),
            ("do not want.", body, (220, 226, 232), 40),
        ):
            d.text((S + 28, y), text, fill=col, font=f)
            y += gapy
        for k in sorted(NEW, key=lambda n: NEW[n][6]):
            head, _, rest = NEW[k][6].partition(": ")
            d.text((S + 28, y), head.upper(), fill=(246, 214, 120), font=mid)
            y += 32
            words, line = rest.split(), ""
            for w in words + [None]:
                if w is None or d.textlength((line + " " + w).strip(), font=body) > PANEL - 56:
                    d.text((S + 28, y), line, fill=(220, 226, 232), font=body)
                    y += 28
                    line = w or ""
                else:
                    line = (line + " " + w).strip()
            y += 14
        d.text((S + 28, S - 110), "The red circle is 375 studs: nothing", fill=(214, 120, 110), font=body)
        d.text((S + 28, S - 82), "stands inside it. The wedge at the", fill=(214, 120, 110), font=body)
        d.text((S + 28, S - 54), "bottom is the lobby's side, kept open.", fill=(214, 120, 110), font=body)
        im.save(sys.argv[2])
        print("plot", sys.argv[2])
