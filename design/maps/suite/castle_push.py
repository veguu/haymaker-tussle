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

A STEP FARTHER (map4s-1, 2026-12-02; the owner, seeing the map in the game: "the closeness of the audience island and the other islands
feel likes its TOO close compared to the other maps ... find a middle ground thats not too far and not too close for this map, then apply
it for all the other maps"). Measured: the other maps' main islands start at 398 (snowy), 523 (quarry), 559 (grass) and stand 5 to 17
degrees high; these stands stood at 372 and 18 to 30 degrees. HIS PICK A of three distances in the game (Map 4 sheets/17): OUT below,
straight out from the middle and NOT scaled, so they look smaller: the stands and what is behind them 100 studs, the gap islands 90.
The nearest scenery is now 472 from the middle. "A, this will apply to every map now": THE DISTANCE RULE for every map.
"""
import math

from mathutils import Matrix, Vector

EYE = Vector((0.0, 0.0, 9.5))
K = 1.64  # the stands: front 229 -> 375, seats 239 -> 392, the back of the longest 335 -> 549
PUSH = {"RoyalStand": K, "GreatStand": K, "OldStand": K, "FallenStand": K, "Roost": 1.46, "Abbey": 1.17, "Siege": 1.2, "Smithy": 1.2}


OUT = {  # region: (the bearing it moves along, degrees, 90 = north; studs)
    "RoyalStand": (45, 100.0), "Abbey": (45, 100.0), "GreatStand": (135, 100.0), "Roost": (135, 100.0), "OldStand": (-45, 100.0), "Siege": (-45, 100.0),
    "FallenStand": (-135, 100.0), "Smithy": (-135, 100.0), "Keep": (90, 90.0), "Bridge": (90, 90.0), "Forest": (90, 90.0), "Tiltyard": (0, 90.0), "Village": (180, 90.0),
}


def matrix(region):
    k = PUSH.get(region, 1.0)
    q, d = OUT.get(region, (0, 0.0))
    return Matrix.Translation((math.cos(math.radians(q)) * d, math.sin(math.radians(q)) * d, 0.0)) @ Matrix.Translation(EYE) @ Matrix.Scale(k, 4) @ Matrix.Translation(-EYE)


def region_of(name):
    """Map_Castle_<Element>_<Colour>_<Region>[_n]"""
    q = name.split("_")
    return q[4] if len(q) > 4 else ""


def push_object(o):
    r = region_of(o.name)
    if r in PUSH or r in OUT:
        o.data.transform(o.matrix_world.inverted() @ matrix(r) @ o.matrix_world)
        o.data.update()


def push_data(region, data):
    """The recorded places (landmarks.json) of one region: frames get the scale in them, so sizes given in a frame's own units hold."""
    region = "Tiltyard" if region == "castle_tilt_paint" else region  # its own bake's folder (castle_bake.py merge)
    if region not in PUSH and region not in OUT:
        return data
    S = matrix(region)
    pt = lambda p: [round(c, 3) for c in (S @ Vector(p))]  # noqa: E731
    mx = lambda m: [[round(c, 4) for c in row] for row in (S @ Matrix(m))]  # noqa: E731
    for rows in data.get("life", {}).values():
        for e in rows:
            e["push"] = PUSH.get(region, 1.0)
            if "m" in e:
                e["m"] = mx(e["m"])
            for k in ("p0", "p1"):
                if k in e:
                    e[k] = pt(e[k])
            if "pts" in e:
                e["pts"] = [pt(p) for p in e["pts"]]
    for i in data.get("isles", {}).values():
        i["push"], i["M"], i["lip"] = PUSH.get(region, 1.0), mx(i["M"]), [pt(p) for p in i["lip"]]
    return data
