"""Build the 128x128 custom tileset at lib/tiles/custom128.

Usage: custom-tiles/.venv/bin/python custom-tiles/build_128.py

Base art is Shockbolt's 64x64 sheet scaled up 2x (it looks the same as
Shockbolt does on a Retina screen). Every tile with a picked image in
custom-tiles/generated/<slug>.png (see prompts.csv for slugs; review.py puts
picks there) is replaced at full 128x128 detail.

Monsters in Shockbolt's double-height rows (27-31) get a 128x256 tile whose
top half goes in the row above.

Androgynous player tiles live in an extra sheet row (see tileset_map.py).
Until one is picked, its cell holds the masculine art, and the build always
rewrites custom128/xtra-shb.prf as Shockbolt's plus the lines that select
those cells when the character's appearance is Non-binary.

Cut-outs come from cutout.py (isnet, cached in cache/cutout/), run first.

Writes lib/tiles/custom128/128x128.png and custom-tiles/preview-128.png
(the tiles changed by this run, Shockbolt above, new below).
"""
import json
import shutil
import subprocess
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

import items
import terrain
import traps
import gf
import tileset_map

Image.MAX_IMAGE_PIXELS = None

ROOT = tileset_map.ROOT
WORK = ROOT / "custom-tiles"
GEN = WORK / "generated"
CACHE = WORK / "cache"
SRC_SET = tileset_map.SHOCKBOLT
DST_SET = ROOT / "lib" / "tiles" / "custom128"

TILE = 128
UNKNOWN_ITEM = (0x36, 0x09)   # Shockbolt's <unknown item> cell
SHEET = "128x128.png"


def _flood(px, w, h, seen, starts, test, ymin=0):
    """Mark pixels reachable from starts that pass test (rows >= ymin).
    Returns the indices newly marked."""
    q = deque(starts)
    marked = []
    while q:
        x, y = q.popleft()
        if y < ymin:
            continue
        i = y * w + x
        if seen[i] or not test(px[x, y]):
            continue
        seen[i] = 1
        marked.append(i)
        if x > 0: q.append((x - 1, y))
        if x < w - 1: q.append((x + 1, y))
        if y > 0: q.append((x, y - 1))
        if y < h - 1: q.append((x, y + 1))
    return marked


def remove_background(im):
    """Separate the creature from a plain background.

    1. Flood-fill the background inward from the borders (its colour is
       taken from the border; on a light background, light grey cast
       shadows go too).
    2. FLUX likes to paint a patch of dirt under the feet whatever the
       prompt says, so in the bottom strip of the figure, also remove
       light, dull pixels reachable from the background.
    3. Clear larger enclosed background-coloured holes (e.g. between the
       legs); small ones such as eye highlights are kept.
    """
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    border = sorted(px[x, y][:3] for x in range(0, w, 8) for y in (0, h - 1))
    bg = border[len(border) // 2]
    light_bg = sum(bg) > 3 * 128

    def near_bg(p):
        return abs(p[0] - bg[0]) + abs(p[1] - bg[1]) + abs(p[2] - bg[2]) < 60

    def is_bg(p):
        r, g, b = p[:3]
        return near_bg(p) or (light_bg and min(r, g, b) > 110
                              and max(r, g, b) - min(r, g, b) < 25)

    def is_ground(p):
        r, g, b = p[:3]
        return is_bg(p) or (light_bg and (r + g + b) / 3 > 95
                            and max(r, g, b) - min(r, g, b) < 70)

    seen = bytearray(w * h)
    edges = ([(x, y) for x in range(w) for y in (0, h - 1)] +
             [(x, y) for y in range(h) for x in (0, w - 1)])
    _flood(px, w, h, seen, edges, is_bg)

    if light_bg:
        rows = [y for y in range(h) if 0 in seen[y * w:(y + 1) * w]]
        if rows:
            top, bottom = rows[0], rows[-1]
            ymin = bottom - int((bottom - top) * 0.15)
            starts = [(x, y) for y in range(ymin, h) for x in range(w)
                      if seen[y * w + x]]
            for x, y in starts:          # let the fill continue from these
                seen[y * w + x] = 0
            _flood(px, w, h, seen, starts, is_ground, ymin)

    # Enclosed holes: background-coloured regions not yet removed.
    min_hole = w * h // 800
    hole_seen = bytearray(seen)
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            i = y * w + x
            if hole_seen[i] or not near_bg(px[x, y]):
                continue
            region = _flood(px, w, h, hole_seen, [(x, y)], near_bg)
            if len(region) >= min_hole:
                for j in region:
                    seen[j] = 1

    mask = Image.frombytes("L", (w, h), bytes(0 if s else 255 for s in seen))

    # Shave the background-tinted fringe and soften the cut edge.
    mask = mask.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    im.putalpha(mask)
    return im


CUTOUT = CACHE / "cutout"
CUTOUT_PY = WORK / ".venv-cutout" / "bin" / "python"


OVERRIDE = CACHE / "cutout-override"   # hand-approved recuts (BiRefNet)


def cut_out(path):
    """The creature on a transparent background: an approved recut from
    cache/cutout-override when there is an up-to-date one, else the isnet
    cut-out made by cutout.py, else the old flood fill."""
    o = OVERRIDE / path.name
    if o.exists() and o.stat().st_mtime >= path.stat().st_mtime:
        return Image.open(o).convert("RGBA")
    c = CUTOUT / path.name
    if c.exists() and c.stat().st_mtime >= path.stat().st_mtime:
        return Image.open(c).convert("RGBA")
    return remove_background(Image.open(path))


def make_item_tile(path):
    """Items sit a little smaller in the tile, with no shadow, like
    Shockbolt's own item art."""
    im = cut_out(Path(path))
    im.putalpha(im.getchannel("A").point(lambda a: 0 if a < 16 else a))
    im = im.crop(im.getbbox())
    scale = min(TILE * 0.84 / im.width, TILE * 0.84 / im.height)
    sprite = im.resize((max(1, round(im.width * scale)),
                        max(1, round(im.height * scale))), Image.LANCZOS)
    tile = Image.new("RGBA", (TILE, TILE), (0, 0, 0, 0))
    tile.alpha_composite(sprite, ((TILE - sprite.width) // 2, (TILE - sprite.height) // 2))
    return tile


def make_tile(path, tall):
    """Cut out the creature and place it on a transparent tile with a soft
    shadow. Tall tiles are TILE wide and 2*TILE high."""
    w, h = TILE, TILE * (2 if tall else 1)
    im = cut_out(Path(path))
    # Drop the faint haze isnet leaves around some edges before cropping.
    im.putalpha(im.getchannel("A").point(lambda a: 0 if a < 16 else a))
    im = im.crop(im.getbbox())

    scale = min(w * 0.94 / im.width, h * 0.90 / im.height)
    sprite = im.resize((max(1, round(im.width * scale)),
                        max(1, round(im.height * scale))), Image.LANCZOS)

    tile = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sw = int(sprite.width * 0.75)
    cy = h - int(TILE * 0.045)
    ImageDraw.Draw(shadow).ellipse(
        (w // 2 - sw // 2, cy - TILE // 20, w // 2 + sw // 2, cy + TILE // 20),
        fill=(0, 0, 0, 140))
    tile.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(TILE / 40)))
    tile.alpha_composite(sprite, ((w - sprite.width) // 2,
                                  h - int(TILE * 0.05) - sprite.height))
    return tile


def base_sheet():
    """Shockbolt scaled up 2x, cached because it takes a while."""
    cached = CACHE / "shockbolt-2x.png"
    if not cached.exists():
        CACHE.mkdir(exist_ok=True)
        src = Image.open(SRC_SET / "64x64.png").convert("RGBA")
        src.resize((src.width * 2, src.height * 2), Image.LANCZOS).save(cached)
    return Image.open(cached).convert("RGBA")


def with_androgynous(sheet):
    """Add the extra row, holding the masculine art as a fallback."""
    rows = gf.GF_ROW + gf.ROWS
    out = Image.new("RGBA", (sheet.width, rows * TILE), (0, 0, 0, 0))
    out.paste(sheet, (0, 0))
    for t in tileset_map.player_tiles():
        if "fallback" in t:
            fx, fy = (v * TILE for v in t["fallback"])
            x, y = (v * TILE for v in t["pos"])
            out.paste(sheet.crop((fx, fy, fx + TILE, fy + TILE)), (x, y))
    # Bags have no Shockbolt art; until one is picked they look like
    # Shockbolt's "unknown item".
    fx, fy = (v * TILE for v in UNKNOWN_ITEM)
    for col, row in [*items.bag_positions().values(), *items.new_item_positions().values()]:
        out.paste(sheet.crop((fx, fy, fx + TILE, fy + TILE)), (col * TILE, row * TILE))
    return out


def write_player_prf(extra=()):
    """Shockbolt's player mappings plus the androgynous ones. They go last
    so they override the race and class defaults above them."""
    lines = ["", "##### Non-binary appearance (written by custom-tiles/build_128.py) #####"]
    for t in tileset_map.player_tiles():
        if t["look"] != "androgynous":
            continue
        col, row = t["pos"]
        # The race's warrior tile is also its default, as in Shockbolt.
        cond = (f"[AND [EQU $RACE {t['race']}] [EQU $APPEARANCE Non-binary] ]"
                if t["cls"] == "Warrior" else
                f"[AND [EQU $CLASS {t['cls']}] [EQU $RACE {t['race']}] "
                f"[EQU $APPEARANCE Non-binary] ]")
        lines += [f"?:{cond}", f"monster:<player>:0x{0x80 + row:02X}:0x{0x80 + col:02X}"]
    lines += ["?:1", "", "##### Bags (written by custom-tiles/build_128.py) #####"]
    for name, (col, row) in items.bag_positions().items():
        lines.append(f"object:bag:{name}:0x{0x80 + row:02X}:0x{0x80 + col:02X}")
    for name, (col, row) in items.new_item_positions().items():
        lines.append(f"object:{items.NEW_ITEMS[name][0]}:{name}:0x{0x80 + row:02X}:0x{0x80 + col:02X}")
    lines += list(extra)
    lines.append("")
    text = (SRC_SET / "xtra-shb.prf").read_text(encoding="utf-8")
    (DST_SET / "xtra-shb.prf").write_text(text.rstrip("\n") + "\n" + "\n".join(lines),
                                          encoding="utf-8")


def main():
    if not DST_SET.exists():
        DST_SET.mkdir()
        for prf in SRC_SET.glob("*.prf"):
            shutil.copy(prf, DST_SET)
        prfs = " ".join(sorted(p.name for p in DST_SET.glob("*.prf")))
        (DST_SET / "Makefile").write_text(
            "MKPATH=../../../mk/\ninclude $(MKPATH)buildsys.mk\n\n"
            f"DATA = {SHEET} {prfs}\n\nPACKAGE = tiles/custom128\n")

    if CUTOUT_PY.exists():
        subprocess.run([str(CUTOUT_PY), str(WORK / "cutout.py")], check=True)
    else:
        print("note: no .venv-cutout, using the old flood-fill cut-out")
    pos = tileset_map.all_positions()
    item_keys = set(items.item_positions())
    sheet = with_androgynous(base_sheet())
    original = sheet.copy()
    made = terrain.place(sheet, TILE) + traps.place(sheet, TILE) + gf.place(sheet, TILE)
    write_player_prf(made)
    # Cells holding our own art, for build_lamplight.py (which drops the rest)
    ours = set()
    for line in made:
        if line.startswith(("feat:", "trap:", "GF:")):
            a, c = line.split(":")[-2:]
            ours.add((int(c, 16) - 0x80, int(a, 16) - 0x80))

    done = []
    for path in sorted(GEN.glob("*.png")):
        key = path.stem
        if key not in pos:
            print(f"skip  {path.name}: not a tile name in prompts.csv")
            continue
        col, row = pos[key]
        tall = row in tileset_map.TALL_ROWS
        x, y = col * TILE, (row - 1 if tall else row) * TILE
        tile = make_item_tile(path) if key in item_keys else make_tile(path, tall)
        sheet.paste((0, 0, 0, 0), (x, y, x + tile.width, y + tile.height))
        sheet.paste(tile, (x, y))
        done.append((key, x, y, tile.height))
        ours.add((col, row))
        print(f"ok    {key}{'  (double height)' if tall else ''}")

    sheet.save(DST_SET / SHEET)
    (CACHE / "ours-cells.json").write_text(json.dumps(sorted(ours)))

    # Preview: Shockbolt (top) vs new (bottom), up to 16 tiles per row.
    per_row, Z = 16, TILE
    lines = [done[i:i + per_row] for i in range(0, len(done), per_row)] or [[]]
    prev = Image.new("RGBA", (per_row * Z, len(lines) * (4 * Z + 20)), (52, 47, 42, 255))
    d = ImageDraw.Draw(prev)
    for li, line in enumerate(lines):
        y0 = li * (4 * Z + 20)
        for i, (key, x, y, th) in enumerate(line):
            for r, s in enumerate((original, sheet)):
                t = s.crop((x, y, x + TILE, y + th))
                prev.alpha_composite(t, (i * Z, y0 + 20 + r * 2 * Z + (2 * Z - th)))
            d.text((i * Z + 3, y0 + 4), key[:20], fill=(235, 235, 235, 255))
    prev.save(WORK / "preview-128.png")
    print(f"\n{len(done)} tiles written to {DST_SET / SHEET}")


if __name__ == "__main__":
    main()
