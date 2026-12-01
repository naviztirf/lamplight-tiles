"""Trap tiles: the picked trap, cut out, drawn see-through over the floor.

A trap is picked in review.py (candidates/trap-<name>/PICKED names the
chosen file); its cut-out is candidates/trap-<name>/cut/<file>. Each gets
the same four lighting versions as the terrain, in their own rows of the
sheet below the terrain (TRAP_ROW, wrapping onto a second row).
"""
from pathlib import Path

from PIL import Image

import terrain

WORK = Path(__file__).resolve().parent
CANDIDATES = WORK / "candidates"
TRAP_ROW = terrain.TERRAIN_ROW + 1
ROWS = 2                  # 38 traps x 4 lights = 152 cells > 128 a row
SIZE = 92                 # traps sit on the floor at about 70% of the tile
FULL = {"web"}            # these cover the whole tile
OPAQUE = {"trap door"}    # painted from the floor tile itself


def picked():
    """{trap name: RGBA tile} for every picked trap."""
    out = {}
    for folder in sorted(CANDIDATES.glob("trap-*")):
        marker = folder / "PICKED"
        if not marker.exists():
            continue
        name = folder.name[5:].replace("_", " ")
        file = Path(marker.read_text().strip()).name
        tile = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        if name in OPAQUE:
            tile = Image.open(folder / file).convert("RGBA").resize((128, 128), Image.LANCZOS)
        else:
            cut = Image.open(folder / "cut" / file).convert("RGBA")
            cut = cut.crop(cut.getbbox())
            if name in FULL:
                cut = cut.resize((128, 128), Image.LANCZOS)
            else:
                k = SIZE / max(cut.size)
                cut = cut.resize((max(1, round(cut.width * k)), max(1, round(cut.height * k))), Image.LANCZOS)
            tile.alpha_composite(cut, ((128 - cut.width) // 2, (128 - cut.height) // 2))
        out[name] = tile
    return out


def _lit(tile, light):
    rgb = terrain.lit_version(tile.convert("RGB"), light, False)
    rgb.putalpha(tile.getchannel("A"))
    return rgb


def place(sheet, tile=128):
    """Paste every lighting version below the terrain; returns prf lines."""
    lines = ["", "##### New traps (written by custom-tiles/build_128.py) #####"]
    n = 0
    for name, im in picked().items():
        for light in terrain.LIGHTS:
            row, col = TRAP_ROW + n // 128, n % 128
            assert row < TRAP_ROW + ROWS
            sheet.paste(_lit(im, light), (col * tile, row * tile))
            lines.append(f"trap:{name}:{light}:0x{0x80 + row:02X}:0x{0x80 + col:02X}")
            n += 1
    return lines
