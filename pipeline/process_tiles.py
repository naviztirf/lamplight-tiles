"""Turn generated monster images into Gervais-style 32x32 tiles and patch
them into a copy of the Gervais tileset at lib/tiles/custom.

Usage: python process_tiles.py

Reads  custom-tiles/generated/<file-name>.png  (or <file-name>-<n>.png;
the lowest n wins), looks up the monster's tile position in the Gervais
graf-dvg.prf by name, and writes:
  lib/tiles/custom/32x32.png        the patched sheet
  custom-tiles/preview.png          old vs new comparison, enlarged
"""
import re
import shutil
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "custom-tiles"
GEN = WORK / "generated"
SRC_SET = ROOT / "lib" / "tiles" / "gervais"
DST_SET = ROOT / "lib" / "tiles" / "custom"

TILE = 32
OUTLINE = (33, 33, 33, 255)
SHADOW = (16, 16, 16, 255)

# file-name -> monster name as written in graf-dvg.prf (matched case-insensitively)
MONSTERS = {
    "farmer-maggot": "Farmer Maggot",
    "grip": "Grip, Farmer Maggot's dog",
    "kobold": "Kobold",
    "cave-spider": "Cave spider",
    "grey-mold": "Grey mold",
    "floating-eye": "Floating eye",
    "cave-orc": "Cave orc",
    "baby-blue-dragon": "Baby blue dragon",
    "fire-vortex": "Fire vortex",
    "morgoth": "Morgoth, Lord of Darkness",
}


def tile_positions():
    """Map lower-cased monster name -> (x, y) pixel offset in the sheet."""
    pos = {}
    for line in (SRC_SET / "graf-dvg.prf").read_text(encoding="latin-1").splitlines():
        m = re.match(r"monster:(.+):0x([0-9A-Fa-f]{2}):0x([0-9A-Fa-f]{2})\s*$", line)
        if m:
            name = m.group(1).lower()
            row, col = int(m.group(2), 16) - 0x80, int(m.group(3), 16) - 0x80
            pos.setdefault(name, (col * TILE, row * TILE))
    return pos


def is_background(px):
    """Light, unsaturated pixels: the white background and grey cast shadows."""
    r, g, b = px[:3]
    return min(r, g, b) > 110 and max(r, g, b) - min(r, g, b) < 25


def remove_background(im):
    """Flood-fill background inward from the borders, so light areas enclosed
    by the creature's outline (eye whites, highlights) are kept."""
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        q.extend([(x, 0), (x, h - 1)])
    for y in range(h):
        q.extend([(0, y), (w - 1, y)])
    while q:
        x, y = q.popleft()
        i = y * w + x
        if seen[i] or not is_background(px[x, y]):
            continue
        seen[i] = 1
        px[x, y] = (0, 0, 0, 0)
        if x > 0: q.append((x - 1, y))
        if x < w - 1: q.append((x + 1, y))
        if y > 0: q.append((x, y - 1))
        if y < h - 1: q.append((x, y + 1))
    return im


def make_tile(path):
    im = remove_background(Image.open(path))
    bbox = im.getbbox()
    im = im.crop(bbox)

    # Punchier colors survive the shrink better.
    alpha = im.getchannel("A")
    rgb = ImageEnhance.Color(im.convert("RGB")).enhance(1.35)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.2)
    im = rgb.convert("RGBA")
    im.putalpha(alpha)

    # Fit sprite into 28x26 so the 1px outline gives 30x28, leaving the two
    # rows below for the shadow, as in the Gervais tiles.
    scale = min(28 / im.width, 26 / im.height)
    sw, sh = max(1, round(im.width * scale)), max(1, round(im.height * scale))
    small = im.resize((sw, sh), Image.LANCZOS)

    tile = Image.new("RGBA", (TILE, TILE), (0, 0, 0, 0))
    ox, oy = (TILE - sw) // 2, 28 - sh
    tile.paste(small, (ox, oy))

    # Binary alpha and a reduced palette, to match Gervais' crisp pixels.
    alpha = tile.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
    rgb = tile.convert("RGB").quantize(colors=12, method=Image.MEDIANCUT).convert("RGB")
    tile = rgb.convert("RGBA")
    tile.putalpha(alpha)

    px = tile.load()
    solid = [[px[x, y][3] == 255 for x in range(TILE)] for y in range(TILE)]

    def near_solid(x, y):
        return any(0 <= x + dx < TILE and 0 <= y + dy < TILE and solid[y + dy][x + dx]
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))

    for y in range(TILE):
        for x in range(TILE):
            if not solid[y][x] and near_solid(x, y):
                px[x, y] = OUTLINE

    # Shadow ellipse under the sprite, drawn behind it.
    shadow = Image.new("RGBA", (TILE, TILE), (0, 0, 0, 0))
    sw2 = max(8, int(sw * 0.7))
    ImageDraw.Draw(shadow).ellipse(
        (16 - sw2 // 2, 27, 16 + sw2 // 2, 30), fill=SHADOW)
    shadow.alpha_composite(tile)
    return shadow


def pick_source(key):
    exact = GEN / f"{key}.png"
    if exact.exists():
        return exact
    numbered = sorted(GEN.glob(f"{key}-*.png"))
    return numbered[0] if numbered else None


def main():
    if not DST_SET.exists():
        shutil.copytree(SRC_SET, DST_SET)
        mk = DST_SET / "Makefile"
        mk.write_text(mk.read_text().replace("tiles/gervais", "tiles/custom"))

    pos = tile_positions()
    sheet = Image.open(SRC_SET / "32x32.png").convert("RGBA")
    original = sheet.copy()

    done = []
    for key, name in MONSTERS.items():
        src = pick_source(key)
        if src is None:
            print(f"skip  {key}: no image in generated/")
            continue
        if name.lower() not in pos:
            print(f"skip  {key}: '{name}' not found in graf-dvg.prf")
            continue
        x, y = pos[name.lower()]
        tile = make_tile(src)
        sheet.paste((0, 0, 0, 0), (x, y, x + TILE, y + TILE))
        sheet.paste(tile, (x, y))
        done.append((key, x, y))
        print(f"ok    {key} <- {src.name}")

    sheet.save(DST_SET / "32x32.png")

    # Preview: old (top) vs new (bottom), 6x, on a floor-ish dark background.
    Z = TILE * 6
    prev = Image.new("RGBA", (max(1, len(done)) * Z, Z * 2 + 20), (45, 40, 35, 255))
    d = ImageDraw.Draw(prev)
    for i, (key, x, y) in enumerate(done):
        for row, src_sheet in enumerate((original, sheet)):
            t = src_sheet.crop((x, y, x + TILE, y + TILE)).resize((Z, Z), Image.NEAREST)
            prev.alpha_composite(t, (i * Z, 20 + row * Z))
        d.text((i * Z + 4, 4), key, fill=(235, 235, 235, 255))
    prev.save(WORK / "preview.png")
    print(f"\n{len(done)} tiles written to {DST_SET / '32x32.png'}")


if __name__ == "__main__":
    main()
