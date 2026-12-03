"""MAP 4: HOW FAR OUT THE STANDS STAND (map4-4, the owner 2026-12-02: "isn't the audience part for the colloseum maps too close to the
arena? won't that make it harder for players to hit off players becuase they'll bump into the audience?").

castle_stands.py builds the stands with their front at radius 230, which is INSIDE the ring-out line (the floor's 180 + PlayAreaMargin
60 = 240): a fighter knocked off the rim was seen flying into the podium before he counted as out (map scenery never collides,
studio_map.py, so it was the look and not a wall). THE RULE FOR EVERY MAP NOW: nothing a flying body can be seen to reach. The
numbers (GameConfig, 2026-12-02): out at 240; a 250-speed launch, the cap, is last seen about 362 out (0.5 s batch after the line);
the ultimate's flight ends at 310 (FlightPastEdge 70). So the nearest scenery starts at 375, the snowy map's own distance.

push() scales a region about THE EYE of a fighter at the middle (0, 0, 9.5): from there the picture stays exactly the same, and from
anywhere else the stands stand back. The islands behind them are pushed just enough to stay behind them. It runs after the bake
(castle_bake.py merge), so no paint changes; the gap islands, the far ring and the floor stay where they are.
"""
from mathutils import Matrix, Vector

EYE = Vector((0.0, 0.0, 9.5))
K = 1.64  # the stands: front 229 -> 375, seats 239 -> 392, the back of the longest 335 -> 549
PUSH = {"RoyalStand": K, "GreatStand": K, "OldStand": K, "FallenStand": K, "Roost": 1.46, "Abbey": 1.17, "Siege": 1.2, "Smithy": 1.2}


def matrix(region):
    k = PUSH.get(region, 1.0)
    return Matrix.Translation(EYE) @ Matrix.Scale(k, 4) @ Matrix.Translation(-EYE)


def region_of(name):
    """Map_Castle_<Element>_<Colour>_<Region>[_n]"""
    q = name.split("_")
    return q[4] if len(q) > 4 else ""


def push_object(o):
    r = region_of(o.name)
    if r in PUSH:
        o.data.transform(o.matrix_world.inverted() @ matrix(r) @ o.matrix_world)
        o.data.update()


def push_data(region, data):
    """The recorded places (landmarks.json) of one region: frames get the scale in them, so sizes given in a frame's own units hold."""
    if region not in PUSH:
        return data
    S = matrix(region)
    pt = lambda p: [round(c, 3) for c in (S @ Vector(p))]  # noqa: E731
    mx = lambda m: [[round(c, 4) for c in row] for row in (S @ Matrix(m))]  # noqa: E731
    for rows in data.get("life", {}).values():
        for e in rows:
            e["push"] = PUSH[region]
            if "m" in e:
                e["m"] = mx(e["m"])
            for k in ("p0", "p1"):
                if k in e:
                    e[k] = pt(e[k])
            if "pts" in e:
                e["pts"] = [pt(p) for p in e["pts"]]
    for i in data.get("isles", {}).values():
        i["push"], i["M"], i["lip"] = PUSH[region], mx(i["M"]), [pt(p) for p in i["lip"]]
    return data
