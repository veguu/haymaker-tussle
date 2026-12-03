"""Arena art pass, piece 1: THE WEAPON REFERENCE STRIP (the brief's section 2), one picture sheet.

    py ap_weapon_strip.py <artpass1 out folder> <work/artpass-1/weapons folder>

Left: three weapons as they are in the game (ReplicatedStorage.HT_KitModels, cloned on the CLIENT of a play test and
shot there, lit and textured: they are SurfaceAppearance models, so their base Color says nothing). Middle: the existing
landmark it is paired with (the BEFORE render of this pass, same painter as the game build). Right: what is SEEN on the
weapon, what it becomes on the landmark, and the AFTER close-up.
"""
import os
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

OUT, WEAP = sys.argv[1], sys.argv[2]


def font(size, bold=True):
    for f in (("arialbd.ttf",) if bold else ()) + ("arial.ttf",):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


ROWS = [
    ("GREATAXE  ->  the mill's hub", os.path.join(WEAP, "axe.jpg"), (300, 40, 800, 560), "mill",
     ["SEEN: a dark socket block holds the head; two copper rivets sit in a darker inset panel.",
      "SEEN: one copper collar marks exactly where the pale haft enters the head.",
      "SEEN: the blade's pale edge is ONE strip, about a twelfth of the blade, with a dark line inside it.",
      "BECOMES: dark cheeks and a lintel round the axle (the socket), an ochre collar where the axle leaves them, a gold cap on the boss (the rivet), ONE stepped corbel as the clean step down into the pale wall."]),
    ("BOW  ->  the derrick's boom", os.path.join(WEAP, "bow_katana.jpg"), (120, 0, 420, 670), "derrick",
     ["SEEN: one long taper to dark tips, nothing interrupting the curve.",
      "SEEN: the teal grip is bounded by PAIRS of gold bands: the accent never touches the wood directly.",
      "SEEN: a pale line follows the inner edge the whole way.",
      "BECOMES: the boom tapers evenly to the load, paler than the mast, broken only by three iron bands; iron cheeks bound a pale pin at the heel; dark sheave cheeks end it like the bow's tips; a pale strip where rope polishes wood."]),
    ("KATANA  ->  the lighthouse", os.path.join(WEAP, "bow_katana.jpg"), (790, 0, 1040, 670), "lighthouse",
     ["SEEN: the blade is TWO values only: one broad light strip, one shade strip.",
      "SEEN: the guard is a wide thin disc with a black collar under it: the widest thing on the weapon is at the joint.",
      "SEEN: the grip's pattern is bold and regular; one red band closes it.",
      "BECOMES: the gallery is the guard: a wide deck carried on three stepped courses; a dark hood collars the lantern; the stripes stay two clean values (wind-scour only at the band edges); mullions few and broad."]),
]

TH = 470
W = 2300
img = Image.new("RGB", (W, 110 + len(ROWS) * (TH + 70)), (24, 25, 30))
d = ImageDraw.Draw(img)
d.text((18, 14), "Weapon reference strip: what the weapons do, carried into each map's landmark", font=font(36), fill=(244, 244, 248))
d.text((18, 62), "weapon in the game (lit, textured)   |   the landmark as it is   |   what is seen and what it becomes   |   the landmark after (Blender)", font=font(21, False), fill=(170, 176, 190))
y = 110
for title, wpath, crop, hero, lines in ROWS:
    d.text((18, y + 6), title, font=font(28), fill=(255, 208, 96))
    x = 18
    for path, box in ((wpath, crop), (os.path.join(OUT, f"{hero}_before", f"{hero}_before_close.png"), None)):
        if os.path.exists(path):
            im = Image.open(path).convert("RGB")
            if box:
                im = im.crop(box)
            im = im.resize((round(im.width * TH / im.height), TH), Image.LANCZOS)
        else:
            im = Image.new("RGB", (TH, TH), (60, 60, 66))
        img.paste(im, (x, y + 46))
        x += im.width + 14
    tx, ty = x + 6, y + 50
    for line in lines:
        col = (150, 190, 255) if line.startswith("SEEN") else (255, 226, 150)
        for k, part in enumerate(textwrap.wrap(line, 46)):
            d.text((tx, ty), part, font=font(21, k == 0 and False), fill=col)
            ty += 27
        ty += 10
    ax = tx + 620
    path = os.path.join(OUT, f"{hero}_after", f"{hero}_after_close.png")
    if os.path.exists(path):
        im = Image.open(path).convert("RGB")
        im = im.resize((round(im.width * TH / im.height), TH), Image.LANCZOS)
        img.paste(im, (ax, y + 46))
    y += TH + 70
img = img.crop((0, 0, W, y + 10))
img.save(os.path.join(OUT, "sheet_weapon_strip.png"))
small = img.copy()
small.thumbnail((1560, 1900))
small.save(os.path.join(OUT, "sheet_weapon_strip_small.jpg"), quality=84)
print("strip", img.size)
