"""Map 3's floor layout ("The Frozen Harbour"), numpy only, shared by the build (harbour.py arena_floor, in Blender) and
the ground painter (harbour_ground.py, plain Python), so the meshes and the painted map always agree (map3-5, 2026-11-28).

HIS PICK (Arena Maps: MAP 3's FLOOR, PICKED; harbour_look.py kind "1", floor6_sheet.jpg): PACKED SNOW (grey-blue where
fighters wear the middle and the spawn ring) + the WINDING STREAM of CLEAR ice from the lobby side toward the lighthouse
(no plates, no lines: pale at the banks to deeper blue in the middle, a few faint fish, W's frost creeping in from its
banks) + scattered swept patches of E's ice, kept off the stream: since map3-5 each patch is ONE smooth piece, no plate
cracks, no plate-by-plate tones ("i HATE the lines through these little ice puddles"; the plate labels are still drawn
from the same rng only so the fish stay where the picture had them). The masks are
harbour_look.py's own, seed for seed (its 180 x 180 cells ARE the 2-stud grid), so the floor is the picture he picked.

Arrays are harbour_look's: [j, i] with i along Blender x, j along Blender y; cell (j, i) spans x [-180 + 2i, -178 + 2i],
y [-180 + 2j, -178 + 2j]. Blender +y is north (the lighthouse); the stream runs from the lobby side (south) to it.
"""
import math

import numpy as np

CELL, R, N = 2.0, 180.0, 180
SNOW_RGB, TROD_RGB = (204, 213, 226), (170, 178, 190)  # harbour_look's C (the base he picked)
ICE_EDGE, ICE_DEEP = (178, 208, 222), (96, 142, 172)  # the stream: pale at its banks to deeper blue in the middle
STREAM_RGB = (150, 186, 206)  # the stream mesh's flat colour (the painted map carries the depth, frost and fish)
PLATE_BASE = (140, 172, 190)  # E's ice blue (the picture's plates' base tone)
PATCH_RGB = PLATE_BASE  # the patches: ONE smooth piece each, no plate tones, no cracks (owner 2026-11-28, map3-5: "i HATE
#                         the lines through these little ice puddles"); their rim, mottle and fish are paint
PATCH_RIM = (196, 216, 230)  # a soft frosty rim inside each patch's edge
FISH_RGB = (92, 122, 148)
FROST_RGB = (224, 236, 246)
EDGE_RGB = (198, 207, 222)  # the snow at the very edge, where the cornice rolls over

ci = (np.arange(N) + 0.5) * CELL - R
CX, CY = np.meshgrid(ci, ci)  # [j (y), i (x)]
DIST = np.hypot(CX, CY) / R
END = 0.78 * R


def noise(n, cell, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((n // cell + 3, n // cell + 3))
    t = np.arange(n) / cell
    i0 = t.astype(int)
    f = t - i0
    f = f * f * (3 - 2 * f)
    a = g[np.ix_(i0, i0)]
    b = g[np.ix_(i0, i0 + 1)]
    c = g[np.ix_(i0 + 1, i0)]
    d = g[np.ix_(i0 + 1, i0 + 1)]
    fy, fx = f[:, None], f[None, :]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(n, cell, seed, oct=3):
    v, w, tot = 0.0, 1.0, 0.0
    for k in range(oct):
        v = v + w * noise(n, max(1, cell >> k), seed + k)
        tot += w
        w *= 0.5
    return v / tot


def grow(m, k):
    for _ in range(k):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


def voronoi_cells(every, seed):
    rng = np.random.default_rng(seed)
    g = np.arange(-R - every, R + every, every)
    sx, sy = np.meshgrid(g, g)
    sx = sx.ravel() + (rng.random(sx.size) - 0.5) * every * 0.9
    sy = sy.ravel() + (rng.random(sy.size) - 0.5) * every * 0.9
    d = (CX.ravel()[:, None] - sx[None, :]) ** 2 + (CY.ravel()[:, None] - sy[None, :]) ** 2
    return d.argmin(axis=1).reshape(N, N)


def near_line(pts, hw, seed):
    pts = np.asarray(pts, float)
    c = np.stack((CX.ravel(), CY.ravel()), 1)
    d = np.full(c.shape[0], 1e9)
    for a, b in zip(pts[:-1], pts[1:]):
        ab = b - a
        t = np.clip(((c - a) @ ab) / (ab @ ab), 0, 1)
        d = np.minimum(d, np.linalg.norm(c - (a + np.outer(t, ab)), axis=1))
    d = d.reshape(N, N) + (fbm(N, 5, seed, 2) - 0.5) * 6
    return d < hw


def stream_line(n=400):
    """The stream's middle line (his M) and its normals, Blender x, y."""
    t = np.linspace(0, 1, n)
    x = 46 * np.sin(math.pi * 1.5 * t + 0.3) * np.sin(math.pi * t) ** 0.4
    pts = np.stack((x, -END + 2 * END * t), 1)
    d = np.gradient(pts, axis=0)
    d = d / np.linalg.norm(d, axis=1, keepdims=True)
    return pts, np.stack((-d[:, 1], d[:, 0]), axis=1)


def layout():
    """-> dict of [j, i] arrays: inside (whole cell in the circle), snow, trod, stream, plate, plate_label, plate_tone
    (rgb per cell), fish (dark dashes under the plates), and the stream's line."""
    rng = np.random.default_rng(33)  # harbour_look's kind "1", so the plates' tones and fish are the picture's
    n = fbm(N, 7, 51, 3)
    trod = ((DIST + (n - 0.5) * 0.35) < 0.42) | ((np.abs(DIST - 0.9) + (n - 0.5) * 0.12 < 0.05) & (n > 0.42))
    t = np.linspace(0, 1, 120)
    y = -END + 2 * END * t
    x = 46 * np.sin(math.pi * 1.5 * t + 0.3) * np.sin(math.pi * t) ** 0.4
    stream = near_line(np.stack((x, y), 1), 13.0 + 3 * np.sin(t * 7).mean(), 402) & (DIST < 0.8)
    keep_off = ~grow(stream, 4) & (DIST < 0.95)
    w = fbm(N, 11, 61, 3)
    plate = keep_off & (w > np.quantile(w[keep_off], 0.86))
    lab = voronoi_cells(12.0, 62)
    tones = np.array(PLATE_BASE, float) + (rng.random((lab.max() + 1, 1)) - 0.5) * 16
    fish = np.zeros((N, N), bool)
    inner = ~grow(~plate, 2)
    js, is_ = np.nonzero(inner)
    for k in rng.choice(len(js), size=min(14, len(js)), replace=False):
        fish[js[k], is_[k] : is_[k] + 2] = True
    corners = [np.hypot(CX + dx, CY + dy) for dx in (-1, 1) for dy in (-1, 1)]
    inside = np.maximum.reduce(corners) <= R - 0.6
    stream &= inside
    plate &= inside & ~stream
    trod &= inside & ~stream & ~plate
    snow = inside & ~stream & ~plate & ~trod
    return {"inside": inside, "snow": snow, "trod": trod, "stream": stream, "plate": plate, "plate_label": lab,
            "plate_tone": tones[lab], "fish": fish & plate}


def cell_box(j, i):
    """Blender x0, y0 of cell (j, i) (it spans 2 studs from there)."""
    return float(-R + i * CELL), float(-R + j * CELL)


if __name__ == "__main__":
    L = layout()
    tot = L["inside"].sum()
    for k in ("snow", "trod", "stream", "plate"):
        print(k, int(L[k].sum()), f"{L[k].sum() / tot:.1%}")
    print("plates", len(np.unique(L["plate_label"][L["plate"]])), "fish cells", int(L["fish"].sum()))
