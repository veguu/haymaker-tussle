"""Map 3 (The Frozen Harbour) look sheets from harbour_look.py's renders (map3-1, 2026-11-28).

    python harbour_look_sheet.py <folder>

light_sheet.jpg: lights A-D (rows) from a fighter at the south spawn and from high in the south-west, floor A in all.
floor_sheet.jpg: floors A-D (rows) at a fighter's feet and from a fighter, light A in all. Each floor row is measured on
the fighter view's bottom band (the "you" avatar's column left out): median luma, and the smallest CIELAB distance
from 10 common avatar colours (Map 2's check, map2-1: under about 15 a floor starts to swallow skin or shirts).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = sys.argv[1]
LIGHTS = {"A": "Blue hour", "B": "Snowy grey afternoon", "C": "Rose dusk", "D": "Moonlit night"}
FLOORS = {"A": "Harbour ice", "B": "Snowy wharf boards", "C": "Packed snow", "D": "Cobbled quay"}
# round 2 (his "I like C, but make the floor more unique"): C as it was, then four more distinctive packed snows
FLOORS2 = {"C": "Packed snow (your pick, as it was)", "E": "Snow over the bay (swept ice windows, frozen fish)",
           "F": "Wind-carved snow (ripples)", "G": "Tracks and trails (sleds, boots, paws)", "H": "Snowflake prints"}
# round 3 (he liked E, F, G and H, "find a way to incoporate that" without clutter): each in its own place and reason
FLOORS3 = {"I": "The fishers' path (ice windows + frost on them, tracks in to them, ripples windward)",
           "J": "Four quarters (N ice, W ripples, S frost prints, E tracks)",
           "K": "The beam's path (ice where the flash sweeps, frost on it, tracks across, ripples)"}
# round 4 (he rejected I-K: "you combined them the way i said NOT too"; kept "a ice path in the middle ... slippery")
FLOORS4 = {"L": "Frozen canal (straight, toward the lighthouse)", "M": "Winding frozen stream",
           "N": "Split round a snowbank (the path forks and joins)", "O": "Crossing paths (an X of ice)"}
if len(sys.argv) > 2 and sys.argv[2] == "floor3":
    FLOORS2 = FLOORS3
if len(sys.argv) > 2 and sys.argv[2] == "floor4":
    FLOORS2 = FLOORS4
# round 5 (his pick M with the ice not blocks-and-lines; "wheres the patterns again" -> "show me it visually")
FLOORS5 = {"Q": "1  The studs stronger (every row: the new clear ice, no blocks or lines)",
           "R": "2  Snow pattern beside the stream: wind ripples (F)", "S": "2  Snow pattern beside the stream: tracks (G)",
           "T": "2  Snow pattern beside the stream: frost crystals (H)", "U": "3  Pattern in the ice: bubbles frozen in it",
           "V": "3  Pattern in the ice: flow streaks along the stream", "W": "3  Pattern in the ice: frost creeping in from the banks"}
if len(sys.argv) > 2 and sys.argv[2] == "floor5":
    FLOORS2 = FLOORS5
# round 6 ("I like W, and E ... the scattered parts shouldn't be the same as the one trail in the middle")
FLOORS6 = {"1": "Patches = E as it was (blue plates, pale cracks, fish)", "2": "Patches = frosted puddles (milky white ice, smaller)",
           "3": "Patches = ice-fishing holes (dark water, chipped rims)", "4": "Patches = dark old ice (grey-green, frozen bubbles)"}
if len(sys.argv) > 2 and sys.argv[2] == "floor6":
    FLOORS2 = FLOORS6
AVATAR = [(255, 204, 153), (234, 184, 146), (204, 142, 105), (160, 110, 80), (124, 92, 70),
          (196, 40, 28), (40, 92, 180), (236, 236, 232), (60, 150, 80), (20, 20, 24)]
TW, TH = 800, 450


def font(px, bold=True):
    for f in ("arialbd.ttf" if bold else "arial.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, px)
        except OSError:
            continue
    return ImageFont.load_default()


def lab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = (M @ c) / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def measure(path):
    a = np.asarray(Image.open(path).convert("RGB"), float)
    h, w, _ = a.shape
    band = np.concatenate([a[int(h * 0.78):, : int(w * 0.38)], a[int(h * 0.78):, int(w * 0.62):]], axis=1).reshape(-1, 3)
    med = np.median(band, axis=0)
    luma = float(0.299 * med[0] + 0.587 * med[1] + 0.114 * med[2])
    de = min(float(np.linalg.norm(lab(med) - lab(c))) for c in AVATAR)
    return med, luma, de


def sheet(kind, names, views, title, notes):
    pad, head, label = 16, 70, 44
    W = pad + len(views) * (TW + pad)
    H = head + len(names) * (TH + label + pad) + pad
    s = Image.new("RGB", (W, H), (24, 26, 32))
    d = ImageDraw.Draw(s)
    d.text((pad, 18), title, fill=(240, 240, 240), font=font(30))
    y = head
    for k, name in names.items():
        line = f"{k}   {name}"
        if kind.startswith("floor"):
            med, luma, de = measure(os.path.join(D, f"{kind}_{k}_fighter.png"))
            line += f"      floor luma {luma:.0f}, nearest avatar colour {de:.0f}"
            notes.append(f"{k} {name}: median {tuple(int(v) for v in med)}, luma {luma:.0f}, nearest avatar colour {de:.0f}")
        d.text((pad, y + 8), line, fill=(255, 226, 150), font=font(26))
        for i, v in enumerate(views):
            im = Image.open(os.path.join(D, f"{kind}_{k}_{v}.png")).convert("RGB").resize((TW, TH), Image.LANCZOS)
            s.paste(im, (pad + i * (TW + pad), y + label))
        y += TH + label + pad
    out = os.path.join(D, f"{kind}_sheet.jpg")
    s.save(out, quality=88)
    return out


notes = []
if len(sys.argv) > 2 and sys.argv[2] in ("floor2", "floor3", "floor4", "floor5", "floor6"):
    title = {"floor2": "Map 3 FLOOR, round 2: packed snow made more unique",
             "floor3": "Map 3 FLOOR, round 3: E + F + G + H, each in its own place",
             "floor4": "Map 3 FLOOR, round 4: packed snow with ONE slippery ice path through the middle",
             "floor5": "Map 3 FLOOR: which patterns? The winding stream, each row ONE pattern (never mixed)",
             "floor6": "Map 3 FLOOR: the stream with W frost in all; only the scattered patches change"}[sys.argv[2]]
    print(sheet(sys.argv[2], FLOORS2, ("feet", "fighter", "over"), title + " (light B; feet, fighter, above with a third of the haze)", notes))
    print("\n".join(notes))
    sys.exit()
print(sheet("light", LIGHTS, ("fighter", "high"), "Map 3, The Frozen Harbour: LIGHT (floor A in all; left from a fighter, right from high)", notes))
print(sheet("floor", FLOORS, ("feet", "fighter"), "Map 3, The Frozen Harbour: FLOOR (light A in all; left at a fighter's feet, right from a fighter)", notes))
print("\n".join(notes))
