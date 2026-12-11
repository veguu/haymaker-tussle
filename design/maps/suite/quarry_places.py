"""THE QUARRY's NEW PLACES (M3, 2026-12-05): the owner's distance rule ("A, this will apply to every map now": the big near pieces
about 470 studs from the middle at their nearest, the next islands about 580, NOTHING under 375) for the quarry. Pure Python.
harbour_places.py's way, with the quarry's own outlines (quarry.py's q_outline: a worn rounded square, its lip 1.012 of it, turned
by the island's yaw) read from a dry build's ISLES (work/m3/dump_isles.py -> work/m3/isles_today.json).

    python quarry_places.py            # solves the moved and the new islands, prints every distance and gap

An island and the catch island under its waterfall move TOGETHER (one step for both: the fall still lands in its pool).
Each island moves by a pure step (its yaw kept), so quarry.py builds it the same with new centres; the life on it moves with it.
Arena-local Roblox axes: +x east, -z north. The lobby is south: no island between bearings 150 and 210 nearer than 700.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TODAY_JSON = os.path.normpath(os.path.join(HERE, "..", "..", "..", "work", "m3", "isles_today.json"))
CATCH = {"CatchLake": "Lake", "CatchQuarryE": "QuarryE", "CatchCistern": "Cistern"}


def squircle(a, p=4.0):
    c, s = abs(math.cos(a)), abs(math.sin(a))
    return 1.0 / ((c**p + s**p) ** (1.0 / p))


def q_outline(name, a):
    s = sum(map(ord, name))
    return squircle(a) * (1.0 + 0.035 * math.sin(3 * a + s) + 0.02 * math.sin(7 * a + s * 0.7))


def outline(name, cx, cz, rx, rz, yaw, n=72, f=1.012):
    out = []
    for k in range(n):
        a = k / n * math.tau
        u, v = math.cos(a) * rx * f * q_outline(name, a), math.sin(a) * rz * f * q_outline(name, a)
        bx = cx + u * math.cos(yaw) - v * math.sin(yaw)
        by = -cz + u * math.sin(yaw) + v * math.cos(yaw)
        out.append((bx, -by))
    return out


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


def today():
    rows = json.load(open(TODAY_JSON))
    return {r["name"]: r for r in rows}


# what moves: (bearing window, the nearest its edge may stand, least gap to any other island). Bearings: 0 north, 90 east.
# THE LAYOUT (M3, 2026-12-09): every island its own bearing, so the solver only finds the distance (a greedy search let one
# island take another's place). RING 1 (about 470) round the arena from south-west to south-east; RING 2 (about 580) in the
# gaps behind it; RING 3 (about 700) the low or tall ones that read over the rest. The south (150 to 210) stays the lobby's.
MOVE = {
    # ring 1
    "Cistern": ((-140, -128), 470, 30), "Camp": ((-110, -100), 470, 30), "BlocksW": ((-72, -62), 470, 30),
    "RaftW": ((-50, -38), 470, 20),  # the open spot in ring 1 between the tumbled yard and the north raft
    "RaftNE": ((-30, -20), 470, 20), "Derrick": ((28, 38), 470, 40), "BlocksE": ((70, 80), 470, 30), "RaftE": ((90, 96), 470, 20),
    "Masons": ((108, 118), 470, 30), "Timber": ((134, 144), 470, 30),
    # ring 2 (the Lake's catch island stands in front of it, so the pair reaches ring 1 with the catch)
    "Lake": ((-30, 2), 560, 30), "Hamlet": ((-68, -46), 580, 30), "QuarryW": ((-94, -84), 580, 30), "QuarryE": ((54, 62), 580, 30),
    "Winch": ((94, 102), 580, 30),
    # ring 3
    "Ledge": ((12, 22), 700, 30),
    "Pit": ((-32, -20), 700, 30),  # a still pool level with its rim (top 0): it shows nothing from the floor, so it goes behind
}
# THE DERRICK's BOOM (M3, 2026-12-09): swung +-25 degrees (MapEnvironments), 387 studs from the mast to its tip, its block hanging
# low on a rope. Pointing the way it does today from its new place it would come to 272 from the middle (inside 375) and through
# the lake: the whole derrick turns BOOM["turn"] degrees clockwise about its mast (the boom across the view, its nearest swing 439,
# work/m3/boom_turns.py) and its swept sector is kept free of islands (no island may stand under the swinging block).
BOOM = {"turn": 30.0, "amp": 25.0, "reach": 405.0, "rest": -106.7}  # rest: today's boom bearing from the mast (to 160, -640)


def boom_sector(hx, hz):
    """The plan of the boom's whole swing from the mast at (hx, hz), a little wider than the boom."""
    b0 = BOOM["rest"] + BOOM["turn"]
    pts = [(hx, hz)]
    for k in range(25):
        b = math.radians(b0 - BOOM["amp"] - 4 + (2 * BOOM["amp"] + 8) * k / 24)
        pts.append((hx + math.sin(b) * BOOM["reach"], hz - math.cos(b) * BOOM["reach"]))
    return pts


# THE NEW ISLANDS (M3, 2026-12-09), in the gaps the layout leaves, each one idea in the old quarry's story, each TALL, DARK,
# COLOURED or LIT (the golden haze is the colour of pale stone: the snowy map's lesson). name: (rx, rz, bearings, nearest, gap).
# Each is turned so its long side faces the arena.
NEW = {
    "Giant": (95.0, 80.0, (120, 132), 580, 26),  # A the giant's head: a colossal face left half cut in its block
    "Aqueduct": (110.0, 70.0, (-128, -116), 580, 26),  # B the aqueduct that fed the cistern, its arches broken
    "Kilns": (90.0, 75.0, (-106, -94), 680, 26),  # C the lime kilns: tall cold brick bottle kilns, one fallen
    "Tree": (85.0, 80.0, (44, 52), 680, 26),  # D the great tree that split the rock, roots hanging under the island
    "Geode": (85.0, 75.0, (-14, 8), 740, 26),  # E the crystal geode: a cut that broke into glowing crystal
    "Pillar": (60.0, 55.0, (104, 116), 680, 26),  # F the birds' pillar: a tall lone cut pillar, ivy and nests
}
ORDER = ["Derrick", "Lake", "Cistern", "Camp", "BlocksW", "BlocksE", "Masons", "Timber", "RaftE", "RaftNE",
         "Hamlet", "QuarryW", "QuarryE", "Winch", "RaftW", "Ledge", "Pit"]
# the loose mossy blocks drifting between the islands: each keeps its height and moves to the nearest free spot within 14 degrees
# of its bearing, no nearer than 420 (they are small: the 375 rule holds with room)
LOOSE = {"least": 420, "turn": 24, "gap": 18}


def group_outline(name, T, dx, dz):
    """The island's outline (and its catch island's, moved by the same step) at a step (dx, dz)."""
    i = T[name]
    out = [outline(name, i["cx"] + dx, i["cz"] + dz, i["rx"], i["rz"], i["yaw"])]
    for c, p in CATCH.items():
        if p == name and c in T:
            j = T[c]
            out.append(outline(c, j["cx"] + dx, j["cz"] + dz, j["rx"], j["rz"], j["yaw"]))
    return out


def solve(T, stand):
    got = {}
    for name in ORDER:
        (b0, b1), least, room = MOVE[name]
        i = T[name]
        best = None
        for k in range(15):
            b = math.radians(b0 + (b1 - b0) * k / 14)
            r = least
            while r < 2200:
                cx, cz = math.sin(b) * r, -math.cos(b) * r
                # the step that puts the island's centre on this spot; the catch island rides along
                dx, dz = cx - i["cx"], cz - i["cz"]
                G = group_outline(name, T, dx, dz)
                if min(near(P) for P in G) >= least - 4 and all(gap(P, Q) >= room for P in G for q, Qs in stand.items() if q != name for Q in Qs):
                    break
                r += 5.0
            if best is None or r < best[0] - 0.1:
                best = (r, dx, dz, G)
        got[name] = (round(best[1], 1), round(best[2], 1))
        stand[name] = best[3]
        if name == "Derrick":  # its boom's swing is kept free from here on
            stand["BoomSweep"] = [boom_sector(560.0 + got[name][0], -760.0 + got[name][1])]
    return got


def solve_loose(T, stand):
    got = {}
    for name, i in sorted(T.items(), key=lambda kv: math.hypot(kv[1]["cx"], kv[1]["cz"])):
        if not name.startswith("Loose"):
            continue
        b_now = math.degrees(math.atan2(i["cx"], -i["cz"]))
        r_now = math.hypot(i["cx"], i["cz"])
        best = None
        for k in range(15):
            b = math.radians(b_now - LOOSE["turn"] + 2 * LOOSE["turn"] * k / 14)
            r = LOOSE["least"]
            while r < r_now + 600:
                cx, cz = math.sin(b) * r, -math.cos(b) * r
                P = outline(name, cx, cz, i["rx"] * 1.6, i["rz"] * 1.6, i["yaw"])
                if near(P) >= LOOSE["least"] - 4 and all(gap(P, Q) >= LOOSE["gap"] for q, Qs in stand.items() for Q in Qs):
                    break
                r += 10.0
            # the spot nearest where it floats today, not nearest the middle: the loose blocks keep the map's spread
            d = math.hypot(cx - i["cx"], cz - i["cz"])
            if best is None or d < best[0]:
                best = (d, cx - i["cx"], cz - i["cz"], P)
        got[name] = (round(best[1], 1), round(best[2], 1))
        stand[name] = [best[3]]
    return got


def solve_new(stand):
    got = {}
    for name, (rx, rz, (b0, b1), least, room) in NEW.items():
        best = None
        for k in range(13):
            bd = b0 + (b1 - b0) * k / 12
            b = math.radians(bd)
            yaw = -b  # the long side (local u) along the ring, facing the arena
            r = least + rz * 0.9
            while r < 2200:
                cx, cz = math.sin(b) * r, -math.cos(b) * r
                P = outline(name, cx, cz, rx, rz, yaw)
                if near(P) >= least - 4 and all(gap(P, Q) >= room for q, Qs in stand.items() if q != name for Q in Qs):
                    break
                r += 5.0
            if best is None or r < best[0] - 0.1:
                best = (r, cx, cz, yaw, P)
        got[name] = (round(best[1], 1), round(best[2], 1), rx, rz, round(best[3], 4))
        stand[name] = [best[4]]
    return got


def places():
    T = today()
    stand = {k: [outline(k, v["cx"], v["cz"], v["rx"], v["rz"], v["yaw"])] for k, v in T.items() if k not in MOVE and k not in CATCH and not k.startswith("Loose")}
    steps = solve(T, stand)
    global NEW_AT
    NEW_AT = solve_new(stand)
    steps.update(solve_loose(T, stand))
    return T, steps, stand


NEW_AT = {}


# the answer, written in once he has seen the plan (quarry.py reads it with --next; a later change of the rules above cannot
# move an uploaded island by itself)
STEP = {'Derrick': (-261.9, 199.3), 'Lake': (-240.7, 506.4), 'Cistern': (152.3, -278.3), 'Camp': (416.2, -123.9), 'BlocksW': (77.9, 323.9), 'BlocksE': (-229.2, -18.4), 'Masons': (-440.2, -75.0), 'Timber': (-300.3, -218.6), 'RaftE': (45.0, -180.0), 'RaftNE': (-632.5, -57.3), 'Hamlet': (-60.6, 718.5), 'QuarryW': (385.4, 535.6), 'QuarryE': (-501.6, 136.1), 'Winch': (-581.8, -9.8), 'RaftW': (71.7, -214.2), 'Ledge': (-675.6, 554.3), 'Pit': (47.2, -324.3), 'Loose-260': (98.9, 150.5), 'Loose330': (-1.0, -191.1), 'Loose90': (-28.3, 204.3), 'Loose-60': (103.8, 31.1), 'Loose820': (-68.4, -43.4), 'Loose-820': (43.1, -27.3), 'Loose-420': (-109.2, 70.0), 'Loose760': (-398.5, 158.4), 'Loose-1000': (375.8, -13.6), 'Loose300': (-8.8, 312.0), 'Loose1000': (-154.5, 445.3), 'Loose-560': (133.3, 357.1)}
# the new islands: (cx, cz, rx, rz, yaw), written in the same way
NEW_FIXED = {'Giant': (608.6, 458.6, 95.0, 80.0, -2.2166), 'Aqueduct': (-730.7, 356.4, 110.0, 70.0, 2.0246), 'Kilns': (-915.4, 177.9, 90.0, 75.0, 1.7628), 'Tree': (602.3, -623.7, 85.0, 80.0, -0.7679), 'Geode': (-78.6, -929.2, 85.0, 75.0, 0.0844), 'Pillar': (722.3, 234.7, 60.0, 55.0, -1.885)}

if __name__ == "__main__":
    T, steps, stand = places()
    print("STEP = " + repr(steps))
    for k in ORDER + sorted(n for n in steps if n.startswith("Loose")):
        i = T[k]
        was = near(outline(k, i["cx"], i["cz"], i["rx"], i["rz"], i["yaw"]))
        now = min(near(P) for P in stand[k])
        cx, cz = i["cx"] + steps[k][0], i["cz"] + steps[k][1]
        g, w = min((gap(P, Q), q) for P in stand[k] for q, Qs in stand.items() if q != k for Q in Qs)
        print("%-9s nearest %5.0f (was %5.0f) bearing %5.0f  top %4.0f  up %4.1f deg  gap %4.0f to %s" % (
            k, now, was, math.degrees(math.atan2(cx, -cz)), i["top"], math.degrees(math.atan2(i["top"] - 5, now)), g, w))
