"""Arena art pass: before / after picture sheets (PIL). ap_sheet.py <out.png> <title> <cols> <label|path>... ; a path that
is missing leaves a grey tile. Tiles are scaled to one height per row; labels sit in a strip over each tile."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont


def font(size):
    for f in ("arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(out, title, cols, items, tile_h=520, note=""):
    tiles = []
    for label, path in items:
        if os.path.exists(path):
            im = Image.open(path).convert("RGB")
            im = im.resize((max(1, round(im.width * tile_h / im.height)), tile_h), Image.LANCZOS)
        else:
            im = Image.new("RGB", (tile_h, tile_h), (60, 60, 66))
        tiles.append((label, im))
    rows = [tiles[i : i + cols] for i in range(0, len(tiles), cols)]
    pad, strip, head = 14, 40, 64 + (30 if note else 0)
    W = max(sum(t.width for _, t in r) + pad * (len(r) + 1) for r in rows)
    Hh = head + sum(tile_h + strip + pad for _ in rows) + pad
    img = Image.new("RGB", (W, Hh), (24, 25, 30))
    d = ImageDraw.Draw(img)
    d.text((pad, 12), title, font=font(34), fill=(244, 244, 248))
    if note:
        d.text((pad, 56), note, font=font(20), fill=(170, 176, 190))
    y = head
    for r in rows:
        x = pad
        for label, t in r:
            col = (255, 208, 96) if label.upper().startswith("AFTER") else (150, 190, 255) if label.upper().startswith("BEFORE") else (220, 222, 230)
            d.text((x + 2, y + 6), label, font=font(24), fill=col)
            img.paste(t, (x, y + strip))
            x += t.width + pad
        y += tile_h + strip + pad
    img.save(out)
    print(out, img.size)


if __name__ == "__main__":
    out, title, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
    rest = sys.argv[4:]
    sheet(out, title, cols, [(rest[i], rest[i + 1]) for i in range(0, len(rest), 2)])
