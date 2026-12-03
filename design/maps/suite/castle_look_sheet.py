"""Map 4 (medieval: castles, the colosseum as the arena): the ONE pick sheet from castle_look.py's tiles (map4-1).

    py castle_look_sheet.py <tiles folder> <out.jpg>

Three rows, a row a pick, big letters: LIGHT A-D, FLOOR E-H, MOVING LANDMARK J-M. Under the floor row the three
staple maps' floors as they are in the game (cut from the art pass's lead row), marked "not a pick".
"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SRC, DST = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
LEAD = glob.glob(os.path.join(VAULT, "Arena art pass - piece 8 sheets", "1 THE LEAD ROW*.jpg"))[0]
TW, TH, GAP, PAD = 800, 450, 14, 28
BG, INK, DIM, GOLD = (20, 21, 26), (240, 240, 240), (170, 172, 180), (255, 200, 90)


def font(size, bold=True):
    return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)


ROWS = [
    ("1. THE LIGHT: pick A, B, C or D", "", [
        ("A", "light_A", "Tournament day", "clear blue, bright sun"),
        ("B", "light_B", "Golden evening", "low orange sun, long shadows"),
        ("C", "light_C", "Storm light", "dark sky, sun breaking through"),
        ("D", "light_D", "Torchlit night", "moonlight, the torches glow"),
    ]),
    ("2. THE FLOOR: pick E, F, G or H", "each is one calm main material, close neighbours, ONE accent", [
        ("E", "floor_E_near", "The sand pit", "sand; pale old paving shows through; timber trapdoors"),
        ("F", "floor_F_near", "The courtyard", "rings of honey stone; two bands of red brick"),
        ("G", "floor_G_near", "The tiltyard", "red clay brick; pale stone kerbs; sand in worn places"),
        ("H", "floor_H_near", "The royal floor", "cream and rose marble; one ring of blue stone"),
    ]),
    ("3. THE BIG THING THAT MOVES: pick J, K, L or M", "it stands beside the great castle, north of the arena", [
        ("J", "land_J", "The great trebuchet", "the arm swings over, throws, winds back"),
        ("K", "land_K", "The bell tower", "the great bell swings and tolls"),
        ("L", "land_L", "The dragon", "it wheels round the castle, lands, takes off"),
        ("M", "land_M", "The great fire", "a giant bowl of flame; it flickers and flares"),
    ]),
]
REF = [("the quarry", 0), ("the grass map", 1), ("the snowy map", 3)]

HEAD, CAP, REFH = 76, 62, 357
W = PAD * 2 + TW * 4 + GAP * 3
H = PAD + 110 + sum(HEAD + TH + CAP + 26 for _ in ROWS) + 44 + REFH + 40 + PAD
S = Image.new("RGB", (W, H), BG)
D = ImageDraw.Draw(S)
D.text((PAD, PAD), "MAP 4, the medieval map: what is still open", font=font(50), fill=INK)
D.text((PAD, PAD + 62), "A quick stand-in made of boxes (NOT the look of the models): the colosseum's stands are a broken ring on their own "
       "islands, open sky between them, the castle to the north. Answer with three letters, like  B F L.", font=font(24, False), fill=DIM)
y = PAD + 110


def tile(im, x, y, letter, name, note):
    S.paste(im.resize((TW, TH), Image.LANCZOS), (x, y))
    D.rectangle((x, y, x + 92, y + 92), fill=(20, 21, 26))
    D.text((x + 46, y + 46), letter, font=font(72), fill=GOLD, anchor="mm")
    D.text((x + 2, y + TH + 6), name, font=font(28), fill=INK)
    D.text((x + 2, y + TH + 38), note, font=font(20, False), fill=DIM)


for i, (title, sub, tiles) in enumerate(ROWS):
    D.text((PAD, y + 14), title, font=font(40), fill=GOLD)
    if sub:
        D.text((PAD + D.textlength(title, font=font(40)) + 24, y + 28), sub, font=font(22, False), fill=DIM)
    y += HEAD
    for k, (letter, f, name, note) in enumerate(tiles):
        tile(Image.open(os.path.join(SRC, f + ".png")).convert("RGB"), PAD + k * (TW + GAP), y, letter, name, note)
    y += TH + CAP + 26
    if i == 1:  # the three maps' floors, for the bar (not a pick)
        lead = Image.open(LEAD).convert("RGB")
        cw = lead.width / 4.0
        D.text((PAD, y + 4), "NOT A PICK: the three maps' floors in the game now, at the same fighter height (the bar the new floor is built to; "
               "the game's light, not Blender's)", font=font(22, False), fill=DIM)
        y += 44
        for k, (name, col) in enumerate(REF):
            crop = lead.crop((int(col * cw) + 8, 130, int((col + 1) * cw) - 6, 533)).resize((TW, REFH), Image.LANCZOS)
            x = PAD + k * (TW + GAP)
            S.paste(crop, (x, y))
            D.rectangle((x, y, x + D.textlength(name, font=font(24)) + 20, y + 38), fill=(20, 21, 26))
            D.text((x + 10, y + 5), name, font=font(24), fill=INK)
        y += REFH + 40
S.save(DST, quality=90)
print(S.size, DST)
